"""T-5378: hooks/hook as a test runs it: the state folder is the user's own, so no consent reader fails closed for it.

Since T-5378 a consent kept in state (trust, a standing yes, an approval, risk_off, the profile's autonomy) grants nothing
where an environment variable moved the state, and a test's home is always such a place (its FOREMAN_HOME is a scratch
folder). This script makes the one change that tests of what a consent grants need, in the process (never in an
environment variable, which a session could set) and then runs hooks/hook as it is. helpers.hook runs it.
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
sys.argv[0] = HOOK
runpy.run_path(HOOK, run_name="__main__")
