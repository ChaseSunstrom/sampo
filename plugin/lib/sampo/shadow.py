"""T-3117/T-4168: the local shadow build. When a Claude lane returns for an S task, a local model builds the same brief once in
a throwaway worktree, niced: never merged, never waited on. The shadow is graded by the lane's own named tests and logged
as one local_build_parity event (the model as family and size only). The lane's verdict never depends on it: models advise,
proof decides."""
import collections
import contextlib
import fcntl
import json
import os
import re
import shlex
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

from sampo import core as c
from sampo import killsafe

MATCH_MIN = 5  # local_build_parity rows a class needs before a local model is said to match Claude on it
MATCH_RATE = 0.8  # the share of those rows where the local tests verdict agrees with Claude's
PROBE_S = 2.0  # seconds a local endpoint gets to answer GET /models before the server counts as busy
DEADLINE_S = 1800  # the brief's ceiling on one shadow build: timeout ends the child past it
DUTY_WINDOW_S = 600  # T-8197: the loopback duty window: a loopback shadow may hold the box for DUTY_SHARE of any such window
DUTY_SHARE = 0.5  # the share of DUTY_WINDOW_S a loopback shadow may run in; a start gets only the time left under it
GRADE_S = 900  # ponytail: the named tests' ceiling on the shadow's tree; a timeout grades the build as failed
# an open duty record older than this has no live watcher left (a crash): it is dropped. The watcher holds the record through
# the child and both grades (T-8500 review), so the bound covers the build's ceiling plus two grades and a margin.
DUTY_STALE_S = DEADLINE_S + 2 * GRADE_S + 60
SEED_DROP = ("trust", "trust_seen", "standing", "mandate", "session", "second_session", "pending_approvals")  # never seeded
TAIL_BYTES = 1 << 20  # the child's output tail read for its last tokens event
LOCAL_MODEL = "local"  # the profile the shadow runs on: a local server only, never a keyed cloud model
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """T-8500: a 3xx is the probe's answer, never followed: the bearer key goes to the URL the user set and no other."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # urllib raises HTTPError for the 3xx: probe_state reads that as busy


_OPEN = urllib.request.build_opener(_NoRedirect, urllib.request.ProxyHandler({}))  # a local URL never goes through HTTP_PROXY
_SIZE = re.compile(r"(\d+(?:\.\d+)?)b\b", re.I)
_FAMILY = re.compile(r"^([a-z]+)")
_SAFE = re.compile(r"[^A-Za-z0-9_-]")
FAMILIES = ("qwen", "llama", "gemma", "mistral", "phi", "deepseek", "granite", "smollm", "codestral", "devstral")  # public names


def model_label(name):
    """The public label of a local model: its family and its size (qwen3:27b-q4 is qwen, 27b). A name the labels do not
    read is 'local' with no size: the model's own name never reaches a shadow row."""
    s = str(name or "").lower()
    m = _FAMILY.match(s)
    size = _SIZE.search(s)
    if not m or m.group(1) not in FAMILIES:
        return {"family": "local", "size": ""}
    return {"family": m.group(1), "size": size.group(1) + "b" if size else ""}


def test_modules(verify):
    """The test modules a verify command names (`python3 plugin/tests/run.py test_a test_b -k X` is [test_a, test_b]);
    [] for any other command: a shadow grades by a test class or not at all."""
    words = str(verify or "").split()
    at = next((i for i, w in enumerate(words) if w.endswith("tests/run.py")), None)
    if at is None:
        return []
    out, i = [], at + 1
    while i < len(words):
        w = words[i]
        if w in ("-k", "--deadline"):  # a flag and its value: the value is no module
            i += 2
            continue
        if w.startswith("test_"):
            out.append(w)
        i += 1
    return out


def skip_reason(tier, verify, server="idle"):
    """None when a shadow build runs for this lane, else the reason it is logged with: an S task only, a verify that names
    a test module, and a model server that is up and idle (never queued behind lanes). 'none' (pick: no server answered,
    or loopback is off) is 'no shadow model': no tree is made and no test runs."""
    if tier != "S":
        return "not an S task"
    if not test_modules(verify):
        return "its command selects no test class"
    if server in ("none", "absent"):
        return "no shadow model"
    if server == "busy":
        return "skipped: busy"
    return None


def lan_servers(profiles=None):
    """(name, base_url, key_env) of the user's own servers that are not on this machine (T-8197): the profiles marked own
    whose host is not loopback, in profile order. key_env is None for an unkeyed server."""
    from sampo import models
    out = []
    for p in (models.profiles() if profiles is None else profiles):
        url = str(p.get("base_url") or "")
        host = (urllib.parse.urlsplit(url).hostname or "") if url else ""
        if p.get("own") and url and not models._loopback(host):  # every loopback spelling is this machine (T-5884)
            out.append((str(p.get("name") or ""), url, p.get("key_env") or None))
    return out


