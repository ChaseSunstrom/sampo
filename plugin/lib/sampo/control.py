"""T-7045: the control pin, `sampo control status | promote REV | rollback`.

A promoted commit is a last-known-good build: its plugin/ tree is exported (git archive, no worktree registry) to
state/control/<sha>/, and the pin file names it. The pipeline verbs (py.CONTROL_VERBS) then run that tree's bin, so a bad
merge to trunk cannot break the machine that would land its fix; editing verbs keep running HEAD. Promote and rollback
move the pin atomically (a temp file, then os.replace) and append one row per move to state/control/ledger.jsonl.
Run from the live checkout (it is not a pipeline verb, so it never runs the pinned code)."""
import fcntl
import io
import json
import os
import stat
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

from sampo import py


class ControlError(Exception):
    """A refusal the operator can act on: the message says what to run instead."""


def _git_env():
    """The environment git runs in, without its GIT_* variables: an inherited GIT_DIR or GIT_WORK_TREE would make
    `git -C root` read another repository (T-8415: a pin could take another repo's commit)."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _run_git(argv, **kw):
    try:
        return subprocess.run(["git", *argv], check=False, env=_git_env(), **kw)
    except OSError as e:  # no git on PATH: a refusal the operator can act on, not a traceback
        raise ControlError(f"git is not available ({e.strerror or e}). Fix: install git, then retry") from None


def _git(root, *args):
    return _run_git(["-C", root, *args], capture_output=True, text=True)


def resolve(root, rev):
    """REV as a full commit sha in root. A ref name, a short sha or HEAD all resolve; anything that starts with '-' does not."""
    if not isinstance(rev, str) or not rev or rev.startswith("-"):
        raise ControlError(f"not a commit: {rev!r}. Fix: sampo control promote <sha|tag|HEAD>")
    r = _git(root, "rev-parse", "--verify", "-q", rev + "^{commit}")
    sha = r.stdout.strip() if r.returncode == 0 else ""
    if not py.is_commit(sha):
        raise ControlError(f"no commit named {rev!r} in {root}")
    return sha


def _tree_dir(state, sha):
    return os.path.join(state, "control", sha)


def _exported(state, sha):
    plugin = os.path.join(_tree_dir(state, sha), "plugin")
    return py.trusted_exec_tree(plugin) and py._trusted_file(os.path.join(plugin, "bin", "sampo"))


def export(root, sha, state):
    """plugin/ at sha, extracted to state/control/<sha>/ (once: an existing export is reused). Atomic: a temp folder,
    then one rename."""
    dest = _tree_dir(state, sha)
    if _exported(state, sha):
        return dest
    if os.path.lexists(os.path.join(dest, "plugin", "bin", "sampo")):
        raise ControlError(f"existing export {sha} is not trusted; inspect it before retrying")
    r = _run_git(["-C", root, "archive", "--format=tar", sha, "plugin"], capture_output=True)
    if r.returncode != 0:
        raise ControlError(f"git archive failed for {sha}: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    tmp = f"{dest}.tmp-{os.getpid()}"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    try:
        with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tar:
            tar.extractall(tmp, filter="data")
        if not py._trusted_file(os.path.join(tmp, "plugin", "bin", "sampo")):
            raise ControlError(f"{sha} has no plugin/bin/sampo: it is not a Sampo checkout")
        if not py.trusted_exec_tree(os.path.join(tmp, "plugin")):
            raise ControlError(f"{sha} has no trusted plugin/bin and plugin/lib tree")
        shutil.rmtree(dest, ignore_errors=True)  # not exported (a crash left it partial): the rename needs the place
        os.replace(tmp, dest)
    except tarfile.TarError as e:
        raise ControlError(f"the archive of {sha} did not extract: {e}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)  # a no-op after the rename
    return dest


def read_pin(state=None):
    return py.control_pin_record(state)


def _write_pin(state, rec):
    """The pin, replaced in one rename: a reader sees the old pin or the new one, never a torn file."""
    path = os.path.join(state, "control", "pin")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    try:
        try:
            os.unlink(tmp)  # a stale temp file from a crash: unlink never follows a link planted at its name (T-8415)
        except FileNotFoundError:
            pass
        # O_EXCL: the temp file is created here or the move fails; a file another user planted there is never written
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644), "w", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        try:
            directory = os.open(os.path.dirname(path), os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)  # persist the rename and the ledger's directory entry
            finally:
                os.close(directory)
        except OSError as e:
            raise ControlError(f"pin moved but its directory sync failed: {e}") from e
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _move_row(pin):
    """T-9874: the same rename commits the pin and all fields needed to replay its one ledger row."""
    move = pin["move"]
    if not (isinstance(move, dict) and move.get("action") in ("promote", "rollback")
            and type(move.get("offset")) is int and move["offset"] >= 0
            and isinstance(move.get("ts"), str) and len(move["ts"]) == 20):
        raise ControlError("invalid pin ledger receipt")
    try:
        time.strptime(move["ts"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as e:
        raise ControlError("invalid pin ledger timestamp") from e
    return {"ts": move["ts"], "action": move["action"], "sha": pin["sha"], "previous": pin["previous"]}


def _ledger(f, pin):
    """Complete only the exact missing suffix. No scan, truncation or duplicate append after a crash.
    A previous sync may have failed even when all bytes are visible, so sync before retiring the receipt."""
    data = (json.dumps(_move_row(pin), sort_keys=True) + "\n").encode()
    offset = pin["move"]["offset"]
    size = os.fstat(f.fileno()).st_size
    if not offset <= size <= offset + len(data):
        raise ControlError("control ledger length disagrees with the pin receipt")
    if offset:
        f.seek(offset - 1)
        if f.read(1) != b"\n":
            raise ControlError("control ledger receipt does not start on a row boundary")
    f.seek(offset)
    prefix = f.read(len(data) + 1)
    if not data.startswith(prefix):
        raise ControlError("control ledger tail disagrees with the pin receipt")
    if len(prefix) < len(data):
        f.seek(0, os.SEEK_END)
        f.write(data[len(prefix):])
        f.flush()
    os.fsync(f.fileno())
    return len(prefix) < len(data)


def _open_ledger(name, flags):
    return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)


def _move(state, rec, action, *, expected=None):
    """Serialize writers before reading the pin. Recover an interrupted move on the next authorized write,
    including a same-SHA promote. Old pins have no receipt and never cause a speculative append."""
    path = os.path.join(state, "control", "ledger.jsonl")
    with open(path, "a+b", opener=_open_ledger) as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ControlError("control ledger is not a regular file")
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as e:
            raise ControlError("control pin is busy, retry after the other move") from e
        cur = py.control_pin_record(state, with_move=True)
        if cur is None and os.path.lexists(os.path.join(state, "control", "pin")):
            raise ControlError("cannot verify the current pin")
        if expected and cur != expected:
            raise ControlError("control pin changed before the move, retry")
        if cur and "move" in cur:
            recovered = _ledger(f, cur)
            if recovered and action == cur["move"]["action"] == "rollback":
                raise ControlError("recovered the previous rollback; pin unchanged. Request another rollback to swap back")
        if (cur and cur["sha"]) != rec["previous"] or (action == "rollback" and (not cur or cur["previous"] != rec["sha"])):
            raise ControlError("control pin changed before the move, retry")
        if cur and cur["sha"] == rec["sha"]:
            return
        offset = f.seek(0, os.SEEK_END)
        if offset:
            f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":
                raise ControlError("control ledger ends with an incomplete row")
        move = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "action": action, "offset": offset}
        pin = dict(rec, move=move)
        _write_pin(state, pin)
        try:
            _ledger(f, pin)
        except OSError as e:
            raise ControlError(f"the pin moved to {rec['sha'][:12]} but its ledger row could not be confirmed: {e}") from e


def last_move(state):
    """Watchdog reads only a complete last row for the actual pin. Readers never repair state."""
    with open(os.path.join(state, "control", "ledger.jsonl"), "rb", opener=_open_ledger) as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None
        fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
        pin = py.control_pin_record(state, with_move=True)
        if not pin:
            return None
        size = f.seek(0, os.SEEK_END)
        f.seek(max(0, size - 1024))
        tail = f.read(1024)
        if not tail.endswith(b"\n"):
            return None
        line = tail[:-1].rsplit(b"\n", 1)[-1]
        row = json.loads(line)
        if not isinstance(row, dict) or row.get("sha") != pin["sha"] or row.get("previous") != pin["previous"]:
            return None
        if "move" in pin and (_move_row(pin) != row or pin["move"]["offset"] != size - len(line) - 1):
            return None
        return row, pin


def promote(root, rev, state=None):
    """Pin REV (a commit of root): export it, then move the pin; the old pin becomes `previous`. Returns the sha.
    Promoting the pinned commit again is a no-op (no row)."""
    state = state or py.state_root()
    sha = resolve(root, rev)
    return _pin_candidate(root, sha, state, py.control_pin_record(state, with_move=True))


def _pin_candidate(root, sha, state, cur):
    """Use the pin as it was before the probe. A concurrent rollback can return to the same SHA."""
    export(root, sha, state)  # idempotent; also repairs a pinned build whose exported tree went missing
    _move(state, {"sha": sha, "previous": cur["sha"] if cur else None}, "promote", expected=cur)
    return sha


def rollback(state=None, *, expected=None):
    """Pin the previous build again; the one rolled off becomes `previous`, so a second rollback goes forward."""
    state = state or py.state_root()
    cur = py.control_pin_record(state, with_move=True)
    if not cur or not cur["previous"]:
        raise ControlError("nothing to roll back to: the pin has no previous build. Fix: sampo control promote <sha>")
    if expected and cur != expected:
        raise ControlError("control pin changed before rollback")
    back = cur["previous"]
    if not _exported(state, back):
        raise ControlError(f"the previous build {back} is no longer exported here. Fix: sampo control promote {back}")
    _move(state, {"sha": back, "previous": cur["sha"]}, "rollback", expected=cur)
    return back


BREACH = "breach.json"  # T-7046: the build a breach rolled off, so a second breach of the rolled-back pin stops


def _breached(state):
    try:
        with open(os.path.join(state, "control", BREACH), encoding="utf-8") as f:
            return json.load(f).get("rolled_off")
    except (OSError, ValueError, AttributeError):
        return None


def _file_task(root, title):
    """File one task with the trunk's own capture verb (a canary or breach is the lead's to see, urgent)."""
    try:
        r = subprocess.run([sys.executable, os.path.join(root, "plugin", "bin", "sampo"), "capture", "--source", "self",
                            "--urgent", title], cwd=root, capture_output=True, text=True, check=False, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:  # a pin already moved must not be followed by a traceback
        return f"no task filed ({e}): {title}"
    return "" if r.returncode == 0 else f"no task filed (capture exit {r.returncode}): {title}"


def _smoke(root, sha, state):
    """T-7046: the canary's default probe: the candidate's exported bin starts and its CLI parser builds (`--help`), exit 0,
    then one real verb (`status --json`) runs on the copied state (T-7753): it imports the verb modules the parser loads
    lazily, which `--help` never does. A stronger probe is the `probe` argument of canary(). Returns the failing class or
    None."""
    # The export itself can already be live. Run trusted candidate code in its own disposable copy,
    # without inheriting the operator's checkout, state, provider settings, user imports or stdin.
    source = os.path.join(export(root, sha, state), "plugin")
    try:
        with tempfile.TemporaryDirectory(prefix="sampo-canary-") as scratch:
            work = os.path.realpath(scratch)
            plugin = shutil.copytree(source, os.path.join(work, "plugin"), symlinks=True)
            home, isolated = os.path.join(work, "home"), os.path.join(work, "state")
            os.mkdir(home, 0o700)
            os.mkdir(isolated, 0o700)
            env = dict(HOME=home, FOREMAN_HOME=work, FOREMAN_STATE=isolated, TMPDIR=work, PATH=os.defpath,
                       FOREMAN_NO_BACKGROUND="1", FOREMAN_NO_LOCAL_MODELS="1", PYTHONDONTWRITEBYTECODE="1")
            # status names the project it is run in: a scratch git repo stands for the operator's checkout (T-7753)
            project = os.path.join(work, "project")
            _run_git(["init", "-q", project], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for argv, failing in ((["--help"], "sampo --help"), (["status", "--json"], "sampo status --json (a real verb)")):
                r = subprocess.run([sys.executable, "-I", "-B", os.path.join(plugin, "bin", "sampo"), *argv],
                                   cwd=project, env=env, timeout=300, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, check=False)
                if r.returncode != 0:
                    return failing
    except (OSError, subprocess.TimeoutExpired):
        return "sampo --help or status (timed out or not run)"
    return None


def unproven(root, sha):
    """T-7753: "" when a full run of the suite at exactly this commit is recorded green and none red, else why not. A
    record is the trunk heartbeat's newest ledger row or the merge's own post-merge verify. The verify must be a whole pass
    (lanes._whole_pass: no part of the suite, no flaky class, no revert taken off first, no red called unrelated) of this
    commit itself, not one covered by a newer merge or taken over from another run."""
    from sampo import core, lanes
    p = core.find_project(root)
    if p is None:
        return "this checkout is no Sampo project, so no test run of it is recorded"
    beats = [d["result"] == "green" for e in core.ledger_events(p, ("trunk_heartbeat",))
             if (d := e.get("data") or {}).get("sha") == sha and d.get("result") in ("green", "red")]
    runs, rec = beats[-1:], lanes.pm_records(p).get(sha) or {}
    if rec.get("state") in ("red", "semantic"):
        runs.append(False)
    elif (rec.get("state") == "green" and not rec.get("reused_from") and not rec.get("receipt_pending")
          and (rec.get("covered_by") or sha) == sha == rec.get("run_at", sha)  # _pm_cover names the newest commit as its own cover
          and lanes._whole_pass(dict(rec, covered_by=None), allow_cached=True)):
        runs.append(True)
    if not all(runs):
        return f"a full test run of it is recorded red (a flake: sampo lane verify --reset {sha[:12]} runs it again)"
    return "" if runs else "no full test run of it is recorded"


def canary(root, rev, state=None, probe=None, file_task=None):
    """T-7046: promote REV only after its canary is green. The probe (default: the candidate's own smoke run) returns the
    failing class or None. Green: promote moves the pin. Red: the pin stays where it was and one task names the failing
    class. Returns {ok, sha, failing}."""
    state = state or py.state_root()
    sha = resolve(root, rev)
    cur = py.control_pin_record(state, with_move=True)
    failing = (probe or (lambda r, s: _smoke(r, s, state)))(root, sha)
    if failing:
        (file_task or (lambda t: _file_task(root, t)))(
            f"Canary failed for {sha[:12]} ({failing}): the pin stays where it was; fix it before promoting")
        return {"ok": False, "sha": sha, "failing": failing}
    _pin_candidate(root, sha, state, cur)
    return {"ok": True, "sha": sha, "failing": None}


def breach_rollback(root, state=None, file_task=None, *, expected=None):
    """T-7046: a breach after promotion rolls the pin back to the previous build, once, and files one task naming the
    merges between the two pins. A second breach of the rolled-back build files and stops (no swap back). Returns the
    build rolled back to, or None when it stopped."""
    state = state or py.state_root()
    cur = py.control_pin_record(state, with_move=True)
    if not cur or (expected and cur != expected):
        return None
    filer = file_task or (lambda t: _file_task(root, t))
    prev = cur["previous"]
    merges = ""
    if prev:
        log = _git(root, "log", "--format=%H %s", f"{prev}..{cur['sha']}")
        merges = "; ".join(f"{ln[:12]} {rest}" for ln, _, rest in (x.partition(" ") for x in log.stdout.splitlines()))
    if not prev or _breached(state) == prev:
        filer(f"Breach after promotion of {cur['sha'][:12]}: no rollback (a second breach of the rolled-back build, or no "
             f"previous build). Merges between the pins: {merges or 'none'}")
        return None
    back = rollback(state, expected=cur)
    with open(os.path.join(state, "control", BREACH), "w", encoding="utf-8") as f:
        json.dump({"rolled_off": cur["sha"]}, f, sort_keys=True)
    filer(f"Breach after promotion of {cur['sha'][:12]}: rolled back to {back[:12]}. Merges between the pins: {merges}")
    return back


def _toplevel(cwd):
    r = _git(cwd, "rev-parse", "--show-toplevel")
    if r.returncode != 0:
        raise ControlError("not in a git checkout. Fix: run from the Sampo checkout")
    return r.stdout.strip()


def _main_checkout(cwd):
    """The top of cwd, refused when it is a linked (lane) worktree: its `.git` is a file, not a folder. A lane builder can
    commit anything, so the pin moves only from the main checkout."""
    root = _toplevel(cwd)
    if os.path.isfile(os.path.join(root, ".git")):
        raise ControlError(f"{root} is a lane worktree; the pin moves only from the main checkout. "
                           "Fix: run sampo control promote|rollback from the main checkout")
    return root


def _install_root():
    """The top of the checkout this module was loaded from: the Sampo install's own repo, whatever the cwd is."""
    return _toplevel(os.path.dirname(os.path.abspath(__file__)))


def _trunk_from_cwd(cwd):
    """The trunk checkout the pin moves from: cwd's main checkout, and it must be the Sampo install's repo. Without this,
    any other git repo whose HEAD holds a commit could pin it."""
    root = _main_checkout(cwd)
    trunk = _install_root()
    if os.path.realpath(root) != os.path.realpath(trunk):
        raise ControlError(f"{root} is not the trunk checkout {trunk}; the pin moves only from the trunk checkout. "
                           f"Fix: run sampo control promote|rollback from {trunk}")
    return root


def cmd_control(args):
    """The `sampo control` parser entry (cli.build_parser); bin/sampo runs this module directly before cli loads."""
    argv = [args.action] + ([args.rev] if args.rev else []) + (["--reviewed"] if getattr(args, "reviewed", False) else [])
    return main(argv)


_ANCESTOR_DEPTH = 64


def _read_proc(pid):
    """(env var names, parent pid) of one process, from procfs. Raises OSError or ValueError when unreadable."""
    with open(f"/proc/{pid}/environ", "rb") as f:
        names = {kv.split(b"=", 1)[0].decode("utf-8", "replace") for kv in f.read().split(b"\0") if kv}
    with open(f"/proc/{pid}/status", encoding="utf-8") as f:
        ppid = next((int(ln.split()[1]) for ln in f if ln.startswith("PPid:")), None)
    if ppid is None:
        raise ValueError(f"no PPid in /proc/{pid}/status")
    return names, ppid


def _agent_marked(names):
    """The name of the env marker that an agent session carries (T-12769: a name, never a value), or None: the shared
    registry (automations.AGENT_ENV), or any CLAUDE* name but the user's own config dir (a human who exports that is the
    operator)."""
    from sampo import automations  # local: keeps control's import light and clear of any cycle
    return next((k for k in names if k in automations.AGENT_ENV or (k.startswith("CLAUDE") and k != "CLAUDE_CONFIG_DIR")),
                None)


def _ancestor_is_worker():
    """T-11128: True when an ancestor of this process is a sampo worker or an agent session. A child can scrub its own
    environment and allocate a pty, but not its ancestors' environment, so a builder's chain still carries the marker.
    Fails closed: an unreadable ancestor (another user's process), a parent outside this pid namespace (getppid 0), a
    chain deeper than the walk, a process whose parent is init itself (a detached orphan: an interactive chain always
    passes a terminal, a shell or a session manager first), and Linux with no visible /proc all count as one. macOS and
    BSD never mount procfs, so there the walk reads as no ancestor and the environment check still applies.
    Not a seal: a same-uid process that keeps a clean intermediate alive while detaching, or writes the state folder,
    passes it; the residual is T-12767. bus._chain is the sibling liveness walk (fails open); sharing one helper is
    filed as T-12768 — the policies differ on purpose: a bus that refused an unreadable pid would break the bus, a gate
    that reads a forger's chain must not.
    ponytail: the walk still ends at init through living ancestors, which a plain terminal's chain also reaches, so
    reaching init that way cannot refuse.
    T-12769: returns None when the chain is clean, else the reason (a marker's name and pid, or the step that could not be
    read): 'no visible /proc', 'pid N unreadable', 'detached from init', 'chain cut or too deep'."""
    if not os.path.isdir("/proc/self"):
        # Linux without procfs is abnormal (hidden or unmounted in this namespace): the chain cannot be read, so it
        # counts as one. A macOS/BSD terminal has no procfs to walk and is not refused for that.
        return "no visible /proc" if sys.platform == "linux" else None
    pid = os.getppid()
    if pid == 1:
        return "detached from init"  # a direct child of init is an orphan (double fork, or setsid after its parent died)
    for _ in range(_ANCESTOR_DEPTH):
        if pid == 0:
            return "chain cut or too deep"  # the parent is above this pid namespace: the chain is cut, so it cannot be read
        if pid == 1:
            return None  # init reached through living ancestors: a plain terminal's chain ends here too
        try:
            names, parent = _read_proc(pid)
        except (OSError, ValueError):
            return f"pid {pid} unreadable"
        marker = "FOREMAN_WORKER_OF" if "FOREMAN_WORKER_OF" in names else _agent_marked(names)
        if marker:
            return f"marker {marker} in pid {pid}"
        pid = parent
    return "chain cut or too deep"


def main(argv):
    """sampo control status | promote REV [--reviewed] | rollback. Returns the exit code."""
    reviewed = "--reviewed" in argv  # T-7102: the operator's attestation that the commit was reviewed
    argv = [x for x in argv if x != "--reviewed"]
    verb = argv[0] if argv else "status"
    try:
        if verb == "status":
            state = py.state_root()
            receipt = py.control_pin_record(state, with_move=True)
            cur = receipt or read_pin(state)
            try:
                head = _git(_toplevel(os.getcwd()), "rev-parse", "HEAD").stdout.strip()
            except ControlError:
                head = "?"
            if not cur:
                print(f"control: no pin; pipeline verbs run HEAD ({head[:12]})")
            else:
                ok = "exported" if _exported(state, cur["sha"]) else "MISSING (runs HEAD until promoted again)"
                prev = cur["previous"][:12] if cur["previous"] else "none"
                # T-9869: an exported tree can already be running when a crash interrupted the ledger append.
                # Only an authorized move may complete the receipt. Status and the watchdog stay read-only.
                if not receipt or "move" in receipt:
                    try:
                        last = last_move(state)
                    except (OSError, ControlError, ValueError, RecursionError):
                        last = None
                    if not last or last[1] != receipt:
                        ok += ", ledger unconfirmed (inspect control/ledger.jsonl before another move)"
                print(f"control: pinned {cur['sha'][:12]} ({ok}); previous {prev}; HEAD {head[:12]}")
            return 0
        if verb in ("promote", "rollback"):  # T-13991: cli's own check of a lane's calls does not run here (bin/sampo starts this module)
            from sampo import core
            if why := core.builder_why():
                print(f"sampo: refused: a builder does not move the pin: {why}. Nothing was changed", file=sys.stderr)
                return 2
        if verb == "promote" and len(argv) == 2:
            if os.environ.get("FOREMAN_WORKER_OF"):
                print("sampo: refused: a worker of a sampo code run only reads state; the pin is the user's to move",
                      file=sys.stderr)
                return 2
            root = _trunk_from_cwd(os.getcwd())
            sha = resolve(root, argv[1])
            # T-7045 review: a lane builder can cd here and name its own commit; only trunk's history may be pinned
            # T-7102: an operator who reviewed an unmerged commit pins it with --reviewed. A typed flag alone is no proof (a
            # builder's Bash has no terminal), so the attestation must come from an interactive terminal.
            # T-8387 review: a builder can allocate a pty, so a terminal alone is no proof; an agent session's env
            # marker refuses too — the marker set is _agent_marked's. A deterrent, not a seal: the pin is the user's.
            agent = _agent_marked(os.environ)
            # T-11128: a child scrubs its own env and takes a pty, but not its ancestors' env: a worker or agent above refuses too
            if reviewed:
                tty = getattr(sys.stdin, "isatty", lambda: False)()
                # The walk runs whenever the child's own env is clean (the original short-circuit order): it is then
                # the only check left that can tell an operator's terminal from a builder's pty
                chain = None if agent else _ancestor_is_worker()
                if agent or chain or not tty:
                    # Round 3 review (operator): name the check that fired, and qualify the tmux claim — a tmux opened
                    # from a clean login shell is clean, and a detached or unreadable chain is not a marker
                    # T-12769: the walk's reason names the marker (its name, never its value) and the pid it sits on
                    why = (f"this shell's own environment carries the sampo worker or agent session marker {agent}" if agent
                           else f"a process above this shell is a sampo worker or agent session, or the chain above it "
                                f"cannot be attested: {chain}" if chain else
                           "standard input is not an interactive terminal")
                    raise ControlError("--reviewed is the operator's attestation: it needs an interactive terminal whose "
                                       "whole process chain, ancestors included, carries no sampo worker or agent session "
                                       f"marker (refused because: {why}). A tmux or terminal you opened from an agent or "
                                       "worker session still carries one: run it from a fresh login session (a terminal "
                                       "window or app no agent or worker started), or pin a merged commit instead "
                                       "(sampo control promote <sha>, without --reviewed)")
                # T-12767: the terminal and the chain are not enough (a same-uid process can keep a clean chain): the
                # owner's live trust grant, typed by the user with /fm-trust on, is the second half of the attestation
                from sampo import core
                if not core.trusted():
                    raise ControlError("--reviewed needs the owner's live trust grant, and there is none: type /fm-trust on "
                                       "in your own session, then promote again (sampo control promote <sha> --reviewed). "
                                       "A promote of a merged commit needs no grant: sampo control promote <merged sha>")
            if not reviewed and not (_git(root, "merge-base", "--is-ancestor", sha, "HEAD").returncode == 0):
                raise ControlError(f"{sha[:12]} is not on the trunk checkout's history; pin only a commit that is merged. "
                                   "Fix: sampo control promote <merged sha>, or sampo control promote <sha> --reviewed "
                                   "for a commit you reviewed")
            if not reviewed and (why := unproven(root, sha)):  # T-7753: --reviewed is the owner's explicit word for an urgent fix
                raise ControlError(f"{sha[:12]} is not proven: {why}; the pin stays where it was. Fix: sampo lane verify "
                                   "(a merge that waits for its run) or sampo night --only 'trunk heartbeat' (trunk's HEAD), "
                                   "then promote again")
            res = canary(root, sha)  # T-7046: the candidate's canary is green before the pin moves (canary promotes on green)
            if not res["ok"]:
                print(f"sampo: canary failed for {sha[:12]} ({res['failing']}); the pin stays where it was", file=sys.stderr)
                return 1
            print(f"control: pinned {sha[:12]}; pipeline verbs now run its code")
            return 0
        if verb == "rollback" and len(argv) == 1:
            if os.environ.get("FOREMAN_WORKER_OF"):
                print("sampo: refused: a worker of a sampo code run only reads state; the pin is the user's to move",
                      file=sys.stderr)
                return 2
            _trunk_from_cwd(os.getcwd())
            back = rollback()
            print(f"control: rolled back to {back[:12]}")
            return 0
    except ControlError as e:
        print(f"sampo: {e}", file=sys.stderr)
        return 1
    except OSError as e:  # a full disk or a read-only state folder: say so, do not traceback
        print(f"sampo: control could not write the pin: {e}", file=sys.stderr)
        return 1
    print("usage: sampo control status | promote REV | rollback", file=sys.stderr)
    return 2
