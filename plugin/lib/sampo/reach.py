"""T-5197 (child c1 of T-4311, Other machines within a minute): what a change needs from a running session.

needs(root, a, b) sorts the files that differ between commits a and b into what a running session must do:
  now      the next call takes it (plugin/lib, the hook dispatcher script plugin/hooks/hook: each event runs it fresh)
  reload   the session re-reads its hook table (plugin/hooks/hooks.json)
  restart  a monitor is started again (plugin/monitors/monitors.json), and so is any plugin file no row names
  read     the session reads the rules again (plugin/rules/)
Tests, docs (docs/, MASTER.md, plugin/README.md) and anything outside plugin/ that no row names need nothing.
PATTERNS is the one path-pattern table, data not code: a path takes the bucket of the first row that names it. A row
ending in "/" names every path under that folder; any other row names exactly one file.

code_id(root, ref) names the plugin code at a commit: a hash of the blob ids and paths of every plugin/ file except
plugin/tests/, read from the commit (not the worktree), so it moves on a committed plugin change and on nothing else.
Only tell and after_merge notify sessions, after a confirmed checkout move."""
import functools
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time

from sampo import core as c
from sampo import jobgit

NOW, RELOAD, RESTART, READ, NONE = "now", "reload", "restart", "read", None
BUCKETS = ("now", "reload", "restart", "read")

PATTERNS = (
    ("plugin/tests/", NONE),
    ("plugin/README.md", NONE),
    ("plugin/lib/", NOW),
    ("plugin/hooks/hooks.json", RELOAD),
    ("plugin/hooks/", NOW),
    ("plugin/monitors/monitors.json", RESTART),
    ("plugin/rules/", READ),
    ("plugin/", RESTART),  # any other plugin file: restarting is the answer that never leaves stale code running
    ("docs/", NONE),
    ("MASTER.md", NONE),
)


def bucket_of(rel):
    """The bucket of one repo-relative path, None when a running session needs nothing for it."""
    for row, bucket in PATTERNS:
        if rel == row or row.endswith("/") and rel.startswith(row):
            return bucket
    return NONE


def _git(root, *args):
    """git's stdout through core's one git runner (T-0961); a failure raises here, as this module's callers expect."""
    r = c._git(root, *args, timeout=60, proc=True)
    if r.returncode:
        raise ValueError(f"git {args[0]} failed: {r.stderr.strip()[:200]}")
    return r.stdout


def _ref(name):
    """A ref name only: one starting with a dash would be read by git as an option (e.g. --output=PATH)."""
    if not isinstance(name, str) or not name or name.startswith("-"):
        raise ValueError(f"not a ref: {name!r}")
    return name


def needs(root, a, b):
    """{bucket: sorted paths} for every bucket, all four always present (empty lists when nothing is needed)."""
    out = {k: [] for k in BUCKETS}
    diff = _git(root, "diff", "--name-status", "--no-renames", "-z", _ref(a), _ref(b), "--")
    rows = iter(diff.rstrip("\0").split("\0") if diff else ())
    for status, rel in zip(rows, rows, strict=True):
        bucket = bucket_of(rel)
        if bucket == READ and status == "D":
            bucket = RESTART  # a session can only forget a removed rule by dropping the prior context
        if bucket:
            out[bucket].append(rel)
    return {k: sorted(v) for k, v in out.items()}


def code_id(root, ref="HEAD"):
    """12 hex digits naming the plugin code at ref (tests left out): equal ids mean equal plugin code."""
    if ref == "HEAD" and not any(os.environ.get(k) for k in jobgit.REDIRECTS):
        from sampo import hooks
        if sha := hooks._lane_head(root):
            return _committed_code(os.path.realpath(root), sha)
    return _tree_code(root, ref)


@functools.lru_cache(maxsize=8)
def _committed_code(root, sha):
    """Only immutable commit IDs are cached. A missing ref or an unreadable tree is retried."""
    return _tree_code(root, sha)


def _tree_code(root, ref):
    rows = [row for row in _git(root, "ls-tree", "-r", "-z", _ref(ref), "--", "plugin").split("\0")
            if row and not row.split("\t", 1)[1].startswith("plugin/tests/")]
    return hashlib.sha1("\0".join(rows).encode("utf-8")).hexdigest()[:12]


