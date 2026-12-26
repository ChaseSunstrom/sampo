"""T-11208: the live map. A recorded event stream (plugin/tests/fixtures/factory-map/events.jsonl) folds into the map's state;
new events apply live and move the panels; each zoom (org, machine, project, lane) is a set of declarative panel specs
that the panel kit checks; the render is a well-formed svg in both themes. Each test reads the fixture the way the live
map does: event by event."""
import copy
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest import mock

from helpers import SampoTestCase  # noqa: F401  (puts the sampo lib on the path)
from sampo import panels
from sampo.factory import livemap as lm

kit = panels.kit()
SVG = "{http://www.w3.org/2000/svg}"
FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "factory-map", "events.jsonl")


def events():
    return lm.read_events(FIXTURE)


def by_title(ps):
    return {p["title"]: p for p in ps}


def worker(s, name):
    """T-14063: a worker is its machine's: the one entry of that name."""
    one, = [W for W in s["workers"].values() if W["worker"] == name]
    return one


class MapCase(SampoTestCase):
    def _file(self, data):
        """A temp jsonl file holding data (bytes), removed after the test."""
        import tempfile
        fd, path = tempfile.mkstemp(suffix=".jsonl")
        self.addCleanup(os.unlink, path)
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        return path


class FactoryMapFold(MapCase):
    def test_fixture_replays_into_the_state(self):
        s = lm.fold(events())
        self.assertEqual(s["machines"]["build-a"]["load"], 42)
        self.assertEqual(s["machines"]["build-b"]["load"], 64)  # the latest report wins
        self.assertEqual(s["lanes"]["T-11208"]["stage"], "plan")
        self.assertEqual(s["lanes"]["T-11208"]["project"], "sampo")
        self.assertTrue(s["lanes"]["T-11150"]["landed"])
        self.assertEqual(s["lanes"]["T-7001"]["stage"], "build")  # fix, then build again
        self.assertTrue(worker(s, "w-01")["running"])
        self.assertFalse(worker(s, "w-02")["running"])
        self.assertEqual(s["trains"]["tr-1"]["gates"], [{"gate": "verify", "result": "pass"},
                                                        {"gate": "audit", "result": "fail"}])

    def test_costs_sum_by_project_and_machine(self):
        s = lm.fold(events())
        self.assertEqual(s["costs"]["total"], 4.5)
        self.assertEqual(s["costs"]["projects"], {"sampo": 1.65, "tools": 2.85})
        self.assertEqual(s["costs"]["machines"], {"build-a": 1.25, "build-b": 3.25})

    def test_unknown_kind_is_counted_not_fatal(self):
        evs = events() + [{"ts": "2026-12-07T10:04:00Z", "kind": "weather.report", "sky": "clear"}]
        s = lm.fold(evs)
        self.assertEqual(s["ignored"], 1)
        self.assertEqual(s["costs"]["total"], 4.5)

    def test_fold_is_deterministic(self):
        self.assertEqual(lm.fold(events()), lm.fold(events()))


class FactoryMapLive(MapCase):
    def test_live_apply_matches_a_full_replay(self):
        evs = events()
        for k in (0, 1, 10, len(evs) - 1):
            s = lm.fold(evs[:k])
            for e in evs[k:]:
                lm.apply(s, e)
            self.assertEqual(s, lm.fold(evs), f"split at {k}")

    def test_a_new_cost_moves_the_org_waterfall(self):
        s = lm.fold(events())
        before = by_title(lm.panels(s, "org"))["COST BY PROJECT"]["data"]
        lm.apply(s, {"ts": "2026-12-07T10:05:00Z", "kind": "cost.accrue", "project": "sampo", "machine": "build-a", "usd": 0.5})
        after = by_title(lm.panels(s, "org"))["COST BY PROJECT"]["data"]
        self.assertNotEqual(before, after)
        self.assertEqual(after["steps"][-1]["value"], 5.0)

    def test_a_new_worker_appears_on_the_next_render(self):
        s = lm.fold(events())
        lm.apply(s, {"ts": "2026-12-07T10:05:01Z", "kind": "worker.start", "worker": "w-03", "lane": "T-11208",
                     "machine": "build-a", "model": "haiku"})
        self.assertTrue(worker(s, "w-03")["running"])
        self.assertIn("w-03", [t["label"] for t in by_title(lm.panels(s, "org"))["WORKERS"]["data"]["tiles"]])

    def test_a_worker_stop_from_another_machine_leaves_the_same_worker_id_running(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "worker.start", "worker": "w-09", "lane": "T-1", "machine": "m-a", "model": "haiku"})
        lm.apply(s, {"kind": "worker.start", "worker": "w-09", "lane": "T-2", "machine": "m-b", "model": "haiku"})
        lm.apply(s, {"kind": "worker.stop", "worker": "w-09", "machine": "m-b"})
        running = sorted(W["machine"] for W in s["workers"].values() if W["running"] and W["worker"] == "w-09")
        self.assertEqual(running, ["m-a"])
        self.assertEqual(len([W for W in s["workers"].values() if W["worker"] == "w-09"]), 2)
        ignored = s["ignored"]
        lm.apply(s, {"kind": "worker.stop", "worker": "w-09"})  # a stop with no machine names no worker
        self.assertEqual(s["ignored"], ignored + 1)

    def test_a_lane_stage_or_land_from_another_machine_is_refused(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "lane.new", "lane": "T-5", "project": "api", "machine": "m-a", "task": "T-5", "stage": "build"})
        lm.apply(s, {"kind": "lane.stage", "lane": "T-5", "stage": "review", "machine": "m-b"})
        lm.apply(s, {"kind": "lane.land", "lane": "T-5", "machine": "m-b"})
        lm.apply(s, {"kind": "lane.new", "lane": "T-5", "project": "api", "machine": "m-b", "task": "T-5", "stage": "brief"})
        self.assertEqual((s["lanes"]["T-5"]["stage"], s["lanes"]["T-5"]["landed"], s["lanes"]["T-5"]["machine"]),
                         ("build", False, "m-a"))
        lm.apply(s, {"kind": "lane.land", "lane": "T-5", "machine": "m-a"})
        self.assertTrue(s["lanes"]["T-5"]["landed"])

    def test_a_landed_lane_reopens_on_another_machine(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "lane.new", "lane": "T-6", "project": "api", "machine": "m-a", "task": "T-6", "stage": "build"})
        lm.apply(s, {"kind": "lane.land", "lane": "T-6", "machine": "m-a"})
        lm.apply(s, {"kind": "lane.new", "lane": "T-6", "project": "api", "machine": "m-b", "task": "T-6", "stage": "brief"})
        L = s["lanes"]["T-6"]
        self.assertEqual((L["stage"], L["landed"], L["machine"], L["owner"]), ("brief", False, "m-b", "m-b"))

    def test_a_dropped_lane_closes_for_its_owner_and_reopens_on_another_machine(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "lane.new", "lane": "T-7", "project": "api", "machine": "m-a", "task": "T-7", "stage": "build"})
        lm.apply(s, {"kind": "lane.drop", "lane": "T-7", "machine": "m-b"})  # another machine's drop is refused
        self.assertFalse(s["lanes"]["T-7"].get("dropped"))
        lm.apply(s, {"kind": "lane.drop", "lane": "T-7", "machine": "m-a"})
        self.assertTrue(s["lanes"]["T-7"]["dropped"])
        lm.apply(s, {"kind": "lane.new", "lane": "T-7", "project": "api", "machine": "m-b", "task": "T-7", "stage": "brief"})
        self.assertEqual((s["lanes"]["T-7"]["machine"], s["lanes"]["T-7"]["dropped"]), ("m-b", False))

    def test_a_machine_that_goes_offline_stops_its_workers(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "worker.start", "worker": "w-11", "lane": "T-1", "machine": "m-a", "model": "haiku"})
        lm.apply(s, {"kind": "worker.start", "worker": "w-12", "lane": "T-2", "machine": "m-b", "model": "haiku"})
        lm.apply(s, {"kind": "machine.offline", "org": "o", "id": "m-a"})
        running = sorted(W["worker"] for W in s["workers"].values() if W["running"])
        self.assertNotIn("w-11", running)
        self.assertIn("w-12", running, "another machine's worker is not stopped")
        lm.apply(s, {"kind": "machine.revoked", "org": "o", "id": "m-b"})
        self.assertFalse(any(W["running"] for W in s["workers"].values() if W["machine"] == "m-b"))