def pick(lan=None, loopback=None, local_on=None, probe=None):
    """T-8197: the server a shadow runs on, tried in order: the user's own LAN servers first, then the loopback endpoints
    only while local models are on. Returns {who, url, key_env, loopback, state}: the first idle server (state 'idle'), else
    'busy' when one answered but is busy, else 'none' (no shadow model). The loopback endpoints are never probed while local
    models are off, and a LAN server that answers stops the probing (loopback is not touched)."""
    from sampo import models
    lan = lan_servers() if lan is None else lan
    if local_on is None:
        local_on = not models.local_off()
    if loopback is None:
        loopback = [u for _, u in models.LOCAL] if local_on else []
    elif not local_on:
        loopback = []
    probe = probe_state if probe is None else probe
    # a LAN name that resolves to this machine is local (T-8500 review): with local models off it is not probed or run, and
    # with them on it is a loopback server, so its build holds the duty share like one
    cands = []
    for who, url, key in lan:
        here = models._names_loopback({"base_url": url})
        if here and not local_on:
            continue
        cands.append((who, url, key, here))
    cands += [(LOCAL_MODEL, u, None, True) for u in loopback]
    state = "none"
    for who, url, key, loop in cands:
        secret = None
        if key:  # a keyed server is probed with its key, so a server that wants one answers idle rather than refusing (T-8500)
            secret = models.secret(key)
            if not secret:  # its key is not set: a build on it could never start, so it is not picked
                continue
            try:  # the key goes only where models would send it: https, or a loopback or no-key host (T-8500)
                models._check_url({"name": who, "key_env": key}, url, secret)
            except models.ModelError:
                continue
        st = probe(url) if secret is None else probe(url, secret)
        if st == "idle":
            return {"who": who, "url": url, "key_env": key, "loopback": loop, "state": "idle"}
        if st == "busy":
            state = "busy"
    return {"who": None, "url": None, "key_env": None, "loopback": False, "state": state}


def probe_state(url, key=None):
    """'idle' when the endpoint answers GET /models, 'busy' when it answers late or with an error (a server still generating
    a reply), 'absent' when nothing listens. key, when given, is sent as the bearer token the server asks for. The proxy
    environment is ignored (_OPEN): a local server reads as up."""
    req = urllib.request.Request(url.rstrip("/") + "/models", headers={"Authorization": f"Bearer {key}"} if key else {})
    try:
        _OPEN.open(req, timeout=PROBE_S).close()
        return "idle"
    except urllib.error.HTTPError:  # the server answered: it is up, but not free to take a build
        return "busy"
    except urllib.error.URLError as e:
        return "busy" if isinstance(e.reason, (TimeoutError, socket.timeout)) else "absent"
    except (TimeoutError, OSError):  # a timeout on the body read, or a refused connection
        return "absent"


def server_state(urls=None, probe=None):
    """'idle' when an endpoint is up and free, else 'busy' when one is up but busy, else 'absent'. The endpoints
    (models.LOCAL) are probed with probe_state; a probe returns one of those three words."""
    if probe is None:
        from sampo import models
        urls = urls or [u for _, u in models.LOCAL]
        probe = probe_state
    states = [probe(u) for u in urls]
    return "idle" if "idle" in states else "busy" if "busy" in states else "absent"


def served_model(urls=None, opener=None):
    """The name of the first model the first endpoint that lists one serves (GET /models, its first id), '' when none does.
    The name is only labelled (model_label): a shadow row carries family and size, never the name itself."""
    if opener is None:
        from sampo import models
        urls = [u for _, u in models.LOCAL] if urls is None else urls  # an empty list asks nothing (no fallback to loopback)
        opener = _OPEN.open
    for u in urls:
        try:
            r = opener(u.rstrip("/") + "/models", timeout=PROBE_S)
            try:
                data = json.loads(r.read(65536).decode("utf-8", "replace"))
            finally:
                r.close()
            return str(data["data"][0]["id"])
        except Exception:  # an endpoint that is down or lists no model: the next one answers for the label
            continue
    return ""


def argv(tid, python, plugin_root, model=LOCAL_MODEL, deadline=DEADLINE_S):
    """The shadow's command: `sampo code --task ID --lane` on the picked profile (model), under nice (the lowest priority)
    and timeout's deadline (seconds; a loopback start gets only its duty budget, T-8197). The profile is pinned: without it
    the child would take whatever model `sampo code` picks by default."""
    return ["timeout", f"{deadline:g}", "nice", "-n", "19", python, os.path.join(plugin_root, "bin", "sampo"), "code",
            "--task", tid, "--model", model, "--lane", "--json"]  # --json: the child's tokens events reach the watcher


