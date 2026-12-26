"""T-5097 (child c4 of T-4309, Tests cost what changed): the train's gate on the merged tree is stamped with a run id, and a
red gate row carries `firsts`: the failing tests and their first exception lines from that run's own record (run.py --last,
T-4268), so the left-out, bisection and flaky notes name each failing test with its first exception line without a run to
learn them. _blame reads the row's firsts too, ahead of the output's text: a cut or piped output still pins the lane."""
# map-links: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
import os
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the path)
from sampo import train
from test_lane_train import TrainCase
from test_train_first_failure import FAKE_RUN, RUN

GATE_TEST = ("import os, unittest\n\n\nclass Gate(unittest.TestCase):\n    def test_it(self):\n"
             "        self.assertFalse(os.path.exists('POISON'), 'POISON is there')\n")
FIRSTS = {"test_gate.Gate": [("test_it", "AssertionError: True is not false : POISON is there")]}


class FirstsText(unittest.TestCase):
    def test_a_trimmed_traceback_is_no_blame_but_may_be_literal_assertion_text(self):
        frame = 'File "calc.py", line 12, in check'
        # The first frame can lose indentation in a clipped log. Its presence alone cannot blame a lane.
        self.assertEqual(train._blame(frame, [], ["T-1"], lambda i: {"calc.py"}, lambda i: ()), {})
        self.assertIn("T-1", train._blame(frame + "\nAssertionError: bad calc.py", [], ["T-1"],
                                         lambda i: {"calc.py"}, lambda i: ()))
        # Exact failure matching only removes actual indented traceback locations.
        self.assertEqual(train._sig_line("  " + frame + "\nAssertionError: bad"), "AssertionError: bad")
        self.assertNotEqual(train._sig_line(frame), train._sig_line(frame.replace("12", "13")))

    def test_a_names_first_exception_lines_one_per_line(self):
        self.assertEqual(train._first_text(FIRSTS, "test_gate.Gate"), "AssertionError: True is not false : POISON is there\n")
        self.assertEqual(train._first_text(FIRSTS, "test_gate.Gate.test_it"), "AssertionError: True is not false : POISON is there\n")

    def test_no_firsts_or_another_name_gives_nothing(self):
        self.assertEqual(train._first_text(None, "test_gate.Gate"), "")
        self.assertEqual(train._first_text(FIRSTS, "test_other.Other"), "")
        self.assertEqual(train._first_text(FIRSTS, ""), "")

    def test_blame_pins_a_lane_from_the_record_when_the_output_was_cut(self):
        firsts = {"test_gate.Gate": [("test_it", "FileNotFoundError: no such file 'plugin/lib/x.py'")]}
        diff = lambda i: {"T-1": ["plugin/lib/x.py"], "T-2": ["docs/y.md"]}[i]  # noqa: E731
        blamed = train._blame("", ["test_gate.Gate"], ["T-1", "T-2"], diff, lambda i: (), firsts=firsts)
        self.assertEqual([(i, k) for i, (_, k) in blamed.items()], [("T-1", "test_gate.Gate")])
        self.assertIn("plugin/lib/x.py", blamed["T-1"][0])
        self.assertEqual(train._blame("", ["test_gate.Gate"], ["T-1", "T-2"], diff, lambda i: ()), {}, "no record, no text: nobody")

    def test_the_why_reads_a_rows_firsts_before_its_output(self):
        why = train._why_red({"cmd": "gate", "affected": [], "failing": ["test_gate.Gate"], "firsts": FIRSTS, "tail": []})
        self.assertIn("failing test_gate.Gate (test_it: AssertionError: True is not false : POISON is there)", why)


class GateRow(TrainCase):
    """A fixture train whose gate is a run.py stand-in: a lane's file turns the merged tree red."""

    def setUp(self):
        super().setUp()
        self.rec = os.path.join(self.tmp, "records")
        os.makedirs(self.rec)
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write(FAKE_RUN.format(rec=self.rec))
        with open(os.path.join(self.repo, "test_gate.py"), "w") as f:
            f.write(GATE_TEST)
        self.git("add", "-A")
        self.git("commit", "-qm", "a runner and a gate test")
        self.fm("check", "add", RUN)

    def test_a_red_gate_names_its_failing_test_and_exception_from_its_own_record(self):
        bad = self.lane(1, "POISON")
        r = self.train(bad, check=False)
        out = r.stdout + r.stderr
        self.assertIn("test_gate.Gate (test_it: AssertionError: True is not false : POISON is there", out)
        self.assertTrue(os.listdir(self.rec), "the gate run left a record under its own run id")

    def test_no_record_the_reason_reads_as_before(self):
        bad = self.lane(1, "POISON")
        r = self.train(bad, check=False, env={"NO_RECORD": "1"})
        out = r.stdout + r.stderr
        self.assertIn("test_gate.Gate", out)
        self.assertNotIn("test_gate.Gate (test_it:", out)


if __name__ == "__main__":
    unittest.main()
