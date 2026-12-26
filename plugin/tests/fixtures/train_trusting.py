"""T-5378: `python -m sampo.train ARG` (a land's detached ship) as a test runs it: the same consent patch as fm_trusting.py.

Started only through trusting_children.rewrite from a fixture, and it refuses to run unless the test harness marked the
home it runs against (harness_guard). T-10002: the marker binds the home to the harness process that wrote it (a pid
still living with its /proc start time, and the marker file itself held open by that pid), so a marker forged by
a same-uid file -- even one naming a live pid -- refuses too, not only an absent one -- and a ship's chain of
fixtures only runs while the test that started it lives, as it should.
"""
import os
import runpy
import sys

PLUGIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness_guard  # noqa: E402
import trusting_children  # noqa: E402

harness_guard.check(PLUGIN)
sys.path.insert(0, os.path.join(PLUGIN, "lib"))
from sampo import core, prove  # noqa: E402

prove._state_is_real = lambda: True
core.consent_overridden = lambda: False
trusting_children.install()
sys.argv[0] = os.path.join(PLUGIN, "lib", "sampo", "train.py")
runpy.run_module("sampo.train", run_name="__main__", alter_sys=True)