def throwaway(lane_dir, tid, rev="HEAD"):
    """A detached worktree of rev (the lane's commit) under a fresh temp dir: the shadow builds and commits there, so the
    returned lane is never touched. The id is cut to safe characters before it names the folder. ponytail: the temp dir
    and the worktree are removed by the shadow's watcher after grading; a crashed watcher leaves them for a reaper."""
    from sampo import lanepilot  # every git call through the pilot's hardened runner (HARDEN_GIT, drivers emptied)
    safe = _SAFE.sub("_", str(tid or "")) or "x"
    folder = tempfile.mkdtemp(prefix=f"shadow-{safe}-")
    path = os.path.join(folder, "wt")
    try:
        r = lanepilot._g(lane_dir, "worktree", "add", "--detach", path, rev, proc=True)
        if r.returncode:
            raise OSError(f"git worktree add failed ({r.returncode})")
    except BaseException:  # T-7853: a failed add (any exception) leaves its temp folder for nothing: removed here
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return path


def event_data(task, cls, model, tests_pass, review, wall_s, tokens, files_overlap, claude_pass=None, week="", why=""):
    """The data of one local_build_parity event: the grades a Claude lane's own record carries, next to the model's label.
    claude_pass is Claude's measured verdict on the same named tests (claude_grade), None when it was not measured; week
    keys the weekly rollup; why names a failed grade (no commit, timeout) and is '' otherwise."""
    return {"task": task, "class": cls, "model": model_label(model), "tests_pass": bool(tests_pass),
            "claude_pass": None if claude_pass is None else bool(claude_pass), "graded": claude_pass is not None,
            "week": str(week or ""), "review": str(review or ""),
            "wall_s": round(float(wall_s or 0), 1), "tokens": int(tokens or 0),
            "files_overlap": round(float(files_overlap or 0), 3), "why": str(why or "")}


def record(p, data):
    """Append one local_build_parity event for a finished shadow build (the ledger chain, as every event)."""
    return c.log_event(p, "local_build_parity", task=data.get("task"), data=data)


def parity_rows(p):
    """The data of every local_build_parity event on the ledger, oldest first (the rows every rollup reads)."""
    return [dict(e.get("data") or {}) for e in c.ledger_events(p, kinds=["local_build_parity"])]


def ran(r):
    """True when a shadow row is a build that ran: it spent tokens and names its model. A row with 0 tokens or no model
    never ran (T-8197: the 65 dud builds of 2026-11-27 agreed on empty diffs, which read as matches)."""
    return int(r.get("tokens") or 0) > 0 and bool((r.get("model") or {}).get("family"))


def not_run(rows):
    """How many shadow rows never ran (ran() is False): counted apart, never as matched or differed."""
    return sum(1 for r in rows if not ran(r))


def rollup(rows):
    """{class: {n, matched, rate, failed, reworked, causes}} over local_build_parity rows. Only a row whose Claude verdict was
    measured (claude_pass is not None) and whose build ran (ran) counts: matched is the rows where the local tests verdict
    agrees with Claude's own. failed counts the local builds whose tests failed, causes says why (the grade's why, or 'tests
    fail'); reworked counts the rows the local reviewer sent back ('changes needed'). A row counts only when its Claude verdict
    was written by the grade ('graded'): rows written before that carried an assumed verdict and count nowhere. A shadow is
    never merged, so there is no landed figure here."""
    out = {}
    for r in rows:
        if not ran(r) or r.get("claude_pass") is None or r.get("graded") is not True:
            continue
        s = out.setdefault(str(r.get("class") or ""), {"n": 0, "matched": 0, "failed": 0, "reworked": 0, "causes": {}})
        s["n"] += 1
        s["matched"] += bool(r.get("tests_pass")) == bool(r.get("claude_pass"))
        if not r.get("tests_pass"):
            s["failed"] += 1
            cause = str(r.get("why") or "tests fail")
            s["causes"][cause] = s["causes"].get(cause, 0) + 1
        s["reworked"] += str(r.get("review") or "") == "changes needed"
    for s in out.values():
        s["rate"] = round(s["matched"] / s["n"], 3) if s["n"] else None
    return out


def per_model(rows):
    """{model label: rollup(rows)} where the label is the family and size ('qwen 27b'): a 27B row and an 8B row never pool."""
    by = collections.defaultdict(list)
    for r in rows:
        m = r.get("model") or {}
        by[f"{m.get('family') or 'local'} {m.get('size') or ''}".strip()].append(r)
    return {k: rollup(v) for k, v in sorted(by.items())}


def _matched(s):
    """True when a class's rollup is a match: MATCH_MIN or more rows and MATCH_RATE or more of them agree."""
    return s["n"] >= MATCH_MIN and s["rate"] >= MATCH_RATE


