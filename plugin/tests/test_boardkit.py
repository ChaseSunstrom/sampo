"""T-5164. Board entries describe a validated and bounded on-demand kit drawing."""
import statistics
import time
import xml.etree.ElementTree as ET
from unittest import mock

from helpers import SampoTestCase
from sampo import boardkit, boardspecs, panelfeed
from test_panel_feed import snapshot


def readings():
    return dict(gpu=dict(total_mb=100, used_mb=40, util_pct=77), jobs=[dict(kind="train")],
                closed_today=[dict(id="T-0999", at="2025-12-01T12:12:12Z")], queue=[dict(id="T-0010", status="open")],
                stats=dict(cards=dict(general=37, ui=29), spend=[1.25, 1.25],
                           moons=dict(stages=dict(verify=dict(kept=12, waiting=7, rejected=4)), candidates=23),
                           bench=[dict(use="review", contestant="writer", accuracy=.9, coverage=.8)]))


def extra(key, build):
    return {"key": key, "kind": "tiles", "title": "Custom", "what": "health", "accent": 2, "build": build}


class Adapter(SampoTestCase):
    def setUp(self):
        super().setUp()
        boardkit._sources.clear()
        boardkit._draw.cache_clear()

    def test_order_and_lazy_kit_drawing(self):
        snap = snapshot(3)
        snap["board"]["layout"] = {"order": ["tests", "cpu"], "panels": {"cpu": {"span": 2}}}
        snap.update(readings())
        snap["flows"] = [{"from": "session T-0001", "to": "local"}]
        snap["events"] = [{"kind": "capture"}, {"kind": "task_done"}]
        ctx = {"machine": {"projects": [{"slug": "first", "name": "first"}]}}
        entries = boardkit.panels(snap, ctx)
        self.assertEqual(boardkit._draw.cache_info().misses, 0)
        additional = dict(totals="terminal", moons="funnel", gpu="tanks", jobs="conveyor", closed="river",
                          queue="terminal", bench="tanks")
        self.assertEqual(set(panelfeed.PARTS) | set(additional) | {"events", "projects", "network"}, {e["key"] for e in entries})
        self.assertEqual([e["key"] for e in entries[:2]], ["tests", "cpu"])
        self.assertEqual(entries[1]["span"], 2)
        for i, e in enumerate(entries, 1):
            self.assertEqual(e["kind"], {**panelfeed.PARTS, **additional, "projects": "cluster", "events": "river", "network": "arch"}[e["key"]])
            self.assertEqual(i, e["n"])
            dark, light = (boardkit.svg(e["key"], s, e["hash"]) for s in ("dark", "light"))
            self.assertNotEqual(dark, light)
            for svg in (dark, light):
                self.assertEqual(ET.fromstring(svg).get("role"), "img")
                self.assertNotIn("data-empty", svg)
                self.assertFalse(any("data-stat" in el.attrib for el in ET.fromstring(svg).iter()))
        self.assertEqual(boardkit._draw.cache_info().misses, 2 * len(entries))
        boardkit.svg(e["key"], "dark", e["hash"])
        self.assertEqual(boardkit._draw.cache_info().hits, 1)

    def test_hash_locality_eviction_and_hidden_projects(self):
        snap = snapshot(3)
        def hashes():
            return {e["key"]: e["hash"] for e in boardkit.panels(snap)}
        old = hashes()
        snap["time"] = 55
        snap["board"]["layout"] = {"order": ["tests"]}
        self.assertEqual(old, hashes())
        snap["board"]["tests"]["modules"][-1]["name"] = "newname"
        fresh = hashes()
        self.assertEqual(["tests"], [k for k in fresh if fresh[k] != old[k]])
        self.assertNotIn("newname", boardkit.svg("tests", "light", old["tests"]))
        entry = boardkit.panels(snap, hidden=["pr2"])[0]
        self.assertNotIn("newname", boardkit.svg("tests", "light", entry["hash"]))
        self.assertIsNone(boardkit.svg("lanes", "light", fresh["tests"]))
        with mock.patch.object(boardkit, "_LIMIT", len(fresh)):
            boardkit._sources.clear()
            hashes()
            snap["board"]["tests"]["modules"][-1]["name"] = "another"
            hashes()
            self.assertIsNone(boardkit.svg("tests", "light", fresh["tests"]))

    def test_broken_panels_are_local_and_cannot_shadow_the_feed(self):
        def broken(*args):
            raise ValueError("never show this")
        defs = [extra("broken", broken), extra("bad", lambda *_: {"data": {"tiles": []}}),
                extra("health", lambda s, ctx: {"data": {"tiles": [{"label": ctx["name"], "state": "ok"}]}})]
        with self.assertRaisesRegex(ValueError, "tests"):
            boardspecs.validate([extra("tests", broken)], panelfeed.PARTS)
        with mock.patch.object(boardspecs, "discover", return_value=defs), mock.patch.object(panelfeed._Feed, "loop", broken):
            with self.assertLogs("sampo.boardkit"):
                entries = boardkit.panels(snapshot(2), ctx={"name": "sensor"})
        self.assertEqual([e["key"] for e in entries[-3:]], ["broken", "bad", "health"])
        for e in entries:
            svg = boardkit.svg(e["key"], "dark", e["hash"])
            self.assertNotIn("never show this", svg)
            self.assertEqual("data-empty" in svg, e["key"] in ("broken", "bad", "loop"))
        self.assertIn("sensor", svg)

    def test_snapshot_cost(self):
        snap = snapshot(120)
        for big in snap["board"]["bigs"]:
            big["children"] = [{"id": str(n)} for n in range(40)]
        boardkit.panels(snap)
        times = []
        for _ in range(7):
            start = time.process_time()
            boardkit.panels(snap)
            times.append(time.process_time() - start)
        self.assertLess(statistics.median(times), .05)
