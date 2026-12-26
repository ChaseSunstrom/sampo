"""T-5375 and T-7199 (batch T-8290): the panel labels that did not fit at the smallest size. The radar's ring scale, the
metro's branch names and the tiles' labels each draw through the kit, as a card or `sampo panels` does."""
import copy
import unittest
import xml.etree.ElementTree as ET

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)
from sampo import panels

kit = panels.kit()
SVG = "{http://www.w3.org/2000/svg}"
MIN = (kit.MIN_W - 2 * kit.PAD, kit.MIN_H - kit.HEAD - 12)  # the content box a minimum-size panel draws in
DEF = (kit.DEF_W - 2 * kit.PAD, kit.DEF_H - kit.HEAD - 12)


def draw(kind, data, W, H):
    text = "\n".join(kit.KINDS[kind]["draw"](data, W, H, kit.theme()))
    return ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{text}</svg>')


def with_class(root, name):
    return [e for e in root.iter() if name in (e.get("class") or "").split()]


class LabelFit(unittest.TestCase):
    def test_label_fit_radar_scale_shows_its_outer_rings_at_minimum_and_all_five_at_default(self):
        data = kit.KINDS["radar"]["sample"]
        minimum = [e.text for e in with_class(draw("radar", data, *MIN), "ring")]
        self.assertEqual(sorted(minimum), sorted(["100ms", "1s", "10s"]), minimum)  # decided: 1ms, 10ms hide behind blips
        default = [e.text for e in with_class(draw("radar", data, *DEF), "ring")]
        self.assertEqual(sorted(default), sorted(["1ms", "10ms", "100ms", "1s", "10s"]), default)

    def test_label_fit_metro_cuts_a_branch_name_after_its_last_segment(self):
        data = kit.KINDS["metro"]["sample"]
        root = draw("metro", data, *MIN)
        names = [(g.find(SVG + "title").text, e.text) for g in root.iter(SVG + "g") if g.find(SVG + "title") is not None
                 for e in g if "bname" in (e.get("class") or "").split()]
        self.assertTrue(names, "every branch is named at the minimum size")
        for full, shown in names:
            last = full.rsplit("/", 1)[-1]
            if shown.endswith("…"):  # a cut keeps a prefix of the last segment, never of the whole path
                self.assertTrue(last.startswith(shown[:-1]), (full, shown))
            else:
                self.assertIn(shown, (full, last), (full, shown))
        self.assertIn("cart", [shown for _, shown in names], "feat/cart shows its last segment, whole")

    def test_label_fit_a_branch_name_ending_in_a_slash_still_shows_a_name(self):
        data = copy.deepcopy(kit.KINDS["metro"]["sample"])
        data["branches"][1]["name"] = "feature/" + "x" * 30 + "/"  # the schema allows it; git does not: no last segment
        root = draw("metro", data, *MIN)
        shown = [e.text for e in with_class(root, "bname")]
        self.assertTrue(all(shown), shown)
        self.assertTrue(any(s.startswith("feature") for s in shown), shown)

    def test_label_fit_tiles_label_drop_keeps_every_name_in_its_tooltip_at_36_items_and_minimum_size(self):
        # T-7199 decided: a tile with room for fewer than six characters drops its label; its name is its tooltip
        labels = ["api", "web", "worker", "search-index", "queue", "mailer", "cron", "backup", "auth", "db", "cache",
                  "billing-service", "notifications", "scheduler", "ledger", "exports", "uploads", "thumbs",
                  "search", "reports", "metrics", "traces", "logs", "alerts", "gateway", "identity", "sessions",
                  "emails", "webhooks", "jobs", "imports", "geo", "maps", "fonts", "assets", "ops"]
        data = {"tiles": [{"label": x, "state": "ok"} for x in labels]}
        root = draw("tiles", data, *MIN)
        tips = [g.find(SVG + "title").text for g in root.iter(SVG + "g") if g.find(SVG + "title") is not None]
        self.assertEqual(sorted(t.partition(": ")[0] for t in tips), sorted(labels), "every tile carries its whole name")
        shown = [e.text for e in root.iter(SVG + "text") if e.get("text-anchor") == "middle" and e.text != "ok"]  # not the state
        self.assertLess(len(shown), len(labels), "a minimum-size grid of 36 drops some labels, as decided")
        for t in shown:
            full = next((x for x in labels if x == t or (t.endswith("…") and x.startswith(t[:-1]))), None)
            self.assertIsNotNone(full, t)
            self.assertGreaterEqual(len(t), min(len(full), 6), (full, t))
