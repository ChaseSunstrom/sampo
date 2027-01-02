"""T-5791: the live landing's behind verify must not stop silently. 2026-11-22: 133 merge records sat pending from 02:21
with no runner (a spawn that died with its caller was never retried), two trunk reds (T-5774, T-5782: docs, left_out,
EnvClassified and more) were found by builders hours later, about 20 closes were blocked on them, and a red between two
lanes that were each green alone had no one lane to revert. So: a stale pending record always gets a runner (pm_ensure,
asked by the land loop and the close sweep), the repo-shape modules run first and a shape red is recorded within that
short pass, and a shape red between two lanes green alone becomes one express FIX naming both, with the closes that fail
only on its classes queued to close again when it lands. All in temp repos with shell stand-ins for the suite."""
import io
import json
import os
import re
import subprocess
import tempfile
import time
import unittest.mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes
from sampo import release
from sampo import train

first = lambda text: json.JSONDecoder().raw_decode(text)[0]
OLD = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7200))
RED_BOTH = "[ -f a.txt ] && [ -f b.txt ] && { echo 'FAIL: t (m.B.t)'; exit 1; }; exit 0"  # red only when both lanes' files meet


class PmCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.mark = os.path.join(self.tmp, "order.txt")  # what ran, in order: a command writes to it by absolute path
        self.base = self.git("rev-parse", "HEAD")
        self.trunk = self.git("rev-parse", "--abbrev-ref", "HEAD")

    def env(self, **kv):
        for k, v in kv.items():
            os.environ[k] = v
            self.addCleanup(os.environ.pop, k, None)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout.strip()

    def task(self, title="Landed"):
        return first(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                             "--step", "s", "--json").stdout)["id"]

    def lane(self, name, text="x\n"):
        """A branch off the base holding one file: a lane that never saw what landed after the base."""
        self.git("checkout", "-qb", f"b-{name}", self.base)
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", self.trunk)

    def merge(self, name, tid):
        """A --no-ff merge of the lane, recorded pending like merge() does (no runner spawned)."""
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {name} ({tid})", f"b-{name}")
        sha = self.git("rev-parse", "HEAD")
        with unittest.mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, tid, self.repo)
        return sha

    def rec(self, sha):
        return slanes.pm_records(self.p)[sha]

    def ran(self):
        try:
            with open(self.mark) as f:
                return f.read().split()
        except OSError:
            return []


class PmKnownSelectors(unittest.TestCase):
    """T-8988. Discovery can reject a whole selection before it runs any of the remaining classes."""

    SHA = "a" * 40
    TIP = "b" * 40
    RED = (1, "FAIL: test_live (test_live.Live.test_live)\nAssertionError: live failure")
    MISS = (1, "run.py: no test matches test_old.Gone\n")

    def setUp(self):
        self.names = ["test_old.Gone", "test_live.Live"]
        self.commands = []
        self.cost = 7
        self.clock = 100
        self.tip = self.SHA
        patch = unittest.mock.patch
        self.enterContext(patch.dict(os.environ, FM_POSTMERGE_RERUN="again {classes}"))
        self.err = self.enterContext(patch("sys.stderr", new_callable=io.StringIO))
        self.enterContext(patch.object(slanes, "_trunk", return_value="main"))
        self.enterContext(patch.object(slanes, "_pm_anc", return_value=True))
        self.enterContext(patch.object(slanes, "_tree_lost", return_value=False))
        self.enterContext(patch.object(slanes, "_pm_known_red", return_value=self.names))
        self.enterContext(patch.object(slanes, "_git", side_effect=lambda path, *a, **kw:
                                       subprocess.CompletedProcess(a, 0, self.tip if path == "main" else self.SHA)))
        self.enterContext(patch.object(slanes, "cpu_env", return_value={}))
        self.enterContext(patch.object(c, "load_scaled", side_effect=lambda n: n))
        self.enterContext(patch.object(time, "monotonic", side_effect=lambda: self.clock))
        self.enterContext(patch.object(c, "run_command", side_effect=self.run_check))

    def run_check(self, wt, cmd, timeout, **kw):
        self.commands.append((cmd, timeout))
        self.assertEqual(kw["origin"], "verify")
        self.clock += self.cost
        return next(self.results)

    def probe(self, *results, cost=7):
        self.results, self.cost = iter(results), cost
        self.commands.clear()
        return slanes._pm_known_rerun(None, "main", "wt")

    def test_missing_name_retries_only_remaining_classes_and_keeps_the_real_failure(self):
        self.names.extend(["test_older.Gone", "test_more.Other"])
        missing = (1, "run.py: no test matches test_old::Gone, test_older.Gone\n")
        ran = self.probe(missing, self.RED)
        self.assertEqual(ran, self.RED)
        self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))
        self.assertEqual(self.commands, [("again " + " ".join(self.names), 900),
                                         ("again test_live.Live test_more.Other", 893)])
        self.assertIn("test_old.Gone", self.err.getvalue())
        self.assertIn("test_older.Gone", self.err.getvalue())

    def test_exit_five_isolates_the_missing_selector_in_either_order(self):
        for first in (True, False):
            with self.subTest(missing_first=first):
                if not first:
                    self.names.reverse()
                miss = (5, "no tests ran")
                ran = self.probe(miss, *([miss, self.RED] if first else [self.RED, miss]))
                self.assertEqual(ran, self.RED)
                self.assertEqual([cmd for cmd, _ in self.commands], ["again " + " ".join(self.names),
                                                                       *["again " + n for n in self.names]])
                self.assertIn("test_old.Gone", self.err.getvalue())

    def test_a_second_missing_name_does_not_hide_the_last_live_failure(self):
        self.names.insert(1, "test_second.Moved")
        ran = self.probe(self.MISS, (1, "run.py: no test matches test_second.Moved"), self.RED)
        self.assertEqual(ran, self.RED)
        self.assertEqual(self.commands[-1][0], "again test_live.Live")

    def test_only_the_whole_suite_can_clear_a_missing_class(self):
        for verdict in [(0, "OK"), (5, "")]:
            with self.subTest(verdict=verdict):
                ran = self.probe(self.MISS, verdict)
                self.assertEqual(len(self.commands), 2)
                self.assertFalse(slanes._pm_known_stands(self.SHA, *ran))
                self.assertEqual(self.names, ["test_old.Gone", "test_live.Live"])
                self.assertIn("test_old.Gone", self.err.getvalue())

    def test_incomplete_retry_and_exhausted_budget_hold_without_full_credit(self):
        for verdict in [(124, "timed out after 10s"), (0, "INCOMPLETE (one job)"), (1, "  not run class: test_x.X")]:
            with self.subTest(verdict=verdict):
                ran = self.probe(self.MISS, verdict)
                self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))
        ran = self.probe(self.MISS, cost=901)
        self.assertEqual(len(self.commands), 1)
        self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))

    def test_a_real_failure_or_cut_cannot_masquerade_as_a_missing_selector(self):
        for verdict in [(1, self.RED[1] + "\n" + self.MISS[1]), (1, self.MISS[1] + "INCOMPLETE (one job)")]:
            with self.subTest(verdict=verdict):
                ran = self.probe(verdict)
                self.assertEqual(ran, verdict)
                self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))
        with self.assertRaises(slanes._PmEnded):
            ran = self.probe(self.MISS, (143, ""))
            slanes._pm_known_stands(self.SHA, *ran)

    def test_a_single_stale_class_still_leaves_the_decision_to_the_whole_suite(self):
        self.names.pop()
        ran = self.probe((5, ""))
        self.assertEqual(len(self.commands), 1)
        self.assertFalse(slanes._pm_known_stands(self.SHA, *ran))
        self.assertIn("test_old.Gone", self.err.getvalue())

    def test_a_static_runner_or_unrelated_diagnostic_cannot_overwrite_the_selected_names(self):
        with unittest.mock.patch.dict(os.environ, FM_POSTMERGE_RERUN="static"):
            ran = self.probe((5, ""))
            self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))
            self.assertEqual(self.commands, [("static", 900)])
        ran = self.probe((1, "run.py: no test matches test_other.Missing"))
        self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))
        self.assertEqual(len(self.commands), 1)
        ran = self.probe((1, self.MISS[1] + "Ran 4 tests in 1s"))
        self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))
        self.assertEqual(len(self.commands), 1)

    def mock_scratch(self):
        patch = unittest.mock.patch.object
        self.enterContext(patch(slanes, "verify_scratch", side_effect=lambda *a: tempfile.mkdtemp()))
        self.enterContext(patch(c, "scratch_release"))

    def test_detached_checkout_and_load_wait_share_the_deadline(self):
        self.mock_scratch()
        self.tip = self.TIP
        with unittest.mock.patch.object(c, "wait_for_load", side_effect=lambda *a: setattr(self, "clock", self.clock + 450)):
            ran = self.probe(self.MISS)
        self.assertEqual(self.commands, [("again test_old.Gone test_live.Live", 450)])
        self.assertTrue(slanes._pm_known_stands(self.SHA, *ran))

    def test_probe_holds_on_surviving_failure_and_only_a_complete_sweep_resets_the_count(self):
        self.mock_scratch()
        patch = unittest.mock.patch.object
        for name, value in (("pm_shape_cmd", ""), ("_pm_uncached_due", True), ("_pm_strict_landing", False),
                            ("_pm_known_hold_start", None), ("_pm_known_hold_end", None), ("pm_cmd", "whole"),
                            ("_pm_suite_dispatch", (True, False)), ("_pm_suite_receipt", "whole")):
            self.enterContext(patch(slanes, name, return_value=value))
        full = self.enterContext(patch(slanes, "_pm_first_run", side_effect=[(0, "INCOMPLETE (one job)"), (0, "OK")]))
        credit = self.enterContext(patch(slanes, "pm_full_pass"))
        reset = self.enterContext(patch(slanes, "_pm_sweep_reset"))
        clear = self.enterContext(patch(slanes, "_pm_clear_inherited"))
        for result, expected, runs in ((self.RED, False, 0), ((0, "OK"), False, 1), ((0, "OK"), True, 2)):
            self.results = iter([self.MISS, result])
            held = []
            self.assertEqual(slanes._pm_green_at(None, "main", self.SHA, held=held, share=False), expected)
            self.assertEqual(held, [] if runs else [True])
            self.assertEqual(full.call_count, runs)
            for operation in (credit, reset, clear):
                self.assertEqual(operation.call_count, int(expected))

    def test_newer_trunk_is_pinned_for_the_whole_retry(self):
        self.tip = self.TIP
        with unittest.mock.patch.object(slanes, "_pm_cmd_at", side_effect=[self.MISS, self.RED]) as at:
            self.assertEqual(self.probe(), self.RED)
        self.assertEqual([call.args[1:3] for call in at.call_args_list],
                         [(self.TIP, "again test_old.Gone test_live.Live"), (self.TIP, "again test_live.Live")])
        self.assertFalse(self.commands)


class PmKnownRedCap(PmCase):
    """T-6831: a known-red rerun that holds a merge is no terminal timeout; T-6831 review: it holds on every pass, and no
    whole suite stands in for the known red."""

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0", FM_POSTMERGE_RERUN="exit 124")
        self.tid = self.task()
        self.lane("a.txt")
        self.sha = self.merge("a.txt", self.tid)
        os.environ.pop("FOREMAN_NO_BACKGROUND", None)

    def test_a_known_red_hold_past_two_still_runs_no_whole_suite_and_is_never_timeout(self):
        slanes.pm_set(self.p, self.sha, holds=2)
        with unittest.mock.patch.object(slanes, "_pm_known_red", return_value=["m.K"]):
            slanes.pm_verify(self.p, self.repo, self.sha)
        self.assertNotEqual(self.rec(self.sha)["state"], "timeout", "a hold is never a terminal timeout")
        self.assertEqual((self.rec(self.sha)["state"], self.rec(self.sha).get("holds")), ("pending", 3), "held again")
        self.assertNotIn("full", self.ran(), "no hold count lets the whole suite stand in for the known red")

    def test_a_known_red_hold_counts_holds_not_tries_so_a_timed_out_full_run_stays_pending(self):
        with unittest.mock.patch.object(slanes, "_pm_known_red", return_value=["m.K"]):
            slanes.pm_verify(self.p, self.repo, self.sha)
        rec = self.rec(self.sha)
        self.assertEqual((rec["state"], rec.get("holds"), rec.get("tries", 0)), ("pending", 1, 0),
                         "the first hold is a hold, not a timed-out try")
        self.assertNotIn("full", self.ran(), "a hold runs no whole suite")

    def test_a_known_red_that_never_clears_stops_holding_past_the_deadline(self):
        """T-6831 review: a known red that never clears holds the merge for PM_HOLD_S, then the whole suite decides it
        (the merge is no longer pending behind it)."""
        slanes._pm_known_hold_start(self.p, at=time.time() - slanes.PM_HOLD_S - 60)
        with unittest.mock.patch.object(slanes, "_pm_known_red", return_value=["m.K"]), \
                unittest.mock.patch.object(slanes, "_pm_uncached_due", return_value=True):
            slanes.pm_verify(self.p, self.repo, self.sha)
        self.assertIn("full", self.ran(), "past the deadline the whole suite decides the held merge")
        self.assertNotEqual(self.rec(self.sha)["state"], "pending", "the held merge stops blocking the queue")

    def test_known_hold_past_its_deadline_lets_the_full_suite_decide(self):
        """T-10744: a known-red hold past PM_HOLD_S never holds again: the probe reruns no known class, so no pass
        returns held, and the whole suite is the answer (the criterion's own name, for the close's verify command)."""
        slanes._pm_known_hold_start(self.p, at=time.time() - slanes.PM_HOLD_S - 60)
        self.assertTrue(slanes._pm_known_hold_past(self.p))
        held = []
        with unittest.mock.patch.object(slanes, "_pm_known_red", return_value=["m.K"]), \
                unittest.mock.patch.object(slanes, "_pm_uncached_due", return_value=True):  # a sweep is due
            slanes._pm_green_at(self.p, self.repo, self.sha, held=held, known=not slanes._pm_known_hold_past(self.p))
        self.assertEqual(held, [], "past the deadline a known red holds nothing")
        self.assertIn("full", self.ran(), "the whole suite decides")

    def test_a_merge_behind_an_expired_known_red_hold_is_not_held_by_it(self):
        self.lane("b.txt")
        other = self.merge("b.txt", self.task("Second"))
        slanes.pm_set(self.p, self.sha, state="inherited", classes=["m.K"])  # the older merge, judged past its hold
        slanes._pm_known_hold_start(self.p, at=time.time() - slanes.PM_HOLD_S - 60)
        with unittest.mock.patch.object(slanes, "_pm_known_red", return_value=["m.K"]), \
                unittest.mock.patch.object(slanes, "_pm_partial", return_value=None), \
                unittest.mock.patch.object(slanes, "_pm_uncached_due", return_value=True):  # a whole run is due
            slanes.pm_verify(self.p, self.repo, other)
        self.assertIn("full", self.ran(), "the expired hold does not stand in front of a later merge's verify")
        self.assertNotEqual(self.rec(other)["state"], "pending")

    def test_clearing_at_an_unrecorded_sha_clears_every_older_inherited_red(self):
        """T-6831: a revert or ship commit on main has no record; the whole suite green on it still clears the older reds."""
        os.makedirs(slanes._pm_dir(self.p), exist_ok=True)
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), "old.json"),
                       json.dumps({"sha": "old", "n": 0, "state": "inherited", "classes": ["m.K"]}))
        slanes._pm_clear_inherited(self.p, "unrecorded")
        self.assertEqual(slanes.pm_records(self.p)["old"]["classes"], [], "the older red is green now")

    def test_a_probe_holds_on_a_known_red_on_every_pass_and_runs_no_whole_suite(self):
        """T-6831 review: the head probe (_pm_green_at) holds on a known red on every pass, however many holds a merge has:
        no whole suite runs on the head in its place."""
        held, again = [], []
        with unittest.mock.patch.object(slanes, "_pm_known_red", return_value=["m.K"]), \
                unittest.mock.patch.object(slanes, "_pm_uncached_due", return_value=True):  # a full run is due each time
            self.assertFalse(slanes._pm_green_at(self.p, self.repo, self.sha, held=held))
            self.assertFalse(slanes._pm_green_at(self.p, self.repo, self.sha, held=again))
        self.assertEqual((held, again, self.ran()), ([True], [True], []), "the known red holds each pass; no suite runs")

    def test_the_known_rerun_is_bounded_whatever_the_load(self):
        got = []
        with unittest.mock.patch.object(slanes, "_pm_known_red", return_value=["m.K"]), \
                unittest.mock.patch.object(c, "load_scaled", lambda s: s * 40), \
                unittest.mock.patch.object(c, "run_command", lambda wt, cmd, t, **k: got.append(t) or (0, "")):
            slanes._pm_known_rerun(self.p, self.repo, self.repo)
        self.assertEqual(got, [slanes.PM_KNOWN_S * 3], "load 40 ran a known rerun for 10 h before the cap")

    def test_known_stands_on_a_still_red_class_or_a_timeout_and_not_on_green(self):
        self.assertTrue(slanes._pm_known_stands(self.sha, 124, "timed out"))
        self.assertFalse(slanes._pm_known_stands(self.sha, 0, ""))


