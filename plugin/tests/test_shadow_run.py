"""T-10623: the runner's and pilot's shadow mode. A shadow tick runs the real pick and the pilot's real plan and starts
nothing: no agent, no lease, no lane. What it would have started is written as shadow_start ledger rows, a would-be start on a
task a live agent holds is a would_double_start (unless a local model compares), and sampo shadow-report diffs the rows
against what really ran: pick, model, double-start, stall and sooner-land divergences, one filed task per class."""
import json
import os
import re
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import bus
from sampo import core as c
from sampo import ledgerreplay as lr
from sampo import lanepilot
from sampo import serve


class PreviewDiscovery(unittest.TestCase):
    def setUp(self):
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        from sampo import lanes, train
        root = self.enterContext(TemporaryDirectory())
        self.p = SimpleNamespace(root=os.path.join(root, "repo"), dir=root, slug="fixture")
        os.mkdir(self.p.root)
        self.b = c.Brief({"id": "T-1", "status": "planned", "tier": "S", "base": "b" * 40}, [], "", [])
        self.enterContext(mock.patch.object(train, "_lane_tip", return_value="a" * 40))
        self.enterContext(mock.patch.object(lanepilot, "_stamped", return_value=[]))
        self.enterContext(mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]))

    def test_discovery_repairs_in_memory_without_charging_or_rewriting_any_lane(self):
        from sampo import cli, lanes, lanedrive
        lane = os.path.join(self.p.root + ".lanes", self.b.id)
        os.makedirs(lane)
        peer = self.b.copy()
        peer.meta.update(id="T-2")
        os.mkdir(os.path.join(self.p.root + ".lanes", peer.id))

        def git(path, verb, *args, **kwargs):
            return "refs/heads/foreman/" + os.path.basename(path) if verb == "symbolic-ref" else "2"

        def patch(obj, name, **kw):
            return self.enterContext(mock.patch.object(obj, name, **kw))

        patch(c, "load_briefs", return_value=[self.b, peer])
        patch(c, "find_brief", return_value=self.b)
        patch(c, "git_head", return_value="b" * 40)
        patch(c, "_git", side_effect=git)
        patch(lanedrive, "lead_mode", return_value=False)
        patch(lanepilot, "_same_repo", return_value=True)
        patch(lanes, "landed", return_value=False)
        patch(lanepilot, "_pass_rates", return_value={})
        patch(serve, "shadow_holders", return_value=[])
        patch(c, "log_event")
        mutate = patch(cli, "mutate")
        replay = patch(lanepilot, "_recover_result", return_value=False)
        plan = patch(lanepilot, "plan", return_value={"reason": "hold"})
        serve.shadow_tick(self.p, self.p.root, models={}, pick=False, only=self.b.id)
        mutate.assert_not_called()
        self.assertTrue(replay.call_args.kwargs["preview"])
        self.assertEqual(plan.call_args.args[1].meta["lane"], lane)
        self.assertNotIn("lane", self.b.meta)
        self.assertNotIn("lane", peer.meta)

    def test_dry_plan_reports_the_contract_bound_without_refresh_or_freeze(self):
        from sampo import contract, cost, lanes
        self.b.meta.update(lane=self.p.root)
        meta = {"contract": {"tokens": 5, "tokens0": 0}}
        c.write_meta(self.p, meta)
        with mock.patch.object(c, "write_meta", wraps=c.write_meta) as write, \
                mock.patch.object(lanes, "_builder_returned", return_value=True), \
                mock.patch.object(cost, "cached_costs", return_value={"T-1": 8}) as costs:
            result = lanepilot.plan(self.p, self.b, self.p.root)
            self.assertIn("tokens", result["reason"])
            write.assert_not_called()
            self.assertEqual(c.read_meta(self.p), meta)
            costs.assert_called_once_with(self.p, compute=False, refresh=False)
            self.assertEqual(contract.over(self.p, now=42), "tokens")
            self.assertTrue(costs.call_args.kwargs["refresh"])
            self.assertEqual(c.read_meta(self.p)["contract"],
                             dict(meta["contract"], ended="tokens", ended_at=42, tokens_used=8))
            self.assertEqual(contract.over(self.p, now=43), "tokens")
            write.assert_called_once()


class ShadowBase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.main = self.repo

    def new(self, title):
        r = self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "it works :: true", "--step", "do it")
        return re.search(r"T-\d+", r.stdout)[0]

    def rows(self):
        return [e for e in c.ledger_events(self.p, ["shadow_start"])]

    def kinds(self, *kinds):
        return [e for e in c.ledger_events(self.p, list(kinds))]


