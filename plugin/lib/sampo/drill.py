"""T-1669: fm drill. A scripted day (fm verbs and the hooks Claude Code calls) runs in a temp home with faults planted
mid-day: a torn ledger and journal, a stale lock, a broken lane, a corrupt state file, an unreadable file. It passes only
when every fault is found (fm fsck, fm verify-ledger) or healed, nothing printed a traceback, and once the faults are
repaired the day's work is still there. A seed replays the same plan."""
import hashlib
import json
import os
import random
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time

from sampo import core as c

KINDS = ("torn ledger", "torn journal", "stale lock", "broken lane", "corrupt state", "unreadable",
         "dropped class")
STATE_FILES = ("meta.json", "gate.json", "status.json", "skill-index.json")  # the project files fm reads whole
TB = "Traceback (most recent call last)"
CUT = '{"drill": "cut'  # a planted torn line: no closing quote, brace or newline
DAY = (  # (label, fm args) or (label, hook event, payload): the work faults land in the middle of
    ("fm status", ("status",)),
    ("UserPromptSubmit", "UserPromptSubmit", {"prompt": "fix the thing"}),
    ("PreToolUse Edit", "PreToolUse", {"tool_name": "Edit", "tool_input": {
        "file_path": "README.md", "old_string": "x", "new_string": "y"}}),
    ("fm task log", ("task", "log", "T-0001", "steer: drill")),
    ("fm task evidence", ("task", "evidence", "T-0001", "--step", "1", "--run", "true")),
    ("fm checkpoint", ("checkpoint",)),
    ("Stop", "Stop", {"stop_hook_active": False}),
    ("fm status", ("status",)),
)


def plan(seed, faults=3):
    """The faults a seed plants: [{kind, at (the day step it lands before)[, target]}], the same for the same seed."""
    if not 3 <= faults <= len(KINDS):
        raise ValueError(f"a drill plants 3 to {len(KINDS)} faults, not {faults}")
    rng = random.Random(seed)
    out = []
    for kind in rng.sample(KINDS, faults):
        f = {"kind": kind, "at": rng.randrange(len(DAY))}
        if kind == "corrupt state":
            f["target"] = rng.choice(STATE_FILES)
        out.append(f)
    return out


def crash(label, rc, out, err):
    """A step that printed a traceback, as one line naming it; None when it didn't (a clean refusal isn't a crash)."""
    text = (out or "") + (err or "")
    if TB not in text:
        return None
    last = [ln for ln in text.strip().splitlines() if ln.strip()][-1:]
    return f"{label} (exit {rc}): {last[0].strip()[:200] if last else 'traceback'}"


