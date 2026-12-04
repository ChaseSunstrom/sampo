"""T-7047: circuit breakers (sampo/breaker.py). A lane recovered five times for one task within six hours, with no new
commit, trips its breaker: the sixth recover is refused with the reason and one task is filed. Usage-limit waits and
other tasks never trip it, and a check reads no more than the ledger tail. Every pipeline stage has a deadline of two
times its own p90 (the default with no history); past it the stage is stopped and recorded, and the next item goes on."""
import datetime
import json
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase

from sampo import breaker
from sampo import core as c

T0 = 1_800_000_000.0
H = 3600


def at(epoch):
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc)


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.clock = [T0]
        clock = mock.patch.object(c, "clock", lambda: at(self.clock[0]))
        clock.start()
        self.addCleanup(clock.stop)

    def recover(self, tid, tip="aaa", cause="uncommitted", t=None):
        if t is not None:
            self.clock[0] = t
        c.log_event(self.p, "lane_recover", task=tid, data={"cause": cause, "attempt": 1, "tip": tip})

    def commit(self, msg, real=False):
        """A commit on the test repo's HEAD: a WIP one as resume makes it, or the builder's own work (real)."""
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit",
                        "--allow-empty", "--no-verify", "-q", "-m", msg if real else f"WIP: {msg}"],
                       check=True, capture_output=True)

    def noise(self, n):
        """n ledger lines of other events, written straight to the file (a busy project's ledger)."""
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a") as f:
            for i in range(n):
                f.write(json.dumps({"ts": c.iso(self.clock[0]), "event": "noise", "task": "T-9999", "data": {"i": i}}) + "\n")


class Tip(Base):
    def test_Tip_a_wip_commit_does_not_move_the_tip(self):
        before = breaker.tip(self.repo, "HEAD")
        self.commit("T-0001 builder stopped; work kept by fm lane resume")
        self.assertEqual(breaker.tip(self.repo, "HEAD"), before)

    def test_Tip_a_git_that_times_out_is_no_tip_not_a_crash(self):  # the recover and resume that call it never raise for git
        with mock.patch.object(breaker.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 10)):
            self.assertIsNone(breaker.tip(self.repo, "HEAD"))

    def test_Tip_a_git_that_times_out_once_is_asked_again(self):  # T-7047 review: one slow git must not leave the event tip-less
        ok = subprocess.CompletedProcess([], 0, stdout="abc123\n", stderr="")
        with mock.patch.object(breaker.subprocess, "run", side_effect=[subprocess.TimeoutExpired("git", 10), ok]):
            self.assertEqual(breaker.tip(self.repo, "HEAD"), "abc123")

    def test_Tip_the_builders_own_commit_moves_the_tip(self):
        before = breaker.tip(self.repo, "HEAD")
        self.commit("T-0001 real change", real=True)
        self.assertNotEqual(breaker.tip(self.repo, "HEAD"), before)