class PmRespawn(PmCase):
    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD="exit 0", FM_POSTMERGE_RERUN="exit 0")
        self.tid = self.task()
        self.lane("a.txt")
        self.sha = self.merge("a.txt", self.tid)
        os.environ.pop("FOREMAN_NO_BACKGROUND", None)  # the test base sets it: pm_spawn is mocked below, never run

    def test_a_lost_last_receipt_wakes_one_verifier_even_when_no_merge_is_pending(self):
        green = slanes._pm_green_record(self.p, self.sha, expected=self.rec(self.sha))
        self.assertEqual(self.ensure(), 0, "the owner is still publishing")
        slanes.pm_set(self.p, self.sha, expected=green, receipt_pending={"token": green["receipt_pending"]["token"]})
        with unittest.mock.patch.object(slanes, "_pm_strict_landing", return_value=True):
            self.assertEqual(self.ensure(), 1)
            self.assertEqual(self.ensure(), 0, "the normal respawn interval still applies")

    def test_respawn_with_no_background_set_asks_for_nothing_and_logs_nothing(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        os.environ["FOREMAN_NO_BACKGROUND"] = "1"
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            self.assertFalse(slanes.pm_ensure(self.p, self.repo))
        self.assertEqual(spawn.call_count, 0)
        self.assertEqual([e for e in c.ledger_tail(self.p, 200) if e.get("event") == "postmerge_respawn"], [],
                         "no spawn was made, so none is said to be")
        self.assertFalse(os.path.exists(os.path.join(slanes._pm_dir(self.p), ".ensure")), "and no gap is started")

    def test_respawn_waits_for_launch_permission_without_spending_the_cooldown(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        mark = os.path.join(slanes._pm_dir(self.p), ".ensure")
        for switch, paused, live in (("SAMPO_NO_BACKGROUND", False, False), ("", True, False), ("", False, True)):
            with self.subTest(switch=switch, paused=paused, live=live), \
                    unittest.mock.patch.dict(os.environ, {switch: "1"} if switch else {}), \
                    unittest.mock.patch.object(c, "launch_paused", return_value=paused), \
                    unittest.mock.patch.object(slanes, "_pm_runner_live", return_value=live):
                self.assertEqual(self.ensure(), 0)
                self.assertFalse(os.path.exists(mark))
        self.assertEqual(self.ensure(), 1)
        self.assertEqual(self.rec(self.sha)["state"], "pending")

    def test_unreadable_launch_permission_does_not_spend_a_respawn_attempt(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        with unittest.mock.patch.object(c, "launch_paused", side_effect=OSError("missing metadata")):
            self.assertEqual(self.ensure(), 0)
        self.assertEqual(self.ensure(), 1)

    def test_detached_verify_rechecks_pause_even_for_a_direct_spawn(self):
        for switch, paused in (("SAMPO_NO_BACKGROUND", False), ("", True)):
            with self.subTest(switch=switch), \
                    unittest.mock.patch.dict(os.environ, {switch: "1"} if switch else {}), \
                    unittest.mock.patch.object(c, "launch_paused", return_value=paused), \
                    unittest.mock.patch.object(slanes.subprocess, "Popen") as start, \
                    unittest.mock.patch.object(c, "reap_later"):
                slanes.pm_spawn(self.p, self.repo)
                start.assert_not_called()
        self.assertEqual(self.rec(self.sha)["state"], "pending")

    def test_respawn_the_close_wait_asks_again_at_each_poll_not_once(self):
        with open(train.__file__) as f:
            src = f.read()
        body = src.split("    def wait_closes():", 1)[1].split("    def to_close", 1)[0]
        loop = body.split("while not closer.idle():", 1)[1]
        self.assertIn("ensure_pm()", loop, "a close that waits for hours is asked about at every poll")
        self.assertNotIn("ensure_pm()", body.split("while not closer.idle():", 1)[0])

    def test_respawn_the_post_merge_switches_are_test_overrides(self):
        for name in ("FM_POSTMERGE_CMD", "FM_POSTMERGE_RERUN", "FM_POSTMERGE_SHAPE"):
            self.assertIn(name, c.TEST_OVERRIDES)

    def ensure(self):
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            slanes.pm_ensure(self.p, self.repo)
        return spawn.call_count

    def test_respawn_a_pending_record_older_than_20_minutes_with_no_runner_gets_one(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        self.assertEqual(self.ensure(), 1)

    def test_respawn_leaves_a_fresh_record_alone(self):
        self.assertEqual(self.ensure(), 0, "just landed: its own spawn is on the way")

    def test_respawn_leaves_a_record_a_live_runner_holds_alone(self):
        slanes.pm_set(self.p, self.sha, at=OLD, state="running", pid=os.getpid())
        self.assertEqual(self.ensure(), 0)
        other = self.task("Other")
        self.lane("b.txt")
        sha2 = self.merge("b.txt", other)
        slanes.pm_set(self.p, sha2, at=OLD)  # pending behind it: the live runner takes it next
        self.assertEqual(self.ensure(), 0)

    def test_respawn_a_record_whose_runner_died_gets_one(self):
        slanes.pm_set(self.p, self.sha, at=OLD, state="running", pid=2 ** 22 + 12345)
        self.assertEqual(self.ensure(), 1)

    def test_respawn_asks_once_per_gap_not_at_every_tick(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            slanes.pm_ensure(self.p, self.repo)
            slanes.pm_ensure(self.p, self.repo)
        self.assertEqual(spawn.call_count, 1, "a runner that dies at once is not respawned every few seconds")
        with open(os.path.join(slanes._pm_dir(self.p), ".ensure"), "w") as f:
            json.dump({"t": time.time() - 3600}, f)
        self.assertEqual(self.ensure(), 1, "a gap later it tries again")

    def test_respawn_waits_for_nothing_when_a_conflict_already_holds_the_queue(self):
        slanes.pm_set(self.p, self.sha, at=OLD)
        other = self.task("Other")
        self.lane("b.txt")
        sha2 = self.merge("b.txt", other)
        slanes.pm_set(self.p, sha2, state="conflict", settle_head=self.git("rev-parse", "HEAD"))
        self.assertEqual(self.ensure(), 0, "a runner could do nothing: the conflict was checked at this HEAD")

    def test_T_4721_pending_sweep_wakes_one_verifier_without_another_merge(self):
        self.assertEqual([r["state"] for r in slanes.pm_records(self.p).values()], ["pending"])
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn, unittest.mock.patch.object(train, "start_verify"):
            train.land_merged(self.p, self.repo)
            spawn.assert_not_called()  # still fresh
            slanes.pm_set(self.p, self.sha, at=OLD)
            train.land_merged(self.p, self.repo)
            spawn.assert_called_once_with(self.p, self.repo)
            train._land_trains(self.p, self.repo, 1, [False])
            spawn.assert_called_once()  # same cooldown across both callers
            with open(os.path.join(slanes._pm_dir(self.p), ".ensure"), "w") as f:
                json.dump({"t": time.time() - slanes.PM_ENSURE_GAP_S - 1}, f)
            spawn.reset_mock()
            train._land_trains(self.p, self.repo, 1, [False])
            spawn.assert_called_once_with(self.p, self.repo)
        self.assertEqual(self.rec(self.sha)["state"], "pending", "a spawn is no verification result")

    def test_respawn_the_land_loop_and_the_close_sweep_both_ask_for_it(self):
        with unittest.mock.patch.object(slanes, "pm_ensure") as ens:
            train.land_merged(self.p, self.repo)
        self.assertEqual(ens.call_count, 1, "the close sweep")
        with unittest.mock.patch.object(slanes, "pm_ensure") as ens, unittest.mock.patch.object(train, "start_verify"):
            train._land_trains(self.p, self.repo, 1, [False])
        self.assertGreaterEqual(ens.call_count, 1, "the land loop")

    def test_respawn_none_without_a_suite_command(self):
        os.environ.pop("FM_POSTMERGE_CMD")
        slanes.pm_set(self.p, self.sha, at=OLD)
        self.assertEqual(self.ensure(), 0, "no suite, no verify to run")


class PmShapeFirst(PmCase):
    def setUp(self):
        super().setUp()
        self.shape_ish = f"echo shape >> {self.mark}; " + RED_BOTH
        self.full = f"echo full >> {self.mark}; " + RED_BOTH
        self.env(FM_POSTMERGE_SHAPE=self.shape_ish, FM_POSTMERGE_CMD=self.full, FM_POSTMERGE_RERUN=RED_BOTH)
        patcher = unittest.mock.patch.object(c, "REPO_SHAPE", ("m",))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.tid = self.task()

    def both(self):
        self.lane("a.txt")
        self.lane("b.txt")
        return self.merge("a.txt", self.tid), self.merge("b.txt", self.task("Other"))

    def test_shape_first_the_default_command_is_the_repo_shape_modules_of_this_repos_runner(self):
        os.environ.pop("FM_POSTMERGE_SHAPE")
        self.assertEqual(slanes.pm_shape_cmd(self.repo), "", "no runner here: no shape pass")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"))
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write("")
        self.assertEqual(slanes.pm_shape_cmd(self.repo), "python3 plugin/tests/run.py m")
        with open(os.path.join(self.repo, "plugin", "tests", "test_prompt_site_inventory.py"), "w"):
            pass
        self.assertEqual(slanes.pm_shape_cmd(self.repo), "python3 plugin/tests/run.py m test_prompt_site_inventory")
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("m", "test_prompt_site_inventory")):
            self.assertEqual(slanes.pm_shape_cmd(self.repo).count("test_prompt_site_inventory"), 1)
        # A new hook also changes three inventories outside test_docs. Use just the classes,
        # leaving browser rendering and mutation runs to the full suite.
        extra = ("test_showcase.NumbersAndPrivate", "test_showcase.Shape",
                 "test_smith_general.HookEventMatrix", "test_spar.Mutate")
        for name in extra:
            with open(os.path.join(self.repo, "plugin", "tests", name.split(".")[0] + ".py"), "w"):
                pass
        self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("m", "test_prompt_site_inventory", *extra)))
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("test_spar",)):
            self.assertNotIn("test_spar.Mutate", slanes.pm_shape_cmd(self.repo))
        self.env(FM_POSTMERGE_SHAPE="echo x")
        self.assertEqual(slanes.pm_shape_cmd(self.repo), "echo x")

    def test_shape_screens_the_outward_sink_inventory_in_the_short_pass(self):  # T-11805: every landing, force merges too
        os.environ.pop("FM_POSTMERGE_SHAPE")
        root = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(root)
        with open(os.path.join(root, "run.py"), "w"):
            pass
        name = "test_outward_sink_inventory"
        self.assertNotIn(name, slanes.pm_shape_cmd(self.repo).split(), "no such module in this repo: not named")
        with open(os.path.join(root, name + ".py"), "w"):
            pass
        self.assertEqual(slanes.pm_shape_cmd(self.repo).split().count(name), 1)
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("m", name)):
            self.assertEqual(slanes.pm_shape_cmd(self.repo).split().count(name), 1, "not repeated when REPO_SHAPE holds it")

    def test_shape_catches_switch_and_ancestry_errors_without_repeating_module_sweeps(self):
        os.environ.pop("FM_POSTMERGE_SHAPE")
        root = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(root)
        for mod in ("run", "test_core", "test_pm_reopen"):
            with open(os.path.join(root, mod + ".py"), "w"):
                pass
        reads = ("test_core.SampoEnvNames", "test_core.SampoNamedReads")
        ancestry = "test_pm_reopen.AncestorExitCodes"
        self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("m", *reads, ancestry)))
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("test_core", ancestry)):
            self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("test_core", ancestry)))

    def test_shape_catches_cross_module_launch_card_and_dispatch_drift_before_the_full_suite(self):
        os.environ.pop("FM_POSTMERGE_SHAPE")
        root = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(root)
        checks = ("test_child_launch.LaunchSites", "test_claude_gate.ClaudeGate",
                  "test_suite_hygiene.DeadFunctions", "test_live_map_coverage.LiveMap")
        for name in ("run", *checks):
            with open(os.path.join(root, name.partition(".")[0] + ".py"), "w"):
                pass
        self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("m", *checks)))
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("test_child_launch",)):
            self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("test_child_launch", *checks[1:])))

    def test_shape_checks_command_documentation_before_a_cold_suite(self):
        os.environ.pop("FM_POSTMERGE_SHAPE")
        root = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(root)
        for name in ("run.py", "test_doctor.py"):
            with open(os.path.join(root, name), "w"):
                pass
        check = "test_doctor.Checks.test_self_docs_match_the_code"
        self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("m", check)))
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("m", "test_doctor")):
            self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("m", "test_doctor")))

    def test_shape_checks_both_command_inventories_and_startup_rules_once_without_a_browser(self):
        os.environ.pop("FM_POSTMERGE_SHAPE")
        root = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(root)
        cases = ("test_showcase.Shape", "test_harness_parity.HarnessParity",
                 "test_no_prose.AlwaysLoaded", "test_no_prose.Inventory")
        for name in ("run", "test_showcase", "test_harness_parity", "test_no_prose"):
            with open(os.path.join(root, name + ".py"), "w"):
                pass
        self.assertEqual(slanes.pm_shape_cmd(self.repo),
                         c.repo_shape_cmd(("m", "test_showcase.NumbersAndPrivate", *cases)))
        # Complete module coverage already includes the two startup checks. An older
        # checkout with no parity module should still run both showcase checks.
        os.remove(os.path.join(root, "test_harness_parity.py"))
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("test_no_prose",)):
            self.assertEqual(slanes.pm_shape_cmd(self.repo),
                             c.repo_shape_cmd(("test_no_prose", "test_showcase.NumbersAndPrivate", cases[0])))

    def test_shape_exercises_review_return_and_scheduler_proof_before_the_full_suite(self):
        os.environ.pop("FM_POSTMERGE_SHAPE")
        root = os.path.join(self.repo, "plugin", "tests")
        os.makedirs(root)
        cases = ("test_lanepilot_fix.OneRound", "test_hooks.Subagents", "test_scheduler_flow.SchedulerFlow")
        for name in ("run", *cases):
            with open(os.path.join(root, name.split(".")[0] + ".py"), "w"):
                pass
        self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("m", *cases)))
        with unittest.mock.patch.object(c, "REPO_SHAPE", ("test_lanepilot_fix", cases[1])):
            self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("test_lanepilot_fix", *cases[1:])))
        os.remove(os.path.join(root, "test_hooks.py"))
        self.assertEqual(slanes.pm_shape_cmd(self.repo), c.repo_shape_cmd(("m", cases[0], cases[2])))

    def test_shape_first_a_green_shape_pass_goes_on_to_the_full_suite(self):
        self.lane("a.txt")
        sha = self.merge("a.txt", self.tid)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["shape", "full"])
        self.assertEqual(self.rec(sha)["state"], "green")

    def test_shape_first_a_shape_red_is_recorded_before_the_full_suite_runs(self):
        a, b = self.both()
        slanes.pm_run(self.p, self.repo)
        red = [r for r in slanes.pm_records(self.p).values() if r["state"] in ("red", "kept", "semantic")]
        self.assertEqual([r["classes"] for r in red], [["m.B"]])
        self.assertEqual(red[0]["sha"], b)
        self.assertTrue(red[0]["owed_suite"], "the suite it did not run is still owed")
        # the HEAD probe stopped at the shape pass, so it stands for nothing else: A is green only by a full run of its own
        # tree (the one "full" below), never "the rest of the suite green on HEAD" (that run never happened)
        self.assertEqual(self.ran(), ["shape", "shape", "full", "shape"], "b's red came after one real full run, on a")
        ra = self.rec(a)
        self.assertEqual((ra["state"], ra.get("covered_by"), ra.get("narrowed")), ("green", a, False))

    def test_shape_first_a_shape_only_probe_never_covers_a_merge_it_did_not_run_the_suite_on(self):
        a, b = self.both()
        with unittest.mock.patch.object(slanes, "_pm_green_at", return_value=False) as probe, \
                unittest.mock.patch.object(slanes, "pm_verify", return_value=False), \
                unittest.mock.patch.object(slanes, "_pm_first_red", return_value=1), \
                unittest.mock.patch.object(slanes, "_pm_cmd_green_at", return_value=False), \
                unittest.mock.patch.object(slanes, "_pm_cover") as cover:
            def stopped(p, main, sha, reds=None, short=None, **_):  # T-5936: part, since, heads
                if reds is not None:
                    reds.append("m.B")
                if short is not None:
                    short.append(True)  # the probe ended at the shape pass
                return False
            probe.side_effect = stopped
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(cover.call_count, 0, "no narrowing and no cover on a probe whose full suite never ran")

    def test_shape_first_a_shape_run_that_names_no_class_is_no_verdict_and_the_full_suite_decides(self):
        for shape in ("echo 'run.py: no test matches m.Gone'; exit 1", "exit 1", "echo 'run.py: m not started'; exit 1"):
            with self.subTest(shape=shape):
                self.env(FM_POSTMERGE_SHAPE=f"echo shape >> {self.mark}; " + shape, FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0")
                os.remove(self.mark) if os.path.exists(self.mark) else None
                self.lane(f"n{len(shape)}.txt")
                sha = self.merge(f"n{len(shape)}.txt", self.task())
                slanes.pm_run(self.p, self.repo)
                self.assertEqual(self.ran(), ["shape", "full"], "a module missing from an older tree is not a red")
                self.assertEqual(self.rec(sha)["state"], "green")

    def test_shape_first_a_shape_run_that_names_no_class_is_no_verdict_at_the_head_probe_too(self):
        self.env(FM_POSTMERGE_SHAPE=f"echo shape >> {self.mark}; echo 'run.py: no test matches m.Gone'; exit 1",
                 FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0")
        self.lane("a.txt")
        self.lane("c.txt")
        sa = self.merge("a.txt", self.tid)
        sc = self.merge("c.txt", self.task("Other"))
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["shape", "full"])
        self.assertEqual((self.rec(sa)["state"], self.rec(sc)["state"]), ("green", "green"))

    def test_shape_first_a_shape_class_red_only_inside_the_full_run_is_flaky_and_the_full_suite_still_runs(self):
        self.lane("a.txt")
        self.lane("b.txt")
        self.env(FM_POSTMERGE_RERUN="exit 0")  # red in the shape pass, green alone
        self.merge("a.txt", self.tid)
        sha = self.merge("b.txt", self.task("Other"))
        slanes.pm_run(self.p, self.repo)
        self.assertIn("full", self.ran(), "a shape red that is no merge's does not stand in for the suite")
        self.assertEqual(self.rec(sha)["state"], "green")

    def test_shape_first_the_head_probe_of_several_pending_merges_runs_the_shape_modules_first_too(self):
        self.lane("a.txt")
        self.lane("c.txt")
        self.merge("a.txt", self.tid)
        self.merge("c.txt", self.task("Other"))
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["shape", "full"], "one probe covers both merges: one shape pass, one full run")

    def test_shape_first_a_shape_pass_that_times_out_does_not_stand_for_a_red(self):
        self.env(FM_POSTMERGE_SHAPE="exit 124")
        self.lane("a.txt")
        sha = self.merge("a.txt", self.tid)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["full"])
        self.assertEqual(self.rec(sha)["state"], "green")


    def test_shape_first_a_timed_out_alone_rerun_of_a_shape_red_falls_through_to_the_full_suite(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        self.both()
        head = self.git("rev-parse", "HEAD")
        short, reds = [], []
        self.assertFalse(slanes._pm_green_at(self.p, self.repo, head, reds=reds, short=short, since=self.base))
        self.assertEqual(short, [], "a timed-out alone rerun is no short answer: it says nothing of the suite")
        self.assertIn("full", self.ran(), "a timed-out alone rerun is no red alone and no green: the full suite decides")

    def test_shape_first_a_timed_out_rerun_keeps_the_partial_plan_from_going_green_on_nothing(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        self.both()
        head = self.git("rev-parse", "HEAD")
        part, short = [], []
        with unittest.mock.patch.object(slanes, "_pm_partial", return_value=("", [])):  # a plan that selects no test
            ok = slanes._pm_green_at(self.p, self.repo, head, reds=[], short=short, part=part, since=self.base)
        self.assertFalse(ok, "a plan that selects nothing must not stand as a green after a timed-out rerun")
        self.assertEqual(part, [], "no partial plan: the full suite decides")
        self.assertIn("full", self.ran())

    def test_shape_first_a_timed_out_alone_rerun_in_verify_leaves_the_merge_pending_and_reverts_nothing(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        a, b = self.both()
        slanes.pm_run(self.p, self.repo)
        self.assertIn("full", self.ran(), "a shape red whose alone rerun timed out still gets the full suite's verdict")
        self.assertIn(self.rec(b)["state"], ("pending", "timeout"), "a timed-out alone run blames no merge: no revert")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual((self.rec(b)["state"], self.rec(b).get("timeout_classes")), ("timeout", ["m.B"]),
                         "after the tries: timeout, never reverted; the full run's red class is kept on the record")
        self.assertNotIn("reverted", [r["state"] for r in slanes.pm_records(self.p).values()])

    def test_shape_first_a_shape_red_in_verify_whose_alone_rerun_times_out_still_gets_the_full_suite(self):  # T-6039
        self.env(FM_POSTMERGE_RERUN="echo timed out after 900s; exit 124")
        a, b = self.both()
        slanes.pm_set(self.p, a, state="green")  # the older merge is settled: verify claims b, the newer one
        slanes.pm_verify(self.p, self.repo, b)  # the shape block of verify itself, not the HEAD probe's
        self.assertIn("full", self.ran(), "a timed-out alone rerun gives no verdict: verify falls through to the full suite")
        self.assertIn(self.rec(b)["state"], ("pending", "timeout"), "and the merge is never reverted for the timeout")


class PmSemanticRed(PmCase):
    """Lane A and lane B each pass the shape modules alone; merged together they fail m.B (the first parent, with only
    B on it, is green). No one lane is to blame, so no revert: one express FIX names both."""

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_SHAPE=RED_BOTH, FM_POSTMERGE_CMD=RED_BOTH, FM_POSTMERGE_RERUN=RED_BOTH)
        patcher = unittest.mock.patch.object(c, "REPO_SHAPE", ("m",))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.a, self.b = self.task("Lane A"), self.task("Lane B")

    def green_alone(self, *tids):
        """Mark the lanes as the accept does: check_shape is the tip the shape modules ran green at. The tip is the
        branch's own, so it is written when the lane exists (lane() below), and a lane merged later is that tip's sha^2."""
        self.alone = getattr(self, "alone", set()) | set(tids)
        self.mark_alone()

    def mark_alone(self):
        from sampo import cli
        for t in getattr(self, "alone", ()):
            name = {self.a: "a.txt", self.b: "b.txt"}.get(t) or getattr(self, "names", {}).get(t)
            tip = self.git("rev-parse", "--verify", "-q", f"b-{name}") if name else ""
            if tip:
                cli.mutate(self.p, t, lambda x, tip=tip: x.meta.update(check_shape=tip), "test_mark", {})

    def lane(self, name, text="x\n"):
        super().lane(name, text)
        self.mark_alone()

    def meet(self):
        """B lands first, A on top of it (A's lane never saw B): A's merge is red in m.B."""
        self.lane("a.txt")
        self.lane("b.txt")
        sb = self.merge("b.txt", self.b)
        sa = self.merge("a.txt", self.a)
        return sa, sb

    def fixes(self):
        return [b for b in c.load_briefs(self.p, include_archive=True)
                if b.id not in (self.a, self.b) and "m.B" in b.section("Raw request")]

    def test_semantic_red_two_lanes_each_green_alone_file_one_express_fix_and_no_revert(self):
        self.green_alone(self.a, self.b)
        sa, sb = self.meet()
        slanes.pm_run(self.p, self.repo)
        r = self.rec(sa)
        self.assertEqual((r["state"], r["classes"]), ("semantic", ["m.B"]))
        self.assertEqual(self.rec(sb)["state"], "green")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), "nothing was reverted")
        (fix,) = self.fixes()
        self.assertEqual(fix.type, "FIX")
        self.assertTrue(train.is_express(fix), "urgent: it trains next and alone")
        text = fix.section("Raw request")
        self.assertIn(self.a, text)
        self.assertIn(self.b, text)
        self.assertIn("m.B", fix.title)
        self.assertEqual(fix.meta.get("trunk_red"), ["m.B"])
        slanes.pm_wait(self.p, self.repo)  # a semantic red holds no land: the FIX is the way out

    def test_semantic_red_is_filed_once(self):
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        slanes.pm_run(self.p, self.repo)
        slanes.pm_set(self.p, sa, state="pending")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(len(self.fixes()), 1)

    def test_semantic_red_a_muted_trigger_never_hands_back_a_closed_fix_to_be_made_express(self):
        """T-9171: a muted trunk-red trigger joins its newest capture even when closed; the semantic filer must not raise or
        stamp that closed task: with no open FIX to own the clash, the red is the merge's own."""
        self.green_alone(self.a, self.b)
        old, _ = __import__("sampo.eco", fromlist=["eco"]).capture_once(self.p, "Trunk red: old.Thing\n\nx", "FIX",
                                                                          "trunk-red", key="Trunk red: old.Thing")
        from sampo import cli
        cli.mutate(self.p, old.id, lambda x: x.meta.update(status="done"), "test_mark", {})
        self.fm("triggers", "set", "trunk-red", "--route", "muted")
        sa, _ = self.meet()
        slanes.pm_run(self.p, self.repo)
        got = c.find_brief(self.p, old.id)
        self.assertNotEqual(got.meta.get("priority"), "urgent", "a closed task was made express")
        self.assertIsNone(got.meta.get("trunk_red"))
        self.assertEqual(self.rec(sa)["state"], "kept")

    def test_semantic_red_a_lane_not_green_alone_is_its_own_red(self):
        self.green_alone(self.b)  # A has no shape pass on record: it may be A's own fault
        sa, _ = self.meet()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "kept")
        self.assertEqual([b.title for b in self.fixes() if "between two lanes" in b.title], [], "its own red, no clash")

    def test_semantic_red_a_stale_mark_is_no_green_alone_the_lane_tip_moved_since_the_shape_pass(self):
        from sampo import cli
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        cli.mutate(self.p, self.a, lambda x: x.meta.update(check_shape="0" * 40), "test_mark", {})  # a tip since replaced
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "kept", "the mark names another tip than the one merged")
        self.assertEqual([b.title for b in self.fixes() if "between two lanes" in b.title], [], "its own red, no clash")

    def test_semantic_red_a_partner_with_a_stale_mark_is_no_partner(self):
        from sampo import cli
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        cli.mutate(self.p, self.b, lambda x: x.meta.update(check_shape="0" * 40), "test_mark", {})
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "kept")

    def test_semantic_red_partners_whose_files_the_red_class_reads_are_named_first(self):
        with open(os.path.join(self.repo, "m.py"), "w") as f:  # the red class's module, naming c.txt and not b.txt
            f.write("# reads c.txt\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "m")
        self.base = self.git("rev-parse", "HEAD")
        d = self.task("Lane C")
        self.names = {d: "c.txt"}
        self.green_alone(self.a, self.b, d)
        for n in ("a.txt", "b.txt", "c.txt"):
            self.lane(n)
        self.merge("b.txt", self.b)
        self.merge("c.txt", d)
        sa = self.merge("a.txt", self.a)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["partners"], [d, self.b], "the lane whose file the class reads leads")

    def test_semantic_red_a_later_merge_red_on_the_same_classes_files_no_second_fix(self):
        """After the semantic red, the next merge fails the same classes on its first parent too: it is trunk's red, which
        the open semantic FIX already owns (by class subset), not a second FIX under another key."""
        self.green_alone(self.a, self.b)
        self.meet()
        slanes.pm_run(self.p, self.repo)
        (fix,) = self.fixes()
        e = self.task("Lane E")
        self.lane("e.txt")
        se = self.merge("e.txt", e)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(se)["state"], "inherited")
        self.assertEqual([f.id for f in self.fixes()], [fix.id], "one FIX for the one red")
        self.assertEqual([b.id for b in c.load_briefs(self.p) if b.type == "FIX" and b.id != fix.id], [])

    def test_semantic_red_a_class_in_the_lanes_own_test_module_is_never_a_clash(self):  # T-10409
        self.green_alone(self.a, self.b)
        sa, _ = self.meet()
        with unittest.mock.patch.object(slanes, "_pm_own_mods", return_value=["m"]):  # A's criteria name module m
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "kept", "m.B is a class of a module the lane owns: the lane's to answer for")
        self.assertEqual([b.title for b in self.fixes() if "between two lanes" in b.title], [], "its own red, no clash")

    def test_semantic_red_a_merge_with_no_lane_landed_since_its_base_is_its_own_red(self):
        self.green_alone(self.a)
        self.lane("a.txt")
        self.lane("b.txt")
        with open(os.path.join(self.repo, "b.txt"), "w") as f:  # b.txt on trunk by hand: no merge of a lane
            f.write("x\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "b by hand")
        sa = self.merge("a.txt", self.a)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "kept")

    def test_semantic_red_a_red_outside_the_shape_modules_is_its_own_red(self):
        self.green_alone(self.a, self.b)
        self.env(FM_POSTMERGE_SHAPE="exit 0", FM_POSTMERGE_CMD=RED_BOTH.replace("m.B", "other.C"),
                 FM_POSTMERGE_RERUN=RED_BOTH.replace("m.B", "other.C"))
        sa, _ = self.meet()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sa)["state"], "kept", "only the shape modules' green alone is on record")

    # ---- the closes that fail only on the FIX's classes wait for it, and close again when it lands
    def fix_and_refusal(self, why="the gates are red: failing test_docs.Agents (t)"):
        self.green_alone(self.a, self.b)
        from sampo import cli
        fix, _ = __import__("sampo.eco", fromlist=["eco"]).capture_once(self.p, "Trunk red: test_docs.Agents\n\nx", "FIX",
                                                                          "trunk-red", key="Trunk red: test_docs.Agents")
        cli.mutate(self.p, fix.id, lambda x: x.meta.update(priority="urgent", trunk_red=["test_docs.Agents"]), "test_mark", {})
        return fix.id, why

    def test_semantic_red_a_close_failing_only_on_the_fixs_classes_waits_for_it(self):
        fid, why = self.fix_and_refusal()
        self.assertTrue(train._fix_wait(self.p, self.repo, self.a, why))
        b = c.find_brief(self.p, self.a)
        self.assertEqual(b.meta.get("close_waits_on"), fid)
        self.assertIn(fid, b.section("Log"))

    def test_semantic_red_a_close_failing_on_anything_else_is_left_as_before(self):
        fid, _ = self.fix_and_refusal()
        for why in ("the gates are red: failing test_docs.Agents and test_run.EnvClassified",
                    "no audit recorded: review the merged diff",
                    "the gates are red: failing test_other.Thing"):
            with self.subTest(why=why):
                self.assertFalse(train._fix_wait(self.p, self.repo, self.a, why))
        self.assertIsNone(c.find_brief(self.p, self.a).meta.get("close_waits_on"))

    def test_semantic_red_a_closed_fix_is_not_waited_for(self):
        fid, why = self.fix_and_refusal()
        from sampo import cli
        cli.mutate(self.p, fid, lambda x: x.meta.update(status="done"), "test_mark", {})
        self.assertFalse(train._fix_wait(self.p, self.repo, self.a, why))

    def test_semantic_red_the_close_is_queued_to_close_again_when_the_fix_lands(self):
        fid, why = self.fix_and_refusal()
        tid = self.a
        b = c.find_brief(self.p, tid)
        b.append_log(f"land: close refused: {why} @ {train._brief_hash(b)} abc1234 {train._code_id()}")
        c.save_brief(self.p, b)
        self.assertTrue(train._fix_wait(self.p, self.repo, tid, why))
        self.assertFalse(train._fix_released(self.p, self.repo, tid, landed=[]), "the FIX is not on trunk yet")
        b = c.find_brief(self.p, tid)
        self.assertIsNotNone(train._refused_before(b, "abc1234"), "the refusal memo stands while it waits")
        self.assertTrue(train._fix_released(self.p, self.repo, tid, landed=[fid]), "it landed in this land")
        b = c.find_brief(self.p, tid)
        self.assertIsNone(b.meta.get("close_waits_on"))
        self.assertIn("land: close queued again", b.section("Log"))
        self.assertIsNone(train._refused_before(b, "abc1234"), "the memo no longer says 'no retry': the close runs again")
        self.assertFalse(train._fix_released(self.p, self.repo, tid, landed=[fid]), "once: nothing left to release")

    def test_semantic_red_a_leftover_waiting_for_its_fix_is_not_closed_by_the_sweep(self):
        fid, why = self.fix_and_refusal()
        self.assertTrue(train._fix_wait(self.p, self.repo, self.a, why))
        self.assertEqual(train._fix_waiting(self.p, self.repo, [self.a, self.b]), {self.a: fid})


