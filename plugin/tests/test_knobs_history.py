"""T-10568 (k6 of T-10493): history, undo and diff over state/config/log.jsonl. Every set and unset is a row (who, when, layer,
key, old, new, why); history lists them newest first; undo puts the previous value back through the same write path
(layers.set / layers.unset, so a pinned or adapter-refused change is refused there too); a secret_ref value is never in the
log, so its change cannot be undone from the log; diff is the net change between two moments."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (the base class comes in through test_knobs_layers)

import test_knobs_layers as TL
from sampo.knobs import history as H
from sampo.knobs import layers as L
from sampo.knobs import pins as P
from sampo.knobs import registry as r


class HistoryBase(TL.Layers):
    def setUp(self):
        super().setUp()
        self.reg.register(r.Knob(key="vault.key", type="secret_ref", default="", doc="names the secret to read"))
        self.reg.register(r.Knob(key="x.items", type="list", default=[], doc="a list of names"))

    def log_lines(self):
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]


class LogPrivacy(HistoryBase):
    def test_scope_must_be_safe_verbatim_for_undo(self):
        literal = "ghp_" + "u" * 30
        for layer, kw in (("project", {"p": literal}), ("org", {"org": literal})):
            with self.subTest(layer=layer):
                with self.assertRaises(L.Refused) as err:
                    L.set(layer, "spend.cap", 7, **kw)
                self.assertNotIn(literal, str(err.exception))
        self.assertFalse(os.path.exists(self.state("log.jsonl")))
        self.assertFalse(os.path.exists(self.state("project", literal + ".json")))

    def test_metadata_is_safe_on_disk_and_in_the_history_response(self):
        actor = "ghp_" + "u" * 30
        code = "-".join(["ABCD"] * 5)
        note = "diagnosis " + code + "."
        L.set("machine", "spend.cap", 7, who=actor, why=note)
        P.pin("spend.cap", 12, "org", org="sample", who=actor, why=note)
        P.unpin("spend.cap", who=actor, why=note)
        rows = self.log_lines()
        self.assertEqual(rows[0]["value"], 7)
        self.assertEqual(rows[1]["org"], "sample")
        with open(self.state("pins.log.jsonl"), encoding="utf-8") as f:
            pin_log = f.read()
        for body in (str(rows), H.render(H.rows()), str(H.rows()), pin_log):
            self.assertNotIn(actor, body)
            self.assertNotIn(code, body)

    def test_existing_rows_are_screened_without_rewriting_history(self):
        actor = "private-user@fixture.invalid"
        L.set("machine", "spend.cap", 7, who="tester")
        path = self.state("log.jsonl")
        row = dict(self.log_lines()[0], who=actor)
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        self.assertNotIn(actor, str(H.rows()))
        self.assertEqual(self.log_lines()[0]["who"], actor)


class Rows(HistoryBase):
    def test_a_set_row_holds_who_when_layer_key_old_new_why(self):
        L.set("machine", "spend.cap", 10, who="tester", why="tighter day")
        L.set("machine", "spend.cap", 7, who="ann", why="tighter still")
        row = self.log_lines()[1]
        self.assertEqual((row["who"], row["why"], row["layer"], row["key"]), ("ann", "tighter still", "machine", "spend.cap"))
        self.assertEqual((row["old"], row["value"], row["was"]), (10, 7, True))
        self.assertRegex(row["at"], r"^\d{4}-\d\d-\d\dT")

    def test_the_first_set_records_that_nothing_was_set_before(self):
        L.set("machine", "spend.cap", 10, who="tester")
        row = self.log_lines()[0]
        self.assertFalse(row["was"])
        self.assertIsNone(row["old"])

    def test_an_unset_row_holds_the_value_it_removed(self):
        L.set("machine", "spend.cap", 10, who="tester")
        L.unset("machine", "spend.cap", who="tester", why="back to default")
        row = self.log_lines()[1]
        self.assertEqual((row["old"], row["was"], row["value"]), (10, True, None))

    def test_who_defaults_to_the_user_name(self):
        with mock.patch.dict(os.environ, {"USER": "someone"}):
            L.set("machine", "spend.cap", 10)
        self.assertEqual(self.log_lines()[0]["who"], "someone")

    def test_history_lists_newest_first_and_numbers_each_row(self):
        L.set("machine", "spend.cap", 10, who="a")
        L.set("project", "drive.on", True, p="fm", who="b")
        L.set("machine", "spend.cap", 8, who="c")
        rows = H.rows()
        self.assertEqual([x["who"] for x in rows], ["c", "b", "a"])
        self.assertEqual([x["n"] for x in rows], [3, 2, 1])

    def test_history_filters_by_key_and_limits(self):
        L.set("machine", "spend.cap", 10)
        L.set("machine", "drive.on", True)
        L.set("machine", "spend.cap", 8)
        self.assertEqual([x["key"] for x in H.rows(key="spend.cap")], ["spend.cap", "spend.cap"])
        self.assertEqual(len(H.rows(limit=1)), 1)

    def test_history_of_nothing_is_empty_and_a_torn_line_is_skipped(self):
        self.assertEqual(H.rows(), [])
        L.set("machine", "spend.cap", 10)
        with open(self.state("log.jsonl"), "a", encoding="utf-8") as fh:
            fh.write("{not json\n")
        L.set("machine", "spend.cap", 9)
        self.assertEqual([x["value"] for x in H.rows()], [9, 10])

    def test_the_text_lists_a_row_per_line_with_old_and_new(self):
        L.set("machine", "spend.cap", 10, who="tester", why="tighter day")
        text = H.render(H.rows())
        self.assertIn("spend.cap", text)
        self.assertIn("tester", text)
        self.assertIn("tighter day", text)
        self.assertRegex(text, r"\(unset\) *-> *10|none *-> *10|unset *-> *10")


class Secrets(HistoryBase):
    def test_a_secret_ref_value_is_never_in_the_log(self):
        L.set("machine", "vault.key", "MY_VAULT_ENTRY", who="tester")
        L.set("machine", "vault.key", "OTHER_ENTRY", who="tester")
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            raw = fh.read()
        self.assertNotIn("MY_VAULT_ENTRY", raw)
        self.assertNotIn("OTHER_ENTRY", raw)
        rows = self.log_lines()
        self.assertTrue(all(x.get("secret") for x in rows))
        self.assertIsNone(rows[1]["old"])

    def test_the_history_text_never_shows_a_secret_ref(self):
        L.set("machine", "vault.key", "MY_VAULT_ENTRY")
        self.assertNotIn("MY_VAULT_ENTRY", H.render(H.rows()))

    def test_undo_of_a_secret_ref_change_is_refused_and_says_why(self):
        L.set("machine", "vault.key", "MY_VAULT_ENTRY")
        with self.assertRaises(L.Refused) as cm:
            H.undo()
        self.assertIn("secret", str(cm.exception))
        self.assertEqual(L.resolve("vault.key").value, "MY_VAULT_ENTRY", "nothing changed")

    def test_an_old_value_that_is_a_hand_planted_token_is_not_logged(self):
        token = "sk-" + "a" * 40
        os.makedirs(self.state(), exist_ok=True)
        with open(self.state("machine.json"), "w", encoding="utf-8") as fh:
            json.dump({"x.items": [token]}, fh)
        L.set("machine", "x.items", ["fine"])
        with open(self.state("log.jsonl"), encoding="utf-8") as fh:
            self.assertNotIn(token, fh.read())


class Undo(HistoryBase):
    def three_changes(self):
        L.set("machine", "spend.cap", 10, who="a")
        L.set("machine", "spend.cap", 8, who="a")
        L.set("machine", "spend.cap", 6, who="a")

    def test_three_changes_then_undo_twice(self):
        self.three_changes()
        done = H.undo(who="tester")
        self.assertEqual(L.resolve("spend.cap").value, 8)
        self.assertEqual((done[0]["key"], done[0]["restored"]), ("spend.cap", 8))
        H.undo(who="tester")
        self.assertEqual(L.resolve("spend.cap").value, 10, "the second undo goes one further back, not back to 6")

    def test_a_third_undo_removes_the_first_value_and_a_fourth_has_nothing(self):
        self.three_changes()
        for _ in range(3):
            H.undo()
        self.assertEqual(L.resolve("spend.cap").layer, "default")
        with self.assertRaises(L.Refused) as cm:
            H.undo()
        self.assertIn("nothing to undo", str(cm.exception))

    def test_undo_writes_its_own_row_that_names_the_row_it_reverses(self):
        self.three_changes()
        H.undo(who="tester")
        last = self.log_lines()[-1]
        self.assertEqual((last["undo_of"], last["who"], last["value"]), (3, "tester", 8))
        self.assertIn("undo", last["why"])

    def test_undo_of_an_unset_puts_the_value_back(self):
        L.set("machine", "spend.cap", 10)
        L.unset("machine", "spend.cap")
        H.undo()
        self.assertEqual(L.resolve("spend.cap").value, 10)

    def test_undo_goes_through_the_write_path_so_a_pinned_change_is_refused(self):
        L.set("project", "spend.cap", 50, p="fm")
        L.set("project", "spend.cap", 20, p="fm")
        P.pin("spend.cap", 20, "machine", tighten="lower", who="boss", why="the cap holds")
        with self.assertRaises(L.Refused) as cm:
            H.undo()  # restoring 50 would loosen the pin
        self.assertIn("boss", str(cm.exception))
        self.assertEqual(L.resolve("spend.cap", p="fm").value, 20)

    def test_undo_of_a_change_the_log_does_not_explain_is_refused(self):
        L.set("machine", "spend.cap", 10)
        L.set("machine", "spend.cap", 8)
        L.set("machine", "spend.cap", 5)
        with open(self.state("machine.json"), "w", encoding="utf-8") as fh:
            json.dump({"spend.cap": 99}, fh)  # changed behind the log
        with self.assertRaises(L.Refused) as cm:
            H.undo()
        self.assertIn("changed since", str(cm.exception))
        self.assertEqual(L.resolve("spend.cap").value, 99)
        H.undo(force=True)
        self.assertEqual(L.resolve("spend.cap").value, 8)

    def test_undo_of_a_row_from_before_old_values_were_logged_is_refused(self):
        os.makedirs(self.state(), exist_ok=True)
        with open(self.state("log.jsonl"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": "2026-01-01T00:00:00Z", "layer": "machine", "key": "spend.cap", "value": 10,
                                 "who": "x", "why": None, "p": None, "task": None, "org": None}) + "\n")
        with self.assertRaises(L.Refused) as cm:
            H.undo()
        self.assertIn("old value", str(cm.exception))

    def test_undo_for_one_key_skips_the_newer_changes_of_others(self):
        L.set("machine", "spend.cap", 10)
        L.set("machine", "spend.cap", 8)
        L.set("machine", "drive.on", True)
        H.undo(key="spend.cap")
        self.assertEqual(L.resolve("spend.cap").value, 10)
        self.assertTrue(L.resolve("drive.on").value)

    def test_project_and_org_scope_come_back_from_the_row(self):
        L.set("project", "spend.cap", 30, p="fm")
        L.set("project", "spend.cap", 25, p="fm")
        L.set("org", "spend.cap", 40, org="acme")
        H.undo()
        self.assertEqual(self.orgs.read("acme"), {})
        H.undo()
        self.assertEqual(L.resolve("spend.cap", p="fm").value, 30)

    def test_a_refused_undo_writes_nothing_and_stays_undoable(self):
        L.set("machine", "spend.cap", 10)
        L.set("machine", "spend.cap", 8)
        with open(self.state("machine.json"), "w", encoding="utf-8") as fh:
            json.dump({"spend.cap": 99}, fh)
        before = len(self.log_lines())
        with self.assertRaises(L.Refused):
            H.undo()
        self.assertEqual(len(self.log_lines()), before)
        self.assertEqual(self.read_json("machine.json"), {"spend.cap": 99})


class Recovery(HistoryBase):
    def test_incomplete_tail_cannot_silently_undo_the_previous_change(self):
        L.set("machine", "spend.cap", 9)
        with open(self.state("log.jsonl"), "a", encoding="utf-8") as f:
            f.write('{"layer":"machine"')
        self.assertEqual(len(H.rows()), 1)
        with self.assertRaises(L.Refused):
            H.undo()
        self.assertEqual(L.resolve("spend.cap").value, 9)

    def test_preflight_checks_the_entire_batch_before_any_restore(self):
        L.set("project", "spend.cap", 50, p="fm")
        P.pin("spend.cap", 20, "machine", tighten="lower", who="owner", why="limit")
        L.set("project", "spend.cap", 20, p="fm", extra={"batch": "pair"})
        L.set("project", "drive.on", True, p="fm", extra={"batch": "pair"})
        before = H.rows()
        with self.assertRaisesRegex(L.Refused, "owner"):
            H.undo()
        self.assertEqual(H.rows(), before)
        self.assertTrue(L.resolve("drive.on", p="fm").value)

    def test_old_reference_rows_are_hidden_by_the_current_catalogue(self):
        os.makedirs(self.state(), exist_ok=True)
        with open(self.state("log.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps(dict(key="vault.key", layer="machine", value="OLD_ENTRY", who="before")) + "\n")
        self.assertNotIn("OLD_ENTRY", repr(H.rows()))
        self.assertNotIn("OLD_ENTRY", H.render(H.rows()))
        self.assertNotIn("OLD_ENTRY", repr(H.diff()))

    def test_an_undo_checks_and_restores_under_the_same_lock(self):
        L.set("machine", "spend.cap", 10)
        observed = []
        real, current = L._write, H._now_value
        def locked(call, *args):
            held = L.core.lock_hold(self.state("pins.json.lock"), blocking=False)
            observed.append(held is None)
            if held is not None:
                with held:
                    pass
            return call(*args)
        with mock.patch.object(L, "_write", lambda *args: locked(real, *args)), \
                mock.patch.object(H, "_now_value", lambda row: locked(current, row)):
            H.undo()
        # every read of the current value and the write ran under the lock (T-10858: an unset restore also reads the
        # current value once more, to tell an unlogged earlier reversal from a write still to do)
        self.assertGreaterEqual(len(observed), 2)
        self.assertTrue(all(observed), observed)


class Batches(HistoryBase):
    def test_partial_undo_names_every_restored_row_and_retains_the_audit_warning(self):
        for key, value in (("spend.cap", 10), ("drive.on", True)):
            L.set("machine", key, value, extra={"batch": "pair"})
        log = L._log

        def fail_last(rec):
            if rec.get("undo_of") == 1:
                raise OSError("private")
            log(rec)

        with mock.patch.object(L, "_log", side_effect=fail_last), self.assertRaises(L.WrittenNotLogged) as cm:
            H.undo()
        self.assertIn("#2, #1", str(cm.exception))
        self.assertNotIn("undo again", str(cm.exception))
        self.assertFalse(cm.exception.may_be_recorded)
        self.assertIsNone(cm.exception.__context__)
        self.assertEqual([L.resolve(k).layer for k in ("drive.on", "spend.cap")], ["default", "default"])

    def test_an_audit_failure_before_the_last_row_says_undo_again_and_names_what_remains(self):
        # Post-merge review: a written-but-unlogged row mid-batch stopped the undo without saying older rows remain
        for key, value in (("spend.cap", 10), ("drive.on", True)):
            L.set("machine", key, value, extra={"batch": "pair"})
        log = L._log

        def fail_first(rec):
            if rec.get("undo_of") == 2:
                raise OSError("private")
            log(rec)

        with mock.patch.object(L, "_log", side_effect=fail_first), self.assertRaises(L.WrittenNotLogged) as cm:
            H.undo()
        msg = str(cm.exception)
        self.assertIn("rows already reversed: #2", msg)
        self.assertIn("undo again for the rest: #1", msg)
        self.assertNotIn("private", msg)
        self.assertIsNone(cm.exception.__context__)
        self.assertEqual(L.resolve("drive.on").layer, "default")
        self.assertEqual(L.resolve("spend.cap").value, 10)
        # Review: the advice must work. Row #2 was reversed but its undo row never logged, so it is still pending; the
        # retry sees the layer already holds #2's old value, records that undo, and goes on with the rest
        done = H.undo()
        self.assertEqual([d["n"] for d in done], [2, 1])
        self.assertEqual([L.resolve(k).layer for k in ("drive.on", "spend.cap")], ["default", "default"])
        # what is left to undo is only the undo itself (a redo), never the original rows #1 and #2
        self.assertTrue(all(r.get("undo_of") for entry in H.pending() for r in entry))

    def test_a_value_set_outside_the_log_is_still_refused(self):
        # The already-restored pass covers only the layer holding exactly the row's old value; any other value set
        # outside this log is still refused without force
        L.set("machine", "spend.cap", 10)
        L._write("machine", "spend.cap", 7, None, None, None)
        with self.assertRaisesRegex(L.Refused, "has changed since row #1"):
            H.undo()

    def test_an_undo_over_a_layer_already_back_at_the_old_value_says_so_in_its_row(self):
        # Review: a value put back by hand to the row's old one is accepted (nothing outside is overwritten), but the undo
        # row must not read as a reversal this command made
        L.set("machine", "spend.cap", 10)
        L.set("machine", "spend.cap", 7)
        L._write("machine", "spend.cap", 10, None, None, None)
        H.undo()
        last = self.log_lines()[-1]
        self.assertEqual((last["undo_of"], last["value"]), (2, 10))
        self.assertIn("already held", last["why"])
        self.assertEqual(L.resolve("spend.cap").value, 10)

    def test_a_refusal_mid_batch_carries_no_context(self):
        # The Refused branch raised `from None` inside its except, which keeps the cause on __context__
        for key, value in (("spend.cap", 10), ("drive.on", True)):
            L.set("machine", key, value, extra={"batch": "pair"})
        restore = H._restore

        def refuse_second(row, who, batch):
            if row["n"] == 1:
                raise L.Refused("store refused")
            return restore(row, who, batch)

        with mock.patch.object(H, "_restore", side_effect=refuse_second), self.assertRaises(L.Refused) as cm:
            H.undo()
        self.assertIn("rows already reversed: #2; undo again for the rest", str(cm.exception))
        self.assertIsNone(cm.exception.__context__)

    def test_a_store_write_error_mid_batch_names_the_rows_reversed_without_its_text(self):
        # Review of the T-10858 repairs: an OSError from the store write (disk full on the second row) escaped raw, so
        # the reversed first row went unnamed and the error's text (a state path) reached the message
        for key, value in (("spend.cap", 10), ("drive.on", True)):
            L.set("machine", key, value, extra={"batch": "pair"})
        write = L._write

        def full_on_spend_cap(layer, key, *rest):
            if key == "spend.cap":
                raise OSError(28, "No space left on device", "/private-detail/machine.json")
            return write(layer, key, *rest)

        with mock.patch.object(L, "_write", side_effect=full_on_spend_cap), self.assertRaises(L.Refused) as cm:
            H.undo()
        msg = str(cm.exception)
        self.assertIn("rows already reversed: #2; undo again for the rest", msg)
        self.assertIn("OSError", msg)
        self.assertNotIn("private-detail", msg)
        self.assertIsNone(cm.exception.__context__)
        self.assertEqual([r["n"] for r in H.pending()[0]], [1], "only the unwritten row is still pending")

    def test_rows_of_one_batch_are_one_entry_that_one_undo_reverses(self):
        L.set("machine", "spend.cap", 10, extra={"batch": "b1"})
        L.set("machine", "drive.on", True, extra={"batch": "b1"})
        L.set("machine", "spend.cap", 9)
        self.assertEqual(len(H.entries()), 2)
        H.undo()  # the plain 9
        self.assertEqual(L.resolve("spend.cap").value, 10)
        done = H.undo()
        self.assertEqual({d["key"] for d in done}, {"spend.cap", "drive.on"})
        self.assertEqual(L.resolve("spend.cap").layer, "default")
        self.assertFalse(L.resolve("drive.on").value)

    def test_an_unknown_extra_field_is_refused(self):
        with self.assertRaises(L.Refused):
            L.set("machine", "spend.cap", 10, extra={"who": "someone else"})
        self.assertFalse(os.path.exists(self.state("log.jsonl")))


class Diff(HistoryBase):
    def test_diff_is_the_net_change_per_key(self):
        L.set("machine", "spend.cap", 10)
        L.set("machine", "spend.cap", 8)
        L.set("machine", "drive.on", True)
        L.unset("machine", "drive.on")
        net = {(d["layer"], d["key"]): (d["old"], d["new"]) for d in H.diff()}
        self.assertEqual(net, {("machine", "spend.cap"): (None, 8)})

    def test_diff_since_a_row_number(self):
        L.set("machine", "spend.cap", 10)
        L.set("machine", "spend.cap", 8)
        L.set("machine", "spend.cap", 6)
        net = H.diff(since=2)
        self.assertEqual([(d["old"], d["new"]) for d in net], [(8, 6)])
