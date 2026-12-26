"""T-8328: exercise real pilot answers through the trigger and the watchdog's one-day exception census."""
# map-links: plugin/lib/sampo/watchdog.py plugin/lib/sampo/pilotsig.py plugin/lib/sampo/lanepilot.py
import io
import unittest

from helpers import ForemanTestCase
from sampo import lanepilot, pilotsig, watchdog


def event(n, reason, *, verdict=False, outcome="exception", tip=None):
    tid = f"T-{n:04d}"
    answer = lanepilot.answer(dict(tid=tid, outcome=outcome, reason=reason, verdict=verdict,
                                   lenses=["intent"], findings=[], model="", seconds=1.0))
    data = pilotsig._answer(answer, tid)
    data["tip"] = tip if tip is not None else f"{n:012x}"
    return {"task": tid, "event": "pilot_done", "data": data}


class ExceptionCensus(unittest.TestCase):
    def test_changes_needed_2026_11_26_uncommitted_fix_polls_do_not_multiply_one_failure(self):
        why = "changes needed: intent after 1 fix round (the fix session made no commit)"
        one = event(6871, why)
        self.assertEqual(watchdog.pilot_repeats([one] * 4), (0, None, ""))
        rows = [one, one, event(6859, why), event(6851, why)]
        self.assertEqual(watchdog.pilot_repeats(rows), (3, "T-6851", why))

    def test_changes_needed_2026_11_27_waiting_for_builder_is_not_a_failed_merge(self):
        wait = "reviewed at 11f, changes needed: waiting for the builder's next commit"
        self.assertEqual(watchdog.pilot_repeats([event(n, wait) for n in range(3)]), (0, None, ""))
        failed = "not awaiting a merge (its last merge failed)"
        self.assertEqual(watchdog.pilot_repeats([event(n, failed) for n in range(3)]), (3, "T-0002", failed))

    def test_changes_needed_2026_11_28_refused_review_still_surfaces_across_tips(self):
        why = "changes needed: intent after 3 fix rounds (fm audit run: no verdict for intent)"
        rows = [event(n, why) for n in range(3)]
        rows.extend(event(n, why, verdict=True) for n in range(3, 7))
        self.assertEqual(watchdog.pilot_repeats(rows), (3, "T-0002", why))

    def test_changes_needed_2026_11_29_dirty_lane_and_spent_rounds_never_hoist_a_task(self):
        why = "changes needed: edge with no fix round run (the lane holds uncommitted work before the fix session)"
        rows = [event(n, why, verdict=True) for n in range(4)]
        rows += [event(n, "changes needed: edge after 1 fix round", outcome=lanepilot.ROUNDS_SPENT) for n in range(4)]
        self.assertEqual(watchdog.pilot_repeats(rows), (0, None, ""))

    def test_budget_exception_the_hold_does_not_hide_a_real_budget_reader_error(self):
        held = "budget: audit would spend more than the daily limit"
        rows = [event(n, held, verdict=True) for n in range(5)]
        defect = "budget: cannot read the session ledger"
        rows += [event(n, defect) for n in range(3)]
        self.assertEqual(watchdog.pilot_repeats(rows), (3, "T-0002", defect))

    def test_fm_audit_run_exception_legacy_missing_tips_remain_independent_observations(self):
        why = "fm audit run: no verdict for intent (refused: its Read or Grep was denied again)"
        rows = [event(n, why, tip="") for n in range(3)]
        for row in rows:
            row["data"].pop("verdict")
            row["data"].pop("tip")
        self.assertEqual(watchdog.pilot_repeats(rows), (3, "T-0002", why))

    def test_sampo_exception_only_structured_gate_verdicts_are_ignored(self):
        why = "sampo: refused: the close would refuse this lane: audit missing"
        rows = [event(n, why, verdict=lanepilot._gate_refusal(why)) for n in range(3)]
        self.assertEqual(watchdog.pilot_repeats(rows), (0, None, ""))
        for row in rows:
            row["data"]["verdict"] = "true"
        self.assertEqual(watchdog.pilot_repeats(rows), (3, "T-0002", why))

    def test_next_reason_exception_a_sweep_footer_preserves_the_real_refusal(self):
        why = "sampo: refused: the close would refuse this lane: the required check is missing"
        answer = lanepilot.answer(dict(tid="T-5365", outcome="exception", reason=why, verdict=True,
                                       lenses=[], findings=[], model="", seconds=1.0))
        out = io.BytesIO((answer + "\nNext: sampo next\n").encode())
        row, answered = lanepilot._child_row("T-5365", 1, out, io.BytesIO())
        self.assertTrue(answered)
        self.assertEqual((row["reason"], row["verdict"]), (why, True))