class PmShipCovers(PmCase):
    """T-6012: 266 landed merges sat unverified past 30 min: the verify yields to every ship, and a ship's own full suite
    on trunk was never credited to the pending records, so the same suite ran twice. A ship's full, uncut green suite on
    sha X now settles the pending merges in X's history; a red one leaves them pending with its red classes, which the
    verify's bisect uses alone (no full suite at HEAD first)."""

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD="exit 0")
        self.shas = []
        for name in ("a.txt", "b.txt", "c.txt"):
            self.lane(name)
            self.shas.append(self.merge(name, self.task(name)))
        self.a, self.b, self.c = self.shas

    def states(self):
        return [self.rec(s)["state"] for s in self.shas]

    def test_probe_does_not_reopen_a_result_written_while_the_suite_ran(self):
        def settle(*args, **kwargs):
            slanes.pm_set(self.p, self.a, state="unverified", note="concurrent decision")
            return True
        with unittest.mock.patch.object(slanes, "_pm_green_at", side_effect=settle), \
                unittest.mock.patch.object(slanes, "pm_verify", return_value=False):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(self.a)["state"], "unverified")
        self.assertNotIn("covered_by", self.rec(self.a))

    def test_red_bisect_can_only_release_its_own_claim(self):
        def transfer(*args, **kwargs):
            slanes.pm_set(self.p, self.a, state="running", pid=os.getppid(), ticks=c.proc_ticks(os.getppid()))
            return 1
        slanes.pm_ship_settle(self.p, self.repo, self.c, 1, "FAIL: test_t (m.B.test_t)\n")
        self.env(FM_POSTMERGE_RERUN="run {classes}")
        with unittest.mock.patch.object(slanes, "_pm_first_red", side_effect=transfer):
            slanes._pm_ship_bisect(self.p, self.repo, self.shas, slanes.pm_records(self.p), set())
        self.assertEqual(self.rec(self.a)["state"], "running")
        self.assertEqual(self.rec(self.a)["pid"], os.getppid())

    def test_ship_covers_a_full_green_run_covers_every_pending_ancestor_and_none_after_it(self):
        slanes.pm_ship_settle(self.p, self.repo, self.b, 0, "")
        self.assertEqual(self.states(), ["green", "green", "pending"])
        for s in (self.a, self.b):
            self.assertEqual(self.rec(s)["covered_by"], self.b)
            self.assertFalse(self.rec(s)["narrowed"], "the full suite ran on that tree: no narrowing to say")
            self.assertFalse(self.rec(s)["partial"])
        said = c.find_brief(self.p, self.rec(self.a)["task"]).section("Log")
        self.assertIn("ship", said, "how names the ship run")
        self.assertIn(self.b[:9], said)

    def test_ship_covers_a_merge_not_in_the_run_s_history_stays_pending(self):
        slanes.pm_ship_settle(self.p, self.repo, self.a, 0, "")
        self.assertEqual(self.states(), ["green", "pending", "pending"])

    def test_ship_covers_a_partial_run_covers_nothing(self):
        slanes.pm_ship_settle(self.p, self.repo, self.c, 0, "", full=False)
        self.assertEqual(self.states(), ["pending"] * 3)

    def test_ship_covers_a_run_cut_at_its_limit_covers_nothing_and_names_no_red(self):
        slanes.pm_ship_settle(self.p, self.repo, self.c, 124, "not run class: m.B\n")
        self.assertEqual(self.states(), ["pending"] * 3)
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas))

    def test_ship_covers_a_red_run_leaves_them_pending_with_its_red_classes(self):
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, "FAIL: test_t (m.B.test_t)\n")
        self.assertEqual(self.states(), ["pending"] * 3)
        for s in (self.a, self.b):
            self.assertEqual(self.rec(s)["ship_red"], {"sha": self.b, "classes": ["m.B"]})
        self.assertNotIn("ship_red", self.rec(self.c), "not in the red run's history")

    def test_ship_covers_a_red_that_names_no_class_is_no_narrowing(self):
        slanes.pm_ship_settle(self.p, self.repo, self.b, 2, "Traceback: boom\n")
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas))

    def test_ship_covers_a_live_runner_s_record_is_left_alone(self):
        slanes.pm_set(self.p, self.a, state="running", pid=os.getpid(), ticks=c.proc_ticks(os.getpid()))
        slanes.pm_ship_settle(self.p, self.repo, self.b, 0, "")
        self.assertEqual(self.states(), ["running", "green", "pending"])

    def test_ship_covers_the_verify_bisects_a_ship_red_with_its_classes_alone(self):
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0",
                 FM_POSTMERGE_RERUN=f"echo rerun {{classes}} >> {self.mark}; [ -f b.txt ] && exit 1; exit 0")
        slanes.pm_ship_settle(self.p, self.repo, self.c, 1, "FAIL: test_t (m.B.test_t)\n")
        with unittest.mock.patch.object(slanes, "ship_yield", return_value=0), \
                unittest.mock.patch.object(slanes, "_pm_keep", return_value=False):
            slanes.pm_run(self.p, self.repo)
        ran = self.ran()
        self.assertEqual(ran[:2], ["rerun", "m.B"], "the classes alone first: no full suite at HEAD")
        self.assertEqual(ran.count("full"), 1, "then one full suite for the rest, not one per merge")
        self.assertGreater(ran.index("full"), max(i for i, w in enumerate(ran) if w == "rerun"))
        self.assertEqual(self.rec(self.a)["state"], "green", "green on the classes, the rest of the ship's suite green")
        self.assertEqual(self.rec(self.a)["covered_by"], self.a)
        self.assertTrue(self.rec(self.a)["narrowed"])
        self.assertIn("ship", c.find_brief(self.p, self.rec(self.a)["task"]).section("Log"))
        self.assertIsNone(self.rec(self.b).get("ship_red"), "the note is used once")

    def test_ship_covers_release_covers_only_the_tree_it_ran_on_with_the_projects_own_suite(self):
        from sampo import release
        tree = self.git("rev-parse", f"{self.b}^{{tree}}")
        settle = lambda t, test, hit=None, code=0: release._settle_verify(  # noqa: E731
            self.p, self.repo, self.b, t, test, hit, code, "")
        settle(self.git("rev-parse", f"{self.a}^{{tree}}"), ["exit", "0"])
        self.assertEqual(self.states(), ["pending"] * 3, "the ship's tree is not X's: it proves nothing of X")
        settle(tree, ["make", "check"])
        self.assertEqual(self.states(), ["pending"] * 3, "not the project's full suite command")
        settle(tree, ["exit", "0"], hit="the gates' pass")
        self.assertEqual(self.states(), ["pending"] * 3, "a reuse ran no suite")
        settle(tree, ["exit", "0"], code=0)
        self.assertEqual(self.states(), ["green", "green", "pending"])

    def test_ship_covers_a_run_that_is_not_a_test_failure_exit_covers_nothing_and_notes_nothing(self):
        for code in (2, 137, 124):  # a crash, a kill, a cut: even with a FAIL line in the output
            slanes.pm_ship_settle(self.p, self.repo, self.b, code, "FAIL: test_t (m.B.test_t)\n")
        self.assertEqual(self.states(), ["pending"] * 3)
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas))

    def test_ship_covers_a_run_cut_at_its_deadline_with_one_red_class_covers_nothing_and_notes_nothing(self):
        cut = ("FAIL: test_t (m.B.test_t)\n\n  failed class: m.B\n\nRan 90 tests in 5.0s\n\nFAILED (1 classes: m.B)\n"
               "not run (deadline): 1\n  not run class: m.C\n")  # run.py's own report of a run it stopped: exit 1
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, cut)
        self.assertEqual(self.states(), ["pending"] * 3)
        self.assertTrue(all("ship_red" not in self.rec(s) for s in self.shas), "no class set is the whole red")
        slanes.pm_ship_settle(self.p, self.repo, self.b, 0, "Ran 9 tests\n\nINCOMPLETE (stopped at its deadline)\n")
        self.assertEqual(self.states(), ["pending"] * 3, "and no green of a cut run is a whole green, whatever its exit")

    def test_ship_covers_a_red_note_names_every_class_the_closing_block_lists_too(self):
        out = "FAIL: test_t (m.B.test_t)\n  failed class: m.A\n  failed class: m.B\n"  # m.A's FAIL line fell off a 1 MB tail
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, out)
        self.assertEqual(self.rec(self.a)["ship_red"]["classes"], ["m.A", "m.B"])

    def test_ship_covers_a_bisect_that_is_not_taken_up_keeps_its_note_for_the_next_look(self):
        self.env(FM_POSTMERGE_RERUN=f"echo rerun {{classes}} >> {self.mark}; exit 0")
        slanes.pm_ship_settle(self.p, self.repo, self.b, 1, "FAIL: test_t (m.B.test_t)\n")
        recs = slanes.pm_records(self.p)
        with unittest.mock.patch.object(slanes, "_pm_claim", return_value=None):
            self.assertFalse(slanes._pm_ship_bisect(self.p, self.repo, [self.a, self.b, self.c], recs, set()))
        self.assertEqual(self.rec(self.a)["ship_red"]["classes"], ["m.B"], "not claimed: the note is not spent")
        self.assertEqual(self.ran(), [])


