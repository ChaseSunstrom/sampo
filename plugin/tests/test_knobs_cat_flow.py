"""T-10565 (k5 of T-10493): the model default and the nightly schedule. Each key is in the catalogue with its help line and
its default is the code's own; route.default reads models.json's default and refuses a write, and night.nightly_at is the
time night.units() writes into the timer, read-only: no layer sets it."""
import json
import os

from helpers import SampoTestCase

from sampo import core as c
from sampo import night
from sampo.knobs import layers as L
from sampo.knobs import registry as r

KEYS = ("route.default", "night.nightly_at")


class Catalogue(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.reg = r.Registry()
        r.load_catalog(self.reg)

    def test_every_key_is_registered_with_its_one_line_help(self):
        for key in KEYS:
            k = self.reg.get(key)
            self.assertTrue(k.doc.strip(), key)
            self.assertNotIn("\n", k.doc, key)

    def test_defaults_are_the_codes_own(self):
        self.assertEqual(self.reg.get("route.default").default, "", "empty: no default profile named")
        self.assertEqual(self.reg.get("night.nightly_at").default, "02:30")


class Adapters(SampoTestCase):
    """The layers path end to end: a read-only key refuses every write and reads the store it names."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.models = os.path.join(c.foreman_home(), "models.json")

    def _models(self, data):
        with open(self.models, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def test_route_default_is_models_json_default(self):
        self._models({"default": "claude-opus", "profiles": {}})
        self.assertEqual(L.resolve("route.default").value, "claude-opus")
        self.assertEqual(L.resolve("route.default").layer, "machine")

    def test_route_default_falls_back_to_the_code_default_without_a_file(self):
        self.assertFalse(os.path.exists(self.models))
        res = L.resolve("route.default")
        self.assertEqual(res.value, "")
        self.assertEqual(res.layer, "default")

    def test_route_default_refuses_every_write_and_leaves_models_json_alone(self):
        self._models({"default": "claude-opus", "profiles": {}})
        with self.assertRaises(L.Refused):
            L.set("machine", "route.default", "ollama")
        with self.assertRaises(L.Refused):
            L.unset("machine", "route.default")
        with open(self.models, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["default"], "claude-opus")

    def test_nightly_at_is_read_only_and_the_timer_carries_it(self):
        with self.assertRaises(L.Refused):
            L.set("machine", "night.nightly_at", "03:00")
        L.unset("machine", "night.nightly_at")  # nothing is stored, so an unset is a no-op (layers.unset), not a write
        self.assertEqual(L.resolve("night.nightly_at").value, "02:30")
        self.assertEqual(L.resolve("night.nightly_at").layer, "default")
        units = night._legacy_clock(self.p)  # T-5265: only the pair an older install wrote still has a clock of its own
        timer = units["foreman-night-%s.timer" % self.p.slug]
        self.assertIn("OnCalendar=*-*-* " + L.resolve("night.nightly_at").value, timer)