class Tick(ShadowBase):
    def test_preview_skips_a_spent_task_without_touching_the_cap_or_planning_anything(self):
        from sampo import cost
        tid = self.new("Capped")
        other = self.new("Available")
        b = c.find_brief(self.p, tid)
        b.meta["cost_cap"] = "100"
        c.save_brief(self.p, b)
        with open(b.path, "rb") as f:
            original = f.read()
        with mock.patch.object(serve, "_plan_ladder_captures", return_value=False) as plan, \
                mock.patch.object(cost, "cached_costs", return_value={tid: 100}) as cached:
            got = serve.shadow_tick(self.p, self.main)
        self.assertEqual([who for who, _ in got], [other])
        with open(b.path, "rb") as f:
            self.assertEqual(f.read(), original)
        self.assertEqual(self.kinds("cost_cap_hit"), [])
        plan.assert_not_called()
        cached.assert_called_once_with(self.p, compute=False)

    def test_a_shadow_tick_starts_no_agent_and_takes_no_lease(self):
        tid = self.new("build something")
        starts = []
        real = serve.subprocess.Popen

        def spy(argv, *a, **k):  # git reads run as ever; any other program (the agent, sampo itself) is a start
            if os.path.basename(str(argv[0] if isinstance(argv, (list, tuple)) else argv).split()[0]) != "git":
                starts.append(argv)
            return real(argv, *a, **k)
        with mock.patch.object(serve.subprocess, "Popen", side_effect=spy), \
                mock.patch.object(serve, "_start_in_lane", side_effect=lambda *a, **k: starts.append(a)), \
                mock.patch.object(serve, "_spawn_model", side_effect=lambda *a, **k: starts.append(a)), \
                mock.patch.object(bus, "_write_leases", side_effect=lambda *a, **k: starts.append(a)) as leases, \
                mock.patch.object(bus, "take", side_effect=lambda *a, **k: starts.append(a), create=True):
            got = serve.shadow_tick(self.p, self.main)
        self.assertEqual([t for t, _ in got], [tid])
        self.assertEqual(starts, [], "no spawn, lane start or lease write under a shadow tick")
        leases.assert_not_called()
        self.assertEqual(self.kinds("run_lane", "run_session", "lane_start", "focus"), [], "no start event either")

    def test_the_row_carries_task_model_lane_lenses_and_the_land(self):
        tid = self.new("build something")
        got = serve.shadow_tick(self.p, self.main, models={"S": "sonnet"})
        (_, d), = got
        self.assertEqual((d["kind"], d["model"], d["lane"], d["lenses"], d["land"]), ("build", "sonnet", f"foreman/{tid}", [], ""))
        e, = self.rows()
        self.assertEqual(e["task"], tid)
        self.assertEqual(e["data"], d)

    def test_a_returned_lane_is_planned_by_the_pilots_own_plan_and_ends_in_a_land(self):
        plan = {"tid": "T-9", "outcome": "dry", "lenses": ["correctness", "security"], "model": "haiku", "reason": ""}
        with mock.patch.object(lanepilot, "_awaiting", return_value=[("T-9", "tip")]), \
                mock.patch.object(lanepilot, "plan", return_value=plan) as pl, mock.patch.object(c, "find_brief", return_value=object()), \
                mock.patch.object(lanepilot, "pilot", side_effect=AssertionError("the pilot reviewed")):
            got = serve.shadow_tick(self.p, self.main, pick=False)
        (tid, d), = got
        pl.assert_called_once()
        self.assertEqual((tid, d["kind"], d["model"], d["lenses"], d["land"]), ("T-9", "review", "haiku", ["correctness", "security"], "land"))

    def test_a_lane_the_pilot_would_stop_on_ends_in_none_with_its_reason(self):
        with mock.patch.object(lanepilot, "_awaiting", return_value=[("T-9", "tip")]), mock.patch.object(c, "find_brief", return_value=object()), \
                mock.patch.object(lanepilot, "plan", return_value={"lenses": [], "model": "", "reason": "a check is red"}):
            (_, d), = serve.shadow_tick(self.p, self.main, pick=False)
        self.assertEqual((d["land"], d["why"]), ("none", "a check is red"))

    def test_a_plan_that_raises_is_its_own_row_not_the_end_of_the_tick(self):
        with mock.patch.object(lanepilot, "_awaiting", return_value=[("T-1", "a"), ("T-2", "b")]), mock.patch.object(c, "find_brief", return_value=object()), \
                mock.patch.object(lanepilot, "plan", side_effect=[RuntimeError("boom"), {"lenses": ["x"], "model": "haiku", "reason": ""}]):
            got = serve.shadow_tick(self.p, self.main, pick=False)
        self.assertEqual([(t, d["land"]) for t, d in got], [("T-1", "none"), ("T-2", "land")])
        self.assertIn("boom", got[0][1]["why"])

    def test_a_row_is_written_only_when_it_changes(self):
        self.new("build something")
        seen = {}
        self.assertEqual(len(serve.shadow_tick(self.p, self.main, seen=seen)), 1)
        self.assertEqual(serve.shadow_tick(self.p, self.main, seen=seen), [])
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(len(serve.shadow_tick(self.p, self.main, models={"S": "opus"}, seen=seen)), 1, "another model is a new row")


