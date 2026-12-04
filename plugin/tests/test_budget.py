"""fm budget (T-0227): every child run and subagent records what it cost, and caps refuse what would overspend —
bounded use, not avoidance."""
import datetime
import json
import os
import time

from helpers import ForemanTestCase, read_text

from sampo import budget as bud
from sampo import core as c

STUB = r'''#!/usr/bin/env python3
import json, os, sys
sys.stdin.read()
print(json.dumps({"type": "result", "is_error": False, "total_cost_usd": 0.07,
                  "result": "## Examples\n- GIVEN a WHEN b THEN c\n## Ambiguities\n- none"}))
'''


class Budget(ForemanTestCase):
    def setUp(self):
        super().setUp()
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write(STUB)
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        self.env = {"PATH": bindir + os.pathsep + os.environ["PATH"]}
        self.fm("init")

    def spend(self):
        path = os.path.join(c.state_dir(), "spend.jsonl")
        return [json.loads(l) for l in read_text(path).splitlines()] if os.path.exists(path) else []

    def test_a_child_run_records_its_cost(self):
        tid = json.loads(self.fm("task", "new", "Export CSV", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "do", "--json").stdout)["id"]
        self.fm("oracle", tid, env=self.env)
        rec = self.spend()[-1]
        self.assertEqual((rec["feature"], rec["usd"], rec["runs"]), ("oracle", 0.07, 1))
        self.assertIn("oracle", self.fm("budget").stdout)
        self.assertIn("GIVEN a WHEN b THEN c", self.fm("task", "show", tid).stdout, "the JSON result's text is used")

    def test_caps_refuse_what_would_overspend(self):
        bud.set_caps(day=10, run=4)
        bud.record("bench", 9.5, runs=3)
        bud.RUN["usd"] = 0.0  # that spend was earlier commands' (T-2871: this process is a new command)
        bud.check("oracle", 0.3)  # fits
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("bench", 1.0)
        self.assertIn("today", str(e.exception))
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("evolve", 5.0)
        self.assertIn("per command", str(e.exception))

    def test_a_command_of_many_small_calls_stops_at_the_per_command_cap(self):
        # T-2871: moons grow's 30 calls each fit the cap alone; their total did not
        bud.set_caps(day=100, run=1.0)
        for _ in range(3):
            bud.check("moons-grow", 0.3)
            bud.record("moons-grow", 0.3)
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("moons-grow", 0.3)  # 0.9 spent this command + 0.3 > 1.0
        self.assertIn("this command", str(e.exception))

    def test_estimates_come_from_recent_runs(self):
        for usd in (0.2, 0.4):
            bud.record("research", usd, runs=1)
        self.assertAlmostEqual(bud.estimate("research", 3, fallback=9), 0.9)
        self.assertEqual(bud.estimate("never-ran", 2, fallback=0.5), 1.0)

    def test_a_torn_ledger_line_in_the_window_does_not_end_the_estimate_search(self):
        # 30 runs of research sit before 5,000 other lines, one of them torn: the window reads 5,000 lines, not fewer
        path = os.path.join(c.state_dir(), "spend.jsonl")
        rows = [json.dumps({"feature": "research", "usd": 0.2, "runs": 1}) for _ in range(30)]
        rows += [json.dumps({"feature": "other", "usd": 0.01, "runs": 1}) for _ in range(4999)]
        rows.insert(4000, '{"feature": "oth')  # a torn line
        with open(path, "w") as f:
            f.write("\n".join(rows) + "\n")
        self.assertAlmostEqual(bud.estimate("research", 1, fallback=9), 0.2, 3)

    def test_caps_halve_when_weekly_usage_is_high(self):
        bud.set_caps(day=10, run=8)
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "s1.json"), "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 85}}}, f)
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("bench", 6.0)
        self.assertIn("usage", str(e.exception))

    def test_raising_a_cap_is_recorded_as_a_costly_decision(self):
        self.fm("budget", "set", "--day", "5")
        self.fm("budget", "set", "--day", "20", "--because", "night bench")
        decisions = read_text(os.path.join(c.find_project(self.repo).dir, "decisions.md"))
        self.assertIn("night bench", decisions)
        self.assertEqual(decisions.count("budget"), 1, "lowering needs no decision")
        self.assertNotEqual(self.fm("budget", "set", "--day", "30", check=False).returncode, 0, "raising says why")

    def test_bad_caps_never_switch_the_budget_off(self):
        # T-0227 review: --day nan made every comparison false; a corrupt file crashed every command
        for bad in ("nan", "-1", "inf"):
            with self.subTest(bad=bad):
                self.assertNotEqual(self.fm("budget", "set", "--day", bad, "--because", "x", check=False).returncode, 0)
        with open(os.path.join(c.state_dir(), "budget.json"), "w") as f:
            f.write('{"day": null, "run": [1]}')
        self.assertEqual(bud.caps(), bud.DEFAULTS)
        with open(os.path.join(c.state_dir(), "budget.json"), "w") as f:
            f.write("[1, 2]")
        self.assertEqual(bud.caps(), bud.DEFAULTS)
        self.assertIn("today", self.fm("budget").stdout)

    def test_subagents_are_counted_and_capped(self):
        transcript = os.path.join(self.tmp, "agent.jsonl")
        with open(transcript, "w") as f:
            for i in range(2):
                f.write(json.dumps({"type": "assistant", "timestamp": c.now(), "message": {
                    "id": f"m{i}", "usage": {"input_tokens": 1000, "output_tokens": 100}}}) + "\n")
        self.hook("SubagentStop", {"agent_id": "a1", "agent_type": "sampo:fm-recon",
                                   "agent_transcript_path": transcript})
        rec = self.spend()[-1]
        self.assertEqual((rec["feature"], rec["tokens"]), ("subagent:sampo:fm-recon", 3000))
        self.assertIn("3,000", self.fm("budget").stdout)  # counted and shown, never a cap (T-0320)
        agent = {"tool_name": "Agent", "tool_input": {"subagent_type": "sampo:fm-recon", "prompt": "x"}}
        self.assertEqual(self.hook("PreToolUse", agent).returncode, 0)
        self.usage(seven_day=(50, 6 * 86400))  # half the week used with a seventh of it gone: under 75% (T-0364)
        self.assertEqual(self.hook("PreToolUse", agent).returncode, 0)
        self.usage(seven_day=(78, 6 * 86400))
        out = self.hook("PreToolUse", agent)  # T-5562: the hold rewrites the launch to haiku, never waits
        self.assertEqual(out.returncode, 0)
        got = json.loads(out.stdout)["hookSpecificOutput"]
        self.assertEqual((got["permissionDecision"], got["updatedInput"]["model"]), ("allow", "haiku"))
        self.assertIn("weekly usage 78%", got["permissionDecisionReason"])

    def test_fm_drive_pace_off_drops_no_work_for_usage_pace(self):
        from sampo import budget as bud  # T-2327 (user steer 2026-10-31, 3): never skip work for budget or pace
        self.usage(five_hour=(95, 3600))
        p = c.find_project(self.repo)
        self.assertIn("5-hour usage 95%", bud.degrade(p) or "")
        self.fm("drive", "on", "--pace", "off")
        self.assertIsNone(bud.degrade(c.find_project(self.repo)))
        self.fm("drive", "on", "--pace", "on")
        self.assertIn("5-hour usage 95%", bud.degrade(c.find_project(self.repo)) or "")

    def test_StopPercent_a_project_sets_its_own_usage_stop(self):  # T-8478: foreman stops at 95, the default at 80
        from sampo import pilotsig
        p = c.find_project(self.repo)
        self.assertEqual(bud.stop_percent(p), 80, "the default project stops at 80")
        self.usage(seven_day=(85, 2 * 86400))
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")
        self.assertIs(pilotsig.budget_high(p), True, "no headless run starts at 85% on the default project")
        self.assertNotEqual(self.fm("budget", "set", "--stop-percent", "95", check=False).returncode, 0,
                            "raising the usage stop says why")
        self.assertEqual(bud.stop_percent(p), 80, "a refused raise changes nothing")
        self.fm("budget", "set", "--stop-percent", "95", "--because", "foreman runs to 95")
        p = c.find_project(self.repo)
        self.assertEqual(bud.stop_percent(p), 95)
        decisions = read_text(os.path.join(c.find_project(self.repo).dir, "decisions.md"))
        self.assertIn("foreman runs to 95", decisions, "raising the usage stop is a costly decision")
        self.assertIsNone(bud.usage_high(p), "at 85% the project does not lean")
        self.assertIsNone(bud.subagent_pause(p), "subagents do not wait at 85% either")
        self.assertIs(pilotsig.budget_high(p), False, "no headless run is refused at 85% usage")
        self.usage(seven_day=(96, 2 * 86400))
        self.assertIn("weekly usage 96%", bud.usage_high(p) or "")
        self.assertIs(pilotsig.budget_high(p), True, "past the project's own 95% stop, headless runs stop")
        self.usage(five_hour=(85, 3600))
        self.assertIs(pilotsig.budget_high(p), False, "the project's own stop (95) governs the 5-hour window too: 85% refuses nothing")
        self.usage(five_hour=(96, 3600))
        self.assertIs(pilotsig.budget_high(c.find_project(self.repo)), True, "past 95% on the 5-hour window headless runs stop")
        self.assertIn("usage stop: 95%", self.fm("budget").stdout)
        self.assertNotEqual(self.fm("budget", "set", "--stop-percent", "0", check=False).returncode, 0,
                            "a stop percent is 1 to 100")
        self.assertEqual(bud.stop_percent(c.find_project(self.repo)), 95, "a refused value changes nothing")

    def test_a_project_can_turn_the_weekly_lean_off(self):
        # T-3049: "remove the weekly usage 80% lean on this project specifically" - the 5-hour window keeps its rule
        p = c.find_project(self.repo)
        self.usage(seven_day=(85, 2 * 86400))
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")
        self.assertIn("weekly usage 85%", bud.subagent_pause(p) or "")
        self.fm("drive", "on", "--pace", "off")
        self.assertIsNone(bud.usage_high(p))
        self.assertIsNone(bud.subagent_pause(p))
        self.assertIsNone(bud.effective(p)[1], "no halved caps")
        self.assertIs(json.loads(self.fm("ui", "--json").stdout)["weekly_lean"], False, "the pane reads it")
        agent = {"tool_name": "Agent", "tool_input": {"subagent_type": "sampo:fm-recon", "prompt": "x"}}
        self.assertEqual(self.hook("PreToolUse", agent).returncode, 0, "the hook lets subagents run past 80% weekly")
        self.assertNotIn("halved", self.fm("budget").stdout)
        old = os.getcwd()
        os.chdir(self.repo)  # no project given: the one holding the cwd
        try:
            self.assertIsNone(bud.usage_high())
        finally:
            os.chdir(old)
        self.usage(seven_day=(85, 2 * 86400), five_hour=(95, 3600))
        self.assertIn("5-hour usage 95%", bud.usage_high(p) or "")
        self.assertIn("5-hour usage 95%", bud.subagent_pause(p) or "")
        self.fm("drive", "on", "--pace", "on")
        self.usage(seven_day=(85, 2 * 86400))
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")

    def usage(self, **windows):
        """A statusline snapshot: window=(used %, seconds until it resets)."""
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        rl = {k: {"used_percentage": u, "resets_at": int(time.time() + s)} for k, (u, s) in windows.items()}
        with open(os.path.join(folder, "s.json"), "w") as f:
            json.dump({"rate_limits": rl}, f)

    def test_another_sessions_stale_reading_never_counts(self):  # T-2752: a previous subscription's 96% held subagents
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        old, cur = os.path.join(folder, "old.json"), os.path.join(folder, "cur.json")
        week = {"used_percentage": 96, "resets_at": int(time.time() + 86400)}
        with open(old, "w") as f:
            json.dump({"rate_limits": {"seven_day": week}}, f)
        os.utime(old, (time.time() - 86400, time.time() - 86400))  # a day older than this session's
        with open(cur, "w") as f:
            json.dump({"model": "x"}, f)  # this session's newest snapshot carries no rate_limits yet
        self.assertNotIn("seven_day", bud.rate_limits())
        with open(cur, "w") as f:
            json.dump({"rate_limits": {"seven_day": dict(week, used_percentage=11)}}, f)
        self.assertEqual(bud.rate_limits()["seven_day"], 11)

    def usage_read(self, ago, **windows):
        """T-4669: a statusline snapshot read `ago` seconds back (its file's mtime): window=(used %, seconds until its reset,
        or None for no reset time)."""
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "s.json")
        rl = {k: {"used_percentage": u, "resets_at": None if s is None else int(time.time() + s)}
              for k, (u, s) in windows.items()}
        with open(path, "w") as f:
            json.dump({"rate_limits": rl}, f)
        os.utime(path, (time.time() - ago, time.time() - ago))

    def test_a_weekly_figure_read_before_its_reset_or_too_long_ago_is_unknown(self):
        # T-4669: JARVIS (2026-11-14) skipped its loop at "weekly usage 85%" while its statusline read 0%
        p = c.find_project(self.repo)
        self.usage(seven_day=(85, -3600))  # the week reset an hour ago: the snapshot predates the reset
        self.assertIsNone(bud.usage_high(p), "a passed reset means the week emptied: never over")
        self.assertIsNone(bud.subagent_pause(p))
        self.usage_read(3 * 3600, seven_day=(85, 2 * 86400))  # read 3 h ago, reset in 2 days: the lean holds, says so
        self.assertIn("weekly usage 85% (read 3 h ago)", bud.usage_high(p) or "")
        self.assertIn("weekly usage 85%", bud.subagent_pause(p) or "")
        self.usage_read(bud.READ_STALE_S + 60, seven_day=(85, 2 * 86400))  # read past the stated age: unknown
        self.assertIsNone(bud.usage_high(p), "an old reading is not the usage now")
        self.assertIsNone(bud.subagent_pause(p))
        self.usage_read(bud.READ_STALE_S - 60, seven_day=(85, None))  # no reset time, but recent: still counted
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")
        self.usage_read(bud.READ_STALE_S + 60, seven_day=(85, None))  # no reset time and old: unknown
        self.assertIsNone(bud.usage_high(p))

    def test_a_millisecond_reset_that_has_passed_empties_the_week(self):  # T-4669: a ms epoch is read as seconds
        p = c.find_project(self.repo)
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "s.json"), "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 85,
                                                     "resets_at": int((time.time() - 3600) * 1000)}}}, f)
        self.assertIsNone(bud.usage_high(p), "the reset passed an hour ago: the week is empty")

    def test_subagents_follow_the_weeks_pace(self):
        self.assertIsNone(bud.subagent_pause(), "unknown usage never pauses")
        day = 86400
        for windows, paused in [({"seven_day": (63, 30 * 3600)}, None),           # 82% of the week gone: on pace
                                ({"seven_day": (50, 6 * day)}, None),  # T-0364: ahead of pace, but under 75% never waits
                                ({"seven_day": (78, 6 * day)}, "weekly usage 78%"),  # 14% gone: ahead of pace
                                ({"seven_day": (91, 3600)}, "weekly usage 91%"),     # never past 90%
                                ({"five_hour": (95, 3600)}, "5-hour usage 95%"),
                                ({"five_hour": (95, -60)}, None),                    # that window already reset
                                ({"seven_day": (15, 30 * day)}, None),  # a reset past a week out: pace unknown, 80% rule
                                ({"five_hour": (40, 3600), "seven_day": (20, 6 * day)}, None)]:
            self.usage(**windows)
            got = bud.subagent_pause()
            if paused is None:
                self.assertIsNone(got, windows)
            else:
                self.assertIn(paused, got or "", windows)

    def week(self, used, now, days=4):
        return {"seven_day": {"used_percentage": used, "resets_at": int(now + days * 86400)}}

    def test_usage_samples_keep_one_row_per_ten_minutes_in_a_bounded_ring(self):
        # T-3902: the statusline's readings persist under the project's state: one row per 10 min, the newest kept
        now = 1_800_000_000.0
        for k in range(3):  # three readings in ten minutes: one row, the first
            bud.note_snapshot(self.week(40 + k, now), now=now + 60 * k)
        self.assertEqual([r["used"] for r in bud.samples()], [40])
        self.assertTrue(os.path.exists(os.path.join(c.state_dir(), "usage-samples.jsonl")))
        old = bud.SAMPLE_KEEP
        self.addCleanup(setattr, bud, "SAMPLE_KEEP", old)
        bud.SAMPLE_KEEP = 4
        for k in range(1, 9):
            bud.note_snapshot(self.week(40 + k, now), now=now + 600 * k)
        self.assertEqual([r["used"] for r in bud.samples()], [45, 46, 47, 48], "the ring keeps the newest four")
        bud.note_snapshot({"seven_day": {"used_percentage": 99, "resets_at": 1}}, now=now + 9000)  # a reset past
        self.assertEqual(bud.samples()[-1]["used"], 48, "no reading of a week already reset is sampled")

    def test_budget_set_until_sets_the_horizon(self):
        self.assertIsNone(bud.horizon(), "no horizon: the 75% floor applies")
        future = int(time.time()) + 4 * 86400
        self.fm("budget", "set", "--until", str(future))
        self.assertEqual(bud.horizon(), float(future))
        self.fm("budget", "set", "--until", "2099-11-11 07:00 UTC")
        self.assertEqual(bud.horizon(), datetime.datetime(2099, 11, 11, 7, tzinfo=datetime.timezone.utc).timestamp())
        self.assertNotEqual(self.fm("budget", "set", "--until", "2001-01-01 00:00 UTC", check=False).returncode, 0,
                            "a past horizon says so")
        self.assertNotEqual(self.fm("budget", "set", "--until", "soon", check=False).returncode, 0)
        self.assertIn("2099-11-11 07:00 UTC", self.fm("budget").stdout)
        self.assertEqual(bud.caps(), bud.DEFAULTS, "the horizon is not a cap")
        self.fm("budget", "set", "--day", "12", "--because", "a bench")
        self.assertIsNotNone(bud.horizon(), "setting a cap keeps the horizon")
        self.fm("budget", "set", "--until", "off")
        self.assertIsNone(bud.horizon())
        self.fm("budget", "set", "--until", "reset")
        self.assertIsNone(bud.horizon(), "reset follows the week's reset: no snapshot, no horizon")
        self.usage(seven_day=(60, 4 * 86400))
        self.assertLess(abs(bud.horizon() - (time.time() + 4 * 86400)), 5, "reset: the week's reset of the snapshot")

    def test_with_a_horizon_the_recent_rate_paces_subagents_not_the_floor(self):
        # T-3902: at 60% of the week with 4 days left, the 75% floor would not wait; the rate over 1.5x the allowance does
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))  # the week's reset: 96 h left, allowance (100-60)/96 = 0.42 %/h
        self.usage(seven_day=(60, 4 * 86400))
        bud.note_snapshot(self.week(50, now, 4), now=now - 2 * 3600)
        bud.note_snapshot(self.week(60, now, 4), now=now)  # 10 points in 2 h: 5 %/h, over 1.5x the allowance
        self.assertIn("weekly usage 60%", bud.subagent_pause() or "", "holds under the floor")
        pace = json.loads(self.fm("budget", "--json").stdout)["pace"]
        self.assertTrue(pace["hold"])
        self.assertAlmostEqual(pace["rate"], 5.0, places=1)
        self.assertAlmostEqual(pace["allowance"], 0.417, places=2)
        self.assertGreater(pace["projected"], 100)
        agent = {"tool_name": "Agent", "tool_input": {"subagent_type": "sampo:fm-recon", "prompt": "x"}}
        held = json.loads(self.hook("PreToolUse", agent).stdout)["hookSpecificOutput"]  # Python decides with a horizon
        self.assertEqual(held["updatedInput"]["model"], "haiku", "the hook runs it on haiku while the pace holds")
        open(os.path.join(c.state_dir(), "usage-samples.jsonl"), "w").close()  # a flat hour: the rate falls back
        bud.note_snapshot(self.week(60, now, 4), now=now - 2 * 3600)
        bud.note_snapshot(self.week(60, now, 4), now=now)
        self.assertIsNone(bud.subagent_pause(), "released when the rate falls under 1.5x the allowance")
        self.assertIsNone(bud.degrade())

    def test_the_floor_does_not_wait_with_a_horizon_on_a_steady_week(self):
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))
        self.usage(seven_day=(78, 4 * 86400))  # over the floor, but the rate is flat: no hold
        bud.note_snapshot(self.week(78, now - 3600, 4), now=now - 3600)
        bud.note_snapshot(self.week(78, now, 4), now=now)
        self.assertIsNone(bud.subagent_pause())
        bud.set_horizon(now - 60)  # a horizon already past: the floor again
        self.assertIn("weekly usage 78%", bud.subagent_pause() or "")

    def test_a_project_stop_moves_the_horizon_pace_hold(self):  # T-8478: the pace hold reads the project's stop percent
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))
        self.usage(seven_day=(70, 4 * 86400))
        # both readings in the same week (one reset): weekly_rate compares only rows that share a reset
        bud.note_snapshot({"seven_day": {"used_percentage": 60, "resets_at": int(now + 4 * 86400)}}, now=now - 2 * 3600)
        bud.note_snapshot(self.week(70, now, 4), now=now)  # 10 points in 2 h: over 1.5x the allowance at 80
        self.assertIn("weekly usage 70%", bud.subagent_pause(c.find_project(self.repo)) or "", "holds at the default stop")
        self.fm("budget", "set", "--stop-percent", "95", "--because", "foreman runs to 95")
        self.assertIsNone(bud.subagent_pause(c.find_project(self.repo)), "a stop of 95 holds no earlier than 75%")

    def test_an_unknown_rate_never_holds(self):
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))
        self.usage(seven_day=(60, 4 * 86400))
        self.assertIsNone(bud.subagent_pause(), "no samples yet")
        bud.note_snapshot(self.week(60, now, 4), now=now)
        self.assertIsNone(bud.subagent_pause(), "one sample has no rate")
        self.assertIsNone(json.loads(self.fm("budget", "--json").stdout)["pace"]["rate"])