class Trip(Base):
    def test_Trip_dirty_recovers_trip_though_their_wip_commits_move_the_branch(self):
        # resume commits the dirty work as WIP, then records the tip after that commit: each recover sees a new WIP commit
        for i in range(5):
            self.commit(f"T-0001 builder stopped {i}")
            self.recover("T-0001", tip=breaker.tip(self.repo, "HEAD"), t=T0 + i * 60)
        why = breaker.check(self.p, "T-0001", tip=breaker.tip(self.repo, "HEAD"), now=T0 + 600)
        self.assertIsNotNone(why)

    def test_Trip_a_muted_breaker_trigger_still_files_each_trip(self):
        self.fm("triggers", "set", "breaker", "--route", "muted")  # the trigger's budget never joins one trip to another's task
        for tid in ("T-0001", "T-0002"):
            for i in range(5):
                self.recover(tid, t=T0 + i * 60)
            with self.assertRaises(Exception):
                breaker.guard(self.p, tid, tip="aaa", now=T0 + 600)
            self.assertEqual(len(breaker.filed(self.p, tid)), 1, tid)

    def test_Trip_a_new_tip_after_a_trip_files_its_own_task(self):  # T-7047 review: the dedupe key follows the tip that trips
        for i in range(5):
            self.recover("T-0001", tip="old", t=T0 + i * 60)
        with self.assertRaises(Exception):
            breaker.guard(self.p, "T-0001", tip="old", now=T0 + 600)
        for i in range(5):  # a commit moved the lane: five more recovers on the new tip trip it again
            self.recover("T-0001", tip="new", t=T0 + 1000 + i * 60)
        with self.assertRaises(Exception):
            breaker.guard(self.p, "T-0001", tip="new", now=T0 + 1600)
        self.assertEqual(len(breaker.filed(self.p, "T-0001")), 2, "the second trip files its own task")

    def test_Trip_a_busy_ledger_still_trips(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        self.noise(600)  # more lines after the recovers than the old 500-line window could see
        self.assertIsNotNone(breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600))

    def test_Trip_five_recovers_in_six_hours_refuse_the_sixth(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        why = breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600)
        self.assertIsNotNone(why)
        self.assertIn("5", why)
        self.assertIn("T-0001", why)

    def test_Trip_four_recovers_do_not_trip(self):
        for i in range(4):
            self.recover("T-0001", t=T0 + i * 60)
        self.assertIsNone(breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600))

    def test_Trip_old_recovers_outside_the_window_do_not_count(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        self.assertIsNone(breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 7 * H))

    def test_Trip_a_recover_stamped_after_the_check_clock_still_counts(self):  # T-7047 review: a clock stepped back
        for i in range(5):
            self.recover("T-0001", t=T0 + 600 + i * 60)
        self.assertIsNotNone(breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 60))

    def test_Trip_a_hand_edited_row_with_a_non_dict_data_is_skipped_not_a_crash(self):  # T-7047 review
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a") as f:
            f.write(json.dumps({"ts": c.iso(T0), "event": "lane_recover", "task": "T-0001", "data": "oops"}) + "\n")
            f.write(json.dumps({"ts": c.iso(T0), "event": "stage_timed", "task": None, "data": "oops"}) + "\n")
        for i in range(4):
            self.recover("T-0001", t=T0 + i * 60)
        self.assertIsNone(breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600))  # four counted: no trip, no error
        self.assertEqual(breaker.runs(self.p, "land"), [])  # and a non-dict stage_timed data is no run either

    def test_Trip_a_new_tip_resets_it(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        self.assertIsNone(breaker.check(self.p, "T-0001", tip="bbb", now=T0 + 600))

    def test_Trip_an_unknown_tip_still_counts_the_loop(self):  # T-7047 review: a git that times out must not disarm the breaker
        for i, tip in enumerate(["a1", "a2", "a3", "a4", "a5"]):
            self.recover("T-0001", tip=tip, t=T0 + i * 60)
        self.assertIsNotNone(breaker.check(self.p, "T-0001", tip=None, now=T0 + 600))
        with self.assertRaises(c.PolicyError):
            breaker.guard(self.p, "T-0001", tip=None, now=T0 + 600)
        self.assertEqual(len(breaker.filed(self.p, "T-0001")), 1)

    def test_Trip_files_one_task_however_often_it_trips(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        why = breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600)
        first = breaker.trip(self.p, "T-0001", why, now=T0 + 600)
        again = breaker.trip(self.p, "T-0001", why, now=T0 + 610)
        self.assertEqual(first.id, again.id)
        self.assertEqual(len(breaker.filed(self.p, "T-0001")), 1)

    def test_Trip_recover_refused_with_the_reason(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        with self.assertRaises(Exception) as got:
            breaker.guard(self.p, "T-0001", tip="aaa", now=T0 + 600)
        self.assertIn("breaker", str(got.exception))
        self.assertEqual(len(breaker.filed(self.p, "T-0001")), 1)


class NoFalseTrip(Base):
    def test_NoFalseTrip_usage_limit_waits_never_trip(self):
        for i in range(8):
            self.recover("T-0001", cause="usage_limit", t=T0 + i * 60)
        self.assertIsNone(breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600))

    def test_NoFalseTrip_other_tasks_never_count(self):
        for i in range(8):
            self.recover(f"T-{i:04d}", t=T0 + i * 60)
        self.assertIsNone(breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600))

    def test_NoFalseTrip_check_reads_no_more_than_the_ledger_tail(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        real = c.ledger_tail
        seen = []

        def spy(p, n=200, kinds=None):
            seen.append(n)
            return real(p, n=n, kinds=kinds)
        with mock.patch.object(c, "ledger_tail", side_effect=spy):
            breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600)
        self.assertTrue(seen)
        self.assertLessEqual(max(seen), breaker.TAIL)


