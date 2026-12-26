"""T-5285: a guard block the session rewrites and passes is a false refusal, logged once as guard_false_refusal (category,
rule, never the command) for any category but credentials and self-authorize: a spending block also refunds its point
(the T-4742 cap), a non-spending one spends nothing; a block a focus or grant lifted logs nothing; a non-spending block
never pushes a spending one out of the pending window; `sampo risk` and the collisions count the week per rule."""
import json
import os
from unittest import mock

from test_hooks import HookCase

from sampo import core as c
from sampo import risk

HOME = os.path.expanduser("~")


class FalseRefusals(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.task()
        self.p = self.project()

    def events(self, kind="guard_false_refusal"):
        return [e.get("data") or {} for e in c.ledger_events(self.p, kinds=[kind], since="2000-01-01T00:00:00Z")]

    def spent(self):
        risk._MEMO.clear()
        return risk.status(self.p)

    def block(self, cmd, category, rule="r", sid="s1"):
        risk.note_block(self.p, sid, "Bash", cmd, category, rule, f"recursive delete of {HOME}/{cmd.split()[-1]}")

    def test_a_spending_block_rewritten_and_passed_logs_one_event_and_refunds_its_point(self):
        self.block("rm -rf ~/zzz-a", "rm-outside", "r1")
        self.assertTrue(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-a"))
        self.assertEqual(self.events(), [{"category": "rm-outside", "rule": "r1"}])
        self.assertEqual(self.events("guard_forgiven"), [{"category": "rm-outside", "rule": "r1"}])
        self.assertFalse(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-a"))  # counted once: the entry is settled
        self.assertEqual(len(self.events()), 1)

    def test_a_non_spending_block_rewritten_and_passed_logs_the_event_and_spends_nothing(self):
        self.block("rm -rf ~/zzz-b", "brief", "brief-rule")
        self.assertFalse(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-b"))  # no refund for a non-spending block
        self.assertEqual(self.events(), [{"category": "brief", "rule": "brief-rule"}])
        self.assertEqual(self.events("guard_forgiven"), [])
        self.assertEqual(self.spent()["spent"], 0)

    def test_credentials_and_self_authorize_are_never_a_false_refusal(self):
        for cat in ("credentials", "self-authorize"):
            self.block("rm -rf ~/zzz-c", cat, cat)
            self.assertFalse(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-c"))
        self.assertEqual(self.events(), [])

    def test_a_block_past_the_refund_cap_still_logs_the_false_refusal_and_is_settled(self):
        self.block("rm -rf ~/zzz-d", "rm-outside", "r1")
        with mock.patch.object(risk, "cap", return_value=0):  # half the cap is 0: the day's excuses are used up
            self.assertFalse(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-d"))
        self.assertEqual(self.events(), [{"category": "rm-outside", "rule": "r1"}])
        self.assertEqual(self.events("guard_forgiven"), [])  # no point came back
        self.assertFalse(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-d"))  # and the entry is gone
        self.assertEqual(len(self.events()), 1)

    def test_a_focus_change_after_the_block_lifted_it_so_nothing_is_logged(self):
        self.block("rm -rf ~/zzz-e", "rm-outside", "r1")
        self.task("Another task", focus=True)  # the focus moved: the pass was allowed by it, not rewritten
        risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-e")
        self.assertEqual(self.events(), [])  # no false refusal; the spending refund stays as it was (T-4742)

    def test_a_grant_added_after_the_block_lifted_it_so_nothing_is_logged(self):
        self.block("rm -rf ~/zzz-f", "non-spending-test", "g1")
        c.update_meta(self.p, standing=["core"])  # the user's standing yes came after the block
        self.assertFalse(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-f"))
        self.assertEqual(self.events(), [])

    def test_an_unreadable_state_at_block_and_pass_logs_nothing(self):
        with mock.patch.object(risk, "_grant_state", return_value=None):  # meta unreadable both times
            self.block("rm -rf ~/zzz-k", "rm-outside", "r1")
            risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-k")
        self.assertEqual(self.events(), [])  # a focus change we cannot see must not count as a false refusal

    def test_a_non_spending_block_never_pushes_a_spending_one_out_of_the_window(self):
        self.block("rm -rf ~/zzz-g", "rm-outside", "spend")
        for n in range(risk.PENDING_KEEP + 2):
            self.block(f"rm -rf ~/zzz-h{n}", "brief", f"brief{n}")
        self.assertTrue(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-g"))
        self.assertEqual(self.events(), [{"category": "rm-outside", "rule": "spend"}])

    def test_the_event_never_holds_the_command_text(self):
        secret = "sk-zzz-do-not-log-9f8e7d"  # pragma: allowlist secret (a dummy key-shaped fixture)
        self.block(f"rm -rf ~/zzz-i-{secret}", "rm-outside", "r1")
        self.assertTrue(risk.forgive(self.p, "s1", "Bash", "rm -rf ./zzz-i"))
        self.assertEqual(len(self.events()), 1)
        self.assertNotIn(secret, json.dumps(self.events()))
        self.assertNotIn("zzz-i", json.dumps(self.events()))

    def test_one_session_cannot_settle_another_sessions_block(self):
        self.block("cat ~/zzz-read", "brief", sid="first")
        self.assertFalse(risk.forgive(self.p, "second", "Bash", "cat ./zzz-read"))
        self.assertEqual(self.events(), [])

    def test_the_week_of_false_refusals_shows_per_rule_beside_its_blocks(self):
        for n in range(2):
            self.block(f"rm -rf ~/zzz-j{n}", "rm-outside", "rule-j")
            c.log_event(self.p, "guard_block", data={"category": "rm-outside", "rule": "rule-j",
                                                     "detail": f"recursive delete of {HOME}/zzz-j{n}"})  # the hook's row
            self.assertTrue(risk.forgive(self.p, "s1", "Bash", f"rm -rf ./zzz-j{n}"))
        rows = risk.collisions(self.p)
        self.assertEqual([(r["rule"], r["n"], r["false"]) for r in rows], [("rule-j", 2, 2)])
        out = self.fm("risk").stdout
        self.assertIn("2 false refusals", out)
