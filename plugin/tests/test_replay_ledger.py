"""T-10729: the ledger replayed through the runner's and pilot's decisions, dry: each decision finds the task state the
ledger had then, the divergences name the events where the recorded outcome disagrees with what the pilot would have
done, and the replay itself writes nothing and starts nothing."""
import os
from unittest import mock

from helpers import ForemanTestCase, read_text

from sampo import core as c
from sampo import ledgerreplay as lr


class LedgerReplay(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.ledger = os.path.join(self.p.dir, "ledger.jsonl")

    def log(self, event, task="T-1", **data):
        c.log_event(self.p, event, task=task, data=data)

    def lines(self):
        return read_text(self.ledger).splitlines()

    def test_decisions_see_the_state_the_ledger_had_then(self):
        self.log("accepted")
        self.log("changes_asked")
        self.log("accepted")
        self.log("lane_merge")
        rows = list(lr.replay(self.p))
        self.assertEqual([e["event"] for e, _, _ in rows], ["accepted", "changes_asked", "accepted", "lane_merge"])
        self.assertEqual([d for _, d, _ in rows], ["accept", "changes asked", "accept", "land"])
        self.assertFalse(rows[0][2]["accepted"])  # before its own accept
        self.assertTrue(rows[1][2]["accepted"])  # the accept before it stood
        self.assertEqual(rows[3][2]["changes"], 1)  # the state counts the changes asked before the land

    def test_accept_then_red_or_changes_is_a_divergence(self):
        self.log("accepted")
        self.log("ran_red", cmd="x")
        self.log("accepted", task="T-2")
        self.log("changes_asked", task="T-2")
        found = lr.divergences(lr.replay(self.p))
        self.assertEqual([(d["class"], d["task"]) for d in found],
                         [("accepted_then_red", "T-1"), ("accepted_then_changes", "T-2")])

    def test_a_new_tip_voids_the_accept_and_a_hand_land_is_not_a_divergence(self):
        self.log("accepted")
        self.log("return_tip", tip="abc")  # a new tip: the accept covered the old one
        self.log("ran_red", cmd="x")  # a red on the new tip is the work in progress, not a reversed accept
        self.log("lane_merge", task="T-8")  # the pilot never handled T-8: a hand land, not a divergence
        self.assertEqual(lr.divergences(lr.replay(self.p)), [])

    def test_land_without_accept_and_stall_and_failed_fix_are_divergences(self):
        self.log("pilot_review", task="T-3")
        self.log("lane_merge", task="T-3")
        self.log("pilot_done", task="T-4", outcome="exception", why="ran past 1200 s")
        self.log("pilot_fix", task="T-5", ok=False, why="the edit hook refused")
        found = {d["class"]: d for d in lr.divergences(lr.replay(self.p))}
        self.assertEqual(set(found), {"land_without_accept", "pilot_exception", "fix_round_failed"})
        self.assertEqual(found["pilot_exception"]["why"], "ran past 1200 s")
        self.assertEqual(found["fix_round_failed"]["event"], "pilot_fix")

    def test_exception_reasons_are_broken_down_with_digits_folded(self):
        self.log("pilot_done", task="T-1", outcome="exception", why="not awaiting a merge after 12 s")
        self.log("pilot_done", task="T-2", outcome="exception", why="not awaiting a merge after 99 s")
        self.log("pilot_done", task="T-3", outcome="exception", why="")
        rep = lr.report(self.p)
        self.assertEqual(rep["classes"], {"pilot_exception": 3})
        self.assertEqual(rep["exception_reasons"],
                         {"not awaiting a merge after N s": 2, "no reason recorded": 1})

    def test_a_sweeps_exception_is_named_by_the_words_its_digest_stands_for_or_says_where_they_are(self):  # T-13912
        self.log("pilot_outcome", task="T-1", outcome="exception", sig="abc")  # a sweep's row holds the digest alone (T-10438)
        self.log("pilot_done", task="T-2", outcome="exception", why="tip moved", sig="abc")
        self.log("pilot_outcome", task="T-3", outcome="exception", sig="def")
        self.assertEqual(lr.report(self.p)["exception_reasons"],
                         {"tip moved": 2, "reason def, its words are on the task's brief (pilot_reason)": 1})

    def test_waits_and_spent_rounds_are_tallied_by_cause_apart_from_exceptions(self):  # T-8617
        self.log("pilot_done", task="T-1", outcome="waiting", code="not-awaiting-merge", why="not awaiting a merge")
        self.log("pilot_done", task="T-2", outcome="waiting", code="builder-running", why="waiting for the builder")
        self.log("pilot_done", task="T-3", outcome="rounds-spent", code="rounds-spent", why="after 2 fix rounds")
        self.log("pilot_done", task="T-4", outcome="exception", why="a real failure")
        self.log("pilot_retry_spent", task="T-5", tip="abc")
        self.log("resume_capped", task="T-6", why="x")
        self.log("lane_stop", task="T-7", kind="conflict", arg="x")
        rep = lr.report(self.p)
        self.assertEqual(rep["classes"], {"pilot_exception": 1}, "a wait or a spent round is no exception")
        self.assertEqual(rep["waits"], {"not-awaiting-merge": 1, "builder-running": 1})
        self.assertEqual(rep["causes"], {"not-awaiting-merge": 1, "builder-running": 1, "rounds-spent": 1,
                                         "pilot_retry_spent": 1, "resume_capped": 1, "lane_stop conflict": 1})

    def test_a_task_asked_to_change_three_times_is_one_loop(self):
        for _ in range(4):
            self.log("changes_asked", task="T-6")
        found = [d for d in lr.divergences(lr.replay(self.p)) if d["class"] == "changes_loop"]
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["task"], "T-6")

    def test_a_loop_tells_repeats_on_an_unchanged_tree_from_new_rounds(self):  # T-10889
        for task, trees in (("T-6", "aaab"), ("T-7", "abc"), ("T-8", "aa")):
            for tree in trees:
                self.log("changes_asked", task=task, who="lane-pilot", tree=tree * 12)
        found = {d["task"]: d for d in lr.divergences(lr.replay(self.p)) if d["class"] == "changes_loop"}
        self.assertEqual({t: (d["asks"], d["same_tree"]) for t, d in found.items()}, {"T-6": (4, 2), "T-7": (3, 0)})
        self.assertIn("4 times on this task, 2 of them on a tree already asked about", found["T-6"]["why"])
        self.assertIn("2  of the 7 asks in those loops came on a tree already asked about", self.fm("ledger-replay").stdout)

    def test_refused_stops_and_train_reds_are_distinct_from_conflicts_and_pilot_failures(self):
        self.log("lane_stop", kind="refused", arg="private diagnostic")
        self.log("lane_stop", kind="conflict", arg="private diagnostic")
        self.log("lane_stop", kind="merged")
        self.log("lane_stop", kind="other private diagnostic")
        self.log("lane_train_red", failing=["private diagnostic"])
        self.log("lane_train_red", blamed="bisection")
        self.log("pilot_done", outcome="exception", why="worker failed")
        rep = lr.report(self.p)
        self.assertEqual(rep["causes"], {"lane_stop refused": 1, "lane_stop conflict": 1, "lane_train_red": 2})
        self.assertEqual(rep["classes"], {"pilot_exception": 1})
        self.assertNotIn("private diagnostic", str(rep))

    def test_report_counts_classes_and_keeps_one_example_each(self):
        self.log("accepted")
        self.log("ran_red")
        self.log("accepted")
        self.log("ran_red")
        rep = lr.report(self.p)
        self.assertEqual(rep["decisions"], 4)
        self.assertEqual(rep["classes"], {"accepted_then_red": 2})
        self.assertEqual(rep["examples"]["accepted_then_red"]["event"], "ran_red")

    def test_what_if_names_the_runs_todays_limits_refuse_what_they_cost_and_what_they_would_hold(self):  # T-10729
        from sampo import lanepilot, train
        for _ in range(train.EXCEPTION_TRIES + 2):  # the last two are past today's limit at one tip
            self.log("review_cost", usd=0.5)
            self.log("pilot_done", outcome="exception", why="boom", tip="a" * 12, seconds=60)
        self.log("accepted")  # the tip never moved: today this lane would have waited for a person
        self.log("pilot_done", outcome="exception", why="boom", tip="b" * 12, seconds=60)  # a new tip has a budget of its own
        self.log("pilot_done", outcome="exception", why="old row")
        for _ in range(lanepilot.fix_rounds() + 2):
            self.log("pilot_fix", task="T-2", ok=True, usd=0.25)
        self.log("return_tip", task="T-2")
        self.log("accepted", task="T-2")
        got = lr.what_if(self.p)
        self.assertEqual(got, {"runs": 2, "fix_rounds": 1, "usd": 1.25, "minutes": 2.0, "held": 1, "unjudged": 1})
        self.assertEqual(lr.report(self.p)["what_if"], got)

    def test_replay_writes_nothing_and_starts_nothing(self):
        self.log("accepted")
        self.log("lane_merge")
        before = self.lines()
        with mock.patch("subprocess.run") as run, mock.patch("subprocess.Popen") as popen:
            lr.report(self.p)
        run.assert_not_called()
        popen.assert_not_called()
        self.assertEqual(self.lines(), before)

    def test_since_skips_older_decisions(self):
        self.log("lane_merge", task="T-7")
        rep = lr.report(self.p, since="9999-01-01")
        self.assertEqual(rep["decisions"], 0)
        self.assertEqual(rep["divergences"], 0)