class FactoryMapZoom(MapCase):
    def test_org_zoom_shows_machines_costs_lanes_gates_and_workers(self):
        ps = by_title(lm.panels(lm.fold(events()), "org"))
        for title in ("MACHINES", "COST BY PROJECT", "LANES", "TRAIN GATES", "WORKERS"):
            self.assertIn(title, ps)
        self.assertEqual({t["label"] for t in ps["MACHINES"]["data"]["tiles"]}, {"build-a", "build-b"})

    def test_every_level_fills_its_grid_and_counts_read_right(self):
        s = lm.fold(events())
        for zoom, focus in (("org", None), ("machine", "build-b"), ("project", "sampo"), ("lane", "T-7001")):
            self.assertEqual(len(lm.panels(s, zoom, focus)) % lm.COLS[zoom], 0, zoom)  # no empty slot in the sheet
        self.assertEqual(by_title(lm.panels(s, "org"))["TRAIN GATES"]["stat"], "1 train")

    def test_machine_zoom_shows_only_that_machine(self):
        s = lm.fold(events())
        ps = by_title(lm.panels(s, "machine", "build-b"))
        self.assertEqual({t["label"] for t in ps["LANES"]["data"]["tiles"]}, {"T-11150", "T-7001"})
        self.assertIn("LOAD", ps)  # its load, memory and disk as tanks
        self.assertEqual({c["label"] for c in ps["COST BY PROJECT"]["data"]["steps"][1:-1]}, {"sampo", "tools"})

    def test_project_zoom_lists_its_lanes_as_a_lane_board(self):
        ps = by_title(lm.panels(lm.fold(events()), "project", "sampo"))
        self.assertEqual(ps["LANES"]["kind"], "lanes")
        self.assertEqual([x["label"] for x in ps["LANES"]["data"]["lanes"]], ["T-11208", "T-11150"])

    def test_lane_zoom_draws_the_stage_path(self):
        ps = by_title(lm.panels(lm.fold(events()), "lane", "T-7001"))
        self.assertEqual(ps["STAGES"]["kind"], "statemachine")
        self.assertEqual(ps["STAGES"]["data"]["current"], "build")
        self.assertIn("review", ps["STAGES"]["data"]["states"])

    def test_an_unknown_focus_is_refused(self):
        s = lm.fold(events())
        with self.assertRaises(ValueError):
            lm.panels(s, "machine", "nope-9")
        with self.assertRaises(ValueError):
            lm.panels(s, "galaxy")

    def test_links_go_down_one_zoom_and_back_up(self):
        s = lm.fold(events())
        down = lm.links(s, "org")
        self.assertIn({"label": "build-b", "zoom": "machine", "focus": "build-b"}, down)
        self.assertIn({"label": "sampo", "zoom": "project", "focus": "sampo"}, down)
        up = lm.links(s, "lane", "T-7001")
        self.assertIn({"label": "org", "zoom": "org", "focus": None}, up)


class FactoryMapSpecs(MapCase):
    def test_every_zoom_is_a_declarative_spec_the_kit_accepts(self):
        s = lm.fold(events())
        for zoom, focus in (("org", None), ("machine", "build-a"), ("machine", "build-b"), ("project", "sampo"),
                            ("project", "tools"), ("lane", "T-11208"), ("lane", "T-7001")):
            spec = lm.spec(s, zoom, focus)
            self.assertEqual(kit.check_spec(spec), [], (zoom, focus))

    def test_an_empty_stream_still_makes_valid_specs(self):
        for zoom in lm.ZOOMS:
            focus = "x-1" if zoom != "org" else None
            s = lm.fold([])
            if zoom != "org":
                with self.assertRaises(ValueError):
                    lm.panels(s, zoom, focus)  # nothing to focus on yet
            else:
                self.assertEqual(kit.check_spec(lm.spec(s, "org")), [])

    def test_an_agent_can_add_a_valid_panel(self):
        s = lm.fold(events())
        spec = lm.spec(s, "org")
        extra = {"kind": "tiles", "title": "SERVICES", "data": {"tiles": [{"label": "api", "state": "ok"}]}}
        out = lm.extend(spec, extra)
        self.assertEqual(out["panels"][-1]["title"], "SERVICES")
        self.assertEqual(len(out["panels"]), len(spec["panels"]) + 1)
        self.assertEqual(len(spec["panels"]), len(lm.spec(s, "org")["panels"]))  # the input is not changed

    def test_an_agent_panel_with_a_typo_is_refused_with_the_field(self):
        spec = lm.spec(lm.fold(events()), "org")
        bad = {"kind": "tiles", "title": "SERVICES", "data": {"tile": [{"label": "api", "state": "ok"}]}}
        with self.assertRaises(ValueError) as cm:
            lm.extend(spec, bad)
        self.assertIn("tiles", str(cm.exception))
        self.assertIn("tile", str(cm.exception))

    def test_an_unknown_kind_is_refused(self):
        spec = lm.spec(lm.fold(events()), "org")
        with self.assertRaises(ValueError):
            lm.extend(spec, {"kind": "hologram", "title": "X", "data": {}})


class FactoryMapRender(MapCase):
    def test_render_is_well_formed_svg_in_both_themes(self):
        s = lm.fold(events())
        for scheme in ("dark", "light"):
            text = lm.render(s, "org", style="board", scheme=scheme)
            root = ET.fromstring(text)
            self.assertEqual(root.tag, SVG + "svg")
            self.assertEqual(kit.check_svg(text), [], scheme)
            self.assertTrue(list(root.iter(SVG + "rect")))

    def test_each_zoom_draws_a_different_picture(self):
        s = lm.fold(events())
        texts = {lm.render(s, "org"), lm.render(s, "machine", "build-b"), lm.render(s, "project", "sampo"),
                 lm.render(s, "lane", "T-7001")}
        self.assertEqual(len(texts), 4)

    def test_the_render_moves_when_an_event_arrives(self):
        s = lm.fold(events())
        before = lm.render(s, "org")
        lm.apply(s, {"ts": "2026-12-07T10:06:00Z", "kind": "lane.land", "lane": "T-7001"})
        self.assertNotEqual(before, lm.render(s, "org"))


class FactoryMapHostile(MapCase):
    def test_hostile_lines_are_counted_not_fatal(self):
        bad = [5, "text", None,
               {"kind": "cost.accrue", "project": "x", "machine": "m", "usd": float("nan")},
               {"kind": "cost.accrue", "project": "x", "machine": "m", "usd": float("inf")},
               {"kind": "machine.report", "machine": "m", "load": float("nan")},
               {"kind": "train.gate", "train": "t", "gate": "g", "result": "pass", "lanes": None},
               {"kind": "lane.new", "lane": [], "stage": "brief"},
               {"kind": "worker.start", "worker": {}},
               {"kind": ["lane.new"]}]
        s = lm.fold(events() + bad)
        self.assertEqual(s["costs"]["total"], 4.5)
        self.assertNotIn("x", s["costs"]["projects"])
        self.assertEqual(s["ignored"], 9)  # three non-events, two non-finite costs, a report with a nan load, two lines that name nothing, a kind that is a list

    def test_a_busy_level_stays_under_the_tile_cap(self):
        evs = events() + [{"ts": "2026-12-07T11:00:00Z", "kind": "worker.start", "worker": f"w-{i:03d}",
                           "lane": "T-11208", "machine": "build-a", "model": "haiku"} for i in range(40)]
        s = lm.fold(evs)
        for zoom, focus in (("org", None), ("machine", "build-a"), ("project", "sampo"), ("lane", "T-11208")):
            for p in lm.panels(s, zoom, focus):
                if p["kind"] == "tiles" and "data" in p:  # a panel no machine reports has words, no tiles
                    self.assertLessEqual(len(p["data"]["tiles"]), 36, (zoom, p["title"]))
            status, _, body = lm.route(s, {"zoom": zoom, "focus": focus, "format": "svg"})
            self.assertEqual(status, 200, (zoom, focus))
        workers = by_title(lm.panels(s, "org"))["WORKERS"]["data"]["tiles"]
        self.assertEqual(len(workers), 36)  # 35 workers and one "+N more" tile
        self.assertTrue(workers[-1]["label"].startswith("+"), workers[-1])

    def test_an_empty_project_makes_no_link(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "lane.new", "lane": "T-9", "project": "", "machine": "build-a", "stage": "brief"})
        for x in lm.links(s, "org") + lm.links(s, "machine", "build-a"):
            self.assertTrue(x["focus"] is None or x["focus"], x)

    def test_the_active_count_is_the_whole_count_not_the_shown_six(self):
        s = lm.fold(events())
        for i in range(8):
            lm.apply(s, {"kind": "lane.new", "lane": f"T-2{i}", "project": "sampo", "machine": "build-a", "stage": "build"})
        self.assertEqual(by_title(lm.panels(s, "org"))["LANES"]["stat"], "10 active")

    def test_a_scheme_or_style_the_kit_lacks_is_refused_by_page(self):
        s = lm.fold(events())
        with self.assertRaises(ValueError):
            lm.page(s, "org", scheme='dark"><x')
        with self.assertRaises(ValueError):
            lm.page(s, "org", style="neon")


