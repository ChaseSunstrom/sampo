"""T-5092 (child c1 of T-4309, Tests cost what changed): one reader for a run's first failures. core.first_failures reads
the failing tests and their first exception lines from the record a run stamped with its run id, falls back to the FAIL:
and ERROR: blocks of the run's output when there is no record, and is the one reader the ship refusal (release._red_tests)
and the train's probe notes (train._first_failures) read through."""
# map-links: plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)
from sampo import core as c
from sampo import release, train

BLOCKS = ("FAIL: test_it (m.C.test_it)\n----------\nTraceback (most recent call last):\n  File \"x\", line 1\n"
          "AssertionError: 7 != 8\n\nERROR: test_boom (m.D.test_boom)\n----------\nValueError: bad value\n\n"
          "Ran 2 tests in 1.0s\n\nFAILED (2 classes)\n")
REC = {"ok": False, "failed": [{"class": "m.C", "test": "test_it", "first": "AssertionError: from the record"},
                               {"class": "m.E", "test": "", "first": "ImportError: class failed whole"}]}


class FirstFailures(unittest.TestCase):
    def test_the_record_stamped_with_the_run_id_wins_over_the_output(self):
        with mock.patch.object(c, "run_record", return_value=REC) as rr:
            got = c.first_failures("/wt", "python3 plugin/tests/run.py", "r1", BLOCKS)
        rr.assert_called_once_with("/wt", "python3 plugin/tests/run.py", "r1")
        self.assertEqual(got, [("m.C", "test_it", "AssertionError: from the record"), ("m.E", "", "ImportError: class failed whole")])

    def test_no_record_falls_back_to_the_output_blocks_with_their_exception_lines(self):
        with mock.patch.object(c, "run_record", return_value=None):
            got = c.first_failures("/wt", "python3 plugin/tests/run.py", "r1", BLOCKS)
        self.assertEqual(got, [("m.C", "test_it", "AssertionError: 7 != 8"), ("m.D", "test_boom", "ValueError: bad value")])

    def test_malformed_records_cannot_inject_a_name_or_hide_the_console_failure(self):
        for bad in (1, [{"class": "m.C\ninjected"}], [{"class": "m.C", "test": []}], [{"class": "m.C", "first": {}}]):
            with self.subTest(bad=bad), mock.patch.object(c, "run_record", return_value={"ok": False, "failed": bad}):
                got = c.first_failures("/wt", "cmd", "r1", BLOCKS)
                self.assertEqual([k for k, _, _ in got], ["m.C", "m.D"])

    def test_no_run_id_reads_no_record_at_all(self):
        with mock.patch.object(c, "run_record", side_effect=AssertionError("no id, no record")):
            got = c.first_failures(None, "cmd", None, BLOCKS)
        self.assertEqual([(k, t) for k, t, _ in got], [("m.C", "test_it"), ("m.D", "test_boom")])

    def test_a_record_that_cannot_be_read_leaves_the_output(self):
        with mock.patch.object(c, "run_record", side_effect=OSError("gone")):
            got = c.first_failures("/wt", "cmd", "r1", BLOCKS)
        self.assertEqual([k for k, _, _ in got], ["m.C", "m.D"])

    def test_a_green_record_names_nothing_from_the_record_and_the_output_is_read(self):
        with mock.patch.object(c, "run_record", return_value={"ok": True, "failed": []}):
            self.assertEqual(c.first_failures("/wt", "cmd", "r1", ""), [])

    def test_a_subtest_failing_twice_under_one_test_counts_once_with_its_first_exception(self):
        out = "".join(f"FAIL: test_it (m.C.test_it) (i={i})\n----------\nAssertionError: bad {i}\n\n" for i in (1, 2))
        got = c.first_failures(None, "cmd", None, out + "Ran 1 test in 1.0s\n")
        self.assertEqual(got, [("m.C", "test_it", "AssertionError: bad 1")])
        rec = {"ok": False, "failed": [{"class": "m.C", "test": "test_it", "first": f"AssertionError: bad {i}"} for i in (1, 2)]}
        with mock.patch.object(c, "run_record", return_value=rec):
            self.assertEqual(c.first_failures("/wt", "cmd", "r1"), got)

    def test_nothing_to_read_gives_an_empty_list(self):
        self.assertEqual(c.first_failures(None, "cmd", None, ""), [])
        self.assertEqual(c.first_failures(None, "cmd", None, None), [])


class OneReader(unittest.TestCase):
    """The ship refusal and the train's probe notes go through core.first_failures, not a reader of their own."""

    def test_the_ship_refusal_reads_through_it(self):
        with mock.patch.object(c, "first_failures", return_value=[("m.C", "t", "E: x")]) as ff:
            self.assertEqual(release._red_tests("/wt", "tail", "cmd", "r1"), [("m.C", "t", "E: x")])
        ff.assert_called_once_with("/wt", "cmd", "r1", "tail")

    def test_the_train_probe_reads_through_it_and_keeps_only_tests_with_an_exception_line(self):
        rows = [("m.C", "t1", "E: one"), ("m.C", "t2", ""), ("m.D", "", "E: whole")]
        with mock.patch.object(c, "first_failures", return_value=rows) as ff:
            got = train._first_failures("/wt", "cmd", "r1")
        ff.assert_called_once_with("/wt", "cmd", "r1")
        self.assertEqual(got, {"m.C": [("t1", "E: one")], "m.D": [("", "E: whole")]})

    def test_long_train_exception_signals_the_cut_after_flattening(self):
        rows = [("m.C", "t", "AssertionError: " + "x\n" * 200)]
        with mock.patch.object(c, "first_failures", return_value=rows):
            line = train._first_failures("/wt", "cmd", "r")["m.C"][0][1]
        self.assertEqual(len(line), 160)
        self.assertTrue(line.endswith("…"))
        self.assertNotIn("\n", line)

    def test_the_train_probe_with_no_run_id_names_nothing(self):
        self.assertEqual(train._first_failures("/wt", "cmd", None), {})


if __name__ == "__main__":
    unittest.main()
