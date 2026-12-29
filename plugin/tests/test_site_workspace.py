"""The public benchmark page distinguishes passing the existing tests from finishing a whole change."""
# map-links: site/pages.py bench/smith_workspace_results.json bench/smith_workspace_tools_results.json
# map-links: bench/smith_workspace_paired_results.json bench/smith_workspace_edits_results.json
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_site_build import ROOT, site


class TwoFileResults(unittest.TestCase):
    def setUp(self):
        self.pages = site("pages")
        page = next(p for p in self.pages.PAGES if p["slug"] == "benchmarks")
        self.assertTrue(any(block[0] == "text" and block[2] is self.pages._workspace_trials
                            for block in page["blocks"]))

    def test_displayed_counts_follow_the_saved_grades(self):
        html = self.pages._workspace_trials({})
        self.assertIn("docs/local-transfer.md#six-larger-changes-in-python-and-javascript", html)
        self.assertNotIn("No report available", html)
        rows = html.split("<tbody>")[1].split("</tbody>")[0].split("</tr>")[:-1]
        self.assertEqual(len(rows), 4)
        for row, suffix in zip(rows, ("", "_tools", "_paired", "_edits")):
            data = json.loads((Path(ROOT) / "bench" / f"smith_workspace{suffix}_results.json").read_text())
            attempts = data["attempts"]
            self.assertIn("Qwen 3.5 9B" if suffix == "_edits" else "GPT-OSS 20B", row)
            self.assertIn("".join(f"<td>{sum(a[k] for a in attempts)}/{len(attempts)}</td>"
                                  for k in ("submitted", "independent", "passed")), row)

    def test_missing_data_stays_distinct_from_zero_and_only_counts_are_published(self):
        with tempfile.TemporaryDirectory() as root, patch.object(self.pages, "ROOT", root):
            folder = Path(root, "bench")
            folder.mkdir()
            path = folder / "smith_workspace_results.json"
            row = dict(submitted=True, independent=True, accepted=False, passed=False, detail="PRIVATE")
            totals = dict(cases=1, submitted=1, independent=1, passed=0)
            path.write_text(json.dumps(dict(totals=totals, attempts=[row])))
            html = self.pages._workspace_trials({})
            self.assertEqual(html.count("No report available"), 3)
            self.assertIn("<td>1/1</td><td>1/1</td><td>0/1</td>", html)
            self.assertNotIn("PRIVATE", html)
            for key in totals:
                path.write_text(json.dumps(dict(totals={**totals, key: 2}, attempts=[row])))
                with self.assertRaises(ValueError):
                    self.pages._workspace_trials({})
            path.write_text(json.dumps(dict(totals=totals, attempts=[dict(row, submitted=False)])))
            with self.assertRaisesRegex(ValueError, "inconsistent grades"):
                self.pages._workspace_trials({})