class FactoryMapInputs(MapCase):
    def test_an_agent_added_panel_is_drawn(self):
        s = lm.fold(events())
        extra = {"kind": "tiles", "title": "SERVICES", "data": {"tiles": [{"label": "api", "state": "ok"}]}}
        text = lm.render_spec(lm.extend(lm.spec(s, "org"), extra), "dark")
        self.assertIn("SERVICES", text)

    def test_a_non_dict_panel_is_refused_as_a_value_error(self):
        with self.assertRaises(ValueError):
            lm.extend(lm.spec(lm.fold(events()), "org"), "tiles")

    def test_a_huge_integer_cost_is_ignored_not_raised(self):
        s = lm.fold(events() + [{"kind": "cost.accrue", "project": "x", "machine": "m", "usd": 10 ** 400}])
        self.assertEqual(s["costs"]["total"], 4.5)

    def test_a_cost_past_the_map_cap_is_refused_so_every_bar_fits_the_kit(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 6e7},
                     {"kind": "cost.accrue", "project": "b", "machine": "m", "usd": 6e7}])
        self.assertEqual(s["costs"]["total"], 6e7)
        self.assertEqual(s["costs"]["refused"], 1)
        self.assertEqual(s["ignored"], 0)  # a refusal is counted once, as refused

    def test_a_lane_with_more_hops_than_the_kit_takes_still_renders(self):
        evs = [{"kind": "lane.new", "lane": "L1", "project": "p", "machine": "m", "stage": "brief", "ts": "t0"}]
        for a in lm.STAGES:
            for b in lm.STAGES:
                evs += [{"kind": "lane.stage", "lane": "L1", "stage": a}, {"kind": "lane.stage", "lane": "L1", "stage": b}]
        s = lm.fold(evs)
        status, _, body = lm.route(s, {"zoom": "lane", "focus": "L1", "format": "svg"})
        self.assertEqual(status, 200)
        sm = by_title(lm.panels(s, "lane", "L1"))["STAGES"]
        self.assertLessEqual(len(sm["data"]["transitions"]), lm.TRANS_CAP)

    def test_a_lane_timeline_carries_each_event_ts(self):
        s = lm.fold([{"kind": "lane.new", "lane": "L1", "project": "p", "machine": "m", "stage": "brief", "ts": "10:00"},
                     {"kind": "lane.stage", "lane": "L1", "stage": "build", "ts": "10:05"}])
        labels = [t["label"] for t in by_title(lm.panels(s, "lane", "L1"))["TIMELINE"]["data"]["tiles"]]
        self.assertEqual(labels, ["brief 10:00", "build 10:05"])

    def test_a_torn_utf8_line_does_not_fail_the_read(self):
        path = self._file(b'{"kind": "machine.report", "machine": "m", "load": 3}\n{"kind": "lane.new", "lane": "\xe2\x82')
        self.assertEqual(len(lm.read_events(path)), 1)

    def test_a_list_focus_is_a_404(self):
        self.assertEqual(lm.route(lm.fold(events()), {"zoom": "machine", "focus": ["a"]})[0], 404)

    def test_a_report_without_a_field_keeps_its_last_value(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "machine.report", "machine": "build-b"})
        self.assertEqual(s["machines"]["build-b"]["load"], 64)

    def test_a_report_with_a_non_number_field_is_ignored_and_keeps_the_last_value(self):
        s = lm.fold(events())
        before = dict(s["machines"]["build-b"])
        lm.apply(s, {"kind": "machine.report", "machine": "build-b", "load": "high", "mem": 10})
        self.assertEqual(s["machines"]["build-b"], before)  # the whole report is refused, not half applied
        lm.apply(s, {"kind": "machine.report", "machine": "ghost", "load": None})
        self.assertNotIn("ghost", s["machines"])  # a new machine with a bad load is not marked reported as 0
        self.assertEqual(s["ignored"], 2)

    def test_a_torn_last_line_does_not_fail_the_read(self):
        path = self._file(b'{"kind": "machine.report", "machine": "m", "load": 3}\n{"kind": "lane.')
        self.assertEqual(len(lm.read_events(path)), 1)

    def test_more_than_ten_projects_still_reconcile_to_the_stat(self):
        evs = [{"kind": "cost.accrue", "project": f"p{i:02d}", "machine": "build-a", "usd": 1.0} for i in range(14)]
        p = by_title(lm.panels(lm.fold(evs), "org"))["COST BY PROJECT"]
        steps = p["data"]["steps"]
        bars = sum(x["value"] for x in steps[1:-1])
        self.assertAlmostEqual(bars, 14.0)  # the bars, the rest folded into "other", add up to the total
        self.assertAlmostEqual(steps[-1]["value"], 14.0)
        self.assertEqual(p["stat"], "14.00 usd")
        self.assertIn("other", [x["label"] for x in steps])

    def test_a_running_gate_is_busy_not_failed(self):
        evs = events() + [{"kind": "train.gate", "train": "tr-2", "gate": "verify", "result": "running", "lanes": []}]
        tiles = {t["label"]: t["state"] for t in by_title(lm.panels(lm.fold(evs), "org"))["TRAIN GATES"]["data"]["tiles"]}
        self.assertEqual(tiles["tr-2/verify"], "busy")


class FactoryMapEdits(MapCase):
    def test_a_timeline_label_with_an_iso_stamp_fits_the_kit(self):
        s = lm.fold([{"kind": "lane.new", "lane": "L1", "project": "p", "machine": "m", "stage": "brief",
                      "ts": "2026-12-07T10:00:00Z"},
                     {"kind": "lane.stage", "lane": "L1", "stage": "review", "ts": "2026-12-07T10:05:00Z"}])
        labels = [t["label"] for t in by_title(lm.panels(s, "lane", "L1"))["TIMELINE"]["data"]["tiles"]]
        self.assertEqual(labels, ["brief 10:00:00", "review 10:05:00"])
        self.assertEqual(kit.check_spec(lm.spec(s, "lane", "L1")), [])

    def test_two_stages_in_the_same_minute_keep_distinct_timeline_labels(self):
        s = lm.fold([{"kind": "lane.new", "lane": "L1", "project": "p", "machine": "m", "stage": "brief",
                      "ts": "2026-12-07T10:00:05Z"},
                     {"kind": "lane.stage", "lane": "L1", "stage": "build", "ts": "2026-12-07T10:00:40Z"},
                     {"kind": "lane.stage", "lane": "L1", "stage": "review", "ts": "2026-12-07T23:59:59Z"}])
        labels = [t["label"] for t in by_title(lm.panels(s, "lane", "L1"))["TIMELINE"]["data"]["tiles"]]
        self.assertEqual(labels, ["brief 10:00:05", "build 10:00:40", "review 23:59:59"])
        self.assertEqual(len(set(labels)), 3)
        self.assertTrue(all(len(x) <= 20 for x in labels))

    def test_a_refund_is_applied_and_a_cost_past_the_cap_either_way_is_refused(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 6e7},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": -2e7},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": -1e9}])
        self.assertEqual(s["costs"]["total"], 4e7)
        self.assertEqual(s["costs"]["projects"]["a"], 4e7)
        self.assertEqual(s["costs"]["refused"], 1)
        self.assertEqual(s["ignored"], 0)

    def test_a_refused_cost_is_visible_on_the_org_panel(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 6e7},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 6e7}])
        self.assertEqual(s["costs"]["refused"], 1)
        self.assertIn("refused", by_title(lm.panels(s, "org"))["COST BY PROJECT"].get("foot", ""))
        self.assertEqual(kit.check_spec(lm.spec(s, "org")), [])

    def test_a_line_too_deep_or_too_long_to_parse_is_skipped(self):
        path = self._file(b"[" * 100000 + b"\n" + b"1" * 5000 + b"\n"
                          + b'{"kind": "machine.report", "machine": "m", "load": 3}\n')
        self.assertEqual(len(lm.read_events(path)), 1)

    def test_a_utf8_bom_does_not_hide_the_first_event(self):
        path = self._file(b'\xef\xbb\xbf{"kind": "machine.report", "machine": "m", "load": 3}\n')
        self.assertEqual(lm.read_events(path)[0]["kind"], "machine.report")

    def test_an_agent_panel_with_an_unhashable_kind_is_a_value_error(self):
        with self.assertRaises(ValueError):
            lm.extend(lm.spec(lm.fold(events()), "org"), {"kind": ["tiles"], "title": "X", "data": {}})

    def test_an_agent_can_change_a_panel_by_its_title(self):
        spec = lm.spec(lm.fold(events()), "org")
        new = {"kind": "tiles", "title": "MACHINES", "data": {"tiles": [{"label": "api", "state": "ok"}]}}
        out = lm.replace_panel(spec, "MACHINES", new)
        self.assertEqual(by_title(out["panels"])["MACHINES"]["data"]["tiles"][0]["label"], "api")
        self.assertEqual(len(out["panels"]), len(spec["panels"]))
        self.assertEqual(kit.check_spec(out), [])

    def test_a_change_to_an_unknown_title_or_a_bad_panel_is_a_value_error(self):
        spec = lm.spec(lm.fold(events()), "org")
        with self.assertRaises(ValueError):
            lm.replace_panel(spec, "NOPE", {"kind": "tiles", "title": "X", "data": {}})
        with self.assertRaises(ValueError):
            lm.replace_panel(spec, "MACHINES", {"kind": ["tiles"], "title": "X", "data": {}})

    def test_an_agent_can_remove_a_panel_by_its_title(self):
        spec = lm.spec(lm.fold(events()), "org")
        out = lm.remove_panel(spec, "WORKERS")
        self.assertEqual(len(out["panels"]), len(spec["panels"]) - 1)
        self.assertNotIn("WORKERS", [p["title"] for p in out["panels"]])
        self.assertEqual(kit.check_spec(out), [])
        self.assertIn("WORKERS", [p["title"] for p in spec["panels"]])  # the input spec is not mutated

    def test_removing_an_unknown_title_is_a_value_error(self):
        with self.assertRaises(ValueError):
            lm.remove_panel(lm.spec(lm.fold(events()), "org"), "NOPE")

    def test_a_long_lane_name_keeps_the_title_inside_the_kit(self):
        name = "L" * 70  # the title is "Sampo live map: lane " plus the focus, and the kit's spec title caps at 80
        s = lm.fold([{"kind": "lane.new", "lane": name, "project": "p", "machine": "m", "stage": "brief"}])
        self.assertEqual(kit.check_spec(lm.spec(s, "lane", name)), [])


