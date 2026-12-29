"""Offline selection tests. No private cases, grading package, model or Git history needed."""
# map-links: bench/smith_workspace_context.py bench/smith_context_replay.py bench/smith_workspace.py
import hashlib
import json
from pathlib import Path
import sys
import unittest

from helpers import PLUGIN

BENCH = Path(PLUGIN).parent / "bench"
sys.path.insert(0, str(BENCH))
import smith_context_replay as replay  # noqa: E402
import smith_workspace_context as selector  # noqa: E402


def code_id(module):
    return hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()


class Pairs(unittest.TestCase):
    def setUp(self):
        self.case = dict(language="python", base={
            "unused/first.py": "unseen = 'excluded'\n",
            "lib/left.py": "def label():\n    return 'left'\n",
            "lib/right.py": "def label():\n    return 'right'\n",
        }, message="Extend left.label and right.label.", regression="", changed_bytes=2000)

    def test_module_qualifiers_take_priority_and_read_reply_works_in_the_frozen_worker(self):
        requests = []

        def exchange(request):
            requests.append(request)
            return json.dumps(selector.propose(self.case)) if request["kind"] == "select" else "no patch"

        result = selector.worker.solve(self.case, exchange)
        self.assertEqual(result["read_files"], 2)
        self.assertEqual(requests[1]["kind"], "code")
        self.assertIn("return 'left'", requests[1]["prompt"])
        self.assertIn("return 'right'", requests[1]["prompt"])
        self.assertNotIn("unseen = ", requests[1]["prompt"])
        self.assertFalse(result["edits"])

    def test_shared_stems_in_separate_packages(self):
        case = dict(message="Support both widget implementations.", regression="", base={
            "ui/widgets.js": "function show() {}\n",
            "old/widgets.js": "function legacy() {}\n",
            "ui/view.js": "const view = 1;\n",
        })
        self.assertEqual({a[0] for a in selector.propose(case)}, {"ui/widgets.js", "old/widgets.js"})

    def test_large_modules_share_the_budget_and_do_not_split_unicode_lines(self):
        padding = "# ø🍊\n" * 8000
        case = dict(self.case, base={p: padding + text for p, text in self.case["base"].items()})
        reads = selector.propose(case)
        windows, errors = selector.worker.selections(case["base"], reads)
        self.assertFalse(errors)
        self.assertEqual(set(windows), {"lib/left.py", "lib/right.py"})
        self.assertLessEqual(len(reads), 32)
        self.assertLessEqual(selector.worker.read_size(case["base"], windows), selector.worker.READ_BYTES)
        for ranges in windows.values():
            self.assertEqual(ranges[-1][1], 8002)
            self.assertGreater(len(ranges), 1)

    def test_reference_replay_requires_context_inside_the_actual_read_ranges(self):
        edits = {"lib/left.py": "def label():\n    return 'changed'\n"}
        self.assertTrue(selector.coverage(self.case, edits, ["lib/left.py"])["applicable"])
        narrow = selector.coverage(self.case, edits, [["lib/left.py", 2, 2]])
        self.assertEqual(narrow["covered"], narrow["lines"])
        self.assertFalse(narrow["applicable"])
        self.assertFalse(selector.coverage(self.case, edits, ["lib/right.py"])["both"])

    def test_insertions_count_an_anchor_at_the_beginning_and_the_end(self):
        self.assertEqual(selector.needed("a\nb\n", "x\na\nb\ny\n"), {0, 1})
        self.assertEqual(selector.needed("a\nb\n", "a\n"), {1})

    def test_public_export_must_match_the_pinned_cases(self):
        with self.assertRaises(ValueError):
            selector.select([self.case])

    def test_offline_report_sums_and_input_pins(self):
        data = json.loads((BENCH / "smith_workspace_context_results.json").read_text())
        self.assertEqual(data["script"], code_id(selector))
        self.assertEqual((data["public"], data["grader"]), (selector.PUBLIC, selector.GRADER))
        self.assertEqual(data["limit"], selector.worker.READ_BYTES)
        rows = data["rows"]
        self.assertEqual(len(rows), data["tasks"])
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertLessEqual(row["read_bytes"], data["limit"])
            self.assertLessEqual(row["covered"], row["lines"])
            self.assertLessEqual(row["files_read"], 2)
        for field in ("applicable", "both"):
            self.assertEqual(data[field], sum(row[field] for row in rows))
        self.assertEqual(data["complete"], sum(r["both"] and r["covered"] == r["lines"] for r in rows))


class History(unittest.TestCase):
    def test_a_hit_is_distinct_from_complete_coverage(self):
        names = [f"app/{i}.py" for i in range(225)]
        metrics = replay.summarize([("Fix app/219.py", names, ["app/222.py"], {names[219], names[222]})])
        self.assertEqual(metrics["git"]["200"]["any"], 0)
        self.assertEqual(metrics["request"]["20"]["any"], 1)
        self.assertEqual(metrics["request"]["20"]["all"], 0)
        self.assertEqual(metrics["combined"]["20"], dict(paths=2, any=1, all=1, all_multi=1))

    def test_fixed_history_counts_are_monotone_as_the_list_grows(self):
        data = json.loads((BENCH / "smith_context_results.json").read_text())
        self.assertEqual(data["ranker"], code_id(replay.context))
        self.assertEqual(data["revision"], replay.REVISION)
        self.assertEqual(data["commits_per_group"], replay.COUNT)
        for name in ("development", "earlier", "check"):
            group = data[name]
            totals = group["totals"]
            self.assertLessEqual(totals["requests"], replay.COUNT)
            for method in replay.METHODS:
                last = dict(paths=0, any=0, all=0, all_multi=0)
                for n in replay.CUTS:
                    now = group[method][str(n)]
                    self.assertTrue(all(now[key] >= value for key, value in last.items()))
                    self.assertLessEqual(now["all_multi"], min(totals["multi"], now["all"]))
                    self.assertLessEqual(now["all"], now["any"])
                    self.assertLessEqual(now["any"], totals["requests"])
                    self.assertLessEqual(now["paths"], totals["paths"])
                    last = now