class PmOneRunner(PmCase):
    """T-6012: four `lane verify` runners were found sleeping in ship_yield at once. One lives per project: pm_spawn
    starts none while a live one holds the claim, and a runner that finds another live one exits at once."""

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0")
        self.lane("a.txt")
        self.sha = self.merge("a.txt", self.task())
        os.environ.pop("FOREMAN_NO_BACKGROUND", None)
        self.other = subprocess.Popen(["sleep", "120"])  # a real process: another runner's stand-in
        self.addCleanup(self.other.wait)
        self.addCleanup(self.other.kill)

    def spawn(self):
        with unittest.mock.patch.object(slanes.subprocess, "Popen") as popen:  # its pid never reaches a signal
            slanes.pm_spawn(self.p, self.repo)
        return popen.call_count

    def test_stuck_line_with_a_live_runner_asks_for_no_second_one(self):  # T-15770: the Stop hook asked each turn while one ran
        slanes.pm_set(self.p, self.sha, state="pending", at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7200)))
        ask = "Start the suite: fm lane verify"
        self.assertIn(ask, slanes.pm_stuck_line(self.p), "nobody verifies it")
        slanes._pm_runner_claim(self.p, self.other.pid)
        self.assertNotIn(self.sha[:9], slanes.pm_stuck_line(self.p), "it is being judged, or is next")
        slanes.pm_record(self.p, "c" * 40, self.task(), self.repo)
        slanes.pm_set(self.p, "c" * 40, state="red", red_at="2026-01-01T00:00:00Z", classes=["test_x.Red"])
        self.assertIn("ccccccccc", slanes.pm_stuck_line(self.p), "a red record is said while a runner lives")
        self.other.kill()
        self.other.wait()
        self.assertIn(ask, slanes.pm_stuck_line(self.p), "the claim's process is gone")

    def test_self_verify_pins_installed_tools_before_old_helpers_replace_home(self):
        root = os.path.join(self.tmp, "tools")
        for folder in (".cargo", ".rustup", ".cache/ms-playwright"):
            os.makedirs(os.path.join(root, folder))
        env = {"HOME": root, "CARGO_HOME": "/configured"}
        with unittest.mock.patch.dict(os.environ, env, clear=True):
            os.symlink(c.PLUGIN_ROOT, os.path.join(self.repo, "plugin"))
            with slanes._pm_tool_homes(self.repo):
                self.assertEqual(dict(os.environ), env, "a plugin link does not identify the Sampo checkout")
            os.unlink(os.path.join(self.repo, "plugin"))
            with unittest.mock.patch.object(c, "PLUGIN_ROOT", os.path.join(self.repo, "plugin")):
                with self.assertRaisesRegex(RuntimeError, "interrupted"):
                    with slanes._pm_tool_homes(self.repo):
                        self.assertEqual(os.environ["RUSTUP_HOME"], os.path.join(root, ".rustup"))
                        self.assertEqual(os.environ["CARGO_HOME"], "/configured")
                        self.assertEqual(os.environ["PLAYWRIGHT_BROWSERS_PATH"], os.path.join(root, ".cache/ms-playwright"))
                        self.assertEqual(os.environ["HOME"], root)
                        raise RuntimeError("interrupted")
                self.assertEqual(dict(os.environ), env)
                with unittest.mock.patch.dict(os.environ, {"HOME": "relative"}, clear=True), slanes._pm_tool_homes(self.repo):
                    self.assertEqual(dict(os.environ), {"HOME": "relative"})

    def test_one_runner_spawn_starts_none_while_a_live_runner_holds_the_claim(self):
        self.assertTrue(slanes._pm_runner_claim(self.p, self.other.pid))
        self.assertEqual(self.spawn(), 0)

    def test_one_runner_spawn_starts_one_with_no_claim_or_a_dead_one(self):
        self.assertEqual(self.spawn(), 1)
        slanes._pm_runner_claim(self.p, self.other.pid)
        self.other.kill()
        self.other.wait()
        self.assertEqual(self.spawn(), 1, "the claim's process is gone")

    def test_one_runner_a_reused_pid_with_another_start_time_holds_nothing(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        path = os.path.join(slanes._pm_dir(self.p), ".runner")
        with open(path) as f:
            row = json.load(f)
        row["ticks"] += 7
        with open(path, "w") as f:
            json.dump(row, f)
        self.assertEqual(self.spawn(), 1)

    def test_one_runner_a_runner_that_finds_another_live_one_exits_at_once(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), [], "it verified nothing")
        self.assertEqual(self.rec(self.sha)["state"], "pending")
        self.assertTrue(slanes._pm_runner_live(self.p), "and the live runner's claim stands")

    def test_one_runner_a_runner_takes_the_claim_for_its_pass_and_gives_it_back(self):
        seen = []
        real = slanes._pm_pass
        with unittest.mock.patch.object(slanes, "ship_yield", return_value=0), \
                unittest.mock.patch.object(slanes, "_pm_pass",
                                           lambda *a: seen.append(slanes._pm_runner_live(self.p)) or real(*a)):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(seen, [True])
        self.assertFalse(slanes._pm_runner_live(self.p))
        self.assertEqual(self.rec(self.sha)["state"], "green")

    def test_one_runner_a_merge_recorded_during_the_pass_is_taken_by_the_same_runner(self):
        self.lane("b.txt")
        real = slanes._pm_pass
        calls = []

        def pass_(*a):
            calls.append(1)
            out = real(*a)
            if len(calls) == 1:  # lands as the pass ends, claim still held: its pm_spawn found the runner live, started none
                self.second = self.merge("b.txt", self.task("B"))
            return out
        with unittest.mock.patch.object(slanes, "ship_yield", return_value=0), \
                unittest.mock.patch.object(slanes, "_pm_pass", pass_):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(len(calls), 2)
        self.assertEqual(self.rec(self.second)["state"], "green")

    def test_one_runner_a_claim_its_owner_stopped_refreshing_is_nobody_s_though_the_process_lives(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        path = os.path.join(slanes._pm_dir(self.p), ".runner")
        with open(path) as f:
            row = json.load(f)
        row["t"] -= slanes.PM_RUNNER_STALE_S + 5  # a wedged runner: alive, silent
        with open(path, "w") as f:
            json.dump(row, f)
        self.assertFalse(slanes._pm_runner_live(self.p))
        self.assertEqual(self.spawn(), 1)

    def test_one_runner_a_long_pass_keeps_its_claim_fresh_past_the_stale_bound(self):
        stamps = []

        def pass_(*a):
            path = os.path.join(slanes._pm_dir(self.p), ".runner")
            for _ in range(3):
                with open(path) as f:
                    stamps.append(json.load(f)["t"])
                time.sleep(0.15)
        with unittest.mock.patch.object(slanes, "PM_RUNNER_BEAT_S", 0.05), \
                unittest.mock.patch.object(slanes, "_pm_pass", pass_):
            slanes.pm_run(self.p, self.repo)
        self.assertGreater(stamps[-1], stamps[0], "the owner refreshed the claim while the pass ran")
        self.assertFalse(slanes._pm_runner_live(self.p), "and gave it back after")

    def test_one_runner_a_spawn_that_finds_a_live_runner_leaves_a_trace(self):
        slanes._pm_runner_claim(self.p, self.other.pid)
        self.spawn()
        with open(os.path.join(self.p.dir, "ledger.jsonl")) as f:
            events = [json.loads(ln).get("event") for ln in f if ln.strip()]
        self.assertIn("postmerge_spawn_held", events)

    def test_one_runner_after_its_passes_a_merge_still_waiting_gets_a_fresh_runner(self):
        spawned = []

        def pass_(*a):
            self.merge_n = getattr(self, "merge_n", 0) + 1
            self.lane(f"n{self.merge_n}.txt")
            self.merge(f"n{self.merge_n}.txt", self.task(f"N{self.merge_n}"))  # one lands in every pass
        with unittest.mock.patch.object(slanes, "_pm_pass", pass_), \
                unittest.mock.patch.object(slanes, "pm_spawn", lambda p, m: spawned.append(1)):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.merge_n, slanes.PM_RUNNER_PASSES, "the passes are bounded")
        self.assertEqual(spawned, [1], "and the last one's merge is handed to a new runner")
        self.assertFalse(slanes._pm_runner_live(self.p), "the claim was given back first, so that runner may start")

    def test_one_runner_a_runner_that_raises_hands_the_merges_held_for_it_to_a_new_one(self):
        spawned = []

        def pass_(*a):
            self.lane("late.txt")
            self.merge("late.txt", self.task("Late"))  # lands while the claim is held: its pm_spawn started none
            raise RuntimeError("boom")
        with unittest.mock.patch.object(slanes, "_pm_pass", pass_), \
                unittest.mock.patch.object(slanes, "pm_spawn", lambda p, m: spawned.append(slanes._pm_runner_live(p))):
            with self.assertRaises(RuntimeError):
                slanes.pm_run(self.p, self.repo)
        self.assertEqual(spawned, [False], "one new runner, started after the claim was given back")

    def test_one_runner_a_runner_that_raises_with_nothing_held_spawns_none(self):
        spawned = []

        def pass_(*a):
            raise RuntimeError("boom")
        with unittest.mock.patch.object(slanes, "_pm_pass", pass_), \
                unittest.mock.patch.object(slanes, "pm_spawn", lambda p, m: spawned.append(1)):
            with self.assertRaises(RuntimeError):
                slanes.pm_run(self.p, self.repo)
        self.assertEqual(spawned, [], "a crash that no merge waited behind is not retried in a loop")

    def test_one_runner_with_no_project_the_pass_runs_bare_once(self):
        with unittest.mock.patch.object(slanes, "_pm_pass") as pass_, \
                unittest.mock.patch.object(slanes, "_pm_runner_claim") as claim:
            slanes.pm_run(None, self.repo)
        self.assertEqual(pass_.call_count, 1)
        claim.assert_not_called()