class DoubleStart(ShadowBase):
    def lease(self, tid, session="s-live"):
        return {"k": {"project": self.p.slug, "task": tid, "session": session, "file": "a.py", "symbol": "*", "until": time.time() + 600}}

    def test_a_task_a_live_agent_holds_is_a_would_double_start(self):
        tid = self.new("held")
        with mock.patch.object(bus, "_leases", return_value=self.lease(tid)):
            (_, d), = serve.shadow_tick(self.p, self.main, models={"S": "sonnet"})
        self.assertTrue(d["would_double_start"])
        self.assertFalse(d["local_compare"])
        self.assertEqual(d["held_by"], ["s-live"])

    def test_a_local_model_comparison_on_a_held_task_is_allowed_and_marked(self):
        tid = self.new("held")
        with mock.patch.object(bus, "_leases", return_value=self.lease(tid)):
            (_, d), = serve.shadow_tick(self.p, self.main, models={"S": "local-qwen"})
        self.assertFalse(d["would_double_start"])
        self.assertTrue(d["local_compare"])

    def test_a_lane_pre_claim_is_no_agent_and_an_open_run_lane_is(self):
        tid = self.new("lane")
        with mock.patch.object(bus, "_leases", return_value=self.lease(tid, session=f"lane-{tid}")):
            self.assertEqual(serve.shadow_holders(self.p, tid), [])
        c.log_event(self.p, "run_lane", task=tid, data={"live": 1})
        self.assertEqual(serve.shadow_holders(self.p, tid), ["lane"])
        c.log_event(self.p, "run_session", task=tid, data={"model": "sonnet"})
        self.assertEqual(serve.shadow_holders(self.p, tid), [])


T0 = 1_800_000_000.0


def stamp(n):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(T0 + n))


class Report(ShadowBase):
    def shadow(self, at, tid, **data):
        base = {"kind": "build", "model": "default", "lane": f"foreman/{tid}", "lenses": [], "land": "", "would_double_start": False,
                "local_compare": False, "held_by": []}
        c.log_event(self.p, "shadow_start", task=tid, data={**base, **data}, ts=stamp(at))

    def real(self, at, event, tid, **data):
        c.log_event(self.p, event, task=tid, data=data, ts=stamp(at))

    def classes(self, **kw):
        return lr.shadow_report(self.p, **kw)["classes"]

    def test_a_shadow_that_matches_what_ran_diverges_nowhere(self):
        self.shadow(0, "T-1")
        self.real(60, "run_lane", "T-1")
        self.shadow(5000, "T-2", kind="review", land="land", lenses=["x"])
        self.real(5100, "lane_merge", "T-2")
        rep = lr.shadow_report(self.p)
        self.assertEqual((rep["rows"], rep["divergences"], rep["classes"]), (2, 0, {}))

    def test_pick_stall_model_double_start_and_sooner_land_are_each_named(self):
        self.shadow(0, "T-1")  # the real runner started T-9 instead
        self.real(30, "run_lane", "T-9")
        self.shadow(5000, "T-2")  # nothing started at all
        self.shadow(10000, "T-3", model="sonnet")  # started, on another model
        self.real(10030, "run_session", "T-3", model="opus")
        self.shadow(15000, "T-4", would_double_start=True, held_by=["s-1"])
        self.real(15010, "run_lane", "T-4")
        self.shadow(20000, "T-5", kind="review", land="land")  # the real land came much later
        self.real(26000, "lane_merge", "T-5")
        self.shadow(30000, "T-6", kind="review", land="land")  # never landed
        self.assertEqual(self.classes(), {"double_start": 1, "model": 1, "pick": 1, "sooner_land": 2, "stall": 1})
        rep = lr.shadow_report(self.p)
        self.assertEqual(rep["examples"]["pick"]["task"], "T-1")
        self.assertIn("T-9", rep["examples"]["pick"]["why"])
        self.assertEqual(rep["divergences"], 6)

    def test_a_local_comparison_and_a_none_land_are_no_divergence(self):
        self.shadow(0, "T-1", local_compare=True, model="local-qwen")
        self.real(10, "run_lane", "T-1")
        self.shadow(5000, "T-2", kind="review", land="none")
        self.assertEqual(self.classes(), {})

    def test_the_window_is_the_callers(self):
        self.shadow(0, "T-1")
        self.real(2000, "run_lane", "T-1")
        self.assertEqual(self.classes(), {"stall": 1})
        self.assertEqual(self.classes(window=3000), {})

    def test_no_rows_is_an_empty_report(self):
        self.assertEqual(lr.shadow_report(self.p), {"rows": 0, "divergences": 0, "classes": {}, "examples": {}})

    def test_one_task_per_class_filed_once(self):
        self.shadow(0, "T-1")
        self.shadow(5000, "T-2")
        self.shadow(10000, "T-3", would_double_start=True)
        self.real(10001, "run_lane", "T-3")
        rep = lr.shadow_report(self.p)
        self.assertEqual(set(rep["classes"]), {"stall", "double_start"})
        first = lr.file_shadow_classes(self.p, rep)
        self.assertEqual(len(first), 2)
        self.assertEqual(lr.file_shadow_classes(self.p, rep), [], "a class already filed is skipped")
        titles = " ".join(b.title for b in c.load_briefs(self.p) if b.id in first)
        self.assertIn("stall", titles)
        self.assertIn("double_start", titles)

    def test_the_replays_decision_kinds_are_unchanged_by_shadow_rows(self):
        for kind in ("accepted", "changes_asked", "accepted", "lane_merge"):
            c.log_event(self.p, kind, task="T-1", data={})
        before = [(e["event"], d) for e, d, _ in lr.replay(self.p)]
        found = lr.divergences(lr.replay(self.p))
        self.shadow(0, "T-1")
        self.shadow(1, "T-1", kind="review", land="land")
        self.assertEqual([(e["event"], d) for e, d, _ in lr.replay(self.p)], before)
        self.assertNotIn("shadow_start", lr.DECISIONS)
        self.assertEqual(lr.divergences(lr.replay(self.p)), found)


