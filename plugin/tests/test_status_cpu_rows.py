"""One in ten UI calls is sampled without changing the visible line."""
import contextlib
import io
import json
import os
import runpy
import sys
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, proccpu


class StatusCpu(ForemanTestCase):
    def draw(self, name, roll):
        data = json.dumps({"cwd": self.repo, "tasks": [{"id": "a", "label": "hello"}]})
        output = io.StringIO()
        with mock.patch.dict(os.environ, FOREMAN_STATE=self.tmp, FOREMAN_HOME=self.home), \
             mock.patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO(data.encode()))), \
             mock.patch.object(sys, "path", list(sys.path)), \
             mock.patch.object(os, "urandom", side_effect=lambda n: roll.to_bytes(n, "little")), \
             contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as done:
            runpy.run_path(os.path.join(c.PLUGIN_ROOT, "hooks", name), run_name="__main__")
        self.assertEqual(done.exception.code, 0)
        self.assertTrue(output.getvalue().strip())

    def test_ten_calls_of_each(self):
        for name in ("statusline", "subagent-statusline"):
            for roll in range(10):
                self.draw(name, roll)
        rows = list(proccpu.rows(self.tmp))
        self.assertEqual([(r["kind"], r["line"], r["n"]) for r in rows],
                         [("line_cpu", "statusline", 10), ("line_cpu", "subagent-statusline", 10)])
        self.assertTrue(all(r["cpu"] > 0 for r in rows))

    def test_broken_sampler_does_not_affect_output_or_exit(self):
        with mock.patch.object(proccpu, "append", side_effect=OSError) as write:
            for line in ("statusline", "subagent-statusline"):
                self.draw(line, 0)
            self.assertEqual(write.call_count, 2)