def symlink_merge(repo, git, tid):
    """T-7750: the merge that wedged main on 2026-11-28. A lane turns folder m/old into m/new plus a symlink m/old -> new,
    then trunk edits m/new: `git revert -m 1` of that merge conflicts, and `git revert --abort` then exits 128 and leaves
    REVERT_HEAD and conflict markers in the checkout. `git` gives a command's stripped stdout. The merge's sha."""
    def put(rel, text):
        with open(os.path.join(repo, rel), "w") as f:
            f.write(text)
    os.makedirs(os.path.join(repo, "m", "old"))
    put("m/old/a", "a1\na2\na3\n")
    put("m/old/b", "b\n")
    put("side.txt", "side\n")
    git("add", "-A")
    git("commit", "-qm", "m and side")
    trunk = git("rev-parse", "--abbrev-ref", "HEAD")
    git("checkout", "-qb", "b-link")
    git("mv", "m/old", "m/new")
    os.symlink("new", os.path.join(repo, "m", "old"))
    git("add", "-A")
    git("commit", "-qm", "rename, the old path a link")
    git("checkout", "-q", trunk)
    put("t.txt", "t\n")
    git("add", "-A")
    git("commit", "-qm", "trunk side")
    git("merge", "-q", "--no-ff", "-m", f"Merge link ({tid})", "b-link")
    sha = git("rev-parse", "HEAD")
    put("m/new/a", "a1\nA2 trunk\na3\n")
    put("m/new/extra", "extra\n")
    git("add", "-A")
    git("commit", "-qm", "after")
    return sha


class RedStays(PmCase):
    """The user's rule: a red check takes no merge back. It stays on trunk, its urgent FIX is filed, and it is fixed forward."""
    SUITE = ("echo full >> {mark}; r=0; for k in B C; do grep -qx $k bad.txt 2>/dev/null && echo \"FAIL: t (m.$k.t)\" && r=1; done; "
             "exit $r")

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD=self.SUITE.format(mark=self.mark), FM_POSTMERGE_RERUN=self.SUITE.format(mark=self.mark))
        quiet = unittest.mock.patch.object(slanes, "ship_yield", return_value=0)
        quiet.start()
        self.addCleanup(quiet.stop)

    def land(self, name, text="x\n"):
        tid = self.task(f"Lane {name}")
        self.status(tid, "done")
        self.base = self.git("rev-parse", "HEAD")
        self.lane(name, text)
        return self.merge(name, tid)

    def status(self, tid, st):
        from sampo import cli
        cli.mutate(self.p, tid, lambda x: x.meta.update(status=st), None)

    def red(self):
        sha = self.land("bad.txt", "B\n")
        head = self.git("rev-parse", "HEAD")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "trunk's head stays")
        return sha

    def fix(self, text):
        with open(os.path.join(self.repo, "bad.txt"), "w") as f:
            f.write(text)
        self.git("commit", "-qam", "forward")

    def asked(self, sha, agent="", tty=True):
        with unittest.mock.patch("sampo.hitl.agent_session", return_value=agent), \
                unittest.mock.patch.object(slanes.sys, "stdin", unittest.mock.Mock(isatty=lambda: tty)):
            return slanes.pm_revert_asked(self.p, self.repo, sha[:10])

    def test_a_red_merge_stays_its_fix_is_filed_and_the_next_lane_lands(self):
        from sampo import release
        sha = self.red()
        r = self.rec(sha)
        self.assertEqual((r["state"], r["classes"]), ("kept", ["m.B"]))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "bad.txt")))
        self.assertEqual(self.git("log", "--format=%s", "--grep=^Revert"), "")
        fix, lane = c.find_brief(self.p, r["fix"]), c.find_brief(self.p, r["task"])
        self.assertEqual((fix.meta["priority"], fix.meta["trunk_red"]), ("urgent", ["m.B"]))
        self.assertIn(sha[:9], fix.section("Raw request"), "the fix names the merge")
        self.assertEqual(lane.status, "done", "no task reopens")
        self.assertIn(f"{sha[:9]} stays on trunk, {r['fix']} fixes it forward", lane.section("Log"))
        self.assertNotIn("postmerge_red", lane.meta)
        ran = len(self.ran())
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(len(self.ran()), ran, "not retried")
        slanes.pm_wait(self.p, self.repo)  # no PolicyError: the next lane lands
        after = self.land("other.txt")
        slanes.pm_run(self.p, self.repo)
        self.assertIn(self.rec(after)["state"], ("green", "inherited"), "and its own verify is not held")
        self.assertEqual(self.rec(sha)["state"], "kept")
        self.assertIn("kept", release.RED_HOLDS, "a release still waits for it")

    def test_two_reds_of_one_cause_share_one_fix(self):
        one = self.red()
        self.fix("fixed\n")
        two = self.land("bad.txt", "B\nagain\n")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual((self.rec(two)["state"], self.rec(two)["fix"]), ("kept", self.rec(one)["fix"]))
        self.assertIn(two[:9], c.find_brief(self.p, self.rec(one)["fix"]).section("Log"))

    def test_one_run_covers_the_merges_behind_a_kept_red(self):
        self.red()
        behind = [self.land(f"n{i}.txt") for i in range(3)]
        with unittest.mock.patch.object(slanes, "pm_verify", side_effect=AssertionError("a verify of its own")):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual([self.rec(s)["state"] for s in behind], ["green"] * 3)
        worse = self.land("bad.txt", "B\nC\n")  # it breaks another class: searched for, never excused
        slanes.pm_run(self.p, self.repo)
        self.assertEqual((self.rec(worse)["state"], self.rec(worse)["classes"]), ("kept", ["m.C"]))

    def test_a_later_green_suite_settles_it(self):
        sha = self.red()
        self.fix("fixed\n")
        self.land("other.txt")
        with unittest.mock.patch.object(slanes, "_pm_uncached_due", return_value=True):  # a whole run is due
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sha)["state"], "settled")
        self.assertIn("fixed forward", self.rec(sha)["note"])

    def test_a_closed_fix_settles_it_or_files_the_next(self):
        sha = self.red()
        first_fix = self.rec(sha)["fix"]
        self.fix("B\nstill\n")
        self.assertFalse(slanes.pm_conflict_due(self.p, self.repo), "its fix is open: nothing to run")
        self.status(first_fix, "done")
        self.assertTrue(slanes.pm_conflict_due(self.p, self.repo))
        slanes.pm_run(self.p, self.repo)
        again = self.rec(sha)["fix"]
        self.assertEqual(self.rec(sha)["state"], "kept")
        self.assertNotEqual(again, first_fix, "trunk is still red: a new fix")
        self.assertFalse(slanes.pm_conflict_due(self.p, self.repo), "run once for this head")
        self.fix("fixed\n")
        self.status(again, "done")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sha)["state"], "settled")
        self.assertIn("fixed forward", c.find_brief(self.p, self.rec(sha)["task"]).section("Log"))

    def test_a_fix_that_cannot_be_filed_is_asked_for_again_and_holds_nothing(self):
        with unittest.mock.patch.object(slanes, "trunk_red_capture", side_effect=OSError("full")):
            sha = self.red()
        self.assertEqual((self.rec(sha)["state"], self.rec(sha)["fix"]), ("kept", ""))
        slanes.pm_wait(self.p, self.repo)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(c.find_brief(self.p, self.rec(sha)["fix"]).meta["trunk_red"], ["m.B"])

    def test_only_a_person_takes_a_merge_back(self):
        sha = self.red()
        head = self.git("rev-parse", "HEAD")
        for who in (dict(agent="an agent's process runs this shell"), dict(tty=False)):
            with self.subTest(who=who), self.assertRaisesRegex(c.PolicyError, "only a person takes a merge back"):
                self.asked(sha, **who)
        r = self.fm("lane", "verify", "--revert", sha, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.rec(sha)["state"]), (head, "kept"))
        self.assertEqual(self.asked(sha), sha)
        self.assertEqual(self.rec(sha)["state"], "reverted")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "bad.txt")))
        self.assertEqual(c.find_brief(self.p, self.rec(sha)["task"]).status, "planned")

    def test_a_revert_that_conflicts_changes_nothing(self):
        sha = self.red()
        self.fix("B\nlater work\n")
        before, head = self.rec(sha), self.git("rev-parse", "HEAD")
        with self.assertRaisesRegex(c.PolicyError, "conflicts with its revert"):
            self.asked(sha)
        self.assertEqual((self.rec(sha), self.git("rev-parse", "HEAD")), (before, head))

    def test_a_revert_under_way_is_a_mark_of_its_own_that_a_pass_skips(self):
        sha, seen = self.red(), []

        def reverting(p, main, s):
            seen.append(self.rec(s))
            self.status(self.rec(s)["fix"], "done")
            slanes.pm_run(self.p, self.repo)  # its fix is closed: without the mark this pass would run it again
            seen.append(self.rec(s))
            return False
        with unittest.mock.patch.object(slanes, "_pm_revert", reverting), self.assertRaises(c.PolicyError):
            self.asked(sha)
        self.assertEqual([r["state"] for r in seen], ["kept", "kept"], "the record says what it said")
        self.assertEqual(seen[0], seen[1])
        self.assertNotIn("reverting", self.rec(sha))
        slanes.pm_set(self.p, sha, reverting={"pid": 0, "ticks": 0})  # a revert that crashed marks nothing
        self.assertEqual(slanes._pm_kept_due(self.p, self.repo, slanes.pm_records(self.p)), [sha])

    def again(self, sha, text):
        """Trunk's bad.txt says `text`, the FIX the record waits for is closed, one pass: the record."""
        self.fix(text)
        self.status(self.rec(sha)["fix"], "done")
        slanes.pm_run(self.p, self.repo)
        return self.rec(sha)

    def owned(self, r):
        return c.find_brief(self.p, r["fix"]).meta["trunk_red"]

    def test_a_dropped_fix_leaves_a_way_out(self):
        sha = self.red()
        fix = self.rec(sha)["fix"]
        self.status(fix, "dropped")
        slanes.pm_run(self.p, self.repo)
        r = self.rec(sha)
        self.assertEqual(r["state"], "kept")
        self.assertNotEqual(r["fix"], fix, "still red: it has an open fix again")
        self.status(r["fix"], "dropped")
        self.fix("fixed\n")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sha)["state"], "settled")

    def test_a_check_that_is_no_longer_registered_holds_it_only_until_the_whole_suite_is_green(self):
        sha, ran = self.red(), os.path.join(self.tmp, "ran")
        slanes.pm_set(self.p, sha, behind_red=f"touch {ran}")
        r = self.again(sha, "C\n")
        self.assertEqual((r["state"], self.owned(r)), ("kept", ["m.C"]), "its class is green, the suite is not")
        r = self.again(sha, "fixed\n")
        self.assertEqual((r["state"], r["dropped_checks"]), ("settled", [f"touch {ran}"]))
        self.assertIn("no longer registered", r["note"])
        self.assertFalse(os.path.exists(ran), "an unregistered command never runs")

    def test_a_class_that_is_gone_is_no_verdict_and_the_whole_suite_answers(self):
        sha = self.red()
        self.env(FM_POSTMERGE_RERUN="echo 'run.py: no test matches m.B; try --list'; exit 1")
        r = self.again(sha, "C\n")
        self.assertEqual((r["state"], r["lost_classes"], self.owned(r)), ("kept", ["m.B"], ["m.C"]))
        r = self.again(sha, "fixed\n")
        self.assertEqual((r["state"], r["lost_classes"]), ("settled", ["m.B"]))
        self.assertIn("m.B is gone from trunk", r["note"])

    def test_a_shape_red_owes_its_suite_and_checks_and_settles_only_when_they_are_green_too(self):
        check = "test -f ready.txt"
        self.fm("check", "add", check)
        self.env(FM_POSTMERGE_SHAPE="grep -qx B bad.txt 2>/dev/null || exit 0; echo 'FAIL: t (m.B.t)'; exit 1")
        sha = self.land("bad.txt", "B\nC\n")
        slanes.pm_set(self.p, sha, behind=[check])
        slanes.pm_run(self.p, self.repo)
        r = self.rec(sha)
        self.assertEqual((r["state"], r["classes"], r["owed_suite"], r["owed_checks"]), ("kept", ["m.B"], True, [check]))
        r = self.again(sha, "C\n")
        self.assertEqual((r["state"], self.owned(r)), ("kept", ["m.C"]), "the suite it owed is red")
        slanes._pm_clear_inherited(self.p, self.git("rev-parse", "HEAD"))
        self.assertEqual(self.rec(sha)["state"], "kept", "a green suite runs no check")
        self.assertEqual(slanes._pm_kept_due(self.p, self.repo, {sha: {**self.rec(sha), "settle_head": ""}}), [sha])
        r = self.again(sha, "fixed\n")
        self.assertEqual((r["state"], r["settle_red"]), ("kept", [slanes._pm_check_name(check)]))
        with open(os.path.join(self.repo, "ready.txt"), "w") as f:
            f.write("x\n")
        self.git("add", "ready.txt")
        self.assertEqual(self.again(sha, "fixed\nready\n")["state"], "settled")

    def test_one_line_names_every_kept_red_with_its_age_and_fix_in_a_lane_too(self):
        sha = self.red()
        unnamed = self.land("other.txt")
        slanes.pm_set(self.p, unnamed, state="kept", classes=["suite exit 2"], fix="", kept_at="2026-01-01T00:00:00Z")
        fix, line = self.rec(sha)["fix"], slanes.pm_kept_line(self.p)
        self.assertIn(f"{sha[:9]} ({self.rec(sha)['task']}, 0s, fix {fix})", re.sub(r", \d+s,", ", 0s,", line))
        self.assertRegex(line, rf"{unnamed[:9]} \({self.rec(unnamed)['task']}, \d+d, its fix is not filed yet\)")
        self.assertIn(line.split(":")[0], slanes.pm_stuck_line(self.p))
        self.assertNotIn(sha[:9], slanes.recovery_line(self.p, c.load_briefs(self.p), False), "no recovery to run")
        for out in (self.fm("next").stdout, self.fm("status").stdout):
            self.assertEqual((out.count("red on trunk hold each release"), out.count(sha[:9]), out.count(unnamed[:9])), (1, 1, 1), out)
        self.p.lane = "L1"
        self.assertIn(unnamed[:9], c.next_for(self.p)[2])
        for i in range(12):
            slanes.pm_set(self.p, self.land(f"m{i}.txt"), state="kept", classes=["m.B"], fix=fix)
        self.assertIn("14 merge(s) red on trunk", slanes.pm_kept_line(self.p))
        self.assertIn("and 6 more", slanes.pm_kept_line(self.p))

    def test_only_a_person_with_a_reason_resets_a_red_that_was_ever_kept(self):
        from sampo import release
        sha = self.red()

        def reset(why="it is the test", agent="", tty=True):
            with unittest.mock.patch("sampo.hitl.agent_session", return_value=agent), \
                    unittest.mock.patch.object(slanes.sys, "stdin", unittest.mock.Mock(isatty=lambda: tty)):
                return slanes.pm_reset(self.p, sha, why)
        self.assertGreaterEqual(set(release.RED_HOLDS), set("kept semantic red conflict".split()))  # none leaves the list with its case unseen
        for state in reversed(release.RED_HOLDS):  # red and conflict come last: it was kept before
            slanes.pm_set(self.p, sha, state=state)
            for kw, said in ((dict(agent="an agent"), "only a person"), (dict(tty=False), "only a person"), (dict(why=" "), "reason")):
                with self.subTest(state=state, kw=kw), self.assertRaisesRegex(c.PolicyError, said):
                    reset(**kw)
        r = self.fm("lane", "verify", "--reset", sha, "--why", "x", check=False)
        self.assertIn("only a person resets it", r.stderr)
        self.assertEqual(reset(), [sha])
        self.assertEqual((self.rec(sha)["state"], self.rec(sha)["reset_why"]), ("settled", "it is the test"))
        (row,) = c.ledger_events(self.p, ["postmerge_reset"])
        self.assertEqual((row["data"]["sha"], row["data"]["why"]), (sha, "it is the test"))
        release.red_hold(self.p, self.repo, [sha], "fm ship")
        plain = self.land("other.txt")
        slanes.pm_set(self.p, plain, state="conflict")  # an ordinary one: open to an agent, as before
        with unittest.mock.patch("sampo.hitl.agent_session", return_value="an agent"):
            self.assertEqual(slanes.pm_reset(self.p, plain), [plain])

    def test_a_second_record_of_a_kept_merge_changes_nothing(self):
        sha = self.red()
        before = self.rec(sha)
        slanes.pm_record(self.p, sha, before["task"], self.repo, spawn=False)
        self.assertEqual(self.rec(sha), before)
        slanes.pm_set(self.p, sha, state="settled")
        slanes.pm_record(self.p, sha, before["task"], self.repo, spawn=False)
        self.assertEqual((self.rec(sha)["state"], self.rec(sha)["kept_at"]), ("pending", before["kept_at"]))