class CliShadow(ShadowBase):
    def test_zero_ticks_monitors_until_interrupted_and_reuses_deduplication(self):
        from types import SimpleNamespace
        from sampo import cli
        args = SimpleNamespace(shadow_ticks=0, shadow_every=2)
        with mock.patch.object(cli, "resolve", return_value=self.p), \
                mock.patch.object(serve, "shadow_tick", return_value=[]) as tick, \
                mock.patch.object(serve.time, "sleep", side_effect=[None, KeyboardInterrupt]) as delay, \
                self.assertRaises(KeyboardInterrupt):
            serve._cmd_shadow(args)
        self.assertEqual(delay.call_args_list, [mock.call(2), mock.call(2)])
        self.assertEqual(tick.call_count, 2)
        self.assertIs(tick.call_args_list[0].args[3], tick.call_args_list[1].args[3])

    def test_an_invalid_preview_interval_or_count_fails_before_the_first_tick(self):
        for flag, value in (("--shadow-ticks", "-1"), ("--shadow-every", "-1"), ("--shadow-every", "nan"),
                            ("--shadow-every", "inf"), ("--shadow-every", "0")):
            with self.subTest(value=value):
                result = self.fm("run", "--shadow", flag, value, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(flag, result.stderr)
                self.assertNotIn("shadow tick", result.stdout)

    def test_run_preview_honors_named_and_excluded_tasks(self):
        one = self.new("First")
        two = self.new("Second")
        self.fm("run", "--shadow", "--task", two)
        self.fm("run", "--shadow", "--skip", one)
        self.assertEqual([e["task"] for e in self.rows()], [two, two])

    def test_run_shadow_is_registered_and_starts_nothing(self):
        tid = self.new("build something")
        r = self.fm("run", "--shadow")
        self.assertIn("shadow tick 1", r.stdout)
        self.assertIn(tid, r.stdout)
        e, = self.rows()
        self.assertEqual((e["task"], e["data"]["kind"]), (tid, "build"))
        self.assertEqual(self.kinds("run_lane", "run_session", "focus"), [])

    def test_two_ticks_write_the_same_row_once(self):
        self.new("build something")
        r = self.fm("run", "--shadow", "--shadow-ticks", "2", "--shadow-every", "0.01")
        self.assertIn("shadow tick 2: nothing new", r.stdout)
        self.assertEqual(len(self.rows()), 1)

    def test_lane_pilot_shadow_is_registered(self):
        r = self.fm("lane", "pilot", "--shadow")
        self.assertIn("no returned lane awaits a pilot", r.stdout)
        self.assertEqual(self.rows(), [])
        bad = self.fm("lane", "pilot", "--shadow", "--retry", "T-1", check=False)
        self.assertNotEqual(bad.returncode, 0)

    def test_shadow_report_is_a_verb(self):
        r = self.fm("shadow-report")
        self.assertIn("0 shadow rows, 0 divergences", r.stdout)
        out = json.loads(self.fm("shadow-report", "--json").stdout)
        self.assertEqual(out["rows"], 0)


if __name__ == "__main__":
    unittest.main()
