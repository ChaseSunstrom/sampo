"""Run the deadline fixture against the real CLI, charging two seconds per file read."""
import os
import runpy
import sys
import time
from unittest import mock

import harness_guard

PLUGIN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
harness_guard.check(PLUGIN)
sys.path.insert(0, os.path.join(PLUGIN, "lib"))
from sampo import smith  # noqa: E402

# Only the code loop sees the test clock. Sockets, child waits and the
# outer hang guard all keep real time, even on a very busy runner.
clock = mock.Mock(wraps=time)
clock.monotonic.return_value = time.monotonic()
read = smith.Run.read


def timed_read(self, *args, **kwargs):
    result = read(self, *args, **kwargs)
    clock.monotonic.return_value += 2
    return result


with mock.patch.object(smith, "time", clock), mock.patch.object(smith.Run, "read", timed_read):
    runpy.run_path(os.path.join(PLUGIN, "bin", "fm"), run_name="__main__")
