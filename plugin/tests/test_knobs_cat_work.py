"""T-10493: how a project's work runs, as settings. Each key reads and writes the store its verb keeps, an unset key gives the
code's own default, and a write that would loosen a gate or lift a filing budget is refused and names the verb."""
# map-links: plugin/lib/sampo/knobs/cat_work.py
import json
from unittest import mock

from helpers import SampoTestCase

from sampo import core as c
from sampo import cpu, lanes, serve, triggers
from sampo.knobs import cat_work
from sampo.knobs import layers as L


class WorkSettings(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def set(self, key, value):
        L.set("project", key, value, p=self.p.slug)

    def value(self, key):
        got = L.resolve(key, p=self.p.slug)
        return got.value, got.layer

    def test_defaults_are_the_codes_own_and_nothing_set_changes_nothing(self):
        self.assertEqual((cat_work.BUILDERS, cat_work.BUILDERS_MAX, cat_work.CPU_GOAL),
                         (lanes.BUILDERS, lanes.BUILDERS_MAX, cpu.GOAL))
        for k in cat_work.KNOBS:
            self.assertEqual(self.value(k.key), (k.default, "default"), k.key)
            self.assertIn(k.key, cat_work.PROJECT_ADAPTERS)

    def test_a_setting_and_its_verb_read_the_same_store(self):
        self.set("lanes.builders", 5)
        self.assertEqual(json.loads(self.fm("lane", "max", "--json").stdout)["builders"], 5)
        self.fm("lane", "max", "auto")
        self.assertEqual(self.value("lanes.builders"), (cat_work.BUILDERS, "default"), "auto is a mode, not a number")
        self.set("route.run_s", "haiku")
        self.set("route.run_l", "opus")
        self.assertEqual(serve._models(self.p, type("A", (), {"models": None})()), {"S": "haiku", "L": "opus"})
        L.unset("project", "route.run_s", p=self.p.slug)
        self.assertEqual(self.value("route.run_s"), ("", "default"))
        self.assertEqual(self.value("route.run_l"), ("opus", "project"), "one tier's route leaves the others alone")
        with self.assertRaises(L.Refused):
            self.set("route.run_m", "sonnet; rm")
        self.set("cpu.goal", 25)
        self.assertEqual(cpu.goal(self.p), 25.0)
        self.set("lanes.review_by", "lead")
        from sampo import lanedrive
        self.assertTrue(lanedrive.lead_mode(self.p))
        shown = self.fm("config", "get", "cpu.goal", "--json").stdout
        self.assertIn("25", shown)

    def test_orders_and_the_notify_command_are_shown_and_left_to_their_verbs(self):
        self.fm("orders", "add", "--every", "1d", "read the logs")
        self.assertEqual((list(self.value("orders.standing")[0]), self.value("orders.standing")[1]), (["1 every 1d"], "project"))
        with self.assertRaisesRegex(L.Refused, "sampo orders"):
            self.set("orders.standing", "2 every 1h")
        c.update_meta(self.p, notify="notify-send hidden-words")
        self.assertEqual(self.value("notify.command"), (True, "project"))
        self.assertNotIn("hidden-words", self.fm("config", "list").stdout)

    def test_the_pace_and_the_cargo_cap_are_in_the_catalogue(self):  # T-11205
        with self.assertRaisesRegex(L.Refused, "sampo drive --pace off"):
            self.set("drive.pace", False)
        c.update_meta(self.p, pace_drops=False)
        self.assertEqual(self.value("drive.pace"), (False, "project"))
        self.set("drive.pace", True)
        self.assertIs(c.read_meta(self.p)["pace_drops"], True)
        self.assertEqual(self.value("lanes.cargo_cache_cap"), ("", "default"))
        with mock.patch.dict("os.environ", FOREMAN_CARGO_CAP_BYTES="35000000000"):
            self.assertEqual(self.value("lanes.cargo_cache_cap"), ("35 GB", "project"))
        with self.assertRaisesRegex(L.Refused, "SAMPO_CARGO_CAP_BYTES"):
            self.set("lanes.cargo_cache_cap", "50 GB")

    def test_a_loosening_is_refused_and_names_its_verb(self):
        with self.assertRaisesRegex(L.Refused, "sampo lane mode live"):
            self.set("lanes.landing_gate", "live")
        c.update_meta(self.p, train_mode="live")
        self.set("lanes.landing_gate", "gated")
        self.assertEqual(self.value("lanes.landing_gate"), ("gated", "project"))
        with self.assertRaisesRegex(L.Refused, "sampo localruns --agreement"):
            self.set("review.local_first", True)
        self.set("triggers.discovered_a_day", "10")
        self.assertEqual(triggers.row(self.p, "discovered")["budget"], 10)
        self.set("triggers.discovered_a_day", "4")
        for value in ("11", "unlimited", "0"):
            with self.assertRaises(L.Refused, msg=value):
                self.set("triggers.discovered_a_day", value)
        with self.assertRaisesRegex(L.Refused, "sampo triggers set discovered"):
            L.unset("project", "triggers.discovered_a_day", p=self.p.slug)
        self.assertEqual(self.value("triggers.discovered_a_day"), ("4", "project"))
