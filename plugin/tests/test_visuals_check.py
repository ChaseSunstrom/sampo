"""T-4330. Run identical source and publication checks in disposable projects."""
from pathlib import Path
from helpers import SampoTestCase
from sampo import visuals, readme


class Quality(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.root = Path(self.tmp, "shop")
        self.assets = self.root / "docs/assets"
        (self.assets / "panels").mkdir(parents=True)
        self.doc = self.root / "README.md"
        self.doc.write_text("# Book shop\n")

    def test_single_gate_list_and_actionable_failures(self):
        self.assertEqual(visuals.check(self.root), {"gates": visuals.GATES, "faults": []})
        self.doc.write_text("# Book shop\n\n![](docs/assets/absent.png)\n")
        (self.assets / "image-dark.png").write_bytes(b"x" * (1024 * readme.RASTER_KB + 1))
        (self.assets / "panels/broken-dark.svg").write_text("<svg>Sampo T-9999 /home/somebody/hidden</svg>")
        (self.assets / "panels/wrong.json").write_text('{"panels":[]}')
        got = visuals.check(self.root)
        self.assertEqual({x["gate"] for x in got["faults"]}, set(visuals.GATES) - {"source"})
        self.assertTrue(all(f["file"] and f["problem"] for f in got["faults"]))
        self.assertNotIn("somebody", str(got))
        self.assertIn("no alt text", str(got))

    def test_local_only_and_foreign_labels(self):
        (self.assets / "panels/link.json").symlink_to(self.doc)
        self.doc.write_text("# Book shop\n\n![outside](../other.svg)\n")
        got = visuals.check(self.root)
        self.assertIn("source", [f["gate"] for f in got["faults"]])
        self.assertIn("outside", str(got))
        (self.assets / "example.json").write_text('{"project":"Foreman"}')
        self.assertIn("foreign", [f["gate"] for f in visuals.check(self.root)["faults"]])
        own = self.root.rename(self.root.parent / "sampo")
        self.assertNotIn("foreign", [f["gate"] for f in visuals.check(own)["faults"]])