def restart_loops(root, records, ref="HEAD"):
    """T-10429: {"name pid": sorted plugin/lib paths} for each record of sampo.procs whose loop had imported a module that changed
    between its start commit and ref. A loop that imported none of the changed files is left out."""
    out = {}
    for r in records:
        if not r.get("modules") or not r.get("commit"):
            continue
        try:
            changed = _git(root, "diff", "--name-only", "--no-renames", "-z", _ref(r["commit"]), _ref(ref), "--").split("\0")
        except ValueError:  # a start commit git no longer has: that loop is left out, the rest are still told
            continue
        if hit := set(r["modules"]) & set(changed):
            out[f"{r.get('name', '?')} {r.get('pid', '?')}"] = sorted(hit)
    return dict(sorted(out.items()))


def tell(root, before, after):
    """Send one local note for changes a running session needs to act on. Return (counts per bucket, sessions woken).
    T-5198: the note is from sampo, names no rule or skill that hooks._INJECTION flags, and wakes each live session."""
    from sampo import bus, hooks, train
    changes = needs(root, before, after)
    counts = {k: len(v) for k, v in changes.items()}
    screen = hooks._INJECTION.search
    lines = []
    if counts[RELOAD]:
        lines.append("Run /reload-plugins for the changed hook table.")
    if counts[RESTART]:
        lines.append("Restart to load changed plugin files.")
    names = [x for x in changes[READ] if not screen(x)]
    if names:
        paths = ", ".join(c.plain(x) for x in names)
        if len(paths) > 900:
            # The single note is capped at 2000 characters. Keep every action ahead of optional detail.
            paths = f"{len(names)} files in plugin/rules changed between {before[:12]} and {after[:12]}."
        lines.append("Read the changed rules " + paths)
    if any(x.startswith("plugin/skills/") for x in changes[RESTART]):
        lines.extend(note for _, note in train.skill_notes(root, before, after) if not screen(note))
    woken = 0
    if lines:
        bus.send("all", f"Sampo {after[:12]} landed. " + " ".join(lines), sender="sampo")
        for s in bus.live():
            woken += bool(bus.wake(s.get("session_id")))  # T-5198: a live session reads the note now, not at its next call
    return counts, woken


def after_merge(p, main, base, tip, merged_at):
    """Notify on a live checkout move only. A delivery failure cannot turn a landing into a retry."""
    if base == tip or os.path.realpath(main) != os.path.dirname(os.path.realpath(c.PLUGIN_ROOT)):
        return
    from sampo import bus
    data = {"sha": tip, "told": 0}
    try:
        counts, woken = tell(main, base, tip)
        data["needs"] = counts
        if any(counts[k] for k in (RELOAD, READ, RESTART)):
            data["told"], data["woken"] = len(bus.live()), woken
    except Exception as exc:
        data["error"] = type(exc).__name__
    data["seconds"] = round(max(0, time.time() - merged_at), 3)
    try:
        c.log_event(p, "reach_sessions", data=data)
    except Exception as exc:
        print(f"sampo: reach_sessions recording failed ({type(exc).__name__})", file=sys.stderr)
    try:
        push_boxes(p, tip, merged_at)
    except Exception as exc:
        try:
            c.log_event(p, "reach_boxes_error", data={"sha": tip, "error": type(exc).__name__})
        except Exception:
            print(f"sampo: box delivery could not start ({type(exc).__name__})", file=sys.stderr)


# T-5201: a conductor registration alone grants no deployment rights. Only this checkout's private,
# untracked .git/sampo-reach.json can opt in. Each entry must still exactly match the registration.
# {"enabled":true,"branch":"foreman/build","boxes":{"office":{"target":"user@box","fm":"/opt/sampo/plugin/bin/fm"}}}
BOX_REF = "refs/heads/sampo-latest"
SSH = ("ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "StrictHostKeyChecking=yes",
       "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes")
BOX_LIMIT = 16
PARALLEL = 4


def _destination(remote):
    """Plain SSH aliases or user@host and an absolute or home-relative path to a Sampo executable."""
    from sampo import bus
    target, fm = remote.get("target"), remote.get(bus.REMOTE_FM_KEY)
    if not isinstance(target, str) or len(target) > 200 or not re.fullmatch(
            r"(?:[A-Za-z0-9_][A-Za-z0-9_.-]*@)?[A-Za-z0-9][A-Za-z0-9_.-]*", target):
        return None
    if not isinstance(fm, str) or len(fm) > 200:
        return None
    m = re.fullmatch(r"(\$HOME/|~/|/)((?:[A-Za-z0-9_.-]+/)+)plugin/bin/(fm|sampo)", fm)
    if not m or any(x in (".", "..") for x in m[2].strip("/").split("/")):
        return None
    return target + ":" + ("/" if m[1] == "/" else "") + m[2].rstrip("/")


