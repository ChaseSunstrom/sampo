"""T-9185: the places run.py uses Sampo's own modules (the redactor, the job sandbox), in a file of their own. run.py loads
this one by path from its own folder (run.py's sampo_helper), so a copy of run.py that a fixture repo runs alone names no
Sampo module, and its stored `python3 tests/run.py` is not a draft the ward refuses (T-6668). This file keeps plain imports:
it is judged beside run.py like any file of the tree. Without the lib beside the tests folder, run.py never calls it."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "lib")


def _on_path():
    if LIB not in sys.path:
        sys.path.insert(0, LIB)


def redactor():
    """Sampo's redactor (core.redact), or None where nothing is known to be safe to keep (a failure to import it too)."""
    if not os.path.isdir(os.path.join(LIB, "sampo")):
        return None
    try:
        _on_path()
        from sampo import core
        return core.redact
    except Exception:
        return None


def sandbox_status():
    """(available, why) for Sampo's job sandbox (sandbox.available), as run.py's --sandbox asks it."""
    _on_path()
    from sampo import sandbox
    return sandbox.available()


def sandboxed(argv, tmp, env, here):
    """T-3222: argv and env for a class in Sampo's job sandbox: the repo read-only, only its own temp folder writable, no
    network, credential folders empty, secret variables gone."""
    _on_path()
    from sampo import sandbox
    repo = os.path.dirname(os.path.dirname(here))  # T-3246: readable even under /tmp (sampo ship's scratch tree)
    return (sandbox.argv(argv, tmp, cwd=here, nest=True, reads=[repo]),  # nest: tests that run bwrap themselves
            sandbox.job_env(env, tmp))