class FactoryMapShots(MapCase):
    def test_export_the_sheets_for_a_visual_check(self):
        out = os.environ.get("FACTORY_MAP_SHOTS")
        if not out:
            self.skipTest("set FACTORY_MAP_SHOTS=DIR to write each zoom, in both schemes, as svg")
        os.makedirs(out, exist_ok=True)
        s = lm.fold(events())
        for scheme in ("dark", "light"):
            for zoom, focus in (("org", None), ("machine", "build-b"), ("project", "sampo"), ("lane", "T-7001")):
                with open(os.path.join(out, f"{zoom}-{focus or 'all'}-{scheme}.svg"), "w", encoding="utf-8") as f:
                    f.write(lm.render(s, zoom, focus, "board", scheme))
                # the page itself, with its assets beside it, for a browser to open as a static file
                with open(os.path.join(out, f"{zoom}-{focus or 'all'}-{scheme}.html"), "w", encoding="utf-8") as f:
                    f.write(lm.page(s, zoom, focus, "board", scheme))
        for asset in ("map.css", "map.js"):
            with open(os.path.join(lm.WEB, asset), encoding="utf-8") as src, \
                    open(os.path.join(out, asset), "w", encoding="utf-8") as dst:
                dst.write(src.read())


class FactoryMapPage(MapCase):
    def test_page_has_the_sheet_the_zoom_bar_and_the_poller(self):
        s = lm.fold(events())
        html = lm.page(s, "org")
        self.assertIn("<svg", html)
        self.assertIn('data-live="?', html)  # the poller asks this page's own level, as svg
        self.assertIn('<a href="?zoom=machine&amp;style=board&amp;scheme=dark&amp;focus=build-b">', html)
        self.assertIn('<script src="map.js">', html)

    def test_a_label_named_like_a_placeholder_stays_literal(self):
        s = lm.fold(events())
        lm.apply(s, {"ts": "2026-12-07T10:08:00Z", "kind": "lane.new", "lane": "{{sheet}}", "project": "sampo",
                     "machine": "build-a", "stage": "brief"})
        html = lm.page(s, "project", "sampo")
        self.assertIn("{{sheet}}", html)  # drawn as the lane's name, not filled with the sheet
        self.assertEqual(html.count('id="sheet"'), 1)

    def test_route_serves_the_page_and_the_poll_svg(self):
        s = lm.fold(events())
        status, ctype, body = lm.route(s, {"zoom": "machine", "focus": "build-b", "scheme": "light"})
        self.assertEqual((status, ctype.split(";")[0]), (200, "text/html"))
        self.assertIn('class="light"', body)
        status, ctype, body = lm.route(s, {"zoom": "machine", "focus": "build-b", "format": "svg", "scheme": "light"})
        self.assertEqual((status, ctype), (200, "image/svg+xml"))
        self.assertEqual(ET.fromstring(body).tag, SVG + "svg")

    def test_route_refuses_a_missing_focus_or_a_bad_style(self):
        s = lm.fold(events())
        self.assertEqual(lm.route(s, {"zoom": "lane", "focus": "T-0"})[0], 404)
        self.assertEqual(lm.route(s, {"style": "neon"})[0], 400)
        self.assertEqual(lm.route(s, {"scheme": "sepia"})[0], 400)

    def test_a_live_event_changes_the_next_poll(self):
        s = lm.fold(events())
        first = lm.route(s, {"format": "svg"})[2]
        lm.apply(s, {"ts": "2026-12-07T10:07:00Z", "kind": "cost.accrue", "project": "tools", "machine": "build-b", "usd": 9.0})
        self.assertNotEqual(first, lm.route(s, {"format": "svg"})[2])


class FactoryMapLanesAndLinks(MapCase):
    def test_a_lane_new_on_a_landed_lane_reopens_it(self):
        s = lm.fold([{"kind": "lane.new", "lane": "L", "machine": "m", "stage": "brief"},
                     {"kind": "lane.land", "lane": "L"},
                     {"kind": "lane.new", "lane": "L", "machine": "m", "stage": "brief"}])
        self.assertFalse(s["lanes"]["L"]["landed"])

    def test_a_project_known_only_from_costs_links_from_the_org(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "p", "machine": "m", "usd": 1.0}])
        self.assertIn({"label": "p", "zoom": "project", "focus": "p"}, lm.links(s, "org"))
        self.assertEqual(lm.route(s, {"zoom": "project", "focus": "p"})[0], 200)

    def test_the_nav_marks_the_level_the_reader_is_at(self):  # T-11480
        state = lm.fold(events())
        lane = sorted(state["lanes"])[0]
        for zoom, focus, said in (("org", None, "org"), ("lane", lane, "lane: " + lane)):
            text = lm.page(state, zoom, focus)
            self.assertIn('<nav class="zooms" aria-label="zoom"><b aria-current="page">%s</b><a ' % said, text)
            self.assertEqual(text.count("aria-current"), 1)

    def test_the_nav_holds_tile_cap_links_counts_the_rest_and_keeps_the_way_up(self):  # T-11427
        projects = lm.fold([{"kind": "cost.accrue", "project": "p%02d" % i, "machine": "m", "usd": 1.0} for i in range(40)])
        html = lm.page(projects, "org")  # 41 links here (machine m, 40 projects): 36 kept, 5 counted
        self.assertEqual(len(re.findall(r'<a href="[^"]*">(?:machine|project|lane|org): ', html)), lm.TILE_CAP)
        self.assertIn('<span class="more">+5 more</span>', html)
        lanes = lm.fold([{"kind": "lane.new", "lane": "L%02d" % i, "machine": "m", "stage": "brief"} for i in range(40)])
        html = lm.page(lanes, "machine", "m")  # 40 lanes and the org link: the lanes are cut, the org link is kept
        self.assertEqual(len(re.findall(r'<a href="[^"]*">lane: ', html)), lm.TILE_CAP - 1)
        self.assertEqual(len(re.findall(r'<a href="[^"]*">org: ', html)), 1, "the way up to the org is kept")
        self.assertIn('<span class="more">+5 more</span>', html)

    def test_a_machine_that_never_reported_is_not_shown_healthy(self):
        s = lm.fold([{"kind": "lane.new", "lane": "L", "machine": "build-c", "stage": "brief"}])
        tiles = {t["label"]: t["state"] for t in by_title(lm.panels(s, "org"))["MACHINES"]["data"]["tiles"]}
        self.assertNotEqual(tiles["build-c"], "ok")
        self.assertEqual(kit.check_spec(lm.spec(s, "org")), [])
        machine = by_title(lm.panels(s, "machine", "build-c"))["LOAD"]
        self.assertEqual(machine["stat"], "no report")


POLLER_DRIVER = r"""
const fs = require("fs");
const [file, mode, steps] = process.argv.slice(1);
const src = fs.readFileSync(file, "utf8");
const flush = async () => { for (let i = 0; i < 12; i++) await new Promise((r) => setImmediate(r)); };
let now = 0, seq = 0, timers = [], calls = [], aborted = false, hidden = mode === "hidden";
const label = { textContent: "live" }, dotCls = new Set();
const sheet = { _h: "", get innerHTML() { return this._h; },
  set innerHTML(v) { if (mode === "throwdraw") throw new Error("draw failed"); this._h = v; } };
const dot = { classList: { toggle: (c, on) => (on ? dotCls.add(c) : dotCls.delete(c)) }, querySelector: () => label };
global.setTimeout = (fn, ms) => { timers.push({ at: now + ms, fn, id: ++seq }); return seq; };
global.clearTimeout = (id) => { timers = timers.filter((t) => t.id !== id); };
global.document = { get hidden() { return hidden; }, body: { getAttribute: () => "/map?zoom=org" },
  getElementById: (x) => (x === "sheet" ? sheet : dot) };
global.fetch = (url, opts) => {
  calls.push(now);
  if (opts.signal) opts.signal.addEventListener("abort", () => { aborted = true; });
  if (mode === "hang") return new Promise(() => {});
  if (mode === "fail" || (mode === "flaky" && calls.length === 1)) return Promise.reject(new Error("down"));
  return Promise.resolve({ ok: true, status: 200, headers: { get: () => '"a"' },  // T-13893: the poller keeps the sheet's ETag
    text: () => Promise.resolve("<svg>A</svg>") });
};
(0, eval)(src);
async function run(ms) {
  const end = now + ms;
  for (;;) {
    await flush();
    timers.sort((a, b) => a.at - b.at || a.id - b.id);
    const t = timers[0];
    if (!t || t.at > end) break;
    timers.shift(); now = t.at; t.fn();
  }
  await flush(); now = end;
}
(async () => {
  const snaps = [];
  for (const ms of steps.split(",").map(Number)) {
    await run(ms);
    snaps.push({ t: now, calls: calls.slice(), label: label.textContent, sheet: sheet.innerHTML,
                 stale: dotCls.has("stale"), aborted });
  }
  process.stdout.write(JSON.stringify(snaps));
})();
"""


