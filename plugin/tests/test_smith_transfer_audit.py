"""The native replay must detect changes to the public history before issuing any scores."""
# map-links: bench/smith_transfer_audit.py
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from helpers import PLUGIN

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_transfer_audit as audit  # noqa: E402


CASE = dict(name="sample", message="Fix sum.", base={"pkg/a.py": "x = 1"},
            regression={"tests/test_existing.py": "test"})
SOURCE = {"pkg/a.py": "x = 2"}
REQUEST = dict(event="request", kind="code", messages=["system", "Fix sum."])
RESPONSE = dict(reply="edit", input_tokens=11, output_tokens=5, reason="stop")
ANSWER = dict(event="answer", kind="code", **RESPONSE)
CHECK = dict(event="check", kind="visible", passed=True, detail="Ran 1 test in 0.001s\nOK")
MESSAGES = [dict(role="system", content="system"), dict(role="user", content="Fix sum.")]


class Script:
    """A stand-in for the pinned Git revision. Tests also run in shallow checkouts."""

    class Worker:
        def __init__(self, message, base, regression, public, ask, log, verify, clock):
            self.ask, self.log, self.verify = ask, log, verify
            self.tests = regression

        def solve(self):
            self.log(REQUEST)
            self.log(dict(event="answer", kind="code", **self.ask(MESSAGES, 20)))
            ok, detail = self.verify(SOURCE, self.tests, 20)
            self.log(dict(event="check", kind="visible", passed=ok, detail=detail))
            return SOURCE, "verified"


class ReplayTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.place = Path(temp.name)
        self.events = [REQUEST, ANSWER, CHECK]
        self.run = dict(case=1, terminal="verified", seconds=1.3, calls=1, input_tokens=11, output_tokens=5)

    def finish(self, edits=SOURCE, detail="Ran 1 test in 0.350s\nOK"):
        (self.place / "edits.json").write_text(json.dumps(edits))
        (self.place / "run.json").write_text(json.dumps(self.run))
        trace = audit.Replay(CASE, self.events)
        with patch.object(audit.tasks, "verify", return_value=(True, detail)):
            return trace.finish(Script, self.place, 1)

    def test_only_time_can_change_in_a_check(self):
        self.assertEqual(self.finish(), (self.run, SOURCE))
        for detail in ["Ran 2 tests in 0.350s\nOK", "Ran 1 test in 0.001s\nnew text"]:
            with self.assertRaises(audit.Mismatch):
                self.finish(detail=detail)

    def test_saved_files_and_usage_must_match(self):
        with self.assertRaises(audit.Mismatch):
            self.finish({"pkg/a.py": "other"})
        self.run["output_tokens"] += 1
        with self.assertRaises(audit.Mismatch):
            self.finish()

    def test_reject_prompt_leak_extra_draw_missing_check_and_false_pass(self):
        for self.events in ([dict(REQUEST, messages=["system", "private"]), ANSWER, CHECK],
                            [REQUEST, ANSWER, CHECK, REQUEST], [REQUEST, ANSWER],
                            [REQUEST, dict(ANSWER, input_tokens=0), CHECK],
                            [REQUEST, ANSWER, dict(CHECK, passed=False)]):
            with self.assertRaises(audit.Mismatch):
                self.finish()

    def test_reject_non_package_code_before_writing(self):
        trace = audit.Replay(CASE, [CHECK])
        with patch.object(audit.tasks, "verify") as verify:
            with self.assertRaises(ValueError):
                trace.verify({"tests/b.py": "new"}, CASE["regression"], 5)
            with self.assertRaises(audit.Mismatch):
                trace.verify(SOURCE, {"tests/test_change.py": "extra"}, 5)
        verify.assert_not_called()

    def test_unpinned_worker_cannot_execute(self):
        with patch.object(audit.subprocess, "check_output", return_value=b"raise AssertionError"), \
                self.assertRaisesRegex(ValueError, "wrong worker revision"):
            audit.frozen_worker()

    def test_probes_measure_missing_coverage(self):
        # A reverted edit still passes both checks. The suite misses a partial fix.
        with patch.object(audit.tasks, "check", return_value=True) as check, \
                patch.object(audit, "control_result", side_effect=["detected", "passed"]):
            metrics = audit.probe(CASE, {}, SOURCE, {}, SOURCE, {"spec": "tests"})
        self.assertEqual(check.call_args_list[0].args[0], CASE["base"])
        self.assertEqual(metrics["removable"], 1)
        self.assertEqual(metrics["distinguishes"], 0)

    def test_changes_after_judgment_do_not_replace_the_original_suite(self):
        class Removing(Script):
            class Worker(Script.Worker):
                def upheld(self, source, suites, again=False):
                    suites[0][1] = "kept"
                    return []

                def solve(self):
                    source, terminal = super().solve()
                    suites = [["tests/test_spec_0.py", "all"]]
                    for _ in range(2):
                        ok, detail = self.verify(source, dict(suites), 5)
                        self.log(dict(event="check", kind="spec", passed=ok, detail=detail))
                        self.upheld(source, suites)
                    suites.clear()
                    return source, terminal

        trace = audit.Replay(CASE, self.events + [dict(CHECK, kind="spec")] * 2)
        (self.place / "edits.json").write_text(json.dumps(SOURCE))
        (self.place / "run.json").write_text(json.dumps(self.run))
        with patch.object(audit.tasks, "verify", return_value=(True, CHECK["detail"])):
            trace.finish(Removing, self.place, 1)
        self.assertEqual(trace.count["spec_runs"], 2)
        self.assertEqual(trace.spec, {"tests/test_spec_0.py": "all"})
        self.assertEqual(trace.retained, {"tests/test_spec_0.py": "kept"})

    def test_only_executed_failures_expose_bad_controls(self):
        self.assertEqual(audit.probe(CASE, {}, SOURCE, {}, {}, None)["retained"], 0)
        failure = (False, "FAIL: test_total (spec.Sum)\nFAILED (failures=1)")
        load_error = (False, "ERROR: test_suite (unittest.loader._FailedTest)\nFAILED (errors=1)")
        for bad, expected in [(failure, 1), (load_error, 0), ((False, "Check timed out."), 0)]:
            with patch.object(audit.tasks, "verify", side_effect=[failure, bad, (True, "")]):
                metrics = audit.suite_checks(CASE, SOURCE, {}, {"spec": "tests"})
            self.assertEqual(metrics["distinguishes"], expected)
            self.assertEqual(metrics["detects_partial"], expected)
            self.assertEqual(metrics["reference"], 1)

    def test_recheck_after_judgment_and_keep_the_original_counts(self):
        results = ["detected", "detected", "unusable", "detected"]
        with patch.object(audit.tasks, "check", return_value=True), \
                patch.object(audit, "control_result", side_effect=results):
            metrics = audit.probe(CASE, {}, SOURCE, {}, SOURCE, {"spec": "all"}, {"spec": "kept"})
        self.assertEqual(metrics["spec_distinguishes"], 1)
        self.assertEqual(metrics["retained_distinguishes"], 0)
        self.assertEqual(metrics["retained_candidate"], 1)
        self.assertEqual(metrics["retained_detects_partial"], 1)

    @unittest.skipUnless(audit.tasks.callcards.confinement()[0], "requires Linux confinement")
    def test_post_hoc_probes_expose_two_reference_limits(self):
        expected = {"negative_balance": False, "event_iterable": True, "lot_iterable": True, "prefix_whitespace": False}
        seen = {}
        for case, _, ref, _ in audit.transfer.cases():
            if case["name"] in audit.BOUNDARIES:
                result = audit.boundaries(case, ref, ref)
                seen.update({label: row["reference"] for label, row in result.items()})
        self.assertEqual(seen, expected)