class Day:
    """One temp home, its repo and the commands that run there; nothing outside it is touched."""

    def __init__(self):
        self.home = tempfile.mkdtemp(prefix="fm-drill-")
        h = self.home
        # The day's task evidence runs inside the caller's slot. Dropping it makes a land wait on itself.
        self.env = c.sandbox_env(os.environ, keep=("SAMPO_SLOT", "FOREMAN_SLOT"), drop=("FOREMAN_", "SAMPO_", "GIT_"),
                                 FOREMAN_HOME=f"{h}/home",
                                 XDG_STATE_HOME=f"{h}/xdg", HOME=f"{h}/h", GIT_CONFIG_GLOBAL=f"{h}/gitconfig",
                                 FOREMAN_NO_BACKGROUND="1", FOREMAN_NO_LINK="1", FOREMAN_INHIBITED="1",
                                 FOREMAN_DOCTOR_BENCH="0", GIT_AUTHOR_NAME="drill", GIT_AUTHOR_EMAIL="drill@localhost",
                                 GIT_COMMITTER_NAME="drill", GIT_COMMITTER_EMAIL="drill@localhost")  # T-2822
        for d in ("home", "h", "repo"):
            os.makedirs(os.path.join(h, d))
        self.repo, self.state = f"{h}/repo", f"{h}/home/state"
        self.crashes, self.log = [], os.path.join(self.state, "logs", "hooks.log")
        self.git("init", "-q", "-b", "main")
        with open(os.path.join(self.repo, "README.md"), "w") as f:
            f.write("x\n")
        self.git("add", ".")
        self.git("commit", "-qm", "init")

    def git(self, *a):
        subprocess.run(["git", "-C", self.repo, *a], env=self.env, check=True, capture_output=True, timeout=60)

    def _run(self, label, argv, stdin=None):
        try:
            p = subprocess.run(argv, cwd=self.repo, env=self.env, input=stdin, capture_output=True, text=True,
                               timeout=120)
        except subprocess.TimeoutExpired:
            self.crashes.append(f"{label}: timed out after 120 s")
            return subprocess.CompletedProcess(argv, -1, "", "")
        why = crash(label, p.returncode, p.stdout, p.stderr)
        if why:
            self.crashes.append(why)
        return p

    def fm(self, *a):
        return self._run("fm " + " ".join(a[:2]), [os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *a])  # not a list: a path or word fragment, not a list

    def hook(self, event, payload):
        if "tool_input" in payload:
            ti = dict(payload["tool_input"], file_path=os.path.join(self.repo, payload["tool_input"]["file_path"]))
            payload = dict(payload, tool_input=ti)
        return self._run(event, [os.path.join(c.PLUGIN_ROOT, "hooks", "hook"), event],
                         json.dumps({"session_id": "drill-1", "cwd": self.repo, **payload}))

    def step(self, s):
        return self.fm(*s[1]) if len(s) == 2 else self.hook(s[1], s[2])

    def pdir(self):
        return os.path.join(self.state, "projects", os.listdir(os.path.join(self.state, "projects"))[0])

    def remove(self):
        for d, dirs, names in os.walk(self.home):  # an unreadable fault left behind would stop rmtree
            for n in dirs + names:
                try:
                    os.chmod(os.path.join(d, n), 0o700, follow_symlinks=False)
                except (OSError, NotImplementedError):
                    pass
        shutil.rmtree(self.home, ignore_errors=True)


def _target(day, f, kinds):
    k = f["kind"]
    if k in ("torn ledger", "dropped class"):
        return os.path.join(day.pdir(), "ledger.jsonl")
    if k == "torn journal":
        return os.path.join(day.state, "events.jsonl")
    if k == "stale lock":
        return os.path.join(day.state, "ambient", "run.pid")
    if k == "broken lane":
        return os.path.join(day.home, "gone-lane")
    if k == "corrupt state":
        return os.path.join(day.pdir(), f["target"])
    # unreadable: a journal the drill's torn journal isn't using, else the state's own lib-names.json
    return os.path.join(day.state, "lib-names.json" if "torn journal" in kinds else "events.jsonl")


def _plant(day, f, saved):
    k, path = f["kind"], f["path"]
    if k in ("torn ledger", "torn journal"):
        c.append_line(path, "")  # whole lines before the cut, so the cut line is the planted one alone
        with open(path, "a") as fh:
            fh.write(CUT)
    elif k == "dropped class":  # a done task whose every task_done line is gone: the briefs say closed, the ledger doesn't
        brief = _brief_path(day, "T-0003")
        with open(brief) as fh:
            text = fh.read()
        c.write_atomic(brief, re.sub(r"(?m)^status: .*$", "status: done", text, count=1))
        with open(path, encoding="utf-8", errors="replace") as fh:
            keep = [ln for ln in fh.read().splitlines(True) if '"task_done"' not in ln]
        with open(path, "w") as fh:
            fh.writelines(keep)
    elif k == "stale lock":
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write("999999999\n")  # above any pid_max: no process holds it
        old = time.time() - 7200
        os.utime(path, (old, old))
    elif k == "broken lane":
        brief = _brief_path(day, "T-0002")
        with open(brief) as fh:
            text = fh.read()
        # a hand edit: the lane a crash left named after its folder went
        c.write_atomic(brief, text.replace("\nallow:", f"\nlane: {path}\nlane_branch: foreman/drill-gone\nallow:", 1))
    elif k == "corrupt state":
        try:
            with open(path) as fh:
                saved[path] = fh.read()
        except FileNotFoundError:  # not written yet today: the repair removes it
            saved[path] = None
        with open(path, "w") as fh:
            fh.write('{"cut')
    elif k == "unreadable":
        if not os.path.exists(path):
            c.append_line(path, "{}\n")
        saved[path] = stat.S_IMODE(os.stat(path).st_mode)
        os.chmod(path, 0)