def _policy(p):
    from sampo import bus
    root = os.path.realpath(p.root)
    if (root != os.path.dirname(os.path.realpath(c.PLUGIN_ROOT)) or os.path.islink(os.path.join(root, ".git"))
            or any(os.environ.get(prefix + flag) for prefix in ("FOREMAN_", "SAMPO_")
                   for flag in ("NO_NET", "NO_BACKGROUND", "NO_PUSH"))):
        return None
    file = os.path.join(root, ".git", "sampo-reach.json")
    try:
        fd = os.open(file, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except (FileNotFoundError, NotADirectoryError):
        return None
    with os.fdopen(fd, "rb") as f:
        s = os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid() or s.st_mode & 0o077 or s.st_size > 16384:
            return None
        policy = json.loads(f.read(16385))
    if (not isinstance(policy, dict) or policy.get("enabled") is not True
            or policy.get("branch") not in ("main", "foreman/build")):
        return None
    boxes = policy.get("boxes")
    if not isinstance(boxes, dict) or not 0 < len(boxes) <= BOX_LIMIT:
        return None
    peers = bus.remotes()
    seen = set()
    for name, box in boxes.items():
        if (not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]{0,39}", name) or not isinstance(box, dict)
                or set(box) != {"target", bus.REMOTE_FM_KEY} or not _destination(box) or _destination(box) in seen):
            return None
        registered = peers.get(name) or {}
        if box != {"target": registered.get("target"), bus.REMOTE_FM_KEY: registered.get(bus.REMOTE_FM_KEY) or bus.REMOTE_FM}:
            return None
        seen.add(_destination(box))
    return policy


def _landed(p, head, policy):
    if not policy or not isinstance(head, str) or not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", head):
        return False

    def read(*args):
        return c._git(p.root, *args, fresh=True, timeout=3).strip()

    return (read("symbolic-ref", "-q", "HEAD") == "refs/heads/" + policy["branch"]
            and read("rev-parse", "--verify", "HEAD^{commit}") == head
            and json.loads(read("show", head + ":plugin/.claude-plugin/plugin.json")).get("name") == "sampo")