def weekly(rows):
    """{week: rollup} over local_build_parity rows keyed by their 'week' (week_of at the event): one rollup per week, so a
    class's match is read week by week. Each class's stats carry 'match', whether it matches Claude in that week."""
    by = {}
    for r in rows:
        by.setdefault(str(r.get("week") or ""), []).append(r)
    out = {}
    for w, rs in sorted(by.items()):
        roll = rollup(rs)
        for s in roll.values():
            s["match"] = _matched(s)
        out[w] = roll
    return out


def matches(rows):
    """The classes a local model matches Claude on: MATCH_MIN or more rows and MATCH_RATE or more of them agree."""
    return sorted(k for k, s in rollup(rows).items() if _matched(s))


def week_of(ts=None):
    """ISO year-week of a time (the weekly rollup's key)."""
    return time.strftime("%G-W%V", time.gmtime(ts or time.time()))


def _seed(home, lane_dir, tid):
    """T-7981: copy the lane's project into the child's temp home, so `sampo code --task ID` finds its task there: the project's
    meta without the SEED_DROP keys (trust, standing and the like never reach the child), the models.json the profiles read,
    and the one brief the build is for. Copies, never links: the child reads its own files, never the real state. False when
    the lane has no project (nothing is seeded)."""
    try:
        p = c.find_project(lane_dir)
        if p is None:
            return False
        with open(os.path.join(p.dir, "meta.json"), encoding="utf-8") as fh:
            meta = json.load(fh)
        state = os.path.join(home, ".claude", "foreman", "state")
        dst = os.path.join(state, "projects", p.slug)
        os.makedirs(os.path.join(dst, "tasks"), exist_ok=True)
        meta = {k: v for k, v in meta.items() if k not in SEED_DROP}
        with open(os.path.join(dst, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh)
        for name in os.listdir(os.path.join(p.dir, "tasks")):
            if name == f"{tid}.md" or name.startswith(f"{tid}-"):
                shutil.copyfile(os.path.join(p.dir, "tasks", name), os.path.join(dst, "tasks", name))
        models_json = os.path.join(c.foreman_home(), "models.json")
        if os.path.isfile(models_json):
            shutil.copyfile(models_json, os.path.join(home, ".claude", "foreman", "models.json"))
        return True
    except (OSError, ValueError, AttributeError):  # an unreadable project seeds nothing: the child finds no task, as before
        return False


DUTY_FILE = "shadow-duty.json"  # T-8197: the loopback duty records under the state folder: [[start, end or null], ...]


def _duty_load():
    """The loopback duty records as [(start, end or None)]; [] when there are none or the file cannot be read."""
    try:
        with open(os.path.join(c.state_dir(), DUTY_FILE), encoding="utf-8") as fh:
            return [(float(s), None if e is None else float(e)) for s, e in json.load(fh)]
    except (OSError, ValueError, TypeError):
        return []


def _duty_save(rows, now):
    """Write the duty records, dropping the closed ones older than the window (they can no longer count)."""
    keep = [(s, e) for s, e in rows if e is None or now - e <= DUTY_WINDOW_S]
    try:
        os.makedirs(c.state_dir(), exist_ok=True)
        c.write_atomic(os.path.join(c.state_dir(), DUTY_FILE), json.dumps([[s, e] for s, e in keep]))
    except OSError:  # no state folder: the record is not kept, and a loopback start then sees no duty (never a crash)
        pass


@contextlib.contextmanager
def _duty_lock():
    """T-8500: one exclusive flock around a duty read-modify-write, so two sessions' records both land. No state folder
    means no record is kept either way (_duty_save), so the body then runs unlocked."""
    fd = None
    try:
        os.makedirs(c.state_dir(), exist_ok=True)
        fd = os.open(os.path.join(c.state_dir(), DUTY_FILE + ".lock"), os.O_RDWR | os.O_CREAT, 0o600)
    except OSError:
        fd = None
    if fd is None:
        yield
        return
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def _duty_claim(now):
    """T-8500: the budget check and the open record in one locked step, so two launches cannot both read a free duty share
    and both start. Returns (budget, reason, start): reason set (and start None) when the shadow is skipped, else its record's
    start, written by the parent before the fork so a start right after sees it running."""
    with _duty_lock():
        budget, reason = duty_budget(now)
        if reason:
            return budget, reason, None
        _duty_save(_duty_load() + [(now, None)], now)
    return budget, "", now


def _duty_close(start, now):
    """Close the open record that started at start, at now (the watcher's last act)."""
    with _duty_lock():
        rows = [(s, now if (s == start and e is None) else e) for s, e in _duty_load()]
        _duty_save(rows, now)


def duty_budget(now, rows=None):
    """T-8197: (seconds, reason) a loopback shadow started at now may run: the share (DUTY_SHARE) of DUTY_WINDOW_S left once the
    loopback shadows' busy time in the window ending now is taken out, capped at DEADLINE_S. (0.0, reason) when one is still
    running ('skipped: one at a time') or the share is spent ('skipped: duty cap'). An open record older than DUTY_STALE_S has
    no watcher left (a crash) and is ignored."""
    rows = _duty_load() if rows is None else rows
    live = [(s, e) for s, e in rows if e is not None or now - DUTY_STALE_S <= s <= now + 5]  # a future start is a clock fault, not a run
    if any(e is None for _, e in live):
        return 0.0, "skipped: one at a time"
    lo = now - DUTY_WINDOW_S
    busy = sum(max(0.0, min(e, now) - max(s, lo)) for s, e in live)
    left = DUTY_SHARE * DUTY_WINDOW_S - busy
    if left <= 0:
        return 0.0, "skipped: duty cap"
    return min(left, DEADLINE_S), ""


def run(tid, lane_dir, tier, verify, server, rev="HEAD", out=None, who=LOCAL_MODEL, key=None, deadline=DEADLINE_S):
    """Launch the niced shadow for a returned S lane, its cwd a throwaway worktree of rev (the lane's commit, never the
    lane's own tree): (Popen, None) when started, or (None, reason) when skipped (the reason is logged by the caller). The
    child runs in its own session, so a stopped caller does not take it down through the lane's group. out, a file the
    child's stdout goes to (its tokens events), else nothing is kept. who is the profile the child runs on (pick's), key the
    name of that profile's key: a keyed server is never built on (its key would reach the unsandboxed build), so a
    key skips the build. deadline its timeout."""
    reason = skip_reason(tier, verify, server)
    if reason:
        return None, reason
    if not (shutil.which("timeout") and shutil.which("nice")):  # no coreutils (macOS without them): no niced build, no tree
        return None, "skipped: no timeout or nice"
    try:
        wt = throwaway(lane_dir, tid, rev)
    except (OSError, subprocess.SubprocessError):
        return None, "skipped: no throwaway worktree"
    home = None
    try:
        try:
            home = tempfile.mkdtemp(prefix="shadow-home-")  # T-7829: the child's HOME and XDG dirs, a fresh redirect, never the user's home
        except OSError:
            _drop(lane_dir, wt)
            return None, "skipped: no temp home"
        _seed(home, lane_dir, tid)  # T-7981: the child's own copy of its project and brief, before it starts
        try:  # the env is read before the child: a failure there is the env's, named as such, never a child that never started
            env = _child_env(home, _git_identity(lane_dir))
        except OSError:
            _drop(lane_dir, wt, home)
            return None, "skipped: no child env"
        # A keyed server's key is never put in the build child's env: the unsandboxed build runs model-chosen commands
        # that would read it (adversary review, T-8500). A keyed LAN server is not picked for a shadow build instead.
        # ponytail: keyed servers skipped, a per-build scoped token or a sandbox is the upgrade when they must build.
        if key:
            _drop(lane_dir, wt, home)
            return None, "skipped: keyed server (its key would reach the build)"
        try:
            proc = subprocess.Popen(argv(tid, sys.executable, c.PLUGIN_ROOT, model=who, deadline=deadline), cwd=wt, env=env,
                                    stdin=subprocess.DEVNULL,
                                    stdout=out if out is not None else subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    start_new_session=True)
        except OSError:  # the child never started: its tree and temp home are dropped here, not left for a reaper
            _drop(lane_dir, wt, home)
            return None, "skipped: no child"
    except BaseException:  # T-7853: any other failure drops the tree and the home too, then propagates; nothing is left behind
        _drop(lane_dir, wt, home)
        raise
    proc.worktree = wt  # the shadow's tree, read back by the watcher that grades it
    proc.home = home  # the child's temp home, removed with the tree once graded
    return proc, None


def _drop(lane_dir, wt, home=None):
    """Remove the shadow's worktree, its temp folder and its temp home (the lane's own tree is never touched)."""
    from sampo import lanepilot
    try:  # T-7853: each removal runs even when git's remove fails, so the temp folder and the home never survive it
        lanepilot._g(lane_dir, "worktree", "remove", "--force", wt, proc=True)
    finally:
        shutil.rmtree(os.path.dirname(wt), ignore_errors=True)
        if home:
            shutil.rmtree(home, ignore_errors=True)


def tokens_used(path):
    """The tokens the shadow spent: the last tokens event the child printed (total_in + total_out, both cumulative), read from
    the file's tail; 0 when none is there. A count is only ever a number the child reported, never a guess."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            fh.seek(max(0, fh.tell() - TAIL_BYTES))
            lines = fh.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return 0
    total = 0
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:  # a line cut at the tail's start, or a plain text line
            continue
        if isinstance(e, dict) and e.get("event") == "tokens":
            total = sum(v for v in (_count(e.get("total_in")), _count(e.get("total_out"))))
    return total


def _count(v):
    """A token count the child reported: a positive whole number, else 0."""
    return v if isinstance(v, int) and not isinstance(v, bool) and v > 0 else 0


def _clean_env():
    """The environment a shadow's tests run in: the path and locale only, no token or key the user's shell holds."""
    return {k: os.environ[k] for k in ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR") if k in os.environ}


def _home_env(home):
    """_clean_env with HOME and the XDG config, cache and data dirs under home, a fresh temp folder (T-7829). That is a
    redirect of the env vars, not a sandbox: code that asks the passwd database or opens an absolute path still reaches
    the user's files. Only an OS sandbox closes that. ponytail: env redirect, upgrade to unshare/bwrap when it must hold."""
    return dict(_clean_env(), HOME=home, XDG_CONFIG_HOME=os.path.join(home, ".config"),
                XDG_CACHE_HOME=os.path.join(home, ".cache"), XDG_DATA_HOME=os.path.join(home, ".local", "share"))


_IDENTITY_KEYS = (("user.name", "NAME"), ("user.email", "EMAIL"))


def _git_identity(lane_dir):
    """T-7834 review: the name and email the child's git commit needs. Its HOME is a temp folder, so the user's ~/.gitconfig
    is gone; the identity is read here instead, from the lane's repo config (global included), and passed as GIT_AUTHOR_* and
    GIT_COMMITTER_* unless the caller's environment already sets them. A repo that cannot be asked gives none."""
    ident = {}
    for role in ("AUTHOR", "COMMITTER"):
        for var in ("NAME", "EMAIL"):
            if f"GIT_{role}_{var}" in os.environ:
                ident[f"GIT_{role}_{var}"] = os.environ[f"GIT_{role}_{var}"]
    for key, var in _IDENTITY_KEYS:
        val = c._git(lane_dir, "config", "--get", key, fail="").strip()  # core's git runner: no repo or a timeout reads as no value
        for role in ("AUTHOR", "COMMITTER"):
            if val:
                ident.setdefault(f"GIT_{role}_{var}", val)
    return ident


def _child_env(home, ident=None):
    """The build child's environment: _home_env, plus the git identity _git_identity read (ident), so its commit still
    carries the user's name. Only HOME and the XDG dirs are redirected. FOREMAN_HOME and FOREMAN_STATE are not set and no
    link to the real state is made (T-7834 review: a link let model code reach the real trust record): the child's foreman
    home resolves under its temp HOME, where _seed (run) copies in the one project and brief it needs (T-7981).
    ponytail: an env redirect, not a sandbox: code that asks the passwd database or opens an
    absolute path still reaches the real state; upgrade to
    unshare/bwrap when it must hold."""
    return dict(_home_env(home), **(ident or {}))


def _rm_at(dfd, name):
    """Remove name under the open folder dfd. Every step is relative to dfd and no link is followed: a link is unlinked,
    its target never touched, so a path swapped for a link after a check cannot redirect the delete (review, T-7026)."""
    if not stat.S_ISDIR(os.stat(name, dir_fd=dfd, follow_symlinks=False).st_mode):
        os.unlink(name, dir_fd=dfd)
        return
    sub = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=dfd)
    try:
        for entry in os.listdir(sub):
            _rm_at(sub, entry)
    finally:
        os.close(sub)
    os.rmdir(name, dir_fd=dfd)


