"""fm release VERSION (T-1188): the release ritual as named steps with a checkpoint after each (state/release.json),
so `--resume` continues from the first unfinished one and `--dry-run` only prints the plan. Sampo's own repo only
(plugin/.claude-plugin/plugin.json at its root; release.py is a thin wrapper over this). --push merges into the
remote's main (origin by default) from a temporary worktree behind the active task's publish grant, which it spends
before the push. The first run's flags (--ui, --push, --remote, --no-check) are kept in release.json for a resume;
a skipped step is never recorded as done, and a release with skipped gates can't push."""
import codecs
import contextlib
import json
import math
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import types

if __name__ == "__main__":  # the canary worker runs this file: lib/sampo first on the path would shadow the stdlib (secrets)
    _here = os.path.dirname(os.path.realpath(__file__))
    sys.path[:] = [os.path.dirname(_here)] + [p for p in sys.path if os.path.realpath(p or ".") != _here]

from sampo import core as c
from sampo import killsafe

# FOREMAN_RELEASE_FM: tests point the gates and the canary at a stub fm
FM = [sys.executable, os.environ.get("FOREMAN_RELEASE_FM") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(os.path.dirname(__file__)))), "bin", "fm")]
STEPS = [("tree", "the working tree is clean"),
         ("check", "fm check passes (the full gates)"),
         ("bump", "plugin.json, both marketplace.json entries, and sampo-ui's version when it changed"),
         ("changelog", "CHANGELOG.md's Unreleased entries are headed VERSION"),
         ("commit", "commit 'Foreman VERSION' with the Sampo-Task trailer"),
         ("release-check", "fm release-check: doctor and demo in a temporary HOME"),
         ("push", "--push: merge into the remote's main (--no-ff) from a temporary worktree, push; spends the publish grant"),
         ("round", "fm round close: tag HEAD round-N"),
         # T-1199: never fatal, so it never holds the push; 12 projects one by one held 1.2.34's for ~35 min
         ("canary", "fm sentinel in every local project, 4 at a time, started detached (report: fm release --canary-status)")]
GATES = ("check", "release-check", "canary")
MARK = r"^(Sampo|Foreman) [0-9]+\.[0-9]+\.[0-9]+"  # a release commit's subject
SEMVER = r"\d+\.\d+\.\d+"


def _err(msg):
    from sampo import cli
    raise cli.UsageError(msg)


def _suite_priority(env):
    """T-11038: the SAMPO_SLOT_PRIORITY value a ship's own suite runs with: "ship" (first for freed slots, yielding them to a
    live land: tests/run.py) when the inherited value is unset, empty or 1 (the old "1" was the same first place, and no
    yield); an explicit 0 opts out and any other value is kept, as before."""
    inherited = env.get(c.SLOT_PRIORITY)
    return c.SHIP_SLOT_PRIORITY if inherited in (None, "", "1") else inherited


