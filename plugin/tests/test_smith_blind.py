"""Exercise the public-only transfer protocol. All generated replies are scripted, even in the jailed tests."""
# map-links: bench/smith_blind.py bench/smith_transfer_run.py bench/smith_transfer_first.py
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from helpers import PLUGIN

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_blind as worker  # noqa: E402
import smith_transfer_run as host  # noqa: E402
import smith_transfer_first as first  # noqa: E402

CASE = dict(name="addition", message="Add two numbers. Return their sum.",
            base={"pkg/__init__.py": "", "pkg/math.py": "def add(a, b):\n    return a - b\n"},
            regression={"tests/test_existing.py": """import unittest
from pkg.math import add
class Existing(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(add(1, 0), 1)
"""})
CODE = """*** Begin Patch
*** Update File: pkg/math.py
@@
-    return a - b
+    return a + b
*** End Patch"""
TESTS = '''import unittest
class Add(unittest.TestCase):
    def test_add(self):
        """Return their sum."""
        from pkg.math import add
        self.assertEqual(add(1, 2), 3)
'''


def response(text, reason="stop"):
    return dict(reply=text, reason=reason, input_tokens=21, output_tokens=12)


def scripted(request, seconds):
    return response(TESTS if request["kind"] == "tests" else CODE)


class Worker(unittest.TestCase):
    def test_all_or_nothing_on_multiple_modules(self):
        files = {**CASE["base"], "pkg/usage.py": "old = 1\n"}
        text = CODE.replace("*** End Patch", "*** Update File: pkg/usage.py\n@@\n-old = 1\n+new = 2\n*** End Patch")
        _, edits = worker.apply(files, files, text)
        self.assertEqual(set(edits), {"pkg/math.py", "pkg/usage.py"})
        for bad in (text.replace("old = 1", "absent"), text.replace("pkg/usage", "../usage"),
                    text.replace("pkg/usage", "tests/usage"), text[:-2]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                worker.apply(files, files, bad)
        self.assertIn("a - b", files["pkg/math.py"])

    def test_larger_inputs_have_a_listing_and_restrict_edits_to_selected_files(self):
        base = {**CASE["base"], "pkg/bulk.py": "# OTHER PRIVATE BODY\n" + "# x\n" * 9000}
        def select(kind, system, prompt):
            self.assertEqual(kind, "select")
            self.assertIn("pkg/bulk.py", prompt)
            self.assertIn("add", prompt)
            self.assertNotIn("OTHER PRIVATE BODY", prompt)
            return '["pkg/math.py","pkg/bulk.py","outside","pkg/math.py"]'
        chosen = worker.select(base, CASE["message"], select)
        self.assertEqual(list(chosen), ["pkg/math.py"])
        with self.assertRaisesRegex(ValueError, "not selected"):
            worker.apply(base, chosen, "*** Add File: pkg/bulk.py\n+x=1\n*** End Patch")
        fallback = worker.select(base, "add", lambda *a: "no answer")
        self.assertIn("pkg/math.py", fallback)

    def test_citations_are_mandatory_on_each_generated_test(self):
        self.assertTrue(worker.suite(TESTS, CASE["message"]))
        for code in (TESTS.replace("Return their sum.", "A different request."), TESTS.replace("Return their sum.", ""),
                     TESTS + "\n    def test_extra(self): pass\n", TESTS + "\n?", "import unittest"):
            self.assertIsNone(worker.suite(code, CASE["message"]))

    def test_boundary_limits_and_cannot_relabel_a_cut_response(self):
        actions = []
        def exchange(request):
            actions.append(request["kind"])
            return response(CODE, "length")
        self.assertEqual(worker.solve(CASE, exchange), dict(terminal="format", edits={}))
        self.assertEqual(actions, ["code", "repair", "repair"])

    def test_untrusted_history_cannot_change_the_next_prompt(self):
        with self.assertRaisesRegex(ValueError, "request mismatch"):
            worker.step(CASE, [dict(request="bogus", response=response(CODE))])

    def test_generated_suite_sees_only_old_code_and_repair_is_rechecked(self):
        actions = []
        def exchange(request):
            kind = request["kind"]
            actions.append(kind)
            if kind == "code":
                return response(CODE.replace("a + b", "a + b * 2"))
            if kind == "tests":
                self.assertNotIn("a + b", request["prompt"])
                self.assertIn("a - b", request["prompt"])
                return response(TESTS)
            if kind == "repair":
                self.assertIn("generated test failure", request["prompt"])
                self.assertIn("a + b * 2", request["prompt"])
                return response(CODE.replace("a - b", "a + b * 2"))
            passed = kind == "regression" or (kind == "spec" and actions.count("spec") == 2)
            return dict(passed=passed, test_failure=not passed, detail="generated test failure")
        self.assertEqual(worker.solve(CASE, exchange)["terminal"], "verified")
        self.assertEqual(actions, ["code", "regression", "tests", "control", "spec", "repair", "regression", "spec"])

    def test_later_invalid_answers_cannot_displace_a_regression_pass(self):
        def exchange(request):
            kind = request["kind"]
            if kind in host.LIMITS:
                return response(dict(code=CODE, tests=TESTS, repair="no patch")[kind])
            return dict(passed=kind == "regression", test_failure=True, detail="bad")
        result = worker.solve(CASE, exchange)
        self.assertEqual(result["terminal"], "spec_failed")
        self.assertIn("a + b", result["edits"]["pkg/math.py"])


confined = unittest.skipUnless(host.tasks.callcards.confinement()[0], "transfer execution requires Linux confinement")


class Controller(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.folder, self.path = Path(d.name), Path(d.name) / "addition.json"

    @confined
    def test_only_public_scripts_and_one_task_are_sent_to_the_worker_jail(self):
        original = host.tasks.callcards._spawn
        def inspect(argv, cwd, stdin, reads, writes, logs, timeout):
            self.assertEqual(set(p.name for p in Path(cwd).iterdir()), set(host.SCRIPTS))
            self.assertEqual(json.loads(stdin), dict(case=CASE, history=[]))
            self.assertEqual(set(reads), set(host.tasks.callcards._system_reads()) | {cwd})
            self.assertFalse(any(host.ROOT.is_relative_to(p) for p in reads + writes))
            return original(argv, cwd, stdin, reads, writes, logs, timeout)
        with patch.object(host.tasks.callcards, "_spawn", inspect):
            self.assertEqual(host.next_request(CASE, [])["kind"], "code")

    @confined
    def test_real_isolated_protocol_and_offline_reconstruction(self):
        record = host.attempt(CASE, self.path, scripted)
        self.assertEqual(record["final"]["terminal"], "verified", record.get("error"))
        row = host.audit(CASE, record)
        self.assertEqual((row["calls"], row["input_tokens"], row["output_tokens"]), (2, 42, 24))
        self.assertEqual([h["kind"] for h in record["history"]], ["code", "regression", "tests", "control", "spec"])
        self.assertEqual(host.attempt(CASE, self.path, lambda *_: self.fail("reran a saved case")), record)
        changed = copy.deepcopy(record)
        changed["final"]["edits"] = {}
        with self.assertRaisesRegex(ValueError, "submission changed"):
            host.audit(CASE, changed)
        record["history"][1]["response"]["passed"] = False
        with self.assertRaisesRegex(ValueError, "public check changed"):
            host.audit(CASE, record)

    @confined
    def test_a_generated_test_that_passes_unchanged_code_cannot_certify_a_candidate(self):
        def ask(request, seconds):
            return response(TESTS.replace("add(1, 2), 3", "add(1, 0), 1") if request["kind"] == "tests" else CODE)
        record = host.attempt(CASE, self.path, ask)
        self.assertEqual(record["final"]["terminal"], "weak_suite", record.get("error"))
        self.assertTrue(record["final"]["edits"])

    @confined
    def test_timeout_charges_the_last_reply_but_cannot_use_it(self):
        now = [0]
        def ask(request, seconds):
            now[0] = host.SECONDS + 1
            return response(CODE)
        record = host.attempt(CASE, self.path, ask, clock=lambda: now[0])
        row = host.audit(CASE, record)
        self.assertEqual((row["terminal"], row["calls"], row["input_tokens"]), ("timeout", 1, 21))
        self.assertFalse(row["submitted"])

    @confined
    def test_a_crash_during_inference_does_not_allow_a_free_draw(self):
        def interrupt(*args):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            host.attempt(CASE, self.path, interrupt)
        row = host.audit(CASE, host.attempt(CASE, self.path, lambda *_: self.fail("tried another call")))
        self.assertEqual((row["terminal"], row["calls"], row["unmetered"]), ("interrupted", 1, 1))

    @confined
    def test_transport_error_is_a_counted_failure(self):
        def fail(*args):
            raise OSError("provider unavailable")
        row = host.audit(CASE, host.attempt(CASE, self.path, fail))
        self.assertEqual((row["terminal"], row["calls"], row["unmetered"]), ("error", 1, 1))

    def test_no_independent_grading_before_the_entire_batch_is_checked(self):
        cases = [CASE, dict(CASE, name="second")]
        with patch.object(host, "load_run", return_value=cases), patch("smith_transfer.grade") as grader:
            host.save(self.folder / "sealed.json", {})
            with self.assertRaises(FileNotFoundError):
                host.grade(self.folder)
            for case in cases:
                host.save(host.answer_path(self.folder, case["name"]), {"name": case["name"]})
            with self.assertRaisesRegex(ValueError, "answer set changed"):
                host.grade(self.folder)
            host.save(self.folder / "sealed.json", {c["name"]: worker.fingerprint({"name": c["name"]}) for c in cases})
            with patch.object(host, "audit", side_effect=[{}, ValueError("bad final answer")]):
                with self.assertRaisesRegex(ValueError, "bad final answer"):
                    host.grade(self.folder)
            grader.assert_not_called()

    def test_freeze_records_the_actual_protocol_and_public_inputs(self):
        manifest = host.read(host.PLAN)
        self.assertEqual(host.settings(), manifest)
        self.assertEqual(len(manifest["inputs"]), 12)
        host.save(self.folder / "plan.json", manifest)
        host.save(self.folder / "public.json", [CASE])
        with self.assertRaisesRegex(ValueError, "public inputs"):
            host.load_run(self.folder)

    def test_every_frozen_answer_has_a_unique_location_outside_controller_files(self):
        names = [c["name"] for c in host.read(host.PLAN)["inputs"]]
        self.assertIn("sealed", names)
        files = {host.answer_path(self.folder, name).name for name in names}
        self.assertEqual(len(files), len(names))
        self.assertTrue(files.isdisjoint({"plan.json", "public.json", "sealed.json"}))
        for bad in ["", "../sealed", "folder/case", "Case", "a.json"]:
            with self.assertRaisesRegex(ValueError, "invalid case"):
                host.answer_path(self.folder, bad)
        host.save(self.folder / "plan.json", host.settings())
        host.save(self.folder / "public.json", [CASE, CASE])
        with self.assertRaisesRegex(ValueError, "duplicate case"):
            host.load_run(self.folder)

    def test_the_first_run_audit_cannot_grade_another_incomplete_batch(self):
        manifest = host.settings()
        host.save(self.folder / "plan.json", manifest)
        host.save(self.folder / "sealed.json", {"sealed": "lost"})
        with patch.object(host, "audit") as replay, self.assertRaisesRegex(ValueError, "original batch"):
            first.report(self.folder)
        replay.assert_not_called()

    def test_the_first_run_audit_checks_every_surviving_hash_before_replay(self):
        cases = [CASE, dict(CASE, name="sealed")]
        plan = host.settings()
        plan["inputs"] = [dict(name=c["name"], digest=worker.fingerprint(c)) for c in cases]
        seal = {"addition": worker.fingerprint({"ok": True}), "sealed": "lost"}
        for name, value in [("plan", plan), ("public", cases), ("sealed", seal), ("addition", {"ok": False})]:
            host.save(self.folder / (name + ".json"), value)
        with patch.object(first, "FIRST_PLAN", worker.fingerprint(plan)), \
                patch.object(first, "FIRST_SEAL", worker.fingerprint(seal)), \
                patch.object(host, "settings", return_value=plan), patch.object(host, "PLAN", self.folder / "plan.json"), \
                patch.object(host, "audit") as replay, self.assertRaisesRegex(ValueError, "changed answer"):
            first.report(self.folder)
        replay.assert_not_called()

    @confined
    def test_unquoted_suite_is_diagnosed_without_changing_the_original_grade(self):
        suite = TESTS.replace("Return their sum.", "unrelated")
        self.assertIsNone(worker.suite(suite, CASE["message"]))
        ref = {**CASE["base"], "pkg/math.py": "def add(a,b): return a + b"}
        record = dict(history=[dict(kind="tests", response=response(suite))],
                      final=dict(terminal="no_suite", edits={"pkg/math.py": ref["pkg/math.py"]}))
        counts = first.diagnose(CASE, record, ref, CASE["base"])
        self.assertEqual(counts["invalid_quotes"], 1)
        self.assertEqual(counts["accepted_without_quotes"], 1)
        self.assertEqual(counts["distinguishes"], 1)
        self.assertEqual(record["final"]["terminal"], "no_suite")

    def test_stale_worker_is_refused_before_export(self):
        with patch.object(host, "settings", return_value={}), patch("smith_transfer.public_cases") as export:
            with self.assertRaisesRegex(ValueError, "freeze"):
                host.prepare(self.folder)
            export.assert_not_called()

    @confined
    def test_sealed_synthetic_run_counts_both_directions_of_an_incorrect_decision(self):
        cases = [dict(CASE, name=name) for name in ("sealed", "plan", "public", "error")]
        host.save(self.folder / "plan.json", {"original": True})
        host.save(self.folder / "public.json", cases)
        script = iter([CODE, TESTS, CODE.replace("a + b", "a + abs(b)"), TESTS, CODE, "no test", None])

        def fake(config, messages, seconds):
            self.assertEqual(config["model"], host.MODEL["model"])
            self.assertNotIn("unseen", json.dumps(messages))
            reply = next(script)
            if reply is None:
                raise TimeoutError
            return response(reply)

        def independent(name, edits):
            hidden = TESTS.replace("add(1, 2), 3", "add(7, -2), 5")
            passed = host.tasks.check({**CASE["base"], **edits}, {"tests/test_unseen.py": hidden})
            return dict(passed=passed, regressions=True)

        with patch.object(host, "load_run", return_value=cases), \
                patch.object(host.tasks, "local_id", return_value=host.MODEL["local_id"]), \
                patch.object(host.large, "generate", side_effect=fake) as model, \
                patch("smith_transfer.grade", side_effect=independent) as grade, patch("builtins.print"):
            host.run(self.folder)
            self.assertEqual(model.call_count, 7)
            grade.assert_not_called()
            with self.assertRaisesRegex(ValueError, "already sealed"):
                host.run(self.folder)
            self.assertEqual(host.read(self.folder / "plan.json"), {"original": True})
            self.assertEqual(host.read(self.folder / "public.json"), cases)
            self.assertEqual(host.read(self.folder / "answer-sealed.json")["name"], "sealed")
            report = host.grade(self.folder)
            self.assertEqual(model.call_count, 7)
            self.assertEqual(grade.call_count, 3)
        totals = report["totals"]
        self.assertEqual([r["terminal"] for r in report["attempts"]], ["verified", "verified", "no_suite", "timeout"])
        self.assertEqual((totals["independent"], totals["passed"], totals["accepted"]), (2, 1, 2))
        self.assertEqual((totals["false_accepts"], totals["false_rejections"]), (1, 1))
        self.assertEqual((totals["calls"], totals["unmetered"], totals["input_tokens"]), (7, 1, 126))
        self.assertNotIn("pkg/math.py", json.dumps(report))
