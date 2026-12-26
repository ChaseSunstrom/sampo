"""T-10570 (k7 of T-10493): pins. A higher layer (machine or organization) fixes a setting; a narrower layer may only tighten
it. The write that would loosen it is refused with who pinned it and why (nothing is clamped silently), a tighter or equal
value is accepted, a key whose tighten is "none" is fixed exactly, a choice tightens toward its first choice, and explain
shows the pin and which layers loosen it. The pins live in state/config/pins.json; layers.set calls pins.check."""
import json
import os
from unittest import mock

import test_knobs_layers as TL
from sampo.knobs import layers as L
from sampo.knobs import pins as P
from sampo.knobs import registry as r


class PinBase(TL.Layers):
    def setUp(self):
        super().setUp()
        self.reg.register(r.Knob(key="vault.key", type="secret_ref", default="", doc="names the secret to read"))

    def pin_cap(self, value=20, layer="org", **kw):
        kw.setdefault("org", "acme" if layer == "org" else None)
        return P.pin("spend.cap", value, layer, tighten="lower", who="boss", why="the cap holds", **kw)


class EventLog(PinBase):
    """Post-merge review of T-10858: the pins event log had the torn-row defect the settings log lost: a plain append,
    so a fragment glued onto the next event and a failed write left a partial line behind."""

    def events(self):
        with open(self.state("pins.log.jsonl"), encoding="utf-8") as f:
            return f.read()

    def test_a_fragment_left_in_the_pin_log_does_not_swallow_the_next_event(self):
        path = self.state("pins.log.jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fragment = '{"event": "pin", "key": "spe'
        with open(path, "w", encoding="utf-8") as f:
            f.write(fragment)
        self.pin_cap()
        lines = self.events().split("\n")
        self.assertEqual(lines[0], fragment, "the fragment is kept for inspection, on its own line")
        self.assertEqual(json.loads(lines[1])["key"], "spend.cap", "the next event parses on its own line")

    def test_a_torn_pin_event_is_cut_back_on_its_descriptor(self):
        self.pin_cap(20)
        before = self.events()
        real_write = os.write

        def half_then_fail(fd, data):
            if os.readlink("/proc/self/fd/%d" % fd).endswith("pins.log.jsonl") and data.endswith(b"\n"):
                real_write(fd, data[:len(data) // 2])
                raise OSError(28, "No space left on device")
            return real_write(fd, data)

        with mock.patch.object(os, "write", side_effect=half_then_fail), self.assertRaises(L.WrittenNotLogged) as cm:
            self.pin_cap(19)
        self.assertIsNone(cm.exception.__context__)
        self.assertEqual(self.events(), before, "the partial bytes are cut back to the last whole line")
        self.pin_cap(18)
        self.assertEqual([json.loads(x)["value"] for x in self.events().splitlines()], [20, 18])


class Lower(PinBase):
    def test_an_applied_pin_still_gets_its_event_when_settings_audit_fails(self):
        with mock.patch.object(L, "_log", side_effect=OSError("private")), self.assertRaises(L.WrittenNotLogged) as cm:
            self.pin_cap()
        self.assertIn("pin is active", str(cm.exception))
        self.assertIsNone(cm.exception.__context__)
        with open(self.state("pins.log.jsonl"), encoding="utf-8") as f:
            self.assertEqual([json.loads(line)["key"] for line in f], ["spend.cap"])
        with self.assertRaises(L.Refused):
            L.set("project", "spend.cap", 25, p="fm")

    def test_an_unpin_event_error_reports_the_removed_pin_without_a_cause(self):
        # Review: unpin wrote pins.json and then let an event-log OSError escape raw after the unpin had applied
        self.pin_cap()
        with mock.patch.object(P, "_event", side_effect=OSError("private")), self.assertRaises(L.WrittenNotLogged) as cm:
            P.unpin("spend.cap", who="boss", why="done")
        self.assertIn("pin is removed", str(cm.exception))
        self.assertIn("pins.log.jsonl", str(cm.exception))
        self.assertNotIn("private", str(cm.exception))
        self.assertTrue(cm.exception.may_be_recorded)
        self.assertIsNone(cm.exception.__context__)
        self.assertNotIn("spend.cap", P._read())

    def test_a_pin_event_error_reports_what_was_applied_without_storage_details(self):
        with mock.patch.object(P, "_event", side_effect=OSError("private")), self.assertRaises(L.WrittenNotLogged) as cm:
            self.pin_cap()
        self.assertIn("pins.log.jsonl", str(cm.exception))
        self.assertNotIn("private", str(cm.exception))
        self.assertTrue(cm.exception.may_be_recorded)
        self.assertIsNone(cm.exception.__context__)
        self.assertEqual(self.orgs.values["acme"]["spend.cap"], 20)

    def test_a_write_that_loosens_is_refused_with_who_and_why(self):
        self.pin_cap(20)
        with self.assertRaises(L.Refused) as cm:
            L.set("project", "spend.cap", 25, p="fm")
        msg = str(cm.exception)
        self.assertIn("boss", msg)
        self.assertIn("the cap holds", msg)
        self.assertIn("org", msg)
        self.assertFalse(os.path.exists(self.state("project", "fm.json")), "nothing was written")

    def test_a_tighter_or_equal_value_is_accepted(self):
        self.pin_cap(20)
        self.assertEqual(L.set("project", "spend.cap", 15, p="fm").value, 15)
        self.assertEqual(L.set("task", "spend.cap", 20, task="T-1").value, 20)

    def test_the_pinned_value_is_set_on_the_pinned_layer(self):
        self.pin_cap(20)
        self.assertEqual(self.orgs.values["acme"]["spend.cap"], 20)
        self.assertEqual(L.resolve("spend.cap", org="acme").value, 20)

    def test_a_machine_pin_binds_org_project_and_task(self):
        self.pin_cap(20, layer="machine")
        for args in (("org", dict(org="acme")), ("project", dict(p="fm")), ("task", dict(task="T-1"))):
            with self.assertRaises(L.Refused, msg=args[0]):
                L.set(args[0], "spend.cap", 21, **args[1])

    def test_an_org_pin_does_not_bind_the_machine_layer_above_it(self):
        self.pin_cap(20)
        self.assertEqual(L.set("machine", "spend.cap", 90).value, 90)

    def test_a_value_already_looser_is_reported_by_the_pin_and_not_clamped(self):
        L.set("project", "spend.cap", 30, p="fm")
        res = self.pin_cap(20, p="fm")
        self.assertEqual(res["conflicts"], [{"layer": "project", "value": 30}])
        self.assertEqual(self.read_json("project", "fm.json"), {"spend.cap": 30}, "the project value stands")
        self.assertEqual(L.resolve("spend.cap", p="fm", org="acme").value, 30, "nothing was clamped behind anyone's back")

    def test_unset_of_a_narrower_value_is_always_allowed(self):
        self.pin_cap(20)
        L.set("project", "spend.cap", 10, p="fm")
        L.unset("project", "spend.cap", p="fm")
        self.assertEqual(L.resolve("spend.cap", p="fm", org="acme").value, 20)


class Fixed(PinBase):
    def test_a_key_with_tighten_none_is_fixed_exactly(self):
        P.pin("drive.on", False, "org", org="acme", who="boss", why="no unattended work")
        with self.assertRaises(L.Refused) as cm:
            L.set("project", "drive.on", True, p="fm")
        self.assertIn("exactly", str(cm.exception))
        self.assertEqual(L.set("project", "drive.on", False, p="fm").value, False)

    def test_a_choice_tightens_toward_its_first_choice(self):
        P.pin("autonomy.level", "auto", "org", org="acme", tighten="order", who="boss", why="x")
        self.assertEqual(L.set("project", "autonomy.level", "ask", p="fm").value, "ask")
        P.pin("autonomy.level", "ask", "org", org="acme", tighten="order", who="boss", why="x")
        with self.assertRaises(L.Refused):
            L.set("project", "autonomy.level", "auto", p="fm")

    def test_higher_tightens_upward(self):
        P.pin("spend.cap", 20, "org", org="acme", tighten="higher", who="boss", why="a floor")
        self.assertEqual(L.set("project", "spend.cap", 30, p="fm").value, 30)
        with self.assertRaises(L.Refused):
            L.set("project", "spend.cap", 19, p="fm")

    def test_a_secret_ref_pin_never_echoes_its_value(self):
        P.pin("vault.key", "THE_ENTRY", "org", org="acme", who="boss", why="one vault")
        with self.assertRaises(L.Refused) as cm:
            L.set("project", "vault.key", "OTHER_ENTRY", p="fm")
        self.assertNotIn("THE_ENTRY", str(cm.exception))
        self.assertNotIn("OTHER_ENTRY", str(cm.exception))


class PinsOwnLayer(PinBase):
    def test_the_pinned_layer_is_changed_only_through_pin_and_unpin(self):
        self.pin_cap(20)
        with self.assertRaises(L.Refused) as cm:
            L.set("org", "spend.cap", 25, org="acme")
        self.assertIn("unpin", str(cm.exception))
        with self.assertRaises(L.Refused):
            L.unset("org", "spend.cap", org="acme")

    def test_repinning_changes_the_value(self):
        self.pin_cap(20)
        self.pin_cap(12)
        self.assertEqual(L.resolve("spend.cap", org="acme").value, 12)
        self.assertEqual(P.get("spend.cap")["value"], 12)

    def test_an_agent_repins_only_as_tight_or_tighter(self):  # guard3-permissions: a looser pin does what unpin keeps for the user
        self.pin_cap(20, by_agent=True)  # no pin stands yet
        self.pin_cap(20, by_agent=True)
        self.pin_cap(12, by_agent=True)
        for value, tighten in ((13, "none"), (13, "lower"), (12, "higher"), (5, "higher")):
            with self.subTest(value=value, tighten=tighten), self.assertRaises(L.Refused) as cm:
                P.pin("spend.cap", value, "org", tighten=tighten, who="agent", why="faster", org="acme", by_agent=True)
            self.assertIn("sampo config unpin spend.cap", str(cm.exception))
        self.assertEqual((P.get("spend.cap")["value"], P.get("spend.cap")["tighten"]), (12, "lower"))
        P.pin("spend.cap", 12, "org", tighten="none", who="agent", why="fixed", org="acme", by_agent=True)
        with self.assertRaises(L.Refused):  # from fixed to "lower" lets narrower layers move again
            self.pin_cap(12, by_agent=True)
        self.pin_cap(30)  # the user's own
        self.assertEqual(P.get("spend.cap")["value"], 30)

    def test_unpin_removes_the_pin_and_frees_narrower_layers(self):
        self.pin_cap(20)
        P.unpin("spend.cap", who="boss", why="done")
        self.assertIsNone(P.get("spend.cap"))
        self.assertEqual(L.set("project", "spend.cap", 99, p="fm").value, 99)

    def test_unpin_of_a_key_never_pinned_is_refused(self):
        with self.assertRaises(L.Refused):
            P.unpin("spend.cap")


class Consistency(PinBase):
    def test_settings_lock_wait_is_bounded(self):
        from unittest import mock
        with mock.patch.object(L.core, "lock_wait", return_value=None) as wait:
            with self.assertRaisesRegex(L.Refused, "locked"):
                L.set("task", "spend.cap", 1, task="T-42")
        wait.assert_called_once_with(L._config("pins.json.lock"), 5.0)

    def test_real_daily_budget_definition_preserves_a_conflict_and_refuses_looser_writes(self):
        from sampo.knobs import cat_spend
        self.reg.register(next(knob for knob in cat_spend.KNOBS if knob.key == "budget.day"))
        L.set("project", "budget.day", 4.5, p="fm")
        P.pin("budget.day", 3, "org", org="acme", p="fm", tighten="lower", who="owner", why="daily limit")
        view = P.explain("budget.day", org="acme", p="fm")
        self.assertEqual(view["loosening"], [{"layer": "project", "value": 4.5}])
        self.assertEqual(view["pin"]["value"], 3.0)
        with self.assertRaisesRegex(L.Refused, "owner.*daily limit"):
            L.set("project", "budget.day", 6, p="fm", org="acme")
        self.assertEqual(L.resolve("budget.day", p="fm", org="acme").value, 4.5)
        self.assertEqual(L.set("project", "budget.day", 2, p="fm", org="acme").value, 2.0)

    def test_a_refused_layer_update_restores_the_previous_pin(self):
        from unittest import mock
        self.pin_cap(20)
        with mock.patch.object(self.orgs, "write", side_effect=L.Refused("provider unavailable")):
            with self.assertRaises(L.Refused):
                self.pin_cap(15)
        self.assertEqual(P.get("spend.cap")["value"], 20)
        self.assertEqual(L.resolve("spend.cap", org="acme").value, 20)

    def test_private_reference_not_copied_into_either_history(self):
        P.pin("vault.key", "TEST_ENTRY", "org", org="acme", who="admin", why="fixed")
        for name in ("pins.log.jsonl", "log.jsonl"):
            with open(self.state(name), encoding="utf-8") as log:
                self.assertNotIn("TEST_ENTRY", log.read())

    def test_an_incomplete_record_blocks_a_change(self):
        os.makedirs(self.state(), exist_ok=True)
        for bad in (None, {"layer": "other"}, {"layer": "machine"}, {"layer": "machine", "tighten": "lower", "value": "oops"}):
            with open(self.state("pins.json"), "w", encoding="utf-8") as f:
                json.dump({"spend.cap": bad}, f)
            with self.assertRaises(L.Refused):
                L.set("project", "spend.cap", 28, p="fm")
            self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_a_pin_is_scoped_and_one_owner_cannot_replace_another_layer(self):
        self.pin_cap()
        L.set("org", "spend.cap", 88, org="other")
        self.assertEqual(L.resolve("spend.cap", org="other").value, 88)
        with self.assertRaises(L.Refused):
            self.pin_cap(49, layer="machine")
        self.assertEqual(P.get("spend.cap")["value"], 20)

    def test_an_unwritable_pin_leaves_the_layer_alone(self):
        from unittest import mock
        with mock.patch.object(L, "_write_file", side_effect=OSError("disk")):
            with self.assertRaises((OSError, L.Refused)):
                self.pin_cap()
        self.assertEqual(self.orgs.values, {})


class Validation(PinBase):
    def test_a_bad_pin_is_refused_before_anything_is_written(self):
        bad = [("spend.cap", "lots", "org", dict(org="acme", tighten="lower")),
               ("nope.key", 1, "org", dict(org="acme", tighten="lower")),
               ("spend.cap", 5, "task", dict(task="T-1", tighten="lower")),
               ("spend.cap", 5, "project", dict(p="fm", tighten="lower")),
               ("spend.cap", 5, "org", dict(tighten="lower")),
               ("drive.on", True, "org", dict(org="acme", tighten="lower")),
               ("spend.cap", 5, "org", dict(org="acme", tighten="order")),
               ("spend.cap", 5, "org", dict(org="acme", tighten="sideways"))]
        for key, value, layer, kw in bad:
            with self.assertRaises(L.Refused, msg=(key, value, layer, kw)):
                P.pin(key, value, layer, who="boss", why="x", **kw)
        self.assertFalse(os.path.exists(self.state("pins.json")))
        self.assertEqual(self.orgs.values, {})

    def test_a_pin_names_who_and_why(self):
        with self.assertRaises(L.Refused):
            P.pin("spend.cap", 5, "org", org="acme", tighten="lower")

    def test_an_unreadable_pins_file_refuses_every_write(self):
        os.makedirs(self.state(), exist_ok=True)
        with open(self.state("pins.json"), "w", encoding="utf-8") as fh:
            fh.write("{broken")
        with self.assertRaises(L.Refused) as cm:
            L.set("project", "spend.cap", 5, p="fm")
        self.assertIn("pins", str(cm.exception))
        self.assertFalse(os.path.exists(self.state("project", "fm.json")))

    def test_the_pins_file_holds_each_pin_with_who_why_and_when(self):
        self.pin_cap(20)
        rec = self.read_json("pins.json")["spend.cap"]
        self.assertEqual((rec["layer"], rec["value"], rec["tighten"], rec["who"], rec["why"]),
                         ("org", 20, "lower", "boss", "the cap holds"))
        self.assertIn("at", rec)

    def test_a_pin_is_a_logged_change_of_its_layer(self):
        self.pin_cap(20)
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            row = json.loads(fh.readline())
        self.assertEqual((row["layer"], row["key"], row["value"], row["who"]), ("org", "spend.cap", 20, "boss"))


class Explain(PinBase):
    def test_explain_shows_the_pin_and_the_layers_that_loosen_it(self):
        L.set("project", "spend.cap", 30, p="fm")
        self.pin_cap(20)
        got = P.explain("spend.cap", p="fm", org="acme")
        self.assertEqual(got["pin"]["who"], "boss")
        self.assertEqual(got["pin"]["layer"], "org")
        self.assertIn(("project", 30), [(x["layer"], x["value"]) for x in got["loosening"]])
        self.assertEqual(got["rows"], L.explain("spend.cap", p="fm", org="acme"))

    def test_explain_of_an_unpinned_key_has_no_pin(self):
        got = P.explain("spend.cap")
        self.assertIsNone(got["pin"])
        self.assertEqual(got["loosening"], [])

    def test_render_names_the_pin_in_words(self):
        self.pin_cap(20)
        text = P.render("spend.cap", org="acme")
        self.assertIn("pinned", text)
        self.assertIn("boss", text)
        self.assertIn("the cap holds", text)
        self.assertIn("lower", text)

    def test_list_names_every_pin(self):
        self.pin_cap(20)
        P.pin("drive.on", False, "machine", who="boss", why="x")
        self.assertEqual(sorted(P.pins()), ["drive.on", "spend.cap"])
