"""Exercise the large-package worker with synthetic public packages and scripted model responses."""
# map-links: bench/smith_workspace.py bench/smith_workspace_run.py bench/smith_workspace_plan.json
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from helpers import PLUGIN

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_workspace as worker  # noqa: E402
import smith_workspace_run as host  # noqa: E402


PY = dict(name="sealed", language="python", changed_bytes=1000, message="Add accurately. Update both callers.",
          base={"calc/sums.py": "def add(a, b):\n    return a - b\n",
                "calc/view.py": "def label():\n    return 'minus'\n",
                "calc/secret.py": "untouched = 'UNREAD'\n"},
          regression="""import unittest
class Existing(unittest.TestCase):
    def test_existing(self):
        from calc.sums import add
        self.assertEqual(add(1, 0), 1)
""")
JS = dict(name="public", language="javascript", changed_bytes=2000, message="Add both pairs.",
          base={"lib/sums.js": "module.exports = (a,b) => a-b;\n",
                "view/sums.js": "module.exports = (a,b) => a-b;\n"},
          regression="""const assert = require('node:assert/strict');
const a = require('./lib/sums.js'), b = require('./view/sums.js');
assert.equal(a(1,0),1);
console.log("done");
""")
READ = '["calc/sums.py","calc/view.py"]'
PATCH = """*** Begin Patch
*** Update File: calc/sums.py
@@
 def add(a, b):
-    return a - b
+    return a + b
*** Update File: calc/view.py
@@
 def label():
-    return 'minus'
+    return 'plus'
*** End Patch"""
JS_PATCH = """*** Begin Patch
*** Update File: lib/sums.js
@@
-module.exports = (a,b) => a-b;
+module.exports = (a,b) => a+b;
*** Update File: view/sums.js
@@
-module.exports = (a,b) => a-b;
+module.exports = (a,b) => a+b;
*** End Patch"""
TESTS = """import unittest
class Tests(unittest.TestCase):
    def test_sum(self):
        from calc.sums import add
        from calc.view import label
        self.assertEqual(add(7, -3), 4)
        self.assertEqual(label(), 'plus')
"""
JS_TESTS = 'assert.equal(a(7,3),10); assert.equal(b(7,3),10);'
confined = unittest.skipUnless(host.tasks.callcards.confinement()[0], "requires Linux confinement")
node = unittest.skipUnless(shutil.which("node") and Path("/usr/bin/node").is_file()
                           and Path("/etc/ssl/openssl.cnf").is_file(), "needs the Node evaluation runtime")


def answer(reply):
    return dict(reply=reply, reason="stop", input_tokens=101, output_tokens=29)