class DetachedRefusal(ForemanTestCase):
    """A builder return and a sweep must hold the same unresolved accept gate."""

    def setUp(self):
        super().setUp()
        from sampo import core as c
        self.fm("init")
        self.tid = self.fm_json("task", "new", "Check progress", "--type", "FIX", "--tier", "S",
                                "--ac", "ok :: true", "--step", "fix it")["id"]
        self.p = c.find_project(self.repo)
        self.tip = "abc12345" * 5
        self.why = (f"sampo: refused: {self.tid} not accepted, nothing recorded: the close would refuse this lane: "
                    "audit missing: adversary")

    def settle(self, verdict):
        row = dict(tid=self.tid, outcome="exception", reason=self.why, verdict=verdict, lenses=["adversary"],
                   model="", findings=[], seconds=1.0)
        res = pilotsig._answer(lanepilot.answer(row), self.tid)
        res["seconds"] = row["seconds"]
        self.assertTrue(pilotsig._settle(self.p, self.tid, res, "tip:" + self.tip, self.tip))

    def test_sampo_exception_detached_verdict_neither_charges_nor_relaunches_at_the_same_gate(self):
        from unittest import mock
        from sampo import core as c, train
        self.settle(True)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(pilotsig.exception_total(b.meta, self.tip), 0)
        self.assertTrue(lanepilot._gate_wait(self.p, b, self.tip))
        self.assertFalse(lanepilot._gate_wait(self.p, b, "b" * 40))
        with mock.patch.object(pilotsig, "_off", return_value=False), mock.patch.object(train, "_ask_pilot") as ask, \
                mock.patch.object(train, "_seconds_since", return_value=train.EXCEPTION_COOLDOWN_S + 5):
            note, reviewing = train._review_ask(self.p, b, self.tip, True, set())
        ask.assert_not_called()
        self.assertIn("close gate refused", note)
        self.assertFalse(reviewing)
        self.assertNotIn("accepted_at", b.meta)

    def test_sampo_exception_a_real_failure_with_the_same_text_still_spends_a_try(self):
        from sampo import core as c
        self.settle(False)
        b = c.find_brief(self.p, self.tid)
        self.assertFalse(lanepilot._gate_wait(self.p, b, self.tip))
        self.assertEqual(pilotsig.exception_total(b.meta, self.tip), 1)

    def test_sampo_exception_unrelated_task_is_not_held(self):
        self.why = self.why.replace(self.tid, "T-9989")
        self.assert_retries()

    def test_sampo_exception_retryable_refusal_is_not_held(self):
        self.why = self.why.replace("audit missing: adversary", "speed: the lane's diff can't be read")
        self.assert_retries()

    def assert_retries(self):
        from sampo import core as c
        self.settle(True)
        b = c.find_brief(self.p, self.tid)
        self.assertFalse(lanepilot._gate_wait(self.p, b, self.tip))
        self.assertEqual(pilotsig.exception_total(b.meta, self.tip), 1)

    def test_sampo_exception_new_close_evidence_and_scope_release_the_sweep_hold(self):
        from sampo import core as c
        lanepilot._note_gate(self.p, self.tid, self.tip, self.why)
        b = c.find_brief(self.p, self.tid)
        self.assertTrue(lanepilot._gate_wait(self.p, b, self.tip))
        b.append_log("routine note")
        self.assertTrue(lanepilot._gate_wait(self.p, b, self.tip))
        b.set_section("Regression test", "red to green")
        self.assertFalse(lanepilot._gate_wait(self.p, b, self.tip))
        b = c.find_brief(self.p, self.tid)
        b.meta["scope"] = ["changed.py"]
        self.assertFalse(lanepilot._gate_wait(self.p, b, self.tip))
        b = c.find_brief(self.p, self.tid)
        b.add_audit("adversary", "review", "ok", tree=self.tip[:12])
        self.assertFalse(lanepilot._gate_wait(self.p, b, self.tip))
