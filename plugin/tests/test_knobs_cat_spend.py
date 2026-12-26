"""T-10564 (k3 of T-10493): the spend, autonomy, drive and pause settings. Each key is in the catalogue with its help line,
its default is the code's own, and a value set through the layers lands in the same file the existing verb writes
(budget.json, the machine profile's settings.json, the project's meta.json)."""
import json
import os
import time
from unittest import mock

from helpers import SampoTestCase

from sampo import budget as bud
from sampo import core as c
from sampo import profile
from sampo import risk
from sampo.knobs import layers as L
from sampo.knobs import registry as r

KEYS = ("budget.day", "budget.run", "budget.stop_percent", "budget.horizon", "autonomy.level", "drive.on", "risk.cap")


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
        self.assertEqual(self.reg.get("budget.day").default, bud.DEFAULTS["day"])
        self.assertEqual(self.reg.get("budget.run").default, bud.DEFAULTS["run"])
        self.assertEqual(self.reg.get("budget.stop_percent").default, bud.STOP_PERCENT)
        self.assertEqual(self.reg.get("risk.cap").default, risk.CAP)
        self.assertEqual(self.reg.get("drive.on").default, True)
        self.assertEqual(self.reg.get("autonomy.level").default, "standard")
        self.assertEqual(self.reg.get("budget.horizon").default, 0, "0 is no horizon")

    def test_values_are_checked_by_type_and_range(self):
        self.assertEqual(self.reg.validate("budget.day", "7.50"), 7.5)
        self.assertEqual(self.reg.validate("budget.stop_percent", "80"), 80)
        self.assertEqual(self.reg.validate("autonomy.level", "full"), "full")
        with self.assertRaises(r.BadValue) as cm:
            self.reg.validate("budget.day", "nan")
        self.assertIn("budget.day", str(cm.exception))
        for bad in (0, 101):
            with self.assertRaises(r.BadValue, msg=str(bad)):
                self.reg.validate("budget.stop_percent", bad)
        with self.assertRaises(r.BadValue):  # review finding: an overflowing number is a refusal, not an OverflowError
            self.reg.validate("budget.day", 10 ** 400)
        with self.assertRaises(r.BadValue) as cm:
            self.reg.validate("autonomy.level", "auto")
        self.assertIn("autonomy.level", str(cm.exception))