class Payback(ForemanTestCase):
    """T-8996: a payback meter weighs each optional feature's 14-day cost (USD and minutes, from the spend ledger) against
    the outcomes the ledger shows it changed, priced in USD. A feature that costs more than it saved is turned down to its
    cheapest setting, said by `sampo budget`, and logged; one that pays, or has too few runs, never is."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def spend(self, feature, n, usd, minutes=None, ago=0):
        day = (datetime.date.today() - datetime.timedelta(days=ago)).isoformat()
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "a") as f:
            for _ in range(n):
                row = {"ts": c.now(), "day": day, "feature": feature, "usd": usd, "runs": 1, "tokens": None, "project": None,
                       "detail": ""}
                if minutes is not None:
                    row["minutes"] = minutes
                f.write(json.dumps(row) + "\n")

    def caught(self, n, verdict="changes needed"):
        for i in range(n):
            c.log_event(self.p, "pilot_lens", task="T-0001", data={"lens": "adversary", "verdict": verdict, "cached": False})

    def test_payback_a_feature_that_costs_more_than_it_saved_is_turned_down_and_named(self):
        self.spend("audit", 8, 1.0)  # $8 of lens reviews
        self.caught(2)  # two fixes avoided, worth about $2 each
        got = bud.refresh(self.p)
        self.assertLess(got["review_lenses"]["payback_usd"], 0)
        why = bud.turned_down("review_lenses", self.p)
        self.assertIn("review_lenses", why)
        self.assertIn("payback", why)
        out = self.fm("budget").stdout
        self.assertIn("turned down", out)
        self.assertIn("review_lenses", out)
        self.assertIn("review_lenses", json.loads(self.fm("budget", "--json").stdout)["turned_down"])

    def test_payback_a_feature_that_pays_is_kept(self):
        self.spend("audit", 8, 0.1)
        self.caught(3)
        got = bud.refresh(self.p)
        self.assertGreater(got["review_lenses"]["payback_usd"], 0)
        self.assertIsNone(bud.turned_down("review_lenses", self.p))
        self.assertNotIn("turned down", self.fm("budget").stdout)

    def test_payback_a_feature_with_too_few_runs_is_never_turned_down(self):
        self.spend("audit", bud.PAYBACK_MIN_RUNS - 1, 9.0)  # a loss, but four runs prove nothing
        self.caught(1)
        got = bud.refresh(self.p)
        self.assertEqual(got["review_lenses"]["state"], "under-sampled")
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_a_feature_whose_outcomes_the_ledger_never_logs_is_never_turned_down(self):
        self.spend("audit", 8, 1.0)  # no pilot_lens event at all: nothing measures the lenses, so nothing says they lose
        self.assertEqual(bud.refresh(self.p)["review_lenses"]["state"], "unmetered")
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_only_the_last_14_days_count(self):
        self.spend("audit", 8, 5.0, ago=20)  # an old loss
        self.spend("audit", 6, 0.1)
        self.caught(2)
        got = bud.refresh(self.p)
        self.assertEqual(got["review_lenses"]["runs"], 6)
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_minutes_are_priced_in_usd(self):
        self.spend("audit", 8, 0.1, minutes=30)  # cheap in dollars, 240 minutes of waiting
        self.caught(1)
        got = bud.refresh(self.p)["review_lenses"]
        self.assertEqual(got["spent_minutes"], 240)
        self.assertLess(got["payback_usd"], 0)

    def test_payback_a_turn_down_is_logged_once_and_lifted_when_the_feature_pays_again(self):
        self.spend("audit", 8, 1.0)
        self.caught(1)
        bud.refresh(self.p)
        bud.refresh(self.p)
        events = [e for e in c.ledger_events(self.p, ["feature_turned_down"]) if e["data"].get("feature") == "review_lenses"]
        self.assertEqual(len(events), 1, "a second refresh does not log it again")
        self.assertEqual(events[0]["data"]["cheapest"], bud.FEATURES["review_lenses"]["cheapest"])
        self.caught(10)
        bud.refresh(self.p)
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_an_unknown_feature_is_never_turned_down(self):
        self.assertIsNone(bud.turned_down("no-such-feature", self.p))
        self.assertIsNone(bud.turned_down("review_lenses"))  # nothing measured yet, no project: not turned down

    def test_payback_degrade_with_a_feature_names_the_turn_down(self):
        self.spend("audit", 8, 1.0)
        self.caught(1)
        bud.refresh(self.p)
        self.assertIn("review_lenses", bud.degrade(self.p, feature="review_lenses") or "")
        self.assertIsNone(bud.degrade(self.p, feature="cards"))