def _git(root, *a, ok=False):
    r = c._git(root, *a, timeout=300, proc=True)
    if r.returncode and not ok:
        _err(f"git {' '.join(a)} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


def stale_review(root):
    """T-15897: why an exposed Factory hub would refuse to start on HEAD, "" when it would not or this is not Sampo's own repo.
    The `Code id:` of HEAD's security record is compared with the id of HEAD's own files, as the hub's start does
    (security.gate), on an export: the checkout holds bytecode, which that id refuses. A release refuses on it and a ship
    says it; the suite does not, since most merges change a file it covers."""
    import tarfile
    from sampo.factory import security as sec
    record =sec.RECORD.replace(os.sep, "/")
    if not os.path.isfile(os.path.join(root, sec.RECORD)) or not os.path.isdir(os.path.join(root, sec.SOURCE)):
        return ""
    with tempfile.TemporaryDirectory(prefix="fm-review-") as tmp:
        tar, out = os.path.join(tmp, "head.tar"), os.path.join(tmp, "head")
        _git(root, "archive", "--format=tar", "-o", tar, "HEAD", "--", record, *sec.SERVE_DIRS, *sec.SERVE_FILES,
             ":(glob)" + sec.SERVE_LIB)
        try:
            with tarfile.open(tar) as tf:
                tf.extractall(out, filter="data")
            have, named = sec.tree_id(out), sec._recorded_code_id(out)
        except (OSError, ValueError, tarfile.TarError) as e:  # a link out of the tree: the id refuses one too
            return f"the Factory's security review can't be compared with this code: {str(e).replace(out, 'HEAD')}"
    if named == have:
        return ""
    return (f"the Factory's security review in {record} is not of this code: it names {(named or 'no code id')[:12]}, and the code "
            f"is {have}. A hub that other machines can reach refuses to start on it. Have the changes since that review "
            "reviewed, then renew the `Code id:` there with a dated entry")


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _dump(path, data):
    c.write_atomic(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def _design_pj(root):
    """The design plugin's manifest, repo-relative (T-1652: it links to plugin/skills, so it carries Sampo's version). T-5294:
    its folder is plugins/sampo-design, and the old name a link to it: git adds no file through a link, so the real one."""
    new, old = ("plugins/%s-design/.claude-plugin/plugin.json" % n for n in ("sampo", "foreman"))
    return new if os.path.isfile(os.path.join(root, new)) else old


def _setver(path, v):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    c.write_atomic(path, re.sub(r'"version": "[^"]*"', lambda _: f'"version": "{v}"', text, 1))


def _grant(p):
    """The active task, when it holds the publish grant; else None."""
    b = c.active_brief_fast(p, p.lane)
    return b if b and "publish" in c.consent_allow(b) else None  # T-5378: none read from a state a session moved


def _land_marker():
    """T-5938: whether the land's marker (core.LAND_SHIP_ENV) is set; it is taken out of this process's environment either
    way, so the ship's own test run inherits no claim to the land's standing grant. T-9318: both spellings are taken, the
    SAMPO_ one too (core.mirror_env only moves it at import), and either one counts as the marker."""
    got = [os.environ.pop(k, "") for k in c.LAND_SHIP_ENV_NAMES]
    return any(got)


def _named_grant(p, tid, land=False):
    """T-2007: fm ship --task ID: that task (closed or active) when it holds the publish grant. T-5938: the standing
    ship's id (sampo ship auto on: a grant no push spends) only for the land's own ship (`land`: the marker the land puts
    on its detached and in-line ship, core.LAND_SHIP_ENV) and only while it is on; any other caller naming it is refused."""
    if tid == c.STANDING_SHIP:
        if not land:
            _err("the standing ship is the land's own ship's: it ships trunk after a train that merged, and no other "
                 "caller names it (a task's publish grant ships by sampo ship --task ID); nothing was pushed")
        return types.SimpleNamespace(id=tid, meta={"standing": True}) if c.standing_ship(p) else _err(
            "the standing ship is off (sampo ship auto on); nothing was pushed")
    b = c.find_brief(p, tid) or _err(f"no task {tid.upper()}; nothing was pushed")
    return b if "publish" in c.consent_allow(b) else _err(
        f"{b.id} has no publish grant (fm task set {b.id} --allow publish); nothing was pushed")


def _spend(p, tid, by):
    """Spend the task's publish grant. Returns the end a hold had set on it (publish_expires, else None), which a caller
    that gives the grant back must give back with it (T-12411)."""
    if tid == c.STANDING_SHIP:  # T-5938: a standing ship is never spent (sampo ship auto off ends it)
        return None
    with c.lock(p.dir):
        b = c.find_brief(p, tid)
        if "publish" not in c.consent_allow(b):  # another release spent it since _grant looked (T-5378: or none is read here)
            _err("the publish grant was already spent; nothing was pushed")
        b.meta["allow"] = [x for x in b.meta.get("allow") or [] if x != "publish"]
        until = b.meta.pop("publish_expires", None)  # T-12411: a spent grant leaves no hold behind
        b.meta.pop("publish_spent_until", None)
        if until is not None:  # but its end is kept for the train, which gives the grant back from another process
            b.meta["publish_spent_until"] = until
        b.append_log(f"publish grant used by {by}")
        c.save_brief(p, b)
        c.log_event(p, "grant_spent", task=tid, data={"allow": "publish", "by": by})
    return until


def _gate(root, verb):
    if subprocess.run([*FM, verb], cwd=root).returncode:
        _err(f"fm {verb} failed")


def _ui_changed(root):
    last = _git(root, "log", "-1", "--format=%H", "-E", f"--grep={MARK}").strip()
    # T-5059: both folders (the link is one tracked entry, the move shows as changes under each): a pre-move last release asks for --ui once
    return bool(_git(root, "diff", "--name-only", f"{last}..HEAD" if last else "HEAD", "--",
                     *(f"mods/{n}" for n in _mod_names())).strip())


def _mod_names():
    from sampo import settings
    return settings.MOD_DIRS


def _mod_rel(root):
    """The UI mod's folder relative to the checkout, the real one (git refuses a path through a link)."""
    from sampo import settings
    return os.path.relpath(settings.mod_dir(root), root)


def bad_hour(events, hour, least=5):
    """T-1549: the user's historically bad hours: (failed, runs, overall share) when gates started at this local hour
    failed at least 40% of the time and at least twice as often as overall (5 runs in the hour and 20 in all at least),
    else None."""
    import datetime
    by, fails, total = {}, 0, 0
    for e in events:
        res = (e.get("data") or {}).get("results") if isinstance(e.get("data"), dict) else None
        try:
            h = datetime.datetime.fromisoformat(str(e.get("ts")).replace("Z", "+00:00")).astimezone().hour
        except ValueError:
            continue
        if not isinstance(res, list) or not res:
            continue
        bad = any(isinstance(r, dict) and r.get("exit") not in (0, None) for r in res)
        n, f = by.get(h, (0, 0))
        by[h], total, fails = (n + 1, f + bad), total + 1, fails + bad
    n, f = by.get(hour, (0, 0))
    if total < 20 or n < least:
        return None
    return (f, n, fails / total) if f / n >= 0.4 and f / n >= 2 * fails / total else None


def _bump(ctx):
    root, v, ui, old = ctx["root"], ctx["version"], ctx["ui"], ctx["old"]
    if ui is None and _ui_changed(root):
        _err("mods/sampo-ui changed since the last release: pass --ui VERSION")
    pj = os.path.join(root, "plugin", ".claude-plugin", "plugin.json")
    mk = os.path.join(root, ".claude-plugin", "marketplace.json")
    uj = os.path.join(root, _mod_rel(root), ".claude-plugin", "plugin.json")
    dj = os.path.join(root, _design_pj(root))
    data = _json(mk)  # everything read before anything is written
    if ui and not os.path.isfile(uj):
        _err("no mods/sampo-ui to give --ui to")
    meta = data.get("metadata") or {}
    if meta.get("version") == old:  # only what is at the old version moves, as release.py always did
        meta["version"] = v
    for e in data.get("plugins", []):
        name = str(e.get("name"))  # T-2879: sampo, sampo-design, sampo-ui (the foreman- names before)
        if name in {n + s for n in c.NAMESPACES for s in ("", "-design")} and e.get("version") == old:  # T-1652
            e["version"] = v
        elif name in {n + "-ui" for n in c.NAMESPACES} and ui:
            e["version"] = ui
    _setver(pj, v)
    if os.path.isfile(dj):
        _setver(dj, v)
    _dump(mk, data)
    if ui:
        _setver(uj, ui)


def _changelog(ctx):
    import datetime
    path = os.path.join(ctx["root"], "CHANGELOG.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if re.search(rf"(?m)^## {re.escape(ctx['version'])} ", text):
        return  # a resumed run
    if "## Unreleased\n" not in text:
        _err("CHANGELOG.md has no '## Unreleased' heading")
    from sampo import settings  # T-1549: a default this release changes is named in its notes
    snap = os.path.join(ctx["root"], "plugin", "defaults.json")
    try:
        old = _json(snap) if os.path.isfile(snap) else {}
    except ValueError:
        old = {}
    moved = [f"- Default changed: {m['key']} {json.dumps(m['old'])} → {json.dumps(m['new'])} (if you never set it, "
             "this changes what you see)\n" for m in settings.changed_defaults(old, mine=())]
    head = f"## Unreleased\n\n## {ctx['version']} — {datetime.date.today().isoformat()}\n" + "".join(moved)
    c.write_atomic(path, text.replace("## Unreleased\n", head, 1).replace(head + "\n", head, 1))
    _dump(snap, settings.defaults())  # what the next release compares with


@contextlib.contextmanager
def _trunk_turn(p):
    """T-6620: a release's trunk commit waits for a running train's lock, as a task finish's does (cli._trunk_turn, T-6500),
    so a release never moves foreman/build under a train."""
    from sampo import cli
    with cli._trunk_turn(p):
        yield


def _commit(ctx):
    root, v = ctx["root"], ctx["version"]
    if _git(root, "log", "-1", "--format=%s").strip() != f"Foreman {v}":  # the subject is a protocol: resumes compare it, so it keeps the name old releases carry
        files = ["plugin/.claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "CHANGELOG.md",
                 "plugin/defaults.json"]  # T-1549: the defaults this release ships, for the next one to compare
        if ctx["ui"]:
            files.append(os.path.join(_mod_rel(root), ".claude-plugin", "plugin.json"))
        if os.path.isfile(os.path.join(root, _design_pj(root))):
            files.append(_design_pj(root))
        b = c.active_brief_fast(ctx["p"], ctx["p"].lane)
        if os.path.isfile(os.path.join(root, "plugin", "defaults.json")):
            _git(root, "add", "--", "plugin/defaults.json")  # the first snapshot is a new file: commit -- needs it known
        # only these files: whatever else was staged between a stop and the resume stays out of the release
        with _trunk_turn(ctx["p"]):
            if stale := stale_review(root):  # T-15897: under the lock: a merge during the check step moved HEAD
                _err(stale)
            _git(root, "commit", "-qm", f"Foreman {v}", *(["--trailer", f"{c.TRAILER}: {b.id}"] if b else []), "--", *files)
    ctx["state"]["sha"] = _git(root, "rev-parse", "HEAD").strip()  # what a later --push merges, not a moved HEAD


def _canary_log(p, v):
    return os.path.join(p.dir, "logs", f"canary-{v}.txt")


def _canary(ctx):
    """T-1362: the canary starts detached (own session, stdin closed, output in the project's logs/) so the release
    returns once pushed; the worker captures failures to each project's inbox and calls fm notify when it ends."""
    log = _canary_log(ctx["p"], ctx["version"])
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, "wb") as f:
        proc = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--canary-worker", ctx["version"], ctx["root"]],
                                stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
    if os.environ.get("FOREMAN_NO_BACKGROUND"):  # tests: a detached child writing into a test's folder races its cleanup
        proc.wait()
    print(f"  canary (fm sentinel in every local project) started in the background; its report: {log} (fm release --canary-status)")


def _canary_status(p):
    logs = os.path.join(p.dir, "logs")
    found = [os.path.join(logs, f) for f in os.listdir(logs) if re.fullmatch(r"canary-.*\.txt", f)] if os.path.isdir(logs) else []
    if not found:
        print("no canary run yet (fm release --push starts one)")
        return
    last = max(found, key=os.path.getmtime)
    with open(last, encoding="utf-8", errors="replace") as f:
        text = f.read()
    print(f"{last}" + ("" if "canary done" in text else " (still running)") + "\n" + text.rstrip())


RERUN_S = 600  # T-1518: all the canary's load-flap reruns together


def _canary_worker(v, root):
    """`fm sentinel` in every local project fm knows: what an earlier task proved that fails there now. Never fatal."""
    try:
        listed = json.loads(subprocess.run([*FM, "projects", "--json"], capture_output=True, text=True,
                                           errors="replace", timeout=120).stdout or "{}").get("projects", [])
    except (ValueError, OSError, subprocess.TimeoutExpired):
        listed = []
    print(f"canary: fm sentinel in {len(listed)} project(s)", flush=True)

    def one(x, timeout=1800):
        """(the sentinel's exit code, None when it couldn't run or timed out; the report line)"""
        try:
            r = subprocess.run([*FM, "sentinel"], cwd=x["root"], capture_output=True, text=True, errors="replace",
                               timeout=timeout)
            first = (r.stdout.strip().splitlines() or ["(no output)"])[0]
            return r.returncode, f"  {'✗' if r.returncode else '✓'} {x['project']}: {first}"
        except (OSError, subprocess.TimeoutExpired) as e:
            return None, f"  ✗ {x['project']}: sentinel couldn't run ({type(e).__name__})"

    def load(hl):
        return f"load {hl[0]:.1f} on {hl[1]} CPUs" if hl else "load unknown"

    from concurrent.futures import ThreadPoolExecutor
    failed = []
    todo = [x for x in listed if x.get("exists")]
    with ThreadPoolExecutor(4) as pool:
        for x, (code, line) in zip(todo, pool.map(one, todo)):  # in project order, as each is ready
            print(line, flush=True)
            if code != 0:
                failed.append((x, line.strip(), code, c.host_load()))
    # T-1518: a check that failed (a real exit, not a timeout) while the host was loaded (load at least its CPUs) gets
    # one rerun alone after the pool, all reruns within RERUN_S; passing there is a load flap, reported with both
    # results and captured like a failure, so an intermittent regression still lands in the inbox. ponytail: "alone"
    # is the canary's own load gone, not an idle machine; wait for the load to fall first if flaps hide real failures.
    still, flaps, skipped, end = [], [], [], time.monotonic() + RERUN_S
    for x, line, code, hl in failed:
        if code is None or not hl or hl[0] < hl[1]:
            still.append((x, line))
            continue
        if end - time.monotonic() <= 0:
            still.append((x, line))
            skipped.append(x["project"])
            continue
        again_code, again = one(x, timeout=end - time.monotonic())
        again = f"{again.strip().split(': ', 1)[-1]} ({load(c.host_load())})"
        if again_code == 0:
            flaps.append((x, line))
            print(f"  ~ {x['project']}: load flap: failed beside the others ({line.split(': ', 1)[-1]}) ({load(hl)}), "
                  f"passed alone ({again})", flush=True)
        else:
            still.append((x, line))
            print(f"  ✗ {x['project']}: failed alone too: {again}", flush=True)
    if skipped:
        print(f"  (no rerun for {', '.join(skipped)}: the reruns' {RERUN_S:g} s were spent)", flush=True)
    failed = still
    from sampo import eco
    for x, title in [(x, f"Canary after Sampo {v}: {line[:200]}") for x, line in failed] + [
            (x, f"Canary load flap after Sampo {v}: {line[:200]}") for x, line in flaps]:
        try:  # a project's past check failing now, or only under load: an item in that project's inbox
            q = c.find_project(x["root"])
            if q:
                eco.capture_once(q, title, "FIX", "discovered")
        except Exception as e:  # never fatal: the report above still names it
            print(f"  (couldn't capture for {x['project']}: {type(e).__name__})", flush=True)
    flapped = f"{len(flaps)} load flap(s): {', '.join(x['project'] for x, _ in flaps)}" if flaps else ""
    print(f"canary done: {len(failed)} of {len(todo)} project(s) failing" + (f", {flapped}" if flaps else ""), flush=True)
    if failed or flaps:
        try:
            from sampo import serve
            p = c.find_project(root)
            serve._notify(p, f"Sampo {v} canary: " + "; ".join(
                ([f"{len(failed)} project(s) failing: " + ", ".join(x["project"] for x, _ in failed)] if failed else [])
                + ([flapped] if flaps else [])))
        except Exception:
            pass


_NEED_GRANT = ("--push needs the active task's publish grant: fm ask ID publish (the user's yes), or, where the user "
               "has given standing permission to release, fm task set ID --allow publish")


def _direct(p, root, commits):
    """T-4805: of commits, the ones no recorded lane landing carried: a lane_landed event (written by `sampo lane merge` and
    the merge train after the landing, never read from a commit message) names the base and tip it moved the trunk
    between, and every commit in base..tip, the lane's own included, was judged by that landing's gate. Events older than the
    oldest commit (less a day for clock skew) can't name it, so only newer ones are walked."""
    if not commits:
        return []
    stamps = [int(x) for x in _git(root, "log", "--no-walk", "--format=%ct", *commits, ok=True).split() if x.isdigit()]
    since = c.iso(min(stamps) - 86400) if stamps else ""
    landed = set()
    for e in c.ledger_events(p, ("lane_landed",), since=since):
        d = e.get("data") or {}
        if isinstance(d.get("base"), str) and isinstance(d.get("tip"), str):
            landed.update(_git(root, "rev-list", f"{d['base']}..{d['tip']}", ok=True).split())
    return [s for s in commits if s not in landed]


PUSH_CACHE = "selfgate-base-push.json"  # T-4805: the hold's base cache, apart from the lane train's selfgate-base.json
LANDED_BY = "def log_landed("  # T-4805: the line whose arrival in lanes.py began the lane_landed records


def _listed(root, s):
    """(first parent, the files s changed against it, renames listed as the delete and the add: a moved guard is seen) or None
    when git can't say (no first parent, as a root commit, or a failed command): the caller holds, as lanes.lane_files
    returning None does (T-4783)."""
    parent = c._git(root, "rev-parse", "--verify", "-q", f"{s}^1", timeout=60, proc=True)
    if parent.returncode or not parent.stdout.strip():
        return None
    parent = parent.stdout.strip()
    got = c._git(root, "diff", "--name-only", "--no-renames", "-z", parent, s, timeout=120, proc=True)
    if got.returncode:
        return None
    return parent, [f for f in got.stdout.split("\0") if f]


def _before_records(root, commits):
    """T-4805: the commits reachable from the first-parent commit that added lanes.py's log_landed (the landing of the record
    this hold reads): lanes landed before it left no record, and re-judging all of them at the first ship after would be
    unbounded; they count as judged. Nothing when the history doesn't show it (then every direct commit is judged).
    The cutoff is a trust boundary: it is the landing of T-4805 itself (the train's merge of this lane, judged by
    land_holds); commits from before it are trusted as landed through the gates of their day."""
    first = _git(root, "log", "--first-parent", "--reverse", "--format=%H", f"-S{LANDED_BY}", commits[-1], "--",
                 "plugin/lib/sampo/lanes.py", ok=True).split()
    return set(_git(root, "rev-list", first[0], ok=True).split()) if first else set()


def _passed(p, root, shas):
    """T-6031: of shas, the ones with a signed self_change_passed record under today's gate key (selfgate.passed): a hold
    judged them and the gate, the user's yes or the standing yes (while it stands) passed them. A refusal leaves no such
    record, a changed gate matches none, and a line written without the user's key is not read. The window starts a day
    before the oldest commit (a pass is recorded after its commit is made)."""
    from sampo import selfgate
    if not shas:
        return set()
    stamps = [int(x) for x in _git(root, "log", "--no-walk", "--format=%ct", *shas, ok=True).split() if x.isdigit()]
    if not stamps:  # git can't date them: nothing is skipped
        return set()
    return selfgate.passed(p, shas, since=c.iso(min(stamps) - 86400))


def _chain(root, todo):
    """T-6048: (base, tip, files) of the range the commits of todo (sha, parent, files) make, or None: the tip is the one
    commit that holds every other (a first-parent run does; two branches don't), the base the commits' common parent (the
    oldest one's) and files what the tree changes from base to tip (renames listed as the delete and the add). None when git
    can't say: the caller times each commit as before."""
    shas = [s for s, _, _ in todo]
    top = _git(root, "rev-list", "--topo-order", "--max-count=1", *shas, ok=True).split()
    if len(top) != 1 or top[0] not in shas:
        return None
    tip = top[0]
    for s in shas:  # the exit code read as it is: 0 the commit is in the tip's history; 1, and any other code, is no chain
        inside = c._git(root, "merge-base", "--is-ancestor", s, tip, timeout=60, proc=True).returncode == 0
        if s != tip and not inside:
            return None
    base = _git(root, "merge-base", "--octopus", *dict.fromkeys(parent for _, parent, _ in todo), ok=True).split()
    if len(base) != 1:
        return None
    got = c._git(root, "diff", "--name-only", "--no-renames", "-z", base[0], tip, timeout=120, proc=True)
    if got.returncode:
        return None
    return base[0], tip, [f for f in got.stdout.split("\0") if f]


def _range_timing(p, wt, chain, info):
    """T-6048: the self-change gate with its hook timing on the tree of the chain's tip against its base (_chain), once for
    the whole range of direct commits, as train._live_timing times a live train's batch; wt is a scratch worktree. The kind of
    pass the range earned ("" the gate's own, ":standing" when only the standing yes passed its rows) or None when it holds
    or can't run: the caller then times each commit, which names the one that slowed a hook. The skip rule is
    selfgate.timing_due's, the train's (no changed file a hook runs or reads, or none the saved hook map says a hook
    loaded: no bench, "" at once). The gate's task is its own: a user's yes to the tip doesn't skip the range's timing.
    info["timing"] says which it was: "range", "range-skipped" or "range-held"."""
    import types
    from sampo import selfgate
    base, tip, files = chain
    info["timing"] = "range-held"
    try:  # T-14004: the skip check is inside too, so a check that raises holds the range like a timing that can't run
        if not selfgate.timing_due(p, wt, base, files)[0]:
            info["timing"] = "range-skipped"
            return ""
        _git(wt, "checkout", "-q", "--detach", base)
        got = {}
        rows = selfgate.gate(p, types.SimpleNamespace(id="push-hold-timing", meta={}), wt, tip, files, PUSH_CACHE,
                             passes=got)
    except Exception:  # noqa: BLE001 — a timing that can't run is a hold, never a pass
        return None
    if rows:
        return None
    info["timing"] = "range"
    return got.get(tip, "")


def _pool(p, b, wts, todo, **kw):
    """T-6031: {sha: rows} of selfgate.gate(**kw) for each commit of todo (sha, parent, files): a thread for each scratch
    worktree of wts, each checked out at a commit's parent in turn, all sharing the one PUSH_CACHE file. A judge that
    can't run is a hold's row, never a pass."""
    import queue
    import threading
    from sampo import selfgate
    work, rows_of = queue.Queue(), {}
    for t in todo:
        work.put(t)

    def worker(wt):
        while True:
            try:
                s, parent, files = work.get_nowait()
            except queue.Empty:
                return
            try:
                _git(wt, "checkout", "-q", "--detach", parent)
                rows = selfgate.gate(p, b, wt, s, files, PUSH_CACHE, **kw)
            except Exception as e:  # noqa: BLE001 — a judge that can't run is a hold, never a pass
                rows = [f"the self-change gate couldn't run ({type(e).__name__}: {c.fit(str(e), 160)})"]
            rows_of[s] = rows
    threads = [threading.Thread(target=worker, args=(wt,), daemon=True) for wt in wts]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return rows_of


def _judge(p, b, root, todo, info=None):
    """T-6031: [(sha, rows)] for the commits of todo (sha, parent, files) the gate holds, judged up to train.hold_jobs() at
    a time (SAMPO_HOLD_JOBS, the lane train's knob): each worker has a scratch worktree of its own (checked out at a
    commit's parent in turn) and all share the one PUSH_CACHE file (selfgate._save writes it atomically, a file per
    thread). The hook bench inside a judgement is serialised machine-wide by selfgate._paired's lock and runs with no
    other worker's replay beside it (selfgate.QUIET, so the timings aren't skewed); the rest overlaps.
    T-6048: several commits that make one chain are each judged with timing=False (guard replay, cases, footprint, verbs)
    and the chain is timed once on its last commit's tree (_range_timing), not once a commit; a commit's pass is recorded
    (signed, selfgate._log_pass) only after that timing passed or was skipped. When the range holds, every commit is judged
    again with its own timing, as a lone commit is, and that names the one that slowed a hook. info, a dict, gets
    info["timing"]: "each", "range", "range-skipped" or "range-held".
    A judge that can't run, a checkout that fails or a commit no worker reached is a hold, never a pass."""
    from sampo import selfgate, train
    if not todo:
        return []
    info = {} if info is None else info
    rows_of = {}
    with c.scratch_dir("sampo-hold-", root) as tmp:  # T-4735: the owned scratch root
        made = []
        try:
            for i in range(min(train.hold_jobs(), len(todo))):  # added one at a time: git's worktree admin is not for concurrent adds
                wt = os.path.join(tmp, f"hold{i}")
                _git(root, "worktree", "add", "-q", "--detach", wt, todo[i][1])
                made.append(wt)
            chain = _chain(root, todo) if len(todo) > 1 else None
            if chain is None:
                info["timing"] = "each"
                rows_of = _pool(p, b, made, todo, record=True)
            else:
                passes = {}
                rows_of = _pool(p, b, made, todo, timing=False, passes=passes)
                via = _range_timing(p, made[0], chain, info)
                if via is None:  # the range holds: each commit's own timing names the one that slowed a hook
                    rows_of = _pool(p, b, made, todo, record=True)
                else:
                    for s, _, _ in todo:
                        if s in passes and not rows_of.get(s):  # recorded only now, and revocable when the range passed on the standing yes
                            selfgate._log_pass(p, b, s, "".join(k for k in (":yes", ":standing") if k in (via, passes[s])))
        finally:
            for wt in made:
                _git(root, "worktree", "remove", "--force", wt, ok=True)
    out = []
    for s, _, _ in todo:
        rows = rows_of.get(s, ["no judge reached it: held rather than passed"])
        if rows:
            out.append((s, rows))
    return out


RED_WAIVED = {}  # {merge sha: the reason} a person gave this process at their terminal (waive_red); no other process reads it


def red_merges(p, root, commits):
    """[(merge sha, its record, or None when that can't be read)] of the merges red on trunk (RED_HOLDS) that `commits` carry:
    the merge itself, or a commit it brought in. What can't be read is held: a record file that does not parse, or a red merge
    git can't list. It asks no test command, so a suite that omits the red class, or none at all, changes nothing."""
    from sampo import lanes
    folder = lanes._pm_dir(p)
    if not os.path.isdir(folder):
        return []
    want, recs = set(commits), lanes.pm_records(p)
    names = {n[:-5] for n in os.listdir(folder) if n.endswith(".json") and c.full_sha(n[:-5])}
    red, out = lanes.pm_release_held(recs), []
    for sha in sorted(names | set(recs), key=lambda s: (recs.get(s) or {}).get("n", 0)):
        r = recs.get(sha)
        if r is not None and sha not in red:
            continue
        brought = c._git(root, "rev-list", sha, f"^{sha}^1", timeout=60, proc=True)
        if brought.returncode or want & {sha, *brought.stdout.split()}:
            out.append((sha, r))
    return out


def red_hold(p, root, commits, by):
    """The one hold on publishing a red trunk, asked by every path that pushes: fm ship (its own picks, --head, named commits),
    fm release here and in any other repo. A red merge stays on trunk and is fixed forward (lanes._pm_keep), so what is released
    must wait for the fix. It holds no land. An error holds too. Only a person passes it, by name and with a reason (waive_red)."""
    try:
        held = [(s, r) for s, r in red_merges(p, root, commits) if s not in RED_WAIVED]
    except Exception as e:  # noqa: BLE001: a hold that can't be read holds
        _err(f"the record of red merges can't be read ({type(e).__name__}: {c.fit(c.plain(str(e)), 120)}): held rather than "
             f"passed; nothing was pushed: sampo lane verify, then {by} again")
    if held:
        rows = [f"{(r or {}).get('task') or '?'} at {s[:9]} ({(r or {}).get('state') or 'unreadable record'}"
                + (f": {c.joinmore([c.fit(c.plain(str(k)), 60) for k in r['classes']], 3)}" if r and r.get("classes") else "")
                + (f", behind the red merge {str(r['culprit'])[:9]}" if r and r.get("state") == "inherited" else "")
                + (f", fix {r['fix']}" if r and r.get("fix") else "") + ")" for s, r in held]
        _err(f"what {by} would publish is red on trunk: {c.joinmore(rows, 4, '; ')}; nothing was pushed. It goes out once the fix "
             f"is on trunk and the record settled (sampo lane verify). A person can pass it at their own terminal: --red-ok REASON")


def waive_red(p, root, commits, reason, by):
    """--red-ok REASON: a person, at their own terminal, publishes the red merges among `commits` anyway. The reason, the merges
    and their fixes go on the ledger; it covers this one command."""
    from sampo import hitl
    if not str(reason).strip():
        _err("--red-ok needs a reason: --red-ok \"why this red may go out\"")
    if why := hitl.agent_session(p) or ("" if sys.stdin and sys.stdin.isatty() else "no person at a terminal"):
        _err(f"--red-ok is a person's, in their own terminal ({why}); nothing was pushed")
    held = red_merges(p, root, commits)
    if any(r is None for _, r in held):
        _err("a record of a red merge can't be read, so there is nothing to waive by name: sampo lane verify, then again")
    if held:
        c.log_event(p, "release_red_waived", data={"by": by, "why": c.fit(c.redact(str(reason)), 300),
                                                   "merges": [{"sha": s, "task": r.get("task"), "state": r["state"], "fix": r.get("fix"),
                                                               **({"culprit": r.get("culprit")} if r["state"] == "inherited" else {}),
                                                               "classes": (r.get("classes") or [])[:10]} for s, r in held]})
        RED_WAIVED.update({s: str(reason) for s, _ in held})


RELEASE_TAGS = "v[0-9]*"  # the names a release tags itself by


def _released(root, sha, remote):
    """The release tags in sha's history that `remote` has too, on the same object: a tag that is only here released nothing, and
    anyone can make one. A remote that doesn't answer in 5 s confirms none."""
    here = set(_git(root, "tag", "--merged", sha, "--list", RELEASE_TAGS).split())
    if not here or not remote or remote.startswith("-"):
        return set()
    try:
        r = c._git(root, "ls-remote", "--tags", remote, timeout=5, proc=True)
    except (OSError, subprocess.SubprocessError):
        return set()
    there = dict(reversed(ln.split("\t", 1)) for ln in r.stdout.splitlines() if "\t" in ln) if not r.returncode else {}
    return {t for t in here if there.get(f"refs/tags/{t}") == _git(root, "rev-parse", f"refs/tags/{t}").strip()}


def published(root, sha="", *, picks=(), remote="", branch="", have="", tag=""):
    """The commits a push puts before others: the one answer red_hold and waive_red are asked with, from every path.
    picks: what a ship cherry-picks, each merge with all it brought in (its -m 1 pick carries that change).
    branch: what `sha` has and that branch of `remote` has not, as last fetched here (`have`: its commit, when the caller
    just fetched it). What another branch of the remote holds counts: a red merge is not out because a side branch shows it.
    tag: what came since the release tags before this one that `remote` has (_released), all of sha's history with none,
    whatever any branch holds."""
    out = []
    for s in picks:
        out += _git(root, "rev-list", s, *([f"^{s}^1"] if _git(root, "rev-parse", "-q", "--verify", f"{s}^1", ok=True).strip() else [])).split()
    if branch and not have and re.fullmatch(r"[\w.-]+", remote or ""):
        have = _git(root, "rev-parse", "-q", "--verify", f"refs/remotes/{remote}/{branch}", ok=True).strip()
    if branch or have:
        out += _git(root, "rev-list", sha, *(["--not", have] if have else [])).split()
    if tag:
        before = _released(root, sha, remote) - {tag}
        out += _git(root, "rev-list", sha, *(["--not", *(f"refs/tags/{t}" for t in before)] if before else [])).split()
    return list(dict.fromkeys(out))


def red_push(p, root, sha, **what):
    """What the guard asks before an agent's own `git push` of the default branch or a tag: "" when nothing red goes out with
    `sha`, else the red merges in words. An answer that can't be found counts as red (red_hold)."""
    try:
        red_hold(p, root, published(root, sha, **what), "git push")
    except Exception as e:  # noqa: BLE001: UsageError is the hold itself, anything else a question git could not answer
        return c.fit(c.plain(str(e)).split("; nothing was pushed")[0], 400)
    return ""


def _push_hold(p, b, root, commits, by):
    """T-4805: refuse the push when a commit in it was made straight on the trunk (no recorded lane landing carried it)
    and touches a file the self-change gate judges: each such commit is judged against its first parent, as `fm lane
    merge` judges a lane, up to train.hold_jobs() at a time, each in a scratch worktree at its parent. The same ask-and-yes
    passes it (fm ask ID core, after the refusal of this commit; one yes covers every commit refused before it), the
    standing yes only quality rows. A gate that can't run or a listing git can't give holds. A direct commit touching no
    judged file runs nothing; a lane-landed one was judged when it landed, and one from before landings were recorded
    counts as judged. Nothing is pushed and the grant is kept. T-6031: a commit that passed (the gate's pass, a yes, or the
    standing yes while it stands) under today's gate is recorded signed and not judged by a later hold: the hold's push_hold_judged
    event says how many it judged and skipped, its seconds and how it timed them. T-6048: several direct commits are judged
    without the hook bench and their range is timed once (_judge); a slower hook in any of them still holds it. The base half of the judge is cached in its own file (a
    different parent per commit would miss the train's). First of all red_hold: no push carries a merge that is red on trunk."""
    red_hold(p, root, published(root, picks=commits), by)
    from sampo import selfgate
    todo, held = [], []
    direct = _direct(p, root, commits)
    if direct:
        old = _before_records(root, commits)
        direct = [s for s in direct if s not in old]
    for s in direct:
        got = _listed(root, s)
        if got is None:
            held.append((s, ["couldn't list the files it changed (no first parent, or git failed): held rather than passed"]))
        elif any(selfgate._judged(f) or f in selfgate.CASES for f in got[1]):
            todo.append((s, got[0], got[1]))
    t0, skipped, info = time.monotonic(), 0, {}
    if todo:  # T-6031: a commit the gate passed under today's gate is not judged again
        done = _passed(p, root, [s for s, _, _ in todo])
        skipped = sum(s in done for s, _, _ in todo)
        todo = [t for t in todo if t[0] not in done]
        held += _judge(p, b, root, todo, info)
    if direct:
        c.log_event(p, "push_hold_judged", task=b.id, data={"by": by, "judged": len(todo), "skipped": skipped,
                                                            "held": len(held), "seconds": round(time.monotonic() - t0, 1),
                                                            "timing": info.get("timing", "")})
    if held:
        what = "; ".join(f"{s[:8]} {c.fit(c.plain(_git(root, 'log', '-1', '--format=%s', s, ok=True).strip()), 60)}: "
                         + c.joinmore(rows, 3, "; ") for s, rows in held[:3])
        _err(f"the self-change gate holds {c.joinmore([s[:8] for s, _ in held], 5)}, made straight on the trunk with no lane "
             f"landing them: {what}; nothing was pushed and the grant is kept. The user's yes passes it (a guard row, a "
             f"removed case or a gate that couldn't run is theirs alone; the standing yes covers only footprint, verbs "
             f"and hook rows): fm ask {b.id} core --why \"…\", then {by} again")


def _release_commits(root, main, sha):
    """T-4805: the first-parent commits of the release sha that main lacks and whose patch main doesn't already have
    (git cherry): fm ship lands its picks as cherry-picks under other shas, and those were held at the ship. A commit a
    later `fm ship <commit>` left out is not one of them, so the release's merge pushing it is judged here."""
    mine = _git(root, "rev-list", "--first-parent", "--reverse", sha, "--not", main, ok=True).split()
    if not mine:
        return []
    have = {ln[2:].strip() for ln in _git(root, "cherry", main, sha, ok=True).splitlines() if ln.startswith("- ")}
    return [s for s in mine if s not in have]


def _push(ctx):
    root, v, p, remote = ctx["root"], ctx["version"], ctx["p"], ctx["remote"]
    b = _grant(p)
    if not b:
        _err(_NEED_GRANT)
    sha = ctx["state"].get("sha") or _err(f"no release commit recorded for {v}: fm release --abandon, then release again")
    _git(root, "fetch", "-q", remote, "main")
    with c.scratch_dir("sampo-rel-", root) as tmp:  # T-4735
        wt = os.path.join(tmp, "rel")
        _git(root, "worktree", "add", "-q", "--detach", wt, "FETCH_HEAD")
        main = _git(wt, "rev-parse", "HEAD").strip()
        try:
            if c._git(wt, "merge", "-q", "--no-ff", sha, "-m", f"Foreman {v}", timeout=300, proc=True).returncode:
                _git(wt, "merge", "--abort", ok=True)
                _land_over_picks(wt, sha, v)  # T-2598: ship cherry-picked the branch onto main
            landed = _git(wt, "rev-parse", "HEAD").strip()
            say_no_list("release")  # T-4785
            _refuse_private(wt, _git(wt, "rev-list", f"{main}..{landed}").split(), landed)  # T-3529: as fm ship does
            _push_hold(p, b, root, _release_commits(root, main, sha), "fm release --push")  # T-4805: a direct commit is judged
            red_hold(p, root, published(root, sha, remote=remote, have=main, tag=f"v{v}"), "fm release --push")  # each commit, not the first parents alone
            _push_main(p, b.id, landed, remote, "fm release --push")
        finally:
            _git(root, "worktree", "remove", "--force", wt, ok=True)
    print(f"  pushed Sampo {v} to {remote} main (the publish grant is spent)")
    clean = not _git(root, "status", "--porcelain", ok=True).strip()
    if clean and c._git(root, "merge-base", "--is-ancestor", "HEAD", landed, timeout=60, proc=True).returncode == 0:
        if not c._git(root, "merge", "-q", "--ff-only", landed, timeout=300, proc=True).returncode:
            print("  the branch follows the landed release, so the next one merges from main's history")


def _land_over_picks(wt, sha, v):
    """T-2598: fm ship lands the branch's commits on main as cherry-picks, so their histories split while their content
    matches, and a --no-ff merge conflicts. When main's version of every file it differs in, outside its CI-ignored
    data, is one the branch once had, commit the release tree with main's ignored files laid over it, parents (main,
    release), in the worktree wt (at main); otherwise refuse, naming the file."""
    main = _git(wt, "rev-parse", "HEAD").strip()
    ignored = _ci_ignored(wt, main)
    diff_r = c._git(wt, "diff", "--name-only", "-z", main, sha, timeout=300, proc=True)
    diff = c.git_paths(diff_r.stdout) if diff_r.returncode == 0 else None
    if diff is None:  # the files a release ships decide its gate: refuse rather than ship none
        raise c.PolicyError("git could not list the files this release changes. Retry.")
    data = [x for x in diff if any(g.match(x) for g in ignored)]
    for f in (x for x in diff if x not in data):
        blob = c._git(wt, "rev-parse", "-q", "--verify", f"{main}:{f}", timeout=30, proc=True).stdout.strip()
        if not blob:
            continue  # the branch added it: nothing of main's is lost
        seen = re.findall(r"(?m)^:\d+ \d+ \w+ (\w+) ", _git(wt, "log", "--no-abbrev", "--format=", "--raw", sha, "--", f))
        if blob not in seen:
            _err(f"main has a change to {f} the release branch never had; nothing was pushed: bring it into the "
                 f"branch, then fm release {v} --resume")
    _git(wt, "read-tree", "--reset", "-u", sha)
    for f in data:
        if c._git(wt, "rev-parse", "-q", "--verify", f"{main}:{f}", timeout=30, proc=True).returncode:
            _git(wt, "rm", "-q", "--ignore-unmatch", "--", f)  # main removed its data file
        else:
            _git(wt, "checkout", main, "--", f)  # main's newer data wins
    new = _git(wt, "commit-tree", _git(wt, "write-tree").strip(), "-p", main, "-p", sha, "-m", f"Foreman {v}").strip()
    _git(wt, "reset", "-q", "--hard", new)
    print(f"  {v}: main held the branch's commits as cherry-picks; landed the release tree over it with main's data")


def private_where(commits, files):
    """Where _private_hits found a term, by commit and file, never the term (ship's refusal, and lane merge's: T-3999)."""
    return " and ".join(([f"commit{'s' if len(commits) > 1 else ''} " + c.joinmore([s[:8] for s in commits], 5)]
                         if commits else []) + ([f"file{'s' if len(files) > 1 else ''} " + c.joinmore(files, 5)] if files else []))


def _refuse_private(root, picks, tip, hits=None):
    """T-3529: refuse when the commits picks (messages, added lines against the first parent) or tip's tree hold one of
    the user's private terms (sampo private) or a value from their secrets file, naming the commits (the user's own
    shas: a scratch tree's re-picks differ) and files, never the term. hits: _private_hits' answer, already asked."""
    commits, files = hits or _private_hits(root, picks, tip)
    if commits or files:
        _err(f"a private term (sampo private list) or a secrets-file value is in {private_where(commits, files)}; nothing "
             "was pushed: redact it (sampo sync export for .sampo/; amend or rebase a commit that carries it), then ship again")


def say_no_list(who):
    """T-4785 (d): one stderr line when the user has set no private terms (T-4783 said it only in the train): the scan
    of `who` looks for the secrets-file values at most. Silent when a list is set; never the path or a term. A list that
    is there with no usable term (empty, blank lines, every term too short) is said apart, as a notice too."""
    status = c.private_list()[1]
    if status not in ("none", "empty"):
        return
    import sys
    print(f"sampo: {who}: the private-term check "
          + ("had no term list (none is set)" if status == "none" else "had a term list with no usable term "
             "(it is empty, or every term in it is too short or has a space)")
          + (", so only the secrets-file values were scanned" if private_values() else "")
          + ": sampo private add TERM sets one", file=sys.stderr, flush=True)


def private_values():
    """T-4783: the secrets-file values the private-term scan looks for besides the terms: a secret-named line only (a base
    URL or a port there is no secret), eight characters or more. Empty when the file is unset, open to others or unreadable."""
    from sampo import models, sandbox
    return [v for k, v in models.secret_pairs() if len(v) >= 8 and sandbox.secret(k)]


def _private_hits(root, picks, tip, paths=None):
    """(commits, files) of _refuse_private's scan, files named redacted; paths: only those files of tip's tree (T-3551:
    the tower checks the files its commit touches, so a file already on main can't hold its pushes back)."""
    try:
        terms, values = c.private_terms(), private_values()
    except c.PrivateTermsUnreadable:  # T-4804: 'no terms' from a list that can't be read would push unscanned
        _err(c.PRIVATE_UNREADABLE + "; nothing was pushed: repair or remove the list in the state folder, then ship")
    if not terms and not values:
        return [], []
    def bad(text):
        return c.has_private(text, terms) or any(v in text for v in values)
    commits = [s for s in picks
               if bad(_git(root, "log", "-1", "--format=%B", s)) or bad("\n".join(
                   ln for ln in _git(root, "diff", "--no-color", "--no-ext-diff", "-U0", f"{s}^", s).splitlines()
                   if ln.startswith("+") and not ln.startswith("+++ ")))]
    if paths is not None and not paths:  # T-4940: no file to judge; a grep here searched the whole tree and dropped it
        return commits, []
    needles = [max(t.removeprefix("*.").split("*"), key=len) for t in terms] + values  # fixed strings; bad() decides
    # paths: those files only, unless one holds a needle (a pathspec is argv too: then the whole tree, filtered below)
    spec = [] if paths is None or any(n.lower() in f.lower() for f in paths for n in needles) \
        else [":(literal)" + f for f in sorted(paths)]
    tmp = tempfile.mkdtemp(prefix="sampo-private-")  # argv shows in ps: the needles go in a 0600 file in a 0700 dir
    try:
        fd, pats = tempfile.mkstemp(dir=tmp)
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write("\n".join(needles) + "\n")
        # Lane holds already run concurrently. A pool per Git process can exhaust the task
        # limit even on a one-file lane. Keep Git's default for a standalone whole-tree scan.
        workers = ("--threads=1",) if paths is not None else ()
        r = c._git(root, "grep", *workers, "-l", "-z", "-I", "-i", "-F", "-f", pats, tip, "--", *spec, timeout=300, proc=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode not in (0, 1):
        # T-4785 review: the exit status only; git's stderr may quote a path, a pathspec or a line of a blob (a term)
        _err(f"git grep failed (exit {r.returncode}), so the private-term scan did not run; nothing was pushed")
    blobs = dict((ln.partition("\t")[2], ln.split()[2]) for ln in _git(root, "ls-tree", "-r", "-z", tip).split("\0") if ln)
    blobs = {f: b for f, b in blobs.items() if paths is None or f in paths}
    hits = {x.split(":", 1)[1] for x in r.stdout.split("\0") if ":" in x}  # by blob id: a path may hold a term too
    files = sorted({f for f in hits if f in blobs and bad(_git(root, "cat-file", "blob", blobs[f]))} | set(filter(bad, blobs)))
    def shown(f):  # a path that holds a term or a value is named redacted
        for v in values:
            f = f.replace(v, "[REDACTED]")
        return c.redact_local(f, terms)
    return commits, [shown(f) for f in files]


def private_lines(root, tip, files, cap=5):
    """T-4783: {file: [line numbers]} of the lines of tip's `files` that hold a private term or a secrets-file value:
    numbers only, never the text (the files come from _private_hits, a path that holds a term already redacted: it
    reads no blob, so it has no lines). At most `cap` files and `cap` numbers each."""
    from sampo import models, sandbox
    try:
        terms = c.private_terms()
    except c.PrivateTermsUnreadable:  # T-4804: a local diagnostic: no line numbers from a list that can't be read
        return {}
    values = [v for k, v in models.secret_pairs() if len(v) >= 8 and sandbox.secret(k)]
    out = {}
    for f in list(files)[:cap]:
        r = c._git(root, "show", f"{tip}:{f}", timeout=60, proc=True)
        if r.returncode or "\0" in r.stdout:  # no such path (a redacted name) or a binary
            continue
        nums = [i for i, ln in enumerate(r.stdout.splitlines(), 1) if c.has_private(ln, terms) or any(v in ln for v in values)]
        if nums:
            out[f] = nums[:cap]
    return out


def _main_at(p, remote):
    """T-5980: the sha `remote`'s main is at (git ls-remote, 15s): "" when the remote has no main, None when it can't be
    told (unreachable, a timeout, git missing). The one question every give-back asks the remote."""
    try:
        got = c._git(p.root, "ls-remote", remote, "refs/heads/main", timeout=15, proc=True)
    except Exception:  # noqa: BLE001 — unknown is None, never a guess
        return None
    if got.returncode != 0:
        return None
    return (got.stdout.split() or [""])[0]


def _push_landed(p, remote, sha):
    """T-5938 review: whether `remote`'s main is at `sha` now (git ls-remote, 15s). False when it is not; True too when it
    can't be told (an unreachable remote): after an interrupted push the grant is then left spent, never doubled."""
    at = _main_at(p, remote)
    return at is None or at == sha


def _scan_hold(p):
    """Read once before a ship fetches anything and again just before publication."""
    from sampo import secscan
    try:
        report = secscan.gate(p.dir)
    except secscan.ScanError as exc:
        _err(f"cannot verify the findings ledger ({exc}). Nothing was pushed")
    if report["blocking"]:
        _err(secscan.gate_text(report))


def _hold_paused(p):
    """T-11038: the pause read again right before a push: one turned on while a ship was testing still holds it, and a
    release --push is held the same. Asked before the grant is spent."""
    if c.ship_pause(p):
        _err("sampo ship is paused (sampo ship pause off resumes them): nothing was pushed")


def _ship_stage_hold(p, tid, by, sha=None, remote=None):
    """T-10554: the ship stage's answer holds the push here, the one place both ship and release push through. Under the
    default (auto) nothing is held; set to ask, a person must answer yes at a terminal, and an agent session never does
    (hitl.stage_hold). The standing ship is the project's answer (no task). sha: the commit about to be pushed: a yes given by the
    ask's id covers what it changes on the remote's main, as the remote itself says now. Returns that main's sha, which the push
    then checks, or None when the stage asks nothing or the remote can't tell."""
    from sampo import hitl
    ids = [None if tid == c.STANDING_SHIP else tid]
    base = _main_at(p, remote) if sha and remote and hitl.asks(p, "ship", ids, by) else None
    held = hitl.stage_hold(p, "ship", ids, by, f"sampo {by}", pushed=sha, base=base)
    if held:
        _err(held + "; nothing was pushed")
    return base


def _ship_yes_back(p, tid, by):
    """The yes that let this push go on stands again: nothing was pushed."""
    from sampo import hitl
    hitl.give_back(p, "ship", [None if tid == c.STANDING_SHIP else tid], by)


def _push_main(p, tid, sha, remote, by):
    """Push sha to remote's main from the repo (a relative remote URL resolves there). The grant is spent first, so one
    yes is one push even for two racing callers, and given back if git push fails (T-1943).
    T-4805 exempt: the primitive; its two callers, ship and _push, hold first (_push_hold), and a test scans for that."""
    _scan_hold(p)
    _hold_paused(p)
    base = _ship_stage_hold(p, tid, by, sha, remote)
    # the yes was about the remote's main at base: a main that moved since refuses the push. Only for a commit that holds base, so
    # the lease never forces anything: a push that is no fast-forward is refused as it always was
    held_at = [f"--force-with-lease=refs/heads/main:{base}"] if base and c._git(
        p.root, "merge-base", "--is-ancestor", base, sha, timeout=60, proc=True).returncode == 0 else []
    try:
        until = _spend(p, tid, by)
    except BaseException:
        _ship_yes_back(p, tid, by)
        raise
    try:
        _git(p.root, "push", "-q", *held_at, remote, f"{sha}:refs/heads/main")
    except BaseException as e:  # T-5938 review: an interrupt (Ctrl-C) between the spend and the push ends here too
        if base is not None and not ((not isinstance(e, Exception) or "timed out after" in str(e)) and _push_landed(p, remote, sha)):
            _ship_yes_back(p, tid, by)
        need = scope_line(str(e)) if isinstance(e, Exception) else None  # T-4521: the user's line, on every path
        if tid == c.STANDING_SHIP:  # T-5938: nothing was spent
            if need:
                _refused(p, tid, sha, need, e)
            raise
        # an interrupt, or a push git's runner ended on its timeout (T-5980: its child died, so nothing says the push did not
        # land), can come after the push: one yes, one push. A push git itself refused landed nothing: given back
        if (not isinstance(e, Exception) or "timed out after" in str(e)) and _push_landed(p, remote, sha):
            raise
        from sampo import grants
        with c.lock(p.dir):
            b = c.find_brief(p, tid)
            b.meta.pop("publish_spent_until", None)
            has = "publish" in (b.meta.get("allow") or [])  # a new yes given meanwhile stands on its own terms
            no = not has and grants.said_no(p, b.id, "publish")
            if not has and not no:
                b.meta["allow"] = [*(b.meta.get("allow") or []), "publish"]
                if until is not None:  # T-12411: a held grant still lapses when it would have
                    b.meta["publish_expires"] = until
            b.append_log(f"publish grant not given back: {by}'s push failed, and the user said no since" if no else
                         f"publish grant given back: {by}'s push failed")
            c.save_brief(p, b)
        if need:  # T-4521: a refusal for a missing token scope is the user's line, not a bare git error
            _refused(p, tid, sha, need, e)
        raise
    else:
        _close_refusal(p, sha)


def _close_refusal(p, sha):
    """T-6756: a push that landed closes the refusal held in the meta (push_refused) when it carries that refused sha: the
    same sha, or a later commit built on it. Another push leaves the held refusal (and its line) where it is."""
    try:
        held = c.read_meta(p).get("push_refused")
    except (OSError, c.CorruptState):
        return  # no readable ledger: no refusal is held
    if not isinstance(held, dict) or not isinstance(held.get("sha"), str):
        return
    if held["sha"] == sha or c._git(p.root, "merge-base", "--is-ancestor", held["sha"], sha, proc=True).returncode == 0:
        c.update_meta(p, push_refused=None)


def _refused(p, tid, sha, need, e):
    """T-4521: the push git refused for a missing scope, as the 'needs you' line, and the ledger's record that sha is
    still owed to main (the push did not land). Raises the UsageError. T-6756: the refusal is also held in the meta
    (push_refused) until a push that carries sha lands, so the line stays on every surface (state_dict, render_state)."""
    c.log_event(p, "push_refused", task=tid, data={"sha": sha, "need": need[:200]})
    try:
        c.update_meta(p, push_refused={"sha": sha, "need": need[:200], "task": tid, "at": c.now()})
    except (c.LockTimeout, OSError, c.CorruptState):
        pass  # the hold is best-effort: the line below is raised either way, and the event above is recorded
    from sampo import cli
    raise cli.UsageError(need) from e


SCOPE_REFUSED = re.compile(r"without [`'\"]?workflow[`'\"]? scope|token to create or update workflow", re.I)  # T-4521


def scope_line(err):
    """T-4521: a push GitHub refused because the token has no workflow scope: the 'needs you' line with the one login
    command. None for any other refusal. kith's CI workflow was moved to a local branch and the session went on; a
    refused push must stop the reply at the top, and the line stays until a push lands."""
    if not SCOPE_REFUSED.search(err or ""):
        return None
    return ("needs you: the GitHub token has no workflow scope, so the push was refused and nothing landed; run "
            "`gh auth refresh -h github.com -s workflow` once, then push again")


_MOVED = re.compile(r"cannot lock ref|incorrect old value|fetch first|non-fast-forward|stale info")  # T-2555
SHIPPED = "refs/foreman/shipped"  # T-1945: the last commit fm ship landed; default picks start after it
SHIPPED_TIP = "refs/foreman/shipped-tip"  # T-2527: the main commit that ship pushed (its sha differs once re-picked)


def _glob_re(g):
    """A GitHub paths glob as a regex: ** spans folders, * stays inside one."""
    return re.compile("".join(".*" if x == "**" else "[^/]*" if x == "*" else re.escape(x)
                              for x in re.split(r"(\*\*|\*)", g.strip().strip("'\""))) + r"\Z")


def _ci_ignored(root, rev):
    """T-2572: the paths-ignore globs in rev's .github/workflows: files CI never tests, so main moving only in them
    can't change what a retest would show. A repo without any gives [] (every other move refuses)."""
    names = c._git(root, "ls-tree", "--name-only", "-z", rev, ".github/workflows/", timeout=30, proc=True)
    listed = c.git_paths(names.stdout) if names.returncode == 0 else None
    if listed is None:  # which workflows ignore paths decides the gate: refuse rather than read none
        raise c.PolicyError("git could not list the CI workflows: their paths-ignore rules can't be read. Retry.")
    out = []
    for name in listed:
        if name.endswith((".yml", ".yaml")):
            text = c._git(root, "show", f"{rev}:{name}", timeout=30, proc=True).stdout or ""
            for m in re.finditer(r"(?m)^([ \t]*)paths-ignore:[^\n]*\n((?:\1[ \t]+-[^\n]*\n?)+)", text):
                out += [x.split("#")[0].strip() for x in re.findall(r"-([^\n]*)", m.group(2))]
    return [_glob_re(g) for g in out if g]


def _suite(cmd):
    """T-3666: a test command's words without its job count: -j 6 runs the same tests as -j 2 or none."""
    import shlex
    try:
        words = shlex.split(str(cmd or ""))
    except ValueError:
        return str(cmd)
    out, skip = [], False
    for w in words:
        if skip:
            skip = False
        elif w in ("-j", "--jobs"):
            skip = True
        elif not re.fullmatch(r"-j\d+|--jobs=\d+", w):
            out.append(w)
    return shlex.join(out)


RED_HOLDS = ("red", "conflict", "kept", "semantic")  # T-6097: a verify record in these states holds its merge and the commits after it
RECORD_WAIT_S = 5400  # T-6097: the longest the ship waits for a verify running on the very tree it is about to test
LINE_MAX = 2000  # T-6097: first-parent commits the picker reads: a head that ran 576 ahead of main is one call, not a loop


def _fresh(at):
    from sampo import cli
    d = c.age_days(str(at))
    return d is not None and 0 <= d < cli.CACHE_DAYS


def _proves(r):
    """T-6097: a verify record that shows the whole suite green on its tree (as cli._pm_green_rec reads one): green, no
    revert after it, not a partial run (the affected classes), not narrowed to red classes alone, no class excused as unrelated."""
    return (r.get("state") == "green" and not (r.get("after_reverts") or r.get("partial") or r.get("narrowed")
                                               or r.get("unrelated") or r.get("flaky") or r.get("behind_flaky")) and _fresh(r.get("at")))


UNCACHED_ANCHOR_S = 24 * 3600


def _gate_coverage(p, said, recs):
    """One bounded lookup per release decision. No change to a proof's time or scope on reuse."""
    from sampo import cli, lanes
    configured = c.read_meta(p).get("checks", [])
    if not isinstance(configured, list) or any(not isinstance(s, str) or not s.strip() for s in configured):
        return lambda row, tree: False
    required = {lanes.pm_suite_key(cmd) for cmd in configured}
    suite = lanes.pm_suite_key(said)
    newest = None
    verified = {}

    def train_pass(tree, ran_suite):
        nonlocal newest
        if newest is None:
            newest = {}
            for event in c.gate_history(p):
                data = event.get("data")
                if not isinstance(data, dict):
                    break
                key = data.get("tree")
                if isinstance(key, str):
                    newest.setdefault(key, event)
        # The exact tree field on a check_run is its first 12 hex digits. Never substitute a code-tree match.
        key = tree[:12]
        event = newest.get(key)
        if not event or not event["data"].get("train") or not _fresh(event.get("ts")):
            return False
        results = event["data"].get("results")
        if cli._row_flaw(event, configured, ()):
            return False
        # Only the suite can be partial here. Its verified whole run is the other half of this proof.
        return all(r.get("affected") is None or lanes.pm_suite_key(r["cmd"]) == ran_suite for r in results)

    def front_covers(row, tree, missing):
        # Only a full pass can complete a live front receipt. A green merge alone has no suite identity.
        from sampo import livegate
        sha = c.full_sha(row.get("sha"))
        if not sha or row.get("complete") is not True or row.get("tree") != tree:
            return False
        record = recs.get(sha) or {}
        front = record.get("front")
        if (not isinstance(front, dict) or not _proves(record) or front.get("sha") != sha
                or front.get("tree") != tree or front.get("env") != c.env_id() or not _fresh(front.get("at"))):
            return False
        passed = front.get("passed")
        return (isinstance(passed, list) and all(isinstance(x, str) for x in passed)
                and {livegate.front_key(cmd) for cmd in missing} <= set(passed))

    def covers(row, tree):
        if not c.full_sha(tree):
            return False
        # The caller already matched the requested suite, including legacy job-count variants.
        cmd = row.get("cmd", suite)
        if not isinstance(cmd, str) or not cmd.strip():
            return False
        ran_suite = lanes.pm_suite_key(cmd)
        checks = row.get("checks", [ran_suite])
        if not isinstance(checks, list) or any(not isinstance(x, str) or not x.strip() for x in checks):
            return False
        ran = {lanes.pm_suite_key(x) for x in checks}
        if ran_suite not in ran:
            return False
        if required <= ran or front_covers(row, tree, required - ran):
            return True
        if ran != {ran_suite}:
            return False
        key = tree, ran_suite
        if key not in verified:
            verified[key] = train_pass(*key)
        return verified[key]
    return covers


def _proof_trees(p, root, said, recs, trees=None):
    """T-6097: {tree: how to say the pass} for the trees the verify's records show the whole suite green on, with this ship's
    suite: the full passes (lanes.pm_full_passes, this environment) and the records (lanes.pm_records: green, `proves`),
    each read at the tree of `covered_by or sha` (a merge a later full run covered). `trees` = {sha: tree} already known."""
    from sampo import lanes
    out = {}
    records = lanes.pm_full_passes(p)
    covers = _gate_coverage(p, said, recs)
    if os.path.isfile(os.path.join(p.dir, "run.require-proof")):
        # A green merge record alone has no suite identity, and older receipts may describe resumed subsets.
        fresh = [x for x in records if x.get("cmd") == lanes.pm_suite_key(said) and _fresh(x.get("at"))
                 and covers(x, x.get("tree"))]
        passes = lanes.pm_strict_passes(p, root, fresh) or {}
        return {tree: f"the verified full suite on {sha[:9]}" for sha, tree in passes.items()
                if lanes.pm_standing_pass(root, sha, passes)}
    # Ordinary projects retain legacy full rows without a complete flag.
    # A broken receipt cannot support either a direct pass or a cached one.
    requested, env = _suite(said), c.env_id()
    rows = [x for x in records if x.get("env") == env and x.get("complete", True) is True
            and isinstance(x.get("cached", False), bool) and lanes._whole_pass(x, allow_cached=True)
            and _suite(x.get("cmd")) == requested and c.full_sha(x.get("sha")) and c.full_sha(x.get("tree"))]
    known = dict(trees or {})
    known.update(c.commit_trees(root, (x["sha"] for x in rows if x["sha"] not in known)))
    rows = [x for x in rows if known.get(x["sha"]) == x["tree"] and covers(x, x["tree"])]
    # T-6565: a cached sweep's pass counts only beside an uncached one under a day old (that one may itself be past
    # CACHE_DAYS): the cache can't see a class's blind reads, and the daily uncached run is what bounds that
    ages = [c.age_days(str(x.get("at"))) for x in rows if not x.get("cached")]
    anchored = any(d is not None and 0 <= d * 86400 < UNCACHED_ANCHOR_S for d in ages)
    for x in rows:
        if not _fresh(x.get("at")) or (x.get("cached") and not anchored):
            continue
        out[str(x.get("tree"))] = (f"the post-merge verify's {'cached ' if x.get('cached') else ''}full run on "
                                   f"{str(x.get('sha'))[:9]} ({x.get('at')})")
    suite = lanes.pm_cmd(root, uncached=True, p=p)  # a record carries no command: it ran the project's own suite
    if suite and _suite(suite) == _suite(said):
        for sha, r in recs.items():
            if not _proves(r) or not (r.get("uncached") or anchored):  # T-6565: a cached sweep's record, as its pass
                continue
            of = str(r.get("covered_by") or sha)
            tree = known.get(of) or _git(root, "rev-parse", "--verify", "-q", f"{of}^{{tree}}", ok=True).strip()
            if tree and covers(r, tree):
                out.setdefault(tree, f"the post-merge verify's full run (record on {sha[:9]}, green, {r.get('at')})")
    return out


def _verified(p, root, said, base, last, at="HEAD", pin=""):
    """T-3666, T-6097: what the verify's records say of HEAD's first-parent line that main and the last ship lack:
    (target, how, held, pin). `target` is the newest commit whose tree the verify passed in full (a full pass or a green
    record: _proof_trees) with this ship's suite, `how` says which; None when none did. `held` is (the commit below the
    oldest red record, that record's merge) when a red record holds a merge: it and every commit after it stay off the
    ship (the commit below is "" when the red merge is the oldest one unshipped). `pin` is the stored cut run's target
    when it is still on the line below the red. The default fm check runs lint gates too: never the suite."""
    from sampo import lanes
    line = _git(root, "log", "--first-parent", "-n", str(LINE_MAX), "--format=%H %T", at, f"^{base}",
                *([f"^{last}"] if last else []), ok=True).split()
    shas, trees = line[::2], line[1::2]
    recs = lanes.pm_records(p)
    red = [i for i, s in enumerate(shas) if (recs.get(s) or {}).get("state") in RED_HOLDS]
    top = max(red) + 1 if red else 0
    held = (shas[top] if top < len(shas) else "", shas[max(red)]) if red else None
    if not said:  # no suite to match a proof with: a red merge holds all the same
        return None, None, held, ""
    proof = _proof_trees(p, root, said, recs, dict(zip(shas, trees)))
    for sha, tree in zip(shas[top:], trees[top:]):
        if tree in proof and (not last or c._git(root, "merge-base", "--is-ancestor", last, sha, timeout=60,
                                                 proc=True).returncode == 0):
            return sha, proof[tree], held, ""
    return None, None, held, pin if pin in shas[top:] else ""


def _verify_on_tree(p, root, said, tested):
    """T-6097: the pass a verify running on `tested`'s tree leaves: the ship waits for it (at most RECORD_WAIT_S) instead
    of running the same suite beside it, then reads the records again. How to say the pass, or None (none running, it ended
    red or gone: the suite runs). Reads only the records of merges a verify is running now."""
    from sampo import lanes
    if not said or not tested:
        return None

    def running():
        return [s for s, r in lanes.pm_records(p).items() if r.get("state") == "running" and not lanes._pm_dead(r)
                and _git(root, "rev-parse", "--verify", "-q", f"{r.get('run_at') or s}^{{tree}}", ok=True).strip() == tested]
    mine = running()
    if mine:
        c.wait_while(lambda: any(((lanes._pm_rec(p, s) or {}).get("state") == "running"
                                  and not lanes._pm_dead(lanes._pm_rec(p, s) or {})) for s in mine),
                     f"the post-merge verify running on {mine[0][:9]}", "fm ship", limit=RECORD_WAIT_S, out=sys.stdout)
    recs = lanes.pm_records(p)
    return _proof_trees(p, root, said, recs).get(tested)


def _settle_verify(p, root, target, tested, test, hit, code, tail):
    """T-6012: the ship's own suite, run on `tested` (the tree it ran on), settles the post-merge verify's pending records
    (lanes.pm_ship_settle) when it is a full run on the very tree of `target`: the project's own suite command (not the gates'
    fm check), no reuse (`hit`: it ran nothing), the tree equal to target's (the ship tests main's tree plus the picks: when
    main holds more, the run says nothing of target). `code` is the run's final exit. Returns the shas covered; never
    raises: the ship stands, the verify runs what is left."""
    from sampo import lanes
    try:
        if hit or not test:
            return []
        import shlex
        if _suite(shlex.join(test)) != _suite(lanes.pm_cmd(root, uncached=True, p=p)):
            return []
        if not tested or _git(root, "rev-parse", f"{target}^{{tree}}", ok=True).strip() != tested:
            return []
        return lanes.pm_ship_settle(p, root, target, code, tail)
    except Exception as e:  # a convenience
        print(f"post-merge verify settle skipped: {c.fit(c.plain(str(e)), 120)}", flush=True)
        return []


def _gated_pass(p, root, wt, base, said, target="HEAD", full=None):
    """T-3468: the gates' pass (a train's or a full fm check's) that already covers the tree about to be pushed, or
    None. It holds when the ship's test is the gates' own (the default fm check, or one of the configured checks),
    HEAD's code tree passed every configured gate, the shipped commits change no CI workflow (they supply the ignore
    globs), and the pushed tree differs from HEAD's in no CI workflow and no Python file under plugin/. After a train
    the ship ran the whole suite again on the same code (14-20 min at load). Returns (the pass or None, the differing
    files besides CI-skipped ones (paths-ignore: the tower's shards) and the sync mirror's notes): T-3533, the tower's
    stats or a CHANGELOG.md main changed, whose affected tests the caller runs instead of the suite (17-25 min).
    T-3666: `target`, the commit shipped (HEAD or a verified one); `full`, the post-merge verify's pass on its tree
    (_verified matched the suite), which stands in for the gates'."""
    import shlex
    from sampo import cli
    checks = list(c.read_meta(p).get("checks") or [])
    norm = lambda s: shlex.join(shlex.split(s))  # noqa: E731
    head = _git(root, "rev-parse", f"{target}^{{tree}}").strip()
    pushed = _git(wt, "rev-parse", "HEAD^{tree}").strip()
    if not head or not pushed or not full and (not checks or (said and norm(said) not in {norm(x) for x in checks})):
        return None, []
    if _git(wt, "diff", "--name-only", base, "HEAD", "--", ".github").strip():
        return None, []
    ignored = _ci_ignored(wt, "HEAD")
    rest_r = c._git(root, "diff", "--name-only", "-z", "--no-renames", head, pushed, timeout=300, proc=True)
    listed = c.git_paths(rest_r.stdout) if rest_r.returncode == 0 else None
    if listed is None:  # the files left after the mirror and ignore rules decide whether the full run is due: no full run
        return None, []
    rest = [f for f in listed
            if not ((f.startswith(c.MIRROR_DIRS) and f.endswith(".md")) or any(g.match(f) for g in ignored))]
    if any(f.startswith(".github/") or (f.startswith("plugin/") and f.endswith(".py")) for f in rest):
        return None, []
    if full:
        return full, rest
    hit = cli._cached_pass(p, checks, head[:12], (), c.code_tree(root, head))
    return (f"the gates' pass ({hit})" if hit else None), rest


def _recorded_red(p):
    """T-6196: {class: task id} of the failing classes the open baseline tasks recorded red (the baseline capture's
    ledger line, oldest first): a class a task first recorded is its own. A pytest id names no unittest class: left out.
    T-6831 review: trunk's inherited red classes (T-6573) are listed with or without an open baseline task (the ask: while
    trunk is known red)."""
    from sampo import lanes
    out = {}
    for cls in lanes._pm_known_red(p):
        out.setdefault(cls, "trunk")
    open_ = {b.id for b in c.load_briefs(p) if b.meta.get("baseline") and b.status not in c.CLOSED}
    for e in (c.ledger_events(p, kinds=["baseline_red"]) if open_ else []):
        if e.get("task") not in open_:
            continue
        for n in (e.get("data") or {}).get("failing") or []:
            cls = _class_id(n)
            if cls and "::" not in str(n):
                out.setdefault(cls, e["task"])
    return out


def _class_id(n):
    """T-6831: the class a failing name names, `mod.Class` or `mod.Class.test_method`: a package prefix
    (`plugin.tests.test_x.C.test_y`) is not part of it, so that name gives `test_x.C`. "" when it names no class."""
    m = re.match(r"[A-Za-z_][\w.]*", str(n).strip())
    parts = m.group(0).rstrip(".").split(".") if m else []
    if len(parts) >= 3 and parts[-1].startswith("test"):
        parts = parts[:-1]  # the method
    return ".".join(parts[-2:]) if len(parts) >= 2 else ""


RED_FIRST_S = 900  # T-6196: the recorded red classes alone, on a quiet machine (the suite's own bound is 7200 s)


class _RedCut(Exception):
    """T-6831: the land's SIGTERM ended the recorded run (its watch raised): a refusal, not the ship's death."""


_NO_MATCH_LINE = re.compile(r"run\.py: no test matches ([^\n;]+)(?:; did you mean [^\n]*)?")


def _runner_no_match(out):
    """T-12459: the names of run.py's own "no test matches" line when it is the whole output (its early exit prints
    only that line), else None. A test that prints the same words inside a run that ran says nothing of the runner."""
    lines = [x.strip() for x in str(out or "").splitlines() if x.strip()]
    m = _NO_MATCH_LINE.fullmatch(lines[0]) if len(lines) == 1 else None
    return m.group(1) if m else None


def _baseline_red_first(p, wt, env):
    """T-6831: _red_first_runs with a SIGTERM (the land's cap) ending its run as the run's own deadline does: a refusal
    (nothing pushed), never the ship killed mid-run and never the suite after it (T-6097's rule for _run_test)."""
    ended, armed, old = [], False, None
    try:
        old = signal.signal(signal.SIGTERM, lambda signum, frame: ended.append(signum))
        armed = True
    except ValueError:  # not the main thread: the default stands
        pass
    try:
        res = _red_first_runs(p, wt, env, ended)
    except _RedCut:
        print("red first: the land ended the recorded run (SIGTERM); refused, the suite does not run", flush=True)
        return 143, "the recorded classes were stopped by SIGTERM (the land's cap): nothing was pushed"
    finally:
        if armed:
            signal.signal(signal.SIGTERM, signal.SIG_DFL if old is None else old)
    if res is None and ended:  # T-6831: a cap that landed after the last watch tick still refuses; the suite never runs
        print("red first: the land ended the recorded run (SIGTERM) after its last check; refused, the suite does not run",
              flush=True)
        return 143, "the recorded classes were stopped by SIGTERM (the land's cap): nothing was pushed"
    return res


_GREEN = (None, frozenset())  # T-8203: (tree, classes) that ran green on it in this ship: the newest tree only


def _record_green(wt, classes):
    """T-8203: these classes ran green on wt's tree, so a red-first run on that same tree does not run them again. Keyed on
    the tree (worktree_tree), so a changed tree never reuses a record."""
    global _GREEN
    tree = c.worktree_tree(wt)
    if tree:
        _GREEN = (tree, (_GREEN[1] if _GREEN[0] == tree else frozenset()) | frozenset(classes))


def _green_here(wt):
    """T-8203: the classes that ran green on wt's current tree in this ship (none for another tree)."""
    tree = c.worktree_tree(wt)
    return set(_GREEN[1]) if tree and _GREEN[0] == tree else set()


def _red_first_runs(p, wt, env, ended):
    """T-6196: the classes an open baseline task recorded red run first, alone (minutes, not the suite): (exit code, output)
    when any of them still fails (a ship refuses at once, the suite does not run), else None (the run goes on as before).
    None too when no open baseline names a class or the tree has no tests/run.py (a repo that is not Sampo's).
    T-8203: a class already green on this tree (the rerun before it) is not run twice."""
    recorded = _recorded_red(p)
    run_py = os.path.join(wt, "plugin", "tests", "run.py")
    names = sorted(k for k in recorded if re.fullmatch(r"[\w.]+", k))
    if names and (done := _green_here(wt)):
        names = [k for k in names if k not in done]
        if not names:
            print("red first: its classes are green on this tree already; the suite runs", flush=True)
            return None
    if not names or not os.path.isfile(run_py):
        return None
    import shlex
    print(f"red first: {len(names)} class(es) an open baseline task recorded red: {c.joinmore(names, 5)}", flush=True)
    def watch():  # run_command calls it every second meanwhile: a SIGTERM that arrived ends the run (T-6831)
        if ended:
            raise _RedCut()
    while True:
        code, out = c.run_command(wt, f"{shlex.quote(sys.executable)} plugin/tests/run.py {' '.join(names)}", _red_first_timeout(),
                                  env=env, niced=True, origin="ship", watch=watch, watch_every=1.0)
        if not code:
            print("red first: all green; the suite runs", flush=True)
            _record_green(wt, names)  # T-8203: the next red-first pass on this tree skips them
            return None
        no_match = _runner_no_match(out)  # T-6831: a recorded class renamed or deleted matches no test, and
        if no_match is not None:  # run.py stops before any class runs: drop the names it names and run the rest, so a
            # still-red one refuses (T-12459: only run.py's own line, never a test's output)
            named = set(re.split(r"[\s,;]+", no_match.strip()))  # run.py names a class as typed
            gone = {n for n in names if n in named or n.replace(".", "::", 1) in named}
            if not gone:
                print("red first: a recorded class matches no test; the suite runs", flush=True)
                return None
            names = [n for n in names if n not in gone]
            print(f"red first: {c.joinmore(sorted(gone), 3)} match no test (dropped); the rest run first", flush=True)
            if not names:
                print("red first: no recorded class is left to run; the suite runs", flush=True)
                return None
            continue
        # T-6573: a known red stands until a run says otherwise: still red, or timed out (no verdict, T-6831: a loaded host,
        # or run.py ending itself under FM_RUN_DEADLINE), the ship refuses at once and the suite never runs
        timed = code == 124 and ("timed out after" in str(out) or "stopped at its deadline" in str(out))
        why = "timed out (no verdict)" if timed else f"still red ({c.joinmore(names, 5)}; exit {code})"
        print(f"red first: {why}: refused at once, the suite does not run", flush=True)
        return code, out


def _run_test(p, wt, base, env, test, log, run_id=None):
    """The ship's own run in the scratch tree, streamed: the affected tests first, then `test`. (exit code, the last
    1 MB of its output). T-5046: `run_id` is stamped on the record its tests/run.py leaves (this run's alone, not the
    affected stage's), so a refusal reads the failing tests there."""
    _affected_first(p, wt, base, env)  # T-2323: a red linked test stops the ship in minutes, not after the suite
    env = {**env, c.RUN_ID_ENV: run_id} if run_id else env
    env = {**env, c.ORIGIN_ENV: "ship"}  # T-6006: the `sampo check` it runs is metered as the ship's; its run stays full (no reuse)
    with open(log, "wb") as out, open(log, "rb") as rd:
        try:
            proc = subprocess.Popen(c.nice_argv(test), cwd=wt, stdin=subprocess.DEVNULL, env=env, stdout=out,
                                    stderr=subprocess.STDOUT)  # T-4197: a ship's run yields to the user's session
        except OSError as e:
            _err(f"--test {test[0]!r} couldn't run ({e.strerror}); nothing was pushed")
        dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
        ended, armed = [], False  # T-6097: a SIGTERM (the land's cap) ends the run the way its deadline does, not the ship at once
        try:
            old = signal.signal(signal.SIGTERM, lambda signum, frame: ended.append(signum))
            armed = True
        except ValueError:  # not the main thread: the default stands
            old = None
        try:
            while True:
                done = proc.poll() is not None
                chunk = rd.read()
                if chunk:
                    print(dec.decode(chunk), end="", flush=True)
                if done:
                    break
                if ended:  # the suite names the classes it never ran, and the ship keeps them for the next ship
                    ended.clear()
                    with contextlib.suppress(OSError):
                        killsafe.kill(proc.pid, signal.SIGTERM)
                time.sleep(0.1)
        finally:
            if armed:
                signal.signal(signal.SIGTERM, signal.SIG_DFL if old is None else old)
        rd.seek(max(0, os.path.getsize(log) - 1_000_000))  # the last 1 MB, for the baseline capture
        return proc.returncode, rd.read().decode("utf-8", errors="replace")


RED_RERUN_S = 900  # the red classes alone, on a quiet machine
LOAD_WAIT_S = 60  # c.wait_for_load never waits over this (T-3144)


def _phase_timeout(base, phase, most=None):
    """T-5985: a run's bound inside a ship phase: `base` scaled by the host's load (T-4197), at most `most` when given, and
    never past what the land allows `phase` (it kills the ship at that bound) less the load wait before it and a margin:
    a heavy load must end the run itself, with its own line, before the land ends the whole ship. 1 s at the least."""
    scaled = c.load_scaled(base)
    return max(1.0, min(scaled if most is None else min(scaled, most), ship_caps()[phase] - LOAD_WAIT_S - 30))


def _rerun_timeout():
    """T-5985: the rerun alone's run timeout (RED_RERUN_S) inside the "rerun" phase."""
    return _phase_timeout(RED_RERUN_S, "rerun")


def _red_first_timeout():
    """T-6831: the recorded red classes' run bound: a loaded host gets a longer run than RED_FIRST_S, not a refusal at a
    fixed 900 s, but never past RED_FIRST_S * 3 (minutes, not the suite's hours, whatever the load) nor the suite phase."""
    return _phase_timeout(RED_FIRST_S, "suite", most=RED_FIRST_S * 3)


def _rerun_red(wt, out, code, env, said=None):
    """T-3435: the classes a red run names, rerun alone after a load wait (the post-merge suite's helpers, T-3216).
    Returns the flaky classes when every one is green alone, None when any is still red (or can't run alone).
    T-4739: `said` (a list) gets what happened to the rerun, for the refusal that follows a None."""
    from sampo import lanes
    said = [] if said is None else said
    if code in (124, 143):  # T-6097: 143, a run the land ended with SIGTERM, is a cut like its deadline
        said.append("the run timed out, so it was not rerun alone")
        return None
    classes = lanes.pm_classes(out, code)
    again = lanes.pm_rerun_cmd(wt, classes)
    if not again:
        said.append("the failure could not be rerun alone (no class named, or no runner for one)")
        return None
    c.wait_for_load("sampo ship", out=sys.stdout)
    print(f"{', '.join(classes)} failed in the full run; rerunning alone", flush=True)
    if c.run_command(wt, again, _rerun_timeout(), env=env, niced=True, origin="ship")[0]:  # T-4197, T-5985
        said.append("the rerun alone also failed")
        return None
    print(f"flaky (red in the full run, green alone): {', '.join(classes)}", flush=True)
    return classes


def _prior_red(p):
    """T-7502: the classes the newest ship that ran a suite named red (ship_done's uncapped `classes`). [] when that ship
    was green, or red without a class to name (a refusal for a gate, a push that failed)."""
    for e in reversed(c.ledger_tail(p, 400, ["ship_done"]) or []):
        d = e.get("data") if isinstance(e, dict) else None
        if not isinstance(d, dict):
            continue
        if not d.get("exit"):
            return []
        return [k for k in d.get("classes") or [] if isinstance(k, str) and re.fullmatch(r"[\w.]+", k)]
    return []


def _red_first(p, wt, test, env):
    """T-7502: before the suite on a red trunk, the classes the newest red ship named. run.py's records show them red on the
    inputs this tree gives (all of them, unchanged): refuse now, no run. Any moved: they run alone first; still red refuses
    without the suite, all green returns None (the suite runs as it does on a green trunk). None too when nothing is known
    of a red ship's classes, or when the rerun can't tell (it timed out, or can't run alone). Returns the refusal text.
    The classes go out as `failed class:` lines, so the ship_done record of this refusal keeps them for the next ship."""
    from sampo import lanes, train
    t0 = time.monotonic()
    try:
        classes = _prior_red(p)
        if not classes:
            return None
        known = train._known_red(wt, set(classes))
        if known is None:  # T-6707 review: run.py is missing or can't answer: no class is known, so the suite runs (no TypeError)
            return None
        moved = [k for k in classes if k not in known]
        carried = "".join(f"\n  failed class: {k}" for k in classes)
        if not moved:
            why = (f"the last red ship's {len(classes)} class{'es' if len(classes) > 1 else ''} "
                   f"({c.joinmore(classes, 6)}) are still red on unchanged inputs: refused without the suite (T-7502), "
                   f"in {time.monotonic() - t0:.0f}s; rerun: {lanes.pm_rerun_cmd(wt, classes) or 'the suite'}")
            _failfast_log(p, classes, moved, False, "refused", t0)
            return why + carried
        again = lanes.pm_rerun_cmd(wt, classes)
        if not again:
            return None
        c.wait_for_load("sampo ship", out=sys.stdout)
        print(f"{c.joinmore(moved, 4)} moved since their red record: rerunning {len(classes)} red class"
              f"{'es' if len(classes) > 1 else ''} alone before the suite", flush=True)
        code, out = c.run_command(wt, again, _rerun_timeout(), env=env, niced=True, origin="ship")
    except Exception as e:  # a convenience: the suite runs
        print(f"red-first skipped: {c.fit(c.plain(str(e)), 120)}", flush=True)
        return None
    if code in (124, 143):  # a cut is no verdict: the suite decides
        _failfast_log(p, classes, moved, True, "cut", t0)
        return None
    if not code:
        print(f"all {len(classes)} red class{'es' if len(classes) > 1 else ''} green alone: the suite runs", flush=True)
        _record_green(wt, classes)  # T-8203: the baseline's red-first pass on this tree does not run them again
        _failfast_log(p, classes, moved, True, "green", t0)
        return None
    still = [k for k in lanes.pm_classes(out, code) if not k.startswith("suite exit")] or classes
    why = (f"still red alone after their inputs moved: {c.joinmore(still, 6)}; refused without the suite (T-7502), "
           f"in {time.monotonic() - t0:.0f}s; rerun: {again}")
    _failfast_log(p, classes, moved, True, "still red", t0)
    return why + "".join(f"\n  failed class: {k}" for k in still)


def _failfast_log(p, classes, moved, rerun, outcome, t0):
    """T-7502: the ledger's ship_failfast row: the classes, which moved, whether they ran, the outcome and the seconds."""
    try:
        c.log_event(p, "ship_failfast", data={"classes": classes, "moved": moved, "rerun": rerun, "outcome": outcome,
                                              "seconds": round(time.monotonic() - t0, 1)})
    except Exception:  # noqa: BLE001 — a row that can't be written never changes the verdict
        pass


RESUME_MAX = 1500  # T-6097: classes a cut run may leave for the next ship to run alone: more is a whole run's work


def _resume_classes(code, out):
    """T-6097: the classes a ship's suite never ran when a deadline or a SIGTERM cut it (exit 124 or 143) and nothing else
    happened: no red, no class killed while it ran. [] otherwise (and over RESUME_MAX: a list cut short would skip classes)."""
    if code not in (124, 143) or _TEST_RED.search(out or "") or _hung(out or ""):
        return []
    names = _NOT_RUN.findall(out or "")
    return names if len(names) <= RESUME_MAX else []


def _suite_is_verify(p, root, said):
    from sampo import lanes
    return bool(said) and _suite(said) == _suite(lanes.pm_cmd(root, uncached=True, p=p))


def _keep_resume(p, root, wt, target, tested, said, code, out):
    """T-6097: a cut run's unrun classes, in the project's meta, on the tree it ran: the next ship on that tree runs only
    them. Only the project's own suite (what lanes.pm_rerun_cmd can run by class). Never raises."""
    try:
        names = _resume_classes(code, out)
        from sampo import lanes
        if names and tested and _suite_is_verify(p, root, said) and lanes.pm_rerun_cmd(wt, names):
            c.update_meta(p, ship_resume={"target": target, "tree": tested, "cmd": _suite(said), "env": c.env_id(),
                                          "not_run": names, "at": c.now()})
            print(f"the run was cut: its {len(names)} unrun class{'es' if len(names) > 1 else ''} are kept, "
                  "so the next ship on this tree runs only them", flush=True)
    except Exception as e:  # a convenience
        print(f"cut run not kept: {c.fit(c.plain(str(e)), 120)}", flush=True)


def _resume_cmd(p, root, wt, keep, tested, said):
    """T-6097: the argv that runs only the classes a cut ship left, when `keep` (meta's ship_resume) is for this tree, this
    suite and environment and is fresh; [] (the whole suite) otherwise."""
    import shlex
    from sampo import lanes
    names = keep.get("not_run") if isinstance(keep, dict) else None
    if (not names or not isinstance(names, list) or not all(isinstance(x, str) for x in names) or not tested
            or keep.get("tree") != tested or keep.get("env") != c.env_id() or not _fresh(keep.get("at"))
            or _suite(keep.get("cmd")) != _suite(said) or not _suite_is_verify(p, root, said)):
        return []
    try:
        return shlex.split(lanes.pm_rerun_cmd(wt, names))
    except ValueError:
        return []


def _remaining_checks(p, b, wt, tested, said, env):
    """An explicit ship suite only proves that command. Run other configured gates on the same scratch tree."""
    from sampo import cli, lanes
    checks = c.read_meta(p).get("checks", [])
    if not isinstance(checks, list) or any(not isinstance(x, str) or not x.strip() for x in checks):
        _err("invalid project checks, nothing was pushed")
    passed = []
    for cmd in dict.fromkeys(checks):
        if lanes.pm_suite_key(cmd) == lanes.pm_suite_key(said):
            continue
        if (_git(wt, "rev-parse", "HEAD^{tree}").strip() != tested
                or lanes._pm_reset(wt, "HEAD").returncode):
            _err("could not restore the tested ship tree, nothing was pushed")
        cli.guard_stored(p, b, cmd, root=wt)
        code, out = c.run_command(wt, cmd, c.load_scaled(3600), env=env, niced=True, origin="ship")
        if code or lanes._pm_incomplete(code, out):
            _err(f"configured check failed ({c.cmd_for_log(cmd, 160)}), nothing was pushed")
        passed.append(cmd)
    if checks != c.read_meta(p).get("checks", []):
        _err("the configured checks changed during verification, nothing was pushed")
    return passed


def _record_pass(p, root, target, tested, said, test, checks=()):
    """T-6097: the ship's own green whole-suite run on `target`'s tree is a full pass, as the verify's own is: the next ship
    reads it. Never raises."""
    from sampo import lanes
    try:
        import shlex
        if _suite_is_verify(p, root, said) and tested and _git(root, "rev-parse", f"{target}^{{tree}}", ok=True).strip() == tested:
            lanes.pm_full_pass(p, root, target, shlex.join(test), checks=checks)
    except Exception as e:  # a convenience
        print(f"full pass not recorded: {c.fit(c.plain(str(e)), 120)}", flush=True)


def _red_names(out):
    """T-4739: the classes a red full run names (run.py's `failed class:` block, else the failing tests' classes)."""
    listed = re.findall(r"(?m)^  failed class: ([\w.]+)\s*$", out or "")
    if listed:
        return sorted(set(listed))
    return sorted({t.rpartition(".")[0] or t for t in c.failing_tests(out)})  # unittest's mod.Class.test, else the name


RED_CARRY_MAX = 60  # T-10416: at most this many named tests in the train's existing extra run
_RED_SELECTOR = re.compile(r"test_\w+(?:\.[A-Za-z_]\w*)?", re.ASCII)


def _red_selectors(names):
    """Only bounded module[.Class] selectors can reach the runner or a captured verify command."""
    kept = {}
    for name in names:
        if isinstance(name, str) and len(name) <= 200 and _RED_SELECTOR.fullmatch(name):
            kept[name] = None
            if len(kept) == RED_CARRY_MAX:
                break
    return list(kept)


def _red_rows(meta):
    # Ship tests its picks, smoke tests a clean export. A pass of one proves nothing about the other.
    rows = meta.get("ship_red")
    return rows if isinstance(rows, dict) else {}


def red_carried(p):
    """T-14192: seven days of signal, independent of any verdict, task status or shipping grant."""
    try:
        rows = _red_rows(c.read_meta(p))
    except (OSError, ValueError, TypeError, AttributeError):
        return []
    names = []
    for source in ("ship", "smoke"):
        row = rows.get(source)
        if isinstance(row, dict) and isinstance(row.get("classes"), list):
            age = c.age_days(row.get("at"))
            if age is not None and 0 <= age < 7:
                names.extend(_red_selectors(row["classes"]))
    return _red_selectors(names)


def _keep_red(p, names, tree, source, *, captured=False):
    """Keep only observed failures. Reuse the train's single urgent trunk-red owner outside the lock."""
    names = _red_selectors(names)
    if not tree or not names:
        return
    try:
        from sampo import lanes
        with c.lock(p.dir):
            meta = c.read_meta(p)
            row = {"classes": names, "tree": tree, "at": c.now()}
            meta["ship_red"] = {**_red_rows(meta), source: row}
            c.write_meta(p, meta)
        if not captured:  # cli._baseline already filed or found an urgent FIX for a named test failure
            lanes.trunk_red_capture(p, f"The {source} run failed on tree {tree[:9]}. The next train includes these tests "
                                    "in its live extras. Check the clean tree and its fixtures.", names, tree)
    except Exception as e:  # evidence and capture cannot change a refusal
        print(f"could not record all {source} failures ({type(e).__name__})", flush=True)


def _clear_red(p, source, tree, before):
    """A pass on another tree may retire only the record it saw before testing."""
    if not isinstance(before, dict) or not before.get("tree") or not tree or tree == before["tree"]:
        return
    with c.lock(p.dir):
        meta = c.read_meta(p)
        rows = _red_rows(meta)
        if rows.get(source) == before:
            del rows[source]
            c.write_meta(p, meta)


def _ship_green(p, tree, said, before):
    with contextlib.suppress(Exception):  # the push already succeeded
        if before and _suite_is_verify(p, p.root, said):
            _clear_red(p, "ship", tree, before)


def clean_export_due(p, meta):
    """T-10416: on for Sampo itself unless clean_export_enabled is set to anything but true: five classes, two workers, once
    a night, and a red it finds rides the next train instead of refusing a ship. Only completed probes consume the window."""
    from sampo import replay
    if (meta.get("clean_export_enabled", True) is not True or meta.get("sensitive")
            or os.path.realpath(p.root) != os.path.realpath(replay.repo_root())):
        return False
    last = meta.get("clean_export")
    if isinstance(last, dict) and last.get("state") == "incomplete":
        return True  # a live probe still holds its own lock, a killed one left no verdict
    age = c.age_days(last.get("at")) if isinstance(last, dict) else None
    return age is None or age < 0 or age * 24 >= 20  # T-14004: a stamp in the future is due, not never (age < 0)


def clean_export_smoke(p):
    """Probe the clean tree and isolated home. This subset grants no check or shipping credit."""
    import tarfile
    if not clean_export_due(p, c.read_meta(p)):
        return "skipped", "clean export disabled or already checked"
    # Admission through publication must be exclusive, without holding the project lock during tests.
    with contextlib.ExitStack() as stack:
        try:
            stack.enter_context(c.lock(os.path.join(p.dir, "clean-export"), timeout=0))
        except c.LockTimeout:
            return "skipped", "clean export already in progress"
        meta = c.read_meta(p)
        if not clean_export_due(p, meta):
            return "skipped", "clean export disabled or already checked"
        c.refuse_if_paused(p)
        tree = c.full_sha(c._git(p.root, "rev-parse", "HEAD^{tree}", fresh=True).strip())
        # If archive creation or extraction fails, the last green result is no longer current.
        c.update_meta(p, clean_export={"tree": tree, "at": c.now(), "code": None, "state": "incomplete", "classes": []})
        if not tree:
            return "incomplete", "no tree to export"
        with tempfile.TemporaryDirectory(prefix="sampo-clean-export-") as tmp:
            archive, root, home, state, profile, scratch = (os.path.join(tmp, n) for n in
                                                          ("tree.tar", "repo", "home", "state", "profile", "tmp"))
            for folder in (root, home, state, profile, scratch):
                os.mkdir(folder, 0o700)
            # Archive the immutable tree we will report, even if HEAD moves while we wait.
            if c._git(p.root, "archive", "--format=tar", "-o", archive, tree, timeout=120, proc=True).returncode:
                return "incomplete", "git archive failed"
            with tarfile.open(archive) as tf:
                tf.extractall(root, filter="data")
            os.remove(archive)
            env = dict(PATH=os.defpath, HOME=home, FOREMAN_HOME=home, FOREMAN_STATE=state, CLAUDE_CONFIG_DIR=profile,
                       TMPDIR=scratch, XDG_RUNTIME_DIR=home, FOREMAN_WORKERS="0", FOREMAN_NO_NET="1", SAMPO_NO_JOIN="1",
                       FOREMAN_NO_LOCAL_MODELS="1", FOREMAN_NO_BACKGROUND="1", SAMPO_NO_TEST_CACHE="1", FOREMAN_AUTO_RANK="off")
            cmd = ("python3 plugin/tests/run.py -j 2 test_suite_hygiene::CleanExport test_bench_hooks::HotPathImports "
                   "test_child_launch::LaunchSites test_big_tiers::TiersUnchanged test_card_kinds::Kinds")
            c.refuse_if_paused(p)
            code, output = c.run_command(root, cmd, 900, env=env, niced=True, low=True, origin="probe")
        names = _red_selectors(_red_names(output)) if code == 1 else []
        outcome = "incomplete"
        if re.search(r"(?m)^Ran [1-9]\d* tests?\b", output) and not _NOT_RUN.search(output):
            if code == 0:
                outcome = "green"
            elif names:
                outcome = "red"
        c.update_meta(p, clean_export={"tree": tree, "at": c.now(), "code": code, "state": outcome, "classes": names})
        if outcome == "red":
            _keep_red(p, names, tree, "smoke")
            return outcome, "red in a clean export: " + c.joinmore(names, 5)
        if outcome == "incomplete":
            return outcome, f"incomplete clean export (exit {code})"
        _clear_red(p, "smoke", tree, _red_rows(meta).get("smoke"))
        return outcome, f"clean export passed at {tree[:9]}"


def _keep_output(p, tail, cmd):
    """T-4739: the last 1 MB of a refused ship's test run, in the project's state folder (the scratch tree it ran in is
    gone when the ship ends): its path, or "" when it can't be written. One file, the newest refused run's."""
    path = os.path.join(p.dir, "ship-test.log")
    try:
        c.write_atomic(path, f"{c.now()} the test run of a refused ship: {c.cmd_for_log(cmd, 300)}\n{tail}")
    except OSError:
        return ""
    return path


def _baseline_note(p, got):
    """T-4739: what the baseline capture said, as a clause for the refusal. A task this run filed is 'recorded in T-N';
    one already open (the capture only found it) is named 'already open as T-N' with its age when over a day: it was
    never this run's doing, and a three-day-old task's text can list other tests."""
    for ln in got:
        if m := re.search(r"\bbaseline red: captured (T-\d+)\b", ln):
            return f"baseline recorded in {m.group(1)}"
        if m := re.search(r"\bbaseline still red: (T-\d+)\b", ln):
            b = c.find_brief(p, m.group(1))
            days = c.age_days(b.meta.get("created")) if b else None
            return f"baseline already open as {m.group(1)}" + (f" ({int(days)} days old)" if days and days >= 1 else "")
    return ""


def _owner_note(p, names):
    """T-8894: 'trunk red owned by T-N' when an open trunk-red task owns every red class the refusal names (the lowest
    number), else 'owned by T-N (k of n red classes)' for the one owning most of them; '' for none. It reads briefs only
    (no subprocess, no test run), and a failed read leaves the refusal as it was."""
    try:
        from sampo import lanes
        if not names:
            return ""
        if owner := lanes.trunk_red_owner(p, names):
            return f"trunk red owned by {owner}"
        if rows := lanes.trunk_red_owners(p, names):
            return f"trunk red owned by {rows[0][0]} ({rows[0][1]} of {len(set(names))} red classes)"
    except Exception:  # noqa: BLE001: the refusal is the verdict; the owner is only a pointer
        pass
    return ""


SHOW_TESTS, EXC_WIDTH = 3, 100  # T-5046: the failing tests a refusal names with their exception, and an exception's width


def _red_tests(wt, tail, cmd, run_id):
    """T-5046: [(class, test, its exception line)] a red full run failed, so a refusal names them without a second run.
    T-5092: read through core.first_failures, the one reader the train's probe notes use too: the record the run's own
    tests/run.py left under `run_id` (it survives a cut or piped output), else the FAIL:/ERROR: blocks of the output's
    tail. A class the record says failed whole has no test. Sorted, so the first ones match the classes a refusal lists first."""
    return c.first_failures(wt, cmd, run_id, tail)


_block_failures = c.block_failures  # T-5092: moved to core with the reader; the old name stays for its callers


def _tests_clause(tests, room=None):
    """T-5046: `first failures: a.A.t: ValueError: x; …` for the first SHOW_TESTS tests, then a count; '' for none. `room`
    is the characters the clause may take: each exception is cut to fit it (not below 30), else fewer tests are named
    (one at least), the count always says how many are left out."""
    if not tests:
        return ""
    text = ""
    for n in range(min(SHOW_TESTS, len(tests)), 0, -1):
        more = len(tests) - n
        tail = f" (+{more} more)" if more > 0 else ""
        for width in range(EXC_WIDTH, 29, -10):
            shown = [(f"{k}.{t}" if t else k) + (f": {c.fit(c.redact(c.plain(e)), width)}" if e else "") for k, t, e in tests[:n]]  # plain first: it joins a token a zero-width character split
            text = "first failures: " + "; ".join(shown) + tail
            if room is None or len(text) <= room:
                return text
    return text


def _full_refusal(p, tail, failed, said, got, cmd, wt=None, run_id=None, *, tested=None):
    """T-4739: the one line a refused full run says: the failed classes (five, then a count), what the rerun alone did, the
    baseline task and the file holding the run's output. Never the whole output. T-5046: and the first three failing tests
    with their exception, from the first run's record (`run_id`, read in `wt`) or its output, so no rerun is needed."""
    tests = _red_tests(wt, tail, cmd, run_id)
    names = _red_names(tail) or sorted({k for k, _, _ in tests})  # a cut or piped output names none: the record does
    if tested:
        _keep_red(p, names, tested, "ship", captured=bool(got))
    what = (f"failing {c.joinmore(names, 5)}" if names else f"no failing class named (exit {failed})")
    path = _keep_output(p, tail, cmd)
    from sampo import train
    head, end = "the test failed in the scratch tree: ", "; nothing was pushed"
    cut = not names and not _TEST_RED.search(tail or "") and failed in (-15, -9, 143, 137, 124)
    if cut and (notrun := _NOT_RUN.findall(tail or "")):
        # T-9174: the run was ended with classes never started: it ran out of time, nothing failed
        head, what = "the suite ran out of time in the scratch tree: ", f"not run: {c.joinmore(notrun, 5)}"
    elif cut:
        # Only the parent that enforced the phase deadline knows if a signal was a timeout.
        cause = f" after {signal.Signals(-failed).name}" if failed < 0 else ""
        head = f"the suite was incomplete{cause} in the scratch tree: "
    fixed = [what + (f" ({'; '.join(said)})" if said else ""), _baseline_note(p, got), _owner_note(p, names),
             f"full output: {path}" if path else ""]
    room = train.REFUSAL_ROOM - len(head) - len(end) - len("; ".join(x for x in fixed if x)) - 2  # the width train keeps of a refusal
    clause = _tests_clause(tests, room)
    parts = [fixed[0], clause, *fixed[1:]]
    return head + "; ".join(x for x in parts if x) + end


SLOTS_CUT = "ran out of time waiting for test slots"  # T-4718: a ship's affected run cut by its limit, no test failed
_NOT_RUN = re.compile(r"^  not run class: ([\w.]+)\s*$", re.M)
_TEST_RED = re.compile(r"^(?:FAIL|ERROR): |^FAILED \(|^  failed class: ", re.M)


def _cut_only(code, out):
    """T-4718: the classes a run.py run cut at its deadline never started, when that is all that happened (exit 124, a
    class named, no FAIL/ERROR/failed class in the output): [] otherwise, so a real red is never taken for a wait. A
    class run.py killed "still running at the run's deadline" started and never ended: hung (or too slow), not starved
    of slots: not a cut either (a retry would hang again)."""
    if code != 124 or _TEST_RED.search(out) or _hung(out):
        return []
    return _NOT_RUN.findall(out)


def _hung(out):
    """The classes run.py killed at the run's deadline while they ran ('==== class' blocks naming it): they started."""
    return [b.split("\n", 1)[0].strip() for b in re.split(r"^==== ", out, flags=re.M)[1:]
            if "still running at the run's deadline" in b]


# T-4788: the affected stage is an early warning, not a second full run. Ship-1116a (2026-11-16): 208 affected files
# (6429 tests, 3846 CPU s) at load 13-16 could not finish in 900 s; two healthy classes 10 s in were blamed as hung.
AFFECTED_OLD, AFFECTED_FLOOR, AFFECTED_CEIL = 900, 300, 1500  # the limit with no record; the scaled limit's bounds (s)
AFFECTED_SHARE = 1 / 3  # an affected set over this share of the suite is the full check's work
AFFECTED_MARGIN, AFFECTED_SETUP, AFFECTED_FREE_MIN = 1.5, 60, 2.0  # x the estimate, plus startup s; at least 2 free CPUs
HUNG_TIMES, HUNG_PLUS, HUNG_NO_RECORD = 3, 120, 300  # a killed class is hung past x its record + s (no record: s in)


_READ_TIMES = ("import sys, json; sys.path.insert(0, sys.argv[1]); import run\n"
               "try:\n    jobs = min(run.slot_count(), run.usable_cpus(run._cgroup_dir())) or run.usable_cpus(run._cgroup_dir())\n"
               "except Exception:\n    jobs = 0\n"
               "print(json.dumps([run.load_times(), jobs]))\n")


def _run_times(wt, cmd, env=None, wait=30):
    """T-4788: ({class or job id: recorded wall seconds}, the suite's module names, the -j the run will use or 0) for a
    command that runs the tree's own tests/run.py: its timing record and default -j, read by that run.py in a child
    (never imported here; `env`, the ship's own without GIT_*, else this process's without them; its own session, killed
    with everything it started after `wait` s). The record keeps only finite non-negative numbers. ({}, set(), 0) for any
    other runner; the record {} and -j 0 when they can't be read, so the caller falls back to the file count."""
    tests = os.path.join(wt, "plugin", "tests")
    if "run.py" not in cmd:
        return {}, set(), 0
    try:
        suite = {f[:-3] for f in os.listdir(tests) if f.startswith("test_") and f.endswith(".py")}
    except OSError:
        return {}, set(), 0
    if env is None:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    got, jobs, proc = {}, 0, None
    try:
        proc = subprocess.Popen([sys.executable, "-I", "-c", _READ_TIMES, tests], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, cwd=wt, stdin=subprocess.DEVNULL, env=env,
                                start_new_session=True)
        out, _ = proc.communicate(timeout=wait)
        if proc.returncode == 0 and out.strip():
            read = json.loads(out.strip().splitlines()[-1])  # NaN and Infinity parse: sifted below
            got, jobs = read[0], read[1]
    except (OSError, ValueError, IndexError, KeyError, TypeError, subprocess.SubprocessError):
        got, jobs = {}, 0
    finally:  # every exit (clean, too slow, interrupted): the reader's session ends with whatever it left running
        if proc is not None:
            with contextlib.suppress(OSError):
                killsafe.killpg(proc.pid, signal.SIGKILL)
            with contextlib.suppress(OSError, subprocess.SubprocessError):
                proc.wait(timeout=5)  # reaped, so the child is no zombie
    if not isinstance(got, dict):
        got = {}
    good = {k: float(v) for k, v in got.items() if isinstance(k, str) and isinstance(v, (int, float))
            and not isinstance(v, bool) and math.isfinite(v) and v >= 0}
    if m := re.search(r"(?:^|\s)-j\s*(\d+)(?!\S)", cmd):  # the command's own -j beats run.py's default
        jobs = int(m.group(1))
    return good, suite, jobs if isinstance(jobs, int) and not isinstance(jobs, bool) and jobs > 0 else 0


def _affected_limit(tests, times, suite, host, jobs=0):
    """T-4788: (the affected stage's limit in s, a line to say) or (None, the line) to skip the stage for the full check.
    The set's recorded seconds (run.py's own record: wall seconds per class, split jobs not counted twice) over the
    workers it can use: the CPUs the machine has free (its CPU count less its 1-minute load, at least AFFECTED_FREE_MIN),
    never more than `jobs`, the -j the run will use (0: unknown), times AFFECTED_MARGIN: that limit, between
    AFFECTED_FLOOR and AFFECTED_CEIL. Skipped when the set is over AFFECTED_SHARE of the suite (by recorded seconds,
    else by file count) or would not finish under the ceiling. No suite or no usable record (none, or all zero): the
    file count, then the old limit. A host with no CPU count is this machine's."""
    mods = sorted({os.path.basename(t).rsplit(".", 1)[0] for t in tests})
    if not suite or not mods:
        return AFFECTED_OLD, ""
    per = {}
    for k, v in times.items():
        mod, _, rest = k.partition(".")
        if mod in suite and rest and "." not in rest:  # a class's own time, not its split jobs'
            per[mod] = per.get(mod, 0.0) + v
    mine = [m for m in mods if m in per]
    named = f"affected set is {len(mods)} of {len(suite)} test files"
    if len(per) * 2 < len(suite) or len(mine) * 2 < len(mods) or sum(per.values()) <= 0:  # too little of a record
        if len(mods) > len(suite) * AFFECTED_SHARE:
            return None, f"{named} (by file count: no usable run times): the full check covers it"
        return AFFECTED_OLD, ""
    mean = sum(per.values()) / len(per)
    secs = sum(per[m] for m in mine) + (len(mods) - len(mine)) * mean
    all_secs = sum(per.values()) + (len(suite) - len(per)) * mean
    load, cpus = (host or (0, 0))[0], (host or (0, 0))[1] or os.cpu_count() or 1
    free = max(1.0, min(cpus, jobs or cpus, max(AFFECTED_FREE_MIN, cpus - load)))
    want = secs / free * AFFECTED_MARGIN + AFFECTED_SETUP
    figures = f"{secs:.0f} of {all_secs:.0f} recorded s, {secs / all_secs:.0%}"
    if secs > all_secs * AFFECTED_SHARE:
        return None, f"{named} ({figures}): the full check covers it"
    if want > AFFECTED_CEIL:
        return None, (f"{named} ({figures}) would take about {want:.0f} s on {free:.0f} workers, over the "
                      f"{AFFECTED_CEIL} s limit: the full check covers it")
    limit = int(max(AFFECTED_FLOOR, want))
    return limit, f"limit {limit} s: {secs:.0f} recorded s over {free:.0f} workers"


def _killed(out):
    """T-4788: {class or job: s into its own run} of the classes run.py killed at the run's deadline."""
    got = {}
    for b in re.split(r"^==== ", out or "", flags=re.M)[1:]:
        m = re.search(r"still running at the run's deadline \((\d+)s in\)", b)
        if m:
            got[b.split("\n", 1)[0].strip()] = int(m.group(1))
    return got


def _cut_totals(out, times):
    """T-4788: (the classes truly hung, the line a run cut at its limit says) from run.py's own totals. A class is hung
    only when its time in the run is far over its recorded one (HUNG_TIMES x it plus HUNG_PLUS s; no record: over
    HUNG_NO_RECORD s); the others were healthy and unfinished."""
    killed = _killed(out)
    notrun = set(_NOT_RUN.findall(out or ""))
    hung, notes = [], []
    for name, secs in sorted(killed.items()):
        rec = times.get(name) or times.get(name.rpartition(".")[0])
        if secs > (max(HUNG_TIMES * rec, rec + HUNG_PLUS) if rec else HUNG_NO_RECORD):
            hung.append(name)
        notes.append(f"{name} {secs} s in" + (f", recorded {rec:.0f} s" if rec else ", no record"))
    jobs = re.search(r"\((\d+) jobs", out or "")
    done = f"{int(jobs.group(1)) - len(notrun)} of {jobs.group(1)} classes done, " if jobs and notrun else ""
    left = len(notrun - set(killed))
    line = (f"the affected tests ran out of time: {done}{left} not started, {len(killed)} running when it ended "
            f"({c.joinmore(notes, 4)}); no test failed")
    return hung, line


def _sandboxed(cmd):
    """T-14120: the ship's own run of tests/run.py goes under the job sandbox (run.py runs plain where it is not
    available). Only the command that runs changes: the proof keys keep the plain command, so pm_cmd's comparisons hold."""
    if "plugin/tests/run.py" in cmd and "--sandbox" not in cmd.split():
        return f"{cmd} --sandbox"
    return cmd


def _affected_first(p, wt, base, env, only=None):
    """T-2323: fm check's affected-test selection over the range (main..the cherry-picked tip) in the scratch tree, run
    before the full suite; red stops the ship naming the failing classes. No linked test or no affected command: goes on.
    `only`: exactly these files instead of the range (T-3533). Returns the test files that ran green; [] when none is
    linked, and also (T-4788) when the stage was skipped as too big for an early warning or cut at its limit with no
    test failed and none hung: the full check that follows judges those, so [] is not "these passed". None when no
    selection could be made, and under `only` also when the stage was skipped, cut, or a failure beside a killed or
    not-run class left some of the files unrun: the caller then runs the suite instead of reusing a pass."""
    from sampo import cli
    try:
        cmd, tests, _ = cli.affected(c.Project(p.slug, wt, p.dir, p.lane), since=base, only=only)
    except Exception as e:  # a convenience: the full suite still runs
        print(f"affected tests skipped: {c.fit(c.plain(str(e)), 120)}", flush=True)
        return None
    if not cmd:
        return []
    try:  # T-4788: the stage's limit follows the set's recorded time and the free CPUs; a ship never crashes from sizing
        times, suite, jobs = _run_times(wt, cmd, env)
        limit, said = _affected_limit(tests, times, suite, c.host_load(), jobs)
    except Exception as e:
        times, limit, said = {}, AFFECTED_OLD, ""
        print(f"affected stage not sized ({c.fit(c.plain(str(e)), 120)}): the old {AFFECTED_OLD} s limit", flush=True)
    if limit is None:  # too big to be an early warning: the full check (or, for `only`, the suite) covers it
        print(said, flush=True)
        return None if only else []
    print(f"testing the {len(tests)} affected test file(s) " + (f"of {c.joinmore(only, 5)}" if only else "first")
          + (f" ({said})" if said else ""), flush=True)
    run_env = dict(cli._skip_env({}), **{k: v for k, v in env.items() if k != "FOREMAN_SKIP_TESTS"})
    run_env, venv = cli._venv_env(wt, run_env, cmd)  # T-4150: the project's own interpreter, as the close runs it
    if venv:
        print(cli._venv_note(venv), flush=True)
    from sampo import breaker  # T-7047: the ship stage's deadline cuts its affected run (the sooner of the two limits)
    ran_cmd, run_id = cmd, c.new_run_id(cmd)  # T-5096: the id its tests/run.py record carries, so a refusal names the failing tests
    with breaker.stage(p, "ship") as d:
        code, out = c.run_command(wt, _sandboxed(cmd), min(limit, d.remaining()), niced=True, origin="ship",  # T-4197
                                  env=dict(run_env, **{c.RUN_ID_ENV: run_id}) if run_id else run_env)
        if d.expired():
            d.stop("the affected run ran past its deadline")
    truly = []  # the killed classes far over their recorded time
    if code == 124 and not _TEST_RED.search(out) and _killed(out):
        # T-4788: cut at its limit with classes running and no test failed: said from the run's own totals. Only a class
        # far over its recorded time is hung; with none, the full check judges (the affected run only warns early); a
        # files-only run (`only`) has no full check after it, so its caller runs the suite
        truly, line = _cut_totals(out, times)
        if not truly:
            print(line + ("; the full check follows" if not only else "; the suite follows"), flush=True)
            return None if only else []
    if names := _cut_only(code, out):
        # T-4718: cut at its limit with only classes not run (train 1115d: 98% of the wall waiting for slots a verify
        # held) is a wait, not a failure: said so, then the classes not run go once more after a load wait
        print(f"{SLOTS_CUT} ({len(names)} classes not run): running them once more", flush=True)
        from sampo import lanes
        c.wait_for_load("sampo ship", out=sys.stdout)
        ran_cmd = lanes.pm_rerun_cmd(wt, names) or cmd
        run_id = c.new_run_id(ran_cmd)  # T-5096: the retry is its own run: its record, not the cut one's
        code, out = c.run_command(wt, _sandboxed(ran_cmd), 900, niced=True, origin="ship",  # T-12609 review: the job sandbox, as the first run
                                  env=dict(run_env, **{c.RUN_ID_ENV: run_id}) if run_id else run_env)
        if again := _cut_only(code, out):
            print(out[-4000:], flush=True)
            _err(f"the affected tests {SLOTS_CUT} ({len(again)} classes not run), again after one retry; no test failed; "
                 "nothing was pushed: ship again when the test slots are free")
    if code and _rerun_red(wt, out, code, env) is None:
        print(out[-4000:], flush=True)
        bad = sorted({m.group(1) for m in re.finditer(r"^(?:FAIL|ERROR): \S+ \(([\w.]+?)\.\w+\)", out, re.M)})
        if (hung := truly or _hung(out)) and not bad:  # T-4718: killed while running at the deadline: not a failed test, not a wait
            _err(f"the affected tests did not finish in the scratch tree: {', '.join(hung)} still running at the run's "
                 "deadline, far over its recorded time (hung or too slow, not waiting for slots); nothing was pushed")
        # T-5096: and the first failing tests with their exception lines, from this stage's own record (else the output)
        clause = _tests_clause(_red_tests(wt, out, ran_cmd, run_id), 300)
        _err("the affected tests failed in the scratch tree" + (f": {', '.join(bad)}" if bad else "")
             + (f"; {clause}" if clause else "") + "; nothing was pushed")
    if only and code and (_killed(out) or _NOT_RUN.findall(out or "")):
        # a failed class beside killed or not-run ones that passed alone: only the failed class is known green, so a
        # files-only run reuses no pass (the range run's full check still follows): the suite runs
        print("some affected classes never ran (killed or not started); the suite runs", flush=True)
        return None
    return tests


def _reuse_after_affected(p, wt, base, env, hit, rest):
    """T-3533, T-4788: the pass a ship may reuse after the files main changed beyond it (`rest`) had their affected tests
    run: (hit, the test files that ran). `hit` becomes None when that run could not vouch for them (skipped, cut,
    unselectable, or failed beside classes that never ran): the ship then runs the suite."""
    ran = _affected_first(p, wt, base, env, only=rest) if hit and rest else []
    return (hit if ran is not None else None), ran


def _tower_files(root, last, base):
    """T-2955: the files main moved since the last ship (by content) inside fm genesis live's write set (rune.live adds
    site/genesis and the stats file): the tower publishes them to main behind every branch, so main's copy is the one
    to keep. Everything else reaches main only through a ship, so a move there is someone else's and still stops it."""
    from sampo import rune
    moved_r = c._git(root, "diff", "--name-only", "-z", last, base, timeout=300, proc=True)
    moved = c.git_paths(moved_r.stdout) if moved_r.returncode == 0 else None
    if moved is None:  # which data files moved decides what re-runs: refuse rather than re-run none
        raise c.PolicyError("git could not list the files that moved since the last release. Retry.")
    return {f for f in moved if f.startswith("site/genesis/") or _data_file(f)}


def _data_file(f):
    """T-4868: the daily stats and the card export, which publish pushes to main even while a ship tests (the stats
    would otherwise skip every day a ship ran through the quiet window): data only, so a move in them while the suite
    runs changes nothing a re-test could learn, and the ship re-picks over it instead of refusing."""
    from sampo import rune
    return f == rune.STATS or f.startswith(rune.CARDS + "/")


def _pick(root, wt, sha, tower):
    """Cherry-pick sha onto wt's HEAD (a merge against its first parent); a conflict only in the live tower's files keeps
    main's copy (T-2955), in the first pick and the re-pick after main moved while testing (T-2963). A failed pick is
    aborted; the result's returncode says which."""
    merge = len(_git(root, "rev-list", "--parents", "-n1", sha).split()) > 2
    r = c._git(wt, "cherry-pick", *(["-m", "1"] if merge else []), sha, timeout=300, proc=True)
    unmerged_r = c._git(wt, "diff", "--name-only", "-z", "--diff-filter=U", timeout=300, proc=True) if r.returncode else None
    unmerged = c.git_paths(unmerged_r.stdout) if unmerged_r is not None and unmerged_r.returncode == 0 else None
    # unreadable: nothing is auto-resolved, the pick stops as a conflict
    bad = set(unmerged) if unmerged is not None else set()
    if bad and bad <= tower:
        _git(wt, "checkout", "--ours", "--", *bad)
        _git(wt, "add", "--", *bad)
        r = c._git(wt, "-c", "core.editor=true", "commit", "-q", "--no-edit", "--allow-empty", timeout=60, proc=True)
    if r.returncode and not bad and "is now empty" in r.stderr + r.stdout:
        # T-4087: a pick main already holds (or a merge that changed nothing) adds nothing: skipped, not a refusal
        r = c._git(wt, "cherry-pick", "--skip", timeout=60, proc=True)
    if r.returncode:
        _git(wt, "cherry-pick", "--abort", ok=True)
    return r


def _ship_cap():
    return float(os.environ.get("FOREMAN_SHIP_TIMEOUT_S") or 7200)  # SAMPO_SHIP_TIMEOUT_S, mirrored by core


# T-5985: the file a land's ship appends the name of each phase it enters to. A report channel, not a secret: the env is
# popped before the suite runs, so the suite and its output never see the path, but a same-user process can still read it
# from /proc/PID/environ of the ship and append a name, which restarts a clock. Accepted: that process runs as the same
# user and could signal the ship or edit the project's state outright; the channel only keeps a suite's own output and
# a nested `fm ship` from forging a phase by accident or by a hostile test name.
PHASE_ENV = "FOREMAN_SHIP_PHASE_FILE"
PHASES = ("prepare", "wait", "bench", "hold", "gates", "suite", "rerun", "finish")  # T-10780: `bench`: queued for the hook bench's turn
WAIT_SLACK = 120  # the wait ends itself at its cap (_ship_gate); the land's backstop on it comes this much later
GATES_WAIT = 600  # c.wait_while's bound on a running fm check or ambient run: the ship's own, then it goes ahead beside it


def _env_secs(name, default):
    """A positive number of seconds from the environment, else `default` (an unset, empty, bad or non-positive value)."""
    try:
        v = float(os.environ.get(name) or default)
    except ValueError:
        return float(default)
    return v if v > 0 else float(default)


def _hand_merged(root, merge, p1, p2):
    """T-14854: a two-parent merge whose tree differs from the automatic merge of its parents, so a change was made by hand
    while resolving it (a conflict, which merge-tree exits 1 on, is a difference too). Any other failure, such as a git too old
    for merge-tree, says no: nothing is counted that the old rule did not count."""
    r = c._git(root, "merge-tree", "--write-tree", "--no-messages", p1, p2, timeout=300, proc=True)
    if r.returncode == 1:
        return True
    return r.returncode == 0 and r.stdout.split()[:1] != [_git(root, "rev-parse", f"{merge}^{{tree}}").strip()]


def _unshipped(root, base, at, last):
    """T-6948: every commit origin's main (base) lacks, oldest first: a non-merge commit whose patch base doesn't have (git cherry,
    by patch: a rebased copy is not lacking), and a merge whose second-parent side holds such a commit (a merge has no patch;
    the lane's content decides it, so a lane already on base by copy, shipped by the marker, is not lacking). The ship's picks
    are first-parent steps, so they name only the merges: a lane's commits sit on the merge's second parent and were never
    counted. T-14854: and a two-parent merge that carries a hand edit, whatever its second parent holds."""
    lim = [f"^{last}"] if last else []
    lacking = {ln[2:].strip() for ln in _git(root, "cherry", base, at, *([last] if last else [])).splitlines() if ln.startswith("+ ")}
    for ln in _git(root, "rev-list", "--merges", "--parents", f"{base}..{at}", *lim).splitlines():
        merge, *parents = ln.split()
        if set(_git(root, "rev-list", *parents[1:], f"^{base}", *lim).split()) & lacking:
            lacking.add(merge)
        elif len(parents) == 2 and _hand_merged(root, merge, *parents):
            lacking.add(merge)
    return [x for x in _git(root, "rev-list", "--topo-order", "--reverse", f"{base}..{at}", *lim).split() if x in lacking]


def ship_caps(limit=None, *, ceiling=False):
    """T-5985: seconds each phase of a ship may take, each on its own clock that starts when the phase does: `prepare`
    (fetch, picks, the scratch tree), `rerun` (a red run's classes alone) and `finish` (the baseline, the footprint's hook
    bench, the push) FOREMAN_SHIP_STEP_TIMEOUT_S (1800); `wait` for an earlier ship (the cap, FOREMAN_SHIP_TIMEOUT_S, and a slack: the wait ends itself first);
    `hold` the self-change gate's hook bench FOREMAN_SHIP_HOLD_TIMEOUT_S (3600); T-10780: `bench` the queue for that bench's
    turn (the lock's own hour and a slack): the hold's clock starts again when the turn comes, so a long queue is not spent
    from the hold; `gates` the wait for a running check (600
    and a slack). T-8543: the suite includes slot waits, so its default grows with load from 7200 s to at most
    twice that. Explicit limits stay fixed. Claim ages and other processes waiting for a ship use the ceiling
    because the host's load may drop after the suite starts."""
    base = _ship_cap() if limit is None else limit
    suite = base
    if limit is None and not os.environ.get("FOREMAN_SHIP_TIMEOUT_S"):
        suite = 2 * base if ceiling else min(2 * base, c.load_scaled(base))
    step = _env_secs("FOREMAN_SHIP_STEP_TIMEOUT_S", 1800)
    hold = _env_secs("FOREMAN_SHIP_HOLD_TIMEOUT_S", 3600)
    return {"prepare": step, "wait": base + WAIT_SLACK, "bench": hold + WAIT_SLACK, "hold": hold,
            "gates": GATES_WAIT + WAIT_SLACK, "suite": suite, "rerun": step, "finish": step}


def ship_span():
    """T-5985: the longest a ship that holds its claim may run: every phase after the wait (the claim is taken once the
    wait is over). A claim older than this (and five minutes) is stale: the ship ended itself at each phase's bound."""
    return sum(v for k, v in ship_caps(ceiling=True).items() if k != "wait")


def ship_life():
    """T-5985: the longest a land's detached ship lives in all: its wait for an earlier ship and every phase after it.
    What a verify that yields to a ship waits at most: the suite's cap alone ended it while the ship still waited."""
    return sum(ship_caps(ceiling=True).values())


def _phase(args, name):
    """T-5985: say which phase this ship entered, to the file the land's ship run named (PHASE_ENV): the land starts that
    phase's own clock. No file (a hand ship) or one that can't be written says nothing: a phase is a report, never a
    condition. Not stdout: a suite's own output could say the same words, a file the suite never sees can't be forged.
    T-7665: the phase also goes on the ship's claim (_claim_phase) when the ship names its project."""
    path = getattr(args, "_phase_file", None)
    if name not in PHASES:
        return
    if path:
        with contextlib.suppress(OSError):
            fd = os.open(path, os.O_WRONLY | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0))  # never a link to another file
            try:
                os.write(fd, (name + "\n").encode())
            finally:
                os.close(fd)
    proj = getattr(args, "_project", None)  # T-7665: a ship's claim names its phase too: a verify yields only in suite or rerun
    if proj is not None:
        _claim_phase(proj, name)
        if job := getattr(args, "_ship_job", None):
            from sampo import jobsreg
            with contextlib.suppress(OSError):
                jobsreg.progress(proj, job, _ship_name(args), name)


def _claim_phase(p, name):
    """T-7665: the ship holding the claim names its phase on it (meta ship_claim: phase), so a verify waiting on the claim
    yields only while it is in its suite or rerun. Only the holder writes it. A phase that can't be recorded (the project
    lock held past 5 s, a write that fails) says nothing: the claim keeps its last phase."""
    with contextlib.suppress(Exception), c.lock(p.dir, timeout=5):
        meta = c.read_meta(p)
        g = meta.get("ship_claim")
        if isinstance(g, dict) and g.get("pid") == os.getpid() and g.get("phase") != name:
            meta["ship_claim"] = {**g, "phase": name}
            c.write_meta(p, meta)


@contextlib.contextmanager
def _bench_phases(args):
    """T-10780: while a ship judges direct commits, the self-gate's bench queue names the ship's phase: `bench` when another
    holds the bench lock or is ahead in its queue, `hold` (a fresh clock) when its turn comes. Restored on the way out."""
    from sampo import selfgate
    selfgate.BENCH_PHASE = lambda name: _phase(args, name)
    try:
        yield
    finally:
        selfgate.BENCH_PHASE = None


def _claim_alive(g):
    """T-4645: a ship's claim names a process that is still running: the pid began at the recorded start time (a reused
    pid has another), or, on a host where that time can't be read, the pid answers; and the claim is no older than a
    ship may run (ship_span: every phase after the wait at its bound, plus five minutes: a ship ends itself at each)."""
    pid = g.get("pid") if isinstance(g, dict) else None
    if not isinstance(pid, int) or pid <= 0:
        return False
    try:
        if time.time() - float(g.get("started") or 0) > ship_span() + 300:
            return False
    except (TypeError, ValueError):
        return False
    return c.same_process(pid, g.get("ticks") or 0)  # a marker without start ticks: the pid answering


def _ship_claim(p, at, picks, task, test=""):
    """T-4645: under the project lock, either this ship's claim is recorded (meta ship_claim: pid, start ticks, time,
    the head it tests, the commits it ships) and None comes back, or the claim of another live ship does. The claim is
    not ship_testing: that key is the test phase only, and `fm check` waits on it."""
    from sampo import train
    with c.lock(p.dir):
        meta = c.read_meta(p)
        held = meta.get("ship_claim")
        if held and held.get("pid") != os.getpid() and _claim_alive(held):
            return held
        if held and held.get("pid") != os.getpid():  # T-5938: a ship that died holding its claim leaves a line, then this goes ahead
            train._ship_log(p, train._gone_line(held.get("pid"), held.get("task"), held.get("started"), "gone"))
        meta["ship_claim"] = _claim_record(at, picks, task, test)
        c.write_meta(p, meta)
    return None


def _claim_record(at, picks, task, test=""):
    return {"pid": os.getpid(), "ticks": c.proc_ticks(os.getpid()), "started": round(time.time(), 1),
            "at": c.now(), "head": at, "picks": list(picks), "task": task, "phase": "",  # phase: _claim_phase
            "test": test}  # T-14147: the test command the claim's ship runs; a ship another command would run waits


def _ship_takeover(p, from_pid, at, picks, task, test=""):
    """T-5985: the claim passes to this ship, atomically (under the project lock, and only while `from_pid` still holds it):
    the one claim decides which ship tests. True when this ship holds it now."""
    with c.lock(p.dir):
        meta = c.read_meta(p)
        if (meta.get("ship_claim") or {}).get("pid") != from_pid:
            return False
        meta["ship_claim"] = _claim_record(at, picks, task, test)
        c.write_meta(p, meta)
    return True


def _wait_set(p, rec):
    """T-5985: this ship's entry in meta ship_waits (who waits on whom: pid, start ticks, the pid it waits on, its parents,
    its head's commit time), or none when `rec` is None; entries of ships that are gone are dropped with it."""
    me = str(os.getpid())
    with c.lock(p.dir):
        meta = c.read_meta(p)
        waits = {k: w for k, w in (meta.get("ship_waits") or {}).items()
                 if k != me and isinstance(w, dict) and c.same_process(w.get("pid"), w.get("ticks") or 0)}
        if rec:
            waits[me] = rec
        if waits:
            meta["ship_waits"] = waits
        else:
            meta.pop("ship_waits", None)
        c.write_meta(p, meta)


def _int(x):
    return x if isinstance(x, int) and not isinstance(x, bool) else None


def _wait_cycle(me, held, waits):
    """T-5985: the ship that waits, through the holder, on this one (a dict with its pid), or None. A holder waits on what
    its own children wait on (a standing-ship loop waits for its ship): from the holder follow every live waiter that is
    the holder or runs under it to the pid that one waits on, and so on (at most eight steps); a waiter on this ship (or
    on a parent of it) closes a cycle. A holder that is this ship's own parent is the shortest one: {"own": True}."""
    mine = {me["pid"], *(x for x in map(_int, me.get("ppids") or []) if x is not None)}
    if held in (me.get("ppids") or []):
        return {"pid": held, "own": True}
    seen, frontier = set(), [held]
    for _ in range(8):
        nxt = []
        for h in frontier:
            if h in seen:
                continue
            seen.add(h)
            for w in waits.values():
                if not isinstance(w, dict) or _int(w.get("pid")) in (None, me["pid"]):
                    continue
                if not c.same_process(w["pid"], w.get("ticks") or 0):
                    continue
                if h == w["pid"] or h in (w.get("ppids") or []):
                    on = _int(w.get("on"))
                    if on is not None and on in mine:
                        return w
                    nxt.append(on)
        frontier = [x for x in nxt if x is not None]
        if not frontier:
            break
    return None


def _age_key(w):
    """The order of two ships: the older head (its commit's time) first, then the one that started waiting first, then
    the lower pid: one total order, so the two ships of a cycle never both think the other is the older."""
    try:
        return (float(w.get("htime") or 0), float(w.get("since") or 0), int(w.get("pid") or 0))
    except (TypeError, ValueError):
        return (0.0, 0.0, 0)


class _Claimed:
    """The claim ends with the ship, whatever ends it (only the process that took it clears it)."""

    def __init__(self, p):
        self.p = p

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        try:
            with c.lock(self.p.dir):
                meta = c.read_meta(self.p)
                if (meta.get("ship_claim") or {}).get("pid") == os.getpid():
                    meta.pop("ship_claim")
                    c.write_meta(self.p, meta)
        except Exception:  # noqa: BLE001 — a claim that can't be cleared is stale at the next look (its pid is gone)
            pass


def _ship_gate(p, at, picks, task, args, test=""):
    """T-4645: a ship that starts while another ship of this project runs tests nothing yet. "go": no other ship is
    alive and this one's claim is taken. "covered": the running ship's picks include every one of ours (a line says so,
    nothing runs). "waited": the other ship ended (the caller reads the moved origin main and plans again). The wait is
    bounded by what a ship may run (FOREMAN_SHIP_TIMEOUT_S); past it the ship is refused, its grant untouched."""
    held = _ship_claim(p, at, picks, task, test)
    if held is None:
        return "go"
    mine, theirs = set(picks), set(held.get("picks") or [])
    who = f"the running ship (pid {held['pid']}, {held.get('task') or 'a ship'}, testing {str(held.get('head'))[:9]})"
    if mine <= theirs and held.get("test") == test:  # T-14147: the same picks under another test command still wait
        print(f"nothing to ship here: {who} already carries every commit this one would ship "
              f"({', '.join(x[:8] for x in picks)}); no tests run. If it is refused, run fm ship again", flush=True)
        return "covered"
    t0 = getattr(args, "_ship_wait_from", None) or time.monotonic()
    args._ship_wait_from = t0
    _phase(args, "wait")  # T-5985: the land's clock for this wait is its own; the suite's starts after it
    end = t0 + _ship_cap()
    print(f"fm ship: waiting for {who} to end before testing: {len(picks)} commit(s) wait, no test runs until then "
          f"(at most {_ship_cap():g}s); then it tests the moved {args.remote or 'origin'} main", flush=True)
    try:
        htime = float(_git(p.root, "log", "-1", "--format=%ct", at, ok=True).strip() or 0)
    except ValueError:
        htime = 0.0
    me = {"pid": os.getpid(), "ticks": c.proc_ticks(os.getpid()), "on": held.get("pid"), "task": task, "head": at,
          "htime": htime, "since": round(time.time(), 1), "ppids": c.proc_ancestors(os.getpid())}
    with contextlib.suppress(Exception):  # a registry that can't be written only loses the cycle check, never the wait
        _wait_set(p, me)
    note = c.proc_note("waits")  # T-15144
    try:
        while True:
            meta = c.read_meta(p)
            g = (meta.get("ship_claim") or {})
            if not (g.get("pid") != os.getpid() and _claim_alive(g)):
                return "waited"
            if g.get("pid") != me["on"]:  # the claim passed to another ship: this one waits on that
                me["on"] = g.get("pid")
                with contextlib.suppress(Exception):
                    _wait_set(p, me)
            other = _wait_cycle(me, g["pid"], meta.get("ship_waits") or {})
            if other:
                # T-5985: the holder waits for a ship that waits on this one (its own child, or this ship's parent): neither
                # would ever end. The older head yields and ends, the newer takes the claim (atomic: one ship tests).
                if other.get("own") or _age_key(me) < _age_key(other):
                    _err(f"superseded by {other['pid']}" + (f" ({other.get('task')})" if other.get("task") else "")
                         + f": {who} and that ship wait on each other; this ship's head {at[:9]} is the older, so it ends "
                         "and the other goes ahead; nothing was pushed: run fm ship again after it")
                if _ship_takeover(p, g["pid"], at, picks, task, test):
                    print(f"fm ship: {who} waits on a ship that waits on this one: this head is the newer, so it tests "
                          f"now and the other goes after it (pid {other['pid']})", flush=True)
                    return "go"
            if time.monotonic() >= end:
                _err(f"{who} is still running after {_ship_cap():g}s; nothing was pushed: run fm ship again after it")
            time.sleep(1)
    finally:
        c.drop_note(note)
        with contextlib.suppress(Exception):
            _wait_set(p, None)


def ship(p, args):
    """T-1943: fm ship — HEAD's commits the remote's main lacks (git cherry, by patch) or the named ones, cherry-picked
    onto the fetched main in a scratch worktree, their files compared, tested there, main re-checked, then pushed
    behind the publish grant. The working tree is never touched; a failure pushes nothing and keeps the grant.
    T-4239: HEAD is read once (SAMPO_SHIP_AT names the head instead): the ship tests and pushes that snapshot."""
    import shlex
    root, remote = p.root, args.remote or "origin"
    chance = getattr(args, "chance", None)
    if chance is not None:  # T-2496: refused before anything is pushed
        from sampo import outcomes
        try:
            outcomes._stated(chance)
        except ValueError as e:
            _err(f"--chance: {e}")
    if remote.startswith("-"):
        _err(f"--remote {remote!r} reads as a git option; name a remote or a URL")
    # T-5938 round 2: the marker is read once and gone from the env (the ship's own test run inherits no claim to it); the
    # standing ship's refusals come before anything is fetched: a caller other than the land's own ship, and an override
    land = _land_marker()
    if getattr(args, "task", None) == c.STANDING_SHIP:
        _named_grant(p, c.STANDING_SHIP, land=land)  # refuses a caller that isn't the land's, and a ship that is off
        if args.test or args.remote:
            _err("a standing ship takes no --test or --remote: the land's ship tests with the project's own check and pushes "
                 "to origin; nothing was pushed")
    _scan_hold(p)
    # T-4239: the head this ship reads is fixed once (SAMPO_SHIP_AT: the head a land's detached ship was started on, else
    # HEAD now): a land goes on merging while its ship runs, and every pick, ancestry and tree below reads this sha, so the
    # ship tests and pushes the snapshot at it (a cherry-picked scratch tree), never a newer head
    pin = os.environ.get("FOREMAN_SHIP_AT", "").strip()  # core.mirror_env: SAMPO_SHIP_AT arrives under this name
    # review: read once, then gone from the env: the ship's own test run (os.environ minus GIT_*) runs suites that run
    # `fm ship` in scratch repos, where this sha isn't a commit
    os.environ.pop("FOREMAN_SHIP_AT", None)
    if pin:
        c.load_code()  # T-4300: the land goes on: a module first imported after a later train would be of another commit than this one
    # T-5985: the land's phase file, read once and gone from the env for the same reason: a suite that runs `fm ship` in a
    # scratch repo must not write the land's phases. The replan below (the same args) keeps it.
    from_land = os.environ.pop(PHASE_ENV, None)
    args._phase_file = getattr(args, "_phase_file", None) or from_land
    args._project = p  # T-7665: _phase names this ship's phase on its claim
    _phase(args, "prepare")
    at = _git(root, "rev-parse", "--verify", "-q", "--end-of-options", f"{pin or 'HEAD'}^{{commit}}", ok=True).strip()
    if not at:
        _err(f"SAMPO_SHIP_AT {pin!r} isn't a commit here; nothing was pushed")
    _git(root, "fetch", "-q", remote, "main")
    base = _git(root, "rev-parse", "FETCH_HEAD").strip()
    picks = []
    for x in args.commits or []:
        sha = "" if x.startswith("-") else _git(root, "rev-parse", "--verify", "-q", "--end-of-options", f"{x}^{{commit}}", ok=True).strip()
        picks.append(sha or _err(f"{x!r} isn't a commit here"))
    last = _git(root, "rev-parse", "--verify", "-q", SHIPPED, ok=True).strip()  # T-1945: main may hold these under another patch
    if last and not (c._git(root, "merge-base", "--is-ancestor", last, at, timeout=60, proc=True).returncode == 0):
        last = ""  # rebased or another branch: git cherry alone
    def _files(a, b):
        r = c._git(root, "diff", "--name-only", "-z", a, b, timeout=300, proc=True)
        listed = c.git_paths(r.stdout) if r.returncode == 0 else None
        if listed is None:  # which commits to pick depends on these: refuse rather than replay the wrong ones
            raise c.PolicyError("git could not list the files a ship compares. Retry.")
        return set(listed)
    tower = _tower_files(root, last, base) if last else set()  # T-2955: main's copy of these is the one to keep
    def _picks(upto):
        if last and not ((_files(last, base) - tower) & _files(last, upto)):
            # T-2054: main is where the last ship left it (T-2212: or moved only in files the branch left alone), so
            # replay the branch's own history: a merged lane's commit may not apply alone (its merge settled a
            # conflict), but each first-parent step applies in turn
            got = _git(root, "rev-list", "--first-parent", "--reverse", f"{last}..{upto}").split()
            if got:
                return got
        # git cherry lists by commit date: a lane's own commit dated after a merge can come last, and its tree lacks the
        # other lanes' files. The picks are cherry's set (the + marks) in topological order: a parent before its child
        lacking = {ln[2:].strip() for ln in _git(root, "cherry", base, upto, *([last] if last else [])).splitlines()
                   if ln.startswith("+ ")}
        order = _git(root, "rev-list", "--topo-order", "--reverse", "--no-merges", f"{base}..{upto}",
                     *([f"^{last}"] if last else [])).split()
        return [x for x in order if x in lacking]
    said = args.test or _git(root, "config", "--local", "--get", "foreman.shiptest", ok=True).strip()
    target, full = at, None
    ship_meta = c.read_meta(p)
    keep = ship_meta.get("ship_resume")  # T-6097: what a cut ship left (a dict: its target, tree and unrun classes)
    keep = keep if isinstance(keep, dict) else {}
    if not picks and not args.check and not getattr(args, "head", False):
        # T-3666, T-6097: the newest commit the verify's records show green in the whole suite, so the ship needn't run it
        # (~80 CPU-min); else a cut run's pinned target; else the head, or the commit below a red record (which holds its merge
        # and the commits after it)
        try:
            target, full, held, pinned = _verified(p, root, said, base, last, at, str(keep.get("target") or ""))
        except Exception as e:  # a convenience: HEAD ships, tested, as before
            target, full, held, pinned = None, None, None, ""
            print(f"post-merge verify reuse skipped: {c.fit(c.plain(str(e)), 120)}", flush=True)
        tries = [(target, full)] if target else []
        if pinned:
            tries.append((pinned, None))
        if not held:
            tries.append((at, None))
        elif held[0]:
            tries.append((held[0], None))
        target, full = at, None
        for cand, how in tries:
            picks = _picks(cand)
            if picks:
                target, full = cand, how
                break
        if not picks and held:
            print(f"nothing to ship: the post-merge verify is red on {held[1][:9]}, which holds it and the commits after it "
                  "(the commits before it are shipped or on main already)", flush=True)
            return 0
        if held and target != at:
            print(f"the post-merge verify is red on {held[1][:9]}: it and the commits after it stay off this ship", flush=True)
    if args.check and not args.commits:  # T-6948: every commit main lacks, not only the first-parent steps the ship replays
        missing = _unshipped(root, base, at, last)
        for x in missing:
            print(f"{remote} main lacks {x[:8]} {c.fit(c.plain(_git(root, 'log', '-1', '--format=%s', x).strip()), 72)}")
        print(f"{remote} main lacks {len(missing)} commit(s)" if missing else f"{remote} main has every commit up to {at[:8]}")
        return 1 if missing else 0
    picks = picks or _picks(at)
    if not picks:
        print(f"nothing to ship: {remote} main already has HEAD's changes" + (f" after the last shipped commit {last[:8]}" if last else ""))
        return 0
    if args.check:  # T-1960: a ship verifies without a grant: which of these main lacks, by patch
        missing = [x for x in picks if not args.commits or _git(root, "cherry", base, x, f"{x}^").startswith("+")]
        for x in missing:
            print(f"{remote} main lacks {x[:8]} {c.fit(c.plain(_git(root, 'log', '-1', '--format=%s', x).strip()), 72)}")
        if not missing:
            print(f"{remote} main has the changes of {', '.join(x[:8] for x in picks)}")
        return 1 if missing else 0
    out = published(root, picks=picks)
    if getattr(args, "red_ok", None) is not None:
        waive_red(p, root, out, args.red_ok, "fm ship")
    red_hold(p, root, out, "fm ship")  # before the suite's hour; asked again before the push
    b = (_named_grant(p, args.task, land=land) if getattr(args, "task", None)
         else _grant(p) or _err(_NEED_GRANT.replace("--push", "fm ship", 1) + "; nothing was pushed"))
    test = shlex.split(said) if said else [*FM, "check"]
    if not test:  # T-7212: a blank --test split to [], and nice ran with no command: exit 0, a green suite that never ran
        _err("--test names no command; nothing was pushed")
    if said:  # T-4240 review: a saved test (git config) never passed the hook, so it is judged here, as --test is.
        # Judged as the words ship runs (shlex.join quotes a ` #`, `;` or `$` into one inert word), not as the raw
        # text: the guard's shell reading cuts at a ` #` that shlex.split keeps as an argument.
        from sampo import cli
        cli.guard_stored(p, b, shlex.join(test))
    if args.test:  # T-1950: remembered per repo, so the oldest runtime's suite isn't retyped each ship
        _git(root, "config", "--local", "foreman.shiptest", args.test, ok=True)
    if full:
        k = int(_git(root, "rev-list", "--count", "--first-parent", f"{target}..{at}").strip() or 0)
        print(f"shipping {target[:9]}, the newest commit the post-merge verify passed in full ({full}); " + (
            f"{k} newer commit{'s' if k > 1 else ''} on the branch wait{'' if k > 1 else 's'} for the next verified one"
            if k else "it is HEAD"), flush=True)
    files_by_pick = []
    for pick_sha in picks:
        pick_r = c._git(root, "diff-tree", "--no-commit-id", "--name-only", "-z", "-r", "-m", pick_sha, timeout=300, proc=True)
        pick_files = c.git_paths(pick_r.stdout) if pick_r.returncode == 0 else None
        if pick_files is None:  # the ship gate reads these files: refuse rather than gate on none
            raise c.PolicyError(f"git could not list the files of {pick_sha[:12]}. Retry.")
        files_by_pick += pick_files
    if not args.commits:
        for ln in _git(root, "rev-list", "--merges", "--parents", f"{base}..{target}", *([f"^{last}"] if last else [])).splitlines():
            merge, *parents = ln.split()
            if merge not in picks and len(parents) == 2 and _hand_merged(root, merge, *parents):
                files_by_pick += c.git_paths(_git(root, "diff-tree", "--no-commit-id", "--name-only", "-z", "-r", "-c", merge))
    files = sorted(set(files_by_pick))
    n = f"{len(picks)} commit{'s' if len(picks) > 1 else ''}"
    gate = _ship_gate(p, at, picks, getattr(b, "id", None) or getattr(args, "task", None), args, shlex.join(test))
    if gate == "covered":
        return 0
    if gate == "waited":  # the other ship ended: plan again from the moved main (it may carry these commits by now)
        # T-5985: the replan below opens with _phase(args, "prepare"): its fetch is never ended as the "wait" that just ended
        os.environ["FOREMAN_SHIP_AT"] = at
        if land:
            os.environ[c.LAND_SHIP_ENV] = "land"  # the replan is still the land's own ship
        return ship(p, args)
    with _Claimed(p), c.scratch_dir("sampo-ship-", root) as tmp:  # T-4735
        wt = os.path.join(tmp, "ship")
        _git(root, "worktree", "add", "-q", "--detach", wt, base)
        try:
            for s in picks:
                r = _pick(root, wt, s, tower)
                if r.returncode:
                    hint = "" if args.commits else " (main may hold it under another patch: name the commits to ship)"
                    _err(f"{s[:8]} didn't cherry-pick onto {remote} main{hint}: {c.fit(c.plain(r.stderr.strip()), 200)}; nothing was pushed")
            mine = [f for f in files if f not in tower]  # T-2955: the tower's files are main's, not the branch's
            # the tree picked on main must equal the commit this ship ships (target: at, or the verified candidate); a named
            # list is compared with its last pick, as named. A pick that is a side branch's commit lacks other lanes' files.
            ref = picks[-1] if args.commits else target
            if mine and c._git(wt, "diff", "--quiet", "HEAD", ref, "--", *mine, timeout=300, proc=True).returncode:
                _err(f"the shipped files differ from {ref[:8]}'s: a commit is missing or extra, or main changed "
                     "these files since the branch left it (rebase onto main); nothing was pushed")
            head = _git(wt, "rev-parse", "HEAD").strip()
            say_no_list("ship")  # T-4785: an unset list is said, not passed in silence (an unreadable one refuses just below)
            hits = _private_hits(root, picks, head)  # T-3529: before the suite runs
            sent = picks  # what lands on main, one cherry-pick each
            if hits[0] and not hits[1]:
                # T-3999: a later commit took the term out (or only a message held it), so main gets the clean tree as one
                # commit: no commit pushed holds it, and the branch's history needs no rewrite (every lane based on it would conflict)
                subjects = "\n".join(f"- {_git(root, 'log', '-1', '--format=%s', s).strip()}" for s in picks if s not in hits[0])
                head = _git(wt, "commit-tree", f"{head}^{{tree}}", "-p", base, "-m",
                            f"Sampo: {n} in one commit (a private term in {len(hits[0])} of them, left out)\n\n{subjects}").strip()
                _git(wt, "reset", "-q", "--hard", head)
                sent = [head]
                print(f"{private_where(hits[0], [])} held a private term the tree to push no longer has: main gets {n} in "
                      "one commit, without it", flush=True)
                hits = _private_hits(root, sent, head)  # the one commit main gets: its message, its lines, its tree
            _refuse_private(root, sent, head, hits)
            _phase(args, "hold")  # T-5985: the self-gate's hook bench has its own bound, outside the suite's
            with _bench_phases(args):  # T-10780: its wait for the bench's turn is its own phase; the hold's clock runs from the turn
                _push_hold(p, b, root, picks, "fm ship")  # T-4805: a commit made straight on the trunk is judged like a lane's
            from sampo import ambient
            _phase(args, "gates")
            c.wait_while(lambda: c.gates_live(p) or ambient.running(p),  # T-1978: never two suites at once
                         "a running fm check or ambient test run", "fm ship", limit=GATES_WAIT, out=sys.stdout)
            _phase(args, "rerun")  # T-7502: a red trunk's last red classes first, alone: their own bound, not the suite's
            why = _red_first(p, wt, test, {k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
            if why:  # still red (or unchanged since its red record): refused in minutes, the full suite never starts
                _err(why)
            _phase(args, "suite")  # T-5985: the suite's own clock starts here: its cap counts this run alone
            print(f"testing {n} on {remote} main, a snapshot of the head at {at[:9]} (a later head is never in it): "
                  f"{shlex.join(test)}", flush=True)
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # GIT_DIR from a hook: not the user's repo
            tested = _git(wt, "rev-parse", "HEAD^{tree}").strip()  # T-2642: the tree the suite runs on is the tree pushed
            c.update_meta(p, ship_testing={"pid": os.getpid(), "ticks": c.proc_ticks(os.getpid()), "at": c.now(),
                                           "root": os.path.realpath(wt)})
            t0 = time.monotonic()
            env.setdefault("PYTHONUNBUFFERED", "1")
            env[c.SLOT_PRIORITY] = _suite_priority(env)  # T-3614, T-11038: freed slots first, but yielding to a live land
            log = os.path.join(tmp, "test.log")  # T-2255: a file, not a pipe: a background process holding it can't hang the ship
            failed, tail, hit, rest, only = 0, "", None, [], []
            red_first = False  # T-6196: a refusal by the recorded red classes alone: no rerun, no resume kept
            run_id = c.new_run_id(shlex.join(test))  # T-5046: the id its tests/run.py record carries, for the refusal
            try:  # a full fm check here waits for this run; the ship's own fm check (in wt) doesn't
                try:
                    hit, rest = _gated_pass(p, root, wt, base, said, target, full)  # T-3468
                except Exception as e:  # review: a check that can't run falls back to the suite
                    print(f"gates pass reuse skipped: {c.fit(c.plain(str(e)), 120)}", flush=True)
                if not hit:  # T-6097: a verify running on this very tree is waited for, never run beside and again
                    try:
                        hit, rest = _verify_on_tree(p, root, said, tested), []
                    except Exception as e:  # the suite runs
                        print(f"verify wait skipped: {c.fit(c.plain(str(e)), 120)}", flush=True)
                # T-3533: main moved files tests read (the tower's daily stats): only their tests run, red stops the ship
                hit, ran = _reuse_after_affected(p, wt, base, env, hit, rest)
                if hit:
                    top = (f"; in {c.joinmore(rest, 5)} its affected tests passed "
                           f"({c.joinmore([os.path.basename(t) for t in ran], 8) or 'none linked'})") if rest else ""
                    print(f"reusing {hit}: the pushed tree differs from it only in files its CI "
                          f"skips or the sync mirror{top}, so the suite isn't run again", flush=True)
                else:
                    only = _resume_cmd(p, root, wt, keep, tested, said)  # T-6097: a cut run's unrun classes alone
                    if only:
                        print(f"resuming the cut run on this tree: only the {len(keep['not_run'])} class"
                              f"{'es' if len(keep['not_run']) > 1 else ''} it did not run ({c.joinmore(keep['not_run'], 4)})", flush=True)
                    first = _baseline_red_first(p, wt, env)  # T-6196: the red classes first, alone; a resumed ship too (T-6831)
                    if first is not None:
                        failed, tail = first
                        red_first = True
                    else:
                        failed, tail = _run_test(p, wt, base, env, only or test, log, run_id)
            finally:
                if (c.read_meta(p).get("ship_testing") or {}).get("pid") == os.getpid():
                    c.update_meta(p, ship_testing=None)
            # T-3482: its typical time, for selfcheck.slow_jobs while a later ship's run is live
            c.log_event(p, "ship_test", data={"cmd": c.cmd_for_log(shlex.join(test), 200), "exit": failed,
                                              "s": round(time.monotonic() - t0, 1)})
            rerun = []  # T-4739: what the rerun alone did, for the refusal
            if failed:
                _phase(args, "rerun")  # T-5985: a load wait and the red classes alone: their own bound, not the suite's
            ran = failed  # T-6012: what the full suite itself said; a flake's green rerun is no full green
            if not hit and not red_first:  # T-6097: a cut run's unrun classes are kept before anything else can end the ship
                _keep_resume(p, root, wt, target, tested, said, failed, tail)
            if failed and not red_first and _rerun_red(wt, tail, failed, env, rerun) is not None:
                failed = 0  # T-3435: green alone is a flake; the baseline capture and the verdict get the rerun's
            extra = _remaining_checks(p, b, wt, tested, said, env) if said and not hit and not failed else []
            if not hit and not ran and not only and not red_first:  # a resume never ran the whole suite in this pass
                _record_pass(p, root, target, tested, said, test, checks=extra)
            covered = _settle_verify(p, root, target, tested, test, hit or only, ran, tail)  # T-6012: the suite is not run twice
            if covered:
                print(f"the post-merge verify's {len(covered)} pending merge{'s' if len(covered) > 1 else ''} in {target[:9]}'s "
                      "history are covered by this run", flush=True)
            _phase(args, "finish")  # the baseline, the footprint's hook bench, the push
            from sampo import cli  # the shipped tree is vouchable, so the run files (or clears) what fm check would
            try:
                got = [] if hit else cli._baseline(p, [(shlex.join(test), failed, tail, None)])  # a reuse ran nothing
            except Exception as e:  # the verdict stands; the capture is a convenience
                got = []
                print(f"baseline capture failed: {e}")
            if failed:
                for ln in got:  # T-4739: the capture's lines are in the log too, not only in the refusal
                    print(ln)
                _err(_full_refusal(p, tail, failed, rerun, got, shlex.join(test), wt, run_id, tested=tested))
            for ln in got:
                print(ln)
            rules = c.rules_path(os.path.join(wt, "plugin"))
            try:  # T-2281: Foreman's own footprint, the lean ratchet's baseline; before the push, so a failed push keeps it
                from sampo import doctor
                if os.path.isfile(rules):  # any other project's tree holds no Foreman plugin
                    for ln in doctor.record_footprint(p, rules, os.path.join(wt, "plugin"), sha=_git(wt, "rev-parse", "HEAD").strip(), repo=wt):  # T-2535: named from the commit that grew it
                        print(f"footprint grew, held: {ln}", flush=True)
            except Exception as e:  # the ship stands; the record is a convenience
                print(f"footprint record failed: {e}")
            tip = _git(wt, "rev-parse", "HEAD").strip()
            pushing = _git(wt, "rev-parse", "HEAD^{tree}").strip()
            if pushing != tested:
                _err(f"the tree to push ({pushing}) isn't the tree the tests ran on ({tested}): something changed it "
                     "after the gates; nothing was pushed")
            for attempt in range(3):  # T-2555: a writer that lands between this fetch and the push is re-picked over too
                _git(root, "fetch", "-q", remote, "main")
                if not (c._git(root, "merge-base", "--is-ancestor", "FETCH_HEAD", tip, timeout=60,
                               proc=True).returncode == 0):
                    # T-2511: a move in files the shipped commits never touch (fm genesis live's tower publishes) can't
                    # change what was tested: re-pick onto the new main and push; any shared file refuses as before
                    new = _git(root, "rev-parse", "FETCH_HEAD").strip()
                    moved = {f for f in _files(base, new) if not _data_file(f)}  # T-4868: the daily data move needs no re-test
                    if moved & _files(base, tip):
                        _err(f"{remote} main moved while testing; nothing was pushed: run fm ship again")
                    ignored = _ci_ignored(root, tip)  # T-3439: GitHub runs the pushed commit's workflow, not main's
                    if not all(any(g.match(f) for g in ignored) for f in moved):  # T-2572: an untested tree never ships
                        _err(f"{remote} main moved while testing in files CI tests ({c.joinmore(sorted(moved), 3)}); "
                             "nothing was pushed: run fm ship again (it tests the new main)")
                    _git(wt, "checkout", "-q", "--detach", new)
                    again = _tower_files(root, last, new) if last else tower  # T-2963:the tower may have moved again
                    for sha in sent:  # T-3999: the one squashed commit, when the picks were squashed
                        if _pick(root, wt, sha, again).returncode:
                            _err(f"{remote} main moved while testing and re-picking onto it conflicted; nothing was pushed")
                    print(f"{remote} main moved while testing, only in files these commits don't touch: re-picked onto it")
                    tip = _git(wt, "rev-parse", "HEAD").strip()
                red_hold(p, root, published(root, picks=picks), "fm ship")  # the suite took its time: a merge may have turned red meanwhile
                try:
                    _push_main(p, b.id, tip, remote, "fm ship")
                    break
                except Exception as e:  # the grant came back with the failed push
                    if attempt == 2 or not _MOVED.search(str(e)):
                        raise
                    print(f"{remote} main moved before the push landed: fetching it again", flush=True)
            if not hit and not ran and not only and not red_first:
                _ship_green(p, tested, said, _red_rows(ship_meta).get("ship"))
            if keep:  # T-6097: the pushed tree is whole: what a cut run left is spent
                with contextlib.suppress(Exception):
                    c.update_meta(p, ship_resume=None)
            if c._git(root, "update-ref", SHIPPED, ref, timeout=60, proc=True).returncode:  # T-1951: main has them
                print(f"warning: couldn't move {SHIPPED} to {ref[:8]}; the next plain fm ship may offer these again")
            if c._git(root, "update-ref", SHIPPED_TIP, tip, timeout=60, proc=True).returncode:  # T-2527: --last-ship
                print(f"warning: couldn't move {SHIPPED_TIP} to {tip[:8]}; fm ci-watch --last-ship would watch an older ship")
        finally:
            _git(root, "worktree", "remove", "--force", wt, ok=True)
    spent = "the standing ship stays on" if b.id == c.STANDING_SHIP else "the publish grant is spent"  # T-5938
    print(f"shipped {n} to {remote} main at {tip} ({spent})."
          + ("" if args.watch else f" Watch CI in the background: fm ci-watch --commit {tip}"), flush=True)
    if chance is not None:  # T-2496: the bet is booked once the commit is on main
        from sampo import outcomes
        if outcomes.ship_bet(p, chance, b.id, tip):
            print(f"Ship bet: {outcomes._stated(chance)}% that CI's blocking jobs pass on {tip[:12]}; fm ci-watch settles it.")
            note = outcomes.ship_note(p, chance)  # T-2611: the record meets the number where it is typed
            if note:
                print(note)
    if not args.watch:
        return 0
    from sampo import ci  # T-1946
    code, msg = ci.watch(p, "main", 3, 30, commit=tip)
    print(msg)
    return code


# T-5661: a background job always re-enters the ordinary command with the same flags.
SHIP_BG = "sampo ship --bg"


def _ship_name(args):
    return SHIP_BG + (" --check" if getattr(args, "check", False) else "")


def _ship_bg_argv(args):
    out = []
    for key in ("remote", "test", "chance", "task"):
        if (arg := getattr(args, key, None)) is not None:
            out.append(f"--{key}={arg}")
    out += ["--" + key for key in ("watch", "head", "check") if getattr(args, key, False)]
    return out + (["--", *args.commits] if args.commits else [])


def _ship_bg(p, args):
    """Register the actual PID before handing the child its job ID. EOF cancels an unregistered start."""
    from sampo import cli, jobsreg
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        _err("background starts are off here, run sampo ship in the foreground")
    fm = os.path.join(c.PLUGIN_ROOT, "bin", "fm")
    argv = _ship_bg_argv(args)
    job = None
    try:
        with tempfile.NamedTemporaryFile(dir=p.dir, prefix="ship-bg-", suffix=".log", delete=False) as out:
            log = out.name
            proc = subprocess.Popen([sys.executable, fm, "ship", *argv], cwd=p.root, stdin=subprocess.PIPE,
                                    stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
                                    env={**os.environ, "FM_SHIP_REGISTER": "1"})
        with proc.stdin:
            c.reap_later(proc)
            job = jobsreg.add(p, _ship_name(args), "Background ship requested by operator", pid=proc.pid,
                              ticks=c.proc_ticks(proc.pid), log=log)
            proc.stdin.write((job["id"] + "\n").encode())
    except (ValueError, OSError) as e:
        if job:
            jobsreg.end(p, job["id"], "launch failed")
        _err(f"background ship could not start: {e}")
    return cli.out(args, {"ship": "started", "job": job["id"], "pid": proc.pid, "log": log},
                   f"ship started in the background (job {job['id']}, pid {proc.pid}, log {log}). Run sampo ship --status.")


def _ship_bg_status(p, args):
    from sampo import cli, jobsreg
    import statistics
    rows = [r for r in jobsreg.rows(p) if r["source"] == "manual" and r["name"] in (SHIP_BG, SHIP_BG + " --check")]
    if not rows:
        return cli.out(args, {"ship": None}, "No background ship (sampo ship --bg starts one).")
    r = max(rows, key=lambda entry: entry["start"])
    prior = [e["end"] - e["start"] for e in rows if e is not r and e["name"] == r["name"]
             and e["end"] and e["result"] == "exit 0" and e["end"] >= e["start"]]
    typical = round(statistics.median(prior)) if prior else None
    elapsed = max(0, int((r["end"] or time.time()) - r["start"]))
    usual = "unknown" if typical is None else f"{typical}s"
    phase = r.get("phase") or "starting"
    line = (f"{r['name']} {r['id']} {r['state']} {phase}, elapsed {elapsed}s (typical {usual}), "
            f"{r['result'] or 'no result'}, log {r['log']}")
    if r["name"].endswith(" --check") and r["end"]:  # its answer is the last line it said
        line += "".join(f"; {x}" for x in jobsreg._tail(p, r["log"], 1))
    return cli.out(args, {"ship": r, "elapsed": elapsed, "typical": typical}, c.plain(line))


def cmd_ship(args):
    if os.environ.pop("FM_SHIP_REGISTER", "") != "1":
        return _cmd_ship(args)
    from sampo import cli, jobsreg
    job = sys.stdin.readline(32).strip()
    p = cli.resolve(args)
    if (args.bg or args.status or not jobsreg.progress(p, job, _ship_name(args), "start")):
        _err("background ship was not registered, nothing was pushed")
    args._ship_job = job
    result = "exit 1"
    try:
        code = _cmd_ship(args) or 0
        # T-15054: --check answers 1 when main lacks commits (ship's own `return 1 if missing`; an error raises instead): the
        # check worked, so its job did not fail. A caller in the foreground still reads the 1
        result = "exit 0" if code == 1 and getattr(args, "check", False) else f"exit {code}"
        return code
    except SystemExit as e:
        result = f"exit {e.code if isinstance(e.code, int) else 1}"
        raise
    finally:
        jobsreg.end(p, job, result)


def _cmd_ship(args):
    from sampo import cli
    commits = list(args.commits or [])
    # T-5938: `auto` is the subcommand only as exactly `auto on|off|status`; a branch named auto still ships
    auto = len(commits) == 2 and commits[0] == "auto" and commits[1] in ("on", "off", "status")
    # T-11038: `pause` is the subcommand only as exactly `pause on|off|status` (a branch named pause still ships)
    pause = len(commits) == 2 and commits[0] == "pause" and commits[1] in ("on", "off", "status")
    background = getattr(args, "bg", False)
    status = getattr(args, "status", False)
    if (background or status) and (auto or pause):
        _err("background flags cannot change automatic shipping or pause settings")
    if status:
        if background or commits or _ship_bg_argv(args) or getattr(args, "why", None):
            _err("use --status alone to read the newest background ship")
        return _ship_bg_status(cli.resolve(args), args)
    if getattr(args, "why", None) and commits not in (["auto", "on"], ["pause", "on"]):
        _err("--why is for `sampo ship auto on` and `sampo ship pause on` alone (the user's own words); nothing was pushed")
    if auto:
        return cli.cmd_ship_auto(args)
    if pause:
        return cli.cmd_ship_pause(args)
    # T-6929: a lane or the lane pilot's headless claude never publishes trunk (a Haiku builder ran it from its worktree):
    # the same refusal as `ship auto on`. --check pushes nothing, so it stays open.
    if (c.caller_is_lane() or c.caller_is_builder(drive=False)) and not getattr(args, "check", False):  # T-13991: a cd is no way out
        _err("sampo ship from a lane or the headless pilot is refused: a lane never pushes trunk (its work reaches main by "
             "the land train); the main session runs sampo ship")
    p = cli.resolve(args)
    # T-11038: while `sampo ship pause on` holds, no ship pushes (the land's own ship runs this command too); --check does not push
    paused = c.ship_pause(p)
    if paused and not getattr(args, "check", False):
        _err("sampo ship is paused (sampo ship pause off resumes): " + str(paused.get("why") or "")[:200] + "; nothing was pushed")
    with contextlib.suppress(cli.UsageError):  # T-15897: a note; a push puts no hub up, and an exposed one refuses by itself
        if stale := stale_review(c.main_worktree(p.root) or p.root):
            print("note: " + stale, file=sys.stderr)
    if background:
        _scan_hold(p)
        return _ship_bg(p, args)
    try:
        return ship(p, args)
    finally:
        if not getattr(args, "check", False):  # T-6132: a verify this ship ended (or held off) starts now, not at the next train
            with contextlib.suppress(Exception):  # the ship's own result stands
                from sampo import train
                if not train.landing(p):  # a land starts its own, once its last ship is through (T-4718)
                    train.start_verify(p, c.main_worktree(p.root) or p.root, [False])


def _round(ctx):
    import argparse
    from sampo import cli
    if any(t.startswith("round-") for t in _git(ctx["root"], "tag", "--points-at", "HEAD").split()):
        return  # a resume after the tag was made but before its checkpoint
    cli.cmd_round(argparse.Namespace(**{**vars(ctx["args"]), "action": "close"}))


def _unfinished(state):
    return [n for n, _ in STEPS if n != "push" and n not in state["done"] and n not in state["skipped"]]


def _changed(state):
    """The tree was written to (a bump, changelog or commit step is done): another version can't start over it."""
    return bool({"bump", "changelog", "commit"} & set(state["done"]))


# T-2390: any other repo: the generic ritual, the same checkpoint file, resume and grant path
ANY_STEPS = [("tree", "the working tree is clean"),
             ("check", "fm check passes (the full gates)"),
             ("bump", "the one manifest's version (pyproject.toml, package.json, Cargo.toml, a gemspec or VERSION)"),
             ("changelog", "CHANGELOG.md's Unreleased entries are headed VERSION"),
             ("prove", "fm prove --release: the artifact built offline and run from a throwaway prefix"),
             ("commit", "commit 'Release VERSION' (the manifest and CHANGELOG.md only)"),
             ("tag", "a local annotated tag vVERSION"),
             ("push", "--push: the branch and the tag to the remote; spends this repo's active task's publish grant")]
MANIFESTS = (("pyproject.toml", r'(?m)^(version\s*=\s*")([^"]+)(")'), ("package.json", r'("version"\s*:\s*")([^"]+)(")'),
             ("Cargo.toml", r'(?m)^(version\s*=\s*")([^"]+)(")'), ("*.gemspec", r"""(\.version\s*=\s*["'])([^"']+)(["'])"""),
             ("VERSION", r"\A(\s*)(\d[^\s]*)()"))


def _manifest(root):
    """(relative path, pattern, version) of the one manifest that carries a version; UsageError naming what it read."""
    import glob
    found = []
    for pat, rx in MANIFESTS:
        for path in sorted(glob.glob(os.path.join(root, pat))):
            with open(path, encoding="utf-8", errors="replace") as f:
                m = re.search(rx, f.read(1 << 20))
            if m:
                found.append((os.path.relpath(path, root), rx, m.group(2)))
    if len(found) != 1:
        _err(f"{'no manifest carries a version' if not found else str(len(found)) + ' manifests carry a version: ' + ', '.join(x[0] for x in found)}"
             f" (looked at {', '.join(p for p, _ in MANIFESTS).replace('*.gemspec', 'a gemspec')}); release one with exactly one")
    return found[0]


def _release_red(p, root, args, remote, v, branch, sha=None):
    """A release's first question, before any step of it: is what it would tag or push red on trunk (red_hold)? With --red-ok
    REASON a person's waiver is taken first."""
    commits = published(root, sha or "HEAD", remote=remote, branch=branch, tag=f"v{v}")
    if getattr(args, "red_ok", None) is not None:
        waive_red(p, root, commits, args.red_ok, "fm release")
    red_hold(p, root, commits, "fm release")


def run_any(p, args, root, state, state_path):
    """T-2390: fm release VERSION outside Sampo's repo, a checkpoint after each of ANY_STEPS (state/release.json, as
    Sampo's own). A red or unproven fm prove --release stops before the commit; --push without this repo's active
    task's publish grant stops after the local tag and names the push.
    T-4805 exempt: the self-change gate judges Sampo's own plugin/ (it returns nothing in a tree without
    plugin/lib/fmguard.py), and this runs only outside Sampo's repo, so a hold here would judge no file."""
    import datetime
    v = args.version
    rel, rx, cur = _manifest(root)
    if args.dry_run:
        print(f"fm release {v} ({rel}: {cur}): {len(ANY_STEPS)} steps, a checkpoint after each (--resume continues)")
        for i, (n, what) in enumerate(ANY_STEPS, 1):
            print(f"  {i}. {n}: {what}")
        return 0
    if args.resume or (state and state.get("version") == v and state.get("any")):
        if not state or state.get("version") != v:
            _err(f"no unfinished release of {v} to resume")
        state["push"] = bool(args.push or state.get("push"))
    else:
        if state and state.get("version") != v and _unfinished(state):
            _err(f"the release of {state['version']} is unfinished: fm release {state['version']} --resume, or fm release --abandon")
        if not re.fullmatch(SEMVER, cur) or tuple(map(int, v.split("."))) <= tuple(map(int, cur.split("."))):
            _err(f"{v} isn't newer than {rel}'s {cur}")
        state = {"version": v, "old": cur, "done": [], "skipped": [], "push": bool(args.push), "remote": args.remote or "origin",
                 "any": rel}
    remote = state.get("remote") or "origin"
    if remote.startswith("-"):
        _err(f"--remote {remote!r} reads as a git option; name a remote or a URL")
    _release_red(p, root, args, remote, v, _git(root, "rev-parse", "--abbrev-ref", "HEAD").strip(), state.get("sha"))

    def tree():
        if _git(root, "status", "--porcelain").strip():
            _err("the tree has uncommitted changes; commit or finish them first")

    def bump():
        path = os.path.join(root, state["any"])
        with open(path, encoding="utf-8") as f:
            text = f.read()
        c.write_atomic(path, re.sub(rx, lambda m: m.group(1) + v + m.group(3), text, count=1))

    def changelog():
        path = os.path.join(root, "CHANGELOG.md")
        text = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
        if re.search(rf"(?m)^## {re.escape(v)} ", text):
            return
        if "## Unreleased\n" not in text:
            _err("CHANGELOG.md has no '## Unreleased' heading to put under the version")
        c.write_atomic(path, text.replace("## Unreleased\n", f"## Unreleased\n\n## {v} — {datetime.date.today().isoformat()}\n", 1))

    def prove():
        r = subprocess.run([*FM, "prove", root, "--release"], cwd=root)
        if r.returncode:
            _err(f"fm prove --release {'failed' if r.returncode == 1 else 'is unproven or refused'} (exit {r.returncode}): "
                 "a release closes on its artifact working; nothing was committed" + (
                     "" if r.returncode == 1 else " (an untrusted tree needs the user's sampo prove PATH --yes-run once)"))

    def commit():
        if _git(root, "log", "-1", "--format=%s").strip() != f"Release {v}":
            b = c.active_brief_fast(p, p.lane)
            with _trunk_turn(p):
                _git(root, "commit", "-qm", f"Release {v}", *(["--trailer", f"{c.TRAILER}: {b.id}"] if b else []), "--",
                     state["any"], *(["CHANGELOG.md"] if os.path.isfile(os.path.join(root, "CHANGELOG.md")) else []))
        state["sha"] = _git(root, "rev-parse", "HEAD").strip()

    def tag():
        if not _git(root, "tag", "-l", f"v{v}").strip():
            _git(root, "tag", "-a", f"v{v}", "-m", c.redact_local(f"Release {v}"), state.get("sha") or "HEAD")  # T-7615: routed

    def push():
        b = _grant(p)
        if not b:
            print(f"  stopped after the local tag: pushing v{v} to {remote} needs this repo's task's publish grant (fm ask "
                  f"ID publish); for the final report: the push of {v} waits on it")
            c.log_event(p, "release_push_waiting", data={"version": v, "remote": remote})
            return False
        branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
        red_hold(p, root, published(root, state.get("sha") or "HEAD", remote=remote, branch=branch, tag=f"v{v}"), f"fm release {v} --push")
        _hold_paused(p)  # T-11038: a paused project's release --push spends no grant and pushes nothing
        _spend(p, b.id, f"fm release {v}")
        _git(root, "push", remote, f"{state.get('sha') or 'HEAD'}:refs/heads/{branch}")
        _git(root, "push", remote, f"refs/tags/v{v}")
        return True

    fns = {"tree": tree, "check": lambda: _gate(root, "check"), "bump": bump, "changelog": changelog, "prove": prove,
           "commit": commit, "tag": tag, "push": push}
    for i, (name, _) in enumerate(ANY_STEPS, 1):
        if name in state["done"] or (name == "push" and not state["push"]):
            continue
        print(f"step {i}/{len(ANY_STEPS)} {name}", flush=True)
        try:
            ok = fns[name]()
        except Exception as e:
            _dump(state_path, state)
            if type(e).__name__ == "UsageError":
                raise type(e)(f"step {i} {name}: {e}\nstopped at step {i} ({name}); fix it, then: fm release {v} --resume")
            raise
        if ok is not False:
            state["done"].append(name)
        _dump(state_path, state)
    print(f"Released {v} ({state['any']}): tagged v{v}" + (", pushed" if "push" in state["done"] else ", not pushed"))
    return 0


def run(p, args):
    if getattr(args, "canary_status", False):
        return _canary_status(p) or 0
    state_path = os.path.join(p.dir, "release.json")
    # T-8215: only a missing file means no release. A read failure is not permission
    # to discard a checkpoint, even when corrupt JSON could be abandoned explicitly.
    try:
        checkpoint = os.lstat(state_path)
    except FileNotFoundError:
        state = None
    except OSError as exc:
        _err(f"cannot inspect {state_path}: {exc}")
    else:
        if not stat.S_ISREG(checkpoint.st_mode):
            _err(f"{state_path} is not a regular release checkpoint")
        try:
            state = _json(state_path)
            if not (isinstance(state, dict) and isinstance(state.get("version"), str)):
                raise ValueError
        except (ValueError, RecursionError):
            if not args.abandon:
                _err(f"{state_path} is unreadable: fm release --abandon forgets it")
            state = {"version": "(unreadable)"}
        except OSError as exc:
            _err(f"cannot read {state_path}: {exc}")
    if state:
        state.setdefault("skipped", [])
    if args.abandon:
        if state and args.dry_run:
            print(f"would abandon the release of {state['version']} (--dry-run: nothing changed)")
        elif state:
            try:
                current = os.lstat(state_path)
                if not os.path.samestat(checkpoint, current) or current.st_ctime_ns != checkpoint.st_ctime_ns:
                    _err(f"{state_path} changed during abandon. Inspect the current checkpoint.")
                os.remove(state_path)
            except OSError as exc:
                _err(f"cannot abandon {state_path}: {exc}")
        if not args.dry_run:
            print(f"abandoned the release of {state['version']}" if state else "no release in progress")
        return 0
    v = args.version
    if not v:
        _err("fm release VERSION (or --abandon)")
    for what, x in (("VERSION", v), ("--ui", args.ui)):
        if x and not re.fullmatch(SEMVER, x):
            _err(f"{what} is MAJOR.MINOR.PATCH, e.g. 1.2.20")
    root = c.git_root(p.root)
    pj = os.path.join(root or "", "plugin", ".claude-plugin", "plugin.json")
    if not root:
        _err("fm release runs in a git repo")
    if not os.path.isfile(pj):  # T-2390: any other repo gets the generic ritual
        return run_any(p, args, root, state, state_path)
    import datetime
    hour = datetime.datetime.now().hour
    bad = bad_hour(c.ledger_events(p, ["check_run"]), hour)
    if bad:  # T-1549: a warning, never a stop
        print(f"fm release: careful: gates started between {hour}:00 and {hour}:59 failed {bad[0]} of {bad[1]} times "
              f"in this project (overall {bad[2]:.0%}): by its record, a bad hour for a release", file=sys.stderr)
    if args.dry_run:
        print(f"fm release {v}: {len(STEPS)} steps, a checkpoint after each (--resume continues)")
        for i, (name, what) in enumerate(STEPS, 1):
            print(f"  {i}. {name}: {what}")
        return 0
    resume = args.resume
    if not resume and state:
        if state["version"] != v and _unfinished(state) and _changed(state):
            _err(f"the release of {state['version']} is unfinished: fm release {state['version']} --resume, or fm release --abandon")
        if state["version"] == v and not _unfinished(state) and args.push and "push" not in state["done"]:
            resume = True  # released but never pushed: only the push is left
        if state["version"] == v and _unfinished(state) and _changed(state):
            resume = True  # the same release stopped after its bump: starting over would say "isn't newer"
    if resume:
        if not state or state["version"] != v:
            _err(f"no unfinished release of {v} to resume" + (f" (the one in progress is {state['version']})" if state else ""))
        for k, new in (("ui", args.ui), ("remote", args.remote)):
            state[k] = new or state.get(k)
        state["push"] = bool(args.push or state.get("push"))
        state["no_check"] = bool(args.no_check or state.get("no_check"))
    else:
        cur = _json(pj).get("version", "")
        if not re.fullmatch(SEMVER, cur):
            _err(f"plugin.json's version {cur!r} isn't MAJOR.MINOR.PATCH; fix it first")
        done = []
        if v == cur and _git(root, "log", "-1", "--format=%s").strip() == f"Foreman {v}":
            done = ["tree", "check", "bump", "changelog", "commit"]  # T-2598: committed, checkpoints abandoned: go on
        elif tuple(map(int, v.split("."))) <= tuple(map(int, cur.split("."))):
            _err(f"{v} isn't newer than {cur}")
        state = {"version": v, "old": cur, "done": done, "skipped": [], "ui": args.ui, "push": bool(args.push),
                 "remote": args.remote, "no_check": bool(args.no_check)}
        if done:
            state["sha"] = _git(root, "rev-parse", "HEAD").strip()
    state["remote"] = state.get("remote") or "origin"
    if state["remote"].startswith("-"):
        _err(f"--remote {state['remote']!r} reads as a git option; name a remote or a URL")
    _release_red(p, root, args, state["remote"], v, "main", state.get("sha"))
    if getattr(args, "stale_ok", None) is not None and not state["push"]:
        _err("--stale-ok waives the safety gate of --push; without --push there is nothing to waive")
    if state["push"]:
        if state["no_check"] or state["skipped"]:
            _err("a release with skipped gates (--no-check) can't --push; nothing was changed")
        if not _grant(p):
            _err(_NEED_GRANT + "; nothing was changed")
        from sampo import replay  # T-1401: the guard's own corpus replay is green and recent, or the waiver is on the ledger
        note = replay.enforce(p, "fm release --push", getattr(args, "stale_ok", None))
        if note:
            print(f"  {note}")
        url = _git(root, "remote", "get-url", state["remote"], ok=True).strip() or state["remote"]
        if os.environ.get("FOREMAN_RELEASE_FM") and not os.path.isdir(url):
            _err("FOREMAN_RELEASE_FM (a stub fm for the gates, for tests) can't --push to a real remote; nothing was changed")
    ctx = {"root": root, "version": v, "ui": state["ui"], "push": state["push"], "remote": state["remote"],
           "old": state["old"], "p": p, "args": args, "state": state}

    def tree(_):
        if _git(root, "status", "--porcelain").strip():
            _err("the tree has uncommitted changes; commit or finish them first")

    fns = {"tree": tree, "check": lambda _: _gate(root, "check"), "bump": _bump, "changelog": _changelog,
           "commit": _commit, "release-check": lambda _: _gate(root, "release-check"), "canary": _canary,
           "push": _push, "round": _round}
    todo = [i for i, (n, _) in enumerate(STEPS)
            if n not in state["done"] and n not in state["skipped"] and (n != "push" or state["push"])]
    if not todo:
        print(f"Sampo {v} is already released: every step is done")
        return 0
    if "commit" in {STEPS[i][0] for i in todo} and (stale := stale_review(root)):  # T-15897: on a resume too: a fix moves HEAD
        _err(stale)
    if resume:
        print(f"resuming at step {todo[0] + 1} ({STEPS[todo[0]][0]})")
    for i in range(len(STEPS)):
        name = STEPS[i][0]
        if i not in todo and not (name == "push" and not state["push"]):
            continue
        print(f"step {i + 1}/{len(STEPS)} {name}", flush=True)  # a log file shows where a long run is
        if name == "push" and not state["push"]:
            print("  (no --push: nothing published; fm release V --push does it later)")
            continue  # not recorded: a later --push still has it to do
        if state["no_check"] and name in GATES:
            print("  skipped (--no-check)")
            state["skipped"].append(name)
        else:
            try:
                fns[name](ctx)
            except Exception as e:
                _dump(state_path, state)
                if type(e).__name__ == "UsageError":
                    raise type(e)(f"step {i + 1} {name}: {e}\nstopped at step {i + 1} ({name}); fix it, then: "
                                  f"fm release {v} --resume")
                raise
            state["done"].append(name)
        _dump(state_path, state)
    print(f"Sampo {v} released: " + (f"{len(state['skipped'])} gate(s) skipped ({', '.join(state['skipped'])}); "
                                       if state["skipped"] else "") + ("pushed" if "push" in state["done"] else "not pushed"))
    return 0


if __name__ == "__main__" and len(sys.argv) == 4 and sys.argv[1] == "--canary-worker":  # _canary's detached child
    with c.gate_lock("canary", say=lambda m: print(m, flush=True)):  # T-1668: queues behind fm check and release gates
        _canary_worker(sys.argv[2], sys.argv[3])
