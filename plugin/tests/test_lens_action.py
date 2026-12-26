"""T-12188: a lens the precision ledger flags can be acted on: cut (kept on one lane in four) or retuned (a note), each
recorded in the ledger, lapsing after 14 days, and undone by one `sampo lens revert`."""
import datetime
import types
import unittest

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lensledger, lensyield


def _b(tid, tier="S"):
    return types.SimpleNamespace(tier=tier, id=tid, meta={})


def _ids_by_slot(want, n=60):
    """Task ids T-0001.. whose slot is `want` (0 keeps a cut lens; 1-3 drop it)."""
    return [f"T-{i:04d}" for i in range(1, 400) if lensledger.slot(f"T-{i:04d}") == want][:n]


class LensAction(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.flag("edge")  # F9 (T-12188): a cut is only for a lens the precision ledger flags; these tests cut edge

    def flag(self, lens, rejected=12):
        """Rejected findings for a lens: its precision is 0, so the ledger flags it for a cut."""
        for _ in range(rejected):
            c.log_event(self.p, "finding", data={"lens": lens, "verdict": "rejected", "class": "noise"})

    def test_a_cut_of_a_lens_the_ledger_does_not_flag_is_refused(self):  # F9 (T-12188): an unflagged lens is not cut
        with self.assertRaises(ValueError):
            lensledger.act(self.p, "intent", "cut", "noise")
        self.assertNotIn("intent", lensledger.actions(self.p), "nothing was recorded")
        self.assertIn("edge", lensledger.flags(self.p), "control: the flagged lens is the one a cut may name")

    def days_ago(self, days):
        t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)
        return t.strftime("%Y-%m-%dT%H:%M:%SZ")

    def test_act_records_the_cut_and_actions_lists_it(self):
        lensledger.act(self.p, "edge", "cut", "precision 0.10")
        live = lensledger.actions(self.p)
        self.assertEqual(live["edge"]["action"], "cut")
        self.assertEqual(c.ledger_tail(self.p, 20, kinds=("lens_action",))[-1]["data"]["why"], "precision 0.10")

    def test_act_rejects_an_unknown_action(self):
        with self.assertRaises(ValueError):
            lensledger.act(self.p, "edge", "delete")

    def test_revert_of_one_lens_clears_only_that_lens(self):
        lensledger.act(self.p, "edge", "cut")
        lensledger.act(self.p, "intent", "retune")
        self.assertEqual(lensledger.revert(self.p, "edge"), ["edge"])
        self.assertEqual(sorted(lensledger.actions(self.p)), ["intent"])

    def test_revert_with_no_lens_clears_every_action(self):
        lensledger.act(self.p, "edge", "cut")
        lensledger.act(self.p, "intent", "retune")
        self.assertEqual(lensledger.revert(self.p), ["edge", "intent"])
        self.assertEqual(lensledger.actions(self.p), {})

    def test_a_later_act_replaces_an_earlier_one_and_a_revert_is_kept_in_the_ledger(self):
        lensledger.act(self.p, "edge", "cut")
        lensledger.act(self.p, "edge", "retune")
        self.assertEqual(lensledger.actions(self.p)["edge"]["action"], "retune")
        lensledger.revert(self.p, "edge")
        self.assertNotIn("edge", lensledger.actions(self.p))
        kinds = [e["data"]["action"] for e in c.ledger_tail(self.p, 20, kinds=("lens_action",))]
        self.assertEqual(kinds, ["cut", "retune", "revert"])

    def test_an_action_lapses_after_fourteen_days(self):
        c.log_event(self.p, "lens_action", data={"lens": "edge", "action": "cut", "why": ""}, ts=self.days_ago(15))
        c.log_event(self.p, "lens_action", data={"lens": "intent", "action": "cut", "why": ""}, ts=self.days_ago(13))
        live = lensledger.actions(self.p)
        self.assertNotIn("edge", live, "a 15-day-old cut has lapsed: the next plan runs the lens in full")
        self.assertIn("intent", live)

    def test_cut_every_fourth_lane_only(self):
        lensledger.act(self.p, "edge", "cut")
        kept_on = [t for t in _ids_by_slot(0)]
        dropped_on = _ids_by_slot(1) + _ids_by_slot(2) + _ids_by_slot(3)
        for t in kept_on:
            self.assertEqual(lensledger.cut_on(self.p, t), set(), f"{t} is slot 0: it keeps the lens")
        for t in dropped_on[:60]:
            self.assertEqual(lensledger.cut_on(self.p, t), {"edge"}, f"{t} is in slots 1-3: the lens is cut")

    def test_the_adversary_lens_is_never_cut(self):
        with self.assertRaises(ValueError, msg="a cut the plan never applies must not be recorded as live"):
            lensledger.act(self.p, "adversary", "cut")
        self.assertNotIn("adversary", lensledger.actions(self.p))
        lensledger.act(self.p, "adversary", "retune")  # a retune only adds a note: allowed
        for t in _ids_by_slot(1, 10):
            self.assertEqual(lensledger.cut_on(self.p, t), set())

    def test_act_refuses_a_lens_no_review_runs_under(self):
        with self.assertRaises(ValueError):
            lensledger.act(self.p, "", "cut")
        with self.assertRaises(ValueError):
            lensledger.act(self.p, "made-up", "retune")

    def test_revert_star_clears_every_action_and_reports_them(self):
        lensledger.act(self.p, "edge", "cut")
        lensledger.act(self.p, "intent", "retune")
        self.assertEqual(lensledger.revert(self.p, "*"), ["edge", "intent"])
        self.assertEqual(lensledger.actions(self.p), {})

    def test_a_cut_is_dropped_by_the_skip_guards_and_keeps_the_adversary(self):
        b = _b(_ids_by_slot(1)[0])
        kept, out = lensyield.skips([], b, ["intent", "edge", "adversary"], "code", False, False, cut={"intent", "edge"})
        self.assertIn("adversary", kept, "the security reader stays")
        self.assertGreaterEqual(len(kept), 1, "never a lane with no lens (skips' own rule: one lens always stays)")
        self.assertTrue(out, "a cut takes at least one lens out")
        self.assertTrue(set(out) <= {"intent", "edge"})
        self.assertIn("cut by sampo lens act", next(iter(out.values())))

    def test_a_cut_never_applies_on_a_sensitive_or_probe_lane(self):
        b = _b(_ids_by_slot(1)[0])
        for sensitive, probe in ((True, False), (False, True)):
            kept, out = lensyield.skips([], b, ["intent", "edge", "adversary"], "code", sensitive, probe,
                                        cut={"intent", "edge"})
            self.assertEqual(kept, ["intent", "edge", "adversary"])
            self.assertEqual(out, {})

    def test_retune_adds_a_note_to_the_review_and_none_when_not_active(self):
        self.assertEqual(lensledger.retune_note(self.p), "")
        lensledger.act(self.p, "edge", "retune")
        note = lensledger.retune_note(self.p)
        self.assertIn("Lens edge is being retuned", note)
        lensledger.revert(self.p)
        self.assertEqual(lensledger.retune_note(self.p), "")

    def test_the_cli_acts_shows_and_reverts(self):
        self.fm("lens", "act", "edge", "cut", "--why", "low precision")
        self.assertIn("edge", self.fm("lens", "show").stdout)
        self.fm("lens", "revert", "edge")
        self.assertIn("No lens actions", self.fm("lens", "show").stdout)


if __name__ == "__main__":
    unittest.main()