def _brief_path(day, tid):
    tasks = os.path.join(day.pdir(), "tasks")
    return os.path.join(tasks, next(n for n in sorted(os.listdir(tasks)) if n.startswith(tid + "-")))


def _verdict(day, f, found, ledger):
    """(verdict, detail): found by fsck or verify-ledger, healed by the day, skipped, or missed."""
    k, path = f["kind"], f["path"]
    if k == "dropped class":  # not fsck's to find: the readers that lean on task_done must say it's gone
        bare = [r for r in ("outcomes", "digest") if "no task_done events" not in day.fm(r).stdout]
        if bare:
            return "missed", f"fm {' and fm '.join(bare)} printed a rate as if task_done events were there"
        return "found", "fm outcomes and fm digest both name the missing task_done class"
    mine = [x for x in found if x["kind"] == k and (x["path"] == path or k == "broken lane" and x.get("task") == "T-0002")]
    if k == "torn ledger" and not mine:
        mine = [x for x in found if x["kind"] == "torn journal" and x["path"] == path]
    if mine:
        return "found", f"fm fsck: {mine[0]['detail']}"
    if k == "unreadable" and f.get("skipped"):
        return "skipped", "running as root, which reads any file"
    if k == "torn ledger" and (ledger.get("broken") or ledger.get("gaps") or ledger.get("damaged") or ledger.get("unproven")):
        # T-14400: an unproven short cut (exit 3) is a named warning the drill finds, not a clean ledger
        detail = ledger.get("broken") or ("unproven cut(s) named by fm verify-ledger" if ledger.get("unproven")
                                          else "unchained or damaged lines")
        return "found", "fm verify-ledger: " + str(detail)
    try:
        if k in ("torn ledger", "torn journal"):
            with open(path, encoding="utf-8", errors="replace") as fh:
                lines = fh.read().splitlines()
            i = lines.index(CUT) if CUT in lines else -1
            if i >= 0 and i + 1 < len(lines):
                for ln in lines[i + 1:]:
                    json.loads(ln)
                return "healed", "the cut line stands alone and every later line parses"
        elif k == "stale lock" and not os.path.exists(path):
            return "healed", "the lock was cleared"
        elif k == "corrupt state":
            with open(path) as fh:
                json.load(fh)
            return "healed", f"{f['target']} was rewritten whole"
    except (OSError, ValueError):
        pass
    return "missed", "neither fm fsck nor fm verify-ledger named it, and the day didn't heal it"