class Workspace(unittest.TestCase):
    def test_plan_matches_code_and_public_digest(self):
        self.assertEqual(host.settings(), host.read(host.PLAN))
        self.assertEqual(len(host.PUBLIC), 64)

    def test_index_and_range_access(self):
        self.assertIn("calc/sums.py 1-2 add", worker.index(PY))
        windows, errors = worker.selections(PY["base"], [["calc/sums.py", 2, 2], ["calc/sums.py", 1, 1]])
        self.assertFalse(errors)
        self.assertEqual(windows, {"calc/sums.py": [(0, 2)]})
        alt = {"reads": [{"path": "calc/sums.py", "start": 1, "end": 2}]}
        self.assertEqual(worker.selections(PY["base"], alt)[0], windows)
        self.assertNotIn("UNREAD", worker.listing(PY["base"], windows))
        for value in ([["calc/sums.py", False, 1]], ["../file"], [["calc/view.py", 1, 3]], [{}]):
            self.assertTrue(worker.selections(PY["base"], value)[1])

    def test_byte_budget_includes_previous_reads(self):
        files = {"a": "🙂\n", "b": "1234\n"}
        with patch.object(worker, "READ_BYTES", 9):
            first, _ = worker.selections(files, ["a"])
            second, issues = worker.selections(files, ["a", "b"], first)
            self.assertTrue(issues)
            self.assertEqual(set(second), {"a"})
            self.assertEqual(worker.read_size(files, second), 5)

    def test_patch_is_atomic_and_confined_to_reads(self):
        files = dict(PY["base"])
        spans, _ = worker.selections(files, json.loads(READ))
        for bad in (PATCH.replace("calc/view.py", "calc/secret.py"), PATCH.replace("minus", "missing"),
                    PATCH.replace("return 'plus'", "return )"), PATCH.replace("calc/view.py", "../test.py"),
                    PATCH[:-4], PATCH.replace("*** Update File: calc/view.py", "*** Add File: other")):
            with self.assertRaises(ValueError):
                worker.apply(PY, files, spans, bad)
        with self.assertRaisesRegex(ValueError, "budget"):
            worker.apply(dict(PY, changed_bytes=1), files, spans, PATCH)
        with self.assertRaisesRegex(ValueError, "outside"):
            worker.apply(PY, files, {**spans, "calc/sums.py": [(0, 1)]}, PATCH)
        self.assertEqual(files, PY["base"])
        self.assertEqual(spans["calc/view.py"], [(0, 2)])
        result, _, edits = worker.apply(PY, files, spans, PATCH)
        self.assertEqual(set(edits), set(spans))
        self.assertIn("a + b", result["calc/sums.py"])

    def test_repair_ranges_follow_edits_without_exposing_gaps(self):
        original = {"p/lib.py": "a = 1\nx = 123\nb = 1"}
        view = {"p/lib.py": [(0, 1), (2, 3)]}
        code = "*** Begin Patch\n*** Update File: p/lib.py\n@@\n-a = 1\n+a = 2\n+c = 3\n@@\n-b = 1\n+b = 2\n*** End Patch"
        result, spans, _ = worker.apply(dict(PY, base=original), original, view, code)
        self.assertEqual(spans["p/lib.py"], [(0, 2), (3, 4)])
        self.assertEqual(result["p/lib.py"], "a = 2\nc = 3\nx = 123\nb = 2")
        self.assertNotIn("123", worker.listing(result, spans))

    def test_test_writer_sees_original_files_only_and_no_quotes_are_required(self):
        replies = iter(['[["calc/sums.py",1,2]]', 'READ ["calc/view.py"]', PATCH,
                        dict(passed=True), TESTS, dict(failure=True), dict(passed=True)])
        def exchange(request):
            prompt = request.get("prompt", "")
            self.assertNotIn("UNREAD", prompt)
            if request["kind"] == "tests":
                self.assertIn("a - b", prompt)
                self.assertNotIn("return 'plus'", prompt)
                self.assertNotIn("a + b", prompt)
            return next(replies)
        result = worker.solve(PY, exchange)
        self.assertEqual(result["terminal"], "verified")
        self.assertEqual(result["read_files"], 2)
        self.assertEqual(worker.test_source("python", TESTS), TESTS)
        for invalid in ["async", TESTS.replace("def test", "async def test"), TESTS + "\n    def test_sum(self): pass"]:
            self.assertIsNone(worker.test_source("python", invalid))

    def test_unusable_files_and_unchanged_behavior_never_verify(self):
        replies = iter([READ, PATCH, dict(passed=True), "invalid", TESTS, dict(failure=False, detail="no change")])
        result = worker.solve(PY, lambda r: next(replies))
        self.assertEqual(result["terminal"], "no_effective_suite")
        self.assertEqual(len(result["edits"]), 2)
        result = worker.solve(PY, lambda r: "missing")
        self.assertEqual(result["terminal"], "no_source")
        self.assertFalse(result["edits"])

    def test_generated_failure_stays_in_effect_on_repair(self):
        repair = "*** Begin Patch\n*** Update File: calc/sums.py\n@@\n-    return a + b\n+    return b + a\n*** End Patch"
        replies = iter([READ, PATCH, dict(passed=True), TESTS, dict(failure=True),
                        dict(passed=False, detail="expected different result"), repair, dict(passed=True), dict(passed=True)])
        checked = []
        def exchange(request):
            if request["kind"] == "spec":
                checked.append(request["tests"])
            return next(replies)
        self.assertEqual(worker.solve(PY, exchange)["terminal"], "verified")
        self.assertEqual(checked, [TESTS, TESTS])

    def test_no_write_for_unlisted_paths_or_partial_blank_modules(self):
        for edits in ({}, {"../pkg.py": "x"}, {"calc/sums.py": " \n"}, {"calc/sums.py": "ab\0c"},
                      {"calc/view.py": PY["base"]["calc/view.py"]}, {"calc/view.py": "a"*1001}):
            with self.assertRaises(ValueError):
                host.candidate(PY, edits)