class FactoryMapPoller(MapCase):
    """The shipped map.js run under node with a fake clock, fetch and page: the timing is checked, not its text."""

    def setUp(self):
        self.node = shutil.which("node")
        if not self.node:
            self.skipTest("node is not on PATH; the shipped poller is run under node")

    def _poll(self, mode, steps):
        out = subprocess.run([self.node, "-e", POLLER_DRIVER, os.path.join(lm.WEB, "map.js"), mode,
                              ",".join(str(s) for s in steps)], capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_a_good_poll_draws_the_sheet_and_stays_live(self):
        (snap,) = self._poll("ok", [2000])
        self.assertEqual(snap["calls"], [2000])
        self.assertEqual(snap["sheet"], "<svg>A</svg>")
        self.assertEqual((snap["label"], snap["stale"]), ("live", False))

    def test_a_failed_poll_marks_stale_and_doubles_the_wait(self):
        first, second = self._poll("fail", [2000, 4000])
        self.assertEqual((first["label"], first["stale"]), ("stale", True))
        self.assertEqual(second["calls"], [2000, 6000])  # the next poll waits 4 s, twice the 2 s gap

    def test_a_hung_poll_is_aborted_at_the_timeout_and_polling_goes_on(self):
        _, hung, later = self._poll("hang", [2000, 5000, 4000])
        self.assertEqual(hung["calls"], [2000])
        self.assertTrue(hung["aborted"])  # the timeout really aborts the fetch
        self.assertTrue(hung["stale"])
        self.assertEqual(later["calls"], [2000, 11000])  # the timeout freed the poller: no stuck busy flag

    def test_a_draw_that_throws_marks_stale_and_polling_goes_on(self):
        failed, again = self._poll("throwdraw", [2000, 4000])
        self.assertTrue(failed["stale"])
        self.assertEqual(again["calls"], [2000, 6000])  # the poll after a thrown draw still happens

    def test_a_recovered_hub_draws_again(self):
        failed, recovered = self._poll("flaky", [2000, 4000])
        self.assertTrue(failed["stale"])
        self.assertFalse(recovered["stale"])
        self.assertEqual(recovered["sheet"], "<svg>A</svg>")

    def test_a_hidden_tab_does_not_poll(self):
        (snap,) = self._poll("hidden", [10000])
        self.assertEqual(snap["calls"], [])


class FactoryMapCaps(MapCase):
    def test_the_gross_spend_cap_holds_through_a_refund(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 6e7},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": -6e7},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 6e7}])
        self.assertEqual(s["costs"]["gross"], 6e7)  # the accruals added up, refunds not taken off
        self.assertEqual(s["costs"]["total"], 0.0)
        self.assertEqual(s["costs"]["refused"], 1)  # the third accrual would take the gross past the cap

    def test_a_machine_that_uses_up_its_cap_leaves_the_others_theirs(self):  # the last browser reading
        lies = [{"kind": "cost.accrue", "project": "p%d" % i, "machine": "liar", "usd": 1e6} for i in range(150)]
        s = lm.fold(lies + [{"kind": "cost.accrue", "project": "web", "machine": "good", "usd": 12.5}])
        self.assertEqual((s["costs"]["machines"]["good"], s["costs"]["cells"]["good"], s["costs"]["refused"]), (12.5, {"web": 12.5}, 50))
        self.assertEqual(kit.check_spec(lm.spec(s, "org")), [])
        crowd = [{"kind": "cost.accrue", "project": "p", "machine": "m%d" % i, "usd": 1e8} for i in range(12)]
        s = lm.fold(crowd)
        self.assertEqual((s["costs"]["total"], s["costs"]["refused"]), (1e9, 2), "the sum stays what the kit can draw")
        self.assertEqual(kit.check_spec(lm.spec(s, "org")), [])

    def test_a_refund_past_zero_is_refused_and_said(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 5},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": -7}])
        self.assertEqual(s["costs"]["total"], 5.0)
        self.assertEqual(s["costs"]["refused"], 1)
        self.assertEqual(s["ignored"], 0)
        self.assertIn("refund", by_title(lm.panels(s, "org"))["COST BY PROJECT"]["foot"])

    def test_a_sub_micro_refund_past_zero_is_refused_not_rounded_to_zero(self):
        # 1e-7 rounds to 0.0 at 6 places, so a refund of 2e-7 used to pass the zero test and leave a negative total
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 1e-7},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": -2e-7}])
        self.assertEqual(s["costs"]["refused"], 1)
        self.assertGreaterEqual(s["costs"]["total"], 0.0)

    def test_a_refund_that_reverses_an_accrual_survives_float_noise(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 0.1},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 0.2},
                     {"kind": "cost.accrue", "project": "a", "machine": "m", "usd": -0.3}])
        self.assertEqual(s["costs"]["refused"], 0)
        self.assertAlmostEqual(s["costs"]["total"], 0.0, places=12)

    def test_a_line_over_the_length_cap_is_skipped_whole(self):
        pad = b'{"kind": "machine.report", "machine": "m", "load": 3, "pad": "' + b"x" * 70000 + b'"}\n'
        path = self._file(pad + b'{"kind": "machine.report", "machine": "m", "load": 4}\n')
        self.assertEqual(lm.read_events(path), [{"kind": "machine.report", "machine": "m", "load": 4}])

    def test_a_report_that_carries_no_field_says_nothing(self):
        s = lm.fold([])
        lm.apply(s, {"kind": "machine.report", "machine": "ghost"})
        self.assertNotIn("ghost", s["machines"])
        self.assertEqual(s["ignored"], 1)

    def test_a_timeline_longer_than_the_kit_keeps_the_latest_stages(self):
        evs = [{"kind": "lane.new", "lane": "L1", "project": "p", "machine": "m", "stage": "brief", "ts": "10:00"}]
        evs += [{"kind": "lane.stage", "lane": "L1", "stage": "review" if i % 2 else "fix", "ts": f"11:{i:02d}"}
                for i in range(40)]
        tiles = by_title(lm.panels(lm.fold(evs), "lane", "L1"))["TIMELINE"]["data"]["tiles"]
        self.assertEqual(len(tiles), 36)
        self.assertEqual(tiles[0]["label"], "+6 earlier")  # 41 stages: the oldest six are folded into one tile
        self.assertEqual(tiles[-1]["label"], "review 11:39")

    def test_a_stamp_with_no_clock_labels_the_stage_alone(self):
        s = lm.fold([{"kind": "lane.new", "lane": "L1", "project": "p", "machine": "m", "stage": "brief",
                      "ts": "2026-12-07"},
                     {"kind": "lane.stage", "lane": "L1", "stage": "build", "ts": 1733569200}])
        labels = [t["label"] for t in by_title(lm.panels(s, "lane", "L1"))["TIMELINE"]["data"]["tiles"]]
        self.assertEqual(labels, ["brief", "build"])

    def test_a_panel_edit_on_a_spec_with_a_non_dict_panel_is_a_value_error(self):
        spec = {"name": "x", "title": "t", "style": "board", "panels": ["x"]}
        with self.assertRaises(ValueError):
            lm.remove_panel(spec, "T")
        with self.assertRaises(ValueError):
            lm.replace_panel(spec, "T", {"kind": "tiles", "title": "T", "data": {}})

    def test_a_change_with_an_unknown_kind_is_refused_as_an_add_is(self):
        spec = lm.spec(lm.fold(events()), "org")
        with self.assertRaises(ValueError) as cm:
            lm.replace_panel(spec, "MACHINES", {"kind": "hologram", "title": "X", "data": {}})
        self.assertIn("hologram", str(cm.exception))

    def test_a_page_that_cannot_be_read_is_a_500_not_a_crash(self):
        with mock.patch.object(lm, "WEB", "/nonexistent-map-dir"):
            status, _, body = lm.route(lm.fold(events()), {"zoom": "org"})
        self.assertEqual(status, 500)
        self.assertIn("unavailable", body)

    def test_a_train_keeps_its_latest_gates(self):
        s = lm.fold([{"kind": "train.gate", "train": "t", "gate": f"g{i}", "result": "pass"} for i in range(40)])
        self.assertEqual(len(s["trains"]["t"]["gates"]), lm.GATES_KEPT)
        self.assertEqual(s["trains"]["t"]["gates"][-1]["gate"], "g39")


