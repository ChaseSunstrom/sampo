"""T-7047: circuit breakers (sampo/breaker.py). A lane recovered five times for one task within six hours, with no new
commit, trips its breaker: the sixth recover is refused with the reason and one task is filed. Usage-limit waits and
other tasks never trip it, and a check reads no more than the ledger tail. Every pipeline stage has a deadline of two
times its own p90 (the default with no history); past it the stage is stopped and recorded, and the next item goes on."""
# map-links: plugin/lib/sampo/hooks.py
import datetime
import json
import os
import subprocess
import unittest
from unittest import mock

from helpers import ForemanTestCase, read_text

from sampo import breaker
from sampo import core as c

T0 = 1_800_000_000.0
H = 3600


def at(epoch):
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc)


def filed(p, tid):
    """T-13977: the captured tasks a breaker filed for tid, read from their raw request (no product code reads them)."""
    prefix = f"Circuit breaker tripped on {tid} "
    return [b for b in c.load_briefs(p) if prefix in b.section("Raw request")]


def finished(p, stage):
    """T-13977: the seconds of the stage's runs that finished (a stopped run is censored, so it doesn't count)."""
    return [s for s, stopped, _ in breaker.runs(p, stage) if not stopped]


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
            self.assertEqual(len(filed(self.p, tid)), 1, tid)

    def test_Trip_a_new_tip_after_a_trip_files_its_own_task(self):  # T-7047 review: the dedupe key follows the tip that trips
        for i in range(5):
            self.recover("T-0001", tip="old", t=T0 + i * 60)
        with self.assertRaises(Exception):
            breaker.guard(self.p, "T-0001", tip="old", now=T0 + 600)
        for i in range(5):  # a commit moved the lane: five more recovers on the new tip trip it again
            self.recover("T-0001", tip="new", t=T0 + 1000 + i * 60)
        with self.assertRaises(Exception):
            breaker.guard(self.p, "T-0001", tip="new", now=T0 + 1600)
        self.assertEqual(len(filed(self.p, "T-0001")), 2, "the second trip files its own task")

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
        self.assertEqual(len(filed(self.p, "T-0001")), 1)

    def test_Trip_files_one_task_however_often_it_trips(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        why = breaker.check(self.p, "T-0001", tip="aaa", now=T0 + 600)
        first = breaker.trip(self.p, "T-0001", why, now=T0 + 600)
        again = breaker.trip(self.p, "T-0001", why, now=T0 + 610)
        self.assertEqual(first.id, again.id)
        self.assertEqual(len(filed(self.p, "T-0001")), 1)

    def test_Trip_recover_refused_with_the_reason(self):
        for i in range(5):
            self.recover("T-0001", t=T0 + i * 60)
        with self.assertRaises(Exception) as got:
            breaker.guard(self.p, "T-0001", tip="aaa", now=T0 + 600)
        self.assertIn("breaker", str(got.exception))
        self.assertEqual(len(filed(self.p, "T-0001")), 1)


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


class LocalEndpoint(ForemanTestCase):  # T-12978: only a model router on this machine or the LAN is $0 against the Claude caps
    def routed(self, base):
        return breaker.routed_local(env={"ANTHROPIC_BASE_URL": base})

    def local(self, base, configured=frozenset()):
        with mock.patch.object(breaker, "_configured_hosts", return_value=set(configured)):
            return breaker.local_endpoint(env={"ANTHROPIC_BASE_URL": base})

    def test_LocalEndpoint_trailing_dot_still_counts_as_anthropic(self):
        for base in ("https://api.anthropic.com.", "https://API.Anthropic.COM./v1"):
            with self.subTest(base=base):
                self.assertFalse(self.routed(base))
                self.assertFalse(self.local(base))

    def test_LocalEndpoint_loopback_private_and_link_local_addresses_are_local(self):
        for base in ("http://127.0.0.1:8792", "http://[::1]:8792", "http://192.168.1.20:8792", "http://10.0.0.5:8000",
                     "http://172.16.9.9:8000", "http://169.254.10.10:8000", "http://[fe80::1]:8000",
                     "http://[::ffff:192.168.1.20]:8000"):
            with self.subTest(base=base):
                self.assertTrue(self.routed(base))
                self.assertTrue(self.local(base))

    def test_LocalEndpoint_dotless_and_dot_local_names_are_local(self):
        for base in ("http://ollamabox:8000", "http://gpu.local:8000", "http://GPU.LOCAL./v1"):
            with self.subTest(base=base):
                self.assertTrue(self.local(base))

    def test_LocalEndpoint_a_public_hosted_gateway_is_not_local(self):
        for base in ("https://gw.example.com", "https://openrouter.ai/api", "http://8.8.8.8:8000",
                     "https://proxy.example.co.uk/anthropic"):
            with self.subTest(base=base):
                self.assertTrue(self.routed(base), "still not Anthropic, so routed_local stays True for the callers")
                self.assertFalse(self.local(base), "a paid gateway is charged to the Claude caps")

    def test_LocalEndpoint_integer_hex_and_short_ipv4_spellings_are_judged_by_their_address(self):  # T-12978 adversary
        # libc reads these as IPv4 addresses; ip_address alone refuses them, so a dotless one must not count as local
        for base in ("http://2130706433:8792", "http://0x7f.1:8792", "http://3232235796:8000", "http://0xc0a80114:8000"):
            with self.subTest(base=base):
                self.assertTrue(self.local(base))
        for base in ("http://134744072:443", "http://0x08080808/v1", "http://8.8.8:443", "http://1074003968:443"):
            with self.subTest(base=base):
                self.assertFalse(self.local(base), "a public address spelled as one number is a paid route")

    def test_LocalEndpoint_a_configured_lan_model_host_is_local(self):
        self.assertTrue(self.local("https://llm.lan.example/v1", configured={"llm.lan.example"}))
        self.assertFalse(self.local("https://llm.other.example/v1", configured={"llm.lan.example"}))

    def test_LocalEndpoint_unset_or_anthropic_base_is_not_local(self):
        for base in (None, "", "https://api.anthropic.com"):
            with self.subTest(base=base):
                self.assertFalse(self.local(base) if base else breaker.local_endpoint(env={}))

    def test_LocalEndpoint_configured_hosts_are_non_claude_profiles_and_the_local_servers(self):
        from sampo import models
        conf = {"qwen4": {"base_url": "https://llm.lan.example/v1", "model": "qwen4-35b"},
                "claude": {"kind": "anthropic", "base_url": "https://api.anthropic.com", "model": "claude-haiku-5-5"}}
        with mock.patch.object(models, "configured", return_value=(None, conf)):
            hosts = breaker._configured_hosts()
        self.assertIn("llm.lan.example", hosts)
        self.assertNotIn("api.anthropic.com", hosts)
        self.assertIn("127.0.0.1", hosts)

    def test_LocalEndpoint_configured_hosts_empty_when_models_json_unreadable(self):
        from sampo import models
        with mock.patch.object(models, "configured", side_effect=models.ModelError("unreadable")):
            hosts = breaker._configured_hosts()
        self.assertIn("127.0.0.1", hosts, "the local servers are still local")
        self.assertNotIn("llm.lan.example", hosts)


class Deadline(Base):
    def test_land_refusals_cannot_set_a_deadline_or_end_timeout_backoff(self):
        from sampo import lanepilot, pilotsig
        clock = [0.0]

        def attempt(tid, seconds, code):
            proc = mock.Mock(pid=424242, returncode=code)

            def communicate(timeout):
                if proc.communicate.call_count > 1:
                    return "", ""
                clock[0] += seconds
                if code == 124:
                    raise subprocess.TimeoutExpired("sampo", timeout)
                return ("", "refused" if code else "")

            proc.communicate.side_effect = communicate
            with (mock.patch.object(breaker, "_now", lambda: clock[0]),
                  mock.patch.object(lanepilot.subprocess, "Popen", return_value=proc),
                  mock.patch.object(pilotsig, "_kill_group")):
                self.assertEqual(lanepilot._accept(tid, self.repo)[0], code)

        attempt("T-0001", 1.900, 1)
        attempt("T-0002", 3.252, 3)
        self.assertEqual(finished(self.p, "land"), [])
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.DEFAULT_S["land"])
        for n in range(breaker.MIN_RUNS):
            attempt(f"T-001{n}", 50, 0)
        self.assertEqual(finished(self.p, "land"), [50] * breaker.MIN_RUNS)
        self.assertEqual(breaker.limit_s(self.p, "land"), 100)
        attempt("T-0004", 101, 124)
        attempt("T-0005", 2, 1)
        self.assertEqual(breaker.limit_s(self.p, "land"), 202)
        attempt("T-0006", 60, 0)
        self.assertEqual(breaker.limit_s(self.p, "land"), 120)

    def test_land_history_before_accept_exit_tracking_cannot_recreate_the_refusal_cutoff(self):
        for tid, secs, limit in (("T-0001", 1.900, 1800), ("T-0002", 3.252, 3.8)):
            c.log_event(self.p, "stage_timed", task=tid,
                        data={"stage": "land", "secs": secs, "limit": limit, "ran": True, "stopped": False})
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.DEFAULT_S["land"])
        c.log_event(self.p, "stage_timed", task="T-0003",
                    data={"stage": "land", "secs": 6.585, "limit": 6.5, "ran": True, "stopped": True})
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.DEFAULT_S["land"])

    def test_Deadline_default_when_no_history(self):
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.DEFAULT_S["land"])

    def quick(self, stage, secs, n=None):
        """Finished runs of a stage, enough of them for its own p90 to set its deadline."""
        for _ in range(breaker.MIN_RUNS if n is None else n):
            c.log_event(self.p, "stage_timed", data={"stage": stage, "secs": secs, "stopped": False})

    def test_Deadline_a_few_short_runs_do_not_shorten_it(self):  # T-14758: one 4 s review gave the next one 8 s
        for stage in breaker.STAGES:
            with self.subTest(stage=stage):
                self.quick(stage, 4, 1)
                self.assertEqual(breaker.limit_s(self.p, stage), breaker.DEFAULT_S[stage], "one short run")
                self.quick(stage, 4, breaker.MIN_RUNS - 2)
                self.assertEqual(breaker.limit_s(self.p, stage), breaker.DEFAULT_S[stage], "one run too few")
                self.quick(stage, 4, 1)
                own = breaker.DEFAULT_S[stage] if stage == "review" else breaker.FACTOR * 4  # T-15532: refused reviews are quick too
                self.assertEqual(breaker.limit_s(self.p, stage), own, "enough runs to know its p90")

    def test_Deadline_a_long_first_run_lengthens_it_at_once(self):  # T-14758: only a cut below the default waits for more runs
        self.quick("land", 1700, 1)
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.FACTOR * 1700)

    def test_Deadline_is_twice_the_p90_of_its_own_stage(self):
        for secs in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
            c.log_event(self.p, "stage_timed", data={"stage": "ship", "secs": secs, "stopped": False})
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 5000, "stopped": False})
        self.assertEqual(breaker.limit_s(self.p, "ship"), 2 * 90)

    def test_Deadline_stopped_runs_do_not_feed_the_p90(self):
        c.log_event(self.p, "stage_timed", data={"stage": "ship", "secs": 9000, "stopped": True})
        self.quick("ship", 10)
        self.assertEqual(breaker.limit_s(self.p, "ship"), 2 * 10)  # the 9000 s stop is no p90 sample

    def test_Deadline_a_stopped_run_backs_the_next_limit_off(self):
        # a stage slower than its limit is stopped every run: the next limit is FACTOR times the cut run, so it can finish
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 1000, "stopped": True})
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.FACTOR * 1000)

    def test_Deadline_a_run_stopped_at_half_its_limit_backs_off_from_the_limit(self):  # T-10512: a split window stops at half
        # the replay's two halves each take half the stage limit, so the stop lands at ~limit/2 (ledger: limit 170.6, secs 85.5);
        # backing off from the elapsed secs kept the limit at 170.6 for ever, every replay cut
        self.quick("replay", 85.0)
        c.log_event(self.p, "stage_timed", data={"stage": "replay", "secs": 85.5, "limit": 170.6, "stopped": True, "ran": True})
        self.assertEqual(breaker.limit_s(self.p, "replay"), breaker.FACTOR * 170.6)

    def test_legacy_replay_stop_backs_off_but_cache_hits_and_malformed_flags_do_not(self):
        def record(**fields):
            row = dict(stage="replay", ran=False, stopped=True, secs=379.98, limit=243.5)
            c.log_event(self.p, "stage_timed", task="T-0001", data={**row, **fields})
        for _ in range(breaker.MIN_RUNS):
            record(ran=True, stopped=False, secs=121.771)
        record()
        record(stopped=False, secs=0.001)
        record(stopped="true", secs=500)
        record(stopped=1, secs=600)
        record(limit=None, secs=700)
        record(secs="380")
        record(stage="review")
        self.assertEqual(finished(self.p, "replay"), [121.771] * breaker.MIN_RUNS)
        self.assertEqual(breaker.runs(self.p, "review"), [])
        self.assertEqual(breaker.limit_s(self.p, "replay"), 2 * 379.98)
        record(secs=148270.553, limit=790.4)
        self.assertEqual(breaker.limit_s(self.p, "replay"), breaker.BACKOFF_MAX * breaker.DEFAULT_S["replay"])
        record(ran=True, stopped=False, secs=150)
        self.assertEqual(breaker.limit_s(self.p, "replay"), 300)

    def test_legacy_split_replay_backoff_respects_the_recorded_window(self):
        self.quick("replay", 85.0)
        c.log_event(self.p, "stage_timed", task="T-0001",
                    data={"stage": "replay", "secs": 85.5, "limit": 170.6, "ran": False, "stopped": True})
        self.assertEqual(breaker.limit_s(self.p, "replay"), breaker.FACTOR * 170.6)

    def test_invalid_history_cannot_abort_replay_or_turn_a_deadline_infinite(self):
        def row(secs, limit):
            return {"data": {"stage": "replay", "secs": secs, "limit": limit, "stopped": True}}
        self.assertFalse(hasattr(breaker, "filed") or hasattr(breaker, "history"), "T-13977: neither had a caller")
        for invalid in (10**400, float("inf"), 1e308, float("nan"), True, "400", []):
            with self.subTest(invalid=invalid), mock.patch.object(
                    c, "ledger_tail", return_value=[row(invalid, 900), row(80, invalid)]):
                self.assertEqual(breaker.runs(self.p, "replay"), [(80.0, True, None)])
                self.assertEqual(breaker.limit_s(self.p, "replay"), breaker.DEFAULT_S["replay"])

    def test_elapsed_overrun_backs_off_from_the_larger_of_elapsed_and_recorded_limit(self):
        c.log_event(self.p, "stage_timed", data={"stage": "replay", "secs": 750, "limit": 650, "stopped": True})
        self.assertEqual(breaker.limit_s(self.p, "replay"), 1500)

    def test_Deadline_the_backoff_has_a_ceiling(self):  # T-7047 review: repeated stops must not double the limit without bound
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 1000, "stopped": True})
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 2000, "stopped": True})
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 4000, "stopped": True})
        self.assertEqual(breaker.limit_s(self.p, "land"), breaker.BACKOFF_MAX * breaker.DEFAULT_S["land"])

    def test_Deadline_a_finished_run_after_a_stop_ends_the_backoff(self):
        self.quick("land", 50, breaker.MIN_RUNS - 1)
        c.log_event(self.p, "stage_timed", data={"stage": "land", "secs": 1000, "stopped": True})
        self.quick("land", 50, 1)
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
        for secs in range(1000, 2000, 100):
            c.log_event(self.p, "stage_timed", data={"stage": "review", "secs": secs, "stopped": False, "ran": True})
        c.log_event(self.p, "stage_timed", data={"stage": "review", "secs": 0.004, "stopped": False, "ran": False})
        self.assertEqual(breaker.limit_s(self.p, "review"), 2 * 1800)  # nearest-rank p90 of ten runs is the ninth: 1800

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
        from sampo import doctor
        path = os.path.join(self.home, "state", "logs", "hooks.log")
        # T-16034: the stage clock's line about a slow call is no error, and a loaded host writes one
        return sum(not doctor._HOOK_TIMING.match(x) for x in read_text(path).splitlines()) if os.path.exists(path) else 0

    def bad(self, event):
        """A hook whose handler fails: a planted fault (a sitecustomize), since malformed input is a refusal that never
        trips the breaker (T-3324) and any real crash a payload finds gets fixed (T-3281's spar files it). The fault
        skips _unreadable's up-front parse (outside the handler, so no breaker count) and fires in the handler's own."""
        import subprocess
        import sys
        from helpers import HOOK
        from sampo import hooks  # the helper's name comes from the module, so a rename fails here, not silently
        fault = os.path.join(self.tmp, "fault")
        os.makedirs(fault, exist_ok=True)
        with open(os.path.join(fault, "sitecustomize.py"), "w") as f:
            f.write("import json, sys\n_loads = json.loads\n"
                    "def loads(s, *a, **k):\n"
                    "    if s == '{\"planted\": \"fault\"}' and sys._getframe(1).f_code.co_name != '"
                    + hooks._unreadable.__name__ + "':\n"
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


class RoutedLaunchSites(unittest.TestCase):  # T-14151: each claude child launch sets the 1M-context flag on a router only
    KEY = "CLAUDE_CODE_DISABLE_1M_CONTEXT"

    def test_session_smith_and_kalevala_claude_children_get_the_flag_on_a_router_only(self):
        import types
        from sampo import kalevala, session, smith
        for base, want in (("http://127.0.0.1:8792", "1"), ("https://api.anthropic.com", None)):
            with self.subTest(base=base), mock.patch.dict(os.environ, {"ANTHROPIC_BASE_URL": base}):
                os.environ.pop(self.KEY, None)
                self.assertEqual(session._child_env("claude").get(self.KEY), want)
                self.assertEqual(smith.worker_env(start=True, executable="claude").get(self.KEY), want)
                seen = {}

                def runner(argv, cwd, env):
                    seen["env"] = env
                    return 0
                with mock.patch("sampo.plugins.restrict_repo_settings", return_value=[]):
                    kalevala._job(types.SimpleNamespace(root="/nonexistent", slug="fixture"), "tower",
                                  {"stage": "spec", "gen": 1}, ["claude", "-p", "go"], dict(os.environ), runner)
                self.assertEqual(seen["env"].get(self.KEY), want)
