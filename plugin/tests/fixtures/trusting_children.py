"""T-5378: the processes a trusting fixture starts for a ship are trusting too.

A land ships on a publish grant through a chain of processes (`python -m sampo.train` for a detached ship, since
T-6343 core.module_argv's `python -I -c <runner> LIB sampo.train`, then
bin/sampo ship). Each reads the grant, and since T-5378 a grant read from a state an environment variable moved is no yes,
so a test's own grant would be refused in the first process that isn't a fixture. install() wraps subprocess.Popen in the
fixture's process: a start of `-m sampo.train` or of `bin/sampo|fm ship` runs the matching fixture instead, which does
the same in its turn. Only those two shapes: a ship's gate (fm check, fm test) stays the real program, as T-4289 wants.
T-11019: exec (os.execv, os.execvpe) of those shapes is wrapped too (serve's re-exec), and `bin/sampo lane pilot` (the
pilot a sweep starts) runs its fixture from pilot_popen(): each fixture home-isolates the same way (real_state_dirs gives
[] there), so no real machine-wide or project pause reaches a child a test starts.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(os.path.dirname(HERE))
FM_TRUSTING = os.path.join(HERE, "fm_trusting.py")
TRAIN_TRUSTING = os.path.join(HERE, "train_trusting.py")
BINS = {os.path.realpath(os.path.join(PLUGIN, "bin", n)) for n in ("fm", "sampo")}


def _is_pilot(a, i):
    """T-11019: lanepilot._spawn_child's start of a sweep's pilot, `bin/sampo lane pilot ID --json`, at a[i]: a pilot is
    trusting as a ship's child is, so the consent and the pause the test gave its own home are the ones it reads."""
    return a[i + 1:i + 3] == ["lane", "pilot"]


def rewrite(args, every_verb=False, pilot_only=False):
    """The argv a child is started with: the trusting fixture's for a detached ship's train process and for a ship.
    every_verb (T-10583): for `fm code`, whose children are fm verbs (focus, task evidence, finish) that each read the task's
    allow: any start of bin/fm|sampo runs the fixture, so the run reads the consent the test gave its own home.
    pilot_only (T-11019): only a sweep's pilot is rewritten, for the test process itself, which starts nothing else trusting."""
    if not isinstance(args, (list, tuple)):
        return args
    a = list(args)
    if not pilot_only:
        for i, x in enumerate(a[:-1]):
            if x == "-m" and a[i + 1] == "sampo.train":
                return a[:i] + [TRAIN_TRUSTING] + a[i + 2:]
        for i, x in enumerate(a[:-3]):  # T-6343: core.module_argv's isolated start, `python -I -c <runner> LIB sampo.train ARG`
            if x == "-c" and a[i + 3] == "sampo.train" and isinstance(a[i + 2], (str, os.PathLike)) and \
                    os.path.realpath(a[i + 2]) == os.path.realpath(os.path.join(PLUGIN, "lib")):
                return a[:i] + [TRAIN_TRUSTING] + a[i + 4:]
    for i, x in enumerate(a[:-1]):  # T-11021: a bare name (git) is found on PATH, never in the cwd: no realpath (it reads the cwd)
        if not (isinstance(x, (str, os.PathLike)) and os.sep in str(x) and os.path.realpath(x) in BINS):
            continue
        if pilot_only:
            hit = _is_pilot(a, i)
        else:
            hit = every_verb or a[i + 1] == "ship" or _is_pilot(a, i) or a[i + 1:i + 4] == ["exam", "steer", "expand"] or (
                a[i + 1:i + 3] == ["big", "join"])  # T-12465: the prompt hook's reading of a steer; TREE 2.3: the runner's join reads the autonomy
        if hit:
            return (a[:i] + [FM_TRUSTING] + a[i + 1:]) if i else [sys.executable, FM_TRUSTING] + a[1:]
    return a


def _exec_args(args):
    """T-11019: the argv of a re-exec (fm run's systemd-inhibit hand-off, serve's exec of itself): an exec replaces the
    fixture's process, so the fm it names is the trusting fixture again, whatever verb it runs."""
    return rewrite(args, every_verb=True) if isinstance(args, (list, tuple)) else args


def pilot_popen():
    """T-11019: the Popen class a test process uses while it runs: a sweep's pilot (lanepilot._spawn_child, a bare Popen
    of bin/sampo) is started as the trusting fixture, so it reads the test's home as the user's own. Nothing else changes."""
    base = subprocess.Popen

    class _Popen(base):
        def __init__(self, args, *a, **kw):
            super().__init__(rewrite(args, pilot_only=True), *a, **kw)
    return _Popen


def _is_fm(args):
    """T-10999: a start of bin/fm or bin/sampo, by any interpreter (the night job's `python bin/fm genesis steer`)."""
    return isinstance(args, (list, tuple)) and any(
        isinstance(x, (str, os.PathLike)) and os.sep in str(x) and os.path.realpath(x) in BINS for x in args)  # T-11021: as rewrite()


def install(every_verb=False, key_shim=None):
    """key_shim (T-10999): the folder of the sitecustomize that gives a process the test's MAC key (helpers' KEY_SHIM).
    setUp scrubs PYTHONPATH (the guard's rule, T-7857), so an fm child a fm call starts (night runs `fm genesis steer`
    as a real child) loads no shim and signs or checks steers with the account's key; each such start gets it back."""
    class _Popen(subprocess.Popen):
        def __init__(self, args, *a, **kw):
            if key_shim and _is_fm(args):
                env = dict(os.environ if kw.get("env") is None else kw["env"])
                have = [x for x in (env.get("PYTHONPATH") or "").split(os.pathsep) if x]
                if key_shim not in have:  # a nested fm already carries it: no second copy per level
                    env["PYTHONPATH"] = os.pathsep.join([key_shim, *have])
                kw["env"] = env
            super().__init__(rewrite(args, every_verb), *a, **kw)
    subprocess.Popen = _Popen
    # T-11019: an exec replaces this process, so no Popen wrapper sees it: fm run's re-exec under systemd-inhibit
    # (serve._inhibit) started plain bin/fm, which reads the user's real pause (the test home's consent came from the fixture)
    real_execvpe, real_execv = os.execvpe, os.execv

    def execvpe(file, args, env):
        return real_execvpe(file, _exec_args(args), env)

    def execv(path, args):
        return real_execv(path, _exec_args(args))
    os.execvpe, os.execv = execvpe, execv
