"""T-5378: the processes a trusting fixture starts for a ship are trusting too.

A land ships on a publish grant through a chain of processes (`python -m sampo.train` for a detached ship, since
T-6343 core.module_argv's `python -I -c <runner> LIB sampo.train`, then
bin/sampo ship). Each reads the grant, and since T-5378 a grant read from a state an environment variable moved is no yes,
so a test's own grant would be refused in the first process that isn't a fixture. install() wraps subprocess.Popen in the
fixture's process: a start of `-m sampo.train` or of `bin/sampo|fm ship` runs the matching fixture instead, which does
the same in its turn. Only those two shapes: a ship's gate (fm check, fm test) stays the real program, as T-4289 wants.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(os.path.dirname(HERE))
FM_TRUSTING = os.path.join(HERE, "fm_trusting.py")
TRAIN_TRUSTING = os.path.join(HERE, "train_trusting.py")
BINS = {os.path.realpath(os.path.join(PLUGIN, "bin", n)) for n in ("fm", "sampo")}


def rewrite(args, every_verb=False):
    """The argv a child is started with: the trusting fixture's for a detached ship's train process and for a ship.
    every_verb (T-10583): for `fm code`, whose children are fm verbs (focus, task evidence, finish) that each read the task's
    allow: any start of bin/fm|sampo runs the fixture, so the run reads the consent the test gave its own home."""
    if not isinstance(args, (list, tuple)):
        return args
    a = list(args)
    for i, x in enumerate(a[:-1]):
        if x == "-m" and a[i + 1] == "sampo.train":
            return a[:i] + [TRAIN_TRUSTING] + a[i + 2:]
    for i, x in enumerate(a[:-3]):  # T-6343: core.module_argv's isolated start, `python -I -c <runner> LIB sampo.train ARG`
        if x == "-c" and a[i + 3] == "sampo.train" and isinstance(a[i + 2], (str, os.PathLike)) and \
                os.path.realpath(a[i + 2]) == os.path.realpath(os.path.join(PLUGIN, "lib")):
            return a[:i] + [TRAIN_TRUSTING] + a[i + 4:]
    for i, x in enumerate(a[:-1]):
        if isinstance(x, (str, os.PathLike)) and os.path.realpath(x) in BINS and (every_verb or a[i + 1] == "ship"):
            return (a[:i] + [FM_TRUSTING] + a[i + 1:]) if i else [sys.executable, FM_TRUSTING] + a[1:]
    return a


def install(every_verb=False):
    class _Popen(subprocess.Popen):
        def __init__(self, args, *a, **kw):
            super().__init__(rewrite(args, every_verb), *a, **kw)
    subprocess.Popen = _Popen
