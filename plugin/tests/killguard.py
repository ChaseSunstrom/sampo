"""T-5900: the test runner's refusal to signal a pid that is not a real process of its own.

On 2026-11-22 a test stubbed subprocess.Popen with a MagicMock; its pid converts to 1, and os.killpg(1, SIGKILL) is
kill(-1, SIGKILL): every process of the user died, three times. `install()` swaps os.kill and os.killpg for wrappers that
raise KillRefused for a pid that is not a plain int (a Mock, None, True, '7') whatever the signal, and for a pid <= 1 with
a nonzero signal (0 and 1 are 'every process' or 'our own group'; -1 is every process). Signal 0 (an existence check) with
an int pid passes. A test that patches os.kill itself replaces the wrapper for its with-block and is unaffected.

Installed by run.py's BOOT (every class, helpers-based or plain unittest) and by helpers.py (a plain `python -m unittest`).
Stdlib only, idempotent, and a failure to install is not swallowed: BOOT imports this before the class runs.

T-15762: install() also guards deletes where no write fence holds the run (no bubblewrap, no fence on PATH: a person's
terminal, CI). shutil.rmtree, os.remove, os.unlink and os.rmdir refuse a path (PermissionError) unless the run made it,
or it is in a cache folder or a __pycache__. "The run made it" is read from what the temp, runtime, home and repo folders
held at the start: an entry that was there then, and everything under it, stays; a newer one may go."""
import os
import sys


class KillRefused(AssertionError):
    """A test reached os.kill/os.killpg with a pid that could signal every process or none that exists."""


def refusal(pid, sig):
    """Why (pid, sig) must not be sent, or '' when it may be."""
    if type(pid) is not int:
        return f"pid {pid!r} is a {type(pid).__name__}, not a plain int (a stubbed Popen's pid converts to 1)"
    try:
        nonzero = int(sig) != 0
    except (TypeError, ValueError):
        return f"signal {sig!r} is not a number"
    if pid <= 1 and nonzero:
        return f"pid {pid} with signal {int(sig)} reaches every process or our own group"
    return ""


def _guard(real, name):
    def guarded(pid, sig, *rest, **kw):
        why = refusal(pid, sig)
        if why:
            msg = f"killguard: os.{name} refused: {why}"
            try:
                sys.stderr.write(msg + "\n")
            except (OSError, ValueError):
                pass
            raise KillRefused(msg)
        return real(pid, sig, *rest, **kw)
    guarded.__name__ = getattr(real, "__name__", name)
    guarded.__wrapped__ = real
    guarded.killguard = True
    return guarded


def install():
    """Replace os.kill and os.killpg with the refusing wrappers, once per process, and guard deletes."""
    for name in ("kill", "killpg"):
        fn = getattr(os, name, None)
        if fn is not None and not getattr(fn, "killguard", False):
            setattr(os, name, _guard(fn, name))
    install_deletes()


def _deletable():
    """path -> may this run delete it, from what the folders hold now (module doc)."""
    import tempfile
    import time
    began = time.time() - 0.01  # a file system's clock ticks behind this one
    here = os.path.dirname(os.path.abspath(__file__))  # plugin/tests; the repo is two up
    repo = os.path.realpath(os.path.dirname(os.path.dirname(here))) + os.sep
    home = os.path.expanduser("~")
    roots = ("/tmp", "/var/tmp", "/dev/shm", f"/run/user/{os.getuid()}", tempfile.gettempdir(), os.environ.get("TMPDIR"),
             os.environ.get("XDG_RUNTIME_DIR"), home, here, os.path.dirname(here), os.path.dirname(os.path.dirname(here)))
    held = {}
    for root in filter(None, roots):
        try:
            held[os.path.realpath(root)] = set(os.listdir(root))
        except OSError:
            pass  # no such folder here: nothing of it to delete either
    cache = os.path.realpath(os.environ.get("XDG_CACHE_HOME") or os.path.join(home, ".cache")) + os.sep
    deepest = sorted(held, key=len, reverse=True)

    def allowed(path):
        p = os.fsdecode(path)  # read as the kernel does, never as text (abspath): LINK/ and LINK/.. start at the folder LINK leads to
        last = os.path.basename(p)
        # a link is judged where it is
        p = os.path.realpath(p) if os.path.normpath(last or os.curdir) in (os.curdir, os.pardir) else os.path.join(os.path.realpath(os.path.dirname(p) or "."), last)
        if p.startswith(cache) or "__pycache__" in p.split(os.sep):
            return True
        if p.startswith(repo) and not p.startswith(repo + "state" + os.sep) and (os.path.islink(p) or not os.path.isdir(p)) and os.lstat(p).st_ctime >= began:  # written by the run
            return True
        root = next((r for r in deepest if p.startswith(r + os.sep)), None)
        return root is not None and p[len(root) + 1:].split(os.sep)[0] not in held[root]

    return allowed


_RUN = {}  # the process that runs the tests ("pid") and what it may delete ("allowed"); install_deletes sets both


def _guard_delete(real, tree=False):
    def guarded(path, *rest, **kw):
        # with dir_fd the name is relative to an open folder: rmtree's own walk, whose top was judged. Another process, a fork of
        # the one that runs the tests, is the code under test (run.py's fork server answers CLI calls so)
        if os.getpid() == _RUN["pid"] and kw.get("dir_fd") is None and os.path.lexists(path) and not _RUN["allowed"](path):
            msg = f"killguard: delete refused: {os.fsdecode(path)} was there before this run (module doc)"
            try:
                sys.stderr.write(msg + "\n")
            except (OSError, ValueError):
                pass
            if tree and (rest[0] if rest else kw.get("ignore_errors")):
                return None
            raise PermissionError(msg)
        return real(path, *rest, **kw)
    guarded.__dict__.update(getattr(real, "__dict__", {}))  # rmtree.avoids_symlink_attacks
    guarded.__name__ = real.__name__
    guarded.__wrapped__ = real
    guarded.killguard = True
    return guarded


def install_deletes():
    """Guard the four deletes, once per process, unless the write fence holds this run (SAMPO_TEST_FENCED) or a parent test
    process guards it already (SAMPO_TEST_GUARD: a child would take its parent's fixtures for older files). Not in run.py
    itself, which imports the test modules to list them and tidies what earlier runs left. A class that a warm worker forks
    installs again: from then on that fork is the run."""
    if getattr(os.remove, "killguard", False):
        if _RUN.get("pid") != os.getpid():
            _RUN.update(pid=os.getpid(), allowed=_deletable())
        return
    # either prefix: sampo.core renames an inherited SAMPO_ name to FOREMAN_ when it is imported
    told = any(os.environ.get(f"{p}_TEST_{n}") for p in ("SAMPO", "FOREMAN") for n in ("FENCED", "GUARD"))
    if told or not hasattr(os, "getuid") or os.path.basename(sys.argv[0] if sys.argv else "") == "run.py":
        return
    import shutil  # before os changes: shutil picks its safe walk by what os offers at import
    _RUN.update(pid=os.getpid(), allowed=_deletable())
    shutil.rmtree = _guard_delete(shutil.rmtree, tree=True)
    for name in ("remove", "unlink", "rmdir"):
        real = getattr(os, name)
        setattr(os, name, _guard_delete(real))
        if real in os.supports_dir_fd:
            os.supports_dir_fd.add(getattr(os, name))
    os.environ["SAMPO_TEST_GUARD"] = "1"
