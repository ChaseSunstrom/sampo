"""T-7045: the control pin, `sampo control status | promote REV | rollback`.

A promoted commit is a last-known-good build: its plugin/ tree is exported (git archive, no worktree registry) to
state/control/<sha>/, and the pin file names it. The pipeline verbs (py.CONTROL_VERBS) then run that tree's bin, so a bad
merge to trunk cannot break the machine that would land its fix; editing verbs keep running HEAD. Promote and rollback
move the pin atomically (a temp file, then os.replace) and append one row per move to state/control/ledger.jsonl.
Run from the live checkout (it is not a pipeline verb, so it never runs the pinned code)."""
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time

from sampo import py


class ControlError(Exception):
    """A refusal the operator can act on: the message says what to run instead."""


def _git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, check=False)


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
    return py._trusted_file(os.path.join(_tree_dir(state, sha), "plugin", "bin", "sampo"))


def export(root, sha, state):
    """plugin/ at sha, extracted to state/control/<sha>/ (once: an existing export is reused). Atomic: a temp folder,
    then one rename."""
    dest = _tree_dir(state, sha)
    if _exported(state, sha):
        return dest
    r = subprocess.run(["git", "-C", root, "archive", "--format=tar", sha, "plugin"], capture_output=True, check=False)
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
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644), "w", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _move(state, rec, action):
    """Move the pin to rec, then append its ledger row. A failed row is said plainly: the pin has already moved."""
    _write_pin(state, rec)
    try:
        _ledger(state, action, rec["sha"], rec["previous"])
    except OSError as e:
        raise ControlError(f"the pin moved to {rec['sha'][:12]} but its ledger row was not written: {e}")


def _ledger(state, action, sha, previous):
    row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "action": action, "sha": sha, "previous": previous}
    with open(os.path.join(state, "control", "ledger.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")


def promote(root, rev, state=None):
    """Pin REV (a commit of root): export it, then move the pin; the old pin becomes `previous`. Returns the sha.
    Promoting the pinned commit again is a no-op (no row)."""
    state = state or py.state_root()
    sha = resolve(root, rev)
    cur = read_pin(state)
    export(root, sha, state)  # idempotent; also repairs a pinned build whose exported tree went missing
    if cur and cur["sha"] == sha:
        return sha
    _move(state, {"sha": sha, "previous": cur["sha"] if cur else None}, "promote")
    return sha


def rollback(state=None):
    """Pin the previous build again; the one rolled off becomes `previous`, so a second rollback goes forward."""
    state = state or py.state_root()
    cur = read_pin(state)
    if not cur or not cur["previous"]:
        raise ControlError("nothing to roll back to: the pin has no previous build. Fix: sampo control promote <sha>")
    back = cur["previous"]
    if not _exported(state, back):
        raise ControlError(f"the previous build {back} is no longer exported here. Fix: sampo control promote {back}")
    _move(state, {"sha": back, "previous": cur["sha"]}, "rollback")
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
    argv = [args.action] + ([args.rev] if args.rev else [])
    return main(argv)


def main(argv):
    """sampo control status | promote REV | rollback. Returns the exit code."""
    verb = argv[0] if argv else "status"
    try:
        if verb == "status":
            state = py.state_root()
            cur = read_pin(state)
            try:
                head = _git(_toplevel(os.getcwd()), "rev-parse", "HEAD").stdout.strip()
            except ControlError:
                head = "?"
            if not cur:
                print(f"control: no pin; pipeline verbs run HEAD ({head[:12]})")
            else:
                ok = "exported" if _exported(state, cur["sha"]) else "MISSING (runs HEAD until promoted again)"
                prev = cur["previous"][:12] if cur["previous"] else "none"
                print(f"control: pinned {cur['sha'][:12]} ({ok}); previous {prev}; HEAD {head[:12]}")
            return 0
        if verb == "promote" and len(argv) == 2:
            if os.environ.get("FOREMAN_WORKER_OF"):
                print("sampo: refused: a worker of a sampo code run only reads state; the pin is the user's to move",
                      file=sys.stderr)
                return 2
            root = _trunk_from_cwd(os.getcwd())
            sha = resolve(root, argv[1])
            # T-7045 review: a lane builder can cd here and name its own commit; only trunk's history may be pinned
            if not (_git(root, "merge-base", "--is-ancestor", sha, "HEAD").returncode == 0):
                raise ControlError(f"{sha[:12]} is not on the trunk checkout's history; pin only a commit that is merged. "
                                   "Fix: sampo control promote <merged sha>")
            sha = promote(root, sha)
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
