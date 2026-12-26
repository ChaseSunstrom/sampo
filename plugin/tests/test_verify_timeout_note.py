"""T-13313: a brief that names a command whose last five runs each reached 90% of its timeout gets one warning line when the
criterion is planned (cli._lint_verify, the same call that notes a slow whole-module verify). The runs are the ran_green and
ran_red rows the hooks log, which carry the elapsed seconds and the timeout (T-13313). Fewer than five timed runs, or one that
finished early, says nothing."""
import contextlib
import io
import unittest

from helpers import ForemanTestCase
from sampo import cli
from sampo import core as c

CMD = "pytest -k slow"
TAG = "timeout in each of its last five runs"


class VerifyTimeoutNote(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def runs(self, secs, timeout=120.0, kind="ran_red", key=CMD):
        for i, s in enumerate(secs):
            data = {"cmd": key, "key": c.redact_command(key), "tree": "t", "world": "w", "env": "e", "result": "r"}
            if s is not None:
                data.update(secs=s, timeout=timeout)
            c.log_event(self.p, kind, task="T-1", data=data, ts=f"2026-12-13T10:0{i}:00Z")

    def lint(self, cmd=CMD):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            cli._lint_verify(self.p, [cmd])
        return [ln for ln in buf.getvalue().splitlines() if TAG in ln]

    def test_five_runs_at_ninety_percent_of_the_timeout_give_one_warning_line(self):
        self.runs([110, 112, 115, 118, 119])
        got = self.lint()
        self.assertEqual(len(got), 1, got)
        self.assertTrue(got[0].startswith("sampo: warning: verify `pytest -k slow` took 110-119s of its 120s"), got)

    def test_the_last_five_count_across_green_and_red_runs(self):
        self.runs([109, 116], kind="ran_red")
        self.runs([113, 118, 119], kind="ran_green")
        self.assertEqual(len(self.lint()), 1)

    def test_one_run_that_finished_early_gives_no_warning(self):
        self.runs([110, 112, 50, 118, 119])
        self.assertEqual(self.lint(), [])

    def test_fewer_than_five_timed_runs_gives_no_warning(self):
        self.runs([119, 119, 119, 119])
        self.assertEqual(self.lint(), [])

    def test_runs_without_their_seconds_are_not_read_as_slow(self):
        self.runs([None, None, None, None, None])
        self.assertEqual(self.lint(), [])

    def test_a_run_of_another_command_is_not_counted(self):
        self.runs([119, 119, 119, 119, 119], key="pytest -k other")
        self.assertEqual(self.lint(), [])


if __name__ == "__main__":
    unittest.main()