class Adapters(SampoTestCase):
    """The layers verb path, end to end: L.set writes through each key's adapter to the file the verb writes."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def _caps(self, day, run):  # budget.json as a verb leaves it: written here, so the layer's test starts from it
        c.write_atomic(bud._path("budget.json"), json.dumps({"day": day, "run": run}))

    def test_budget_day_and_run_are_budget_json(self):
        self._caps(100.0, 100.0)  # the layers only lower a cap: a raise is the verb's, with --because
        L.set("machine", "budget.day", 7.5)
        L.set("machine", "budget.run", 2.0)
        self.assertEqual(bud.caps()["day"], 7.5)
        self.assertEqual(bud.caps()["run"], 2.0)
        with open(bud._path("budget.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["day"], 7.5)
        bud.set_caps(day=9.0)  # the existing verb's write is what the layer reads back
        self.assertEqual(L.resolve("budget.day").value, 9.0)

    def test_setting_one_cap_writes_only_that_field(self):
        # review finding: set_caps wrote both caps, so budget.run was stored at its current value
        self._caps(100.0, 100.0)
        L.set("machine", "budget.day", 7.5)
        self.assertEqual(bud._raw(), {"day": 7.5, "run": 100.0})

    def test_a_layer_cannot_raise_a_cap(self):
        # the verb's rule (budget.py): a raised cap needs --because and is recorded as a costly decision
        self._caps(1.0, 1.0)
        with self.assertRaises(L.Refused):
            L.set("machine", "budget.day", 50.0)
        self.assertEqual(bud._raw()["day"], 1.0)

    def test_a_layer_unset_cannot_lift_a_lowered_cap(self):
        self._caps(bud.DEFAULTS["day"] / 2, 100.0)
        with self.assertRaises(L.Refused):
            L.unset("machine", "budget.day")
        self.assertEqual(bud._raw()["day"], bud.DEFAULTS["day"] / 2)

    def test_budget_horizon_is_the_until_in_budget_json(self):
        at = int(time.time()) + 3600
        L.set("machine", "budget.horizon", at)
        self.assertEqual(bud.horizon(), float(at))
        L.unset("machine", "budget.horizon")
        self.assertIsNone(bud.horizon())
        self.assertEqual(L.resolve("budget.horizon").value, 0)

    def test_autonomy_standing_is_the_profile_settings_file(self):
        L.set("machine", "autonomy.level", "full")
        self.assertEqual(profile.standing_autonomy(), "full")
        self.assertEqual(self.fm_json("autonomy")["standing"], "full")
        self.fm("autonomy", "standard", "--standing")
        self.assertEqual(L.resolve("autonomy.level").value, "standard")

    def test_autonomy_project_is_the_meta_key_the_verb_writes(self):
        L.set("project", "autonomy.level", "full", p=self.p.slug)
        self.assertEqual(c.read_meta(self.p)["autonomy"], "full")
        self.assertEqual(L.resolve("autonomy.level", p=self.p.slug).value, "full")

    def test_drive_is_the_meta_drive_key(self):
        L.set("project", "drive.on", False, p=self.p.slug)
        self.assertIs(c.read_meta(self.p)["drive"], False)
        self.assertIs(L.resolve("drive.on", p=self.p.slug).value, False)

    def test_invalid_project_metadata_blocks_settings_changes_without_rewriting_it(self):
        path = os.path.join(self.p.dir, "meta.json")
        with open(path, encoding="utf-8") as f:
            original = f.read()
        self.addCleanup(c.write_atomic, path, original)
        for text in ('["private-marker"]', "null", "0", "[" * 4000):
            with self.subTest(length=len(text)):
                c.write_atomic(path, text)
                with self.assertRaises(c.CorruptState) as denied:
                    c.read_meta(self.p)
                self.assertNotIn("private-marker", str(denied.exception))
                self.assertIsNone(c.project_by_slug(self.p.slug))
                with self.assertRaisesRegex(L.Refused, "project"):
                    L.set("project", "budget.stop_percent", 50, p=self.p.slug)
                with open(path, encoding="utf-8") as f:
                    self.assertEqual(f.read(), text)

    def test_a_layer_cannot_raise_the_usage_stop(self):
        bud.set_stop_percent(70, self.p)
        with self.assertRaises(L.Refused):
            L.set("project", "budget.stop_percent", 90, p=self.p.slug)
        self.assertEqual(bud.stop_percent(self.p), 70)

    def test_standing_unset_keeps_the_profile_file_owner_only(self):
        L.set("machine", "autonomy.level", "full")
        os.chmod(profile.settings_path(), 0o600)
        L.unset("machine", "autonomy.level")
        self.assertIsNone(profile.standing_autonomy())
        self.assertEqual(os.stat(profile.settings_path()).st_mode & 0o777, 0o600)

    def test_stop_percent_is_the_meta_usage_stop_and_unsets_to_the_default(self):
        bud.set_stop_percent(100, self.p)  # the layers only lower a stop: down to the default, then unset from there
        L.set("project", "budget.stop_percent", bud.STOP_PERCENT, p=self.p.slug)
        self.assertEqual(c.read_meta(self.p)["usage_stop"], bud.STOP_PERCENT)
        self.assertEqual(bud.stop_percent(self.p), bud.STOP_PERCENT)
        L.unset("project", "budget.stop_percent", p=self.p.slug)
        self.assertNotIn("usage_stop", c.read_meta(self.p))
        self.assertEqual(L.resolve("budget.stop_percent", p=self.p.slug).value, bud.STOP_PERCENT)

    def test_lower_risk_cannot_be_raised_even_by_unset(self):
        L.set("project", "risk.cap", 2, p=self.p.slug)
        with self.assertRaisesRegex(L.Refused, "sampo risk set"):
            L.set("project", "risk.cap", 4, p=self.p.slug)
        with self.assertRaisesRegex(L.Refused, "sampo risk set"):
            L.unset("project", "risk.cap", p=self.p.slug)
        self.assertEqual(risk.cap(self.p), 2)

    def test_project_preview_skips_raises_before_any_write(self):
        from sampo.knobs import presets
        L.set("project", "risk.cap", 1, p=self.p.slug)
        bud.set_stop_percent(45, self.p)
        preview = presets.apply("frugal", "project", p=self.p.slug, dry_run=True)
        applied = presets.apply("frugal", "project", p=self.p.slug)
        for run in (preview, applied):
            skipped = {r["key"] for r in run["rows"] if r["status"] == "skipped"}
            self.assertEqual(skipped, {"risk.cap", "budget.stop_percent"})
        self.assertEqual((risk.cap(self.p), bud.stop_percent(self.p)), (1, 45))

    def test_undo_checks_cap_before_restoring_other_rows(self):
        from sampo.knobs import history
        batch = {"batch": "lower-and-pause"}
        L.set("project", "risk.cap", 1, p=self.p.slug, extra=batch)
        L.set("project", "drive.on", False, p=self.p.slug, extra=batch)
        with self.assertRaisesRegex(L.Refused, "sampo risk set"):
            history.undo()
        self.assertIs(c.read_meta(self.p)["drive"], False)
        self.assertEqual(risk.cap(self.p), 1)

    def test_config_never_overwrites_unreadable_budget(self):
        path = bud._path("budget.json")
        with open(path, "w") as f:
            f.write('{"day": 2')
        for key, value in (("budget.run", 1), ("budget.horizon", 20)):
            with self.assertRaisesRegex(L.Refused, "budget.json"):
                L.set("machine", key, value)
        with open(path) as f:
            self.assertEqual(f.read(), '{"day": 2')

    def test_machine_updates_use_one_bounded_lock(self):
        path = bud._path("budget.json")
        self._caps(8, 2)
        wait = c.lock_wait

        def busy_budget(name, timeout):
            if name == path + ".lock":
                return None
            return wait(name, timeout)

        with mock.patch.object(c, "lock_wait", side_effect=busy_budget) as lock:
            with self.assertRaisesRegex(bud.BudgetError, "locked"):
                bud.set_caps(run=1)
            with self.assertRaisesRegex(L.Refused, "locked"):
                L.set("machine", "budget.day", 5)
            with self.assertRaisesRegex(L.Refused, "locked"):
                L.set("machine", "budget.horizon", 60)
        budget = mock.call(path + ".lock", 5.0)
        pins = mock.call(L._config("pins.json.lock"), 5.0)
        self.assertEqual(lock.call_args_list, [budget, pins, budget, pins, budget])
        self.assertEqual(bud._raw(), {"day": 8, "run": 2})

    def test_legacy_numeric_text_is_preserved_on_undo(self):
        from sampo.knobs import history
        self._caps("8", "2")
        self.assertEqual(L.resolve("budget.day").value, 8)
        self.assertEqual(L.resolve("budget.run").value, 2)
        L.set("machine", "budget.day", 8)
        history.undo()
        self.assertEqual(bud.caps(), {"day": 8, "run": 2})

    def test_machine_preview_predicts_both_budget_refusals(self):
        from sampo.knobs import presets
        self._caps(2, 1)
        preview = presets.apply("frugal", "machine", dry_run=True)
        skipped = {r["key"] for r in preview["rows"] if r["status"] == "skipped"}
        self.assertEqual(skipped, {"budget.day", "budget.run"})
        self.assertEqual(bud.caps(), {"day": 2, "run": 1})

    def test_risk_cap_is_the_meta_risk_cap(self):
        L.set("project", "risk.cap", 3.0, p=self.p.slug)
        self.assertEqual(c.read_meta(self.p)["risk_cap"], 3.0)
        self.assertEqual(risk.cap(self.p), 3.0)

    def test_unset_cap_removes_the_key_so_the_default_shows(self):
        # review finding: unset wrote the default into budget.json, so the layer read "machine" and kept a stale value
        self._caps(bud.DEFAULTS["day"] + 1, 100.0)  # lowered back to the default: allowed
        L.unset("machine", "budget.day")
        self.assertNotIn("day", bud._raw())
        res = L.resolve("budget.day")
        self.assertEqual((res.layer, res.value), ("default", bud.DEFAULTS["day"]))

    def test_a_reset_horizon_is_reported_not_hidden(self):
        # review finding: 'reset' is the verb's value; the layer reads it instead of showing 0
        bud.set_horizon("reset")
        self.assertEqual(L.resolve("budget.horizon").value, "reset")

    def test_meta_read_under_a_consent_override_gives_the_default(self):
        # review finding: a state override drops the granted keys, as risk.cap(p) and autonomy do
        L.set("project", "risk.cap", 3.0, p=self.p.slug)
        with mock.patch.object(c, "consent_overridden", return_value=True):
            self.assertEqual(L.resolve("risk.cap", p=self.p.slug).layer, "default")
            self.assertEqual(risk.cap(self.p), risk.CAP)

    def test_a_bad_value_is_refused_before_any_write(self):
        with self.assertRaises(L.Refused):
            L.set("machine", "autonomy.level", "auto")
        self.assertIsNone(profile.standing_autonomy())

    def test_a_changed_project_setting_logs_one_event_and_regenerates_once(self):  # T-11591
        L.set("project", "drive.on", True, p=self.p.slug)
        with mock.patch.object(c, "log_event") as ev, mock.patch.object(c, "regen_views") as rv:
            L.set("project", "drive.on", False, p=self.p.slug)
            L.set("project", "drive.on", False, p=self.p.slug)  # the same value again: no event, no regen
        self.assertEqual([x.args[1] for x in ev.call_args_list].count("knob_meta"), 1)
        self.assertEqual(rv.call_count, 1)

    def test_a_project_whose_meta_cannot_be_read_is_refused_not_called_missing(self):  # T-11591
        folder = os.path.join(c.projects_dir(), "broken-meta")
        os.makedirs(folder)
        with open(os.path.join(folder, "meta.json"), "w") as f:
            f.write("{not json")
        with self.assertRaises(L.Refused) as cm:
            L.set("project", "drive.on", False, p="broken-meta")
        self.assertIn("meta cannot be read", str(cm.exception))

    def test_a_second_module_cannot_register_an_adapter_key_the_first_has(self):  # T-11591
        from sampo.knobs import registry
        first, second = (mock.Mock(ADAPTERS={"budget.day": object()}, PROJECT_ADAPTERS={}) for _ in range(2))
        with mock.patch.dict(L.ADAPTERS, {}, clear=True), mock.patch.dict(L.PROJECT_ADAPTERS, {}, clear=True), \
                mock.patch.object(L, "_CATALOGUE_LOADED", [False]), \
                mock.patch.object(registry, "load_catalog", return_value=["cat_spend", "other"]), \
                mock.patch.object(L.importlib, "import_module", side_effect=[first, second]):
            with self.assertRaises(r.BadDefinition):
                L._load_catalogue()

    def test_loading_the_same_catalogue_twice_is_harmless(self):  # T-11591 review: a reload or a second thread re-adds the same objects
        from sampo.knobs import registry
        mod = mock.Mock(ADAPTERS={"budget.day": object()}, PROJECT_ADAPTERS={})
        with mock.patch.dict(L.ADAPTERS, {}, clear=True), mock.patch.dict(L.PROJECT_ADAPTERS, {}, clear=True), \
                mock.patch.object(L, "_CATALOGUE_LOADED", [False]), \
                mock.patch.object(registry, "load_catalog", return_value=["cat_spend"]), \
                mock.patch.object(L.importlib, "import_module", return_value=mod):
            L._load_catalogue()
            L._CATALOGUE_LOADED[0] = False
            L._load_catalogue()
            self.assertIs(L.ADAPTERS["budget.day"], mod.ADAPTERS["budget.day"])

    def test_an_unknown_project_refusal_does_not_echo_the_slug(self):
        token = "no-such-slug-T10867"
        with self.assertRaises(L.Refused) as cm:
            L.set("project", "drive.on", False, p=token)
        self.assertNotIn(token, str(cm.exception))