def drill(seed, faults=3):
    """Run one drill; the report: {ok, seed, faults, crashes, home, replay, checks}."""
    planned = plan(seed, faults)
    kinds = {f["kind"] for f in planned}
    day, saved, checks = Day(), {}, []
    try:
        day.fm("init")
        day.fm("task", "new", "Drill a thing", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step",
               "do it", "--focus")
        day.fm("capture", "a later idea")
        day.fm("capture", "a closed idea")  # T-0003: the dropped-class fault marks it done (T-0002 is the broken lane's)
        for f in planned:
            f["path"] = _target(day, f, kinds)
            f["skipped"] = f["kind"] == "unreadable" and os.geteuid() == 0
        for i, s in enumerate(DAY):
            for f in planned:
                if f["at"] == i and not f["skipped"]:
                    _plant(day, f, saved)
            day.step(s)
        fs = day.fm("fsck", "--json")
        found = json.loads(fs.stdout or "{}").get("findings", [])
        led = day.fm("verify-ledger", "--json")
        try:
            ledger = json.loads(led.stdout or "{}")
        except ValueError:
            ledger = {}
        for f in planned:
            f["verdict"], f["detail"] = _verdict(day, f, found, ledger)
        for path, v in saved.items():  # repair as a person would: permissions back, the corrupt file restored
            if isinstance(v, int):
                os.chmod(path, v)
            elif v is None:
                os.unlink(path)
            else:
                with open(path, "w") as fh:
                    fh.write(v)
        if any(f["verdict"] == "missed" for f in planned):  # a corrupt meta.json hides its project's lanes: fsck
            again = json.loads(day.fm("fsck", "--json").stdout or "{}").get("findings", [])  # again, as a person would
            for f in planned:
                if f["verdict"] == "missed":
                    v, d = _verdict(day, f, again, {})
                    if v == "found":
                        f["verdict"], f["detail"] = v, f"once the rest was repaired, {d}"
        show = day.fm("task", "show", "T-0001")
        checks.append({"check": "the day's task survives the repair", "ok": show.returncode == 0,
                       "detail": (show.stderr or "").strip()[:200]})
        if os.path.exists(day.log):
            with open(day.log, encoding="utf-8", errors="replace") as fh:
                n = fh.read().count(TB)
            if n:
                day.crashes.append(f"hooks.log: {n} traceback{'s' if n != 1 else ''} ({day.log})")
    except Exception as e:  # the drill's own failure is reported, the home kept to look at
        day.crashes.append(f"drill: {type(e).__name__}: {e}")
    ok = not day.crashes and all(x["ok"] for x in checks) and all(
        f.get("verdict") in ("found", "healed", "skipped") for f in planned)
    rep = {"ok": ok, "seed": seed, "faults": [{k: v for k, v in f.items() if k != "skipped"} for f in planned],
           "crashes": day.crashes, "checks": checks, "home": day.home,
           "replay": f"fm drill --seed {seed} --faults {faults}"}
    if ok:
        day.remove()
    return rep


# T-4677: fsck --record: a snapshot's lane paths are folders of the machine that wrote it (gone after a host wipe, and
# on a live machine whenever one is removed), so the rehearsal judges the record alone. Each verb is split on spaces.
RESTORE_CHECKS = (("ledger chain", "verify-ledger"), ("fsck", "fsck --record"), ("readers", "state"),
                  ("readers", "outcomes"))


def restore(name=None):
    """T-2652: a host-wipe rehearsal. An upgrade snapshot (fm rollback's, checked against its manifest) is laid into a
    temp home, and each project's record must read back: its ledger chain verifies, fsck is clean, and fm state and fm
    outcomes run without a traceback. Only read-only verbs run, so a restored meta naming a real repo root writes
    nothing there; the live state is never touched."""
    import tarfile

    from sampo import rollback
    names = rollback._listing()
    name = name or next((s for s in names if not s.startswith(rollback.PRE)), None)
    if name not in names:
        raise ValueError(f"no snapshot named {name}; fm rollback --list shows them" if name else
                         "no snapshot yet: one is taken when Sampo's version changes (fm rollback --list)")
    day, rows = Day(), []
    stage = os.path.join(day.home, "stage")
    try:
        slugs = rollback._stage(os.path.join(rollback._dir(), name), stage, True)
    except (ValueError, OSError, tarfile.TarError) as e:
        rows.append({"project": "(snapshot)", "ok": False, "detail": f"won't unpack: {e}"})
        slugs = {}
    for slug in sorted(slugs):
        shutil.copytree(os.path.join(stage, slug), os.path.join(day.state, "projects", slug))
        bad = []
        for label, verb in RESTORE_CHECKS:
            n = len(day.crashes)
            r = day.fm(*verb.split(), "-p", slug)
            if r.returncode or len(day.crashes) > n:
                last = [ln for ln in ((r.stdout or "") + (r.stderr or "")).splitlines() if ln.strip()][-1:]
                bad.append(f"{label} (fm {verb}, exit {r.returncode}): {last[0].strip()[:160] if last else ''}")
        rows.append({"project": slug, "ok": not bad, "detail": "; ".join(dict.fromkeys(bad))})
    ok = bool(rows) and all(x["ok"] for x in rows)
    rep = {"ok": ok, "snapshot": name, "projects": rows, "home": day.home}
    if ok:
        day.remove()
    return rep


