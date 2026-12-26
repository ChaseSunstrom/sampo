"""T-10571 (k10 of T-10493): presets and share codes. The presets cautious, frugal and full-auto each list the keys they set
(only registered ones, with values the registry accepts). apply() with dry_run prints the diff and writes nothing; applied, it is
one history entry that one undo reverses; a pinned key (or one its store refuses) is skipped with the reason. A share code
round trips the keys a layer holds and refuses an unknown or invalid key before anything is written."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

import test_knobs_layers as TL
from sampo.knobs import history as H
from sampo.knobs import layers as L
from sampo.knobs import pins as P
from sampo.knobs import presets as PR
from sampo.knobs import registry as r


class PresetBase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.reg = r.Registry()
        r.load_catalog(self.reg)
        self.orgs = TL.FakeOrgs()
        for p in (mock.patch.object(L, "REG", self.reg), mock.patch.object(L, "org_provider", self.orgs),
                  mock.patch.dict(L.ADAPTERS, {}, clear=True), mock.patch.dict(L.PROJECT_ADAPTERS, {}, clear=True)):
            p.start()
            self.addCleanup(p.stop)

    def state(self, *parts):
        return os.path.join(self.home, "state", "config", *parts)

    def read_json(self, *parts):
        with open(self.state(*parts), encoding="utf-8") as fh:
            return json.load(fh)


class Table(PresetBase):
    def test_the_three_presets_exist_and_each_lists_its_keys(self):
        self.assertEqual(sorted(PR.names()), ["cautious", "frugal", "full-auto"])
        for name in PR.names():
            self.assertTrue(PR.keys(name), name)

    def test_every_preset_key_is_registered_and_its_value_passes_the_registry(self):
        for name in PR.names():
            for key, value in PR.keys(name).items():
                self.assertEqual(self.reg.validate(key, value), value, (name, key))

    def test_the_presets_set_distinct_directions(self):
        self.assertEqual(PR.keys("full-auto")["autonomy.level"], "full")
        self.assertEqual(PR.keys("cautious")["autonomy.level"], "standard")
        self.assertLess(PR.keys("cautious")["budget.day"], PR.keys("frugal")["budget.day"])

    def test_an_unknown_preset_is_refused_and_names_the_known_ones(self):
        with self.assertRaises(L.Refused) as cm:
            PR.apply("reckless", "machine")
        self.assertIn("cautious", str(cm.exception))

    def test_keys_returns_a_copy(self):
        PR.keys("cautious")["budget.day"] = 999
        self.assertNotEqual(PR.keys("cautious")["budget.day"], 999)


class DryRun(PresetBase):
    def test_a_dry_run_prints_the_diff_and_writes_nothing(self):
        res = PR.apply("cautious", "machine", dry_run=True)
        self.assertTrue(res["dry_run"])
        keys = {x["key"] for x in res["rows"]}
        self.assertEqual(keys, set(PR.keys("cautious")))
        text = PR.render(res)
        self.assertIn("budget.day", text)
        self.assertIn("->", text)
        self.assertIn("dry run", text)
        self.assertFalse(os.path.exists(self.state()), "no state folder, no layer file, no log")

    def test_the_diff_shows_the_value_the_layer_holds_now(self):
        L.set("machine", "budget.day", 12.0)
        res = PR.apply("cautious", "machine", dry_run=True)
        row = [x for x in res["rows"] if x["key"] == "budget.day"][0]
        self.assertEqual((row["old"], row["new"], row["status"]), (12.0, PR.keys("cautious")["budget.day"], "change"))

    def test_a_key_the_layer_already_holds_is_same_and_not_written(self):
        want = PR.keys("cautious")
        L.set("machine", "budget.day", want["budget.day"])
        before = len(H.rows())
        res = PR.apply("cautious", "machine")
        status = {x["key"]: x["status"] for x in res["rows"]}
        self.assertEqual(status["budget.day"], "same")
        self.assertEqual(len(H.rows()) - before, len(want) - 1)


class Apply(PresetBase):
    def test_first_audit_failure_stops_remaining_writes_and_returns_a_nonzero_cli_result(self):
        from types import SimpleNamespace
        from sampo.knobs import cli
        args = SimpleNamespace(action="preset", layer="machine", dry_run=False, why=None)
        with mock.patch.object(L, "_log", side_effect=OSError("private")), mock.patch.object(cli.cli, "out") as out:
            code = cli._write(args, "frugal", {})  # T-12773: autonomy.level, in the other two, has a writer of its own
        res = out.call_args.args[1]
        self.assertEqual(code, 1)
        self.assertEqual(res["applied"], 1)
        self.assertEqual(res["rows"][0]["status"], "written-unlogged")
        self.assertTrue(all(x["status"] == "not-attempted" for x in res["rows"][1:]))
        self.assertEqual(list(self.read_json("machine.json")), [res["rows"][0]["key"]])

    def test_apply_sets_every_key_on_the_layer(self):
        PR.apply("cautious", "project", p="fm", who="tester")
        for key, value in PR.keys("cautious").items():
            self.assertEqual(L.resolve(key, p="fm").value, value, key)
            self.assertEqual(L.resolve(key, p="fm").layer, "project")

    def test_one_apply_is_one_history_entry_and_one_undo_reverses_it(self):
        L.set("machine", "budget.day", 14.0)
        before = {k: L.resolve(k, p="fm").value for k in PR.keys("cautious")}
        PR.apply("cautious", "project", p="fm", who="tester")
        entry = H.entries()[0]
        self.assertEqual(len(entry), len(PR.keys("cautious")))
        self.assertEqual({x["batch"] for x in entry}, {entry[0]["batch"]})
        H.undo(who="tester")
        self.assertEqual({k: L.resolve(k, p="fm").value for k in PR.keys("cautious")}, before)

    def test_an_applied_row_says_which_preset_and_who(self):
        PR.apply("frugal", "machine", who="tester")
        self.assertIn("frugal", H.rows()[0]["why"])
        self.assertEqual(H.rows()[0]["who"], "tester")

    def test_a_pinned_key_is_skipped_with_the_reason_and_the_rest_apply(self):
        P.pin("budget.day", 4.0, "org", org="acme", tighten="lower", who="boss", why="the day cap holds")
        res = PR.apply("cautious", "project", p="fm", who="tester")  # cautious asks for a day cap above 4
        status = {x["key"]: x for x in res["rows"]}
        self.assertEqual(status["budget.day"]["status"], "skipped")
        self.assertIn("boss", status["budget.day"]["reason"])
        self.assertIn("the day cap holds", status["budget.day"]["reason"])
        self.assertEqual(L.resolve("autonomy.level", p="fm").layer, "project")
        self.assertEqual(L.resolve("budget.day", p="fm", org="acme").value, 4.0, "the pin's value still wins")
        self.assertIn("skipped", PR.render(res))

    def test_a_dry_run_names_a_pinned_key_as_skipped_too(self):
        P.pin("budget.day", 4.0, "org", org="acme", tighten="lower", who="boss", why="x")
        res = PR.apply("cautious", "project", p="fm", dry_run=True)
        self.assertEqual({x["key"]: x["status"] for x in res["rows"]}["budget.day"], "skipped")

    def test_a_key_whose_store_refuses_is_skipped_with_its_reason(self):
        class Refusing(TL.FakeAdapter):
            def write(self, p, value):
                raise L.Refused("raising needs the verb")
        with mock.patch.dict(L.ADAPTERS, {"budget.run": Refusing()}):
            res = PR.apply("cautious", "machine")
        row = {x["key"]: x for x in res["rows"]}["budget.run"]
        self.assertEqual(row["status"], "skipped")
        self.assertIn("needs the verb", row["reason"])
        self.assertEqual(L.resolve("budget.day").value, PR.keys("cautious")["budget.day"])

    def test_a_row_written_but_not_logged_is_written_unlogged_and_counts_as_written(self):
        log = L._log

        def fail_budget(rec):
            if rec["key"] == "budget.day":
                raise OSError(28, "No space left on device")
            log(rec)

        with mock.patch.object(L, "_log", side_effect=fail_budget):
            res = PR.apply("cautious", "machine", who="fixture-actor")
        status = {x["key"]: x["status"] for x in res["rows"]}
        self.assertEqual(status["budget.day"], "written-unlogged", "the value is on the layer, its row is not in the log")
        self.assertEqual(L.resolve("budget.day").value, PR.keys("cautious")["budget.day"])
        self.assertNotIn("skipped", status.values(), "a written row is not reported as skipped")
        self.assertEqual(res["applied"], sum(1 for s in status.values() if s in ("change", "written-unlogged")))
        self.assertGreater(res["applied"], 0)

    def test_a_bad_layer_is_refused_before_any_write(self):
        with self.assertRaises(L.Refused):
            PR.apply("cautious", "org")  # an org layer needs an organization
        with self.assertRaises(L.Refused):
            PR.apply("cautious", "galaxy")
        self.assertFalse(os.path.exists(self.state()))

    def test_applying_to_an_org_layer_goes_through_the_org_provider(self):
        PR.apply("full-auto", "org", org="acme")
        self.assertEqual(self.orgs.values["acme"]["autonomy.level"], "full")


class ShareCodes(PresetBase):
    def values(self):
        L.set("machine", "budget.day", 9.5)
        L.set("machine", "budget.stop_percent", 70)
        L.set("machine", "autonomy.level", "full")
        L.set("machine", "drive.on", False)

    def test_a_reference_is_neither_imported_nor_exported(self):
        self.reg.register(r.Knob(key="vault.key", type="secret_ref", default="", doc="a reference"))
        L.set("machine", "vault.key", "TEST_REF")
        with self.assertRaises(L.Refused):
            PR.export_code("machine")
        with self.assertRaises(L.Refused):
            PR.import_code(PR.encode({"drive.on": True, "vault.key": "TEST_REF"}), "project", p="fm")
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_duplicate_keys_and_invalid_old_values_do_not_survive_export(self):
        import base64
        data = b'{"drive.on": false, "drive.on": true}'
        with self.assertRaises(L.Refused):
            PR.import_code(PR.PREFIX + base64.urlsafe_b64encode(data).decode(), "machine")
        os.makedirs(self.state(), exist_ok=True)
        with open(self.state("machine.json"), "w", encoding="utf-8") as f:
            json.dump({"budget.day": "unrecognized"}, f)
        with self.assertRaises(L.Refused):
            PR.export_code("machine")
        self.assertNotIn("unrecognized", repr(PR.apply("frugal", "machine", dry_run=True)))

    def test_a_code_round_trips_every_key_the_layer_holds(self):
        self.values()
        code = PR.export_code("machine")
        self.assertTrue(code.startswith("sampo1:"))
        self.assertNotIn(" ", code)
        res = PR.import_code(code, "project", p="fm", who="tester")
        self.assertEqual({x["key"] for x in res["rows"]}, {"budget.day", "budget.stop_percent", "autonomy.level", "drive.on"})
        for key, value in (("budget.day", 9.5), ("budget.stop_percent", 70), ("autonomy.level", "full"), ("drive.on", False)):
            got = L.resolve(key, p="fm")
            self.assertEqual((got.value, got.layer), (value, "project"), key)

    def test_export_of_chosen_keys_holds_only_those(self):
        self.values()
        code = PR.export_code("machine", keys=["budget.day"])
        res = PR.import_code(code, "project", p="fm", dry_run=True)
        self.assertEqual([x["key"] for x in res["rows"]], ["budget.day"])

    def test_export_of_a_layer_with_nothing_set_is_refused(self):
        with self.assertRaises(L.Refused) as cm:
            PR.export_code("machine")
        self.assertIn("nothing", str(cm.exception))

    def test_export_of_a_key_the_layer_does_not_hold_is_refused(self):
        self.values()
        with self.assertRaises(L.Refused):
            PR.export_code("machine", keys=["risk.cap"])

    def test_import_is_one_history_entry_that_one_undo_reverses(self):
        self.values()
        code = PR.export_code("machine")
        PR.import_code(code, "project", p="fm")
        self.assertEqual(len(H.entries()[0]), 4)
        H.undo()
        self.assertEqual(L.resolve("budget.day", p="fm").layer, "machine")

    def test_an_unknown_key_is_refused_before_any_write(self):
        self.values()
        forged = PR.encode({"budget.day": 5.0, "no.such_key": 1})
        before = len(H.rows())
        with self.assertRaises(L.Refused) as cm:
            PR.import_code(forged, "project", p="fm")
        self.assertIn("no.such_key", str(cm.exception))
        self.assertEqual(len(H.rows()), before)
        self.assertFalse(os.path.exists(self.state("project", "fm.json")), "the known key was not written either")

    def test_an_invalid_value_is_refused_before_any_write(self):
        forged = PR.encode({"budget.day": "lots"})
        with self.assertRaises(L.Refused):
            PR.import_code(forged, "machine")
        self.assertFalse(os.path.exists(self.state()))

    def test_a_token_shaped_value_is_refused_and_never_echoed(self):
        token = "sk-" + "a" * 40
        self.reg.register(r.Knob(key="x.items", type="list", default=[], doc="a list of names"))
        forged = PR.encode({"x.items": [token]})
        with self.assertRaises(L.Refused) as cm:
            PR.import_code(forged, "machine")
        self.assertNotIn(token, str(cm.exception))

    def test_a_code_that_is_not_a_code_is_refused(self):
        for bad in ("", "hello", "sampo1:", "sampo1:!!!!", "sampo2:" + PR.encode({"budget.day": 5.0}).split(":", 1)[1],
                    "sampo1:" + "A" * 200_000, None, 7):
            with self.assertRaises(L.Refused, msg=repr(bad)[:30]):
                PR.import_code(bad, "machine")
        self.assertFalse(os.path.exists(self.state()))

    def test_a_decoded_code_that_is_not_an_object_of_keys_is_refused(self):
        import base64
        raw = base64.urlsafe_b64encode(json.dumps([1, 2]).encode()).decode().rstrip("=")
        with self.assertRaises(L.Refused):
            PR.import_code("sampo1:" + raw, "machine")

    def test_import_dry_run_writes_nothing(self):
        self.values()
        code = PR.export_code("machine")
        before = len(H.rows())
        res = PR.import_code(code, "project", p="fm", dry_run=True)
        self.assertTrue(res["dry_run"])
        self.assertEqual(len(H.rows()), before)
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_a_pinned_key_in_a_code_is_skipped_with_the_reason(self):
        self.values()
        code = PR.export_code("machine")
        P.pin("drive.on", True, "org", org="acme", who="boss", why="the queue must drive")
        res = PR.import_code(code, "project", p="fm")
        row = {x["key"]: x for x in res["rows"]}["drive.on"]
        self.assertEqual(row["status"], "skipped")
        self.assertIn("boss", row["reason"])

    def test_the_code_holds_values_not_who_or_when(self):
        self.values()
        raw = PR.decode(PR.export_code("machine"))
        self.assertEqual(sorted(raw), ["autonomy.level", "budget.day", "budget.stop_percent", "drive.on"])
