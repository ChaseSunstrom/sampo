"""T-5378: hooks/hook as a test runs it: the state folder is the user's own, so no consent reader fails closed for it.

Since T-5378 a consent kept in state (trust, a standing yes, an approval, risk_off, the profile's autonomy) grants nothing
where an environment variable moved the state, and a test's home is always such a place (its FOREMAN_HOME is a scratch
folder). This script makes the one change that tests of what a consent grants need, in the process (never in an
environment variable, which a session could set) and then runs hooks/hook as it is. helpers.hook runs it.
T-10002: the marker harness_guard reads beside the home binds it to the harness process that wrote it (a pid still
living with its /proc start time, and the marker file itself held open by that pid), so a marker forged by a
same-uid file -- even one naming a live pid -- refuses too, not only an absent one.
"""
import os
import runpy
import sys

PLUGIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOOK = os.path.join(PLUGIN, "hooks", "hook")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness_guard  # noqa: E402

harness_guard.check(PLUGIN)  # T-5378: first: this script runs only against a home the test harness made and marked
sys.path.insert(0, os.path.join(PLUGIN, "lib"))
from sampo import core  # noqa: E402

core.consent_overridden = lambda: False
core.real_state_dirs = lambda: []  # T-11019: nor does a PANIC or a veto in the user's real state gate the hook's test home


def _harness(pid):
    """Whether pid is the harness process that marked this home."""
    try:
        with open(os.path.join(os.path.dirname(os.path.realpath(os.environ["FOREMAN_HOME"])), harness_guard.MARKER),
                  encoding="utf-8") as f:
            return f" pid={int(pid)} " in f.read(4096)
    except (OSError, ValueError):
        return False


def _stand_in(pid):
    """T-14278, T-12465: whether pid stands in for a person's Claude Code here: the harness process that marked this home,
    or the python under the claude script that helpers.claude_stand_in wrote beside it. Neither runs the installed binary or has a
    terminal, which the hook now asks for. Its flags, its order in the chain and a claude above it are judged as they are."""
    folder = os.path.dirname(os.path.realpath(os.environ["FOREMAN_HOME"]))
    if _harness(pid):
        return True
    try:
        with open(f"/proc/{int(pid)}/stat", encoding="utf-8", errors="replace") as f:
            parent = int(f.read().rsplit(")", 1)[1].split()[1])  # the script's shell stays above the python it runs
        script = os.fsencode(os.path.join(folder, "stand-in", "claude"))
        for one in (int(pid), parent):
            with open(f"/proc/{one}/cmdline", "rb") as f:
                if script in [os.path.realpath(word) for word in f.read().split(b"\0")[:2]]:
                    return True
        return False
    except (OSError, ValueError):
        return False


def _person(hooks):
    """The stand-ins above are a person's Claude Code, at a person's terminal, to every question the hooks ask about one."""
    real_exe, real_terminal, real_doubt = hooks._claude_exe_ok, hooks._no_terminal, hooks._terminal_doubt
    real_nested = hooks._nested_claude
    hooks._claude_exe_ok = lambda pid: _stand_in(pid) or real_exe(pid)
    hooks._no_terminal = lambda hc: not _stand_in(hc[0]) and real_terminal(hc)
    hooks._terminal_doubt = lambda hc: "" if _stand_in(hc[0]) else real_doubt(hc)
    # a claude above the harness process is the one the suite was started from: no nest
    hooks._nested_claude = lambda hc: not _harness(hc[0]) and real_nested(hc)


class _Person:
    """Changes sampo.hooks as it is loaded: a tool call asks too (which Claude Code made an ask), and an event that never
    loads the module still doesn't."""

    def find_spec(self, name, path=None, target=None):
        if name != "sampo.hooks":
            return None
        sys.meta_path.remove(self)
        from importlib.machinery import PathFinder
        spec = PathFinder.find_spec(name, path)
        load = spec.loader.exec_module

        def run(mod):
            load(mod)
            _person(mod)
        spec.loader.exec_module = run
        return spec


if "sampo.hooks" in sys.modules:  # a fork of the warm server has it
    _person(sys.modules["sampo.hooks"])
else:
    sys.meta_path.insert(0, _Person())
if sys.argv[1:2] == ["UserPromptSubmit"]:  # the steer reading it starts reads the switch and the prompt this home holds
    import trusting_children  # noqa: E402
    trusting_children.install()
sys.argv[0] = HOOK
runpy.run_path(HOOK, run_name="__main__")
