"""Kalevala (T-3050, T-3081): one Rune tower per aspect, run together. Each tower is rune's --tower home
(research/genesis/towers/NAME: its own gen-0, docs and steers); Kalevala's own state, its manifest and its generations,
sits in research/genesis/kalevala. Moons, exam scenarios and the user's steers stay shared at the root."""
import collections
import concurrent.futures
import contextlib
import fcntl
import functools
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time

from sampo import budget
from sampo import killsafe
from sampo import core as c
from sampo import models
from sampo import moonscale
from sampo import rune

FIXED = ("problem solving", "memory", "efficiency")  # the aspects every project gets, open coverage or not
# T-15275: TREE is Sampo's one engine for improving. Kalevala's towers, exams and lineage are switched off: their records stay
# where they are, and sampo kalevala status still reads them. The verbs that start or change a tower refuse; night starts none.
RETIRED = ("TREE is Sampo's one engine for improving (T-15275): Kalevala and Genesis are switched off; their towers, exams "
           "and records stay where they are")
SWITCHED_OFF_VERBS = ("start", "step", "gen", "select", "undo", "pause", "resume")  # T-15593: + pause, resume (they change tower state)


def home(p):
    return os.path.join(rune.root(p), "kalevala")


def _manifest(p):
    return os.path.join(home(p), "manifest.json")


def load(p):
    """The manifest. A damaged one raises (json's ValueError): start never overwrites it from scratch."""
    if not os.path.exists(_manifest(p)):
        return {"towers": {}}
    with open(_manifest(p), encoding="utf-8") as f:
        return json.load(f)


def _save(p, m):
    os.makedirs(home(p), exist_ok=True)
    c.write_atomic(_manifest(p), json.dumps(m, indent=2, sort_keys=True) + "\n")


def tower_name(aspect):
    """A tower name from an aspect: lowercase words joined by '-', at most 24 characters (rune.TOWER_NAME), a letter
    first, never 'root'."""
    s = re.sub(r"[^a-z0-9]+", "-", aspect.lower()).strip("-")[:24].rstrip("-")
    if not rune._valid(s):
        s = ("aspect-" + s).strip("-")[:24].rstrip("-")
    return s


def grown(p):
    """T-3326: the root Frame's grown areas and capabilities (rune.grow, T-2188), in frame order: only an entry whose
    frame_grow event matches its hash, so a hand edit of frame.md never opens a tower."""
    with rune.tower_scope(None):  # the root's Frame, whatever tower a caller had set
        entries = rune.frame(p)
        logged = rune._grown(p) if entries else {}
    return [e["name"] for e in entries if e["kind"] in ("area", "capability") and logged.get(e["id"]) == e["hash"]]


def aspects(p):
    """[(aspect, name)]: each coverage.md area with open coverage (an empty cell or an idea), then the fixed three, then
    the root Frame's grown areas and capabilities (T-3326). The first aspect to a name keeps it; a later one with the
    same name is left out."""
    cov = rune.coverage(p, rune._doc(rune.root(p), "coverage.md"))
    names = [r["area"] for r in cov["rows"] if r["empty"] or r["ideas"]]
    out, taken = [], set()
    for aspect in names + list(FIXED) + grown(p):
        name = tower_name(aspect)
        if name not in taken:
            taken.add(name)
            out.append((aspect, name))
    return out


def tower_rows(p):
    """Each opened tower: its aspect, whether its gen-0 still matches its seal, and its generation and verdicts."""
    info = {r["name"]: r for r in rune.towers(p)}
    out = []
    for name, t in sorted(load(p)["towers"].items()):
        if not rune._valid(name):  # a hand-edited name: skipped, as rune.towers skips such dirs (T-3266)
            continue
        with rune.tower_scope(name):
            sealed = rune.sealed(p) == ""
        r = info.get(name, {})
        out.append({"name": name, "aspect": t["aspect"], "sealed": sealed, "generation": r.get("generation"),
                    "select": r.get("select"), "drift": r.get("drift"), "paused": t.get("paused"),
                    "restarted": t.get("restarted")})
    return out


def start(p, depth=None):
    """Open a tower for each aspect that has none yet: its gen-0 is the root's sealed gen-0 plus the aspect. depth (T-5018)
    is recorded in the manifest: 1 opens one genesis (the first aspect, Rune), 2 is today's Kalevala, below 1 is refused;
    depths above 2 tick the level stack. None keeps the recorded depth (2 on a first start); lowering it over open towers is refused."""
    if depth is not None and (isinstance(depth, bool) or not isinstance(depth, int) or depth < 1):
        raise ValueError(f"depth must be a whole number of 1 or more, not {depth!r}")
    if depth is not None:
        from sampo import kalevala_levels
        if depth > kalevala_levels.MAX_DEPTH:
            raise ValueError(f"depth must be at most {kalevala_levels.MAX_DEPTH}")
    bad = rune.sealed(p)
    if bad:  # the root's gen-0 comes first; every tower's gen-0 extends it
        raise ValueError(f"the root gen-0 isn't sealed ({bad}): fm genesis init --file GEN0 first")
    opened, skipped = _open(p, depth=depth)
    return {"towers": tower_rows(p), "opened": opened, "skipped": skipped}


BIRTHS_MAX = 2  # T-3326: towers a generation opens by itself for new Frame areas; the rest wait for the next one


def _open(p, limit=None, depth=None):
    """Open a tower for each aspect with none, at most `limit` (None: all): (opened names, skipped names). The root's
    gen-0 must be sealed (the caller checks). rune.init takes its own lock, so this runs outside the manifest's."""
    with open(os.path.join(rune.root(p), "gen-0.md"), "rb") as f:
        root = f.read()
    with c.lock(p.dir):
        m = load(p)
        if depth is None:
            depth = m.get("depth", 2)
        elif m["towers"] and depth < m.get("depth", 2):
            raise ValueError(f"depth {depth} is below the recorded depth {m.get('depth', 2)} and {len(m['towers'])} "
                             "tower(s) are open: the depth stays")
        m["depth"] = depth
        _save(p, m)
    opened, skipped = [], []
    for aspect, name in aspects(p):
        if depth == 1 and (opened or load(p)["towers"]):  # one genesis: a tower already open is the one
            break
        if name in load(p)["towers"]:
            skipped.append(name)
            continue
        if limit is not None and len(opened) >= limit:
            break
        gen0 = root + f"\n## Aspect\n{aspect}: this tower's focus; its generations work this aspect's gaps first.\n".encode()
        with rune.tower_scope(name):  # rune.init takes its own lock, so it runs outside ours
            rune.init(p, gen0)
        with c.lock(p.dir):
            m = load(p)
            m["towers"][name] = {"aspect": aspect}
            _save(p, m)
        opened.append(name)
    return opened, skipped


def _births(p):
    """T-3326: before a generation is set, open towers for aspects that have none (the root Frame's grown areas and
    capabilities), at most BIRTHS_MAX, each a 'birth' act whose undo pauses it. None while the root gen-0 isn't sealed or
    the parent gen waits for its select (gen refuses then, and a refused gen opens nothing)."""
    if rune.sealed(p):
        return []
    done = load(p).get("gens", {})
    n = max((int(k) for k in done), default=0) + 1
    if n > 1 and "verdict" not in done[str(n - 1)]:
        return []
    born, _ = _open(p, BIRTHS_MAX)
    aspect = {name: t["aspect"] for name, t in load(p)["towers"].items()}
    for name in born:
        _act(p, "birth", name, f"a new Frame category with no tower: {aspect.get(name, name)}",
             undo=f"sampo kalevala pause {name}", gen=n)
    return born


FEATURE = "kalevala"  # Kalevala's own budget line: each tower step is charged here, its share of the day cap
EST_JOB = 0.25  # USD per tower step until the feature has its own recent runs (budget.estimate)
MAX_STEPS = 200  # the manifest's step log keeps the newest this many
JOB_TIMEOUT = 3 * 3600  # one genesis step, as night.py's jobs
SAME_STAGE_RUNS = 3  # T-3265: a tower whose stage stays put after this many ran rounds in a row is paused, not spun
SEEN_MAX = 32  # T-3265 round 3: the states a tower's revisit check keeps, the newest this many
IDLE_S = 30  # T-3265 round 3: a round that spends nothing waits this long before the next one (night's deadline caps it)
JOB_VERBS = {"spec": False, "seed": True, "select": True,  # the stages run as jobs; True: the CLI takes a generation
             "drift": True, "review": True, "sweep": True}  # T-3843 review: verbs of their own, so jobs too


class Busy(RuntimeError):
    """A tower's step is already running: its lock is held."""


@contextlib.contextmanager
def tower_lock(p, name):
    """One step per tower at a time: a non-blocking flock on the tower's lock file under Kalevala's home."""
    os.makedirs(home(p), exist_ok=True)
    with open(os.path.join(home(p), f"{name}.lock"), "a", opener=c.lock_opener) as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Busy(name) from None
        yield


def _claims(p):
    """T-3333: the fleet's claims for this project, or None without FOREMAN_CLAIMS_REMOTE (an origin alone isn't
    enough: a read-only clone would fence every tower): then Kalevala is single-machine, as before."""
    from sampo import claims
    if not os.environ.get("FOREMAN_CLAIMS_REMOTE") or c.read_meta(p).get("sensitive"):  # T-10346: nothing of a sensitive project's goes to a remote
        return None
    return claims.Claims(c.main_view(p).root)


def _held_path(p):
    return os.path.join(home(p), "claims-held.json")