class Deadline(Base):
    def test_Deadline_default_when_no_history(self):
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.DEFAULT_S["land"])

    def test_Deadline_is_twice_the_p90_of_its_own_stage(self):
        for secs in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
            c.log_event(self.p, "stage_timed", data={"stage": "ship", "secs": secs, "stopped": False})
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 5000, "stopped": False})
        self.assertEqual(breaker.limit_s(self.p, "ship"), 2 * 90)

    def test_Deadline_stopped_runs_do_not_feed_the_p90(self):
        c.log_event(self.p, "stage_timed", data={"stage": "ship", "secs": 9000, "stopped": True})
        c.log_event(self.p, "stage_timed", data={"stage": "ship", "secs": 10, "stopped": False})
        self.assertEqual(breaker.limit_s(self.p, "ship"), 2 * 10)  # the 9000 s stop is no p90 sample

    def test_Deadline_a_stopped_run_backs_the_next_limit_off(self):
        # a stage slower than its limit is stopped every run: the next limit is FACTOR times the cut run, so it can finish
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 1000, "stopped": True})
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.FACTOR * 1000)

    def test_Deadline_the_backoff_has_a_ceiling(self):  # T-7047 review: repeated stops must not double the limit without bound
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 1000, "stopped": True})
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 2000, "stopped": True})
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 4000, "stopped": True})
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.BACKOFF_MAX * breaker.DEFAULT_S["land"])

    def test_Deadline_a_finished_run_after_a_stop_ends_the_backoff(self):
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 1000, "stopped": True})
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 50, "stopped": False})
        self.assertEqual(breaker.limit_s(self.p, "land"), 2 * 50)

    def test_Deadline_the_ship_default_covers_the_affected_run(self):
        from sampo import release
        self.assertGreaterEqual(breaker.DEFAULT_S["ship"], release.AFFECTED_CEIL)

    def test_Deadline_the_next_item_goes_on_after_a_stop(self):  # T-7047 review: the loop moves on, it does not stop
        clock = [1000.0]
        done = []
        with mock.patch.object(breaker, "_now", lambda: clock[0]):
            for tid, took in (("T-0001", breaker.DEFAULT_S["ship"] + 1), ("T-0002", 10)):
                with breaker.stage(self.p, "ship", tid=tid) as d:
                    clock[0] += took
                    if d.expired():
                        d.stop("slow")
                done.append(tid)
        self.assertEqual(done, ["T-0001", "T-0002"])  # the stop is no exit: the second item runs and finishes
        self.assertEqual([e["task"] for e in c.ledger_tail(self.p, n=50, kinds=("stage_stopped",))], ["T-0001"])

    def test_Deadline_only_a_replay_timeout_is_a_stopped_stage(self):  # T-7047 review: another RuntimeError is no timeout
        from sampo import selfgate
        with mock.patch.object(selfgate, "_judge_replay", side_effect=RuntimeError("reply is not a list")):
            with self.assertRaises(RuntimeError):
                selfgate._judged_replay(self.p, "T-0001", None, None, [], None)
        self.assertEqual(c.ledger_tail(self.p, n=50, kinds=("stage_stopped",)), [])
        with mock.patch.object(selfgate, "_judge_replay", side_effect=selfgate.ReplayTimeout("chunk timed out")):
            with self.assertRaises(selfgate.ReplayTimeout):
                selfgate._judged_replay(self.p, "T-0001", None, None, [], None)
        stopped = c.ledger_tail(self.p, n=50, kinds=("stage_stopped",))
        self.assertEqual(len(stopped), 1)
        self.assertIn("timed out", stopped[0]["data"]["why"])

    def test_Deadline_a_replay_answered_from_the_cache_is_no_sample_of_its_stage(self):
        # T-9867 merge: a branch skipped by the closure and a base answered by the cache run no process; their ms must not set
        # the replay's p90 (a later real replay would be stopped at 2x those ms)
        import time
        from sampo import selfgate
        cache = {"verdicts": {'["ls", ""]': "allow"}}
        with mock.patch.object(selfgate, "_judge_replay", return_value=(["allow"], ["allow"], False)):
            selfgate._judged_replay(self.p, "T-0001", None, None, [["ls", ""]], cache)
        self.assertEqual(breaker.runs(self.p, "replay"), [])

        def replayed(base, new, cmds, cache, d, reads_only=False):
            time.sleep(0.01)  # a run's seconds are kept to the millisecond: an instant mock would be no run
            cache["verdicts"]['["rm", ""]'] = "deny"  # the base replayed a miss
            return ["allow"], ["allow"], False

        def branch_ran(base, new, cmds, cache, d, reads_only=False):
            time.sleep(0.01)
            return ["allow"], ["allow"], True
        with mock.patch.object(selfgate, "_judge_replay", replayed):
            selfgate._judged_replay(self.p, "T-0002", None, None, [["ls", ""]], cache)
        self.assertEqual(len(breaker.runs(self.p, "replay")), 1)
        with mock.patch.object(selfgate, "_judge_replay", branch_ran):
            selfgate._judged_replay(self.p, "T-0003", None, None, [["ls", ""]], cache)
        self.assertEqual(len(breaker.runs(self.p, "replay")), 2)

    def test_Deadline_the_accept_waits_for_the_land_deadline_not_a_600_cap(self):
        # T-7047 review: with no land history the deadline is 1800 s; the accept must wait for it, not stop at 600 s
        from sampo import lanepilot
        proc = mock.Mock(pid=424245, returncode=0)
        proc.communicate.return_value = ("", "")
        with mock.patch.object(lanepilot.subprocess, "Popen", return_value=proc):
            lanepilot._accept("T-0001", self.repo)
        self.assertGreater(proc.communicate.call_args.kwargs["timeout"], 600)

    def test_Deadline_a_timed_out_accept_takes_its_group_with_it(self):
        # the accept's merge and checks are its children: past the deadline the whole group is killed, not only the accept
        from sampo import lanepilot, pilotsig
        proc = mock.Mock(pid=424242, returncode=-9)
        proc.communicate.side_effect = [subprocess.TimeoutExpired("sampo", 1), ("", "")]
        with mock.patch.object(lanepilot.subprocess, "Popen", return_value=proc), \
                mock.patch.object(pilotsig, "_kill_group") as kill:
            code, _ = lanepilot._accept("T-0001", self.repo)
        kill.assert_called_once_with(proc)
        self.assertEqual(code, 124)

    def test_Deadline_an_interrupted_accept_takes_its_group_with_it_too(self):  # T-7047 review: Ctrl-C is no timeout
        from sampo import lanepilot, pilotsig
        proc = mock.Mock(pid=424243, returncode=None)
        proc.communicate.side_effect = KeyboardInterrupt()
        with mock.patch.object(lanepilot.subprocess, "Popen", return_value=proc), \
                mock.patch.object(pilotsig, "_kill_group") as kill, self.assertRaises(KeyboardInterrupt):
            lanepilot._accept("T-0001", self.repo)
        kill.assert_called_once_with(proc)

    def test_Deadline_a_grandchild_holding_the_pipes_does_not_hold_a_timed_out_accept(self):
        # T-7047 review: a setsid grandchild keeps the pipes open after the group kill; the drain is bounded, so _accept returns
        from sampo import lanepilot, pilotsig
        proc = mock.Mock(pid=424244, returncode=None)
        proc.communicate.side_effect = [subprocess.TimeoutExpired("sampo", 1), subprocess.TimeoutExpired("sampo", 1),
                                        subprocess.TimeoutExpired("sampo", 1)]
        with mock.patch.object(lanepilot.subprocess, "Popen", return_value=proc), \
                mock.patch.object(pilotsig, "_kill_group") as kill, \
                mock.patch.object(lanepilot, "ACCEPT_DRAIN_S", 0.01):
            code, _ = lanepilot._accept("T-0001", self.repo)
        kill.assert_called_once_with(proc)
        self.assertEqual(code, 124)
        self.assertTrue(proc.stdout.close.called)  # the pipes are closed, so the grandchild gets EPIPE, not us a hang

    def test_Deadline_a_review_that_ran_nothing_is_no_sample_of_its_stage(self):
        # T-7047 review: a review answered wholly from the verdict cache logs a few ms; it must not set the review's p90
        for secs in (100, 110, 120, 130, 140, 150, 160, 170, 180, 190):
            c.log_event(self.p, "stage_timed", data={"stage": "review", "secs": secs, "stopped": False, "ran": True})
        c.log_event(self.p, "stage_timed", data={"stage": "review", "secs": 0.004, "stopped": False, "ran": False})
        self.assertEqual(breaker.limit_s(self.p, "review"), 2 * 180)  # nearest-rank p90 of ten runs is the ninth: 180

    def test_Deadline_a_stage_opened_without_a_run_is_not_sampled(self):
        with breaker.stage(self.p, "review", tid="T-0001", ran=False):
            pass
        rows = list(c.ledger_tail(self.p, n=5, kinds=("stage_timed",)))
        self.assertIs(rows[-1]["data"]["ran"], False)
        self.assertEqual(breaker.runs(self.p, "review"), [])

    def test_Deadline_the_clock_is_monotonic(self):
        import time
        self.assertLess(abs(breaker._now() - time.monotonic()), 5)

    def test_Deadline_past_it_the_stage_is_stopped_and_recorded(self):
        clock = [1000.0]
        with mock.patch.object(breaker, "_now", lambda: clock[0]):
            with breaker.stage(self.p, "ship", tid="T-0001") as d:
                clock[0] += breaker.DEFAULT_S["ship"] + 1
                self.assertTrue(d.expired())
                d.stop("slow")
        stopped = [e for e in c.ledger_tail(self.p, n=50, kinds=("stage_stopped",))]
        self.assertEqual(len(stopped), 1)
        self.assertEqual(stopped[0]["data"]["stage"], "ship")
        self.assertEqual(stopped[0]["task"], "T-0001")

    def test_Deadline_within_the_limit_nothing_is_stopped(self):
        clock = [1000.0]
        with mock.patch.object(breaker, "_now", lambda: clock[0]):
            with breaker.stage(self.p, "land") as d:
                clock[0] += 10
                self.assertFalse(d.expired())
                self.assertGreater(d.remaining(), 0)
        self.assertEqual(c.ledger_tail(self.p, n=50, kinds=("stage_stopped",)), [])
        timed = c.ledger_tail(self.p, n=50, kinds=("stage_timed",))
        self.assertEqual(timed[-1]["data"]["stopped"], False)


