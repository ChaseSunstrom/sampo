"""T-6731 #18. Follow a real registration through the graph, capture and doctor."""
# map-links: plugin/lib/sampo/outcomes.py plugin/lib/sampo/wired.py plugin/lib/sampo/doctor.py plugin/lib/sampo/night.py
import importlib
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase
from test_wired import VERB_FILES, build
from sampo import core as c, doctor, eco, outcomes, wired


class CensusRetired(unittest.TestCase):  # T-8343: eight functions nobody called: four are gone, four got a live caller
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.rows = wired.scan(c.PLUGIN_ROOT)  # one read of the real tree for the class

    def test_a_command_run_by_hand_is_no_wiring_task(self):  # T-15657: each was filed, and each is behind a working verb
        reach = {f"{r['module']}.{r['name']}": r["reach"] for r in self.rows if r["kind"] != "verb"}
        with mock.patch.object(wired, "scan_full", return_value=(self.rows, [])), \
                mock.patch.object(c, "load_briefs", return_value=[]), mock.patch.object(eco, "small_rows", return_value=[]):
            titles = {outcomes._census_key(t) for t in
                      outcomes.census_captures(None, outcomes._unwired_items(None), limit=len(self.rows))}
        for kind, name in (("function", "atlas.cmd"), ("function", "atlas.entries"), ("function", "atlas.find"),
                           ("function", "atlas.html"), ("verb", "budget.cmd_lift"), ("verb", "bus.cmd_lease")):
            with self.subTest(name=name):
                module, func = name.split(".")
                self.assertTrue(callable(getattr(importlib.import_module("sampo." + module), func)))
                self.assertIn(reach.get(name, "wired"), ("wired", "opt-in"), "no verb reaches it: dead code")
                self.assertNotIn(f"Outcome census: {kind} {name}", titles)

    def test_none_of_the_eight_is_without_a_caller(self):
        rows = {(r["module"], r["name"]) for r in self.rows}
        for name in ("artfill.clean_brief", "artfill.fill_slots", "artfill.load_briefs", "armpick.pick_arm",
                     "armpick.split_model", "budget.check_subagent", "bus.own_session", "callcards.remeasure"):
            with self.subTest(name=name):
                self.assertNotIn(tuple(name.split(".")), rows)


class Nightly(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_one_verb_one_capture_even_when_static_and_runtime_both_flag_it(self):
        plugin = os.path.join(self.repo, "plugin")
        build(plugin, VERB_FILES)
        scan = wired.scan_full
        verb = dict(kind="verb", name="hourly", exists=True, used=0, effective=None)
        with mock.patch.object(wired, "scan_full", side_effect=lambda _: scan(plugin)) as scans, \
                mock.patch.object(outcomes, "_census_items", side_effect=lambda *_: [verb.copy()]):
            outcomes.census(self.p, save=True)
            self.assertEqual(doctor.check_unwired([self.p]).status, "PASS")
            with open(os.path.join(plugin, "lib/sampo/cli.py"), "a", encoding="utf-8") as f:
                f.write("    add('hourly', lazy('sampo.look', 'cmd_look'))\n")
            items = outcomes.census(self.p, save=True)
            self.assertEqual(doctor.check_unwired([self.p]).status, "WARN")
            self.assertEqual(scans.call_count, 2)
        titles = [t for t in outcomes.census_captures(self.p, items) if "hourly" in t]
        self.assertEqual(len(titles), 1, titles)
        static, = [i for i in items if i.get("unwired") and "hourly" in i["name"]]
        self.assertEqual((static["kind"], static["name"]), ("verb", "hourly"))
        self.assertTrue(static["file"].endswith("cli.py"))
        self.fm("capture", "Outcome census: function cli.hourly is no caller on the default path")
        self.assertFalse([t for t in outcomes.census_captures(self.p, items) if "hourly" in t])

    def test_same_day_retries_cannot_rescan_or_file_another_ten(self):
        import contextlib
        import io
        import json
        from types import SimpleNamespace
        from sampo import budget, cli, night, orders, serve
        import test_census_night as cn

        def dispatch(argv, **kw):
            self.assertEqual(argv[2:], ["outcomes", "--census", "--capture"])
            cn.CensusNight.census_run(self, capture=True)
            return SimpleNamespace(returncode=0, stdout="", stderr="")

        def run(dry=False):
            args = SimpleNamespace(only=["census"], max_usd=0, dry_run=dry, json=True, project=None)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), mock.patch.object(night, "_LEASE", None, create=True):
                try:
                    night.cmd_night(args)
                finally:
                    if night._LEASE:
                        night._LEASE.close()
            return json.loads(buf.getvalue())

        job = cn.CensusNight.night_jobs(self, True)["census"]
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(orders, "run"), \
                mock.patch.object(night, "jobs", return_value=[("census", *job)]), \
                mock.patch.object(night, "_usage", return_value=(None, True)), \
                mock.patch.object(budget, "usage_high", return_value=False), mock.patch.object(serve, "beat"), \
                mock.patch.object(budget, "spent", return_value=(0, None)), \
                mock.patch.object(budget, "effective", return_value=({"day": 1}, None)), \
                mock.patch.object(night, "_child", side_effect=dispatch) as child, \
                mock.patch.object(outcomes, "_census_items", side_effect=lambda *_: []), \
                mock.patch.object(wired, "scan_full", return_value=([cn.row("mod", f"f{i}") for i in range(12)], [])) as scan:
            self.assertEqual(len(run(dry=True)["jobs"]), 1)
            child.assert_not_called()
            self.assertEqual(scan.call_count, 0)
            self.assertEqual(run()["ran"][0]["exit"], 0)
            again = run()
            child.assert_called_once()
            self.assertEqual(scan.call_count, 1)
            self.assertEqual(again["ran"], [])
            self.assertEqual(again["skipped"][0]["name"], "census")
            self.assertEqual(len(eco.small_rows(self.p)), 10)
            with mock.patch.object(c, "now", return_value="2099-05-04T01:02:03Z"):
                self.assertEqual(run()["ran"][0]["exit"], 0)
            self.assertEqual(child.call_count, 2)
            self.assertEqual(scan.call_count, 2)
            self.assertEqual(len({row["text"] for row in eco.small_rows(self.p)}), 12)