def _command(root, argv, host, timeout):
    """Bound both output and time for a box. No raw remote output enters the ledger."""
    import selectors
    from sampo import remotecap
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_SSH_VARIANT="ssh", GIT_SSH_COMMAND=" ".join(SSH))
    with remotecap.slot(host, wait=3), selectors.DefaultSelector() as sel:
        proc = subprocess.Popen(argv, cwd=root, env=env, start_new_session=True, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        end, buf = time.monotonic() + timeout, bytearray()
        try:
            sel.register(proc.stdout, selectors.EVENT_READ)
            while sel.select(max(0, end - time.monotonic())):
                chunk = os.read(proc.stdout.fileno(), 8192)
                if not chunk:
                    return proc.wait(timeout=max(0, end - time.monotonic())), bytes(buf)
                buf.extend(chunk)
                if len(buf) > 65536:
                    raise ValueError("box output too long")
            raise subprocess.TimeoutExpired(argv, timeout)
        finally:
            proc.stdout.close()
            if proc.poll() is None:
                c.kill_group(proc)
                proc.wait(timeout=2)


def _deploy(p, head, policy, remote):
    if _policy(p) != policy or not _landed(p, head, policy) or c.push_held(p):
        return "refused", "authorization or head changed"
    from sampo import release
    if red := release.red_push(p, p.root, head, tag="box"):  # a box runs what it gets: a red trunk waits for its fix here too
        return "refused", red
    # A Git URL rewrite could redirect an otherwise authorized push to a different host.
    config = c._git(p.root, "config", "--get-regexp", r"^url\..*\.(pushinsteadof|insteadof)$",
                    proc=True, fresh=True, timeout=3)
    if config.returncode != 1:
        return "refused", "cannot establish an unmodified destination"
    target = remote["target"]
    host = target.split("@")[-1].lower()
    cmd = ["git", "-c", "push.followTags=false", "-c", "push.recurseSubmodules=no", "push", "--porcelain",
           "--quiet", "--", _destination(remote), head + ":" + BOX_REF]
    rc, out = _command(p.root, cmd, host, 20)
    if rc:
        return ("refused", "push rejected") if b"!\t" in out else ("unreachable", "push failed")
    if _policy(p) != policy or not _landed(p, head, policy) or c.push_held(p):
        return "refused", "authorization or head changed"
    rc, out = _command(p.root, [*SSH, target, f"{remote['fm']} update --from {BOX_REF} --json"], host, 30)
    if rc == 255:
        return "unreachable", "ssh failed"
    answer = json.loads(out)
    if not isinstance(answer, dict):
        return "failed", "invalid update result"
    status = answer.get("status")
    if status == "refused":
        return "refused", "box refused update"
    if rc or status not in ("updated", "current") or answer.get("ahead", 0) != 0 or answer.get("to") != head:
        return "failed", "update did not confirm landed head"
    return status, ""


def _push_one(p, head, merged_at, policy, name):
    try:
        status, why = _deploy(p, head, policy, policy["boxes"][name])
    except (OSError, subprocess.TimeoutExpired) as exc:
        status, why = "unreachable", type(exc).__name__
    except Exception as exc:
        status, why = "failed", type(exc).__name__
    try:
        c.log_event(p, "box_live", data={"box": name, "status": status, "head": head[:12], "sha": head,
                                        "seconds": round(max(0, time.time() - merged_at), 3), "why": why})
    except Exception:  # a ledger failure must not discard a newer head already waiting
        print(f"sampo: could not record box_live for {head[:12]}", file=sys.stderr)


def _marker(p):
    return os.path.join(p.dir, "reach-boxes", "marker.json")


def _live(p):
    try:
        with open(_marker(p)) as f:
            m = json.load(f)
    except FileNotFoundError:
        return None
    if m["start"] and c.proc_ticks(m["pid"]) == m["start"]:
        return m


def _spawn(p):
    return c.reap_later(subprocess.Popen(c.module_argv("sampo.reach", "boxes", p.root), cwd=p.root,
                                       env=c.env_without_sessions(os.environ),
                                       start_new_session=True, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))


def _unlisted_notice(p):
    """T-5201: a registered box gets no merge until this checkout's .git/sampo-reach.json lists it. Say so once per merge,
    so the silence reads as a choice and not as a delivery."""
    from sampo import bus
    if any(os.environ.get(prefix + flag) for prefix in ("FOREMAN_", "SAMPO_") for flag in ("NO_NET", "NO_BACKGROUND", "NO_PUSH")):
        return
    if os.path.lexists(os.path.join(os.path.realpath(p.root), ".git", "sampo-reach.json")):
        return
    names = sorted(bus.remotes())
    if names:
        print(f"sampo: registered box(es) {', '.join(names)} get no merge: list them in .git/sampo-reach.json to opt in "
              "(plugin/lib/sampo/reach.py:159)", file=sys.stderr)


def push_boxes(p, head, merged_at):
    policy = _policy(p)
    if not policy:
        _unlisted_notice(p)
        return
    marker = _marker(p)
    with c.lock(os.path.dirname(marker), timeout=2):
        if not _landed(p, head, policy):
            return
        m = _live(p)
        if m and head in (m.get("current"), (m.get("again") or {}).get("head")):
            return
        if not m:
            proc = _spawn(p)
            m = {"pid": proc.pid, "start": c.proc_ticks(proc.pid)}
            if not m["start"]:
                raise RuntimeError("no worker identity")
        m["again"] = {"head": head, "merged_at": merged_at, "policy": policy}
        c.write_atomic(marker, json.dumps(m), mode=0o600)


def _drain(p):
    """Serialize only the hand-off. A burst during transport leaves its newest landed head for the next pass."""
    from concurrent.futures import ThreadPoolExecutor
    marker = _marker(p)
    while True:
        with c.lock(os.path.dirname(marker)):
            m = _live(p)
            if not m or m["pid"] != os.getpid():
                return
            job = m.get("again")
            if not job:
                os.unlink(marker)
                return
            m.update(current=job["head"], again=None)
            c.write_atomic(marker, json.dumps(m), mode=0o600)
        with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
            list(pool.map(lambda name: _push_one(p, job["head"], job["merged_at"], job["policy"], name),
                          job["policy"]["boxes"]))


if __name__ == "__main__" and len(sys.argv) == 3 and sys.argv[1] == "boxes":
    project = c.find_project(sys.argv[2], create=False)
    if project:
        _drain(project)