def render_restore(r):
    lines = [f"fm drill --restore: {r['snapshot']}, {len(r['projects'])} project(s) laid into a temp home"]
    lines += [f"  ✓ {x['project']}: ledger chain, fsck, readers" if x["ok"] else f"  ✗ {x['project']}: {x['detail']}"
              for x in r["projects"]]
    lines.append("OK: the snapshot restores and reads back" if r["ok"] else
                 f"FAILED: the temp home is kept for a look: {r['home']}")
    return "\n".join(lines)


def render(r):
    lines = [f"fm drill: seed {r['seed']}, {len(r['faults'])} faults ({r['replay']} replays it)"]
    for f in r["faults"]:
        mark = "✓" if f.get("verdict") in ("found", "healed", "skipped") else "✗"
        lines.append(f"  {mark} {f['kind']:<13} {f.get('verdict', '?'):<7} before step {f['at'] + 1} "
                     f"({DAY[f['at']][0]}): {c.plain(f.get('detail', ''))}")
    for x in r["checks"]:
        lines.append(f"  {'✓' if x['ok'] else '✗'} {x['check']}" + (f": {x['detail']}" if not x["ok"] else ""))
    lines += [f"  ✗ crash: {c.plain(x)}" for x in r["crashes"]]
    lines.append("OK" if r["ok"] else f"FAILED: the temp home is kept for a look: {r['home']}")
    return "\n".join(lines)


# ---------------------------------------------------------------- sampo drill no-lead (T-5771)

NO_LEAD_ENV = "SAMPO_NO_LEAD"  # set to 1: the lead (the main thread's tool calls) is absent; what would ask it records a stop
NO_LEAD_SOURCE = "no-lead"  # the source (and trigger) of a task filed for a stop: the tag the status count reads
NO_LEAD_TOTAL_S = 150 * 60  # seconds both stages (the run, the accept) share: under night's JOB_TIMEOUT (3 h)
LEAD_VERB = re.compile(r"(?i)\b(?:(?:sampo|fm) lane (?:accept|brief|merge|land|train|new|recover|resume|race|pick)|"
                       r"main thread|the lead|by hand|sampo (?:ask|task close))\b")  # a refusal that waits for the lead


def no_lead_active():
    """SAMPO_NO_LEAD=1; core's mirror_env has moved it to FOREMAN_NO_LEAD in a running sampo, so both names count."""
    return "1" in (os.environ.get(NO_LEAD_ENV), os.environ.get("FOREMAN_NO_LEAD"))


_HEX_ID = re.compile(r"\b[0-9a-f]{12,64}\b")  # a state id, a commit or a tree: the same gap whatever hash it names (T-7505)
_ABS_PATH = re.compile(r"(?<!\S)/\S*")  # an absolute path token (a lane, a tmp file): the same gap in another folder