class PmRevertOffTree(PmCase):
    """T-7750: a merge a person takes back is reverted without touching main's files: the revert is built with merge-tree and main is
    fast-forwarded to it. A conflict leaves main exactly as it was, never mid-revert (2026-11-28: every verb that read
    main's code crashed on its conflict markers)."""
    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD="exit 0")
        settle = unittest.mock.patch.object(slanes, "_pm_settle", return_value=False)
        settle.start()
        self.addCleanup(settle.stop)

    def red(self, sha):
        slanes.pm_set(self.p, sha, state="red", classes=["m.T.t"])

    def dirty(self):
        """An unrelated edit and an untracked file, like another session's work in main: both must stay."""
        with open(os.path.join(self.repo, "side.txt"), "a") as f:
            f.write("mine\n")
        with open(os.path.join(self.repo, "notes.txt"), "w") as f:
            f.write("n\n")

    def assert_untouched(self, head, status):
        self.assertEqual(self.git("rev-parse", "-q", "--verify", "REVERT_HEAD"), "", "no revert left in progress")
        self.assertEqual(self.git("ls-files", "-u"), "", "no unmerged entry")
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(self.git("status", "--porcelain"), status, "main's files are as they were")
        self.assertTrue(os.path.islink(os.path.join(self.repo, "m", "old")), "the link stays a link")
        with open(os.path.join(self.repo, "side.txt")) as f:
            self.assertEqual(f.read(), "side\nmine\n")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "notes.txt")))

    def conflicted(self):
        sha = symlink_merge(self.repo, self.git, self.task())
        with unittest.mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, "T-0001", self.repo)
        self.dirty()
        self.red(sha)
        return sha, self.git("rev-parse", "HEAD"), self.git("status", "--porcelain")

    def test_revert_that_conflicts_leaves_main_as_it_was(self):
        sha, head, status = self.conflicted()
        self.assertEqual(slanes._pm_revert(self.p, self.repo, sha), "conflict")
        self.assertEqual(self.rec(sha)["state"], "red", "no hold of its own")
        self.assert_untouched(head, status)

    def test_revert_that_applies_is_one_commit_on_main_and_keeps_other_work(self):
        with open(os.path.join(self.repo, "side.txt"), "w") as f:
            f.write("side\n")
        self.git("add", "side.txt")
        self.git("commit", "-qm", "side")
        self.lane("a.txt")
        sha = self.merge("a.txt", self.task())
        head = self.git("rev-parse", "HEAD")
        self.dirty()
        self.red(sha)
        self.assertTrue(slanes._pm_revert(self.p, self.repo, sha))
        self.assertIn(f"This reverts commit {sha}", self.git("log", "-1", "--format=%B"))
        self.assertTrue(self.git("log", "-1", "--format=%s").startswith('Revert "Merge a.txt'))
        self.assertEqual(self.git("rev-parse", "HEAD^"), head, "one commit on top of main")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")), "the lane's file is gone from the files too")
        self.assertEqual(self.git("status", "--porcelain"), "M side.txt\n?? notes.txt")  # the helper strips the leading space
        self.assertTrue(slanes._pm_reverted(self.repo, sha))

    def test_revert_falls_back_in_place_and_a_stuck_one_is_undone(self):
        real = slanes._git

        def git(root, *args, **kw):
            if args[:1] == ("merge-tree",):
                return subprocess.CompletedProcess(["git", *args], 129, "", "unknown option")  # an old git
            return real(root, *args, **kw)
        sha, head, status = self.conflicted()
        with unittest.mock.patch.object(slanes, "_git", git):
            self.assertEqual(slanes._pm_revert(self.p, self.repo, sha), "conflict")
        self.assertEqual(self.rec(sha)["state"], "red", "no hold of its own")
        self.assert_untouched(head, status)
        self.assertFalse(os.path.exists(slanes._pm_revert_mark(self.repo)), "Sampo's mark goes with its revert")

    def events(self, *kinds):
        return [e["event"] for e in c.ledger_events(self.p, list(kinds))]

    def test_a_revert_git_could_not_make_waits_and_is_no_conflict(self):
        real = slanes._git
        self.lane("a.txt")
        sha = self.merge("a.txt", self.task())
        self.red(sha)
        head = self.git("rev-parse", "HEAD")
        for code, words in ((1, "merge-tree: not something we can merge"), (129, "unknown option")):  # the second: in place
            def git(root, *args, code=code, words=words, **kw):
                if args[:1] == ("merge-tree",):
                    return subprocess.CompletedProcess(["git", *args], code, "", words)
                if args[:1] == ("revert",):
                    return subprocess.CompletedProcess(["git", *args], 128, "", "fatal: No space left on device")
                return real(root, *args, **kw)
            with self.subTest(code=code), unittest.mock.patch.object(slanes, "_git", git):
                self.assertIs(slanes._pm_revert(self.p, self.repo, sha), False)
            self.assertEqual((self.rec(sha)["state"], self.git("rev-parse", "HEAD")), ("red", head))
            self.assertFalse(os.path.exists(slanes._pm_revert_mark(self.repo)))
        self.assertEqual(self.events("postmerge_revert_waiting", "lane_revert_conflict"), ["postmerge_revert_waiting"] * 2)

    def rebuilt(self, sha, gone):
        """One try to judge the requeued merge `sha`, up to the rebuild of its tree."""
        r = slanes._pm_claim(self.p, sha, self.repo)
        wt = tempfile.mkdtemp(dir=self.tmp)
        self.git("worktree", "add", "-q", "--detach", wt, sha)
        self.assertFalse(slanes._pm_rebuild(self.p, self.repo, wt, sha, r, gone))
        return self.rec(sha)

    def test_a_tree_git_could_not_rebuild_is_tried_three_times_and_blames_no_merge(self):
        self.lane("a.txt")
        sha = self.merge("a.txt", self.task())
        gone = ["0" * 40]  # git does not have it: no conflict
        slanes.pm_set(self.p, sha, after_reverts=gone)
        got = [self.rebuilt(sha, gone) for _ in range(3)]
        self.assertEqual([(r["state"], r["build_tries"], r.get("tries", 0)) for r in got], [("pending", 1, 0), ("pending", 2, 0), ("conflict", 3, 0)])
        self.assertRegex(got[-1]["note"], r"^git could not replay the earlier reverts \(exit \d+: .*bad object")
        self.assertEqual(self.events("postmerge_unrunnable", "lane_revert_conflict", "pm_done"), ["postmerge_unrunnable"] * 3)
        fix = [b.section("Raw request") for b in c.load_briefs(self.p) if "Post-merge verification blocked" in b.section("Raw request")]
        self.assertEqual(len(fix), 1)
        self.assertIn("there is nothing to resolve: free the disk", fix[0])

    def held(self):
        """Why later merges wait, or "": a merge that brings in one file of no test."""
        with unittest.mock.patch.object(slanes, "pm_spawn") as spawn:
            try:
                slanes.pm_wait(self.p, self.repo, files=["x.txt"])
            except c.PolicyError as e:
                return str(e), spawn.call_count
        return "", spawn.call_count

    def test_a_tree_git_could_not_rebuild_holds_later_merges_until_a_try_makes_it(self):
        self.lane("a.txt")
        self.git("merge", "-q", "--no-ff", "-m", "Merge a.txt", "b-a.txt")
        old = self.git("rev-parse", "HEAD")
        self.lane("b.txt")
        sha = self.merge("b.txt", self.task())
        slanes.pm_set(self.p, sha, after_reverts=[old])
        real, full = slanes._git, [True]

        def git(root, *args, **kw):
            if full[0] and args[:1] == ("revert",):
                return subprocess.CompletedProcess(["git", *args], 128, "", "fatal: No space left on device")
            return real(root, *args, **kw)
        with unittest.mock.patch.object(slanes, "_git", git):
            for _ in range(3):
                self.rebuilt(sha, [old])
            said, spawned = self.held()
            self.assertIn("conflict: git could not replay the earlier reverts (exit 128: fatal: No space left on device)", said)
            self.assertIn("[MERGE-UNBUILT] Free the disk", said)
            self.assertNotIn("[MERGE-CONFLICT]", said)
            slanes.pm_set(self.p, sha, red_at="2020-01-01T00:00:00Z", settle_head=self.git("rev-parse", "HEAD"))
            self.assertIn("No space left on device", slanes.pm_stuck_line(self.p))
            self.assertEqual(self.held()[1], 0, "tried just now: no pass is asked for")
            slanes._pm_unbuilt_again(self.p, self.repo, sha)  # still full
            self.assertEqual(self.rec(sha)["state"], "conflict")
            slanes.pm_set(self.p, sha, unbuilt="2020-01-01T00:00:00Z")
            self.assertEqual(self.held()[1], 1, "ten minutes on, a merge that waits asks for a pass")
            full[0] = False
            slanes._pm_unbuilt_again(self.p, self.repo, sha)
        r = self.rec(sha)
        self.assertEqual((r["state"], r["unbuilt"], r["build_tries"], r["after_reverts"]), ("pending", "", 0, [old]))
        self.assertEqual(self.held()[0], "")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(sha)["state"], "green")
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("fm-verify-"), 0, "no scratch tree is left")

    def test_a_tree_git_could_not_rebuild_costs_a_timed_out_run_none_of_its_tries(self):
        self.lane("a.txt")
        self.git("merge", "-q", "--no-ff", "-m", "Merge a.txt", "b-a.txt")
        old = self.git("rev-parse", "HEAD")
        self.lane("b.txt")
        sha = self.merge("b.txt", self.task())
        slanes.pm_set(self.p, sha, after_reverts=[old])
        real = slanes._git
        with unittest.mock.patch.object(slanes, "_git", lambda root, *args, **kw: subprocess.CompletedProcess(
                ["git", *args], 128, "", "fatal: No space left on device") if args[:1] == ("revert",) else real(root, *args, **kw)):
            self.rebuilt(sha, [old])
        self.env(FM_POSTMERGE_CMD="exit 124")
        seen = []
        for _ in range(2):
            slanes.pm_verify(self.p, self.repo, sha)
            seen.append((self.rec(sha)["state"], self.rec(sha)["tries"]))
        self.assertEqual(seen, [("pending", 1), ("timeout", 2)], "the timed-out run has its second try")

    def test_an_unbuilt_record_is_told_of_a_merge_that_is_taken_back_meanwhile(self):
        self.lane("a.txt")
        gone = self.merge("a.txt", self.task())
        self.lane("b.txt")
        sha = self.merge("b.txt", self.task())
        self.red(gone)
        slanes.pm_set(self.p, sha, state="conflict", unbuilt=c.now(), note="git could not", after_reverts=["1" * 40])
        self.assertIs(slanes._pm_revert(self.p, self.repo, gone), True)
        r = self.rec(sha)
        self.assertEqual((r["state"], bool(r["unbuilt"]), r["after_reverts"]), ("conflict", True, ["1" * 40, gone]), "it holds on")

    def test_an_unbuilt_tree_whose_reverts_conflict_on_a_later_try_is_a_conflict_from_then_on(self):
        self.lane("a.txt")
        self.git("merge", "-q", "--no-ff", "-m", "Merge a.txt", "b-a.txt")
        old = self.git("rev-parse", "HEAD")
        with open(os.path.join(self.repo, "a.txt"), "w") as f:
            f.write("later work\n")
        self.git("commit", "-qam", "later")
        self.lane("b.txt")
        sha = self.merge("b.txt", self.task())
        slanes.pm_set(self.p, sha, after_reverts=[old], state="conflict", unbuilt=c.now(), note="git could not")
        slanes._pm_unbuilt_again(self.p, self.repo, sha)
        self.assertEqual((self.rec(sha)["state"], self.rec(sha)["unbuilt"]), ("conflict", ""))
        self.assertIn("[MERGE-CONFLICT]", self.held()[0])
        self.assertEqual(self.events("lane_revert_conflict"), ["lane_revert_conflict"])

    def test_a_rebuild_whose_reverts_conflict_is_still_a_conflict(self):
        self.lane("a.txt")
        self.git("merge", "-q", "--no-ff", "-m", "Merge a.txt", "b-a.txt")
        old = self.git("rev-parse", "HEAD")
        with open(os.path.join(self.repo, "a.txt"), "w") as f:
            f.write("later work\n")
        self.git("commit", "-qam", "later")
        self.lane("b.txt")
        sha = self.merge("b.txt", self.task())
        slanes.pm_set(self.p, sha, after_reverts=[old])
        self.assertEqual(self.rebuilt(sha, [old])["state"], "conflict")
        self.assertEqual(self.events("postmerge_unrunnable", "lane_revert_conflict"), ["lane_revert_conflict"])

    def test_revert_git_cannot_commit_waits_and_never_reverts_in_place(self):
        """A commit-tree failure (no identity, a hook) is no older git: the record stays red and main is untouched."""
        real = slanes._git

        def git(root, *args, **kw):
            if args[:1] == ("commit-tree",):
                return subprocess.CompletedProcess(["git", *args], 128, "", "fatal: empty ident name not allowed")
            return real(root, *args, **kw)
        self.lane("a.txt")
        sha = self.merge("a.txt", self.task())
        head = self.git("rev-parse", "HEAD")
        self.red(sha)
        with unittest.mock.patch.object(slanes, "_git", git):
            self.assertFalse(slanes._pm_revert(self.p, self.repo, sha))
        self.assertEqual(self.rec(sha)["state"], "red", "retried by a later pass")
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "no revert commit made in place")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))
        self.assertEqual(self.git("rev-parse", "-q", "--verify", "REVERT_HEAD"), "")