class HookBreaker(ForemanTestCase):
    """T-0087: the hook breaker (hooks.py), which is kept beside the lane breakers of T-7047."""
    def log_lines(self):
        path = os.path.join(self.home, "state", "logs", "hooks.log")
        return open(path).read().count("\n") if os.path.exists(path) else 0

    def bad(self, event):
        """A hook whose handler fails: a planted fault (a sitecustomize), since malformed input is a refusal that never
        trips the breaker (T-3324) and any real crash a payload finds gets fixed (T-3281's spar files it). The fault
        skips _unreadable's up-front parse (outside the handler, so no breaker count) and fires in the handler's own."""
        import subprocess
        import sys
        from helpers import HOOK
        fault = os.path.join(self.tmp, "fault")
        os.makedirs(fault, exist_ok=True)
        with open(os.path.join(fault, "sitecustomize.py"), "w") as f:
            f.write("import json, sys\n_loads = json.loads\n"
                    "def loads(s, *a, **k):\n"
                    "    if s == '{\"planted\": \"fault\"}' and sys._getframe(1).f_code.co_name != '_unreadable':\n"
                    "        raise RuntimeError('planted fault')\n"
                    "    return _loads(s, *a, **k)\n"
                    "json.loads = loads\n")
        e = dict(os.environ, FOREMAN_HOME=self.home, PYTHONPATH=fault)
        return subprocess.run([sys.executable, HOOK, event], input='{"planted": "fault"}', env=e, capture_output=True,
                              text=True, timeout=10, cwd=self.repo)

    def test_three_failures_pause_an_event_visibly_and_a_success_resets_it(self):
        self.fm("init")
        for _ in range(3):
            self.assertEqual(self.bad("Stop").returncode, 0)  # a failing hook never blocks
        logged = self.log_lines()
        self.bad("Stop")
        self.assertEqual(self.log_lines(), logged, "paused: skipped, nothing more logged")
        view = json.loads(self.fm("ui", "--json").stdout)
        self.assertEqual(view["health"]["paused_hooks"], ["Stop"])
        self.assertIn("paused: Stop", self.fm("doctor", check=False).stdout)
        state = os.path.join(self.home, "state", "logs", "breaker.json")
        with open(state) as f:
            br = json.load(f)
        br["Stop"]["until"] = 0  # ten minutes on
        with open(state, "w") as f:
            json.dump(br, f)
        self.assertEqual(self.hook("Stop", {}).returncode, 0)  # a success resets it
        self.assertEqual(json.loads(self.fm("ui", "--json").stdout)["health"]["paused_hooks"], [])

    def test_the_gates_are_never_paused(self):
        self.fm("init")
        for _ in range(4):
            self.assertEqual(self.bad("PreToolUse").returncode, 2)  # fails closed every time
            self.bad("TaskCompleted")  # review: it refuses unevidenced work, so it must keep running
        self.assertNotIn("TaskCompleted", json.loads(self.fm("ui", "--json").stdout)["health"]["paused_hooks"])

    def test_a_damaged_breaker_file_stops_nothing(self):
        self.fm("init")
        path = os.path.join(self.home, "state", "logs", "breaker.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump({"Stop": "x", "SessionStart": {"until": "soon"}}, f)  # review: valid JSON, wrong shapes
        logged = self.log_lines()
        self.assertEqual(self.hook("Stop", {}).returncode, 0)
        self.assertEqual(self.log_lines(), logged, "no crash in the dispatcher")
        self.assertEqual(json.loads(self.fm("ui", "--json").stdout)["health"]["paused_hooks"], [])
