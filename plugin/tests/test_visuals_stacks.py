"""T-5281. Exercise the same CLI path and quality gates on four fresh projects."""
import json
from pathlib import Path
import stackrepos
from helpers import SampoTestCase
from sampo import visuals


class PublishedStacks(SampoTestCase):
    def test_cited_pairs_with_project_colours_and_no_cross_project_text(self):
        for name in stackrepos.FIXTURES:
            with self.subTest(stack=name):
                root = Path(stackrepos.build(name, self.tmp))
                doc = root / "README.md"
                doc.write_text("# Product\n")
                run = self.fm("visuals", "make", str(root), "--into", "README.md", "--no-shots", "--json", check=False, timeout=120)
                result = json.loads(run.stdout)
                self.assertEqual(run.returncode, 0, result.get("faults"))
                self.assertFalse(result["faults"])
                self.assertEqual(sum(f["kind"] == "diagram" for f in result["figures"]), 2)
                self.assertTrue(any(f["kind"] == "panel" for f in result["figures"]))
                for item in result["figures"]:
                    self.assertIn(item["snippet"], doc.read_text())
                    self.assertEqual(len(item["files"]), 2)
                    self.assertEqual(item["source"] == "DESIGN.md", name == "webapp")
                    for rel in item["files"]:
                        text = (root / rel).read_text()
                        self.assertFalse(list(visuals._words(str(root), text)))
                        self.assertNotIn(self.tmp, text)
                self.assertNotIn(self.tmp, doc.read_text())
                self.assertIn(visuals.START, doc.read_text())