def _norm_reason(reason):
    """One line, ids, hashes, paths and numbers masked: the same gap on another task, hash, folder or night reads the same."""
    norm = _HEX_ID.sub("HEX", _ABS_PATH.sub("PATH", reason or ""))
    norm = re.sub(r"\bT-\d+\b", "T-N", norm)
    norm = re.sub(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{6,}\b", "HEX", norm)  # a random token has both
    norm = re.sub(r"\S*tmp\S*", "TMP", norm)
    norm = re.sub(r"\d+", "N", norm)
    return " ".join(norm.split())


def _stop_key(point, reason):
    """The dedupe key of a gap: a hash of its point and its whole normalized reason (never a cut title, which merged two
    gaps that differ only after the cut)."""
    return "no-lead-gap:" + hashlib.sha256(f"{point}\n{_norm_reason(reason)}".encode()).hexdigest()[:16]


def record_stop(p, point, reason, task=None):
    """{"point", "reason", "new", "task"}: one stop of the lead-less run on the ledger (every sighting), and one open task
    tagged no-lead per distinct gap (a second sighting joins it; a closed one is filed again, under the next generation of
    its key, if the gap returns)."""
    from sampo import eco
    full = c.redact(c.plain(reason or "no reason given"))
    base = _stop_key(point, next((x for x in full.splitlines() if x.strip()), ""))  # T-7504: the stage and the first line
    line = c.fit(" ".join(full.split()), 300)  # one line, defanged: it goes into a task body a model reads
    shown = c.defang(line)
    seen = [x for x in c.load_briefs(p, include_archive=True)
            if re.search(r"(?m)^(?:> ?)?" + re.escape(base), x.section("Raw request"))]  # every generation of the key
    b = next((x for x in seen if x.status not in c.CLOSED), None)
    new = False
    if not b:  # none open: file it (the next generation's key when an earlier one closed: the gap came back)
        key = base if not seen else f"{base}#{len(seen) + 1}"
        b, new = eco.capture_once(
            p, c.defang(c.fit(f"No-lead stop at {point}: {_norm_reason(c.plain(line))}", 110)) +
               f"\n\nThe no-lead drill (sampo drill no-lead) ran with the lead's tool calls forbidden and stopped at "
               f"{point}: {shown}\n\nFix: make this step finish with no lead, or have it decided by a rule or a hook, "
               f"then the drill stops here no more. Seen on {task or 'a headless run'}.\n\n{key}",
            "FEATURE", NO_LEAD_SOURCE, key=key)
    c.log_event(p, "no_lead_stop", task=task or (b.id if b else None),
                data={"point": point, "reason": line, "filed": b.id if b else None, "new": new})
    return {"point": point, "reason": line, "new": new, "task": b.id if b else None}


def pending_lands(p):
    """Tasks a drill's accept left landing (the exit was 0, the task still open) that no later run has checked."""
    pend = {}
    for e in c.ledger_events(p, kinds=("no_lead_land", "no_lead_checked")):  # every month, not the last 400 lines: a busy ledger forgets no land
        if e.get("event") == "no_lead_land":
            pend[e.get("task")] = e
        else:
            pend.pop(e.get("task"), None)
    return [t for t in pend if t]


def lead_stop(p, point, reason, task=None):
    """record_stop when SAMPO_NO_LEAD=1, else None: the call a point that would ask the lead makes before it refuses.
    A failure to record never hides the refusal itself."""
    if not no_lead_active():
        return None
    try:
        return record_stop(p, point, reason, task)
    except Exception:  # noqa: BLE001
        return None


def open_stops(p):
    """The open tasks filed for a no-lead stop: the number the status shows, which falls as each gap is closed."""
    return sum(1 for b in c.load_briefs(p) if b.meta.get("source") == NO_LEAD_SOURCE and b.status not in c.CLOSED)


def status_line(p):
    n = open_stops(p)
    return f"No-lead stops: {n} open (the nightly sampo drill no-lead files each; each closed gap lowers it)" if n else None


def ready_s(p, skip=()):
    """The first unblocked S task the queue would run next (what sampo run would take), or None. skip: ids to pass over.
    T-7504: a task with a no-lead stop still open is passed over too, so a stuck one stops taking a session every night."""
    briefs = c.load_briefs(p)
    by_id = {b.id: b for b in briefs}
    meta = c.read_meta(p)
    pending, autonomy = c.pending_tasks(meta), c.effective_autonomy(p, meta)
    open_stop = {b.id for b in briefs if b.meta.get("source") == NO_LEAD_SOURCE and b.status not in c.CLOSED}
    stuck = {e.get("task") for e in c.ledger_events(p, kinds=("no_lead_stop",))
             if (e.get("data") or {}).get("filed") in open_stop}
    skip = set(skip) | stuck
    return next((b for b in c.work_queue(briefs) if b.tier == "S" and b.status in c.RUNNABLE and b.id not in skip
                 and not c.open_deps(b, by_id) and not c.waits_on_user(b, pending, autonomy, p.root)),
                None)  # T-8848


def _stage_cmd(argv):
    from sampo import serve
    return [sys.executable, serve.FM_BIN, *argv]


def _stage_stopped(proc, descendants):
    """Drain the leader and confirm the original descendants exited within one cleanup allowance.
    Closing the pipes can precede exit. Never signal a PID again after the tree has separated."""
    until = time.monotonic() + 10
    try:
        proc.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        return False
    for pid, ticks in descendants.items():
        while c.same_process(pid, ticks):
            remaining = until - time.monotonic()
            if remaining <= 0:
                return False
            time.sleep(min(0.02, remaining))
    return True


def _run_stage(p, deadline):
    """The default runner: one stage as a child of its own process group, which a timeout kills whole (the run's claude
    sessions with it). deadline (time.monotonic) is shared by both stages: a spent one starts nothing."""
    def run(stage, argv, env):
        left = deadline - time.monotonic()
        if left <= 0:
            return 124, f"{stage} not started: the drill's {NO_LEAD_TOTAL_S // 60} minutes were spent"
        proc = subprocess.Popen(_stage_cmd(argv), cwd=p.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                errors="replace", env=dict(os.environ, **env), stdin=subprocess.DEVNULL,
                                start_new_session=True)
        try:
            so, se = proc.communicate(timeout=left)
        except subprocess.TimeoutExpired:
            # T-7460: the stage's whole tree, not only its group: a process it started with setsid (its own session) is
            # still the stage's and outlived the deadline before. kill_tree walks /proc while the parents live (T-4417)
            descendants = {}
            c.kill_tree(proc.pid, signal.SIGKILL, descendants=descendants)
            outcome = "was killed" if _stage_stopped(proc, descendants) else "cleanup could not be confirmed"
            return 124, f"{stage} ran out of the drill's {NO_LEAD_TOTAL_S // 60} minutes and {outcome}"
        lines = [x for x in (se + "\n" + so).splitlines() if x.strip()]
        return proc.returncode, " / ".join(lines[-2:])
    return run


BUSY_RUN = "another fm run is already working"  # T-7503: the refusal of a run that overlaps another (serve.py)


def no_lead(p, runner=None, task=None, dry=False):
    """{"task", "stops", "ok", "stages", "note"}: one ready S task run with SAMPO_NO_LEAD=1: headless sampo run, then,
    for a lane it left, sampo lane accept (the pilot's review and the land), then the close check. runner(stage, argv,
    env) -> (exit code, last lines) stands in for the subprocess. A stage that fails, or a task still open at the end, is
    a stop: recorded, and filed as a no-lead task once per gap. Each stage's own lead-needing points record theirs too
    (the child runs with the variable set): the close stop is not added on top of one, nor on a blocked task. An accept
    that exits 0 with the task still open is "landed, close unverified" (not ok), noted on the ledger: the next run
    checks that close first and files a stop if it never came."""
    out = {"task": None, "stops": [], "ok": True, "stages": [], "note": ""}
    rechecked = set()
    if not dry:
        for t in pending_lands(p):  # a land an earlier run left in flight: did it close?
            rechecked.add(t)
            b = c.find_brief(p, t)
            if b and b.status not in c.CLOSED:
                out["stops"].append(record_stop(p, "close", f"{t} was accepted by an earlier drill run and landed, but never "
                                                f"closed: the land's close needed a lead", t))
            c.log_event(p, "no_lead_checked", task=t, data={"closed": not (b and b.status not in c.CLOSED)})
    b = c.find_brief(p, task) if task else ready_s(p, skip=rechecked)
    if task and not (b and b.tier == "S" and b.status in c.RUNNABLE):  # an explicit id must be an open S task
        out.update(note=f"{task} is not an open S task", ok=False)
        return out
    if not b:
        out.update(note="no ready S task", ok=not out["stops"])
        return out
    tid = out["task"] = b.id
    if dry:
        out["note"] = f"would run {tid} with {NO_LEAD_ENV}=1"
        return out
    runner = runner or _run_stage(p, time.monotonic() + NO_LEAD_TOTAL_S)
    env, own, started, skipped = {NO_LEAD_ENV: "1"}, [0], c.now(), []  # skipped: stages refused by a run already working (T-7503, T-7504)

    def stop(point, reason):
        own[0] += 1
        out["stops"].append(record_stop(p, point, reason, tid))

    def logged():
        return len(c.ledger_events(p, kinds=("no_lead_stop",), since=started, task=tid))

    before = logged()  # a ledger time is a whole second: an earlier run's stop in this one is not a child's

    def child_stops():  # the stops this task's stages recorded since this run began (a block, an ask): ours are the others
        return logged() - before - own[0]

    def stage(name, argv):
        rc, tail = runner(name, argv, env)
        out["stages"].append({"stage": name, "rc": rc})
        if rc and BUSY_RUN in (tail or ""):  # T-7503: a live run holds the queue: a skip with a note, not a stop; the next run takes it
            skipped.append(name)
            return rc
        if rc and not child_stops():  # a child that recorded its own stop already said why: one gap, one task
            stop(name, tail or f"{name} exited {rc}")
        return rc

    def now():
        return c.find_brief(p, tid)

    def open_(x):
        return bool(x and x.status not in c.CLOSED)

    def left_for_run():  # T-7504: another run holds the queue: this task is its to take, and no stop is filed
        out.update(note=f"{tid} left for the run already working (another fm run is already working)")
        return out

    stage("run", ["run", "--task", tid, "--max", "1", "--wait", "0"])
    if skipped:
        return left_for_run()
    b = now()
    if open_(b) and b.meta.get("lane") and b.status != "blocked" and not out["stops"] and not child_stops():
        if not stage("accept", ["lane", "accept", tid, "--unattended"]):  # a lane awaits the review and the land
            b = now()
            if open_(b):  # the land is queued, not done: neither a success nor yet a stop
                c.log_event(p, "no_lead_land", task=tid, data={"status": b.status})
                out.update(ok=False, note=f"landed, close unverified: {tid} is {b.status}; the next drill run checks it")
                return out
        if skipped:
            return left_for_run()
        b = now()
    if open_(b) and b.status != "blocked" and not out["stops"] and not child_stops():
        stop("close", f"{tid} is {b.status} after the run: nothing closed it without a lead's sampo task finish or "
                      f"sampo lane accept")
    if open_(b) and b.status == "blocked":
        out["note"] = f"{tid} is blocked: the run's own stop says why"
    out["ok"] = not open_(b) and not out["stops"] and not child_stops()
    return out


def render_no_lead(r):
    if not r["task"]:
        return f"no-lead drill: {r['note']}" + "".join(f"\n  ✗ {s['point']}: {s['reason']} -> {s['task'] or 'not filed'}"
                                                       for s in r["stops"])
    lines = [f"no-lead drill: {r['task']} {'closed with no lead' if r['ok'] else 'needed the lead' if r['stops'] else 'not closed yet'}"
             + (f" ({r['note']})" if r["note"] else "")]
    lines += [f"  ✗ {s['point']}: {s['reason']} -> {s['task'] or 'not filed'}{'' if s['new'] else ' (already filed)'}"
              for s in r["stops"]]
    return "\n".join(lines)


def cmd_drill(args):
    from sampo import cli
    if getattr(args, "mode", None) == "no-lead":  # T-5771
        p = cli.resolve(args)
        if getattr(args, "task", None) and not c.find_brief(p, args.task):
            raise cli.UsageError(f"no task {args.task} in {p.slug}")
        r = no_lead(p, task=getattr(args, "task", None), dry=getattr(args, "dry_run", False))
        cli.out(args, r, render_no_lead(r))
        # a stop is a finding, filed: the drill itself worked (0). An explicit task it cannot run is refused (T-7506; T-7504's
        # "a stop is not ok" exit is replaced by this one, see the report)
        return 1 if getattr(args, "task", None) and not r["task"] and not r["stops"] else 0
    if getattr(args, "restore", None) is not None:  # T-2652
        try:
            r = restore(args.restore or None)
        except ValueError as e:
            raise cli.UsageError(str(e)) from None
        cli.out(args, r, render_restore(r))
        return 0 if r["ok"] else 1
    seed = args.seed if args.seed is not None else int(time.time()) % 1_000_000
    try:
        r = drill(seed, args.faults)
    except ValueError as e:
        raise cli.UsageError(str(e)) from None
    cli.out(args, r, render(r))
    return 0 if r["ok"] else 1