def _clear_tests(wt):
    """Remove the build's plugin/tests from the shadow's tree without ever following a link: a plugin or tests the build
    committed as a symlink is unlinked, its target (a folder outside the tree) never touched; a real folder goes whole.
    Each step is taken through the folder's open descriptor, so a link swapped in mid-way is never followed."""
    try:
        root = os.open(wt, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
        return
    try:
        try:
            plugin = os.open("plugin", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
        except FileNotFoundError:
            return
        except OSError:  # a link or a file where plugin should be: unlinked whole
            try:
                _rm_at(root, "plugin")
            except OSError:
                pass
            return
        try:
            _rm_at(plugin, "tests")
        except OSError:  # a missing tests folder is nothing to clear (ignore_errors, as before)
            pass
        finally:
            os.close(plugin)
    finally:
        os.close(root)


def lane_tests(wt, tip):
    """Put the lane's own test runner and test modules back in the shadow's tree, from tip (the lane's commit): a build's
    edits or new files under plugin/tests never grade it. False when git cannot restore them (the build is not graded)."""
    from sampo import lanepilot
    _clear_tests(wt)  # every file the build left there, tracked or not
    return lanepilot._g(wt, "checkout", tip, "--", "plugin/tests", proc=True).returncode == 0


def grade(wt, verify, tip):
    """(tests_pass, why): the verify's named test modules, run in the shadow's own tree with a clean environment in a
    process group of their own (killed whole past GRADE_S). A build that made no commit past the lane's tip fails, and so
    does one whose tests cannot be put back from the lane's commit (lane_tests): the runner it edited never grades it.
    ponytail: the code under test is the shadow's own; a sandbox is the upgrade path."""
    from sampo import lanepilot
    head = lanepilot._g(wt, "rev-parse", "HEAD", proc=True).stdout.strip()
    if not head or head == tip:
        return False, "no commit"
    return _run_named(wt, verify, tip)


def claude_grade(wt, verify, tip):
    """Claude's own side of the comparison (T-7026): the lane's tip, the shadow's tree reset to it, graded on the same named
    tests. True or False is a measured verdict; None when the tip cannot be checked out or its tests cannot be restored, so
    the row is no agreement either way (never a guessed pass)."""
    from sampo import lanepilot
    try:
        if lanepilot._g(wt, "checkout", "--detach", "--force", tip, proc=True).returncode != 0:
            return None
    except Exception:  # noqa: BLE001 — an unreadable tip is an unmeasured Claude side, never a pass
        return None
    ok, why = _run_named(wt, verify, tip)
    return None if why == "tests not restored" else ok


def _run_named(wt, verify, tip):
    """(tests_pass, why): the verify's named test modules run in wt from the lane's tip's runner, with a clean environment in
    a process group of their own (killed whole past GRADE_S). Used for the shadow's build and for Claude's tip alike."""
    words = shlex.split(str(verify or ""))
    at = next((i for i, w in enumerate(words) if w.endswith("tests/run.py")), None)
    if at is None:
        return False, "no test command"
    args = []
    for w in words[at + 1:]:
        if w in ("&&", "||", ";", "|"):
            break
        args.append(w)
    if not lane_tests(wt, tip):
        return False, "tests not restored"
    home = tempfile.mkdtemp(prefix="shadow-home-")  # ponytail: the build's code runs unsandboxed; a fresh HOME redirects the env-based lookups only (not absolute paths or the passwd db), a sandbox is the upgrade path
    try:
        proc = subprocess.Popen([sys.executable, "plugin/tests/run.py"] + args, cwd=wt, env=_home_env(home),
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)
        try:
            code = proc.wait(timeout=GRADE_S)
        except subprocess.TimeoutExpired:
            _kill_group(proc.pid)  # the run's whole group: its own children too
            proc.wait()
            return False, "timeout"
        return code == 0, ""
    finally:
        shutil.rmtree(home, ignore_errors=True)


def review(b, wt, tip):
    """The local reviewer's verdict on the shadow's diff against the lane's tip (T-6089's lens path), '' when no local model
    settles it or the diff is past the reviewer's prompt cap. Fails toward '': a verdict only ever comes from a local answer."""
    from sampo import lanepilot
    try:
        diff = lanepilot._g(wt, "diff", tip, "HEAD", proc=True).stdout
        if not diff.strip() or len(diff) > lanepilot.LOCAL_PROMPT_CAP:
            return ""
        verdict, _ = lanepilot.local_review(f"Task {b.id}: the shadow build of this lane's brief.", "correctness", diff)
        return str(verdict or "")
    except Exception:  # noqa: BLE001 — an unreachable reviewer is no verdict, never a failure of the shadow
        return ""


def files_overlap(main, tip, wt):
    """The share of the lane's files the shadow also touched (0.0 when the lane's own diff cannot be read)."""
    from sampo import lanepilot
    lane, _ = lanepilot.lane_diff(main, tip)
    if not lane:
        return 0.0
    shadow = {x for x in lanepilot._g(wt, "diff", "--name-only", tip, "HEAD", proc=True).stdout.splitlines() if x}
    return len(shadow & set(lane)) / len(set(lane))


def skip_log(p, b, reason):
    """The skip's one line: local_build_skipped with the reason (a busy or absent server, a lane that is not an S task)."""
    return c.log_event(p, "local_build_skipped", task=b.id, data={"reason": reason, "class": f"{b.tier}/{b.type}"})


def launch(p, b, main, tip, server=None):
    """Start the shadow for a lane the pilot has just accepted (T-3117). The caller never waits: a skip is logged as
    local_build_skipped with its reason; a start forks a detached watcher that runs the niced child in a throwaway worktree
    of the lane's tip, waits for it, grades it by the verify's named tests, and logs the one local_build_parity event.
    Returns the skip reason, or '' when the watcher started."""
    verify = next((v for _, v in b.verify_cmds() if v), "")
    if server is None:
        picked = pick()  # T-8197: the own LAN servers first, loopback only while local models are on
    else:  # a state the caller probed (tests, the pilot's own probe): the loopback profile
        picked = {"who": LOCAL_MODEL, "url": None, "key_env": None, "loopback": True, "state": server}
    reason = skip_reason(b.tier, verify, picked["state"])
    if not reason:  # T-8996: a shadow whose payback is negative over the window runs at its cheapest setting: none
        from sampo import budget as spend
        reason = spend.turned_down("shadow_lanes", p)
    if reason:
        skip_log(p, b, reason)
        return reason
    budget, t0 = DEADLINE_S, None
    if picked["loopback"]:  # T-8197: a loopback shadow runs one at a time and only within its duty share of the window
        budget, reason, t0 = _duty_claim(time.time())  # the check and the parent's record, under one lock (T-8500)
        if reason:
            skip_log(p, b, reason)
            return reason
    try:
        pid = os.fork()
    except OSError:
        if t0 is not None:
            _duty_close(t0, time.time())
        raise
    if pid:  # the caller: the watcher is its child's problem, not the lane's
        return ""
    try:  # the watcher: a session of its own, no stdio shared with the lane's caller
        os.setsid()
        devnull = os.open(os.devnull, os.O_RDWR)
        for fd in (0, 1, 2):
            os.dup2(devnull, fd)
        # the lane's open files (a project lock is an flock on one) must not stay held for the whole build: close them all
        os.closerange(3, 65536)
        _watch(p, b, main, tip, verify, budget=budget, duty=t0)
    except Exception:  # noqa: BLE001 — a failing watcher is no lane's failure: the verdict never depends on the shadow
        if t0 is not None:  # it failed before _watch could close the parent's record: close it here (idempotent) (T-8500)
            _duty_close(t0, time.time())
    finally:
        os._exit(0)


def _kill_group(pid):
    """SIGKILL the shadow's session (its group id is the child's pid); none left is fine. A stubbed pid is never signalled."""
    if not (isinstance(pid, int) and pid > 1):
        return
    try:
        killsafe.killpg(pid, signal.SIGKILL)  # T-5900: the helper refuses a pid this process did not start
    except OSError:
        pass


def _reap_group(proc):
    """Wait for the shadow's child, then kill whatever its session still runs, so a process the build left behind never
    writes into the tree the grade runs in (review, T-7026). With waitid the child is waited for without reaping (WNOWAIT),
    so its pid, the group's id, cannot be reused before the kill. A stubbed or non-int pid is never signalled."""
    pid = proc.pid
    if not (isinstance(pid, int) and pid > 1):
        proc.wait()
        return
    if hasattr(os, "waitid"):
        os.waitid(os.P_PID, pid, os.WEXITED | os.WNOWAIT)
        _kill_group(pid)
        proc.wait()
    else:
        proc.wait()
        _kill_group(pid)


def _watch(p, b, main, tip, verify, budget=DEADLINE_S, duty=None):
    """The watcher's whole job: start the niced build (run), wait for it, grade it, log the event, drop the throwaway tree.
    budget is the child's deadline (a loopback start's duty share); duty, the launch's open duty record, is closed last."""
    t0 = time.time()
    try:
        return _watch_build(p, b, main, tip, verify, budget, t0, loop=duty is not None)
    finally:
        if duty is not None:
            _duty_close(duty, time.time())


def _watch_build(p, b, main, tip, verify, budget, t0, loop=False):
    picked = pick()  # the server is probed again here, not assumed: one gone since launch's probe is skipped, never graded as a failure
    # loop: the kind launch picked (a loopback start holds a duty record). An idle server of the other kind has no duty record
    # and no budget for it, so the build is skipped, never run (T-8500)
    if picked["state"] == "idle" and picked["loopback"] != loop:
        return skip_log(p, b, "skipped: server changed since launch")
    model = served_model([picked["url"]] if picked["url"] else []) or picked["who"] or LOCAL_MODEL  # the name it serves (labelled only)
    fd, out = tempfile.mkstemp(prefix="shadow-out-")  # the child's stdout: its tokens events, read after it ends
    try:
        with os.fdopen(fd, "w") as fh:
            proc, why = run(b.id, main, b.tier, verify, picked["state"], rev=tip, out=fh, who=picked["who"] or LOCAL_MODEL,
                            key=picked["key_env"], deadline=budget if picked["loopback"] else DEADLINE_S)
        if proc is None:
            return skip_log(p, b, why)
        wt = proc.worktree
        try:
            _reap_group(proc)
            ok, why = grade(wt, verify, tip)
            rev = review(b, wt, tip)  # both read the build's diff, so they run before the tree is reset to Claude's tip
            overlap = files_overlap(main, tip, wt)
            claude = claude_grade(wt, verify, tip)  # Claude's side measured on the same named tests, never assumed
            data = event_data(task=b.id, cls=f"{b.tier}/{b.type}", model=model, tests_pass=ok, review=rev,
                              wall_s=time.time() - t0, tokens=tokens_used(out), files_overlap=overlap,
                              claude_pass=claude, week=week_of(), why=why)
            return record(p, data)
        finally:
            _drop(main, wt, proc.home)
    finally:
        try:
            os.remove(out)
        except OSError:
            pass