class FactoryMapEditsServed(MapCase):
    """An agent's panel edit is kept in the hub's state, so the page and the poll the server hands out show it."""

    SERVICES = {"kind": "tiles", "title": "SERVICES", "data": {"tiles": [{"label": "api", "state": "ok"}]}}

    def test_an_agent_add_reaches_the_served_poll_and_page(self):
        s = lm.fold(events())
        lm.edit(s, "org", None, ("extend", self.SERVICES))
        self.assertIn("SERVICES", lm.route(s, {"format": "svg"})[2])
        self.assertIn("SERVICES", lm.route(s, {})[2])

    def test_a_short_or_empty_edit_is_a_value_error_not_an_index_error(self):
        s = lm.fold(events())
        for op in [(), ("extend",), ("replace", "MACHINES"), ("remove",)]:
            with self.assertRaises(ValueError):
                lm.edit(s, "org", None, op)
        self.assertEqual(s.get("edits", {}).get("org:", []), [])

    def test_a_kept_edit_does_not_follow_the_callers_later_changes(self):
        s = lm.fold(events())
        panel = copy.deepcopy(self.SERVICES)
        lm.edit(s, "org", None, ("extend", panel))
        panel["title"] = "CHANGED AFTER"
        titles = [p["title"] for p in lm.spec(s, "org")["panels"]]
        self.assertIn("SERVICES", titles)
        self.assertNotIn("CHANGED AFTER", titles)

    def test_an_edit_survives_live_events(self):
        s = lm.fold(events())
        lm.edit(s, "org", None, ("extend", self.SERVICES))
        lm.apply(s, {"ts": "2026-12-07T10:07:00Z", "kind": "cost.accrue", "project": "tools", "machine": "build-b", "usd": 1.0})
        self.assertIn("SERVICES", lm.route(s, {"format": "svg"})[2])

    def test_a_change_and_a_removal_reach_the_served_map(self):
        s = lm.fold(events())
        buildc = {"kind": "tiles", "title": "BUILDC", "data": {"tiles": [{"label": "zz", "state": "ok"}]}}
        lm.edit(s, "org", None, ("replace", "MACHINES", buildc))
        lm.edit(s, "org", None, ("remove", "WORKERS"))
        titles = [p["title"] for p in lm.spec(s, "org")["panels"]]
        self.assertIn("BUILDC", titles)
        self.assertNotIn("MACHINES", titles)
        self.assertNotIn("WORKERS", titles)

    def test_an_edit_is_for_its_own_level_only(self):
        s = lm.fold(events())
        lm.edit(s, "org", None, ("extend", self.SERVICES))
        self.assertNotIn("SERVICES", lm.route(s, {"zoom": "machine", "focus": "build-b", "format": "svg"})[2])

    def test_a_refused_edit_raises_and_is_not_kept(self):
        s = lm.fold(events())
        with self.assertRaises(ValueError):
            lm.edit(s, "org", None, ("extend", {"kind": "hologram", "title": "X", "data": {}}))
        with self.assertRaises(ValueError):
            lm.edit(s, "org", None, ("remove", "NOPE"))
        self.assertNotIn("X", [p["title"] for p in lm.spec(s, "org")["panels"]])
        self.assertEqual(s["edits"], {})


