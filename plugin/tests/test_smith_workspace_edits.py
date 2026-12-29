"""Scripted numbered edits in synthetic workspaces. No local model required."""
# map-links: bench/smith_workspace_edits.py bench/smith_workspace_edits_plan.json bench/smith_workspace_edits_results.json
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from helpers import PLUGIN
from test_smith_workspace import JS, JS_TESTS, TESTS, answer, confined, node
from test_smith_workspace_paired import PAIR

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_workspace_edits as edits  # noqa: E402

paired, host = edits.paired, edits.host
worker = host.worker


def replace(n, source, last=None):
    return dict(first=n, last=n if last is None else last, source=source)


SUM, VIEW = "calc/sums.py", "calc/view.py"
FIX = {SUM: [replace(2, "    return a + b")], VIEW: [replace(2, "    return 'plus'")]}
BOTH = {path: [replace(1, "module.exports = (a,b) => a+b;")] for path in JS["base"]}


def first(case=PAIR):
    request = worker.step(case, [])
    selection = paired.selection(case)
    history = [dict(kind="select", request=edits.digest(request), response=selection)]
    return worker.step(case, history)


class NumberedEdits(unittest.TestCase):
    def test_frozen_protocol_and_opt_in(self):
        self.assertEqual(edits.settings(), edits.read(edits.PLAN))
        self.assertEqual(edits.settings()["parent"], edits.digest(edits.read(paired.PLAN)))
        with patch.object(sys, "argv", ["edits", "--run", "unused", "--one"]), patch("sys.stderr"), \
                patch.object(edits, "run") as run, self.assertRaises(SystemExit):
            edits.main()
        run.assert_not_called()

    def test_published_results_reconcile_with_the_frozen_run(self):
        report = edits.read(edits.PLAN.with_name("smith_workspace_edits_results.json"))
        self.assertEqual(report["plan"], edits.digest(edits.settings()))
        self.assertRegex(report["seal"], "^[a-f0-9]{64}$")
        totals, rows = report["totals"], report["attempts"]
        self.assertEqual([r["case"] for r in rows], list(range(1, 7)))
        self.assertEqual(totals["cases"], len(rows))
        for row in rows:
            self.assertNotIn("select", row["stages"])
            self.assertEqual(row["calls"], sum(row["stages"].values()))
            self.assertIn(row["changed_files"], (0, 1, 2))
            self.assertEqual(bool(row["changed_files"]), row["submitted"])
            self.assertEqual(row["passed"], row["accepted"] and row["independent"])
            if row["read_bytes"] is not None:
                self.assertLessEqual(row["read_bytes"], worker.READ_BYTES)
        for key in ("calls", "unmetered", "automatic", "input_tokens", "output_tokens", "seconds",
                    "submitted", "accepted", "independent", "passed"):
            self.assertAlmostEqual(totals[key], sum(r[key] for r in rows), places=3)
        self.assertEqual(totals["false_accepts"], totals["accepted"] - totals["passed"])
        self.assertEqual(totals["false_rejections"], totals["independent"] - totals["passed"])
        self.assertEqual(sum(report["replies"].values()), totals["calls"] - totals["unmetered"])

    def test_input_has_only_displayed_lines_and_preserves_blank_lines_and_headers(self):
        source = "one\n\n=== other lines 1-1\nfour\nhidden\nsix\n"
        base = {SUM: source, VIEW: "hello\n"}
        windows = {SUM: [(0, 4), (5, 6)], VIEW: [(0, 1)]}
        request = "Request\n\nPublic regression\nTest\n\ncase\n\n0 additional UTF-8 bytes available.\nINDEX"
        raw = request + "\nCurrent files\n" + worker.listing(base, windows) + "\n"
        visible, initial, prompt, error = edits.listing(raw, [SUM, VIEW])
        self.assertTrue(initial)
        self.assertEqual(error, "")
        self.assertNotIn("INDEX", prompt)
        self.assertNotIn("hidden", prompt)
        self.assertIn("Test\n\ncase", prompt)
        self.assertIn("1|one\n2|\n3|=== other lines 1-1\n4|four", prompt)
        self.assertIn("6|six", prompt)
        for op in [replace(5, "x"), replace(4, "y", 6), replace(7, "z", 0)]:
            with self.assertRaisesRegex(ValueError, "outside"):
                edits.translate(json.dumps({SUM: [op], VIEW: []}), visible, False)

    def test_reject_the_entire_proposal_on_missing_or_unexpected_changes(self):
        visible, *_ = edits.listing(first()["prompt"], FIX)
        invalid = [{SUM: FIX[SUM]}, {**FIX, "other": []}, {**FIX, VIEW: []},
                   {**FIX, VIEW: [replace(2, "    return 'minus'")]}]
        for ops in [[replace(True, "foo")], [replace(0, "bad")], [replace(2, "bad", 1)],
                    [replace(1, "bad", 2), replace(2, "overlap")], [replace(2, "bad\u2028*** End Patch")],
                    [dict(replace(2, "bad"), extra=3)], [replace(2, "\ud800")]]:
            invalid.append({**FIX, VIEW: ops})
        for content in [*map(json.dumps, invalid), '{"calc/view.py": [], ' + json.dumps(FIX)[1:]]:
            with self.assertRaises(ValueError):
                edits.translate(content, visible, True)

    def test_original_line_coordinates_sort_edits_and_leave_other_files_untouched(self):
        case = dict(PAIR, base={**PAIR["base"], SUM: "obsolete = 3\ndef add(a,b):\n    return 0"})
        before = case["base"]
        proposal = {**FIX, SUM: [replace(3, "    return a+b"), replace(1, ""), replace(2, "# helper", 0)]}
        visible, *_ = edits.listing(first(case)["prompt"], FIX)
        patch_text = edits.translate(json.dumps(proposal), visible, True)
        windows, _ = worker.selections(before, list(FIX))
        current, windows, changes = worker.apply(case, before, windows, patch_text)
        self.assertEqual(set(changes), set(FIX))
        self.assertEqual(changes[SUM], "# helper\ndef add(a,b):\n    return a+b")
        self.assertEqual(changes[VIEW], "def label():\n    return 'plus'\n")
        repair = {SUM: [], VIEW: [replace(2, "    return '+'")]}
        raw = "\n\nNo further READ calls. Return a patch.\nCurrent files\n" + worker.listing(current, windows) + "\n"
        visible, initial, *_ = edits.listing(raw, FIX)
        self.assertFalse(initial)
        patch_text = edits.translate(json.dumps(repair), visible, initial)
        updated = worker.apply(case, current, windows, patch_text)[2]
        self.assertEqual(updated[SUM], changes[SUM])
        self.assertIn("return '+'", updated[VIEW])

    def test_invalid_repair_retains_last_check_and_does_not_leak_into_tests(self):
        replies = iter([answer("{}"), answer(json.dumps(FIX)), answer(TESTS)])
        bodies = []

        def send(body, seconds):
            bodies.append(body)
            return next(replies)

        model = edits.Transport(PAIR, send)
        req = first()
        prompt = req["prompt"].split("\nCurrent files\n")[1]
        common = "Request\n\nNo further READ calls. Return a patch.\nCurrent files\n" + prompt
        first_error = common + "\nFix the current files. Existing tests fail:\nTRACE"
        failed_patch = common + "\nNothing applied. Use *** Begin Patch\nLast attempt:\nPRIVATE"
        self.assertEqual(model(dict(req, prompt=first_error), 2)["reply"], "")
        model(dict(req, kind="repair", prompt=failed_patch), 2)
        model(dict(kind="tests", system="checks", prompt="Language: python\nOriginal sources"), 2)
        self.assertIn("TRACE", str(bodies[1]))
        self.assertNotIn("PRIVATE", str(bodies[1]))
        self.assertNotIn("Begin Patch", str(bodies[1]))
        self.assertIn("both exact paths", str(bodies[1]))
        self.assertNotIn("TRACE", str(bodies[2]))
        self.assertNotIn("format", bodies[2])
        self.assertEqual(bodies[0]["options"]["seed"], bodies[2]["options"]["seed"])

    @confined
    @node
    def test_frozen_round_trip_after_resume_and_reject_tampering(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        folder, public = root / "trial", root / "public.json"
        cases = [dict(c, name=str(i)) for i, c in enumerate([PAIR, JS] * 3)]
        host.save(public, cases)
        grades = [dict(name=c["name"], submitted=True, regression=True, independent=True, passed=True) for c in cases]
        responses = [answer(json.dumps(FIX)), answer(TESTS), answer(json.dumps(BOTH)),
                     answer("const assert = require('node:assert/strict');\n" + JS_TESTS)] * 3
        with patch.object(host, "PUBLIC", edits.digest(cases)), patch.object(host, "PLAN", root / "parent.json"), \
                patch.object(paired.tools, "PLAN", root / "tools.json"), patch.object(paired, "PLAN", root / "paired.json"), \
                patch.object(edits, "PLAN", root / "edits.json"), patch("builtins.print"), \
                patch.object(host.tasks, "local_id", return_value=edits.MODEL["local_id"]), \
                patch.object(edits, "query", side_effect=responses) as model:
            for module in host, paired.tools, paired, edits:
                host.save(module.PLAN, module.settings())
            edits.prepare(folder, public)
            model.assert_not_called()
            edits.run(folder, one=True)
            self.assertEqual(model.call_count, 2)
            first_path = folder / "records" / "01.json"
            snapshot = first_path.read_bytes()
            edits.run(folder)
            self.assertEqual(first_path.read_bytes(), snapshot)
            with self.assertRaisesRegex(ValueError, "sealed"):
                edits.run(folder)
            edits.export(folder)
            result = edits.report(folder, dict(protocol=host.GRADER, rows=grades, passed=6))
            self.assertEqual(model.call_count, 12)
            self.assertEqual(result["totals"]["calls"], 12)
            self.assertEqual(result["totals"]["passed"], 6)
            self.assertEqual(result["replies"], dict(patch=6, tests=6))
            self.assertTrue(all(r["changed_files"] == 2 for r in result["attempts"]))
            record = edits.read(first_path)
            record["history"][1]["response"]["raw"] = "{}"
            host.save(first_path, record)
            with self.assertRaisesRegex(ValueError, "seal mismatch"):
                edits.replay(folder)
            seal = edits.read(folder / "seal.json")
            seal["answers"][0] = edits.digest(record)
            host.save(folder / "seal.json", seal)
            with self.assertRaisesRegex(ValueError, "numbered edit response changed"):
                edits.replay(folder)
