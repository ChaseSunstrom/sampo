"""Check the frozen cross-package set without model calls or remote services."""
import collections
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from helpers import PLUGIN

sys.path.insert(0, str(Path(PLUGIN).parent / "bench"))
import smith_transfer as transfer  # noqa: E402


class Transfer(unittest.TestCase):
    def test_twelve_public_inputs_contain_only_public_data(self):
        cases = transfer.public_cases()
        self.assertEqual(len({case["name"] for case in cases}), 12)
        sizes = collections.Counter()
        for case, (_, held, ref, partial) in zip(cases, transfer.cases(), strict=True):
            self.assertEqual(set(case), {"name", "message", "base", "regression"})
            self.assertTrue(set(held).isdisjoint(set(case["base"]) | set(case["regression"])))
            base = case["base"]
            changed = {k for k, v in ref.items() if base.get(k) != v}
            lines = sum(len(code.splitlines()) for code in base.values())
            sizes["large" if lines >= 1500 else len(changed)] += 1
            self.assertNotEqual(ref, partial)
            for edit in (ref, partial):
                self.assertEqual(transfer.overlay(base, {k: edit[k] for k in changed}), edit)
        self.assertEqual(sizes, {"large": 4, 3: 4, 1: 4})

    def test_grading_restores_unread_modules_and_requires_both_results(self):
        base = {"demo/same.py": "a" * 50001, "demo/a.py": "a"}
        original = dict(base)
        updated = transfer.overlay(base, {"demo/a.py": "b"})
        self.assertEqual(updated["demo/same.py"], original["demo/same.py"])
        self.assertEqual(base, original)
        case, held, reference, _ = next(transfer.cases())
        with patch.object(transfer.tasks, "check", side_effect=[True, False]) as grade:
            score = transfer.grade(case["name"], reference)
        self.assertFalse(score["passed"])
        self.assertTrue(score["regressions"])
        grade.assert_called_with(reference, held)

    def test_overlays_reject_invalid_edits(self):
        base = {"pkg/x.py": "a"}
        for proposal in ({}, base, {"pkg/x.py": ""}, {"pkg/a.py": "a" * 48001},
                         {"tests/test_x.py": "a"}, {"pkg/../x.py": "a"}, {"pkg/a.py": "\0"},
                         {"pkg/x.py": 9}, {"pkg/x.py": "b", "pkg/.hidden": "x"}):
            with self.subTest(keys=list(proposal)), self.assertRaises(ValueError):
                transfer.overlay(base, proposal)
        self.assertEqual(base, {"pkg/x.py": "a"})

    def test_changed_fixture_cannot_be_graded(self):
        with patch.object(transfer, "fingerprint", return_value=[]), \
                patch.object(transfer.tasks, "check") as check, \
                self.assertRaisesRegex(ValueError, "frozen task set"):
            transfer.grade("expiry", {"stockroom/orders.py": "wrong"})
        check.assert_not_called()