class FactoryMapStreamAndFocus(MapCase):
    def test_a_stream_not_recorded_yet_reads_as_no_events(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        self.assertEqual(lm.read_events(os.path.join(d, "events.jsonl")), [])

    def test_a_zoom_with_no_focus_says_it_needs_a_name(self):
        s = lm.fold(events())
        with self.assertRaises(ValueError) as cm:
            lm.panels(s, "machine", None)
        self.assertEqual(str(cm.exception), "a machine zoom needs a machine name as its focus")


class FactoryMapCostUnrounded(MapCase):
    def test_each_small_accrual_is_added_unrounded(self):
        s = lm.fold([{"kind": "cost.accrue", "project": "a", "machine": "m", "usd": 4e-7} for _ in range(3)])
        self.assertAlmostEqual(s["costs"]["total"], 1.2e-6, places=12)
        self.assertAlmostEqual(s["costs"]["gross"], 1.2e-6, places=12)
        self.assertAlmostEqual(s["costs"]["projects"]["a"], 1.2e-6, places=12)


class FactoryMapTree(MapCase):
    """T-10619: the work tree. A request holds its tasks, a task its lanes, a lane its commits and train, and the trunk
    stands beside them; at(events, n) replays the first n events so a scrubber can show an earlier cut."""
    EV = [{"ts": "2026-01-01T00:00:00Z", "kind": "lane.new", "lane": "a", "task": "T-1", "project": "p", "machine": "m", "stage": "plan"},
          {"ts": "2026-01-01T00:01:00Z", "kind": "lane.stage", "lane": "a", "stage": "build"},
          {"ts": "2026-01-01T00:02:00Z", "kind": "lane.commit", "lane": "a", "sha": "0123abc", "subject": "T-1: first"},
          {"ts": "2026-01-01T00:03:00Z", "kind": "lane.new", "lane": "b", "task": "T-1", "project": "p", "machine": "m", "stage": "build"},
          {"ts": "2026-01-01T00:04:00Z", "kind": "lane.stage", "lane": "a", "stage": "train", "train": "tr-1"},
          {"ts": "2026-01-01T00:05:00Z", "kind": "train.gate", "train": "tr-1", "gate": "tests", "result": "pass"},
          {"ts": "2026-01-01T00:06:00Z", "kind": "lane.land", "lane": "a"},
          {"ts": "2026-01-01T00:07:00Z", "kind": "lane.new", "lane": "c", "task": "T-2", "project": "p", "machine": "m", "stage": "brief"}]

    def test_an_empty_stream_is_a_request_with_nothing_under_it_and_a_trunk(self):
        t = lm.tree(lm.fold([]))
        self.assertEqual(t["root"]["kind"], "request")
        self.assertEqual(t["root"]["children"], [])
        self.assertEqual(t["trunk"]["kind"], "trunk")
        self.assertEqual(t["counts"], {"tasks": 0, "lanes": 0, "commits": 0, "trains": 0})

    def test_the_tree_nests_request_task_lane_commit_and_train_with_a_state_each(self):
        t = lm.tree(lm.fold(self.EV))
        tasks = {n["id"]: n for n in t["root"]["children"]}
        self.assertEqual(sorted(tasks), ["T-1", "T-2"])
        self.assertTrue(all(n["kind"] == "task" for n in tasks.values()))
        lanes = {n["id"]: n for n in tasks["T-1"]["children"]}
        self.assertEqual(sorted(lanes), ["a", "b"])
        a = lanes["a"]
        self.assertEqual((a["kind"], a["state"], a["stage"]), ("lane", "landed", "land"))
        kinds = [c["kind"] for c in a["children"]]
        self.assertEqual(kinds, ["commit", "train"])
        self.assertEqual(a["children"][0]["id"], "0123abc")
        self.assertEqual(a["children"][1]["id"], "tr-1")
        self.assertEqual(a["children"][1]["gates"], [{"gate": "tests", "result": "pass"}])
        self.assertEqual(lanes["b"]["state"], "running")
        self.assertEqual(tasks["T-1"]["state"], "running", "a task with an open lane is running")
        self.assertEqual(tasks["T-2"]["state"], "queued")
        self.assertEqual(t["counts"], {"tasks": 2, "lanes": 3, "commits": 1, "trains": 1})
        self.assertEqual(t["trunk"]["landed"], ["a"])

    def test_every_node_state_is_a_known_colour_class(self):
        t = lm.tree(lm.fold(self.EV))
        seen = set()

        def walk(n):
            seen.add(n["state"])
            for c in n.get("children", []):
                walk(c)
        walk(t["root"])
        self.assertLessEqual(seen, set(lm.TREE_STATES))

    def test_a_prefix_replay_shows_a_lane_not_yet_landed_at_an_early_cut(self):
        self.assertFalse(lm.at(self.EV, 6)["lanes"]["a"]["landed"])
        self.assertTrue(lm.at(self.EV, 7)["lanes"]["a"]["landed"])
        self.assertEqual(lm.at(self.EV, 0)["lanes"], {})
        self.assertEqual(lm.at(self.EV, 10 ** 9)["lanes"].keys(), lm.fold(self.EV)["lanes"].keys())
        for bad in (-1, "x", None, 1.5):
            self.assertEqual(lm.at(self.EV, bad)["lanes"], {}, bad)

    def test_a_commit_is_kept_per_lane_in_order_and_a_bad_one_is_ignored(self):
        s = lm.fold([{"kind": "lane.new", "lane": "a", "stage": "build"},
                     {"kind": "lane.commit", "lane": "a", "sha": "abc1234", "subject": "one"},
                     {"kind": "lane.commit", "lane": "a", "sha": "def5678"},
                     {"kind": "lane.commit", "lane": "nope", "sha": "abc1234"},
                     {"kind": "lane.commit", "lane": "a", "sha": "not a sha"},
                     {"kind": "lane.commit", "lane": "a"}])
        self.assertEqual([c["sha"] for c in s["lanes"]["a"]["commits"]], ["abc1234", "def5678"])
        self.assertEqual(s["ignored"], 3)

    def test_a_lane_keeps_its_latest_commits_only(self):
        s = lm.fold([{"kind": "lane.new", "lane": "a", "stage": "build"}] +
                    [{"kind": "lane.commit", "lane": "a", "sha": "%07x" % i} for i in range(lm.COMMITS_KEPT + 5)])
        self.assertEqual(len(s["lanes"]["a"]["commits"]), lm.COMMITS_KEPT)
        self.assertEqual(s["lanes"]["a"]["commits"][-1]["sha"], "%07x" % (lm.COMMITS_KEPT + 4))

    def test_the_tree_is_json_and_bounded_for_a_huge_stream(self):
        evs = [{"kind": "lane.new", "lane": "l%d" % i, "task": "T-%d" % (i % 400), "stage": "build"} for i in range(3000)]
        t = lm.tree(lm.fold(evs))
        json.dumps(t)
        self.assertLessEqual(len(t["root"]["children"]), lm.TREE_TASKS)
        self.assertEqual(t["counts"]["tasks"], 400, "the count is the whole, the drawing is the cut")
        self.assertTrue(t["cut"])


class FactoryMapChange(MapCase):
    """T-10618: the page of one change (task, lane, commit, train) from the recorded lane events: its diff, gates, and the
    evidence, findings and tests noted on its lanes."""
    DIFF = "diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1,2 +1,2 @@\n a = 1\n-b = 2\n+b = 3\n"
    EV = [{"ts": "2026-01-01T00:00:00Z", "kind": "lane.new", "lane": "a", "task": "T-1", "project": "p", "machine": "m", "stage": "build"},
          {"ts": "2026-01-01T00:01:00Z", "kind": "lane.commit", "lane": "a", "sha": "0123abcdef", "subject": "T-1: first", "diff": DIFF},
          {"ts": "2026-01-01T00:02:00Z", "kind": "lane.commit", "lane": "a", "sha": "9999999", "subject": "T-1: second"},
          {"ts": "2026-01-01T00:03:00Z", "kind": "lane.note", "lane": "a", "note": "test", "text": "test_x green", "result": "pass"},
          {"ts": "2026-01-01T00:03:30Z", "kind": "lane.note", "lane": "a", "note": "finding", "text": "naming nit", "result": "open"},
          {"ts": "2026-01-01T00:04:00Z", "kind": "lane.stage", "lane": "a", "stage": "train", "train": "tr-1"},
          {"ts": "2026-01-01T00:05:00Z", "kind": "train.gate", "train": "tr-1", "gate": "tests", "result": "pass"},
          {"ts": "2026-01-01T00:06:00Z", "kind": "lane.new", "lane": "b", "task": "T-2", "project": "p", "machine": "m", "stage": "build"}]

    def test_a_commit_page_holds_its_diff_and_its_place_in_the_tree(self):
        c = lm.change(self.EV, "commit", "0123abc")  # a 7 character prefix finds it
        self.assertEqual((c["kind"], c["id"], c["label"]), ("commit", "0123abcdef", "0123abc"))
        self.assertEqual([x["kind"] for x in c["crumbs"]], ["task", "lane"])
        self.assertEqual(len(c["commits"]), 1)
        self.assertEqual(c["commits"][0]["diff"], self.DIFF)
        self.assertEqual(c["commits"][0]["subject"], "T-1: first")

    def test_a_lane_page_lists_its_commits_with_diffs_and_notes_and_a_task_page_its_lanes(self):
        lane = lm.change(self.EV, "lane", "a")
        self.assertEqual([c["sha"] for c in lane["commits"]], ["0123abcdef", "9999999"])
        self.assertTrue(lane["commits"][0]["has_diff"])
        self.assertFalse(lane["commits"][1]["has_diff"], "a commit with no recorded diff says so, it does not invent one")
        self.assertEqual([(n["note"], n["result"]) for n in lane["notes"]], [("test", "pass"), ("finding", "open")])
        task = lm.change(self.EV, "task", "T-1")
        self.assertEqual([x["id"] for x in task["lanes"]], ["a"])
        self.assertNotIn("diff", task["commits"][0], "a task's list names its commits: the diff is one click on")
        self.assertEqual(len(task["notes"]), 2)

    def test_a_train_page_holds_its_gates_and_the_lanes_riding_it(self):
        t = lm.change(self.EV, "train", "tr-1")
        self.assertEqual(t["gates"], [{"gate": "tests", "result": "pass"}])
        self.assertEqual([x["id"] for x in t["lanes"]], ["a"])

    def test_an_unknown_change_or_kind_is_none_and_a_long_diff_is_cut_and_says_so(self):
        for kind, id_ in (("lane", "zz"), ("commit", "abc"), ("commit", "ffffffff"), ("nope", "a"), ("lane", ""), ("lane", None)):
            self.assertIsNone(lm.change(self.EV, kind, id_), (kind, id_))
        big = [self.EV[0], dict(self.EV[1], diff="+" * (lm.DIFF_CAP + 50))]
        c = lm.change(big, "commit", "0123abcdef")["commits"][0]
        self.assertEqual((len(c["diff"]), c["cut"]), (lm.DIFF_CAP, True))

    def test_the_tree_folds_no_diff_and_a_note_with_a_bad_kind_or_lane_is_ignored(self):
        s = lm.fold(lm.strip_diffs(self.EV))
        self.assertNotIn("diff", s["lanes"]["a"]["commits"][0])
        json.dumps(lm.tree(s))
        s = lm.fold([self.EV[0], {"kind": "lane.note", "lane": "a", "note": "gossip", "text": "x"},
                     {"kind": "lane.note", "lane": "zz", "note": "test", "text": "x"},
                     {"kind": "lane.note", "lane": "a", "note": "test", "text": ""}])
        self.assertEqual(s["lanes"]["a"].get("notes", []), [])
        self.assertEqual(s["ignored"], 3)


class FactoryMapNow(MapCase):
    """T-11284: what the online machines report now is drawn beside what the events recorded."""
    TITLES = ("SESSIONS", "AGENTS", "QUEUE", "REVIEWS", "JOBS", "BIG TASKS", "TESTS", "TEST CLASSES", "USAGE")

    def report(self):
        return {"sessions": [{"id": "s1", "project": "sampo", "task": "T-1", "model": "claude-opus-5", "context_pct": 91},
                             {"id": "s2", "project": "api", "task": None, "model": "claude-opus-5", "context_pct": 5}],
                "queue": [{"id": "T-2", "project": "sampo"}, {"id": "T-3", "project": "api"}],
                "jobs": [{"project": "sampo", "kind": "train", "elapsed": 600, "ratio": 1.9, "progress": {"done": 3, "total": 4}},
                         {"project": "api", "kind": "import", "elapsed": 600, "ratio": None, "progress": None}],
                "bigs": [{"project": "sampo", "id": "T-9", "done": 2, "total": 5, "wave": 2}],
                "tests": {"slots": 14, "used": 3, "private": 0, "green": 40, "failing": ["test_a.B"], "running": [{"class": "test_c", "on": "here"}]},
                "allowance": {"used": 42.4}, "spend_day": {"usd": 13.0, "cap": 100.0},
                "guard": {"refused": 4, "rules": [{"rule": "core", "n": 3}]}, "load": {"cpu": 61, "mem": 70, "disk": 12}}

    def test_a_huge_number_in_a_report_draws_a_full_tank_not_a_500(self):  # the second Factory reading
        r = self.report()
        r["jobs"][0]["progress"], r["jobs"][1]["progress"] = {"done": 1e308, "total": 1}, {"done": -1e308, "total": 1e-300}
        r.update(allowance={"used": 1e308}, spend_day={"usd": 1e308, "cap": 1e-300}, load={"cpu": 1e308, "mem": -1e308, "disk": 1e308},
                 tasks={"queued": 10 ** 308})
        full = lm.now(lm.fold(events()), [dict(r, machine="build-a")])
        self.assertEqual([t["value"] for t in by_title(lm.panels(full))["USAGE"]["data"]["tanks"]], [100, 100])
        self.assertEqual([t["label"] for t in by_title(lm.panels(full))["JOBS"]["data"]["tiles"]], ["train 100%", "import 0%"])
        self.assertEqual([full["machines"]["build-a"][k] for k in ("load", "mem", "disk", "queued")], [100, 0, 100, 2])
        for query in ({}, {"zoom": "machine", "focus": "build-a"}):
            self.assertEqual(lm.route(full, query)[0], 200, (query, lm.route(full, query)[2][:300]))

    def test_a_machine_says_nothing_of_another_machines_lane_or_train(self):  # the second Factory reading
        mine = [{"kind": "lane.new", "lane": "a", "machine": "m1", "stage": "build"},
                {"kind": "lane.commit", "lane": "a", "machine": "m1", "sha": "a" * 40, "diff": "+mine"},
                {"kind": "lane.stage", "lane": "a", "machine": "m1", "stage": "train", "train": "tr-1"},
                {"kind": "train.gate", "train": "tr-1", "machine": "m1", "gate": "tests", "result": "pass"}]
        theirs = [{"kind": "lane.commit", "lane": "a", "machine": "m2", "sha": "b" * 40},
                  {"kind": "lane.commit", "lane": "a", "machine": "m2", "sha": "a" * 40, "diff": "+theirs"},
                  {"kind": "lane.note", "lane": "a", "machine": "m2", "note": "finding", "text": "x"},
                  {"kind": "train.gate", "train": "tr-1", "machine": "m2", "gate": "tests", "result": "fail"}]
        s, diffs = lm.change_inputs(mine + theirs)
        self.assertEqual([c["sha"] for c in s["lanes"]["a"]["commits"]], ["a" * 40])
        self.assertEqual(diffs[("a", "a" * 40)][0], "+mine")
        self.assertNotIn("notes", s["lanes"]["a"])
        self.assertEqual(s["trains"]["tr-1"]["gates"], [{"gate": "tests", "result": "pass"}])
        self.assertEqual(s["ignored"], 4)
        # its own lane put on that train does not make the train its own, and its report's gate rows are its word too
        lm.apply(s, {"kind": "lane.new", "lane": "b", "machine": "m2", "stage": "build"})
        lm.apply(s, {"kind": "lane.stage", "lane": "b", "machine": "m2", "stage": "train", "train": "tr-1"})
        self.assertIsNone(s["lanes"]["b"].get("train"))
        full = lm.now(s, [{"machine": "m2", "gates": [{"train": "tr-1", "gate": "tests", "result": "fail", "machine": "m1"}]}])
        self.assertEqual(full["trains"]["tr-1"]["gates"], [{"gate": "tests", "result": "pass"}])
        full = lm.now(s, [{"machine": "m2", "gates": [{"train": "tr-9", "gate": "tests", "result": "fail"}]}])
        self.assertEqual((full["trains"]["tr-9"]["gates"][0]["result"], "tr-9" in s["train_owner"]), ("fail", False), "the shared fold is not changed")

    def test_each_level_draws_what_its_machines_report_now(self):
        s = lm.fold(events())
        lm.apply(s, {"kind": "lane.stage", "lane": "T-7001", "stage": "review"})
        lm.apply(s, {"kind": "lane.stage", "lane": "T-7001", "stage": "fix"})
        lm.apply(s, {"kind": "lane.stage", "lane": "T-7001", "stage": "review"})
        lm.apply(s, {"kind": "lane.note", "lane": "T-7001", "note": "finding", "text": "x"})
        full = lm.now(s, [dict(self.report(), machine="build-a")])
        self.assertFalse(s.get("now"), "the hub's shared state is not changed by one request")
        org = by_title(lm.panels(full))
        self.assertLessEqual(set(self.TITLES), set(org))
        tiles = {t: [(x["label"], x["state"]) for x in org[t]["data"]["tiles"]] for t in self.TITLES if t not in ("TESTS", "USAGE")}
        self.assertEqual(tiles["SESSIONS"], [("T-1", "warn"), ("api", "idle")])
        self.assertEqual(tiles["AGENTS"], [("2 opus-5", "busy")])
        self.assertEqual(tiles["QUEUE"], [("T-2", "idle"), ("T-3", "idle")])
        self.assertIn(("T-7001 round 3", "busy"), tiles["REVIEWS"])
        self.assertIn("1 open finding", org["REVIEWS"]["foot"])
        self.assertEqual(tiles["JOBS"], [("train 75%", "warn"), ("import 10 min", "busy")])
        self.assertEqual(tiles["BIG TASKS"], [("T-9 2/5", "busy")])
        self.assertEqual((org["TEST CLASSES"]["stat"], org["TEST CLASSES"]["foot"]), ("1 failing", "40 modules green"))
        self.assertEqual((org["TESTS"]["stat"], org["TESTS"]["foot"]), ("1 running", "3 of 14 local test slots in use"))
        self.assertEqual(tiles["TEST CLASSES"], [("a.B", "fail")])
        self.assertEqual([t["value"] for t in org["USAGE"]["data"]["tanks"]], [42, 13])  # the cap is 100 now (PUSHABLE): 13 of it
        load = by_title(lm.panels(full, "machine", "build-a"))["LOAD"]
        self.assertEqual((load["stat"], [t["value"] for t in load["data"]["tanks"]]), ("61%", [61, 70, 12]))
        self.assertNotEqual(s["machines"]["build-a"]["mem"], 70, "one request's report never lands in the shared state")
        project = by_title(lm.panels(full, "project", "sampo"))
        self.assertEqual([x["label"] for x in project["QUEUE"]["data"]["tiles"]], ["T-2"], "a project shows its own only")
        self.assertEqual([x["label"] for x in project["JOBS"]["data"]["tiles"]], ["train 75%"])
        self.assertEqual(by_title(lm.panels(full, "machine", "build-b"))["SESSIONS"]["empty"], "not reported yet")
        for zoom, focus in (("org", None), ("machine", "build-a"), ("machine", "build-b"), ("project", "sampo")):
            self.assertEqual(kit.check_spec(lm.spec(full, zoom, focus)), [], zoom)
            self.assertEqual(len(lm.panels(full, zoom, focus)) % lm.COLS[zoom], 0, zoom)
            ET.fromstring(lm.render(full, zoom, focus))

    def test_the_usage_panel_counts_assumed_money_apart(self):
        def usage(*days):
            full = lm.now(lm.empty(), [{"machine": f"m{i}", "spend_day": d} for i, d in enumerate(days)])
            self.assertEqual(kit.check_spec(lm.spec(full, "org", None)), [])
            ET.fromstring(lm.render(full, "org", None))
            got = by_title(lm.panels(full))["USAGE"]
            return got["stat"], got.get("foot", ""), [t["value"] for t in got["data"]["tanks"]]
        self.assertEqual(usage({"usd": 13.0, "cap": 100.0}), ("13.00 usd today", "", [13]), "none assumed, nothing said")
        said = "$8.00 assumed for runs that told no cost"
        self.assertEqual(usage({"usd": 13.0, "assumed": 8.0, "cap": 100.0}), ("5.00 usd today", said, [13]), "the cap counts both")
        self.assertEqual(usage({"usd": 6.0, "cap": 100.0}, {"usd": 13.0, "assumed": 8.0, "cap": 100.0}), ("5.00 usd today", said, [13]),
                         "the fullest reading, with its own assumed part")
        self.assertEqual(usage({"usd": 1e300, "assumed": 1e300, "cap": 1.0})[:2],
                         ("0.00 usd today", "$100,000,000.00 assumed for runs that told no cost"))
        self.assertEqual(usage({"usd": 13.0, "assumed": "x", "cap": 100.0})[1], "")

    def test_a_report_of_the_wrong_shape_draws_a_map_all_the_same(self):
        junk = {"sessions": [7, {"context_pct": "x"}], "queue": {}, "jobs": [{"progress": {"done": 1, "total": 0}, "elapsed": "z"}],
                "bigs": [{"done": -1, "total": None, "wave": "x"}], "tests": {"slots": 2, "used": "x", "failing": 9, "running": [3]},
                "allowance": {"used": "x"}, "spend_day": {"usd": 1.0, "cap": -5}, "guard": {"rules": [1]}}
        full = lm.now(lm.empty(), [dict(junk, machine="m"), dict(junk, machine=""), {"machine": None}])
        self.assertEqual(sorted(full["machines"]), ["m"])
        for zoom, focus in (("org", None), ("machine", "m")):
            self.assertEqual(kit.check_spec(lm.spec(full, zoom, focus)), [], zoom)

    def test_the_served_map_reads_the_report_a_machine_posted_and_not_an_offline_ones(self):
        from types import SimpleNamespace
        from sampo.factory import events as ev, machines, store as st, web
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = st.Store(os.path.join(tmp.name, "hub.db"))
        self.addCleanup(db.close)
        ev.ensure(db)
        clock = [1000.0]
        hub = machines.Machines(db, clock=lambda: clock[0])
        got = hub.enroll(hub.issue_enrollment("acme"), "box-a")
        mid, token = got["machine_id"], got["token"]
        hub.report(token, mid, dict(self.report(), lanes=[], tasks={}))
        ctx = SimpleNamespace(store=db, if_none_match=None)
        self.enterContext(mock.patch.object(web, "time", SimpleNamespace(time=lambda: clock[0])))
        sheet = web._map_sheet(ctx, {"org": "acme", "query": {}}, None)[1].body.decode()
        self.assertIn("train 75%", sheet)
        self.assertIn("T-9 2/5", sheet)
        self.assertNotIn("train 75%", web._map_sheet(ctx, {"org": "other", "query": {}}, None)[1].body.decode())
        clock[0] += 3600
        hub.list("acme")  # the sweep marks the silent machine offline
        self.assertNotIn("train 75%", web._map_sheet(ctx, {"org": "acme", "query": {}}, None)[1].body.decode())


class FactoryMapSheetEtag(MapCase):
    def test_a_poll_that_matches_the_etag_gets_304_and_a_moved_store_gets_the_sheet(self):  # T-13893
        from types import SimpleNamespace
        from sampo.factory import web
        version = [7]
        clock = [1000.0]
        ctx = SimpleNamespace(store=mock.Mock(read_version=lambda: version[0], query=lambda *a: [], query_apart=lambda *a: []), if_none_match=None)
        with mock.patch.object(web, "_latest", return_value=SimpleNamespace(state=lm.fold(events()))), \
                mock.patch.object(web, "time", SimpleNamespace(time=lambda: clock[0])):
            status, first = web._map_sheet(ctx, {"org": "acme", "query": {}}, None)
            self.assertEqual(status, 200)
            tag = dict(first.headers)["ETag"]
            ctx.if_none_match = tag
            status, again = web._map_sheet(ctx, {"org": "acme", "query": {}}, None)
            self.assertEqual((status, again.body), (304, b""), "the same store and query: nothing is rendered")
            clock[0] += 91  # T-11208: a machine that falls silent writes nothing, so the sheet is drawn again once a window
            self.assertEqual(web._map_sheet(ctx, {"org": "acme", "query": {}}, None)[0], 200)
            version[0] = 8
            status, moved = web._map_sheet(ctx, {"org": "acme", "query": {}}, None)
            self.assertEqual(status, 200, "a new store version is a new sheet")
            self.assertNotEqual(dict(moved.headers)["ETag"], tag)
            ctx.if_none_match = tag
            status, other = web._map_sheet(ctx, {"org": "acme", "query": {"scheme": "light"}}, None)
            self.assertEqual(status, 200, "another query is another sheet")
            self.assertNotEqual(dict(other.headers)["ETag"], dict(moved.headers)["ETag"])


if __name__ == "__main__":
    unittest.main()
