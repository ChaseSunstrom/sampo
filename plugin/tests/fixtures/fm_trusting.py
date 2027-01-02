"""T-2282: bin/fm as a test runs it: the state folder counts as the user's own for prove's trust file.

A test's home is never the user's (its FOREMAN_HOME is a scratch folder), and since T-2282 no tree is trusted under such a
home, so a test of what a trusted tree does would find every run refused. This script makes the one change that test
needs, in the process (never in an environment variable, which a session could set) and then runs bin/fm as it is.
helpers.fm runs it by default; fm(..., real_state=True) runs bin/fm itself, for the tests of the refusal.
T-10002: the marker harness_guard reads beside the home binds it to the harness process that wrote it (a pid still
living with its /proc start time, and the marker file itself held open by that pid), so a marker forged by a
same-uid file -- even one naming a live pid -- refuses too, not only an absent one.
"""
import os
import runpy
import sys

PLUGIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FM = os.path.join(PLUGIN, "bin", "fm")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness_guard  # noqa: E402

harness_guard.check(PLUGIN)  # T-5378: first: this script runs only against a home the test harness made and marked
sys.path.insert(0, os.path.join(PLUGIN, "lib"))
from sampo import core, prove  # noqa: E402

prove._state_is_real = lambda: True
core.consent_overridden = lambda: False  # T-5378: nor does any consent reader fail closed for a test's own home
core.real_state_dirs = lambda: []  # T-11019: nor does a restriction (a machine-wide or project PANIC, a veto) read the user's real state
core.runner_above = lambda: ""  # T-14024: a suite a worker runs has that worker above it; the test's operator has none
import trusting_children  # noqa: E402

# a land's ship (and its detached train process) is trusting too: it reads the test's grant; so is each fm verb an
# `fm code` run starts (T-10583): the task's allow it reads is the one the test recorded, handed to the child explicitly
# T-10999: after the harness check above, this run and each fm child it starts sign and check steers with the test's own
# key (FORKCLI_KEYFILE), as a forked worker does (forkcli._worker); the key is read here only, never by lib/ (T-3192)
key = os.environ.get("FORKCLI_KEYFILE")
if key:
    from sampo import selfgate  # noqa: E402
    selfgate._keyfile = lambda path=key: path
trusting_children.install(every_verb=sys.argv[1:2] == ["code"], key_shim=os.environ.get("FORKCLI_KEYSHIM") if key else None)
sys.argv[0] = FM
runpy.run_path(FM, run_name="__main__")
