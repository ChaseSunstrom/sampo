"""Paired read controller. Local scripted replies, synthetic packages and offline replay only."""
# map-links: bench/smith_workspace_paired.py bench/smith_workspace_paired_plan.json bench/smith_workspace_context.py
# map-links: bench/smith_workspace_paired_results.json
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from helpers import PLUGIN
from test_smith_workspace import PY, JS, PATCH, TESTS, JS_PATCH, JS_TESTS, confined, node
from test_smith_workspace_tools import call, wire

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_workspace_paired as paired  # noqa: E402

tools = paired.tools
host = tools.host
PAIR = dict(PY, message="Fix sums.add and view.label in both callers.")


class Paired(unittest.TestCase):
    def test_frozen_parent_worker_and_selector(self):
        self.assertEqual(paired.read(paired.PLAN), paired.settings())
        self.assertEqual(paired.settings()["parent"], paired.digest(paired.read(tools.PLAN)))
        self.assertEqual(tools.settings()["parent"], paired.digest(paired.read(host.PLAN)))
        coverage = paired.read(paired.PLAN.with_name("smith_workspace_context_results.json"))
        self.assertEqual(coverage["script"], paired.settings()["selector"])

    def test_published_report_counts_only_model_calls(self):
        data = paired.read(paired.PLAN.with_name("smith_workspace_paired_results.json"))
        rows, totals = data["attempts"], data["totals"]
        self.assertEqual(data["plan"], paired.digest(paired.settings()))
        self.assertRegex(data["seal"], "^[0-9a-f]{64}$")
        self.assertEqual([row["case"] for row in rows], list(range(1, 7)))
        self.assertEqual(totals["cases"], len(rows))
        for row in rows:
            self.assertIs(row["automatic"], True)
            self.assertNotIn("select", row["stages"])
            self.assertEqual(row["calls"], sum(row["stages"].values()))
            self.assertLessEqual(row["unmetered"], row["calls"])
            self.assertEqual(row["passed"], row["accepted"] and row["independent"])
            if row["accepted"] or row["independent"]:
                self.assertTrue(row["submitted"])
            if row["read_bytes"] is not None:
                self.assertLessEqual(row["read_bytes"], host.worker.READ_BYTES)
        for key in ("calls", "automatic", "input_tokens", "output_tokens", "unmetered", "seconds",
                    "submitted", "accepted", "independent", "passed"):
            self.assertAlmostEqual(totals[key], sum(r[key] for r in rows), places=3)
        self.assertEqual(sum(data["replies"].values()), totals["calls"] - totals["unmetered"])

    def test_explicit_opt_in_is_required_even_for_one_task(self):
        with patch.object(sys, "argv", ["paired", "--run", "unused", "--one"]), patch("sys.stderr"), \
                patch.object(paired, "run") as run, self.assertRaises(SystemExit):
            paired.main()
        run.assert_not_called()

    def test_read_uses_only_the_named_modules_and_spends_no_model_tokens(self):
        automatic = paired.selection(PAIR)
        self.assertEqual(automatic["output_tokens"], 0)
        self.assertEqual(automatic["input_tokens"], 0)
        windows, issues = host.worker.selections(PAIR["base"], json.loads(automatic["reply"]))
        self.assertFalse(issues)
        self.assertEqual(set(windows), {"calc/sums.py", "calc/view.py"})
        self.assertNotIn("UNREAD", host.worker.listing(PAIR["base"], windows))
        for invalid in (["calc/sums.py"], ["calc/sums.py", "calc/view.py", "unknown"]):
            with patch.object(paired.selector, "propose", return_value=invalid), self.assertRaisesRegex(ValueError, "invalid"):
                paired.selection(PAIR)

    def test_interrupted_selection_never_counts_as_a_model_request(self):
        rows = [dict(calls=1, unmetered=1, stages=dict(select=1, code=0)),
                dict(calls=2, unmetered=1, stages=dict(select=1, code=1))]
        with patch.object(paired, "replay", return_value=({}, [False, True])), \
                patch.object(host, "report", return_value=dict(attempts=rows, totals={})):
            result = paired.report(None, None)
        self.assertEqual(result["totals"], dict(calls=1, unmetered=1, automatic=1))
        self.assertEqual(rows[0]["calls"], 0)
        self.assertEqual(rows[0]["unmetered"], 0)
        self.assertEqual(rows[1]["unmetered"], 1)

    @confined
    @node
    def test_resume_a_mixed_batch_and_reject_a_substituted_selection_or_tool_reply(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        folder = root / "paired"
        cases = [dict(c, name=str(i)) for i, c in enumerate([PAIR, JS] * 3)]
        public = root / "public.json"
        host.save(public, cases)
        replies = []
        grades = []
        for case in cases:
            python = case["language"] == "python"
            replies.extend([wire(call("apply_patch", patch=PATCH if python else JS_PATCH)),
                            wire(call("submit_tests", source=TESTS if python else JS_TESTS))])
            passed = case["name"] != "0"
            grades.append(dict(name=case["name"], submitted=True, regression=True, independent=passed, passed=passed))
        with patch.object(host, "PUBLIC", tools.digest(cases)), patch.object(host, "PLAN", root / "parent.json"), \
                patch.object(tools, "PLAN", root / "tools.json"), patch.object(paired, "PLAN", root / "paired.json"), \
                patch.object(host.tasks, "local_id", return_value=host.MODEL["local_id"]), patch("builtins.print"), \
                patch.object(tools, "query", side_effect=replies) as model:
            for module in host, tools, paired:
                host.save(module.PLAN, module.settings())
            paired.prepare(folder, public)
            model.assert_not_called()
            paired.run(folder, one=True)
            self.assertEqual(model.call_count, 2)
            self.assertFalse((folder / "seal.json").exists())
            first = folder / "records" / "01.json"
            snapshot = first.read_bytes()
            paired.run(folder)
            self.assertEqual(snapshot, first.read_bytes())
            self.assertEqual(model.call_count, 12)
            with self.assertRaisesRegex(ValueError, "already sealed"):
                paired.run(folder)
            paired.export(folder)
            result = paired.report(folder, dict(protocol=host.GRADER, rows=grades, passed=5))
            self.assertEqual(model.call_count, 12)
            self.assertEqual(result["replies"], dict(apply_patch=6, submit_tests=6))
            totals = result["totals"]
            self.assertEqual(totals["calls"], 12)
            self.assertEqual(totals["automatic"], 6)
            self.assertEqual(totals["input_tokens"], 12 * 90)
            self.assertEqual(totals["output_tokens"], 12 * 15)
            self.assertEqual(totals["passed"], 5)
            self.assertEqual(totals["false_accepts"], 1)
            for i, message in enumerate(("automatic selection changed", "tool response changed")):
                record = json.loads(snapshot)
                record["history"][i]["response"]["reply"] = "different"
                host.save(first, record)
                with self.assertRaisesRegex(ValueError, "seal mismatch"):
                    paired.replay(folder)
                seal = host.read(folder / "seal.json")
                seal["answers"][0] = tools.digest(record)
                host.save(folder / "seal.json", seal)
                with self.assertRaisesRegex(ValueError, message):
                    paired.replay(folder)