def _lease_cache(p):
    """{tower: epoch its last claim here ran to}: what an offline machine may still step on."""
    try:
        with open(_held_path(p), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _remember(p, name, until):
    os.makedirs(home(p), exist_ok=True)
    with c.lock(home(p)):  # the renewal thread and the round both write it
        h = _lease_cache(p)
        if until is None:
            h.pop(name, None)
        else:
            h[name] = until
        c.write_atomic(_held_path(p), json.dumps(h, sort_keys=True))


RENEW_TICK = 600  # seconds between renewals of the claims a running job holds (the TTL is 30 min)


@contextlib.contextmanager
def _renewing(p, cl, names):
    """While jobs run, keep their tower claims alive; when they end, release them (a genesis job can outlast the TTL)."""
    from sampo import claims
    stop = threading.Event()

    def beat():
        while not stop.wait(RENEW_TICK):
            try:
                r = cl.renew(force=True)
            except Exception:  # a failed renewal must not kill the job; the TTL then decides
                continue
            for key in r.get("keys", []):
                _remember(p, key.split(":", 1)[-1], time.time() + claims.TTL)
    t = threading.Thread(target=beat, daemon=True)
    t.start()
    try:
        yield
    finally:
        stop.set()
        t.join()
        for n in names:
            cl.release(f"tower:{n}")
            _remember(p, n, None)


def _theirs(p, cl, rows):
    """Only the holder steps and watches a tower (T-3333): the rows this machine may work on, and the fenced rest
    [{tower, status held|offline, holder?}]. Offline: only a tower whose claim this machine holds and hasn't seen
    expire. A live claim of another session on this machine fences the tower too (T-3320): a resumed session with a
    new id waits out the claim's TTL."""
    now = time.time()
    lst = cl.list(now)
    held = _lease_cache(p)
    keep, fenced = [], []
    for r in rows:
        n = r["name"]
        if lst is None:
            if held.get(n, 0) > now:
                keep.append(r)
            else:
                fenced.append({"tower": n, "status": "offline"})
            continue
        e = next((x for x in lst if x["key"] == f"tower:{n}" and not x["expired"]), None)
        if e and (e["machine"] != cl.me["id"] or e.get("session") != cl.session):
            fenced.append({"tower": n, "status": "held", "holder": e["machine"], "holder_name": e.get("name")})
            _remember(p, n, None)
        else:
            keep.append(r)
    return keep, fenced


def _take(p, cl, n):
    """Claim a tower before its job: None when this machine holds it, else the fenced row."""
    from sampo import claims
    r = cl.take(f"tower:{n}")
    if r["result"] == "taken":
        _remember(p, n, time.time() + claims.TTL)
        return None
    if r["result"] == "held":
        by = r.get("by") or {}
        _remember(p, n, None)
        return {"tower": n, "status": "held", "holder": by.get("machine"), "holder_name": by.get("name")}
    if r["result"] == "offline" and _lease_cache(p).get(n, 0) > time.time():
        return None
    return {"tower": n, "status": "offline" if r["result"] == "offline" else r["result"]}


DECIDE_WAIT = 30.0  # seconds a step waits for another step's decision on one tower before it skips that tower as busy


@contextlib.contextmanager
def _decide_lock(p, name):
    """One tower's decide-and-act at a time: a flock on its own file, polled to a deadline as c.lock does, apart from
    the project lock (the acts take that) and from tower_lock (held for a job's hours). Other towers don't wait on
    it. Raises Busy past DECIDE_WAIT, or when the filesystem refuses the lock (ENOLCK)."""
    os.makedirs(home(p), exist_ok=True)
    deadline = time.monotonic() + DECIDE_WAIT
    with open(os.path.join(home(p), f"{name}.decide.lock"), "a", opener=c.lock_opener) as f:
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise Busy(name) from None
                time.sleep(0.02)
            except OSError:  # ENOLCK on NFS: no lock to be had
                raise Busy(name) from None
        yield


def order(rows):
    """Stalled first (its restart goes first), then thinnest first (the lowest generation, then the name), then the
    stuck: a tower whose exam hasn't moved in two generations is last, so its slot goes to one that improves."""
    def rank(r):
        return (0 if r.get("state") == "stalled" else 2 if r.get("stuck") else 1, r.get("generation") or 0, r["name"])
    return [r["name"] for r in sorted(rows, key=rank)]


def _claude_on(p):
    """T-5584: the user's claude_bench for the tower's project p (this process's project when none is given)."""
    return models.open_here() if p is None else models.claude_on(p)


def job_argv(name, st, p=None):
    """The genesis job for a tower's next step, or None when its command isn't one a job runs (a put, a build). The
    command names the generation: seed N writes gen-N/seed.md (gen 1 too, from gen-0 alone: T-3212), select N judges gen N."""
    tok = st["command"].split()
    if len(tok) < 3 or tok[1] != "genesis" or tok[2] not in JOB_VERBS:  # rune's commands: the CLI name, then genesis
        return None
    gen1 = tok[2] == "seed" and len(tok) > 3 and tok[3] == "1"  # T-3212: gen 1's seed is built from gen-0 alone, no Claude call
    if tok[2] == "seed" and not gen1 and not _claude_on(p):  # T-5584: a seed's cold read is a Claude call; it waits like the session did
        return None
    argv = [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "genesis", tok[2]]
    if JOB_VERBS[tok[2]]:
        if len(tok) < 4 or not tok[3].isdigit():
            return None
        argv.append(tok[3])
    return argv + ["--tower", name]


# T-3843: the steps no job runs, each one headless Claude session on the cheapest model that does it well: reasoning
# (the seed a generation climbs from, its critique, the final report) on Opus, the rest on Sonnet. A build is the
# queue's work (its briefs are tasks); fatal, stopped and done steps wait for a person.
SESSION_MODELS = {"seed": "opus", "critique": "opus", "report": "opus", "predict": "sonnet", "mission": "sonnet",
                  "intake": "sonnet", "gap map": "sonnet", "blind spots": "sonnet"}  # confirm is always 'blocked'
SESSION_USD = {"opus": 8.0, "sonnet": 4.0}  # --max-budget-usd a session; one that dies past it is booked at it
SESSION_K = 4  # sessions a round, whatever the local model slots (API-bound): bounds a round's spend between share checks
SESSION_MEAN, SESSION_DAYS = 20, 7  # the recorded sessions a round's estimate averages: the newest this many, this many days back
SESSION_TIMEOUT = 3600
NO_EDIT = "Edit,Write,MultiEdit,NotebookEdit"  # documents go through sampo genesis put; code is never a tower's to edit
HELD_AFTER, HELD_H = 2, 6  # a step that failed this many times in a row waits this many hours before one more try


# T-4949: a session's Bash is `sampo genesis` alone, and what its stage's own step names besides: under dontAsk a command
# with no rule is refused, and the step never advances
SESSION_RUNS = {"mission": ("sampo mission", "sampo ideas"), "intake": ("sampo intake --source genesis",),
                "blind spots": ("sampo decide",)}


def _session_runs(stage):
    return ("sampo genesis",) + SESSION_RUNS.get(stage, ())


def session_prompt(name, st):
    """T-3843: what a tower's session does: the one step rune.step names, through sampo genesis --tower, then stop."""
    def here(text):  # rune writes the verbs as fm; the allow rules name sampo (T-4949)
        text = re.sub(r"\b(?:fm|sampo) (?=(?:genesis|mission|ideas|intake|decide|evolve)\b)", "sampo ", text)
        return re.sub(r"\bsampo genesis\b(?! --tower)", f"sampo genesis --tower {name}", text)
    return (f"You are the main thread of Kalevala tower `{name}` (one Genesis tower of this Sampo project) for exactly one "
            f"step. Its next step is {st['stage']} of generation {st['gen']}: {here(st['action'])}. The command that files it: "
            f"`{here(st['command'])}`.\nThe only commands that run here are {', '.join(f'`{x}`' for x in _session_runs(st['stage']))}: "
            "leave out any other the step names.\nFirst read what the step builds on: `sampo genesis --tower {name} step`, the tower's gen-0.md and "
            f"spec.md, and its earlier generations under research/genesis/towers/{name}/.\nDo that one step as well as it "
            "can be done and nothing else. File each document by piping it on stdin with Bash, a heredoc: "
            f"`sampo genesis --tower {name} put <name> --file - <<'EOF'` ... `EOF`; never "
            "write the repo or the state folder, never edit code, run test suites, focus, finish or close tasks, or touch "
            f"another tower. Stop once `sampo genesis --tower {name} step` names a later step, and reply with one line: "
            "what you filed.")


def session_argv(name, st, p=None):
    """T-3843: a tower's next step that no job runs (gen-1's seed, a Mission, its intake, a critique, ...) as one
    headless session with no file-editing tools, a spend cap, and Bash only for `sampo genesis` and its stage's own verbs
    (SESSION_RUNS; every other command and write is refused with no prompt under dontAsk, and only the user's own
    settings are read), or None (a job's step, a build, or a step that can't go on)."""
    model = SESSION_MODELS.get(st["stage"])
    if not model or st.get("kind") != "ok" or job_argv(name, st, p):
        return None
    if not _claude_on(p):  # T-5584: no Claude session starts while claude_bench is off; the tower waits its step
        return None
    return ["claude", "-p", session_prompt(name, st), "--model", model, "--output-format", "json",
            "--setting-sources", "user", "--permission-mode", "dontAsk", "--tools", "Bash,Read,Grep,Glob",
            "--disallowedTools", NO_EDIT, "--max-budget-usd", f"{SESSION_USD[model]:g}",
            "--allowedTools", *(f"Bash({x}:*)" for x in _session_runs(st["stage"])), "Read", "Grep", "Glob"]  # last: it takes a list


def session_est(stage):
    """T-3843 review: what a round sizes one more session at this stage at: the mean of the newest recorded sessions on
    its model (booked under FEATURE as '<tower> session <stage>'), else its own cap (SESSION_USD), the most it can cost.
    Not EST_JOB: a session costs dollars, a job cents, and sizing both alike let 1 USD left start four Opus sessions."""
    model = SESSION_MODELS[stage]
    spent = [float(e["usd"]) for e in budget.ledger(SESSION_DAYS) if e.get("feature") == FEATURE and (e.get("usd") or 0) > 0
             and SESSION_MODELS.get(str(e.get("detail") or "").partition(" session ")[2]) == model][-SESSION_MEAN:]
    return round(sum(spent) / len(spent), 4) if spent else SESSION_USD[model]


def _why_not(st, p=None):
    """T-3843 review: why a tower's step starts nothing this round, said on its row."""
    if st.get("kind") != "ok":
        cmd = st.get("command") or ""
        model = f" ({cmd})" if st.get("kind") == "blocked" and "--model" in cmd else ""
        return f"its step is {st.get('kind')}: {c.fit(st.get('action') or '', 120)}{model}"
    if st["stage"] == "build":
        return f"a build: its task waits in the queue ({st.get('command')})"
    if st["stage"] in SESSION_MODELS and not _claude_on(p):  # T-5584; a seed's job waits on its cold read the same way
        return (f"a {st['stage']} step calls a Claude model (a session, or a seed's cold read), and claude_bench is off: "
                f"the user turns it on with {models.CLAUDE_GATE}")
    return f"no job or session runs a {st['stage']} step"


def _held_why(m, name, stage, now=None, gen=None):
    """T-3843: why a tower sits out this round: its step failed HELD_AFTER times in a row at this stage (and generation,
    when given; kept per tower in the manifest, so a long step log rolling over never frees it), the newest under HELD_H
    hours ago; '' else."""
    f = (m.get("fails") or {}).get(name) or {}
    if f.get("stage") != stage or (gen is not None and f.get("gen") != gen) or int(f.get("n") or 0) < HELD_AFTER:
        return ""
    at = c.parse_ts(f.get("at"))
    if at and (now or time.time()) - at.timestamp() >= HELD_H * 3600:
        return ""
    return f"its {stage} step failed {f['n']} times in a row: {f.get('why') or 'no reason kept'}"


def _count_fails(m, done):
    """The per-tower run of failures _held_why reads: a failed step adds one (same stage and generation) or starts at
    one; a step that ran clears it."""
    fails = m.setdefault("fails", {})
    for r in done:
        if r["status"] == "ran":
            fails.pop(r["tower"], None)
        elif r["status"] == "failed":
            f = fails.get(r["tower"]) or {}
            same = f.get("stage") == r["stage"] and f.get("gen") == r.get("gen")
            fails[r["tower"]] = {"stage": r["stage"], "gen": r.get("gen"), "n": int(f.get("n") or 0) + 1 if same else 1,
                                 "at": r["at"], "why": r.get("why") or f"exit {r['rc']}"}


def plan(names, slots, fit):
    """(run now, queued, K): the first `fit` towers run, the rest wait; at most `slots` run at once."""
    if names and fit < 1:
        raise budget.BudgetError("kalevala: today's share of the budget is spent, no tower step fits; "
                                 "or raise it: fm budget set --day N --because \"<why>\"")
    run = names[:max(fit, 0)]
    return run, names[len(run):], min(max(slots, 1), len(run))


def _live(p):
    from sampo import kalevala_setups
    setup = kalevala_setups.live(p, 1)
    return setup["knobs"] if setup.get("parent") else {}


def share(p=None):
    """A live setup can lower the default half of the effective day cap."""
    fraction = _live(p).get("share", .5) if p is not None else .5
    return budget.effective()[0]["day"] * fraction


def spent_today():
    return round(sum(budget.charged(e) for e in budget.ledger(limit=None) if e.get("feature") == FEATURE), 4)


def _slots(p):
    prof = moonscale._local(bool(c.read_meta(p).get("sensitive")))
    return max(int(prof.get("slots") or 1), 1) if prof else 1


def _stage(p, name):
    """The tower's next action (rune.step, read-only), read with the tower's home in place."""
    with rune.tower_scope(name):
        st = rune.step(p)
        cmd = st.get("command") or ""
        if (st.get("kind") == "blocked" and cmd.split()[1:3] == ["exam", "run"] and "--model" not in cmd
                and (model := _live(p).get("stage_model"))):
            # The exam remains blocked. Name the intended model without authorizing a call.
            st = dict(st, command=f"{cmd} --model {model}")
        return st


def _spawn(argv, cwd, env, timeout):
    """(exit code, stdout, stderr) of a child that leads its own session, so a cut at timeout kills its children too:
    a claude -p under genesis would otherwise keep spending after the deadline (T-3265). A cut raises TimeoutExpired."""
    if argv[0] == "claude":  # T-5584: the backstop behind session_argv: no claude child starts with the switch off
        models.gate_here("a kalevala session (claude -p)")
    proc = subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            killsafe.killpg(proc.pid, signal.SIGKILL)  # the group: the job and every child it started (unreaped, so pid is ours)
        except ProcessLookupError:  # the group has ended already
            pass
        try:
            proc.communicate(timeout=10)  # reap it and drain the pipes; a child that escaped the group can't hold this
        except subprocess.TimeoutExpired:  # ponytail: bounded wait, a child that escaped the group is left running
            pass
        raise
    return proc.returncode, out, err


UNKNOWN = "unknown"  # a session's cost that nobody told, in place of its USD


def _run(argv, cwd, env, timeout=JOB_TIMEOUT):
    """(exit code, a failure's last output lines, USD or None): T-3841, 26 towers failed with only 'rc 1' kept and
    nobody saw why. T-3843: a session's --output-format json result gives its cost and, failed, its reason.
    timeout: the night's deadline cuts a job short of JOB_TIMEOUT and a session short of SESSION_TIMEOUT (T-3265). A
    cut job raises TimeoutExpired; a cut session returns UNKNOWN, as one whose result names no cost (it may have spent up to
    its cap, which _job books as assumed)."""
    session = argv[0] == "claude"
    limit = min(timeout, SESSION_TIMEOUT) if session else timeout
    try:
        rc, out, err = _spawn(argv, cwd, env, limit)
    except subprocess.TimeoutExpired:
        if not session:
            raise
        return -1, f"timed out after {limit:.0f} s", UNKNOWN
    tail = [ln for x in (out, err) for ln in (x or "").strip().splitlines()[-2:]]  # a reason on either stream
    usd = None
    if session:
        try:
            res = json.loads(out)
            usd = UNKNOWN if res.get("total_cost_usd") is None else float(res["total_cost_usd"])
            rc = rc or (1 if res.get("is_error") else 0)
            tail = [str(res.get("result") or "")[-300:]] if rc else tail
        except (ValueError, TypeError, AttributeError):
            usd = UNKNOWN  # no result to read its cost from: never nothing
    return rc, "" if rc == 0 else " | ".join(tail), usd


def _held(p, name):
    try:
        with tower_lock(p, name):
            return False
    except Busy:
        return True


def _headroom(p, runnable, k, sessions=None):
    """(USD per job step, run now, queued, K): the least that Kalevala's share, the day's cap and this command's cap
    leave, spent tower by tower in order, each on its own step: a job at the recent job estimate, a session (`sessions`:
    {tower: USD}, from session_est) at its own, and at most min(slots, SESSION_K) sessions a round. A step that doesn't
    fit waits and a cheaper one behind it may still run, so a round never starts more than the share covers."""
    est = budget.estimate(FEATURE, 1, EST_JOB)
    cur, _ = budget.effective(p)
    left = min(share(p) - spent_today(), cur["day"] - budget.spent()[0], cur["run"] - budget.RUN["usd"])
    slots, sessions = max(k or _slots(p), 1), sessions or {}
    fit, wave = [], 0
    for n in runnable:
        need = sessions.get(n, est)
        if need > left or (n in sessions and wave >= min(slots, SESSION_K)):
            continue
        fit.append(n)
        left -= need
        wave += n in sessions
    if runnable and not fit:
        raise budget.BudgetError("kalevala: today's share of the budget is spent, no tower step fits (the cheapest is "
                                 f"sized at ${min(sessions.get(n, est) for n in runnable):.2f}, ${max(left, 0):.2f} "
                                 "is left); or raise it: fm budget set --day N --because \"<why>\"")
    run, _, width = plan(fit, slots, len(fit))
    return est, run, [n for n in runnable if n not in run], width


def _job(p, name, st, argv, env, runner):
    at = c.now()
    if argv[0] == "claude":  # T-3843: its own session, never nested in the caller's; no drive continues, no dialog asks
        from sampo import breaker, session
        env = dict({k: v for k, v in env.items() if k not in session._NESTED}, FOREMAN_DRIVE_TASK=f"kalevala-{name}",
                   **c.CLAUDE_WORKER_ENV)
        env = breaker.child_context(env)  # T-14151: a routed local model router is not a 1M-context model
    try:
        if argv[0] == "claude":
            from sampo import plugins
            argv = [*argv, *plugins.restrict_repo_settings(p.root)]
        got = runner(argv, p.root, env)  # an exit code, or (exit code, why), or (exit code, why, USD)
        rc, why, usd = (tuple(got) + ("", None))[:3] if isinstance(got, tuple) else (got, "", None)
    except BaseException as e:  # a timeout or a missing interpreter fails this tower's step; the others go on
        rc, why, usd = -1, f"{type(e).__name__}: {e}", None
        if isinstance(e, subprocess.TimeoutExpired) or not isinstance(e, Exception):  # killed with its children: what they spent is in no row
            budget.record(FEATURE, runs=0, project=p.slug, detail=f"{name} {st['stage']} (stopped: cost unknown)",
                          assumed=budget.assume(None, FEATURE, EST_JOB, argv))
        if not isinstance(e, Exception):  # ^C ends the round
            raise
    if usd:  # a session's own spend; a job's child charges its own under FEATURE
        usd = None if usd == UNKNOWN else usd
        budget.record(FEATURE, usd=usd, runs=0, project=p.slug, detail=f"{name} session {st['stage']}",
                      assumed=budget.assume(usd, FEATURE, EST_JOB, argv))
    row = {"tower": name, "stage": st["stage"], "gen": st["gen"], "status": "ran" if rc == 0 else "failed", "rc": rc,
           "at": at}
    return dict(row, why=c.fit(c.redact(c.plain(why)), 300)) if rc and why else row  # redacted: it lands in the manifest


def _key(st):
    """A tower's state for the revisit check: its stage, generation and the command that runs it."""
    return f"{st['stage']}|{st['gen']}|{st['command']}"


def _progress(p, name, before):
    """T-3265: a ran round that ends in a state the tower already held is no progress: its job exited 0 and left the
    tower where it was, or back where it was, so the next round would spend the same money on the same no-op. Round 3:
    the test is on every state seen, not the last one, so A→B→A pauses as A→A does. Only the job stages (spec, seed,
    select) run as jobs, so a tower moving through its missions or builds never counts. SAME_STAGE_RUNS in a row pause
    it; the pause clears the count and the seen states, so the tower starts fresh after fm kalevala resume."""
    with c.lock(p.dir):  # the stage is read under the lock, as every stage read in a round is
        after = _stage(p, name)
        m = load(p)
        t = m["towers"][name]
        seen = t.get("seen", []) + [_key(before)]
        same = t.get("same", 0) + 1 if _key(after) in seen else 0
        if same >= SAME_STAGE_RUNS:
            t["same"], t["seen"] = 0, []
        else:
            t["same"], t["seen"] = same, (seen + [_key(after)])[-SEEN_MAX:]
        _save(p, m)
    if same >= SAME_STAGE_RUNS:
        pause(p, f"no progress: {same} ran rounds in a row ended in a stage the tower already held "
                 f"({after['stage']} gen {after['gen']}); fm kalevala resume --tower {name} after a fix", name)


def _finish_stack(p, pending, deadline):
    """Complete the journal before starting another tower round, including after a crash in a higher level."""
    from sampo import kalevala_journal as journal, kalevala_stack as stack, levelcache
    rnd = pending["round"]
    journal.append(p, pending)
    out = stack.tick(p, rnd, deadline=deadline, base=pending["budget"])
    # The stack records graded pairs and decisions before returning. Rebuild missing summaries from that
    # durable record if the process died between the two appends. A timed-out unstarted tick stays pending.
    for r in stack.journal(p):
        if r.get("round") == rnd:
            journal.append(p, {"round": rnd, "level": r["level"], "at": r["at"], "session": r.get("session"),
                               "chosen": r["chosen"], "units": len(r["candidates"]), "budget": r["budget"],
                               "spent": r["spend"], "cache_hits": r["hits"], "wall": r["wall"], "local": r["local"]})
    last = journal.resume_point(p)
    with c.lock(p.dir):
        m = load(p)
        if any(levelcache.due(i - 1, rnd) and last.get(i, 0) < rnd for i in range(2, m["depth"] + 1)):
            return out
        if (m.get("pending_depth") or {}).get("round") == rnd:
            del m["pending_depth"]
            _save(p, m)
    return out


def step(p, k=None, runner=None, dry_run=False, deadline=None):
    m = load(p)
    if dry_run or m.get("halted") or m.get("depth", 2) < 3:
        return _step(p, k, runner, dry_run, deadline)
    # Only one depth round can own the pending tick. This lock is independent of the project writer lock.
    with c.lock(home(p), timeout=0):
        if pending := load(p).get("pending_depth"):
            _finish_stack(p, pending, deadline)
            if load(p).get("pending_depth"):
                raise budget.BudgetError("Kalevala stack deadline reached, the unfinished tick remains pending")
        return _step(p, k, runner, dry_run, deadline)


def _step(p, k, runner, dry_run, deadline):
    """Each opened tower's next genesis step as a job: at most K at once, one step per tower at a time, inside
    Kalevala's share of the day's budget. Towers past the share wait, thinnest first. The round goes in the manifest.
    deadline (time.monotonic seconds, night's wall-clock cap): a job is cut at it, never past JOB_TIMEOUT."""
    initial = load(p)
    depth = initial.get("depth", 2)
    if depth >= 3 and not dry_run:
        started, charged = time.monotonic(), spent_today()
    halt = initial.get("halted")  # the user's pause: no round starts until fm kalevala resume
    if halt:
        return {"halted": halt, "dry_run": dry_run, "k": 0, "est": 0.0, "share": round(share(p), 4),
                "spent": spent_today(), "results": [], "queued": [], "rounds": load(p).get("rounds", 0)}
    live_limit = _live(p).get("k") if k is None else None
    if live_limit:
        k = min(live_limit, _slots(p))
    limit = JOB_TIMEOUT if deadline is None else min(JOB_TIMEOUT, max(deadline - time.monotonic(), 1.0))
    runner = runner or functools.partial(_run, timeout=limit)
    budget.check(FEATURE, EST_JOB)  # the day and per-command caps still hold for Kalevala
    env = dict(os.environ, FOREMAN_NO_BACKGROUND="1", FOREMAN_TOWER_READONLY_EXAM="1", FOREMAN_SPEND_AS=FEATURE)
    allrows = watch(p)["towers"]
    rows = [r for r in allrows if not r.get("error")]  # an unreadable tower sits out and is listed as skipped
    cl, fenced, later = (None if dry_run else _claims(p)), [], []
    if cl:  # T-3333: only a tower's holder watches and steps it; a machine claims at most K towers a round
        rows, fenced = _theirs(p, cl, rows)
        mine = []
        for n in order(rows):
            if len(mine) >= (k or len(rows)):
                later.append(n)  # left for the fleet's other machines
            elif f := _take(p, cl, n):  # lost the claim race: another machine steps it
                fenced.append(f)
            else:
                mine.append(n)
        rows = [r for r in rows if r["name"] in mine]
    byrow = {r["name"]: r for r in rows}
    sat = {} if dry_run else _decide(p, rows)  # Väinämöinen's acts before any job; a dry run acts on nothing
    with contextlib.ExitStack() as held:  # hold the tower locks and one reservation until all jobs finish
        if cl:  # the claims last as long as the round: renewed while jobs run, released at its end
            held.enter_context(_renewing(p, cl, mine))
        with c.lock(p.dir):  # select the steps and reserve their share together
            names = order(rows)
            stages = {n: _stage(p, n) for n in names}
            argvs = {n: job_argv(n, stages[n], p) or session_argv(n, stages[n], p) for n in names}  # T-3843: or a session
            m0 = load(p)
            hold = {n: w for n in names if argvs[n] and (w := _held_why(m0, n, stages[n]["stage"], gen=stages[n]["gen"]))}
            runnable = [n for n in names if argvs[n] and stages[n]["kind"] == "ok" and n not in sat and n not in hold]
            at = c.now()
            skipped = [dict({"tower": n, "stage": stages[n]["stage"], "status": sat.get(n, "skipped"), "rc": None,
                             "at": at}, **({} if n in sat or argvs[n] else {"why": _why_not(stages[n], p)}))
                       for n in names if n not in runnable and n not in hold]
            skipped += [{"tower": n, "stage": stages[n]["stage"], "status": "held", "rc": None, "at": at, "why": w}
                        for n, w in hold.items()]
            skipped += [{"tower": r["name"], "stage": "?", "status": "unreadable", "rc": None, "at": at,
                         "error": r["error"]} for r in allrows if r.get("error")]
            sess = {n: session_est(stages[n]["stage"]) for n in runnable if argvs[n][0] == "claude"}  # T-3843 review
            est, run, queued, width = _headroom(p, runnable, k, sess)  # a session is sized at its own cost, one wave a round
            if live_limit:
                run, queued = run[:k], run[k:] + queued
            slotted = [n for n in queued if byrow[n]["stuck"]]  # a stuck tower's slot goes to one that improves
            if dry_run:
                results = [{"tower": n, "stage": stages[n]["stage"], "status": "planned"} for n in run]
                projection = []
                if depth >= 3:
                    from sampo import kalevala_stack
                    projection = kalevala_stack.tick(p, m0.get("rounds", 0) + 1, dry_run=True, base=share(p))
                return {"dry_run": True, "projection": projection, "k": width, "est": est, "share": round(share(p), 4), "spent": spent_today(),
                        "results": results + skipped, "queued": queued, "rounds": load(p).get("rounds", 0)}
            busy, ready, named = [], [], {}
            for n in run:
                try:
                    held.enter_context(tower_lock(p, n))
                except Busy:
                    busy.append(n)
                    continue
                ready.append(n)
            if ready:
                # Only actual charges belong in spend.jsonl. A crash releases the reservation with the lock.
                # A reservation for each tower, which its job alone names: a session is told what the contract has left beside
                # the others, a genesis job spends nothing itself (admit's parent). A tower the contract has no room for waits.
                part, why = share(p), None
                for n in list(ready):
                    try:
                        named[n] = held.enter_context(budget.reserve_group(
                            FEATURE, p.slug, sess.get(n, est), day_share=part, cap=budget.argv_cap(argvs[n]) if n in sess else None,
                            parent=n not in sess))
                        argvs[n] = budget.limited(argvs[n], named[n].cap)
                    except budget.ContractHeld as e:
                        why = e
                        ready.remove(n)
                        busy.append(n)
                if why:
                    print(f"kalevala: {', '.join(n for n in busy if n not in named)}: {why}", file=sys.stderr)
                if not ready:
                    raise why
        _hold(p, "slotted", "slot", {n: ("its exam hasn't moved in two generations: this round's slot goes to a tower that "
                                         "improves", "none: it runs the round it has a slot again") for n in slotted})
        done = [{"tower": n, "stage": stages[n]["stage"], "status": "busy", "rc": None, "at": at} for n in busy]
        if ready:
            with concurrent.futures.ThreadPoolExecutor(max_workers=width) as ex:
                futs = [ex.submit(_job, p, n, stages[n], argvs[n], dict(env, FOREMAN_SPEND_TOWER=n, **{budget.OPERATION_ENV: named[n]}), runner)
                        for n in ready]
                done += [f.result() for f in futs]
    for x in done:  # T-3265: a ran job that left its tower's stage where it was counts toward a pause
        if x["status"] == "ran":
            _progress(p, x["tower"], stages[x["tower"]])
    done += skipped + [dict(f, stage=None, rc=None, at=at) for f in fenced]
    for r in done:  # T-3843 review: a session that exits 0 but filed nothing leaves its step where it was
        if r["status"] == "ran" and argvs.get(r["tower"], [""])[0] == "claude":
            now_st = _stage(p, r["tower"])
            if all(now_st.get(x) == stages[r["tower"]].get(x) for x in ("stage", "gen", "action")):
                r.update(status="failed", rc=1, why="the session ended without filing its step")
    with c.lock(p.dir):
        m = load(p)
        m["rounds"] = m.get("rounds", 0) + 1
        m["steps"] = (m.get("steps", []) + done)[-MAX_STEPS:]
        _count_fails(m, done)
        if depth >= 3:
            m["pending_depth"] = {"round": m["rounds"], "level": 1, "at": c.now(), "session": c.session_id(),
                                  "budget": share(p), "spent": max(0, spent_today() - charged),
                                  "wall": time.monotonic() - started, "units": len(ready), "chosen": "tower round"}
        _save(p, m)
    if depth < 3:
        c.log_event(p, "kalevala_round", data={"round": m["rounds"]})
    _all_failed(p, done)
    from sampo import kalevala_giant
    changes = kalevala_giant.advance(p, allrows)
    result = {"milestones": changes}
    if depth >= 3:
        result["levels"] = _finish_stack(p, m["pending_depth"], deadline)
    if active := kalevala_giant.current(p):
        n, g = active
        kids = kalevala_giant.children(p, g)
        if len(kids) == len(g["set"]) and all(b.status in c.CLOSED or b.status == "blocked" for b in kids.values()):
            try:
                result["selected"] = select(p, n)
            except Exception as e:  # keep the completed round, including why it couldn't judge
                why = c.fit(c.redact(c.plain(str(e))), 200) or type(e).__name__
                result["select_error"] = why
                with c.lock(p.dir):
                    cur = load(p)
                    if cur.get("steps") and cur.get("rounds") == m["rounds"]:
                        cur["steps"][-1]["select_error"] = why
                    _save(p, cur)
                c.log_event(p, "kalevala_select_error", data={"gen": n, "round": m["rounds"], "why": why})
    return {**result, "dry_run": False, "k": width, "est": est, "share": round(share(p), 4), "spent": spent_today(),
            "results": done, "queued": queued + later, "rounds": m["rounds"]}


def _all_failed(p, done):
    """T-3841: a round whose every job failed is work: one open FIX names the commonest reason (all 26 towers failed
    their first step on 2026-11-06 and nothing said so for two days)."""
    failed = [r for r in done if r["status"] == "failed"]
    if not failed or len(failed) < sum(r["status"] in ("ran", "failed") for r in done):
        return None
    why = collections.Counter(r.get("why") or f"exit {r['rc']}" for r in failed).most_common(1)[0][0]
    try:
        from sampo import eco
        return eco.capture_once(p, f"Kalevala: every tower's step failed in a round\n{len(failed)} tower job(s) failed"
                                   f" ({', '.join(sorted({r['stage'] for r in failed}))}); the commonest reason: {why}",
                                "FIX", "kalevala")[0]
    except Exception:  # noqa: BLE001 — a capture that fails never fails the round; the manifest still has each why
        return None


AGENT = "foreman"  # the exam lines Kalevala reads are the ones fm exam grade stamps for this agent


def _tower_scores(p, names):
    return {name: count for name, (_, count) in _tower_grades(p, names).items()}


def _tower_grades(p, names):
    """{tower: (run, closed train scenarios) on its newest graded run, else (None, None)}: rune's own reading of
    each tower's exam lines (the train split; a scenario counts only if every graded line of the run closed it)."""
    out = {}
    for name in names:
        with rune.tower_scope(name):
            lines = [x for x in rune.exam_lines(p, AGENT) if x.get("split") != "holdout"]
        if not lines:
            out[name] = (None, None)
            continue
        run = lines[-1].get("run")
        out[name] = (run, len(rune.train_scenarios([x for x in lines if x.get("run") == run])))
    return out


CAPS_FILE = "capabilities.md"  # written into each set tower's home; rune._seed carries it as a seed section
CAPS_MAX = 30  # the newest this many go into a tower's seed; the registry keeps every one
BEHAVIOUR = ("ideas", "think", "review", "plan", "memory", "recall", "prompt", "skills")  # what a close can change
NOT_BEHAVIOUR = ("plugin/tests/", "docs/")


def behaviour(files):
    """The Sampo behaviour areas a closed task's files touch (T-3081 step 4), sorted; [] when none. A word of the path
    (split on non-alphanumerics) names an area, or its plural: plan.py counts, planet.py doesn't. ponytail: word match,
    not a path map; upgrade: an explicit path map once a word misleads."""
    out = set()
    for f in files:
        if not f.startswith(NOT_BEHAVIOUR):
            words = set(re.split(r"[^a-z0-9]+", f.lower()))
            out.update(a for a in BEHAVIOUR if a in words or a + "s" in words)
    return sorted(out)


def registry(p):
    """Every closed task whose close changed Sampo's behaviour (its task_done row carries areas), oldest first, once."""
    seen, out = set(), []
    for e in c.ledger_events(p, ["task_done"]):
        d, task = e.get("data") or {}, e.get("task")
        if d.get("areas") and task and task not in seen:
            seen.add(task)
            out.append({"task": task, "title": d.get("title") or task, "areas": list(d["areas"]), "at": e.get("ts")})
    return out


CARD_WEAK = 3  # the weakest held-out scorecard rows a tower's pack names (T-5037)


def _caps_text(caps, weak=(), limit=CAPS_MAX):
    """A tower's capabilities.md: the newest CAPS_MAX registry rows, one line each (titles folded to one line), then
    the weakest held-out rows of the gen that wrote it (T-5037), so the tower's next seed works on them."""
    text = ""
    if caps:
        text = ("Sampo's closed work that changed how it behaves since gen-0, newest last. Use each one; never rebuild it.\n\n"
                + "".join(f"- {x['task']} ({' '.join(c.plain(x['title']).split())[:120]}): {', '.join(x['areas'])}\n"
                          for x in caps[-limit:]))
    if weak:
        text += ("\n" if text else "") + ("Weakest held-out rows (the held-out scorecard's least-passing capabilities, "
                                          "weakest first; work on these before the others):\n"
                                          + "".join(f"- weakest held-out row: {r['name']}\n" for r in weak))
    return text


def _weakest(inputs):
    """gen n's CARD_WEAK scorecard rows that aren't pass or unmeasurable and are below a rate of 1, lowest rate
    first, then row number. A row with nothing graded has no rate to be weak by: it is left out, not ranked first at 0."""
    rows = ((inputs or {}).get("scorecard") or {}).get("rows") or []
    weak = [r for r in rows if r.get("state") not in ("pass", "unmeasurable") and r.get("graded") and r["rate"] < 1]
    return sorted(weak, key=lambda r: (r["rate"], r["n"]))[:CARD_WEAK]


def _card_inputs(p):
    """T-5037: what a gen is judged on, read now: rune's held-out scorecard rows and its long-horizon row. A card that
    can't be read (no gen-0 with a numbered §2 yet, an odd line) is recorded with why and never stops the gen."""
    out = {"scorecard": None, "long": None}
    try:
        out["scorecard"] = {"rows": [{**{k: r[k] for k in ("n", "state", "rate", "closed", "graded")},
                                      "name": c.plain(r["name"])}  # gen-0's own §2 names go into tower prompts
                                     for r in rune.scorecard(p)["rows"]]}
    except Exception as e:  # noqa: BLE001 — the gen is recorded with its reason; the scorecard's own errors are its reasons
        out["scorecard_error"] = f"{c.plain(type(e).__name__)}: {c.plain(str(e))}"
    out["long"] = rune.card_long(p)
    return out


def _inputs(p):
    """The entire generation snapshot. Readers can take the project lock, so run them before ours."""
    from sampo import measure, scorecard
    out = _card_inputs(p)
    try:
        out["direction"] = [{key: row[key] for key in ("name", "value", "bar", "ok")}
                            for row in scorecard.compute(p)]
    except Exception as e:  # isolate optional readers, retaining the reason in setup.md
        out.update(direction=[], direction_error=c.fit(c.plain(str(e)), 160) or type(e).__name__)
    out["measures"] = {}
    end, snapshot = time.time(), {}
    for name in measure.MEASURES:
        try:
            row = measure.summary(p, name, window_days=7, now=end, snapshot=snapshot) or {}
        except Exception as e:
            row = {"note": c.fit(c.plain(str(e)), 160) or type(e).__name__}
        row.setdefault("value", None)
        if row["value"] is None and not row.get("note"):
            row["note"] = "no samples in 7 days"
        out["measures"][name] = row
    return out


def _value(v):
    return "unread" if v is None else f"{v:g}" if isinstance(v, float) else str(v)


def _direction(inputs, *, pack=False):
    """A seed gets only failed bars and the aggregate long state, never reader details or goal ids."""
    lines = []
    for row in inputs["direction"]:
        if not pack or row["ok"] is False:
            state = {True: "ok", False: "past bar", None: "unread"}[row["ok"]]
            lines.append(f"- {row['name']}: {_value(row['value'])} (bar {row['bar']}, {state})\n")
    if pack:
        state = (inputs.get("long") or {}).get("state")
        if state in ("behind", "level"):
            lines.append(f"- long-horizon: {state}\n")
        return "\nDirection gaps\n" + "".join(lines) if lines else ""
    if inputs.get("direction_error"):
        lines.append(f"- unread: {inputs['direction_error']}\n")
    lines.append("\n## Measures over seven days\n\n")
    for name, row in inputs["measures"].items():
        note = f" ({row['note']})" if row.get("note") else ""
        lines.append(f"- {name}: {_value(row['value'])} {row.get('unit', '')}{note}".rstrip() + "\n")
    return "\n## Direction\n\n" + "".join(lines)


def _changes(before, after):
    def snapshot(inputs):
        return {"direction": {r["name"]: r["value"] for r in inputs.get("direction", [])},
                "measures": {k: v["value"] for k, v in inputs.get("measures", {}).items()},
                "exam": {"long-horizon": (inputs.get("long") or {}).get("state")}}
    old, new = snapshot(before or {}), snapshot(after)
    return {section: {name: {"before": old[section].get(name), "after": new[section].get(name)}
                      for name in sorted(old[section].keys() | new[section].keys())} for section in new}


def _change_lines(changes):
    return "".join(f"- {section} {name}: {_value(r['before'])} -> {_value(r['after'])}\n"
                   for section, rows in changes.items() for name, r in rows.items())


def _card_text(inputs):
    """setup.md's held-out section: the scorecard rows gen n is judged on, and its long-horizon row."""
    card = inputs.get("scorecard")
    if card is None:
        rows = f"- unreadable: {inputs.get('scorecard_error')}\n"
    else:
        rows = "".join(f"- {r['name']}: {r['state']} (rate {r['rate']}, closed {r['closed']} of {r['graded']})\n"
                       for r in card["rows"]) or "- no rows yet\n"
    long = inputs.get("long")
    said = rune.long_text(long) or ("long-horizon: unreadable" if long is None else "long-horizon: no long run yet")
    return "\n## Held-out scorecard\n\n" + rows + f"{said}\n"


def _card_now(inputs):
    """{pass, rows, long} of one gen's readings (the long row's state, 'unread' when it didn't read); None when its
    scorecard didn't read, so there is nothing to compare."""
    card = (inputs or {}).get("scorecard")
    if card is None:
        return None
    rows = card["rows"]
    return {"pass": sum(r["state"] == "pass" for r in rows), "rows": len(rows),
            "long": (inputs.get("long") or {}).get("state", "unread")}


def _card_words(card, n):
    """The before-and-after of the held-out readings, as one line's words (select.md and lineage.md say it alike)."""
    b, a = card["before"], card["now"]
    return (f"{b['pass']}/{b['rows']} rows pass when gen {n} started, {a['pass']}/{a['rows']} after its run; "
            f"long-horizon: {b['long']} -> {a['long']}")


def _caps_path(p, name):
    return os.path.join(rune.root(p), "towers", name, CAPS_FILE)


def _gen_result(n, g):
    return {"gen": n, **{k: g[k] for k in ("verdict", "base", "reason", "scores")}, "helped": g.get("helped", {}),
            "card": g.get("card")}


def gen(p):
    """Kalevala's next generation: the tower set (every opened tower with a sealed gen-0) and each tower's setup, in
    gen-N/setup.md. The parent gen must be selected first, so each one builds on a judged one. T-3326: first, up to
    BIRTHS_MAX towers open for new Frame categories (_births, outside the lock: rune.init takes its own), and run in it."""
    born = _births(p)
    with c.lock(p.dir):
        gens = load(p).get("gens", {})
        last = max((int(k) for k in gens), default=0)
    if last and "giant" not in gens[str(last)] and "verdict" not in gens[str(last)]:  # its GIANT failed to be made: gen again retries it, not a new gen
        g = gens[str(last)]
        rows = [t for t in tower_rows(p) if t["name"] in g.get("set", [])]
        return {"gen": last, "set": g.get("set", []), "based_on": g.get("based_on"),
                "new_capabilities": g.get("new_capabilities", []), "retried": True, **_giant_for(p, last, rows)}
    inputs = _inputs(p)
    with c.lock(p.dir):
        m = load(p)
        done = m.get("gens", {})
        n = max((int(k) for k in done), default=0) + 1
        if n > 1 and "verdict" not in done[str(n - 1)]:
            raise ValueError(f"kalevala gen {n - 1} isn't selected yet: fm kalevala select {n - 1} first")
        rows = [t for t in tower_rows(p) if t["sealed"]]
        if not rows:
            raise ValueError("no sealed tower to set: fm kalevala start first")
        based = done[str(n - 1)]["base"] if n > 1 else "root gen-0"
        text = (f"# Setup\n\nGen: {n}\nBased on: {based}\n\nTowers this gen runs; select compares them with gen {n - 1} "
                f"on the towers both scored:\n" + "".join(f"- {t['name']}: {t['aspect']} (tower gen {t['generation']})\n"
                                                         for t in rows)
                + _card_text(inputs) + _direction(inputs))
        caps = registry(p)  # step 4: every set tower's next seed carries the registry (rune._seed's section)
        ids = [x["task"] for x in caps]
        had = done[str(n - 1)].get("capabilities", []) if n > 1 else []
        weak = _weakest(inputs)  # T-5037: a tower's pack names the rows this gen's scorecard says are weakest
        limit = _live(p).get("caps_max", CAPS_MAX)
        for t in rows:  # always rewritten: an empty pack replaces an older gen's, which may name rows now passing (T-5037)
            c.write_atomic(_caps_path(p, t["name"]), _caps_text(caps, weak, limit) + _direction(inputs, pack=True))
        os.makedirs(os.path.join(home(p), f"gen-{n}"), exist_ok=True)
        c.write_atomic(os.path.join(home(p), f"gen-{n}", "setup.md"), text)
        grades = _tower_grades(p, [t["name"] for t in rows])
        done[str(n)] = {"set": [t["name"] for t in rows], "based_on": based, "at": c.now(), "capabilities": ids,
                        "opening_runs": {name: run for name, (run, _) in grades.items()},
                        "new_capabilities": [i for i in ids if i not in had], "inputs": inputs}
        m["gens"] = done
        _save(p, m)
    out = {"gen": n, "set": done[str(n)]["set"], "based_on": based,
           "new_capabilities": done[str(n)]["new_capabilities"], "born": born, "giant": None}
    out.update(_giant_for(p, n, rows))
    return out


def _giant_for(p, n, rows):
    """T-5014: gen n's GIANT task, made with no project lock held (it takes the lock itself); its id goes on the gen
    record. Returns {"giant": id} or {"giant": None, "giant_error": why, with how to retry}."""
    try:
        from sampo import kalevala_giant
        gid = kalevala_giant.giant_task(p, n, rows).id
        with c.lock(p.dir):  # load again: another writer may have saved meanwhile
            m = load(p)
            m["gens"][str(n)]["giant"] = gid
            _save(p, m)
        try:
            return {"giant": gid, "milestones": kalevala_giant.expand(p, n)}
        except Exception as e:
            from sampo import cli
            reason = c.fit(c.plain(str(e)), 160) or type(e).__name__
            cli.mutate(p, gid, lambda b: b.append_log(f"expand interrupted, next round retries: {reason}"),
                       "kalevala_expand_error")
            return {"giant": gid, "expand_error": reason}
    except Exception as e:  # noqa: BLE001 — the gen is recorded and its setup written: a GIANT that can't be made says why
        return {"giant": None, "giant_error": f"{type(e).__name__}: {e}; sampo kalevala gen again retries it"}


LANDED_FLOOR = 0.6


def select(p, n):
    """Refuse without writes, then record the review, judge once, and resume an interrupted close."""
    from sampo import kalevala_giant as giant, kalevala_landed as landed, kalevala_review
    g = load(p).get("gens", {}).get(str(n))
    if g is None:
        raise ValueError(f"no kalevala gen {n}: fm kalevala gen first")
    if "verdict" not in g:
        owned = giant.current(p, n)
        if owned:
            rows = watch(p)["towers"]
            proposed = giant.projected(p, g, rows)
            if len(proposed) != len(g["set"]):
                raise ValueError(f"gen {n} has incomplete milestones: run sampo kalevala step to retry expansion")
            pending = [b.id for b, status, _ in proposed if status not in c.CLOSED and status != "blocked"]
            share = sum(status == "done" for _, status, _ in proposed) / len(proposed)
            reason = (f"gen {n} landed share {share:.2f} below {LANDED_FLOOR}: "
                      f"{', '.join(pending)} can still land") if share < LANDED_FLOOR and pending else ""
            if all(v is None for v in _tower_scores(p, g["set"]).values()):
                raise ValueError(f"no tower in gen {n} has a graded exam line. {reason}")
            if reason:
                raise ValueError(reason)
            if not share:
                raise ValueError(f"gen {n} has no new graded train run, so earlier results cannot close it")
            giant.advance(p, rows)
            kalevala_review.write(p, n, kalevala_review.review(p, n))
        _judge(p, n, managed=bool(owned))
        g = load(p)["gens"][str(n)]
    if g.get("landed"):
        landed.close(p, n, g["landed"])
    return _gen_result(n, g)


def _judge(p, n, *, managed):
    """Judge Kalevala's gen n by the towers' combined exam results: the closed train scenarios summed over the towers
    both gens scored. Kept when that sum beats gen n-1's on them, reverted otherwise (the seed base then the parent's).
    Gen 1, or a gen sharing no scored tower with its parent, is the baseline. Writes gen-n/select.md and Kalevala's own
    lineage.md. A judged gen is returned as it stands."""
    now_inputs = _inputs(p)
    with c.lock(p.dir):
        m = load(p)
        done = m.get("gens", {})
        g = done.get(str(n))
        if g is None:
            raise ValueError(f"no kalevala gen {n}: fm kalevala gen first")
        if "verdict" in g:
            return _gen_result(n, g)
        scores = _tower_scores(p, g["set"])
        if all(v is None for v in scores.values()):
            raise ValueError(f"no tower in gen {n} has a graded exam line: fm exam run RUN --agent {AGENT} in each "
                             f"tower, then fm kalevala select {n}")
        prev = done.get(str(n - 1)) if n > 1 else None
        common = [t for t in g["set"] if scores[t] is not None and prev and prev["scores"].get(t) is not None]
        if not common:
            verdict, base = "baseline", f"gen-{n}"
            why = f"no tower graded in gen {n - 1} as well: gen {n} is the baseline"
        else:
            now, before = sum(scores[t] for t in common), sum(prev["scores"][t] for t in common)
            verdict, base = ("kept", f"gen-{n}") if now > before else ("reverted", prev["base"])
            why = f"closed {now} train scenario(s) across {', '.join(common)}; gen {n - 1} closed {before} on them"
        # step 4: gen n-1's new capabilities went into the towers' seeds; did each tower that scored both gens rise?
        helped = {}
        if prev and prev.get("new_capabilities"):
            helped = {t: {"new": list(prev["new_capabilities"]), "rose": scores[t] > prev["scores"][t]} for t in common}
        from sampo import kalevala_landed  # T-5025: what the gen's GIANT task landed, from the scores already in hand
        try:
            res = kalevala_landed.landed(p, g, scores, prev)
        except Exception as e:  # noqa: BLE001 — a brief that will not read never stops the verdict; the section says why
            if managed:
                raise
            res = {"giant": None, "note": f"could not read the GIANT task ({c.plain(type(e).__name__)})", "rows": []}
        if managed:
            if len(res["rows"]) != len(g["set"]) or any(r["status"] == "missing" for r in res["rows"]):
                raise ValueError("incomplete milestone evidence")
            g["landed"] = res
            g["landed_share"] = sum(r["status"] == "done" for r in res["rows"]) / len(res["rows"])
        # T-5037: the held-out readings, before and after: this gen's reading when it started (its creation, after the
        # parent ran) against its reading now, after its run (None when either didn't read)
        before, now = _card_now(g.get("inputs")), _card_now(now_inputs)
        card = {"before": before, "now": now} if before and now else None
        changes = _changes(g.get("inputs"), now_inputs)
        g.update(scores=scores, verdict=verdict, base=base, reason=why, judged=c.now(), helped=helped, card=card,
                 inputs_after=now_inputs, inputs_change=changes)
        os.makedirs(os.path.join(home(p), f"gen-{n}"), exist_ok=True)
        c.write_atomic(os.path.join(home(p), f"gen-{n}", "select.md"),
                       f"# Select\n\nGen: {n}\nVerdict: {verdict}\nSeed base: {base}\nReason: {why}\n"
                       f"Scores: {json.dumps(scores, sort_keys=True)}\nHelped: {json.dumps(helped, sort_keys=True)}\n"
                       + (f"Scorecard: {_card_words(card, n)}\n" if card else
                          f"Scorecard: unreadable when gen {n} was judged ({now_inputs['scorecard_error']})\n"
                          if now_inputs.get("scorecard_error") else "")
                       + _change_lines(changes) + kalevala_landed.render(n, res))
        lin = os.path.join(home(p), "lineage.md")
        old = "# Lineage\n"
        if os.path.exists(lin):
            with open(lin, encoding="utf-8") as f:
                old = f.read()
        if f"## gen-{n}\n" not in old:  # a judged gen's section is written once, even if a later save failed
            c.write_atomic(lin, old.rstrip("\n") + f"\n\n## gen-{n}\n- {verdict}: {why}\n- seed base: {base}\n"
                           + (f"- scorecard: {_card_words(card, n)}\n" if card else "")
                           + _change_lines(changes) + kalevala_landed.lineage_lines(n, res))
        m["gens"] = done
        _save(p, m)
    return _gen_result(n, g)


STALL_HOURS = 24  # ponytail: one window for every tower; a window per aspect once one aspect needs its own pace


def _tower_runs(p, name):
    """The closed train scenarios of each graded run of a tower's exam, oldest run first (holdout never counts)."""
    with rune.tower_scope(name):
        lines = [x for x in rune.exam_lines(p, AGENT) if x.get("split") != "holdout"]
    groups = {}  # one pass: run id -> its lines, in the order the runs first appear
    for x in lines:
        groups.setdefault(x.get("run"), []).append(x)
    return [len(rune.train_scenarios(v)) for v in groups.values()]


def _charged_to(detail):
    """The tower a Kalevala charge names: 'NAME STAGE' for a step, 'settle NAME' for its settlement, 'tower:NAME ...'
    for a tower's child job's own spend (budget tags it), '' for none."""
    t = str(detail or "").split()
    if t and t[0].startswith("tower:"):
        return t[0][len("tower:"):]
    if t and t[0] == "settle":
        return t[1] if len(t) > 1 else ""
    return t[0] if t else ""


def _tower_state(row, stall_h):
    """The first verdict that holds: unsealed, drifted, stalled, then the exam's (unscored, new, flat, improving, falling)."""
    if not row["sealed"]:
        return "unsealed"
    if row["drift"] == "drifted":
        return "drifted"
    if row["idle_h"] >= stall_h:
        return "stalled"
    if row["closed"] is None:
        return "unscored"
    if row["delta"] is None:
        return "new"
    return "improving" if row["delta"] > 0 else "falling" if row["delta"] < 0 else "flat"


def watch(p, now=None, stall_h=STALL_HOURS):
    """Each opened tower's state, read only (T-3082): its generation; the closed train scenarios on its newest graded
    run and the change from the run before; its drift verdict; hours since its newest generation (gen-0's file while it
    has none); spend today under Kalevala's line; and the Mission files of its newest generation. A tower whose files
    can't be read (T-3376) is a row of state "unreadable" with the short reason under "error"; the others still read."""
    now = time.time() if now is None else now
    ledger = budget.ledger(limit=None)
    rows = []
    for t in tower_rows(p):
        try:
            rows.append(_watch_row(p, t, now, stall_h, ledger))
        except Exception as e:  # T-3376: one unreadable tower file shows as that tower's row, not a blank block
            rows.append({"name": t["name"], "aspect": t["aspect"], "sealed": t["sealed"], "generation": t["generation"],
                         "drift": t["drift"], "closed": None, "delta": None, "idle_h": 0.0, "spend": 0.0, "missions": 0,
                         "newest": "", "restarted": t.get("restarted"), "stuck": False, "state": "unreadable",
                         "error": c.fit(f"{type(e).__name__}: {e}", 80)})
    return {"now": round(now), "stall_hours": stall_h, "towers": rows}


def _watch_row(p, t, now, stall_h, ledger):
    name, runs = t["name"], _tower_runs(p, t["name"])
    with rune.tower_scope(name):
        tdir = rune.home(p)
        gens = sorted(int(m[1]) for x in (os.listdir(tdir) if os.path.isdir(tdir) else ())
                      if (m := rune.GEN.fullmatch(x)) and os.path.isdir(os.path.join(tdir, x)))
    newest = os.path.join(tdir, f"gen-{gens[-1]}") if gens else os.path.join(tdir, "gen-0.md")
    idle = (now - os.path.getmtime(newest)) / 3600 if os.path.exists(newest) else 0.0
    missions = [x for x in os.listdir(newest) if x.startswith("mission-") and x.endswith(".md")] if gens else []
    paid = [e for e in ledger if e.get("feature") == FEATURE and _charged_to(e.get("detail")) == name]
    row = {"name": name, "aspect": t["aspect"], "sealed": t["sealed"], "generation": t["generation"],
           "drift": t["drift"], "closed": runs[-1] if runs else None,
           "delta": runs[-1] - runs[-2] if len(runs) > 1 else None, "idle_h": round(idle, 1),
           "spend": round(sum(budget.charged(e) for e in paid), 4), "assumed": budget.assumed_in(paid),
           "missions": len(missions), "newest": newest, "restarted": t.get("restarted"), "runs": runs,
           "stuck": len(runs) >= 3 and runs[-1] - runs[-2] <= 0 and runs[-2] - runs[-3] <= 0}
    row["state"] = _tower_state(row, stall_h)
    return row


def _watch_line(t):
    if t.get("error"):
        return f"{t['name']}: unreadable · {t['error']}"
    exam = "exam none" if t["closed"] is None else f"exam {t['closed']}" + (
        "" if t["delta"] is None else f" ({t['delta']:+d})")
    return (f"{t['name']}: {t['state']} · gen {t['generation']} · {exam} · drift {t['drift'] or 'none'} · "
            f"idle {t['idle_h']:g}h · {budget.money(t['spend'], t.get('assumed'))} today · {t['missions']} open Mission(s)")


ACTS_SHOWN = 20  # status lists the newest this many acts; the ledger keeps every one
FALLING_STEER = "Your exam fell since the last run: keep to gen-0's aspect and the user's steers before adding work."
PATHS = re.compile(r"[\w.-]+(?:/[\w.-]+)+")  # ponytail: a slash-joined word is a file; upgrade: the Mission's own file list


def _act(p, act, name, reason, undo, **extra):
    """One act in the ledger (T-3082): what Väinämöinen did to a tower, why, and the line that undoes it. T-3333: also
    one line in acts.jsonl, which travels with fm sync and merges by line; its id is a hash of the line, so the same
    act arriving twice is one act."""
    data = {"act": act, "tower": name, "reason": reason, "undo": undo, **extra}
    at = c.now()
    data["id"] = hashlib.sha256(json.dumps([data, at], sort_keys=True).encode()).hexdigest()[:16]
    c.log_event(p, "kalevala_act", data=data)
    os.makedirs(home(p), exist_ok=True)
    with open(os.path.join(home(p), "acts.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(dict(c.redact_obj(data), at=at), sort_keys=True) + "\n")
    return data


def acts(p):
    """Every act logged here or arrived from another machine, oldest first: each with its kind, tower, reason, undo
    line and time; one per id."""
    out = [dict(e.get("data") or {}, at=e.get("ts")) for e in c.ledger_events(p, ["kalevala_act"])]
    seen = {a.get("id") for a in out if a.get("id")}
    try:
        with open(os.path.join(home(p), "acts.jsonl"), encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        lines = []
    for raw in lines:
        try:
            a = json.loads(raw)
        except ValueError:
            continue
        if isinstance(a, dict) and a.get("id") and a["id"] not in seen:
            seen.add(a["id"])
            out.append(a)
    return sorted(out, key=lambda a: a.get("at") or "")  # stable: same-second acts keep their order


def _tower_set(p, name, **kv):
    with c.lock(p.dir):
        m = load(p)
        if name not in m["towers"]:
            raise ValueError(f"no kalevala tower {name!r}: fm kalevala start first")
        m["towers"][name].update(kv)
        _save(p, m)


def pause(p, reason, name=None):
    """Pause one tower (it sits out every round) or, with no name, the whole loop (no round starts) until resume."""
    if name:
        _tower_set(p, name, paused=reason)
    else:
        with c.lock(p.dir):
            m = load(p)
            m["halted"] = reason
            _save(p, m)
    return _act(p, "pause", name, reason, undo="fm kalevala resume" + (f" --tower {name}" if name else " --all"))


def resume(p, name=None):
    """Clear one tower's pause, or with no name every pause and the loop's halt."""
    with c.lock(p.dir):
        m = load(p)
        if name and name not in m["towers"]:
            raise ValueError(f"no kalevala tower {name!r}: fm kalevala start first")
        for n in [name] if name else list(m["towers"]):
            m["towers"][n]["paused"] = None
        if not name:
            m.pop("halted", None)
        _save(p, m)
    return _act(p, "resume", name, "resumed", undo="fm kalevala pause" + (f" --tower {name}" if name else ""))


def steer(p, name, text):
    """Add one steer line to a tower's steers.md (T-3082). The drift check comes first: a MUST: or NEVER: line would
    overrule gen-0's rules, so it's refused and logged. A line already written is not written again.
    ponytail: the check is the constraint syntax, not a reading of the steer against gen-0; upgrade: rune.drift on the
    steer's text."""
    line = " ".join(str(text).split())
    if rune._constraints(line):
        return _act(p, "steer_refused", name, "a steer can't carry a MUST: or NEVER: line: gen-0's rules stand",
                    undo="none: nothing was written") and None
    with rune.tower_scope(name):
        path = os.path.join(rune.home(p), "steers.md")
    with c.lock(p.dir):
        old = ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as h:
                old = h.read()
        if f"- {line}\n" in old:
            return None
        c.write_atomic(path, old + f"- {line}\n")
    return _act(p, "steer", name, line, undo=f"delete the line '- {line}' from {path}")


def _restart(p, r):
    """A stalled tower's restart (T-3082): its newest generation is copied into a snapshot first, and the copy is the
    undo. Once per newest generation: a mark stops a stalled tower from snapshotting every round."""
    name, newest = r["name"], r["newest"]
    if not os.path.exists(newest):
        return
    mark = os.path.getmtime(newest)
    if load(p)["towers"][name].get("restarted") == mark:
        return
    snap = os.path.join(home(p), "snapshots", f"{name}-{time.time_ns()}")
    base = os.path.basename(newest)
    os.makedirs(snap)
    if os.path.isdir(newest):
        shutil.copytree(newest, os.path.join(snap, base))
    else:
        shutil.copy2(newest, os.path.join(snap, base))
    _tower_set(p, name, restarted=mark)
    q, aside = shlex.quote, f"{newest}.aside-{time.strftime('%Y%m%d-%H%M%S')}"
    # T-3265: the undo moves the current folder aside, dated, and copies the snapshot back; nothing is deleted
    _act(p, "restart", name, f"no new generation in {r['idle_h']:g}h: restarted, its next step runs first",
         undo=f"mv {q(newest)} {q(aside)} && cp -r {q(os.path.join(snap, base))} {q(newest)}", snapshot=snap)


def _touches(row):
    """The files a tower's newest Mission names: slash-joined words in its mission-*.md files (64 KB read each)."""
    out = set()
    if row["missions"] and os.path.isdir(row["newest"]):
        for f in sorted(os.listdir(row["newest"])):
            if f.startswith("mission-") and f.endswith(".md"):
                with open(os.path.join(row["newest"], f), encoding="utf-8", errors="replace") as h:
                    out.update(PATHS.findall(h.read(65536)))
    return out


def _hold(p, key, act, now):
    """T-3265: a wait or a slot is logged when it starts, not on every round it lasts. The hold's reason stays in the
    tower's manifest under key until the hold ends, so its next start logs again. now: {tower: (reason, undo)}."""
    for n in set(load(p)["towers"]) | set(now):
        _hold1(p, key, act, n, now.get(n))


def _hold1(p, key, act, n, hold):
    """One tower's hold: hold is (reason, undo) to start or keep it, None to end it; an act is logged when it starts."""
    reason, undo = hold or (None, None)
    if load(p)["towers"][n].get(key) != reason:
        _tower_set(p, n, **{key: reason})
        if reason:
            _act(p, act, n, reason, undo=undo)


def _decide(p, rows):
    """Väinämöinen's acts before a round's jobs (T-3082): a drifted tower is paused; a stalled one is snapshotted and
    restarted; a falling one gets a steer; of two towers on the same files the later one waits while it improves and
    merges (pauses, pointing at the other) when it doesn't. Returns {tower: status} for those that sit out this round."""
    out, seen, waits = {}, [], {}  # seen: (tower, files) of the towers that may run, ranked first; waits: the holds
    byname = {r["name"]: r for r in rows}
    for n in order(rows):
        r = byname[n]
        with contextlib.ExitStack() as es:  # one tower's decision at a time: the state is re-read inside, so a second step sees the first's act
            try:
                es.enter_context(_decide_lock(p, n))
            except Busy:  # another step has held it past DECIDE_WAIT: this tower sits out the round
                out[n] = "busy"
                continue
            es.callback(lambda: _hold1(p, "waiting", "wait", n, waits.get(n)))  # T-3265: under the lock, so a wait logs once
            if load(p)["towers"][n].get("paused"):
                out[n] = "paused"
                continue
            if r["state"] == "drifted":
                pause(p, f"drift: off gen-0's rules: the cold read drifted ({r['drift']})", n)
                out[n] = "paused"
                continue
            if r["state"] == "stalled":
                _restart(p, r)
            if r["delta"] is not None and r["delta"] < 0:
                steer(p, n, FALLING_STEER)
            files = _touches(r)
            clash = next(((e, files & ef) for e, ef in seen if files & ef), None)
            if clash:
                e, shared = clash
                names = ", ".join(sorted(shared))
                if r["state"] == "improving":
                    waits[n] = (f"shares {names} with {e}, which ranks first: it waits this round", "none: it runs the next round")
                    out[n] = "waiting"
                else:
                    _tower_set(p, n, paused=f"merged into {e}: both write {names}")
                    _act(p, "merge", n, f"merged into {e}: both write {names}; paused, not deleted",
                         undo=f"fm kalevala resume --tower {n}")
                    out[n] = "merged"
                continue
            seen.append((n, files))
    return out


DRIFT_STOP = "drift stop: every tower is off gen-0's rules and paused for it; fm kalevala resume --all after a steer or a fix"


def loop(p, runner=None, stop=None, rounds=None, deadline=None):
    """Kalevala's rounds, one after another (T-3082 step 3): each round is a watch and then a step, and nothing ends the
    loop on its own. Halts: the user's pause (fm kalevala pause, read by step); Väinämöinen's drift stop (every tower
    paused and at least one for drift); stop(), the caller's limit (night's spend, usage or panic) checked before each
    round; idle (a round runs no job: nothing changes until a tower does); the breaker (serve.FAILS_MAX rounds whose
    jobs all failed). A budget cap raises budget.BudgetError out of step. deadline (time.monotonic seconds) cuts each
    round's jobs at night's wall-clock cap (T-3265). A round that ran a job but spent nothing waits IDLE_S before the next
    one (T-3265 round 3), never past deadline. rounds bounds a test only."""
    from sampo import serve
    n, fails = 0, 0
    spent = spent_today()
    while rounds is None or n < rounds:
        why = stop() if stop else None
        if why:
            return {"halted": why, "rounds": n}
        r = step(p, runner=runner, deadline=deadline)
        n += 1
        if r.get("halted"):
            return {"halted": r["halted"], "rounds": n}
        towers = load(p)["towers"]
        if towers and all(t.get("paused") for t in towers.values()) \
                and any(str(t.get("paused")).startswith("drift:") for t in towers.values()):
            pause(p, DRIFT_STOP)
            return {"halted": DRIFT_STOP, "rounds": n}
        ran = [x for x in r["results"] if x["status"] == "ran"]
        failed = [x for x in r["results"] if x["status"] == "failed"]
        fails = fails + 1 if failed and not ran else 0
        if fails >= serve.FAILS_MAX:
            return {"halted": f"{fails} rounds failed in a row", "rounds": n}
        if not ran and not failed:
            why = "; ".join(f"{x['tower']}: {x['error']}" for x in r["results"] if x.get("error"))
            return {"idle": "no tower can run a job this round" + (f" ({why})" if why else ""), "rounds": n}
        if r["spent"] <= spent:  # T-3265 round 3: a no-spend round is not hammered (the wait never passes night's deadline)
            time.sleep(IDLE_S if deadline is None else max(min(IDLE_S, deadline - time.monotonic()), 0))
        spent = r["spent"]
    return {"rounds": n}


def tower_lines(towers, width, last=None):
    """Status rows: a count header, then one row per tower in number order (aspects start "N. "), whole ids, the
    aspect sentence-cased and cut to the width; "unsealed"/"PAUSED" only on the rows that need it. `last` maps a
    tower to its newest step (T-3841): its row ends with that step's stage, status and why, never cut."""
    def key(t):
        m = re.match(r"(\d+)\.", t["aspect"])
        return (int(m.group(1)) if m else 10 ** 9, t["name"])
    towers = sorted(towers, key=key)
    if not towers:
        return []
    pad = max(len(t["name"]) for t in towers)
    out = [f"{sum(1 for t in towers if t['sealed'])} sealed of {len(towers)} towers"]
    for t in towers:
        tail = ("  unsealed" if not t["sealed"] else "") + (f"  PAUSED: {t['paused']}" if t.get("paused") else "")
        if s := (last or {}).get(t["name"]):
            tail += f" · last step: {s['stage']} {s['status']}" + (f": {s['why']}" if s.get("why") else "")
        room = max(10, width - pad - 2 - len(tail))
        out.append(f"{t['name'].ljust(pad)}  {c.fit(t['aspect'][:1].upper() + t['aspect'][1:], room)}{tail}")
    return out


def _depth_status(p, m):
    from sampo import kalevala_stack
    levels = kalevala_stack.levels_block(p)
    if m.get("depth", 2) >= 3:
        from sampo import kalevala_journal
        return levels, kalevala_journal.across(p)
    if m.get("depth") == 1:
        levels = [{"level": 1, "round": m.get("rounds", 0)}]
    sessions, compactions = set(), 0
    for e in c.ledger_events(p, ["kalevala_round", "checkpoint"]):
        if not (sid := e.get("session_id")):
            continue
        if e["event"] == "kalevala_round":
            sessions.add(sid)
        elif sid in sessions and (e.get("data") or {}).get("auto"):
            compactions += 1
    return levels, {"rounds": m.get("rounds", 0), "sessions": len(sessions), "compactions": compactions}


def cmd_kalevala(args):
    from sampo import cli as scli
    p = scli.resolve(args)
    action = args.action or "status"
    if action in SWITCHED_OFF_VERBS and rune.retired_off():  # T-15275: the record is read by status; nothing here starts or changes a tower
        raise scli.UsageError(f"kalevala {action}: switched off. {RETIRED}. Its records: sampo kalevala status")
    if action == "start":
        try:
            r = start(p, depth=args.depth)
        except ValueError as e:
            if "depth" in str(e):
                raise scli.UsageError(f"kalevala start: {e}")
            raise
        return scli.out(args, r, f"opened {len(r['opened'])} tower(s), {len(r['skipped'])} already open"
                                 + "".join(f"\n  {t['name']}: {t['aspect']}" for t in r["towers"]))
    if action == "status":
        m = load(p)
        shown = acts(p)[-ACTS_SHOWN:]
        r = {"halted": m.get("halted"), "depth": m.get("depth"), "towers": tower_rows(p), "acts": shown, "retired": RETIRED}
        lines = [f"switched off: {RETIRED}"]  # T-15275
        off = rune.retired_off()  # T-15593: then no verb that refuses is named
        lines += [f"halted: {m['halted']}" + ("" if off else " (fm kalevala resume)")] if m.get("halted") else []
        if m.get("depth"):
            lines.append(f"depth {m['depth']}")
            levels, counts = _depth_status(p, m)
            r.update(levels=levels, across=counts)
            if m["depth"] >= 3:
                from sampo import kalevala_journal
                lines.extend(kalevala_journal.lines(p))
            else:
                for level in levels:
                    label = f"level {level['level']}"
                    lines.append(f"{label}: {counts['rounds']} rounds" if level["level"] == 1 else
                                 f"{label}: {level.get('chosen') or 'waiting'} (last round {level.get('round') or '-'})")
            lines.append(f"across {counts['sessions']} sessions and {counts['compactions']} compactions")
        last = {s.get("tower"): s for s in m.get("steps") or ()}  # T-3841: each tower's newest step, and why it failed
        lines += tower_lines(r["towers"], shutil.get_terminal_size((100, 30)).columns, last)
        lines += [f"{a['act']} {a['tower'] or ''}: {a['reason']}" + ("" if off else f"\n    undo: {a['undo']}") for a in shown]
        return scli.out(args, r, "\n".join(lines) or "no towers yet: sampo kalevala start")
    if action == "pause":
        name = args.tower
        if name is not None and name not in load(p)["towers"]:
            raise scli.UsageError(f"kalevala pause: no tower {name!r}")
        r = pause(p, "paused by the user", name)
        return scli.out(args, r, f"paused {name or 'the loop'}: no round starts until fm kalevala resume "
                                 + (f"--tower {name}" if name else "--all"))
    if action == "resume":
        name = args.tower
        if (name is None) == (not args.all):  # T-3265: a bare resume would clear every pause without saying so
            raise scli.UsageError("kalevala resume needs one scope: --tower NAME for one tower, or --all for every tower "
                                  "and the loop")
        if name is not None and name not in load(p)["towers"]:
            raise scli.UsageError(f"kalevala resume: no tower {name!r}")
        r = resume(p, name)
        return scli.out(args, r, f"resumed {name or 'every tower and the loop'}")
    if action == "step":
        r = step(p, k=args.k, dry_run=args.dry_run)
        head = (f"dry run: " if r["dry_run"] else "") + (f"{len(r['results'])} tower(s), at most {r['k']} at once; "
                f"Kalevala's share ${r['share']:.2f} today, ${r['spent']:.2f} spent")
        text = head + "".join(f"\n  {x['tower']}: {x['status']} ({x['stage']})" for x in r["results"]) \
            + (f"\n  queued past the share, thinnest first: {', '.join(r['queued'])}" if r["queued"] else "")
        for projection in r.get("projection", []):
            text += (f"\n  level {projection['level']}: Claude ${projection['claude']:.2f}, "
                     f"{projection['local_hours']:.2f} local GPU hours, wall {projection['wall']:.0f}s"
                     + (" (default rates)" if projection["default"] else ""))
        if r.get("halted"):  # T-3265: a halt prints its reason and exits 6 (3 is a lock timeout), so a script can tell it from a round
            scli.out(args, r, f"halted: {r['halted']} (fm kalevala resume --all)\n" + text)
            return 6
        return scli.out(args, r, text)
    if action == "watch":
        stall_h = STALL_HOURS if args.stall_hours is None else args.stall_hours
        if not stall_h > 0:  # also refuses nan, which would never stall a tower
            raise scli.UsageError("kalevala watch: --stall-hours takes a number of hours above 0")
        r = watch(p, stall_h=stall_h)
        return scli.out(args, r, "\n".join(_watch_line(t) for t in r["towers"]) or "no towers yet: sampo kalevala start")
    if action == "gen":
        r = gen(p)
        return scli.out(args, r, f"kalevala gen {r['gen']}: {len(r['set'])} tower(s), based on {r['based_on']}; "
                                 f"select it after its steps: fm kalevala select {r['gen']}"
                                 + (f"\n  GIANT task {r['giant']}: sampo big check {r['giant']}" if r.get("giant") else "")
                                 + (f"\n  no GIANT task ({r['giant_error']})" if r.get("giant_error") else ""))
    if action == "select":
        if args.n is None:
            raise scli.UsageError("kalevala select needs the generation: fm kalevala select N")
        r = select(p, args.n)
        return scli.out(args, r, f"kalevala gen {r['gen']}: {r['verdict']}, seed base {r['base']}; {r['reason']}")
    if action == "undo":  # T-4339: restores the parent of the live setup at a level (kalevala_setups.undo)
        if args.level is None:
            raise scli.UsageError("kalevala undo needs the level: sampo kalevala undo --level N")
        from sampo import kalevala_setups
        try:
            r = kalevala_setups.undo(p, args.level)
        except ValueError as e:
            raise scli.UsageError(f"kalevala undo: {e}")
        knobs = ", ".join(f"{k}={v}" for k, v in sorted(r["setup"]["knobs"].items()))
        return scli.out(args, r, f"level {args.level}: restored setup {r['setup']['id']} ({knobs}); "
                                 f"{r['reason']} (written to the setup history)")
    raise scli.UsageError(f"unknown kalevala action {action!r}")
