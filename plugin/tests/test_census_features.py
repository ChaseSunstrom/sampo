"""T-10345 (concern K-EA50EA, why Smith is not used by Claude): the outcomes census has a feature level. plugin/data/
features.json lists each named product feature with its switch and default, its harnesses, how a Claude Code session
reaches it and the census keys that count as real use; the census prints one verdict per feature and files one capture
per gap, once."""
import contextlib
import io
import json
import os
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import outcomes

REQUIRED = ("name", "built", "switch", "default", "harnesses", "reach", "headless", "used", "action")


def feat(**kw):
    row = {"name": "Thing", "built": True, "switch": {"kind": "env", "name": "FOREMAN_TEST_THING"}, "default": "off",
           "harnesses": ["claude_code", "smith"], "reach": "a Claude session runs `sampo thing`", "headless": "",
           "used": ["verb:thing"], "action": "turn it on or retire it"}
    row.update(kw)
    return row


class CensusFeatures(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.env = mock.patch.dict(os.environ, {"FOREMAN_TEST_THING": ""})
        self.env.start()
        self.addCleanup(self.env.stop)

    def table(self, **rows):
        path = os.path.join(self.tmp, "features.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"features": rows}, f)
        patcher = mock.patch.object(outcomes, "FEATURES", path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def verdicts(self, used=None):
        return {i["name"]: i for i in outcomes.feature_items(self.p, used or {})}

    def test_a_feature_off_by_default_reads_opt_in_off_and_names_its_switch(self):
        self.table(thing=feat())
        item = self.verdicts()["thing"]
        self.assertEqual(item["verdict"], "opt-in, off")
        self.assertEqual(item["flag"], "opt-in, off")
        self.assertIn("FOREMAN_TEST_THING", item["switch"])
        self.assertEqual(item["action"], "turn it on or retire it")

    def test_the_switch_set_makes_it_on_and_a_fired_used_key_reads_used(self):
        self.table(thing=feat())
        with mock.patch.dict(os.environ, {"FOREMAN_TEST_THING": "1"}):
            self.assertEqual(self.verdicts()["thing"]["verdict"], "on, unused")
            item = self.verdicts({"verb:thing": [("s1", "2026-12-01T00:00:00Z")] * 3})["thing"]
        self.assertEqual((item["verdict"], item["flag"], item["used"]), ("used", "", 3))

    def test_a_used_key_does_not_hide_a_switch_that_is_off(self):
        self.table(thing=feat())
        item = self.verdicts({"verb:thing": [("s1", "2026-12-01T00:00:00Z")]})["thing"]  # a status run, the switch still off
        self.assertEqual(item["verdict"], "opt-in, off")

    def test_a_default_on_feature_with_a_kill_switch_reads_off_only_when_killed(self):
        self.table(thing=feat(default="on", switch={"kind": "env", "name": "FOREMAN_TEST_THING", "off": "off"}))
        self.assertEqual(self.verdicts()["thing"]["verdict"], "on, unused")
        with mock.patch.dict(os.environ, {"FOREMAN_TEST_THING": " OFF "}):
            self.assertEqual(self.verdicts()["thing"]["verdict"], "opt-in, off")

    def test_a_project_switch_is_read_from_the_project_meta(self):
        self.table(thing=feat(switch={"kind": "meta", "name": "thing_on"}))
        self.assertEqual(self.verdicts()["thing"]["verdict"], "opt-in, off")
        with mock.patch.object(c, "read_meta", return_value={"thing_on": True}):
            self.assertEqual(self.verdicts()["thing"]["verdict"], "on, unused")

    def test_a_feature_with_no_claude_code_reach_reads_not_reachable_whatever_its_switch_says(self):
        self.table(thing=feat(reach="", default="on", switch={"kind": "none"}, used=["verb:thing"]))
        item = self.verdicts({"verb:thing": [("s1", "t")]})["thing"]
        self.assertEqual(item["verdict"], "not reachable from Claude Code")
        self.assertTrue(item["flag"])
        self.table(thing=feat(harnesses=["smith"], default="on", switch={"kind": "none"}))  # reach text, but no such harness
        self.assertEqual(self.verdicts()["thing"]["verdict"], "not reachable from Claude Code")

    def test_a_feature_that_is_not_built_reads_not_built(self):
        self.table(thing=feat(built=False, harnesses=[], reach="", used=[], switch={"kind": "none"}))
        self.assertEqual(self.verdicts()["thing"]["verdict"], "not built")

    def census_run(self, **kw):
        args = SimpleNamespace(census=True, capture=kw.get("capture", False), days=None, silent=False,
                               backfill=False, json=kw.get("json", True))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            outcomes.cmd_probes(args, self.p)
        return buf.getvalue()

    def only_features(self):
        """The runtime census with only the feature level (the rest of its items would share the capture cap)."""
        real = outcomes.feature_items
        patcher = mock.patch.object(outcomes, "_census_items", side_effect=lambda p, days: real(p, {}))
        patcher.start()
        self.addCleanup(patcher.stop)
        patcher = mock.patch.object(outcomes, "_unwired_items", return_value=[])
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_census_captures_file_one_capture_per_gap_and_none_twice(self):
        self.table(off=feat(), idle=feat(default="on", switch={"kind": "none"}, used=["verb:idle"]),
                   gone=feat(reach=""))
        self.only_features()
        first = json.loads(self.census_run(capture=True))["captured"]
        titles = sorted(b.title for b in c.load_briefs(self.p) if b.id in first)
        self.assertEqual(len(first), 3)  # off, gone and idle (on, unused): every row here is a gap
        self.assertTrue(all(t.startswith("Outcome census: feature ") for t in titles))
        self.assertIn("opt-in, off", " ".join(titles))
        self.assertIn("not reachable from Claude Code", " ".join(titles))
        self.assertEqual(json.loads(self.census_run(capture=True))["captured"], [])

    def test_a_used_feature_files_no_capture(self):
        self.table(fine=feat(default="on", switch={"kind": "none"}))
        real = outcomes.feature_items
        with mock.patch.object(outcomes, "_census_items",
                               side_effect=lambda p, days: real(p, {"verb:thing": [("s", "t")]})), \
                mock.patch.object(outcomes, "_unwired_items", return_value=[]):
            self.assertEqual(json.loads(self.census_run(capture=True))["captured"], [])

    def test_the_printed_census_has_one_feature_line_per_row_used_ones_included(self):
        self.table(off=feat(), fine=feat(default="on", switch={"kind": "none"}))
        real = outcomes.feature_items
        with mock.patch.object(outcomes, "_census_items",
                               side_effect=lambda p, days: real(p, {"verb:thing": [("s", "t")]})), \
                mock.patch.object(outcomes, "_unwired_items", return_value=[]):
            text = self.census_run(json=False)
        lines = [l for l in text.splitlines() if l.startswith("  feature ")]
        self.assertEqual(len(lines), 2)
        self.assertTrue(any(l.startswith("  feature off: opt-in, off") and "FOREMAN_TEST_THING" in l for l in lines))
        self.assertTrue(any(l.startswith("  feature fine: used") for l in lines))

    def test_the_real_table_parses_and_every_row_names_what_a_reader_needs(self):
        with open(os.path.join(c.PLUGIN_ROOT, "data", "features.json"), encoding="utf-8") as f:
            rows = json.load(f)["features"]
        for want in ("smith", "fleet", "bus", "machine", "sync", "organization"):
            self.assertIn(want, rows)
        for fid, row in rows.items():
            for key in REQUIRED:
                self.assertIn(key, row, f"{fid} lacks {key}")
            self.assertIn(row["default"], ("on", "off"), fid)
            self.assertIn(row["switch"].get("kind"), ("env", "meta", "none"), fid)
            if row["switch"]["kind"] != "none":
                self.assertTrue(row["switch"].get("name"), fid)
            self.assertTrue(set(row["harnesses"]) <= {"claude_code", "smith"}, fid)
            self.assertTrue(row["action"].strip(), fid)
            if row["built"]:
                self.assertTrue(row["used"], f"{fid} names no census key that counts as use")
                for key in row["used"]:
                    self.assertRegex(key, r"^(?:(verb|skill|playbook|night):[\w-]+|event:[\w.]+)$", fid)
        self.assertFalse(rows["organization"]["built"])
        self.assertEqual(rows["fleet"]["switch"]["name"], "FOREMAN_CLAIMS_REMOTE")
        self.assertEqual(rows["fleet"]["default"], "off")

    def test_the_real_table_gives_smith_and_fleet_a_verdict_in_a_live_census(self):
        with mock.patch.dict(os.environ, {"FOREMAN_CLAIMS_REMOTE": ""}):
            items = {i["name"]: i for i in outcomes.feature_items(self.p, {})}
        self.assertTrue(items["smith"]["verdict"])
        self.assertEqual(items["fleet"]["verdict"], "opt-in, off")
        self.assertEqual(items["organization"]["verdict"], "not built")