class PmDropGone(unittest.TestCase):
    """T-7750: the files a stuck revert made go, then the folders that leaves empty: never through a symlinked folder."""
    def test_a_folder_reached_through_a_link_outside_the_checkout_stays(self):
        import tempfile
        top = tempfile.mkdtemp()
        self.addCleanup(subprocess.run, ["rm", "-rf", top])
        main, out = os.path.join(top, "main"), os.path.join(top, "out")
        os.makedirs(os.path.join(out, "b"))
        os.makedirs(os.path.join(main, "m", "x"))
        os.symlink(out, os.path.join(main, "a"))
        with open(os.path.join(main, "m", "x", "y"), "w") as f:
            f.write("y\n")
        slanes._drop_gone(main, ["a/b/z", "m/x/y"])
        self.assertTrue(os.path.isdir(os.path.join(out, "b")), "outside the checkout: left")
        self.assertTrue(os.path.islink(os.path.join(main, "a")))
        self.assertFalse(os.path.exists(os.path.join(main, "m")), "the file and the folders it left empty go")


# T-9594 review: a class in a test module the merge itself changed is its own, red on the parent too
OWN_SUITE = "[ -f base_red.txt ] && { echo 'FAIL: t (test_m.A.t)'; exit 1; }; exit 0"


class RequeuedHeadCover(PmCase):
    """T-9594: a requeued merge (after_reverts) is judged on HEAD, whose tree holds every revert. A class HEAD fails that
    the oldest pending merge's first parent fails too is trunk's, so one HEAD pass covers every pending record with no
    per-merge verify (609 of 686 pending went one full suite each, oldest first, when this fell back to pm_verify). A class
    red at HEAD only is still narrowed: the plain records by their first red, the requeued ones left to their own verify."""
    SUITE = ("[ -f base_red.txt ] && { echo 'FAIL: t (m.A.t)'; exit 1; }; "
             "[ -f bad.txt ] && { echo 'FAIL: t (m.B.t)'; exit 1; }; exit 0")

    def setUp(self):
        super().setUp()
        # the full suite and the narrowed rerun (the RERUN) each note themselves in the mark file: a per-record narrowed run shows
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; {self.SUITE}",
                 FM_POSTMERGE_RERUN=f"echo rerun >> {self.mark}; {self.SUITE}")

    def merge(self, name, tid):
        self.lane(name)  # the lane's branch first: a merge recorded pending like the land does
        return super().merge(name, tid)

    def requeued(self, name, after):
        sha = self.merge(name, self.tid)
        slanes.pm_set(self.p, sha, after_reverts=[after])
        return sha

    def verify(self, result=False):
        """pm_verify is stood in for: each call is noted, and it returns `result` (False ends the pass there)."""
        calls = []
        patch = unittest.mock.patch.object(slanes, "pm_verify",
                                           side_effect=lambda p, main, sha: calls.append(sha) or result)
        patch.start()
        self.addCleanup(patch.stop)
        return calls

    def test_requeued_and_plain_pending_red_only_before_the_oldest_are_one_pass_with_no_verify(self):
        self.tid = self.task()
        base = self.merge("base_red.txt", self.tid)  # trunk red in m.A before any pending merge, and it stays there
        slanes.pm_set(self.p, base, state="green")
        rev = self.merge("rev.txt", self.tid)  # what the requeued merge's revert takes back: no red of its own
        slanes.pm_set(self.p, rev, state="green")
        r1 = self.requeued("other.txt", rev)
        p1 = self.merge("plain.txt", self.tid)
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(calls, [], "no merge's own verify ran")
        # HEAD's own full run, its red classes alone at HEAD, then one narrowed run on each pending record's first parent (two
        # records): none is a per-merge full suite
        self.assertEqual(self.ran(), ["full", "rerun", "rerun", "rerun"], "one full suite, narrowed runs only")
        self.assertEqual((self.rec(r1)["state"], self.rec(p1)["state"]), ("green", "green"))
        self.assertTrue(self.rec(r1).get("covered_by"), "covered by HEAD")

    def test_requeued_flake_at_head_covers_every_pending_record_with_no_verify(self):
        self.tid = self.task()
        self.env(FM_POSTMERGE_RERUN="exit 0")  # HEAD's red classes are green alone: a flake, for requeued records too
        base = self.merge("base_red.txt", self.tid)
        slanes.pm_set(self.p, base, state="green")
        r1 = self.requeued("other.txt", base)
        p1 = self.merge("plain.txt", self.tid)  # two pending: the HEAD probe runs for a backlog only
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(calls, [])
        self.assertEqual((self.rec(r1)["state"], self.rec(p1)["state"]), ("green", "green"))

    def test_a_class_red_at_head_only_narrows_the_plain_records_and_leaves_the_requeued_to_their_own_verify(self):
        self.tid = self.task()
        p1 = self.merge("plain1.txt", self.tid)  # green on its own tree
        p2 = self.merge("bad.txt", self.tid)  # the first merge that fails m.B
        r1 = self.requeued("other.txt", p2)
        calls = self.verify(result=False)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(p1)["state"], "green", "the plain record before the first red one is covered by its narrowing")
        self.assertEqual(calls, [p2], "the first red plain record is judged by its own verify, not the requeued one")
        self.assertEqual(self.rec(r1)["state"], "pending", "a requeued record is never covered by a narrowing")

    def test_a_shape_red_at_head_gives_the_plain_records_before_it_one_full_run_and_leaves_the_requeued_to_verify(self):
        # T-9609: a short (shape) pass red at HEAD, non-strict: the plain records before its first red take one full run
        self.env(FM_POSTMERGE_SHAPE=f"echo shape >> {self.mark}; [ -f bad.txt ] && {{ echo 'FAIL: t (m.B.t)'; exit 1; }}; exit 0")
        self.tid = self.task()
        p1 = self.merge("plain1.txt", self.tid)  # green on its own tree
        p2 = self.merge("bad.txt", self.tid)  # the first merge the shape pass fails on
        r1 = self.requeued("other.txt", p2)
        calls = self.verify(result=False)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(p1)["state"], "green", "one full run on the plain record before the first red covers it")
        self.assertEqual(self.ran().count("full"), 1, self.ran())
        self.assertEqual(calls, [p2], "the first red plain record is judged by its own verify")
        self.assertEqual(self.rec(r1)["state"], "pending", "a requeued record is never covered by a short run")


    def test_a_class_in_a_test_module_the_merge_changed_is_its_own_not_the_parents_inheritance(self):
        self.tid = self.task()
        self.env(FM_POSTMERGE_CMD=OWN_SUITE, FM_POSTMERGE_RERUN=OWN_SUITE)
        base = self.merge("base_red.txt", self.tid)  # test_m.A red from here on, the parent of the merge below
        slanes.pm_set(self.p, base, state="green")
        m1 = self.merge("test_m.py", self.tid)  # the merge changes test_m: its red is the merge's own
        self.requeued("other.txt", m1)  # a requeued record makes the HEAD pass the one that judges it
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(calls, [m1], "the merge changing test_m is judged on its own verify, not excused as trunk's")

    def test_a_first_parent_judged_once_is_not_run_again_for_the_same_classes(self):
        self.tid = self.task()
        base = self.merge("base_red.txt", self.tid)
        slanes.pm_set(self.p, base, state="green")
        rev = self.merge("rev.txt", self.tid)  # what the revert takes back: no red of its own
        slanes.pm_set(self.p, rev, state="green")
        r1 = self.requeued("other.txt", rev)
        again =slanes.pm_rerun_cmd(self.repo, ["m.A"])
        for memo in ({}, None):
            open(self.mark, "w").close()
            for _ in range(2):
                got = slanes._pm_excused(self.p, self.repo, self.rec(r1), r1, ["m.A"], again, memo)
                self.assertEqual(got, {"m.A"})
            self.assertEqual(self.ran().count("rerun"), 1 if memo is not None else 2,
                             "a memo keeps a repeated probe from running the same parent again")

    def edit(self, name, path, delete=False, text="x\n"):
        """A merge of a lane that writes path (or deletes it) on a branch off the trunk: a fix or a re-break of trunk's red.
        A rewrite must change the file's content, or the commit is empty and the merge adds nothing."""
        self.git("checkout", "-qb", f"b-{name}")
        if delete:
            self.git("rm", "-q", path)
        else:
            with open(os.path.join(self.repo, path), "w") as f:
                f.write(text)
            self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", self.trunk)
        return super().merge(name, self.tid)

    def test_a_class_the_oldest_merges_parent_fails_is_not_excused_for_a_later_merge_that_breaks_it_again(self):
        self.tid = self.task()
        base = self.merge("base_red.txt", self.tid)  # m.A red from here on
        slanes.pm_set(self.p, base, state="green")
        p0 = self.edit("fix", "base_red.txt", delete=True)  # fixes m.A: the oldest pending merge's first parent fails it
        p1 = self.edit("again", "base_red.txt")  # breaks m.A again: its own red, not trunk's
        r1 = self.requeued("other.txt", p1)
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertIn(p1, calls, "the merge that breaks m.A again is judged on its own verify, not covered by HEAD")
        self.assertNotEqual(self.rec(r1)["state"], "green", "the requeued record is not covered by a red excused for the others")

    def test_a_requeued_records_first_parent_is_judged_with_its_reverts_applied_so_its_red_is_its_own(self):
        self.tid = self.task()
        x = self.merge("base_red.txt", self.tid)  # X breaks m.A; trunk reverted it, so s is requeued after X
        slanes.pm_set(self.p, x, state="green")
        s = self.edit("again", "base_red.txt", text="y\n")  # s breaks m.A on its own: its parent holds X's red only until X's revert
        slanes.pm_set(self.p, s, after_reverts=[x])
        self.merge("plain.txt", self.tid)  # a second pending merge: the HEAD probe runs for a backlog only
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertIn(s, calls, "s's red is its own: X reverted, its parent is green for m.A, so no class is excused")
        self.assertNotEqual(self.rec(s)["state"], "green")

    def test_a_requeued_record_changing_a_test_module_keeps_that_class_its_own_when_the_oldest_merge_does_not(self):
        self.tid = self.task()
        self.env(FM_POSTMERGE_CMD=OWN_SUITE, FM_POSTMERGE_RERUN=OWN_SUITE)
        base = self.merge("base_red.txt", self.tid)  # test_m.A red from here on
        slanes.pm_set(self.p, base, state="green")
        p0 = self.merge("other0.txt", self.tid)  # the oldest pending merge changes no test module
        r1 = self.requeued("test_m.py", p0)  # the requeued merge changes test_m: its red is its own
        calls = self.verify()
        slanes.pm_run(self.p, self.repo)
        self.assertNotEqual(self.rec(r1)["state"], "green", "test_m.A is the requeued merge's own red, not trunk's")
        self.assertFalse(self.rec(r1).get("covered_by"), "no cover of the requeued merge by a HEAD red it owns")


LONG_AGO = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3 * 86400))  # a merge three days behind trunk


class StaleSupersede(PmCase):
    """T-10750: a pending record whose merge is more than a day old and sits under a later green whole-suite pass on trunk
    settles with no run (2026-12-04: 804 pending, 771 older than a day; 42 min of suite on a 2026-11-22 merge). Newest
    first, one ancestry test each, against one anchor; a record with no whole-suite anchor after it keeps its own verify."""

    def setUp(self):
        super().setUp()
        # a red suite: a HEAD probe covers nothing, so a settled record is the supersede's own work (and a run shows in ran())
        red = "echo 'FAIL: t (m.A.t)'; exit 1"
        self.env(FM_POSTMERGE_CMD=f"echo full >> {self.mark}; {red}", FM_POSTMERGE_RERUN=f"echo rerun >> {self.mark}; {red}")
        self.tid = self.task()
        self.calls = []
        patch = unittest.mock.patch.object(slanes, "pm_verify",
                                           side_effect=lambda p, main, sha: self.calls.append(sha) or False)
        patch.start()
        self.addCleanup(patch.stop)

    def merge(self, name, tid=None, old=True, **kv):
        self.lane(name)
        sha = super().merge(name, tid or self.tid)
        slanes.pm_set(self.p, sha, **({"at": LONG_AGO} if old else {}), **kv)
        return sha

    def log(self):
        return self.fm("task", "show", self.tid, "--full").stdout

    def test_a_fresh_strict_suite_covers_old_arrivals_without_refreshing_the_queue_clock(self):
        from sampo import cli
        self.write_marker()
        sha = self.merge("aged.txt", state="green")
        self.git("commit", "--allow-empty", "-qm", "checked tip")
        top = self.git("rev-parse", "HEAD")
        slanes.pm_set(self.p, sha, covered_by=top, narrowed=False)
        slanes.pm_full_pass(self.p, self.repo, top, slanes.pm_cmd(self.repo, uncached=True, p=self.p))
        tree = c.code_tree(self.repo, top)
        self.assertTrue(tree)
        self.assertEqual(cli._pm_green_rec(self.p, tree, own=True)["sha"], sha)
        self.assertEqual(cli._pm_merge_rec(self.p, self.tid, ["test_one"])["sha"], sha)
        self.assertEqual(slanes.pm_records(self.p)[sha]["at"], LONG_AGO)

    def test_a_recent_arrival_cannot_refresh_old_or_missing_strict_suite_proof(self):
        from sampo import cli
        self.write_marker()
        sha = self.merge("late.txt", state="green", old=False)
        slanes.pm_full_pass(self.p, self.repo, sha, slanes.pm_cmd(self.repo, uncached=True, p=self.p))
        row, = slanes.pm_full_passes(self.p)
        tree = c.code_tree(self.repo, sha)
        for at in (None, 42, LONG_AGO, "2099-01-01T12:00:00Z"):
            with self.subTest(at=at), unittest.mock.patch.object(slanes, "pm_full_passes", return_value=[dict(row, at=at)]):
                self.assertIsNone(cli._pm_green_rec(self.p, tree))
                self.assertIsNone(cli._pm_merge_rec(self.p, self.tid, ["test_one"]))
        slanes.pm_set(self.p, sha, receipt_pending={"token": "abc"})
        self.assertIsNone(cli._pm_green_rec(self.p, tree))
        self.assertIsNone(cli._pm_merge_rec(self.p, self.tid, ["test_one"]))

    def write_marker(self):
        open(os.path.join(self.p.dir, "run.require-proof"), "w").close()

    def test_strict_reuse_needs_whole_suite_for_this_tree_command_and_environment(self):
        from sampo import cli
        open(os.path.join(self.p.dir, "run.require-proof"), "w").close()
        sha = self.merge("proof.txt", state="green", old=False)
        recs = slanes.pm_records(self.p)
        good = dict(sha=sha, tree=self.git("rev-parse", "HEAD^{tree}"), env=c.env_id(), at=c.now(), complete=True,
                    cmd=slanes.pm_cmd(self.repo, uncached=True, p=self.p))
        for bad in ([], [dict(good, complete=False)], [dict(good, cmd="old")], [dict(good, env="other")], [dict(good, cached=True)],
                    [dict(good, tree="wrong")], [dict(good, partial=True)]):
            with self.subTest(bad=bad), unittest.mock.patch.object(slanes, "pm_full_passes", return_value=bad):
                self.assertFalse(slanes._pm_anchor(self.p, self.repo, recs))
                self.assertIsNone(cli._pm_merge_rec(self.p, self.tid, ["test_one"]))
        with unittest.mock.patch.object(slanes, "pm_full_passes", return_value=[good]):
            self.assertEqual(slanes._pm_anchor(self.p, self.repo, recs), sha)
            self.assertEqual(cli._pm_merge_rec(self.p, self.tid, ["test_one"])["sha"], sha)

    def test_stale_supersede_batches_only_eligible_records(self):
        stale = [self.merge("x.txt"), self.merge("y.txt")]
        waiting = self.merge("w.txt", after_reverts=[stale[0]])
        green = self.merge("g.txt", state="green")
        with unittest.mock.patch.object(slanes, "_pm_cover", wraps=slanes._pm_cover) as cover:
            n = slanes._pm_supersede(self.p, self.repo, slanes.pm_records(self.p), stale + [waiting])
        self.assertEqual(n, 2)
        self.assertEqual(cover.call_count, 1)
        self.assertEqual(cover.call_args.args[2:4], (stale[::-1], green))
        self.assertEqual(self.rec(waiting)["state"], "pending")

    def test_excused_and_reconstructed_runs_are_not_full_suite_anchors(self):
        sha = self.merge("g.txt", state="green")
        for why in (dict(flaky=["case"]), dict(unrelated=["case"]), dict(after_reverts=[self.base]),
                    dict(covered_by=sha)):
            with self.subTest(why=why):
                self.assertFalse(slanes._pm_anchor(self.p, self.repo, {sha: dict(state="green", **why)}))

    def test_stale_records_under_a_later_green_record_settle_covered_by_it_with_no_run_and_no_verify(self):
        s1, s2 = self.merge("s1.txt"), self.merge("s2.txt")
        g = self.merge("g.txt", state="green")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls, [], "no pm_verify")
        self.assertEqual(self.ran(), [], "no suite run")
        for s in (s1, s2):
            self.assertEqual((self.rec(s)["state"], self.rec(s).get("covered_by")), ("green", g))
            self.assertFalse(self.rec(s).get("partial") or self.rec(s).get("narrowed"))
        self.assertRegex(self.log(), rf"superseded.*{g[:9]}")

    def test_stale_record_with_no_whole_suite_anchor_after_it_is_left_to_its_own_verify(self):
        s1 = self.merge("s1.txt")
        self.merge("p.txt", state="green", partial=True)  # a partial cover is no whole-suite pass
        self.merge("n.txt", state="green", narrowed=True)  # nor is a narrowed one
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls[:1], [s1], "its own verify, oldest first")
        self.assertEqual(self.rec(s1)["state"], "pending")

    def test_stale_record_with_no_record_after_it_goes_to_its_own_verify(self):
        s1 = self.merge("s1.txt")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls, [s1])

    def test_a_record_under_a_day_old_is_never_superseded(self):
        f1 = self.merge("f1.txt", old=False)
        self.merge("g.txt", old=False, state="green")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls, [f1])
        self.assertEqual(self.rec(f1)["state"], "pending")

    def test_a_stale_record_is_covered_and_a_fresh_one_after_the_anchor_is_not(self):
        s1 = self.merge("s1.txt")
        g = self.merge("g.txt", state="green")
        f1 = self.merge("f1.txt", old=False)  # after the anchor: no ancestor of it
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["covered_by"], g)
        self.assertEqual(self.calls, [f1])

    def test_they_settle_newest_first_one_ancestry_test_each_against_one_anchor(self):
        s1, s2, s3 = self.merge("s1.txt"), self.merge("s2.txt"), self.merge("s3.txt")
        g = self.merge("g.txt", state="green")
        seen = []
        real = slanes._pm_anc
        with unittest.mock.patch.object(slanes, "_pm_anc", side_effect=lambda m, a, b: seen.append((a, b)) or real(m, a, b)):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual([a for a, b in seen if b == g], [s3, s2, s1], "newest first, once each, all against g")

    def test_a_whole_suite_pass_row_is_an_anchor_but_a_cached_one_is_not(self):
        s1 = self.merge("s1.txt")
        f1 = self.merge("f1.txt", old=False)  # the pass ran on this tree, which holds s1
        head = self.git("rev-parse", "HEAD")
        slanes.pm_full_pass(self.p, self.repo, head, "cmd", cached=True)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.calls[:1], [s1], "a cached sweep is not the whole suite")
        self.calls.clear()
        slanes.pm_full_pass(self.p, self.repo, head, "cmd")
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["state"], "green")
        self.assertEqual(self.rec(s1)["covered_by"], head)
        self.assertEqual(self.calls, [f1])

    def test_a_reverted_anchor_is_no_anchor(self):
        s1 = self.merge("s1.txt")
        g = self.merge("g.txt", state="green")
        self.git("revert", "--no-edit", "-m", "1", g)
        slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["state"], "pending")
        self.assertEqual(self.calls[:1], [s1])

    def test_a_git_that_cannot_say_leaves_the_record_pending(self):
        s1 = self.merge("s1.txt")
        self.merge("g.txt", state="green")
        with unittest.mock.patch.object(slanes, "_pm_anc", return_value=None):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(s1)["state"], "pending")


