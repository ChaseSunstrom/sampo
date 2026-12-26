"""T-7502: a ship on a red trunk learns it is still red in minutes, not in a 55-minute full suite. The classes the last red
ship named run first (or none run at all when run.py's records show them red on unchanged inputs): still red refuses
without the suite, all green goes on to the suite as before, and a green trunk ships as today. The ship_done record
keeps the uncapped class list it needs (its `red` list stays capped at 20)."""
# map-links: plugin/lib/sampo/release.py, plugin/lib/sampo/train.py
import os
import shutil
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401 — puts plugin/lib on sys.path before sampo imports
from sampo import core as c
from sampo import release, train

PRIOR = ["plugin.tests.test_a.ClassA", "plugin.tests.test_b.ClassB"]


def red_out(*classes):
    """What run.py prints for red classes: unittest's FAIL line per class, then its summary and one `failed class:` each."""
    return ("".join(f"FAIL: test_it ({k}.test_it)\nAssertionError: False is not true\n\n" for k in classes)
            + f"Ran {len(classes)} tests in 1.0s\n\nFAILED ({len(classes)} classes)\n"
            + "".join(f"  failed class: {k}\n" for k in classes))


def ship_done(exit_, classes=None):
    data = {"exit": exit_, "outcome": "exception" if exit_ else "ok", "red": []}
    if classes is not None:
        data["classes"] = classes
    return {"event": "ship_done", "data": data}


class PriorRed(unittest.TestCase):
    def setUp(self):
        self.p = mock.Mock(dir="/nonexistent")
        self.wt = tempfile.mkdtemp()  # a tree with a runner: pm_rerun_cmd names the classes to run alone
        self.addCleanup(shutil.rmtree, self.wt, True)
        os.makedirs(os.path.join(self.wt, "plugin", "tests"))
        open(os.path.join(self.wt, "plugin", "tests", "run.py"), "w").close()
        patches = {
            "tail": mock.patch.object(c, "ledger_tail"),
            "log": mock.patch.object(c, "log_event"),
            "known": mock.patch.object(train, "_known_red"),
            "run": mock.patch.object(c, "run_command"),
            "wait": mock.patch.object(c, "wait_for_load"),
        }
        self.m = {k: pt.start() for k, pt in patches.items()}
        for pt in patches.values():
            self.addCleanup(pt.stop)
        self.m["known"].return_value = {}

    def ledger(self, *events):
        self.m["tail"].return_value = list(events)

    def test_known_red_on_unchanged_inputs_refuses_with_no_run(self):
        self.ledger(ship_done(0), ship_done(1, PRIOR))
        self.m["known"].return_value = {k: 30.0 for k in PRIOR}
        why = release._red_first(self.p, self.wt, "python3 plugin/tests/run.py", {})
        self.assertIsNotNone(why)
        self.assertIn("ClassA", why)
        self.assertIn("ClassB", why)
        self.assertIn("unchanged", why)
        self.assertIn("python3 plugin/tests/run.py", why)  # the rerun command the refusal names
        self.m["run"].assert_not_called()
        kinds = [call.args[1] for call in self.m["log"].call_args_list]
        self.assertIn("ship_failfast", kinds)

    def test_moved_inputs_run_first_and_still_red_refuses_without_suite(self):
        self.ledger(ship_done(1, PRIOR))
        self.m["known"].return_value = {}  # the inputs moved: nothing is known red
        self.m["run"].return_value = (1, red_out(*PRIOR))
        why = release._red_first(self.p, self.wt, "python3 plugin/tests/run.py", {})
        self.assertIsNotNone(why)
        self.assertIn("still red", why)
        self.assertIn("ClassA", why)
        self.m["run"].assert_called_once()
        self.assertIn("  failed class: plugin.tests.test_a.ClassA", why)  # carried into the ship_done record

    def test_t6707_review_a_known_red_that_cannot_answer_runs_the_suite_without_a_type_error(self):
        # T-6707 review: train._known_red returns None when run.py can't answer: no TypeError, no refusal, the suite runs
        self.ledger(ship_done(1, PRIOR))
        self.m["known"].return_value = None
        self.assertIsNone(release._red_first(self.p, self.wt, "python3 plugin/tests/run.py", {}))
        self.m["run"].assert_not_called()

    def test_moved_inputs_all_green_goes_on_to_the_suite(self):
        self.ledger(ship_done(1, PRIOR))
        self.m["run"].return_value = (0, "OK\n")
        self.assertIsNone(release._red_first(self.p, self.wt, "python3 plugin/tests/run.py", {}))
        self.m["run"].assert_called_once()

    def test_green_trunk_ships_as_today(self):
        self.ledger(ship_done(0), ship_done(0))
        self.assertIsNone(release._red_first(self.p, self.wt, "python3 plugin/tests/run.py", {}))
        self.m["run"].assert_not_called()
        self.m["known"].assert_not_called()

    def test_red_ship_that_named_no_classes_runs_the_suite(self):
        self.ledger(ship_done(1, []))  # a refusal for a gate, not a test
        self.assertIsNone(release._red_first(self.p, self.wt, "python3 plugin/tests/run.py", {}))
        self.m["run"].assert_not_called()

    def test_only_the_newest_ship_counts(self):
        self.ledger(ship_done(1, PRIOR), ship_done(0))  # a green ship since: the trunk is green
        self.assertIsNone(release._red_first(self.p, self.wt, "python3 plugin/tests/run.py", {}))
        self.m["run"].assert_not_called()


class UncappedClasses(unittest.TestCase):
    def test_ship_done_keeps_every_red_class_not_only_twenty(self):
        classes = [f"plugin.tests.test_m{i:02d}.Class{i:02d}" for i in range(25)]
        p = mock.Mock(dir="/nonexistent")
        with mock.patch.object(c, "log_event") as log, mock.patch.object(c, "write_atomic"):
            train._ship_end(p, "T-1", "h" * 40, 1, red_out(*classes), 0.0, 1.0)
        data = log.call_args.kwargs["data"]
        self.assertEqual(len(data["red"]), 20)  # the capped test list stays as it was
        self.assertEqual(sorted(data["classes"]), sorted(classes))


if __name__ == "__main__":
    unittest.main()
