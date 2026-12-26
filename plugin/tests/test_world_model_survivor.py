"""T-8220 (T-2983 step 3): the world model of exam tool results survives its rehearsal kill test on held-out runs, or it does not.

The library is research/models/survivor_lib.py. These tests pin its rules: features read only the events before a call,
balanced accuracy is counted exactly, the verdict needs +15 points over majority and a use that acts before the call.
"""
import glob
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "research", "models")))
import survivor_lib as s  # noqa: E402


def _lines(*events):
    return [json.dumps(e) for e in events]


RUN = [
    {"event": "action", "action": "read", "target": "a.py", "result": "ok"},
    {"event": "action", "action": "run", "target": "t.py", "result": "refused"},
    {"event": "verify", "exit": 1},
    {"event": "action", "action": "edit", "target": "a.py", "result": "ok"},
]


class WorldModelRehearsal(unittest.TestCase):
    def test_rehearsal_features_read_only_events_before_each_call(self):
        """A call's features do not change when its own result (or any later result) changes."""
        base = s.run_units("run-1.events.jsonl", _lines(*RUN))
        changed = [dict(e) for e in RUN]
        changed[1]["result"] = "ok"          # the second call's own result flips
        changed[3]["result"] = "error"       # a later result flips
        again = s.run_units("run-1.events.jsonl", _lines(*changed))
        self.assertEqual(base[0]["x"], again[0]["x"])
        self.assertEqual(base[1]["x"], again[1]["x"])
        self.assertEqual(base[1]["y"], 1)
        self.assertEqual(again[1]["y"], 0)

    def test_rehearsal_sees_the_previous_refusal_and_the_last_verify(self):
        units = s.run_units("run-2.events.jsonl", _lines(*RUN))
        self.assertEqual(units[2]["x"]["prev_refused"], 1.0)
        self.assertEqual(units[2]["x"]["vz_nonzero"], 1.0)
        self.assertEqual(units[2]["x"]["vz_zero"], 0.0)

    def test_rehearsal_balanced_accuracy_is_counted_exactly(self):
        y = [0, 0, 0, 1]
        yhat = [0, 0, 1, 1]
        # TPR 1/1, TNR 2/3 -> (1 + 2/3) / 2
        self.assertAlmostEqual(s.balanced_accuracy(y, yhat), (1.0 + 2.0 / 3.0) / 2.0)

    def test_rehearsal_verdict_needs_fifteen_points_over_majority_on_plain_accuracy_and_a_pre_call_use(self):
        """The literal bar (T-2983): plain accuracy, not balanced accuracy."""
        self.assertEqual(s.survivor_verdict(acc=0.90, majority_acc=0.75, use_lift=3.0, held_out_failures=340), "SURVIVES")
        self.assertEqual(s.survivor_verdict(acc=0.952, majority_acc=0.952, use_lift=3.0, held_out_failures=340), "NOT-YET")
        self.assertEqual(s.survivor_verdict(acc=0.70, majority_acc=0.60, use_lift=3.0, held_out_failures=340), "NOT-YET",
                         "a ten-point plain-accuracy gap is short of the fifteen-point bar")
        self.assertEqual(s.survivor_verdict(acc=0.90, majority_acc=0.75, use_lift=1.0, held_out_failures=340), "NOT-YET")
        self.assertEqual(s.survivor_verdict(acc=0.90, majority_acc=0.75, use_lift=3.0, held_out_failures=0), "NOT-YET (underpowered)")

    def test_rehearsal_pre_call_use_counts_the_held_out_units_main_passes_it(self):
        """main() splits on 'held' before scoring; pre_call_use counts exactly the units it is given, train units excluded."""
        units = [{"x": {"a": 1.0}, "y": 1, "held": False, "run": "r"},
                 {"x": {"a": 0.0}, "y": 0, "held": True, "run": "r"},
                 {"x": {"a": 1.0}, "y": 1, "held": True, "run": "r"}]
        held = [u for u in units if u["held"]]
        model = {"names": ["a"], "w": [2.0], "b": -1.0, "mu": [0.0], "sd": [1.0]}
        use = s.pre_call_use(model, held, threshold=0.5)
        self.assertEqual(use["units"], 2)
        self.assertEqual(use["flagged"], 1)
        self.assertEqual(use["flagged_failures"], 1)
        self.assertEqual(use["failures"], 1)
        self.assertEqual(use["precision"], 1.0)


class LouhiJournals(unittest.TestCase):  # T-8222 (T-2983 step 3 follow-up): the rehearsal on the Louhi exam journals
    """The rehearsal reads only the Louhi answer sets (<run>/answers/louhi/) under survivor_lib.ROOT. With none it reports
    'not run' and states no verdict (the Smith journals there are not Louhi's); with Louhi journals it states the verdict."""

    def _main(self, root):
        import contextlib
        import functools
        import io
        from unittest import mock
        buf = io.StringIO()
        with mock.patch.object(s, "load_units", functools.partial(s.load_units, root=root)), \
                contextlib.redirect_stdout(buf):
            s.main()
        return buf.getvalue()

    def test_Louhi_absent_journals_report_not_run_and_state_no_verdict(self):
        import tempfile
        with tempfile.TemporaryDirectory() as empty:
            out = self._main(empty)
        self.assertIn("not run", out)
        self.assertIn("no louhi exam event journals", out)
        self.assertNotIn("VERDICT", out, "no journal, no verdict")

    def test_Louhi_other_answer_sets_are_not_read(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            d = os.path.join(root, "s1", "answers", "smith")
            os.makedirs(d)
            with open(os.path.join(d, "x.events.jsonl"), "w") as f:
                f.write("\n".join(_lines(*RUN)))
            out = self._main(root)
        self.assertIn("not run", out)
        self.assertNotIn("VERDICT", out, "Smith journals are not Louhi's, so no verdict")

    def test_Louhi_journals_with_a_split_state_the_plain_accuracy_verdict(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            runs = ["r%d" % i for i in range(12)]
            for run in runs:  # every run gets a journal in the Louhi answer set; the hash splits them into train and held
                d = os.path.join(root, run, "answers", "louhi")
                os.makedirs(d)
                with open(os.path.join(d, "x.events.jsonl"), "w") as f:
                    f.write("\n".join(_lines(*RUN)))
            self.assertTrue(any(s.held_out(r) for r in runs) and not all(s.held_out(r) for r in runs))
            out = self._main(root)
        self.assertNotIn("not run", out)
        self.assertIn("plain accuracy", out)
        self.assertRegex(out, r"VERDICT: (SURVIVES|NOT-YET)")

    @unittest.skipUnless(any(True for _ in glob.iglob(os.path.join(s.ROOT, "**", "answers", "louhi", "*.events.jsonl"),
                                                       recursive=True)),
                         "the real Louhi exam journals are absent here")
    def test_Louhi_real_journals_state_the_plain_accuracy_verdict(self):
        out = self._main(s.ROOT)
        self.assertNotIn("not run", out)
        self.assertRegex(out, r"VERDICT: (SURVIVES|NOT-YET)")


if __name__ == "__main__":
    unittest.main()