class PmDisk(PmCase):
    def test_a_low_disk_holds_verification_without_spending_an_attempt_then_resumes(self):
        self.env(FM_POSTMERGE_CMD="exit 0")
        for name in ("a", "b"):
            self.lane(name)
            sha = self.merge(name, self.task())
            before = slanes.pm_records(self.p)
            with unittest.mock.patch.dict(os.environ, {"FOREMAN_DISK_FREE": "8e9"}), \
                    unittest.mock.patch.object(c, "scratch_tree", wraps=c.scratch_tree) as made:
                slanes.pm_run(self.p, self.repo)
                made.assert_not_called()
            self.assertEqual(slanes.pm_records(self.p), before)
            self.assertFalse(slanes._pm_runner_live(self.p))
            self.assertEqual(self.git("rev-parse", "HEAD"), sha)
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_DISK_FREE": "9e9"}):
            slanes.pm_run(self.p, self.repo)
        self.assertEqual([r["state"] for r in slanes.pm_records(self.p).values()], ["green", "green"])

    def test_a_lane_criterion_refused_for_space_is_not_a_flaky_failure(self):
        b = c.find_brief(self.p, self.task())
        refused = "FAIL  disk                 8729 MB free on checkout, below the 9 GB test floor. No tests started."
        with unittest.mock.patch.object(c, "run_command", return_value=(75, refused)) as run:
            b.meta["lane"] = self.repo
            why, _ = train._check(self.p, self.repo, self.base, b, self.base, True)
            self.assertTrue(why.startswith(slanes.VERIFY_DISK), why)
            run.assert_called_once()

    def test_a_runner_refusal_after_checkout_releases_the_claim_and_never_reverts(self):
        line = "FAIL  disk                 8729 MB free on checkout, below the 9 GB test floor. No tests started."
        self.env(FM_POSTMERGE_CMD=f"echo '{line}' >&2; exit 75", FM_POSTMERGE_RERUN=f"echo rerun >> {self.mark}; exit 0")
        for name in ("a", "b"):
            self.lane(name)
            sha = self.merge(name, self.task())
            slanes.pm_run(self.p, self.repo)
            self.assertEqual(self.git("rev-parse", "HEAD"), sha)
            for rec in slanes.pm_records(self.p).values():
                self.assertEqual((rec["state"], rec.get("tries", 0)), ("pending", 0))
                self.assertFalse(rec.get("probe_hold") or rec.get("probe_interrupt"))
            self.assertEqual(self.ran(), [])
        slanes._pm_ended_check(75, line + "\nFAIL: test_bug (test_m.C.test_bug)")


class PmStoppedOwner(PmCase):
    def test_the_verifier_leaves_custom_and_ignored_handlers_alone(self):
        import signal
        def handler(*_):
            pass
        for sig, expected in ((signal.SIGTERM, handler), (signal.SIGHUP, signal.SIG_IGN)):
            self.addCleanup(signal.signal, sig, signal.signal(sig, expected))
        with c._verify_signals():
            self.assertIs(signal.getsignal(signal.SIGTERM), handler)
            self.assertEqual(signal.getsignal(signal.SIGHUP), signal.SIG_IGN)
        self.assertIs(signal.getsignal(signal.SIGTERM), handler)
        self.assertEqual(signal.getsignal(signal.SIGHUP), signal.SIG_IGN)
        signal.signal(signal.SIGHUP, signal.SIG_DFL)
        with self.assertRaises(c.VerifyInterrupted), c._verify_signals():
            on_hangup = signal.getsignal(signal.SIGHUP)
            self.assertTrue(callable(on_hangup))
            on_hangup(signal.SIGHUP, None)
        self.assertEqual(signal.getsignal(signal.SIGHUP), signal.SIG_DFL)

    def test_ending_the_verifier_reaps_the_command_and_unwinds_its_private_tree(self):
        import signal
        import sys
        from pathlib import Path
        script = ("import os, signal, sys\nsys.path.insert(0, sys.argv[1])\n"
                  "from sampo import core as c, lanes\n"
                  "signal.signal(signal.SIGHUP, signal.SIG_DFL)\n"
                  "signal.signal(signal.SIGTERM, signal.SIG_DFL)\n"
                  "lanes.pm_run(c.find_project(os.getcwd()), os.getcwd())")
        self.env(FM_POSTMERGE_CMD='echo $$ > "$TEST_READY"; exec sleep 5', TEST_READY=self.mark)
        for sig, name in [(signal.SIGTERM, "a"), (signal.SIGHUP, "b")]:
            with self.subTest(sig=sig):
                self.lane(name)
                sha = self.merge(name, self.task())
                before = self.git("worktree", "list", "--porcelain")
                ready = Path(self.mark)
                ready.unlink(missing_ok=True)
                lib = Path(c.__file__).resolve().parents[1]
                with subprocess.Popen([sys.executable, "-IB", "-c", script, str(lib)], cwd=self.repo,
                                      stderr=subprocess.PIPE, text=True) as owner:
                    deadline = time.monotonic() + 15
                    while owner.poll() is None and time.monotonic() < deadline:
                        if ready.exists() and ready.read_text().strip():
                            break
                        time.sleep(.02)
                    owner.send_signal(sig)
                    _, err = owner.communicate(timeout=15)
                self.assertTrue(ready.exists(), err)
                self.assertEqual(os.listdir(c.scratch_root(self.repo)), [])
                self.assertEqual(self.git("worktree", "list", "--porcelain"), before)
                self.assertEqual(owner.returncode, 128 + sig, err)
                self.assertFalse(c.same_process(int(ready.read_text())))
                self.assertFalse(slanes._pm_runner_live(self.p))
                self.assertEqual(self.git("rev-parse", "HEAD"), sha)
                for row in slanes.pm_records(self.p).values():
                    self.assertEqual((row["state"], row.get("tries", 0)), ("pending", 0))


class PmSignalEnded(PmCase):
    """T-11663: a verify run a signal ended is no verdict: bash killed by SIGTERM or SIGKILL exits -15 or -9 (a shell's
    143 or 137). 2026-12-08 the post-merge verify read a terminated run as red and reverted T-5050 (2f925bb79f)."""

    def test_signalled_red_with_no_unstarted_jobs_does_not_launch_a_diagnostic(self):
        # All classes started. A prior red takes the FAILED footer, so no INCOMPLETE or not-run lines survive.
        red = "FAIL: test_x (test_mod.Cls.test_x)"
        end = ("run.py: ended from outside (SIGTERM) after 20 s: "
               "the classes still running were killed, the classes not started were not run")
        cmd = f"echo '{red}'; echo '{end}'; echo 'FAILED (1 classes: test_mod.Cls)'; exit 143"
        self.env(FM_POSTMERGE_CMD=cmd, FM_POSTMERGE_RERUN=f"echo rerun >> {self.mark}; exit 0")
        self.lane("outside")
        sha = self.merge("outside", self.task())
        slanes.pm_run(self.p, self.repo)
        self.assertFalse(os.path.exists(self.mark))
        self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertEqual(self.rec(sha).get("tries", 0), 0)
        slanes._pm_ended_check(1, red + "\n" + end)
        slanes._pm_ended_check(130, red + "\n" + end)
        slanes._pm_ended_check(143, red + "\n[test output] " + end)
        with self.assertRaises(slanes._PmEnded):
            slanes._pm_ended_check(130, red + "\n" + end.replace("SIGTERM", "SIGINT"))

    def test_a_run_a_signal_ended_leaves_the_merge_pending_and_reverts_nothing(self):
        for i, cmd in enumerate(("kill -TERM $$", "kill -KILL $$", "exit 143", "exit 137")):
            with self.subTest(cmd=cmd):
                name = f"s{i}.txt"
                self.env(FM_POSTMERGE_CMD=cmd, FM_POSTMERGE_RERUN=cmd)
                self.lane(name)
                sha = self.merge(name, self.task())
                slanes.pm_run(self.p, self.repo)
                self.assertEqual(self.rec(sha)["state"], "pending", "no verdict: it runs again")
                self.assertTrue(os.path.exists(os.path.join(self.repo, name)), "nothing was reverted")


class PmIncomplete(PmCase):
    # run.py exits 1 when there were both actual failures and unstarted jobs. The tail distinguishes that from a full run.
    CUT = "echo 'FAIL: test_t (m.B.test_t)'; echo 'not run (deadline): 1'; echo '  not run class: m.C'; exit 1"

    def merge_one(self, name):
        self.lane(name)
        return self.merge(name, self.task())

    def test_a_green_retry_of_one_red_never_proves_the_unstarted_jobs_at_head(self):
        self.env(FM_POSTMERGE_CMD=self.CUT, FM_POSTMERGE_RERUN="exit 0")
        shas = [self.merge_one(n) for n in ("a", "b")]
        with unittest.mock.patch.object(slanes, "pm_verify", return_value=False) as one:
            slanes.pm_run(self.p, self.repo)
        self.assertEqual([self.rec(s)["state"] for s in shas], ["pending", "pending"])
        one.assert_called_once_with(self.p, self.repo, shas[0])

    def test_a_cut_suite_is_a_bounded_timeout_even_if_its_only_visible_failure_would_pass_alone(self):
        self.env(FM_POSTMERGE_CMD=self.CUT, FM_POSTMERGE_RERUN=f"echo rerun >> {self.mark}; exit 0")
        sha = self.merge_one("a")
        for i, state in enumerate(("pending", "timeout"), 1):
            slanes.pm_verify(self.p, self.repo, sha)
            self.assertEqual((self.rec(sha)["state"], self.rec(sha)["tries"]), (state, i))
        self.assertEqual(self.ran(), [])
        self.assertEqual(self.git("rev-parse", "HEAD"), sha)

    def test_a_cut_success_creates_neither_green_nor_a_full_suite_receipt(self):
        self.env(FM_POSTMERGE_CMD="echo 'INCOMPLETE (stopped at its deadline)'; exit 0")
        sha = self.merge_one("a")
        self.assertFalse(slanes._pm_green_at(self.p, self.repo, sha))
        self.assertEqual(slanes.pm_full_passes(self.p), [])
        self.assertFalse(slanes._pm_cmd_green_at(self.repo, sha, slanes.pm_cmd(self.repo)))

    def test_tail_only_failure_is_never_excused_as_flaky_by_another_class(self):
        partial = ("FAIL: test_t (m.B.test_t)\n  failed class: m.A.test_lost\n"
                   "  failed class: m.B\n  failed class: invalid!\n")
        self.assertEqual(slanes.pm_classes(partial, 1), ["m.A", "m.B"])
        self.env(FM_POSTMERGE_CMD="exit 1")
        sha = self.merge_one("a")
        self.assertEqual(slanes._pm_failed_at(self.repo, sha, "echo '  failed class: m.A'; exit 1"), {"m.A"})
        self.assertEqual(slanes.pm_classes("nothing named", 1), ["suite exit 1"])

    def test_cut_class_reruns_leave_the_merge_pending_and_prove_no_inheritance(self):
        self.env(FM_POSTMERGE_CMD="echo 'FAIL: test_t (m.B.test_t)'; exit 1", FM_POSTMERGE_RERUN=self.CUT)
        sha = self.merge_one("a")
        slanes.pm_verify(self.p, self.repo, sha)
        self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertIsNone(slanes._pm_failed_at(self.repo, sha, self.CUT))

    def test_shape_cut_cannot_pass_on_an_empty_affected_set(self):
        self.env(FM_POSTMERGE_SHAPE=self.CUT, FM_POSTMERGE_CMD=f"echo full >> {self.mark}; exit 0")
        sha = self.merge_one("a")
        other = self.merge_one("b")  # two trees so a complete run for the first path cannot cover the other
        with unittest.mock.patch.object(slanes, "_pm_partial", return_value=("", [])):
            slanes._pm_green_at(self.p, self.repo, other, since=self.base, part=[])
            slanes.pm_verify(self.p, self.repo, sha)
        self.assertEqual(self.ran(), ["full", "full"])