@confined
class Host(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "run"

    def test_a_broken_test_cannot_pass_the_control(self):
        for code in ("import missing_module", "raise RuntimeError", TESTS.replace("test_sum", "skip_sum")):
            old = host.check(PY, dict(kind="control", edits={}, tests=code), 10)
            self.assertFalse(old["passed"] or old["failure"])
        good = host.check(PY, dict(kind="control", edits={}, tests=TESTS), 10)
        self.assertTrue(good["failure"])

    @node
    def test_js_only_an_assertion_can_validate_the_control(self):
        for extra in ("syntax error!", "throw Error('no')", "a(5, 1)", "process.exit(0)"):
            old = host.check(JS, dict(kind="control", edits={}, tests=extra), 10)
            self.assertFalse(old["failure"])
        old = host.check(JS, dict(kind="control", edits={}, tests=JS_TESTS), 10)
        self.assertTrue(old["failure"], old["detail"])

    def test_an_interrupted_call_stays_a_failed_attempt(self):
        path = self.root / "interrupted.json"
        with self.assertRaises(KeyboardInterrupt):
            host.attempt(PY, path, ask=lambda *_: (_ for _ in ()).throw(KeyboardInterrupt))
        result = host.attempt(PY, path, ask=lambda *_: self.fail("extra draw"))
        row = host.audit(PY, result)
        self.assertEqual((row["calls"], row["unmetered"], row["terminal"]), (1, 1, "interrupted"))
        self.assertFalse(row["submitted"] or row["accepted"])

    def test_timeout_and_transport_failure_are_distinct(self):
        for err, why in ((TimeoutError(), "timeout"), (OSError(), "error")):
            with self.subTest(reason=why):
                def broken(*_):
                    raise err
                record = host.attempt(PY, self.root / (why + ".json"), ask=broken)
                self.assertEqual(host.audit(PY, record)["terminal"], why)

    def test_audit_checks_actions_public_results_and_final_choice(self):
        replies = iter([READ, PATCH, TESTS])
        record = host.attempt(PY, self.root / "test.json", ask=lambda *_: answer(next(replies)))
        self.assertEqual(host.audit(PY, record)["terminal"], "verified")
        for item in [record["history"][0], record["history"][2]["response"], record["final"]]:
            key = next(iter(item))
            with patch.dict(item, {key: "changed"}), self.assertRaises(ValueError):
                host.audit(PY, record)

    def test_input_changes_and_stale_plans_are_blocked(self):
        inputs = self.root / "public.json"
        host.save(inputs, [PY])
        with self.assertRaisesRegex(ValueError, "public inputs"):
            host.prepare(self.folder, inputs)
        self.assertFalse(self.folder.exists())
        with patch.object(host, "settings", return_value={}), self.assertRaisesRegex(ValueError, "freeze"):
            host.prepare(self.folder, inputs)

    @node
    def test_scripted_mixed_batch_from_selection_to_report(self):
        cases = [dict(base, name=name) for base, name in zip([PY, JS]*3, ["plan", "seal", "public", "answers", "audit", "records"])]
        public = self.root / "public.json"
        host.save(public, cases)
        script = iter([READ, PATCH, TESTS, json.dumps(list(JS["base"])), JS_PATCH, JS_TESTS] * 3)
        def generate(*_):
            return answer(next(script))

        def plan():
            return {"public": worker.fingerprint(cases)}
        with patch.object(host, "PUBLIC", worker.fingerprint(cases)), patch.object(host, "settings", plan), \
                patch.object(host, "PLAN", self.root / "manifest.json"), patch("builtins.print"), \
                patch.object(host.tasks, "local_id", return_value=host.MODEL["local_id"]), \
                patch.object(host.smith_large, "generate", side_effect=generate) as model:
            host.save(host.PLAN, plan())
            host.prepare(self.folder, public)
            host.run(self.folder, stop_at=1)
            self.assertEqual(model.call_count, 0)
            self.assertFalse((self.folder / "seal.json").exists())
            with self.assertRaises(FileNotFoundError):
                host.export(self.folder)
            host.run(self.folder)
            self.assertEqual(model.call_count, 18)
            with self.assertRaisesRegex(ValueError, "already sealed"):
                host.run(self.folder)
            host.export(self.folder)
            self.assertEqual(set(host.read(self.folder / "answers.json")), {case["name"] for case in cases})
            self.assertEqual(host.read(self.folder / "public.json"), cases)
            grades = [dict(name=case["name"], submitted=True, regression=True, independent=i>0, passed=i>0)
                      for i, case in enumerate(cases)]
            scores = dict(protocol=host.GRADER, rows=grades, passed=5)
            report = host.report(self.folder, scores)
            self.assertEqual(model.call_count, 18)
            self.assertEqual(report["totals"]["accepted"], 6)
            self.assertEqual(report["totals"]["passed"], 5)
            self.assertEqual(report["totals"]["false_accepts"], 1)
            self.assertEqual(report["totals"]["output_tokens"], 18*29)
            self.assertNotIn("calc/sums.py", json.dumps(report))
            path = self.folder / "records" / "06.json"
            host.save(path, dict(name="tampered"))
            with self.assertRaisesRegex(ValueError, "seal mismatch"):
                host.export(self.folder)
