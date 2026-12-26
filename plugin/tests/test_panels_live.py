"""T-5157. The Board and saved specs use the same kit and terminal grid."""
import json
import os
from pathlib import Path

from helpers import SampoTestCase
from sampo import board, core as c, panels


class LiveBoard(SampoTestCase):
    def setUp(self):
        super().setUp()
        os.environ["FOREMAN_NO_NET"] = "1"

    def test_saved_spec_matches_every_live_cell_at_both_widths(self):
        self.assertIsNone(c.find_project(self.repo))
        spec = self.fm_json("panels", "live")
        self.assertTrue(all("empty" in p for p in spec["panels"]))
        path = Path(self.repo, "saved.json")
        path.write_text(json.dumps(spec))
        for width, per in ((80, 1), (160, 2)):
            opts = ("--cells", "--width", str(width), "--frames", "2")
            live = json.loads(self.fm("panels", "live", *opts).stdout)
            saved = self.fm_json("panels", "render", "saved.json", *opts)
            self.assertEqual(live, saved)
            self.assertEqual((width, per), (saved["width"], saved["per"]))
            self.assertEqual(2, len(saved["frames"]))
            self.assertEqual(len(board.PANEL_KEYS), len(saved["frames"][0]))
            self.assertTrue(saved["frames"][0][0][0])
        self.assertIsNone(c.find_project(self.repo))

    def draws(self):
        spec = self.fm_json("panels", "live")
        self.assertEqual([], panels.kit().check_spec(spec))
        self.assertEqual(len(board.PANEL_KEYS), len(spec["panels"]))
        out = Path(self.repo, "drawn")
        self.fm("panels", "live", "--out", str(out))
        for scheme in ("dark", "light"):
            self.assertEqual(len(spec["panels"]), len(list(out.glob(f"*-{scheme}.svg"))))
        page = Path(self.repo, "board.html")
        self.fm("panels", "live", "--html", "--out", str(page))
        self.assertIn("<svg", page.read_text())
        term = self.fm_json("panels", "live", "--term", "--width", "80")
        self.assertEqual(80, term["width"])
        self.assertTrue(term["text"].strip())
        grid = self.fm_json("panels", "live", "--cells")
        self.assertEqual(1, len(grid["frames"]))
        self.assertEqual(len(spec["panels"]), len(grid["frames"][0]))
        return dict(zip(board.PANEL_KEYS, spec["panels"]))

    def test_new_project(self):
        c.init_project(self.repo)
        self.assertIn("empty", self.draws()["lanes"])

    def test_project_with_lane_task_and_tests(self):
        self.fm("task", "new", "Fix /home/alice/parser", "--type", "FIX", "--tier", "S",
                "--ac", "parses :: true", "--step", "parse", "--focus")
        p = c.find_project(self.repo)
        b = c.load_briefs(p)[0]
        b.meta["lane"] = os.path.join(self.tmp, "lane")
        c.save_brief(p, b)
        d = Path(self.repo, "tests")
        d.mkdir(exist_ok=True)
        (d / "test_parser.py").write_text("# fixture")
        ps = self.draws()
        self.assertIn(b.id, json.dumps(ps["lanes"]["data"]))
        self.assertIn("test_parser", json.dumps(ps["tests"]["data"]))
        self.assertNotIn("/home/alice", json.dumps(ps))

    def test_conflicting_or_unbounded_requests_never_write(self):
        for flags in (("--frames", "2"), ("--cells", "--frames", "0"), ("--cells", "--width", "401"),
                      ("--cells", "--term"), ("--cells", "--out", "bad"), ("--cells", "--stats")):
            res = self.fm("panels", "live", *flags, check=False)
            self.assertNotEqual(0, res.returncode, flags)
            self.assertNotIn("Traceback", res.stderr)
        self.assertFalse(Path(self.repo, "bad").exists())
