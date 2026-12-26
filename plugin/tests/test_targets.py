"""T-5709: outcome targets. plugin/data/targets.json names six numbers the user cares about (usage run-out, accept-to-merge,
rework rounds, tokens per landed change, Sampo cost against plain Claude Code, CPU). Each has one reader that makes one
bounded read of one state file; a regressed target files a discovered task with its numbers once a day and leads the
Next line. A provisional target only tells. The fixtures are a temp state: burn.json, cpu.json (shared, in the state
folder), targets.json and targets-filed.json (per project), a cost cache, bench results, ledger events."""
import contextlib
import fcntl
import io
import json
import os
import shutil
import signal
import subprocess
import threading
import time
import types
import unittest.mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import cost, cpu, selfcheck, setup, targets

KEYS = ["usage_run_out", "accept_to_merge", "landing_throughput", "rework_per_lane", "rework_rounds", "tokens_per_change",
        "push_lag", "lead_context", "compactions", "disk_growth", "steers",  # T-5973: what a user steered on
        "sampo_vs_bare", "cpu_per_lane", "cpu", "turn_waste",  # T-5731: the top wasted-turn cause, per day
        "allin_per_lane",  # T-9657: the all-in bill's daily ratchet, today over the 7-day median
        "conflicts_per_lane",  # T-10735: the K-9B44EB conflict share of the landed lanes, daily
        "foresight_replay"]  # T-5568: the held-out replay's false alarms a day
PROVISIONAL = {"rework_per_lane", "accept_to_merge", "landing_throughput", "tokens_per_change", "disk_growth", "cpu_per_lane", "foresight_replay"}  # starting values, marked provisional in targets.json
DAY = 86400


class GuardWasteLabels(unittest.TestCase):
    def test_refusal_with_a_long_tool_name_keeps_only_its_known_category_in_the_title(self):
        from sampo import hooks
        project = types.SimpleNamespace(slug="fixture")
        tool = "mcp__synthetic_" + "very_long_name" * 4
        payload = {"tool_input": {"query": "private example"}, "session_id": "s1"}
        with unittest.mock.patch.object(hooks, "_event"), unittest.mock.patch.object(c, "log_event") as log:
            hooks._record_refusal(payload, project, tool, "outward", "private diagnostic")
        rows = [call.kwargs["data"] for call in log.call_args_list if call.args[1] == "turn_waste"]
        self.assertEqual(rows, [{"cause": "guard_refusal", "what": "", "gap": "outward"}])
        ranked = cost.turn_waste_rank([{"data": rows[0]}])
        self.assertEqual(targets.turn_waste_title("guard_refusal", 1, ranked),
                         "guard_refusal · 1 event in a day · category outward")
        self.assertEqual(rows[0]["what"], "")  # reading never rewrites the ledger

    def test_t8831_the_rule_labels_the_refusal_and_an_escalated_capture_still_stops_a_second(self):
        from sampo import hooks
        self.assertEqual(hooks._refusal_label("core:edit-state"), "core:edit-state")
        self.assertEqual(hooks._refusal_label("core:" + "x" * 40), "", "too long for a label: the category reads instead")
        self.assertEqual(hooks._refusal_label(None), "")
        title = "Turns lost to guard_refusal behind core:edit-state: 4 in a day"
        escalated = c.Brief.new("T-14777", title, "FIX", "M", source="discovered", status="captured", priority="high")
        self.assertIs(selfcheck._pending_waste([escalated], "guard_refusal", "core:edit-state"), escalated)
        scoped = c.Brief.new("T-14778", title, "FIX", "M", source="discovered", status="captured",
                             scope=("plugin/lib",))
        self.assertIs(selfcheck._pending_waste([scoped], "guard_refusal", "core:edit-state"), scoped)
        assigned = c.Brief.new("T-14779", title, "FIX", "M", source="discovered", status="captured")
        assigned.meta["owner"] = "a builder"
        self.assertIsNone(selfcheck._pending_waste([assigned], "guard_refusal", "core:edit-state"))

    def test_only_missing_guard_labels_get_categories_in_each_report_and_capture(self):
        from sampo import selfaware
        # T-14777's 63 of 113 split is synthetic. No tool identity can be recovered from the empty field.
        def event(what, gap, sid="s1", cause="guard_refusal"):
            return {"session_id": sid, "ts": "2026-12-21T00:00:00Z", "data": {"cause": cause, "gap": gap, "what": what}}

        tools = ("Bash", "Edit", "Write", "check", "lane", "ask", "Read", "Agent", "task")
        events = ([event("", "core")] * 45 + [event("", "core", "s2")] + [event("", "outward")] * 14
                  + [event("", "unrecognized"), event("", "private example"), event("", "")]
                  + [event(tools[i % len(tools)], "core") for i in range(50)]
                  + [event("", "usage_hold"), event("", "core", c.GUARD_PROBE_SESSION)])
        p = object()
        with unittest.mock.patch.object(c, "ledger_events", return_value=events), unittest.mock.patch.object(c, "flush_turn_waste"), \
                unittest.mock.patch.object(targets, "filed_recently", return_value=False):
            ranked = cost.turn_waste_classes(p, 1)
            daily = cost.turn_waste_by_day(p, 1)["2026-12-21"]
            total, title = targets.turn_waste(p, 0, None, None)
            hit = selfcheck.turn_waste_fix(p, [], 0)
        self.assertEqual(total, 113)
        self.assertEqual(title, "guard_refusal · 113 events in a day · 12 labels (category core 46 of 113)")
        self.assertEqual(hit.action[-1], title)
        self.assertEqual(ranked[0]["sessions"], 2)
        self.assertIn("behind category core", selfaware.turn_waste_line(ranked)[1])
        self.assertIn("behind category core", selfaware.turn_waste_days_lines({"2026-12-21": daily}, 1)[1])
        prior = c.Brief.new("T-14777", title, "FIX", "M", source="discovered", status="captured")
        self.assertIs(selfcheck._pending_waste([prior], "guard_refusal", ranked[0]["what"]), prior)
        self.assertEqual([(r["what"], r["count"]) for r in ranked], [(r["what"], r["count"]) for r in daily])
        counts = {r["what"]: r["count"] for r in ranked}
        self.assertEqual((counts[""], counts["category outward"], counts["Bash"]), (3, 14, 6))
        top, = cost.turn_waste_rank(events, per_cause=True)
        self.assertEqual((top["what"], top["sessions"], top["count"]), ("category core", 2, 113))
        text = cost._turns_text({"lead_turns": 0, "days": 1, "median_turn_tokens": None, "causes": [top], "top": top})
        self.assertIn("behind category core.", text)
        self.assertNotIn("category core core", text)
        self.assertEqual(cost.turn_waste_rank([event("", "core", cause="hook_timeout")])[0]["what"], "")

    def test_legacy_empty_guard_labels_still_track_the_relabelled_cause(self):
        for title in ("Turns lost to guard_refusal behind unlabelled: 4 in a day",
                      "Turns lost to guard_refusal behind 3 labels, most unlabelled: 7 in a day",
                      "guard_refusal · 7 events in a day · 3 labels (unlabelled 4 of 7)"):
            with self.subTest(title=title):
                b = c.Brief.new("T-14777", title, "FIX", "M", source="discovered", status="captured")
                b.meta["asked"] = "derived"
                before = b.render()
                for gap in ("core", "outward", "unknown"):
                    events = [{"data": {"cause": "guard_refusal", "gap": gap, "what": ""}}] * 8
                    with (unittest.mock.patch.object(c, "ledger_events", return_value=events),
                          unittest.mock.patch.object(c, "flush_turn_waste"),
                          unittest.mock.patch.object(targets, "filed_recently", return_value=False)):
                        hit = selfcheck.turn_waste_fix(object(), [b], 0)
                    self.assertIsNone(hit.action, hit)
                    self.assertIn(b.id, hit)
                    self.assertIn("unlabelled" if gap == "unknown" else f"category {gap}", hit)
                self.assertEqual(b.render(), before)
                self.assertIsNone(selfcheck._pending_waste([b], "guard_refusal", "Bash"))
                b.meta["owner"] = "already assigned"
                self.assertIsNone(selfcheck._pending_waste([b], "guard_refusal", "category core"))

    def test_distinct_guard_categories_remain_distinct(self):
        b = c.Brief.new("T-14777", "guard_refusal · 7 events in a day · category core", "FIX", "M",
                        source="discovered", status="captured")
        self.assertIsNone(selfcheck._pending_waste([b], "guard_refusal", "category outward"))
        self.assertIsNone(selfcheck._pending_waste([b], "guard_refusal", ""))

    def test_unrecognized_gaps_stay_unlabelled_even_if_they_look_like_tools_or_categories(self):
        for gap in ("Bash", "core: private", "core ", "unknown", ["core"], None):
            rows = cost.turn_waste_rank([{"data": {"cause": "guard_refusal", "gap": gap}}])
            self.assertEqual(targets.turn_waste_title("guard_refusal", 1, rows),
                             "guard_refusal · 1 event in a day · unlabelled")


class Targets(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def state(self, name):
        """A file shared by every project of this foreman (burn.json, cpu.json)."""
        return os.path.join(c.state_dir(), name)

    def pstate(self, name):
        """A file of this project (targets.json, targets-filed.json)."""
        return os.path.join(self.p.dir, name)

    def write_json(self, path, obj):
        with open(path, "w") as f:
            json.dump(obj, f)

    def write_state(self, name, obj):
        self.write_json(self.state(name), obj)

    def values(self, at=None, **vals):
        """targets.json as refresh writes it: the derived values, stamped at (default now), so a check does not redo them."""
        self.write_json(self.pstate("targets.json"), {"ts": self.now if at is None else at, "values": vals})

    def write_costs(self, costs):
        os.makedirs(os.path.dirname(cost._cache_path(self.p)), exist_ok=True)
        self.write_json(cost._cache_path(self.p), {"size": 0, "ts": self.now, "costs": costs})

    def row(self, name, now=None):
        return next(r for r in targets.evaluate(self.p, self.now if now is None else now) if r["name"] == name)

    def test_the_table_names_the_targets_with_a_target_and_a_unit(self):
        rows = targets.load()
        self.assertEqual([r["name"] for r in rows], KEYS)
        for r in rows:
            self.assertTrue(r["label"] and r["unit"] and isinstance(targets.target_of(r), (int, float)), r)  # T-14634: or a share
            self.assertIn(r["reader"], targets.READERS, r)
        sampo = next(r for r in rows if r["name"] == "sampo_vs_bare")
        self.assertEqual(sampo["target"], 0.5, "the user's 2026-11-22 bar: at most half of plain Claude Code's cost")
        self.assertEqual({r["name"] for r in rows if r.get("provisional")}, PROVISIONAL,
                         "the two starting values are provisional, the rest are not")

    def test_each_target_is_ok_or_regressed_or_unmeasured(self):
        self.assertEqual(self.row("usage_run_out")["status"], "unmeasured", "no burn.json is no reading, never ok")
        self.write_state("burn.json", {"ts": self.now, "found": []})
        self.assertEqual(self.row("usage_run_out")["status"], "ok")
        self.write_state("burn.json", {"ts": self.now, "found": [["weekly usage is on pace to run out 93 h before its reset", "x"]]})
        r = self.row("usage_run_out")
        self.assertEqual((r["status"], r["actual"]), ("regressed", 93.0))

        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=0.42)
        self.assertEqual(self.row("accept_to_merge")["status"], "ok")
        self.assertEqual(self.row("rework_rounds")["status"], "ok")
        self.assertEqual(self.row("tokens_per_change")["status"], "ok")
        self.assertEqual(self.row("sampo_vs_bare")["status"], "ok")
        self.values(accept_to_merge=45.0, rework_rounds=3.0, tokens_per_change=6_000_000, sampo_vs_bare=1.0)
        for name, actual in (("accept_to_merge", 45.0), ("rework_rounds", 3.0), ("tokens_per_change", 6_000_000),
                             ("sampo_vs_bare", 1.0)):
            r = self.row(name)
            self.assertEqual((r["status"], r["actual"]), ("regressed", actual), r)
        self.assertEqual(self.row("sampo_vs_bare", now=self.now)["target"], 0.5)

    def test_the_burn_forecast_has_one_freshness_rule_for_the_target_and_the_capture(self):
        found = [["weekly usage is on pace to run out 93 h before its reset", "x"]]
        self.write_state("burn.json", {"ts": self.now - 12 * 3600, "found": found})
        self.assertEqual(self.row("usage_run_out")["actual"], 93.0, "twelve hours old is still this day's forecast")
        self.assertIsNotNone(selfcheck.usage_burn(self.p, [], self.now).action)
        self.write_state("burn.json", {"ts": self.now - 2 * DAY, "found": found})
        self.assertEqual(self.row("usage_run_out")["status"], "unmeasured", "two days old is no reading")
        self.assertIsNone(selfcheck.usage_burn(self.p, [], self.now))

    def test_cpu_is_the_rate_of_the_newest_window_over_the_cores(self):
        cores = 4
        with unittest.mock.patch.object(cpu, "ncores", return_value=cores):
            # 20 % of 4 cores over 10 minutes is 480 s of CPU time (the counter is in microseconds)
            self.write_state("cpu.json", {"samples": {"a.scope": [[self.now - 600, 0], [self.now, 480_000_000]]}})
            r = self.row("cpu")
            self.assertEqual((r["status"], round(r["actual"])), ("regressed", 20))
            self.write_state("cpu.json", {"samples": {"a.scope": [[self.now - 600, 0], [self.now, 120_000_000]]}})
            self.assertEqual(self.row("cpu")["status"], "ok")
            self.write_state("cpu.json", {"samples": {}})
            self.assertEqual(self.row("cpu")["status"], "unmeasured")

    def test_refresh_derives_accept_to_merge_rework_tokens_and_the_bench_ratio(self):
        tid = "T-9001"
        c.log_event(self.p, "accepted", task=tid, data={"at": self.now - 45 * 60})
        c.log_event(self.p, "lane_landed", task=tid, data={"base": "a", "tip": "b", "tasks": [tid]})
        for _ in range(3):
            c.log_event(self.p, "changes_asked", task=tid, data={})
        self.write_costs({tid: 6_000_000})
        bench = os.path.join(self.p.dir, "bench", "results")
        os.makedirs(bench, exist_ok=True)
        # the real shape (bench/results/duel-*.json): a duel pair labelled by arm; an evolve result is no pair
        self.write_json(os.path.join(bench, "duel-none-foreman-1.json"),
                        {"label": "duel-none-foreman-1", "cases": [{"cost_usd": 0.5, "pass": True}, {"cost_usd": 0.7, "pass": True}]})
        self.write_json(os.path.join(bench, "duel-none-bare-1.json"),
                        {"label": "duel-none-bare-1", "bare": True, "cases": [{"cost_usd": 0.6, "pass": True}, {"cost_usd": 0.6, "pass": True}]})
        self.write_json(os.path.join(bench, "evolve-1.json"), {"label": "evolve-1", "cases": [{"cost_usd": 90.0, "pass": True}]})
        out = targets.refresh(self.p, self.now, force=True)
        v = out["values"]
        self.assertAlmostEqual(v["accept_to_merge"], 45.0, delta=1.0)
        self.assertEqual(v["rework_rounds"], 3.0)
        self.assertEqual(v["tokens_per_change"], 6_000_000)
        # sampo 1.2 $ over 2 passes against bare 1.2 $ over 2: the same cost per landed change, a ratio of 1.0 (over the 0.5 bar)
        self.assertAlmostEqual(v["sampo_vs_bare"], 1.0, places=3)
        with open(self.pstate("targets.json")) as f:
            self.assertEqual(json.load(f)["values"], v, "refresh writes what it returns")

    def test_accept_to_merge_uses_the_first_accept_stamp_not_a_re_accept(self):
        tid = "T-9001"
        c.log_event(self.p, "accepted", task=tid, data={"at": self.now - 3600})
        c.log_event(self.p, "accepted", task=tid, data={"at": self.now - 60})  # a re-accept after changes were asked
        c.log_event(self.p, "lane_landed", task=tid, data={"tasks": [tid]})
        v = targets.refresh(self.p, self.now, force=True)["values"]
        self.assertAlmostEqual(v["accept_to_merge"], 60.0, delta=1.5, msg="the first accept stamp, an hour before landing")

    def test_tokens_per_change_skips_changes_with_no_cost_and_says_how_many(self):
        for tid in ("T-9001", "T-9002"):
            c.log_event(self.p, "lane_landed", task=tid, data={"tasks": [tid]})
        self.write_costs({"T-9001": 6_000_000})  # T-9002 has no cost: left out of the average, not counted as zero
        v = targets.refresh(self.p, self.now, force=True)["values"]
        self.assertEqual(v["tokens_per_change"], 6_000_000)
        self.assertIn("1 of 2", v["notes"]["tokens_per_change"])
        self.assertIn("1 of 2", self.row("tokens_per_change")["note"])

    def test_refresh_derives_the_rework_rounds_note_with_its_split_and_worst_lane(self):
        """T-6286: the note splits the rounds of the reviewed lanes into preps and delta asks the way
        outcomes.review_rounds counts them, names the worst lane, and leaves the unreviewed lane out of the divisor."""
        c.log_event(self.p, "audit_prepped", task="T-9001", data={"tree": "aaa"})
        c.log_event(self.p, "changes_asked", task="T-9001", data={"tree": "aaa"})  # a round the prep already covers: no extra
        c.log_event(self.p, "changes_asked", task="T-9001", data={"tree": "bbb"})  # a delta round by message: an extra
        for tree in ("ccc", "ddd", "eee"):
            c.log_event(self.p, "audit_prepped", task="T-9002", data={"tree": tree})
        for tid in ("T-9001", "T-9002", "T-9003"):
            c.log_event(self.p, "lane_landed", task=tid, data={"tasks": [tid]})  # T-9003 never reviewed: no divisor slot
        v = targets.refresh(self.p, self.now, force=True)["values"]
        self.assertEqual(v["rework_rounds"], 2.5, "(2 + 3) rounds over the 2 reviewed lanes")
        note = "2 of 3 landed lanes were reviewed: 4 preps + 1 delta ask; worst T-9002 with 3"
        self.assertEqual(v["notes"]["rework_rounds"], note)
        self.assertEqual(self.row("rework_rounds")["note"], note, "evaluate surfaces the note")

    def test_rework_rounds_unreviewed_lanes_leave_the_value_unmeasured_with_its_note(self):
        """T-6286: landed lanes with no review row leave the value unmeasured (never zero rounds) and the note says so."""
        for tid in ("T-9001", "T-9002"):
            c.log_event(self.p, "lane_landed", task=tid, data={"tasks": [tid]})
        v = targets.refresh(self.p, self.now, force=True)["values"]
        self.assertNotIn("rework_rounds", v, "a lane never reviewed is unmeasured, not zero rounds")
        note = "none of the 2 landed lanes had a review row"
        self.assertEqual(v["notes"]["rework_rounds"], note)
        row = self.row("rework_rounds")
        self.assertEqual(row["status"], "unmeasured", row)
        self.assertEqual(row["note"], note)

    def test_refresh_is_bounded_no_brief_read_and_single_flight(self):
        tid = "T-9001"
        c.log_event(self.p, "accepted", task=tid, data={"at": self.now - 600})
        c.log_event(self.p, "lane_landed", task=tid, data={"tasks": [tid]})
        boom = AssertionError("refresh read a brief: every archived brief would be parsed on each scan")
        with unittest.mock.patch.object(c, "load_briefs", side_effect=boom), \
                unittest.mock.patch.object(c, "find_brief", side_effect=boom), \
                unittest.mock.patch.object(c, "_read_brief", side_effect=boom):
            v = targets.refresh(self.p, self.now, force=True)["values"]
        self.assertIn("accept_to_merge", v)
        # single flight: a scan another process holds is not run again; the caller gets the file as it is, quickly
        self.write_json(self.pstate("targets.json"), {"ts": self.now - 2 * targets.CACHE_S, "values": {"rework_rounds": 0.5}})
        held = open(os.path.join(self.p.dir, targets.SCAN_LOCK), "a")
        fcntl.flock(held, fcntl.LOCK_EX)
        try:
            t0 = time.perf_counter()
            with unittest.mock.patch.object(targets, "_derive", side_effect=boom):
                out = targets.refresh(self.p, self.now, force=True)
            self.assertLess(time.perf_counter() - t0, 0.05, "a held scan returns at once")
        finally:
            held.close()
        self.assertEqual(out["values"], {"rework_rounds": 0.5}, "the held scan's file is the answer")

    def test_regression_files_a_discovered_capture_with_its_numbers(self):
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=1.0)
        self.write_state("cpu.json", {"samples": {}})
        hit = selfcheck.targets_regressed(self.p, [], self.now)
        self.assertIsInstance(hit, selfcheck.Hit, hit)
        self.assertEqual(hit.action[-4:-1], ["capture", "--source", "discovered"], hit.action)
        title = hit.action[-1]
        self.assertTrue(title.startswith("Outcome target regressed: sampo_vs_bare"), title)
        self.assertIn("1", title)
        self.assertTrue(hit.lead, "a regressed target sorts first in sampo next")
        self.assertIn("Outcome target regressed: sampo_vs_bare", hit)

    def test_rework_rounds_title_carries_its_note(self):
        """T-6286: the filed capture's title carries the breakdown (as turn_waste's and allin_per_lane's do), so the FIX
        it files can aim at the lane and the kind of round, not just the bare number."""
        t = targets.title({"name": "rework_rounds", "actual": 4.1, "unit": "review rounds per landed lane, 14 days",
                           "target": 1.5, "note": "worst T-9 with 7"})
        self.assertTrue(t.startswith(targets.PREFIX), t)
        self.assertIn("worst T-9 with 7", t)

    def test_regression_rework_rounds_files_a_capture_with_its_breakdown(self):
        """T-6286: with only rework_rounds regressed, the capture it files names the split and the worst lane."""
        note = "1 of 1 landed lanes were reviewed: 1 prep + 2 delta asks; worst T-9001 with 3"
        self.values(accept_to_merge=12.0, rework_rounds=3.0, tokens_per_change=1_000_000, sampo_vs_bare=0.4,
                    notes={"rework_rounds": note})
        self.write_state("cpu.json", {"samples": {}})
        hit = selfcheck.targets_regressed(self.p, [], self.now)
        self.assertIsInstance(hit, selfcheck.Hit, hit)
        self.assertEqual(hit.action[-4:-1], ["capture", "--source", "discovered"], hit.action)
        title = hit.action[-1]
        self.assertTrue(title.startswith("Outcome target regressed: rework_rounds 3"), title)
        self.assertIn("1 prep + 2 delta asks", title)
        self.assertIn("worst T-9001 with 3", title)
        self.assertTrue(hit.lead, "a regressed firm target sorts first in sampo next")

    def test_escalate_open(self):
        """T-9063: a target that regresses again while its capture is still open escalates that capture (the new reading
        logged, urgent, and at the second refire the queue front) instead of filing another. A target with no open
        capture still files one; a closed capture is no open one."""
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=1.0)
        self.write_state("cpu.json", {"samples": {}})
        first = selfcheck.targets_regressed(self.p, [], self.now)
        self.assertEqual(first.action[-4:-1], ["capture", "--source", "discovered"], first.action)
        filed = types.SimpleNamespace(id="T-9001", title=first.action[-1], status="captured", priority="normal", meta={})
        second_at = self.now + DAY + 60
        self.values(at=second_at, accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=1.0)
        second = selfcheck.targets_regressed(self.p, [filed], second_at)
        self.assertEqual(second.action[-4:-1], ["task", "escalate", "T-9001"], second.action)
        self.assertTrue(second.lead, "the escalated capture leads sampo next")
        self.assertEqual(second.target, "sampo_vs_bare", "its day's claim is the target's, as a filing's is")
        spawned = []
        selfcheck.act(self.p, [filed], second_at, checks=(selfcheck.targets_regressed,),
                      spawn=lambda p, argv: spawned.append(argv) or 4242, tell=lambda p, text: None)
        self.assertEqual([a[-4:-1] for a in spawned], [["task", "escalate", "T-9001"]], "one escalation, no second capture")
        closed = types.SimpleNamespace(id="T-9001", title=filed.title, status="done", priority="normal", meta={})
        third_at = second_at + DAY + 60
        self.values(at=third_at, accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=1.0)
        third = selfcheck.targets_regressed(self.p, [closed], third_at)
        self.assertEqual(third.action[-4:-1], ["capture", "--source", "discovered"],
                         "a closed capture is not open: the next regression files one")

    def test_a_capture_closed_into_another_open_task_leaves_that_task_as_the_record(self):  # T-6366, T-6375
        import types as _types
        from sampo import targets as _t
        host = _types.SimpleNamespace(id="T-9027", title="Feature: cut avoidable steers", status="planned", meta={})
        batch = _types.SimpleNamespace(id="T-6824", title="Batch: outcome targets", status="planned", meta={})
        same = _types.SimpleNamespace(id="T-6366", title=f"{_t.PREFIX}sampo_vs_bare x", status="done", meta={"same_as": "T-9027"})
        batched = _types.SimpleNamespace(id="T-6375", title=f"{_t.PREFIX}cpu x", status="done", meta={"batched_in": "T-6824"})
        briefs = [host, batch, same, batched]
        self.assertEqual(_t.open_capture(briefs, "sampo_vs_bare").id, "T-9027")
        self.assertEqual(_t.open_capture(briefs, "cpu").id, "T-6824")
        done_host = _types.SimpleNamespace(id="T-9027", title="Feature: cut avoidable steers", status="done", meta={})
        self.assertIsNone(_t.open_capture([done_host, same], "sampo_vs_bare"), "a closed host is no record: the next one files")
        self.assertIsNone(_t.open_capture([same], "sampo_vs_bare"), "nothing open to follow: the next regression files")

    def test_escalate_open_verb_logs_the_reading_raises_urgent_and_counts_refires(self):
        """T-9063 review: named escalate_open so the criterion's -k escalate_open slice runs the real verb too."""
        self.fm("capture", "--source", "discovered", "Outcome target regressed: sampo_vs_bare 1 ratio vs target 0.5")
        b = next(x for x in c.load_briefs(self.p) if x.title.startswith("Outcome target regressed: sampo_vs_bare"))
        self.assertEqual(targets.open_capture(c.load_briefs(self.p), "sampo_vs_bare").id, b.id)
        self.assertIsNone(targets.open_capture(c.load_briefs(self.p), "rework_rounds"), "no open capture for another target")
        self.fm("task", "escalate", b.id, "Outcome target regressed: sampo_vs_bare 1.2 ratio vs target 0.5")
        self.fm("task", "escalate", b.id, "Outcome target regressed: sampo_vs_bare 1.3 ratio vs target 0.5")
        b = c.find_brief(self.p, b.id)
        self.assertEqual(b.priority, "urgent")
        self.assertEqual(int(b.meta.get("refires") or 0), 2)
        self.assertIn("1.2 ratio", b.section("Log"), "each refire's reading is logged on the open capture")
        self.assertIn("1.3 ratio", b.section("Log"))

    def test_escalate_refuses_a_task_that_is_no_target_capture(self):
        """T-9063 review: the verb escalates an outcome target's capture only; any other open task is refused untouched."""
        self.fm("capture", "--source", "discovered", "Ordinary capture, not an outcome target")
        b = next(x for x in c.load_briefs(self.p) if x.title.startswith("Ordinary capture"))
        r = self.fm("task", "escalate", b.id, "a reading that is no target's", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        b = c.find_brief(self.p, b.id)
        self.assertEqual(b.priority, "normal")
        self.assertEqual(int(b.meta.get("refires") or 0), 0)
        self.assertNotIn("a reading that is no target's", b.section("Log"))

    def test_escalated_at_the_second_refire_the_queue_front(self):
        def brief(i, **meta):
            b = c.Brief.new(i, f"task {i}", "FIX", "S", now="2026-01-01T00:00:00Z")
            b.meta["status"] = "planned"
            b.meta["priority"] = meta.pop("priority", "normal")
            b.meta.update(meta)
            return b
        briefs = [brief("T-0001", priority="urgent", asked="verbatim"), brief("T-0002", priority="urgent", refires=1),
                  brief("T-0003", priority="urgent", refires=2), brief("T-0004", asked="verbatim")]
        self.assertEqual([b.id for b in c.order_queue(briefs)[0]], ["T-0003", "T-0001", "T-0002", "T-0004"],
                         "a task refired twice leads the queue; one refire is still in urgent's order")

    def test_regression_files_one_capture_per_target_per_day_even_when_the_capture_folds(self):
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=1.0)
        self.write_state("cpu.json", {"samples": {}})
        spawned = []
        out = selfcheck.act(self.p, [], self.now, checks=(selfcheck.targets_regressed,),
                            spawn=lambda p, argv: spawned.append(argv) or 4242, tell=lambda p, text: None)
        self.assertEqual([(k, what) for k, what, _ in out], [("targets_regressed", "act")], out)
        self.assertEqual(len(spawned), 1)
        with open(self.pstate("targets-filed.json")) as f:
            self.assertIn("sampo_vs_bare", json.load(f), "the filing is recorded per target, in the project's folder")
        # the record is not the brief: whatever the capture became (folded into another, held, refused) the day's one
        # capture is not filed again; a later scan with the same numbers files again only after a day
        self.values(at=self.now + 3600, accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=1.0)
        self.assertIsNone(selfcheck.targets_regressed(self.p, [], self.now + 3600), "filed an hour ago: quiet")
        self.values(at=self.now + DAY + 60, accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=1.0)
        self.assertIsNotNone(selfcheck.targets_regressed(self.p, [], self.now + DAY + 60), "filed yesterday: file again")

    def test_regression_usage_run_out_acts_not_only_tells(self):
        self.write_state("burn.json", {"ts": self.now, "found": [["weekly usage is on pace to run out 93 h before its reset", "x"]]})
        hit = selfcheck.usage_burn(self.p, [], self.now)
        self.assertTrue(hit.tell and hit.lead, hit)
        self.assertEqual(hit.action[-4:-1], ["capture", "--source", "discovered"], hit.action)
        self.assertIn("usage_run_out", hit.action[-1])
        selfcheck.act(self.p, [], self.now, checks=(selfcheck.usage_burn,), spawn=lambda p, argv: 4242, tell=lambda p, t: None)
        again = selfcheck.usage_burn(self.p, [], self.now + 60)
        self.assertTrue(again.tell and again.action is None, "still told, not filed twice in a day")
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=0.4)
        self.write_state("cpu.json", {"samples": {}})
        self.assertIsNone(selfcheck.targets_regressed(self.p, [], self.now),
                          "usage run-out is filed by usage_burn alone: no second capture from the targets check")

    def test_regression_provisional_targets_only_tell(self):
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=6_000_000, sampo_vs_bare=0.4)
        self.write_state("cpu.json", {"samples": {}})
        hit = selfcheck.targets_regressed(self.p, [], self.now)
        self.assertIsNotNone(hit, "the provisional miss is said")
        self.assertIsNone(hit.action, "a provisional target does not file")
        self.assertFalse(hit.lead, "nor lead next")
        self.assertTrue(hit.tell)
        self.assertIn("tokens_per_change", hit)
        self.assertIn("(provisional)", hit)
        self.assertTrue(self.row("tokens_per_change")["provisional"])
        # a firm target past its target still files, and the provisional one does not take its place
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=6_000_000, sampo_vs_bare=1.0)
        firm = selfcheck.targets_regressed(self.p, [], self.now)
        self.assertEqual(firm.action[-4:-1], ["capture", "--source", "discovered"], firm.action)
        self.assertTrue(firm.lead)
        self.assertIn("sampo_vs_bare", firm.action[-1])
        self.assertNotIn("(provisional)", firm.action[-1])

    def test_turn_waste_three_turns_of_one_class_in_a_day_files_one_fix_per_class_per_day(self):
        for _ in range(2):
            c.log_turn_waste(self.p, "refused_command", "check", "a verb is missing")
        self.assertIsNone(selfcheck.turn_waste_fix(self.p, [], self.now), "two lost turns are under the bar of three")
        c.log_turn_waste(self.p, "refused_command", "check", "a verb is missing")
        hit = selfcheck.turn_waste_fix(self.p, [], self.now)
        self.assertIsInstance(hit, selfcheck.Hit, hit)
        self.assertEqual(hit.action[-6:-1], ["capture", "--source", "discovered", "--type", "FIX"], hit.action)
        self.assertTrue(hit.action[-1].startswith("Turns lost to refused_command behind check: 3"), hit.action[-1])
        self.assertNotIn("a verb is missing", hit.action[-1], "the gap stays out of the title: it is the failing call's error text")
        self.assertTrue(hit.lead, "a FIX for lost turns sorts first in sampo next")
        self.assertEqual(hit.target, "turn_waste:refused_command:")
        spawned = []
        out = selfcheck.act(self.p, [], self.now, checks=(selfcheck.turn_waste_fix,),
                            spawn=lambda p, argv: spawned.append(argv) or 4242, tell=lambda p, text: None)
        self.assertEqual([(k, what) for k, what, _ in out], [("turn_waste_fix", "act")], out)
        self.assertEqual(len(spawned), 1)
        self.assertIsNone(selfcheck.turn_waste_fix(self.p, [], self.now + 60),
                          "the class filed today: no second FIX for it")
        # another class that reaches three the same day files its own FIX; the first class stays spent
        for _ in range(3):
            c.log_turn_waste(self.p, "guard_refusal", "edit", "a guard rule is too wide")
        second = selfcheck.turn_waste_fix(self.p, [], self.now + 60)
        self.assertEqual(second.target, "turn_waste:guard_refusal:", second)
        self.assertIn("guard_refusal", second.action[-1])
        with open(self.pstate("targets-filed.json")) as f:
            self.assertIn("turn_waste:refused_command:", json.load(f))

    def test_turn_waste_three_turns_of_one_cause_across_verbs_files_one_fix(self):
        # T-5731 review: the class is the cause; three refusals of three verbs are three lost turns of one cause
        for verb in ("check", "edit", "lease"):
            c.log_turn_waste(self.p, "refused_command", verb, "a verb is missing")
        hit = selfcheck.turn_waste_fix(self.p, [], self.now)
        self.assertIsInstance(hit, selfcheck.Hit, "three lost turns of one cause, spread over verbs, reach the bar")
        self.assertTrue(hit.action[-1].startswith("Turns lost to refused_command behind "), hit.action[-1])
        self.assertIn(": 3 in a day", hit.action[-1])
        self.assertEqual(hit.target, "turn_waste:refused_command:")
        # the filing is claimed where the action runs (act's _may_file, T-5709), not by the read-only check
        selfcheck.act(self.p, [], self.now, checks=(selfcheck.turn_waste_fix,), spawn=lambda p, argv: 4242,
                      tell=lambda p, t: None)
        self.assertIsNone(selfcheck.turn_waste_fix(self.p, [], self.now + 60),
                          "one FIX per cause per day, not one per verb")

    def test_turn_waste_filer_and_target_rank_causes_before_selecting_a_label(self):
        # A single frequent verb used to outrank a larger problem spread across tools.
        for _ in range(5):
            c.log_turn_waste(self.p, "refused_command", "check")
        for what in ("Bash", "Bash", "Bash", "task", "task", "Edit"):
            c.log_turn_waste(self.p, "guard_refusal", what, "private detail")
        total, note = targets.turn_waste(self.p, self.now, None, None)
        self.assertEqual(total, 6)
        hit = selfcheck.turn_waste_fix(self.p, [], self.now)
        self.assertEqual(hit.target, "turn_waste:guard_refusal:")
        self.assertIn("guard_refusal", note)
        self.assertNotIn("private detail", hit.action[-1])
        self.assertTrue(targets.claim_filing(self.p, hit.target, self.now))
        self.assertEqual(selfcheck.turn_waste_fix(self.p, [], self.now).target, "turn_waste:refused_command:")

    def test_workflow_stage_failures_count_toward_a_fix_but_usage_holds_do_not(self):
        # T-10423: the same tool can be held for budget or refused for a failed stage check.
        for gap in ("workflow", "usage_hold", "workflow"):
            c.log_turn_waste(self.p, "guard_refusal", "Workflow", gap)
        self.assertEqual(targets.turn_waste(self.p, self.now, None, None)[0], 2)
        self.assertIsNone(selfcheck.turn_waste_fix(self.p, [], self.now))
        c.log_turn_waste(self.p, "guard_refusal", "Workflow", "workflow")
        total, note = targets.turn_waste(self.p, self.now, None, None)
        self.assertEqual(total, 3)
        self.assertIn("Workflow", note)
        self.assertEqual(selfcheck.turn_waste_fix(self.p, [], self.now).action[-1], note)

    def test_turn_waste_guard_report_counts_events_across_tools_and_verbs(self):
        # T-14673. Each row represents one blocked call. Holds and usage errors stay excluded.
        counts = {"Bash": 90, "check": 17, "task": 14, "Edit": 12, "Read": 4, "Write": 4, "lease": 3,
                  "Agent": 2, "lane": 2, "Glob": 2, "bench": 2, "ask": 2, "find": 1, "edit": 1, "Grep": 1, "run": 1}
        events = [{"data": {"cause": "guard_refusal", "what": label, "gap": "core"}}
                  for label, n in counts.items() for _ in range(n)]
        events += [{"data": {"cause": "guard_refusal", "what": "Workflow", "gap": "usage_hold"}}] * 56
        events.append({"data": {"cause": "usage_error", "what": "check"}})
        with unittest.mock.patch.object(c, "ledger_events", return_value=events):
            total, note = targets.turn_waste(self.p, self.now, None, None)
            hit = selfcheck.turn_waste_fix(self.p, [], self.now)
        self.assertEqual(total, 158)
        for text in (note, hit.action[-1]):
            self.assertIn("16 labels", text)
            self.assertIn("Bash 90 of 158", text)
            self.assertNotIn("sampo verbs", text)
        self.assertIn("158 events", hit.action[-1])
        self.assertNotIn("Turns lost", hit.action[-1])

        # The dashboard reads the cached number and its metadata separately from the filing.
        # Reporting this same value as 158 distinct turns would misstate the cost.
        with unittest.mock.patch.object(c, "ledger_events", return_value=events):
            targets.refresh_heavy(self.p, self.now, keys=["turn_waste"], force=True)
        row = self.row("turn_waste")
        self.assertEqual((row["actual"], row["status"]), (158, "regressed"))
        self.assertEqual(row["note"], note)
        for field in ("label", "unit"):
            self.assertIn("event", row[field].lower(), field)
        self.assertRegex(row["unit"], r"24 hours|day")
        self.assertRegex(row["why"].lower(), r"turn.*(?:several|multiple|more than one) events")

    def waste_capture(self, title, tid="T-14374"):
        b = c.Brief.new(tid, title, "FIX", "M", source="discovered", status="captured")
        b.meta["asked"] = "derived"
        return b

    def test_a_repeated_reading_keeps_one_untouched_capture_and_the_new_total_visible(self):
        for label in ("Bash", "Bash", "Bash", "Edit"):
            c.log_turn_waste(self.p, "guard_refusal", label, "core")
        current = selfcheck.turn_waste_fix(self.p, [], self.now).action[-1]
        for prior in ("Turns lost to guard_refusal behind 39 sampo verbs, most Bash: 2128 in a day", current):
            b = self.waste_capture(prior)
            before = b.render()
            hit = selfcheck.turn_waste_fix(self.p, [b], self.now)
            self.assertIsNone(hit.action)
            self.assertTrue(hit.lead)
            self.assertIn(b.id, hit)
            self.assertIn(current, hit)
            self.assertEqual(b.render(), before)
            self.assertEqual(selfcheck.act(self.p, [b], self.now, checks=(selfcheck.turn_waste_fix,),
                                           spawn=lambda *_: self.fail("duplicate launch"),
                                           tell=lambda *_: self.fail("unexpected notification")), [])
        for _ in range(3):
            c.log_turn_waste(self.p, "refused_command", "task")
        hit = selfcheck.turn_waste_fix(self.p, [b], self.now)
        self.assertEqual(hit.target, "turn_waste:refused_command:")
        self.assertEqual(hit.action[1], "capture")
        self.assertIn(b.id, hit)

    def test_a_repeated_problem_reuses_the_original_listing_across_causes(self):
        for _ in range(3):
            c.log_turn_waste(self.p, "guard_refusal", "Bash")
            c.log_turn_waste(self.p, "refused_command", "task")
        first = self.waste_capture("Turns lost to refused_command behind task: 3 in a day")
        second = self.waste_capture("Turns lost to guard_refusal behind Bash: 4 in a day", "T-14552")
        hit = selfcheck.turn_waste_fix(self.p, iter([first, second]), self.now)
        self.assertIsNone(hit.action)
        self.assertIn(second.id, hit)

    def test_a_new_problem_or_an_assigned_or_rewritten_brief_never_suppresses_a_discovery(self):
        for _ in range(3):
            c.log_turn_waste(self.p, "guard_refusal", "Bash", "core")
        text = "Turns lost to guard_refusal behind Bash: 4 in a day"
        rows = [self.waste_capture(text.replace("Bash", "Edit")),
                self.waste_capture(text.replace("guard_refusal", "retried_command"))]
        for field, value in (("status", "done"), ("source", "user"), ("asked", "user"), ("owner", "someone"),
                             ("lane_branch", "branch")):
            b = self.waste_capture(text)
            b.meta[field] = value
            rows.append(b)
        rows.append(self.waste_capture(text))
        rows[-1].set_section("Raw request", "a different goal")
        for b in rows:
            hit = selfcheck.turn_waste_fix(self.p, [b], self.now)
            self.assertEqual(hit.action[1], "capture")
        # T-8831: escalated, planned, scoped or batched, it is still this cause's open record
        kept = []
        for field, value in (("priority", "urgent"), ("updated", "later"), ("batched_in", "T-1000"),
                             ("scope", ["code.py"]), ("depends_on", ["T-1001"])):
            kept.append(self.waste_capture(text))
            kept[-1].meta[field] = value
        for section in ("Acceptance criteria", "Interpretation", "Log"):
            kept.append(self.waste_capture(text))
            kept[-1].set_section(section, "a plan for it")
        for b in kept:
            self.assertIsNone(selfcheck.turn_waste_fix(self.p, [b], self.now).action)

    def test_turn_waste_the_outcome_target_does_not_file_a_second_capture(self):
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=0.4, turn_waste=3)
        self.write_state("cpu.json", {"samples": {}})
        self.assertIsNone(selfcheck.targets_regressed(self.p, [], self.now),
                          "turn_waste is filed per class by turn_waste_fix: the generic target check stays quiet on it")

    def test_derive_reuses_the_cpu_reading_for_an_hour_instead_of_walking_the_run_records_again(self):
        import json
        from unittest import mock
        from sampo import measure
        calls = []

        def fake(p, days, now=None, turns=True):
            calls.append(now)
            return {"lanes": 2, "core_min_per_lane": 5.0, "largest": None, "total_source": None, "trend": None,
                    "window_days": 7, "days": []}
        with mock.patch.object(measure, "cpu_per_lane", side_effect=fake):
            v1 = targets._derive(self.p, self.now)
            with open(os.path.join(self.p.dir, "targets.json"), "w", encoding="utf-8") as f:
                json.dump({"ts": self.now, "values": v1}, f)
            v2 = targets._derive(self.p, self.now + 600)  # 10 min later: inside CPU_PERIOD_S, no second walk
            v3 = targets._derive(self.p, self.now + targets.CPU_PERIOD_S + 1)  # an hour on: walked again
        self.assertEqual(len(calls), 2)
        self.assertEqual(v2["cpu_per_lane"], 5.0)
        self.assertEqual(v2["cpu_at"], self.now)
        self.assertEqual(v3["cpu_per_lane"], 5.0)

    def test_regression_cpu_per_lane_leads_with_its_largest_share(self):
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=6_000_000, sampo_vs_bare=0.4,
                    cpu_per_lane=200.0, cpu_largest=["gates", 20.0], notes={"cpu_per_lane": "largest share: gates 20%"})
        self.write_state("cpu.json", {"samples": {}})
        hit = selfcheck.targets_regressed(self.p, [], self.now)
        self.assertTrue(hit.lead, "the CPU target is the next fix's pick: it leads, though provisional")
        self.assertIsNotNone(hit.action, "a led CPU miss files its fix once: a lead with no action is not a pick")
        self.assertIn("discovered", hit.action)
        self.assertIn("cpu_per_lane", hit)
        self.assertIn("largest share: gates 20%", hit)

    def test_regression_cpu_lead_is_filed_by_act_not_refused_by_its_own_claim(self):
        """T-9063: the CPU lead's filing is recorded once, by act; the check used to claim the day first, so act refused it."""
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=6_000_000, sampo_vs_bare=0.4,
                    cpu_per_lane=200.0, cpu_largest=["gates", 20.0], notes={"cpu_per_lane": "largest share: gates 20%"})
        self.write_state("cpu.json", {"samples": {}})
        spawned = []
        out = selfcheck.act(self.p, [], self.now, checks=(selfcheck.targets_regressed,),
                            spawn=lambda p, argv: spawned.append(argv) or 4242, tell=lambda p, text: None)
        self.assertEqual([k for k, what, _ in out if what == "act"], ["targets_regressed"], out)
        self.assertEqual(spawned[0][-4:-1], ["capture", "--source", "discovered"], spawned)
        again = selfcheck.targets_regressed(self.p, [], self.now)
        self.assertFalse(again is not None and again.lead, "filed today: the CPU pick does not lead again")

    def test_regression_leads_the_next_line(self):
        def plain(p, briefs, now):
            return selfcheck.Hit("an ordinary line")

        def lead(p, briefs, now):
            return selfcheck.Hit("Outcome target regressed: cpu 20%", lead=True)

        with unittest.mock.patch.object(selfcheck, "CHECKS", (plain, lead)), \
                unittest.mock.patch.object(selfcheck, "LIVE", ()):
            lines = selfcheck.lines(self.p, [])
        self.assertEqual(lines[0], "Outcome target regressed: cpu 20%", lines)

    def test_regression_leads_the_next_action_before_its_action_text(self):
        with unittest.mock.patch.object(selfcheck, "split", return_value=(["Outcome target regressed: cpu 20%"], ["an ordinary line"])):
            _, _, action = c.next_for(self.p, [], checks=True)
        self.assertIn("Outcome target regressed: cpu 20% — ", action, action)
        self.assertLess(action.index("Outcome target regressed"), action.index("self-check: an ordinary line"), action)

    def test_readers_are_one_bounded_read_under_50_ms_and_touch_no_ledger(self):
        big = [[f"weekly usage is on pace to run out {n} h before its reset", "x"] for n in range(2000)]
        self.write_state("burn.json", {"ts": self.now, "found": big})
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=1_000_000, sampo_vs_bare=0.4)
        self.write_state("cpu.json", {"samples": {f"s{i}.scope": [[self.now - 1800 + k * 60, k * 1_000_000] for k in range(30)]
                                                   for i in range(200)}})
        with unittest.mock.patch.object(c, "ledger_events", side_effect=AssertionError("a reader read the ledger")), \
                unittest.mock.patch.object(subprocess, "run", side_effect=AssertionError("a reader ran a process")):
            for name, reader in targets.READERS.items():
                worst = 0.0
                for _ in range(3):
                    t0 = time.perf_counter()
                    reader(self.p, self.now)
                    worst = max(worst, time.perf_counter() - t0)
                self.assertLess(worst, 0.05, f"{name} took {worst * 1000:.1f} ms")

    def test_sampo_targets_prints_each_target_with_actual_target_and_status(self):
        self.values(accept_to_merge=12.0, rework_rounds=0.5, tokens_per_change=6_000_000, sampo_vs_bare=1.0)
        self.write_state("burn.json", {"ts": self.now, "found": []})
        self.write_state("cpu.json", {"samples": {}})
        out = self.fm("targets").stdout
        for label in ("usage run-out", "accept-to-merge", "rework", "tokens per landed change", "Sampo", "CPU"):
            self.assertIn(label, out, out)
        self.assertIn("regressed", out)
        self.assertIn("(provisional)", out, "the provisional target says so")
        rows = json.loads(self.fm("targets", "--json").stdout)
        self.assertEqual([r["name"] for r in rows], KEYS)
        self.assertEqual(next(r for r in rows if r["name"] == "sampo_vs_bare")["status"], "regressed")
        self.assertTrue(next(r for r in rows if r["name"] == "tokens_per_change")["provisional"])

    def test_sampo_targets_falls_back_to_the_cache_when_the_refresh_fails(self):
        self.write_json(self.pstate("targets.json"), {"ts": self.now - 2 * targets.CACHE_S,
                                                       "values": {"sampo_vs_bare": 1.0}})
        with unittest.mock.patch.object(cli, "resolve", return_value=self.p), \
                unittest.mock.patch.object(targets, "refresh", side_effect=RuntimeError("the scan broke")), \
                unittest.mock.patch.object(cli, "out") as out:
            targets.cmd_targets(types.SimpleNamespace(json=True))
        rows = out.call_args[0][1]
        self.assertEqual(next(r for r in rows if r["name"] == "sampo_vs_bare")["actual"], 1.0,
                         "the cache's value is what the verb prints")


class Steered(ForemanTestCase):
    """T-5973: a target for each thing the user had to steer on (push lag, lead context per turn, compactions, Sampo's disk
    footprint, steers) and tokens per change from the per-lane cost reader. Their readers scan transcripts, git and the disk,
    so refresh_heavy runs them (detached, each at its own pace) and writes targets-heavy.json; the readers only read it."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time() // DAY * DAY + 12 * 3600  # noon UTC: a day's compactions never straddle midnight mid-test
        self.cfg = os.path.join(self.tmp, "cfg")  # no test reads the machine's transcripts
        patch = unittest.mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.cfg})
        patch.start()
        self.addCleanup(patch.stop)
        self.folder = cost.transcripts_dir(self.repo)
        os.makedirs(self.folder)

    def row(self, name, now=None):
        return next(r for r in targets.evaluate(self.p, self.now if now is None else now) if r["name"] == name)

    def heavy(self, *keys, now=None, force=True):
        return targets.refresh_heavy(self.p, self.now if now is None else now, keys=keys or None, force=force)

    def write_lines(self, path, rows):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows))
        os.utime(path, (self.now, self.now))  # noon is ahead of the clock all morning: a file older than its lines is skipped

    def ts(self, ago_s):
        return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(self.now - ago_s))

    # ----- push lag -----

    def git(self, *args, when=None):
        env = dict(os.environ, GIT_COMMITTER_DATE=c.iso(when), GIT_AUTHOR_DATE=c.iso(when)) if when else None
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True, env=env).stdout

    def commit(self, name, hours_ago):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(name)
        self.git("add", name)
        self.git("commit", "-qm", name, when=self.now - hours_ago * 3600)

    def origin(self):
        bare = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", bare], check=True)
        self.git("remote", "add", "origin", bare)
        self.git("push", "-q", "origin", "main")

    def test_push_lag_is_the_age_of_the_oldest_commit_origin_main_lacks(self):
        self.origin()
        self.heavy("push_lag")
        r = self.row("push_lag")
        self.assertEqual((r["status"], r["actual"]), ("ok", 0.0), "nothing unpushed is no lag")
        self.commit("a.txt", 30)  # the ship died here: a day and a half of commits never reached origin
        self.commit("b.txt", 3)
        self.heavy("push_lag")
        r = self.row("push_lag")
        self.assertEqual(r["status"], "regressed", r)
        self.assertAlmostEqual(r["actual"], 30.0, delta=0.1, msg="the OLDEST unpushed commit, not the newest")
        self.assertIn("2 commit", r["note"])
        self.git("push", "-q", "origin", "main")
        self.heavy("push_lag")
        self.assertEqual(self.row("push_lag")["actual"], 0.0)

    def test_push_lag_ignores_a_commit_whose_patch_origin_already_has(self):
        self.origin()
        self.commit("a.txt", 40)
        self.git("push", "-q", "origin", "main")
        self.git("commit", "-q", "--amend", "-m", "a again", when=self.now - 40 * 3600 + 5)  # same patch, a new hash: a rebase
        self.heavy("push_lag")
        self.assertEqual(self.row("push_lag")["actual"], 0.0, "git cherry knows the patch is on origin")

    def test_push_lag_with_no_origin_is_unmeasured_never_ok(self):
        self.heavy("push_lag")
        r = self.row("push_lag")
        self.assertEqual((r["status"], r["actual"]), ("unmeasured", None))
        self.assertIn("origin", r["note"])

    def test_a_push_lag_breach_in_a_fixture_repo_files_one_task(self):
        self.origin()
        self.commit("a.txt", 26)
        self.heavy("push_lag")
        spawned = []
        out = selfcheck.act(self.p, [], self.now, checks=(selfcheck.targets_regressed,),
                            spawn=lambda p, argv: spawned.append(argv) or 4242, tell=lambda p, text: None)
        self.assertEqual([(k, what) for k, what, _ in out], [("targets_regressed", "act")], out)
        self.assertEqual(len(spawned), 1, spawned)
        self.assertEqual(spawned[0][-4:-1], ["capture", "--source", "discovered"], spawned)
        self.assertTrue(spawned[0][-1].startswith("Outcome target regressed: push_lag 26"), spawned[0][-1])
        again = selfcheck.act(self.p, [], self.now + 600, checks=(selfcheck.targets_regressed,),
                              spawn=lambda p, argv: spawned.append(argv) or 4243, tell=lambda p, text: None)
        self.assertEqual(len(spawned), 1, "once a day per target: a second pass files nothing")
        self.assertEqual([what for _, what, _ in again], [])

    def test_T8260_a_push_lag_breach_files_nothing_once_origin_has_the_trunk(self):  # the condition stops, not only the meter
        self.origin()
        self.commit("a.txt", 26)
        self.heavy("push_lag")
        self.git("push", "-q", "origin", "main")
        self.heavy("push_lag")
        self.assertEqual(self.row("push_lag")["actual"], 0.0)
        spawned = []
        out = selfcheck.act(self.p, [], self.now, checks=(selfcheck.targets_regressed,),
                            spawn=lambda p, argv: spawned.append(argv) or 4242, tell=lambda p, text: None)
        self.assertEqual(spawned, [], out)
        self.assertEqual([what for _, what, _ in out], [], out)

    def test_push_lag_names_no_hash_and_no_path(self):
        self.origin()
        self.commit("a.txt", 5)
        self.heavy("push_lag")
        note = self.row("push_lag")["note"]
        self.assertNotIn(self.tmp, note)
        self.assertNotRegex(note, r"[0-9a-f]{7,}")

    # ----- lead context -----

    def lead_turns(self, reads, name="lead-1", sidechain=False, ago=3600):
        rows = [{"type": "assistant", "timestamp": self.ts(ago + i), "sessionId": name,
                 "message": {"id": f"{name}-{i}", "usage": {"input_tokens": 5, "cache_read_input_tokens": r,
                                                           "cache_creation_input_tokens": 0, "output_tokens": 9},
                             "content": []}} for i, r in enumerate(reads)]
        where = os.path.join(self.folder, name, "subagents", "agent-1.jsonl") if sidechain else os.path.join(self.folder, name + ".jsonl")
        self.write_lines(where, rows)

    def test_lead_context_is_the_median_cache_read_per_lead_turn(self):
        self.lead_turns([380_000, 400_000, 360_000, 420_000, 390_000])  # T-14634: past half the lead window, 375K
        self.lead_turns([900_000] * 9, name="agent-9", sidechain=True)  # a subagent's context is not the lead's
        self.heavy("lead_context")
        r = self.row("lead_context")
        self.assertEqual((r["status"], r["actual"]), ("regressed", 390_000.0), r)
        self.lead_turns([40_000, 60_000, 50_000, 70_000, 45_000])
        self.heavy("lead_context")
        self.assertEqual(self.row("lead_context")["status"], "ok")

    def test_lead_context_uses_final_turn_blocks_without_reducing_the_bill(self):
        rows = [{"type": "assistant", "timestamp": self.ts(60), "sessionId": "s",
                 "message": {"id": f"m{i}", "usage": {"cache_read_input_tokens": n}, "content": []}}
                for i in range(5) for n in (1000 + i, 10 + i)]
        self.write_lines(os.path.join(self.folder, "s.jsonl"), rows)
        run = targets._Run()
        with unittest.mock.patch.object(targets, "_walk", wraps=targets._walk) as walk:
            actual, _ = targets.lead_context(self.p, self.now, {}, run)
            billed = targets._pass(self.p, self.now, run)["replies"]
            self.assertEqual(actual, 12)
            self.assertEqual(sorted(u["cache_read_input_tokens"] for _, u, *_ in billed), list(range(1000, 1005)))
            self.assertEqual(walk.call_count, 1)

    def test_lead_context_and_turns_keep_the_newer_copy_even_in_the_first_file(self):
        def write(name, ts, n):
            rows = [{"type": "assistant", "timestamp": ts, "sessionId": "s",
                     "message": {"id": f"m{i}", "usage": {"cache_read_input_tokens": n + i}, "content": []}}
                    for i in range(5)]
            self.write_lines(os.path.join(self.folder, name + ".jsonl"), rows)
        # A stale export can sort last. Fractional timestamps also sort before the trailing Z.
        write("a-live", self.ts(60).replace(".000Z", ".125Z"), 10)
        write("z-old", self.ts(60).replace(".000Z", "Z"), 1000)
        run = targets._Run()
        actual, _ = targets.lead_context(self.p, self.now, {}, run)
        billed = targets._pass(self.p, self.now, run)["replies"]
        self.assertEqual(sorted(u["cache_read_input_tokens"] for _, u, *_ in billed), list(range(1000, 1005)))
        sample = cost._lead_turn_tokens([self.folder], self.ts(600), with_count=True)
        self.assertEqual((actual, sample), (12, (5, 12)))

    def test_lead_context_with_too_few_turns_is_unmeasured(self):
        self.lead_turns([180_000, 200_000])
        self.heavy("lead_context")
        r = self.row("lead_context")
        self.assertEqual((r["status"], r["actual"]), ("unmeasured", None))
        self.assertIn("2 lead turns", r["note"])

    # ----- compactions -----

    def summary(self, ago, session="s1"):
        text = "This session is being continued from a previous conversation that ran out of context. Summary: ..."
        return {"type": "user", "isCompactSummary": True, "uuid": f"{session}-sum-{ago}", "timestamp": self.ts(ago),
                "message": {"role": "user", "content": [{"type": "text", "text": text}]}}

    def chatter(self, ago, session="s1"):
        return {"type": "user", "uuid": f"{session}-u-{ago}", "timestamp": self.ts(ago),
                "message": {"role": "user", "content": "go on"}}

    def test_compactions_are_summaries_per_session_day(self):
        day = 86400
        # one session over two days with three compactions; a second session on one day with none: 3 / 3 session-days
        self.write_lines(os.path.join(self.folder, "s1.jsonl"),
                         [self.chatter(day + 100), self.summary(day + 50), self.summary(200), self.summary(100)])
        self.write_lines(os.path.join(self.folder, "s2.jsonl"), [self.chatter(300, "s2")])
        self.heavy("compactions")
        r = self.row("compactions")
        self.assertEqual((r["status"], r["actual"]), ("ok", 1.0), r)
        self.write_lines(os.path.join(self.folder, "s2.jsonl"), [self.chatter(300, "s2"), self.summary(10, "s2")])
        self.heavy("compactions")
        self.assertEqual(self.row("compactions")["actual"], 1.33, "four summaries over three session-days")
        self.assertEqual(self.row("compactions")["status"], "regressed")

    def test_compactions_count_each_summary_once_and_only_the_users_summary_entry(self):
        quoted = {"type": "user", "uuid": "q", "timestamp": self.ts(60),
                  "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content":
                              "This session is being continued from a previous conversation"}]}}
        self.write_lines(os.path.join(self.folder, "s1.jsonl"),
                         [self.chatter(500), self.summary(100), self.summary(100), quoted])  # the same uuid twice, and a quote
        self.heavy("compactions")
        self.assertEqual(self.row("compactions")["actual"], 1.0)

    def test_compactions_with_no_session_in_the_window_is_unmeasured(self):
        self.heavy("compactions")
        self.assertEqual(self.row("compactions")["status"], "unmeasured")
        self.write_lines(os.path.join(self.folder, "old.jsonl"), [self.chatter(30 * 86400)])
        self.heavy("compactions")
        self.assertEqual(self.row("compactions")["status"], "unmeasured", "a month-old session is not this week's")

    # ----- steers -----

    def book(self, rows):
        with open(os.path.join(self.p.dir, "steers.jsonl"), "w") as f:
            for i, (ago, avoidable) in enumerate(rows):
                f.write(json.dumps({"session": "s", "uuid": f"u{i}", "at": c.iso(self.now - ago), "text": f"msg {i}",
                                    "kind": "steer", "avoidable": avoidable, "root": "r" if avoidable else "none",
                                    "missed_thought": "", "why": ""}) + "\n")

    def test_steers_are_the_avoidable_messages_per_day_over_a_week(self):
        h = 3600
        self.book([(h, True), (2 * h, True), (3 * h, True), (30 * h, True), (50 * h, False), (9 * 86400, True)])
        self.heavy("steers")
        r = self.row("steers")
        self.assertEqual(r["actual"], 0.57, "four avoidable in the week (the ninth day is out) over seven days")
        self.assertEqual(r["status"], "ok")
        self.book([(h * i, True) for i in range(1, 15)])
        self.heavy("steers")
        self.assertEqual((self.row("steers")["status"], self.row("steers")["actual"]), ("regressed", 14.0),
                         "fourteen in the one day the meter covers: a day is the shortest span, not seven of them")

    def test_steers_divide_by_the_days_the_meter_has_read_not_by_a_week(self):
        h = 3600
        self.book([(h, True), (2 * h, True), (30 * h, True), (47 * h, True), (40 * h, False)])  # the meter began two days ago
        self.heavy("steers")
        r = self.row("steers")
        self.assertEqual(r["actual"], 2.04, "four avoidable over the 47 hours its rows cover, not over seven days (0.57)")
        self.assertEqual(r["status"], "regressed")
        self.assertIn("2 days", r["note"])

    def test_steers_are_unmeasured_when_the_meters_record_has_stopped(self):
        h = 3600
        self.book([(30 * h, True), (50 * h, True), (4 * 86400, True)])  # the newest message is a day and a quarter old
        self.heavy("steers")
        r = self.row("steers")
        self.assertEqual((r["status"], r["actual"]), ("unmeasured", None), "a rate over a gap is no rate")
        self.assertIn("stopped", r["note"])

    def test_steers_leave_out_machine_text_and_say_nothing_of_the_words(self):
        with open(os.path.join(self.p.dir, "steers.jsonl"), "w") as f:
            for i, text in enumerate(("<task-notification>x</task-notification>", "fix the push, sk-secret-123")):
                f.write(json.dumps({"session": "s", "uuid": f"u{i}", "at": c.iso(self.now - 60), "text": text,
                                    "kind": "steer", "avoidable": True, "root": "r", "missed_thought": "", "why": ""}) + "\n")
        self.heavy("steers")
        r = self.row("steers")
        self.assertEqual(r["actual"], 1.0, "one message counts, the notification is the program's")
        self.assertNotIn("push", r["note"])
        self.assertNotIn("sk-secret", r["note"])

    def test_steers_with_nothing_read_is_unmeasured(self):
        self.heavy("steers")
        self.assertEqual(self.row("steers")["status"], "unmeasured")

    # ----- disk growth -----

    def footprint(self, nbytes, unsized=()):
        return {"total_bytes": nbytes, "unsized": list(unsized)}

    def test_disk_growth_is_the_change_in_sampos_footprint_per_day(self):
        from sampo import tidy
        day = 86400
        with unittest.mock.patch.object(tidy, "footprint", return_value=self.footprint(10_000_000_000)):
            self.heavy("disk_growth", now=self.now - 2 * day)
        r = self.row("disk_growth")
        self.assertEqual((r["status"], r["actual"]), ("unmeasured", None), "one sample is no growth")
        with unittest.mock.patch.object(tidy, "footprint", return_value=self.footprint(10_500_000_000)):
            self.heavy("disk_growth", now=self.now)
        r = self.row("disk_growth")
        self.assertEqual((r["status"], r["actual"]), ("regressed", 250.0), "500 MB in two days; the target is no growth")
        self.assertTrue(r["provisional"])
        with unittest.mock.patch.object(tidy, "footprint", return_value=self.footprint(9_000_000_000)):
            self.heavy("disk_growth", now=self.now + day)
        self.assertEqual(self.row("disk_growth", now=self.now + day)["status"], "ok", "a shrinking footprint is ok")

    def test_disk_growth_does_not_sample_a_footprint_the_clock_cut_short(self):
        from sampo import tidy
        day = 86400
        with unittest.mock.patch.object(tidy, "footprint", return_value=self.footprint(1_000_000_000)):
            self.heavy("disk_growth", now=self.now - day)
        with unittest.mock.patch.object(tidy, "footprint", return_value=self.footprint(5_000, ["cargo_lanes: not looked at"])):
            self.heavy("disk_growth", now=self.now)  # a lower bound: not a sample
        r = self.row("disk_growth")
        self.assertEqual(r["status"], "unmeasured", r)
        self.assertIn("not fully sized", r["note"])

    # ----- tokens per change -----

    def lanes(self, per_lane_tokens):
        return {"days": 14, "landed": len(per_lane_tokens) + 1, "git": {"source": "git"},
                "lanes": {f"T-{i}": {"builder": {"input": t, "cache_read": 0, "cache_write": 0, "output": 0},
                                     "lead": {"input": t, "cache_read": 0, "cache_write": 0, "output": 0}}
                          for i, t in enumerate(per_lane_tokens, 1)}, "median": {}, "unattributed": {}}

    def test_tokens_per_change_is_measured_from_the_per_lane_reader(self):
        with unittest.mock.patch.object(cost, "per_lane", return_value=self.lanes([1_000_000, 2_000_000])) as pl:
            self.heavy("tokens_per_change")
        self.assertEqual(pl.call_args[0][1], 14)
        r = self.row("tokens_per_change")
        self.assertEqual((r["status"], r["actual"]), ("ok", 3_000_000.0), "each lane's lead and builder, input-equivalent, averaged")
        self.assertIn("1 of 3", r["note"], "a landed change with no transcript tokens is left out, and said")
        with unittest.mock.patch.object(cost, "per_lane", return_value=self.lanes([5_000_000, 6_000_000])):
            self.heavy("tokens_per_change")
        self.assertEqual(self.row("tokens_per_change")["status"], "regressed")

    def test_tokens_per_change_beats_the_no_cost_cache_note(self):
        tid = "T-9001"
        c.log_event(self.p, "lane_landed", task=tid, data={"tasks": [tid]})
        self.assertIn("no cost cache", targets.refresh(self.p, self.now, force=True)["values"]["notes"]["tokens_per_change"])
        with unittest.mock.patch.object(cost, "per_lane", return_value=self.lanes([1_000_000])):
            self.heavy("tokens_per_change")
        r = self.row("tokens_per_change")
        self.assertEqual(r["actual"], 2_000_000.0)
        self.assertNotIn("no cost cache", r["note"] or "")

    def test_tokens_per_change_with_no_landing_keeps_the_cache_reading(self):
        with unittest.mock.patch.object(cost, "per_lane", return_value={"days": 14, "landed": 0, "lanes": {}}):
            self.heavy("tokens_per_change")
        self.assertEqual(self.row("tokens_per_change")["status"], "unmeasured")

    # ----- the machinery -----

    def test_each_heavy_reader_has_its_own_pace_and_a_failing_one_costs_the_rest_nothing(self):
        calls = []

        def boom(p, now, state, run):
            raise RuntimeError("the transcripts folder is gone: /home/someone/secret")

        def fine(p, now, state, run):
            calls.append("fine")
            return 7.0, None
        table = {"lead_context": (boom, 3600), "steers": (fine, 86400)}
        with unittest.mock.patch.object(targets, "HEAVY", table):
            self.assertEqual(sorted(targets.heavy_due(self.p, self.now)), ["lead_context", "steers"])
            targets.refresh_heavy(self.p, self.now)
            self.assertEqual(calls, ["fine"], "one reader raising does not stop the next")
            self.assertEqual(targets.heavy_due(self.p, self.now + 100), [], "just read: neither is due")
            self.assertEqual(targets.heavy_due(self.p, self.now + 4000), ["lead_context"], "the hourly one, not the daily")
        r = self.row("lead_context")
        self.assertEqual(r["status"], "unmeasured")
        self.assertIn("RuntimeError", r["note"])
        self.assertNotIn("secret", r["note"], "the exception's words stay out of a note: it can hold a private path")
        self.assertNotIn("/home", r["note"])

    def test_a_heavy_value_that_stops_being_refreshed_goes_unmeasured_not_stale_ok(self):
        self.book([(60, True)])
        self.heavy("steers")
        self.assertEqual(self.row("steers")["status"], "ok")
        later = self.now + 5 * 86400  # the 6-hour reader, not refreshed for days
        self.assertEqual(self.row("steers", now=later)["status"], "unmeasured")
        self.assertIn("not refreshed", self.row("steers", now=later)["note"])

    def test_heavy_refresh_is_single_flight(self):
        held = open(os.path.join(self.p.dir, targets.HEAVY_LOCK), "a")
        fcntl.flock(held, fcntl.LOCK_EX)
        try:
            with unittest.mock.patch.object(targets, "HEAVY", {"steers": (lambda *a: self.fail("ran under the lock"), 60)}):
                targets.refresh_heavy(self.p, self.now, force=True)
        finally:
            held.close()

    def test_refresh_spawns_the_heavy_scan_detached_at_most_once_in_a_while(self):
        started = []
        with unittest.mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("FOREMAN_NO_BACKGROUND")
            fake = unittest.mock.Mock(side_effect=lambda argv, **kw: started.append((argv, kw)) or types.SimpleNamespace(pid=0))
            with unittest.mock.patch.object(subprocess, "Popen", fake):
                targets.refresh(self.p, self.now, force=True)
                targets.refresh(self.p, self.now + 60, force=True)
        self.assertEqual(len(started), 1, "the second refresh finds the spawn stamp")
        argv, kw = started[0]
        self.assertEqual(argv[-2:], ["targets", "--refresh-heavy"])
        if shutil.which("nice"):
            self.assertEqual(argv[:3], [shutil.which("nice"), "-n", "10"], "the background read yields the CPU")
        self.assertTrue(kw["start_new_session"])
        self.assertIs(kw["stdin"], subprocess.DEVNULL)
        self.assertIs(kw["stdout"], subprocess.DEVNULL)
        self.assertTrue(kw["stderr"].closed, "its exit line goes to a log file, which the parent let go of")
        log = os.path.join(c.state_dir(), "logs", f"targets-heavy-{os.path.basename(self.p.dir)}.log")
        self.assertEqual(kw["stderr"].name, log)
        self.assertTrue(os.path.exists(log))

    def test_the_spawn_is_a_no_child_when_the_log_cannot_be_opened(self):
        started = []
        os.makedirs(os.path.join(c.state_dir(), "logs", f"targets-heavy-{os.path.basename(self.p.dir)}.log"))  # a dir: no open
        with unittest.mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("FOREMAN_NO_BACKGROUND")
            fake = unittest.mock.Mock(side_effect=lambda argv, **kw: started.append(kw) or types.SimpleNamespace(pid=0))
            with unittest.mock.patch.object(subprocess, "Popen", fake):
                targets._spawn_heavy(self.p, self.now)
        self.assertEqual(len(started), 1, "a log that can't be opened costs the child its log, not its start")
        self.assertIs(started[0]["stderr"], subprocess.DEVNULL)

    def test_refresh_spawns_nothing_when_every_heavy_reader_is_fresh(self):
        with unittest.mock.patch.object(targets, "HEAVY", {"steers": (lambda p, now, state, run: (1.0, None), 3600)}):
            targets.refresh_heavy(self.p, self.now, force=True)
            os.environ.pop("FOREMAN_NO_BACKGROUND")
            with unittest.mock.patch.object(subprocess, "Popen", side_effect=AssertionError("spawned with nothing due")):
                targets.refresh(self.p, self.now + 60, force=True)

    def test_sampo_targets_by_hand_prints_the_last_values_and_starts_the_heavy_scan_detached(self):
        spawned, inline = [], []
        with unittest.mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("FOREMAN_NO_BACKGROUND")
            with unittest.mock.patch.object(cli, "resolve", return_value=self.p), \
                    unittest.mock.patch.object(targets, "refresh_heavy", side_effect=lambda *a, **k: inline.append(1)), \
                    unittest.mock.patch.object(targets, "_spawn_heavy", side_effect=lambda *a: spawned.append(1)), \
                    unittest.mock.patch.object(subprocess, "Popen", return_value=types.SimpleNamespace(pid=0)), \
                    unittest.mock.patch.object(cli, "out") as out:
                targets.cmd_targets(types.SimpleNamespace(json=True, refresh_heavy=False))
        self.assertEqual(inline, [], "a person waiting at the verb never waits for the transcripts to be read")
        self.assertTrue(spawned, "the scan is the detached child's (the stamp keeps a second ask from a second child)")
        self.assertEqual([r["name"] for r in out.call_args[0][1]], KEYS)

    def test_sampo_targets_runs_the_due_heavy_readers_inline_only_where_no_child_may_start(self):
        inline = []
        with unittest.mock.patch.object(cli, "resolve", return_value=self.p), \
                unittest.mock.patch.object(targets, "refresh_heavy", side_effect=lambda *a, **k: inline.append(1)), \
                unittest.mock.patch.object(targets, "_spawn_heavy", side_effect=AssertionError("spawned under NO_BACKGROUND")), \
                unittest.mock.patch.object(cli, "out"):
            self.assertTrue(os.environ.get("FOREMAN_NO_BACKGROUND"))
            targets.cmd_targets(types.SimpleNamespace(json=True, refresh_heavy=False))
        self.assertEqual(inline, [1])
        out = self.fm("targets", "--json").stdout
        rows = {r["name"]: r for r in json.loads(out)}
        self.assertEqual(list(rows), KEYS)
        for name in ("push_lag", "lead_context", "compactions", "disk_growth", "steers"):
            self.assertEqual(rows[name]["status"], "unmeasured", name + ": a source missing is unmeasured, never ok")

    def test_refresh_heavy_flag_runs_the_scan_and_prints_nothing_to_stdout_but_one_exit_line_to_stderr(self):
        called = []
        err = io.StringIO()
        with unittest.mock.patch.object(cli, "resolve", return_value=self.p), \
                unittest.mock.patch.object(targets, "refresh_heavy", side_effect=lambda *a, **k: called.append(k)), \
                unittest.mock.patch.object(cli, "out") as out, contextlib.redirect_stderr(err):
            self.assertEqual(targets.cmd_targets(types.SimpleNamespace(json=False, refresh_heavy=True)), 0)
        self.assertEqual(len(called), 1)
        out.assert_not_called()
        self.assertIn("another run holds the lock", err.getvalue(), "refresh_heavy gave None: the lock was held")

    def test_the_detached_childs_exit_line_says_what_it_read_and_what_it_could_not(self):
        err = io.StringIO()
        table = {"steers": (lambda p, now, state, run: (1.0, None), 60), "lead_context": (lambda p, now, state, run: (None, "x"), 60)}
        with unittest.mock.patch.object(cli, "resolve", return_value=self.p), unittest.mock.patch.object(targets, "HEAVY", table), \
                contextlib.redirect_stderr(err):
            self.assertEqual(targets.cmd_targets(types.SimpleNamespace(json=False, refresh_heavy=True)), 0)
        line = err.getvalue().strip()
        self.assertRegex(line, r"1 of 2 read in [0-9.]+ s; unmeasured: lead_context$")
        err = io.StringIO()
        with unittest.mock.patch.object(cli, "resolve", return_value=self.p), \
                unittest.mock.patch.object(targets, "refresh_heavy", side_effect=RuntimeError("/home/someone/secret")), \
                contextlib.redirect_stderr(err):
            self.assertEqual(targets.cmd_targets(types.SimpleNamespace(json=False, refresh_heavy=True)), 1)
        self.assertIn("RuntimeError", err.getvalue())
        self.assertNotIn("secret", err.getvalue(), "the exit line names the type, never the words: they can hold a path")

    def test_the_readers_of_the_heavy_values_stay_one_small_read(self):
        h = {"values": {k: 1.0 for k in targets.HEAVY}, "at": {k: self.now for k in targets.HEAVY},
             "notes": {k: "x" * 50 for k in targets.HEAVY}, "disk": [[self.now - i, i] for i in range(60)]}
        with open(os.path.join(self.p.dir, targets.HEAVY_FILE), "w") as f:
            json.dump(h, f)
        with unittest.mock.patch.object(c, "ledger_events", side_effect=AssertionError("a reader read the ledger")), \
                unittest.mock.patch.object(subprocess, "run", side_effect=AssertionError("a reader ran a process")):
            for name in targets.HEAVY:
                t0 = time.perf_counter()
                targets.READERS[name](self.p, self.now)
                self.assertLess(time.perf_counter() - t0, 0.05, name)

    def test_a_torn_or_foreign_heavy_file_is_no_reading(self):
        for body in ("{", "[1, 2]", '{"values": {"steers": NaN}, "at": {"steers": %f}}' % self.now, '{"values": 3, "at": "x"}'):
            with open(os.path.join(self.p.dir, targets.HEAVY_FILE), "w") as f:
                f.write(body)
            self.assertEqual(self.row("steers")["status"], "unmeasured", body)

    # ----- a reader's own deadline -----

    def slow(self, p, now, state, run):
        while True:  # a reader that never ends, and swallows what it can: only a BaseException gets through
            try:
                time.sleep(0.01)
                run.check()
            except Exception:  # noqa: BLE001
                pass

    def test_a_heavy_reader_past_its_own_deadline_is_cut_and_the_next_still_runs(self):
        table = {"lead_context": (self.slow, 3600), "steers": (lambda p, now, state, run: (7.0, None), 3600)}
        with unittest.mock.patch.object(targets, "HEAVY", table), unittest.mock.patch.object(targets, "READER_BUDGET_S", 0.3):
            t0 = time.monotonic()
            targets.refresh_heavy(self.p, self.now)
            self.assertLess(time.monotonic() - t0, 10)
        r = self.row("lead_context")
        self.assertEqual((r["status"], r["actual"]), ("unmeasured", None))
        self.assertIn("did not finish", r["note"])
        self.assertEqual(self.row("steers")["actual"], 7.0, "one reader's overrun costs the others nothing")

    def test_a_reader_blocked_in_a_call_is_cut_by_the_alarm_and_the_alarm_leaves_no_trace(self):
        if threading.current_thread() is not threading.main_thread():
            self.skipTest("SIGALRM is the main thread's")
        table = {"lead_context": (lambda p, now, state, run: time.sleep(60), 3600),
                 "steers": (lambda p, now, state, run: (7.0, None), 3600)}
        with unittest.mock.patch.object(targets, "HEAVY", table), unittest.mock.patch.object(targets, "READER_BUDGET_S", 0.3):
            t0 = time.monotonic()
            targets.refresh_heavy(self.p, self.now)
            self.assertLess(time.monotonic() - t0, 10, "a sleep of a minute was cut at the deadline")
        self.assertEqual(signal.getsignal(signal.SIGALRM), signal.SIG_DFL)
        self.assertEqual(signal.getitimer(signal.ITIMER_REAL)[0], 0)
        self.assertEqual(self.row("steers")["actual"], 7.0)
        self.assertIn("did not finish", self.row("lead_context")["note"])

    def test_the_deadline_leaves_another_alarm_alone(self):
        if threading.current_thread() is not threading.main_thread():
            self.skipTest("SIGALRM is the main thread's")
        theirs = lambda *a: None  # noqa: E731
        old = signal.signal(signal.SIGALRM, theirs)
        self.addCleanup(signal.signal, signal.SIGALRM, old)
        table = {"lead_context": (self.slow, 3600)}
        with unittest.mock.patch.object(targets, "HEAVY", table), unittest.mock.patch.object(targets, "READER_BUDGET_S", 0.3):
            targets.refresh_heavy(self.p, self.now)  # no alarm of ours: run.check() alone cuts it
        self.assertIs(signal.getsignal(signal.SIGALRM), theirs, "someone else's handler is not replaced")
        self.assertIn("did not finish", self.row("lead_context")["note"])

    # ----- one pass over the transcripts -----

    def test_lead_context_compactions_and_tokens_share_one_walk_of_the_transcripts(self):
        self.lead_turns([180_000, 200_000, 160_000, 220_000, 190_000])
        self.write_lines(os.path.join(self.folder, "s1.jsonl"), [self.chatter(500), self.summary(100)])
        with unittest.mock.patch.object(targets, "_walk", wraps=targets._walk) as walk, \
                unittest.mock.patch.object(cost, "per_lane", return_value=self.lanes([1_000_000])) as pl:
            self.heavy("lead_context", "compactions", "tokens_per_change")
        self.assertEqual(walk.call_count, 1, "three readers, one pass")
        self.assertEqual(len(pl.call_args.kwargs["lead_replies"]), 5, "per_lane is handed the pass's lead replies")
        self.assertEqual(self.row("lead_context")["actual"], 190_000.0)
        self.assertEqual(self.row("compactions")["actual"], 0.5, "one summary over two session-days (a lead's file and s1)")

    def test_a_failed_walk_fails_each_transcript_reader_without_walking_again(self):
        with unittest.mock.patch.object(targets, "_walk", side_effect=OSError("/home/someone/secret")) as walk:
            self.heavy("lead_context", "compactions", "tokens_per_change")
        self.assertEqual(walk.call_count, 1)
        for key in ("lead_context", "compactions"):
            r = self.row(key)
            self.assertEqual(r["status"], "unmeasured", key)
            self.assertIn("OSError", r["note"])
            self.assertNotIn("secret", r["note"])

    def test_a_compaction_summary_in_two_transcripts_counts_once(self):
        self.write_lines(os.path.join(self.folder, "s1.jsonl"), [self.chatter(500), self.summary(100)])
        self.write_lines(os.path.join(self.folder, "s1-resumed.jsonl"), [self.chatter(300), self.summary(100)])  # the same uuid
        self.heavy("compactions")
        self.assertEqual(self.row("compactions")["actual"], 0.5, "one summary over two session files' days")

    def test_a_transcript_that_cannot_be_opened_is_skipped_not_the_reading(self):
        self.write_lines(os.path.join(self.folder, "s1.jsonl"), [self.chatter(500), self.summary(100)])
        bad = os.path.join(self.folder, "locked.jsonl")
        self.write_lines(bad, [self.chatter(200, "s9")])
        os.chmod(bad, 0)
        self.addCleanup(os.chmod, bad, 0o600)
        if os.access(bad, os.R_OK):
            self.skipTest("this user can read a mode-0 file")
        self.heavy("compactions", "lead_context")
        self.assertEqual(self.row("compactions")["actual"], 1.0, "the readable session's summary, the locked one skipped")

    # ----- push lag: the trunk's time, bounded -----

    def test_push_lag_counts_a_lane_from_the_merge_that_landed_it_not_its_own_old_commit(self):
        self.origin()
        self.git("checkout", "-q", "-b", "lane")
        self.commit("lane.txt", 40)  # the builder's commit is a day and a half old
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "--no-edit", "lane", when=self.now - 1.5 * 3600)  # but it landed an hour and a half ago
        self.heavy("push_lag")
        r = self.row("push_lag")
        self.assertAlmostEqual(r["actual"], 1.5, delta=0.1, msg="the trunk lacks the landing from 1.5 h ago, not the 40 h commit")
        self.assertEqual(r["status"], "ok", "under the target, not a breach")

    def test_push_lag_reads_the_oldest_commits_when_the_trunk_is_longer_than_the_cap(self):
        self.origin()
        for name, hours in (("a.txt", 50), ("b.txt", 40), ("c.txt", 30), ("d.txt", 3)):
            self.commit(name, hours)
        with unittest.mock.patch.object(targets, "PUSH_MAX", 2):
            self.heavy("push_lag")
        r = self.row("push_lag")
        self.assertAlmostEqual(r["actual"], 50.0, delta=0.1, msg="the oldest lacking commit is in the oldest window")
        self.assertIn("2+ commits", r["note"])

    def test_push_lag_past_the_cap_with_nothing_lacking_in_the_window_is_unmeasured_not_zero(self):
        self.origin()
        self.commit("a.txt", 60)
        self.commit("b.txt", 59)
        a, b = self.git("rev-parse", "HEAD~1").strip(), self.git("rev-parse", "HEAD").strip()
        self.git("push", "-q", "origin", "main")
        self.git("reset", "-q", "--hard", "HEAD~2")
        self.git("cherry-pick", a, b)  # new hashes, the same patches: a rebase
        self.commit("c.txt", 3)  # the one thing origin lacks, beyond the window
        with unittest.mock.patch.object(targets, "PUSH_MAX", 2):
            self.heavy("push_lag")
        r = self.row("push_lag")
        self.assertEqual((r["status"], r["actual"]), ("unmeasured", None), "never an ok it could not see")
        self.assertIn("more than 2 commits", r["note"])

    # ----- a derived value is only as fresh as targets.json -----

    def light(self, at, **vals):
        with open(os.path.join(self.p.dir, "targets.json"), "w") as f:
            json.dump({"ts": at, "values": vals}, f)

    def test_a_derived_value_from_an_old_targets_json_is_unmeasured_and_names_its_source(self):
        vals = {"accept_to_merge": 90.0, "rework_rounds": 3.0, "tokens_per_change": 9_000_000, "sampo_vs_bare": 0.9}
        self.light(self.now - 60, **vals)
        for key, want in (("accept_to_merge", 90.0), ("rework_rounds", 3.0), ("tokens_per_change", 9_000_000.0),
                          ("sampo_vs_bare", 0.9)):
            self.assertEqual(self.row(key)["actual"], want, key + ": a recent file is read")
        self.light(self.now - 7 * 3600, **vals)
        for key, source in (("accept_to_merge", "ledger scan"), ("rework_rounds", "ledger scan"),
                            ("tokens_per_change", "cost cache"), ("sampo_vs_bare", "bench results")):
            r = self.row(key)
            self.assertEqual((r["status"], r["actual"]), ("unmeasured", None), key + ": a value from a stalled scan is no reading")
            self.assertIn(source, r["note"], key)
            self.assertIn("7 h", r["note"], key)

    def test_a_targets_json_with_no_time_or_one_ahead_of_the_clock_is_not_trusted(self):
        with open(os.path.join(self.p.dir, "targets.json"), "w") as f:
            json.dump({"values": {"rework_rounds": 3.0}}, f)
        r = self.row("rework_rounds")
        self.assertEqual(r["status"], "unmeasured")
        self.assertIn("no time", r["note"])
        self.light(self.now + 3600, rework_rounds=3.0)
        r = self.row("rework_rounds")
        self.assertEqual(r["status"], "unmeasured")
        self.assertIn("ahead of the clock", r["note"])

    def test_the_public_names_the_targets_use_are_what_cost_and_steermeter_keep(self):
        from sampo import steermeter
        self.assertIs(cost._lead_replies, cost.lead_replies)
        self.assertIs(cost._mtime, cost.mtime)
        self.assertIs(cost._equiv, cost.equiv)
        self.assertIs(cost._BLOB, cost.BLOB)
        self.assertIs(steermeter._read_rows, steermeter.read_rows)


class ConflictsPerLane(ForemanTestCase):
    """T-10735 (K-9B44EB): the share of the lanes that landed in 7 days that hit a merge conflict on the way, a daily
    heavy key (34 percent on 2026-12-04, 65 of 194; target under 5 percent). Fixtures are real ledger events, which the
    reader and refresh both read."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def event(self, kind, task, age_s=60, data=None):
        c.log_event(self.p, kind, task=task, data=data or {}, ts=c.iso(self.now - age_s))

    def row(self):
        return next(r for r in targets.evaluate(self.p, self.now) if r["name"] == "conflicts_per_lane")

    def test_the_table_names_the_row_with_the_bar_and_lower_is_better(self):
        r = next(x for x in targets.load() if x["name"] == "conflicts_per_lane")
        self.assertEqual(r["target"], 0.05, "under 5 percent, the K-9B44EB closing criterion")
        self.assertTrue(r.get("higher_is_worse"), "a share: over the bar is the regression")
        self.assertIn(r["reader"], targets.READERS)
        self.assertIn("conflicts_per_lane", targets.HEAVY, "a daily heavy key: refresh_heavy reads it, not each tick")

    def test_a_landed_lane_that_hit_a_conflict_counts_against_the_landed_lanes(self):
        for t in ("T-1", "T-2", "T-3", "T-4"):
            self.event("lane_landed", t)
        self.event("lane_conflict", "T-1", data={"files": ["plugin/lib/sampo/x.py"]})
        self.event("lane_stop", "T-2", data={"kind": "conflict", "files": ["a.py"]})
        v, note = targets.conflicts_per_lane(self.p, self.now, {}, None)
        self.assertAlmostEqual(v, 0.5, places=6, msg="2 of the 4 landed lanes conflicted")
        self.assertIn("2 of 4", note)

    def test_a_lane_that_conflicted_three_times_counts_once_and_a_lane_never_landed_does_not_count(self):
        self.event("lane_landed", "T-1")
        for _ in range(3):
            self.event("lane_conflict", "T-1")
        self.event("lane_conflict", "T-9")  # never landed: not a landed lane's conflict
        v, _ = targets.conflicts_per_lane(self.p, self.now, {}, None)
        self.assertAlmostEqual(v, 1.0, places=6)

    def test_a_lane_that_stopped_for_another_reason_is_not_a_conflict(self):
        self.event("lane_landed", "T-1")
        self.event("lane_stop", "T-1", data={"kind": "refused"})
        v, _ = targets.conflicts_per_lane(self.p, self.now, {}, None)
        self.assertEqual(v, 0.0)

    def test_no_lane_landed_in_the_window_is_unmeasured_not_zero(self):
        self.event("lane_conflict", "T-1")
        self.event("lane_landed", "T-2", age_s=8 * DAY)  # outside 7 days
        self.assertIsNone(targets.conflicts_per_lane(self.p, self.now, {}, None)[0])

    def test_refresh_stores_the_share_and_the_row_reads_it_as_regressed(self):
        for t in ("T-1", "T-2"):
            self.event("lane_landed", t)
        self.event("lane_conflict", "T-1")
        targets.refresh_heavy(self.p, self.now, keys=["conflicts_per_lane"], force=True)
        r = self.row()
        self.assertAlmostEqual(r["actual"], 0.5, places=6)
        self.assertEqual(r["status"], "regressed")


class LandThroughput(ForemanTestCase):
    """T-10604: lanes per train-hour over 7 days, read from the land_train events (target 49.6: twice the 24.8 of 2026-11-22),
    with the landing share beside it. Fixtures are ledger-shaped dicts for the pure reader, and real ledger events for refresh."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def ev(self, age_s, lanes=0, seconds=0.0, left_out=None):
        """One land_train ledger row, as train._train_times writes it: `lanes` landed, or none with `left_out` named."""
        data = {"lanes": [f"T-{i}" for i in range(lanes)], "seconds": seconds, "gate_s": 0.0, "wait_s": 0.0,
                "at": self.now - age_s}
        if left_out is not None:
            data["left_out"] = list(left_out)
        return {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.now - age_s)), "event": "land_train", "data": data}

    def row(self):
        return next(r for r in targets.evaluate(self.p, self.now) if r["name"] == "landing_throughput")

    def head(self):
        return c._git(self.repo, "rev-parse", "HEAD", "HEAD^{tree}").splitlines()

    def test_the_table_names_the_landing_row_with_the_bar_and_higher_is_better(self):
        r = next(x for x in targets.load() if x["name"] == "landing_throughput")
        self.assertEqual(r["target"], 49.6, "twice the Nov 22 level of 24.8, the user's bar of 2026-12-03")
        self.assertFalse(r["higher_is_worse"], "a rate: a value under the bar is the regression")
        self.assertTrue(r.get("provisional"), "the Nov 22 figure's basis is not in the repo: it tells, files nothing, until checked")
        self.assertIn(r["reader"], targets.READERS)

    def test_lanes_over_the_train_hours_of_the_window(self):
        trains = [self.ev(100, lanes=30, seconds=1800), self.ev(200, lanes=20, seconds=1800)]
        v, note = targets.landing_throughput(trains, self.now)
        self.assertAlmostEqual(v, 50.0, places=6, msg="50 lanes in one train-hour")
        self.assertIn("2 of 2", note, "both trains landed lanes")

    def test_replaying_a_fast_train_cannot_turn_a_missed_target_into_a_pass(self):
        from sampo import measure
        fast, held = self.ev(1800, lanes=40, seconds=1800), self.ev(60, left_out=["T-99"], seconds=1800)
        fast["data"].update(land="L1", train=1, fast=True)
        held["data"].update(land="L1", train=2)
        for row in (fast, fast, held):
            c.log_event(self.p, "land_train", ts=row["ts"], data=row["data"])
        rows = c.ledger_events(self.p, ["land_train"])
        targets.refresh(self.p, self.now, force=True)
        row = self.row()
        self.assertEqual((row["actual"], row["status"]), (40, "regressed"))
        self.assertIn("1 of 2", row["note"])
        self.assertEqual(measure.lanes_per_train_hour(rows, 0)["all"], dict(trains=2, lanes=40, hours=1, per_hour=40))
        self.assertEqual(measure.lanes_per_train_hour_fast(rows, 0), [80])

    def test_the_latest_valid_train_record_wins_without_combining_different_lands_or_legacy_rows(self):
        original = self.ev(600, lanes=40, seconds=1800)
        original["data"].update(land="first", train=1)
        corrected = self.ev(500, left_out=["T-1"], seconds=1800)
        corrected["data"].update(land="first", train=1)
        other = self.ev(400, lanes=5, seconds=1800)
        other["data"].update(land="second", train=1)
        damaged = dict(original, data=dict(original["data"], seconds=-1))
        future = dict(original, ts=c.iso(self.now + 60))
        legacy = self.ev(300, lanes=1, seconds=900)
        rows = [original, corrected, damaged, future, other, legacy, legacy]
        rate, note = targets.landing_throughput(rows, self.now)
        self.assertAlmostEqual(rate, 7 / 1.5)
        self.assertIn("3 of 4", note)

    def test_an_as_of_measurement_excludes_a_correction_after_its_cutoff(self):
        from sampo import measure
        stamp = int(self.now) - 3600
        base = dict(land="L", train=1, lanes=["T-1"], seconds=1800, fast=True)
        c.log_event(self.p, "land_train", ts=c.iso(stamp + 3600)[:-1] + "+01:00", data=base)
        c.log_event(self.p, "land_train", ts=c.iso(stamp + 1), data=dict(base, lanes=[], fast=False))
        for name, before, after in (("lanes-per-train-hour", [2], [0]), ("lanes-per-train-hour-fast", [2], []),
                                    ("lanes-per-train-hour-train", [], [0])):
            with self.subTest(name=name):
                self.assertEqual(measure.read(self.p, name, 7, now=stamp)[0], before)
                self.assertEqual(measure.read(self.p, name, 7, now=stamp + 1)[0], after)

    def test_one_snapshot_per_report_keeps_rates_with_their_own_evidence(self):
        # A concurrent refresh replaces a whole file. An old rate must never gain the newer tip coverage.
        reads = {"targets.json": 0, targets.HEAVY_FILE: 0}

        def replaced(path):
            name = os.path.basename(path)
            if name not in reads:
                return None
            reads[name] += 1
            if name == "targets.json":
                value = reads[name]
                return {"ts": self.now, "values": {"landing_throughput": value, "cpu_per_lane": value,
                        "cpu_largest": ["gates", value], "notes": {"landing_throughput": f"{value} lanes in one hour"}}}
            value = reads[name]
            return {"at": {"tokens_per_change": self.now}, "values": {"tokens_per_change": value},
                    "notes": {"tokens_per_change": f"{value} tokens"}}

        with unittest.mock.patch.object(targets, "_read", side_effect=replaced):
            for n in (1, 2):
                rows = {row["name"]: row for row in targets.evaluate(self.p, self.now)}
                rate, tokens = rows["landing_throughput"], rows["tokens_per_change"]
                self.assertEqual((rate["actual"], rate["note"]), (n, f"{n} lanes in one hour"))
                self.assertEqual((tokens["actual"], tokens["note"]), (n, f"{n} tokens"))
                self.assertEqual(rows["cpu_per_lane"]["largest"], ("gates", n))
                self.assertEqual(reads, {"targets.json": n, targets.HEAVY_FILE: n})

    def test_a_train_that_landed_nothing_adds_train_time_and_is_red_only_when_it_left_lanes_out(self):
        trains = [self.ev(100, lanes=30, seconds=1800), self.ev(200, lanes=20, seconds=1800),
                  self.ev(300, lanes=0, seconds=1800, left_out=["T-9"])]
        v, note = targets.landing_throughput(trains, self.now)
        self.assertAlmostEqual(v, 50 / 1.5, places=3, msg="the red train's 30 minutes are train time")
        self.assertIn("2 of 3", note, "the red train tried a lane and it did not land: the share is 2 of 3")
        quiet = [self.ev(100, lanes=10, seconds=3600), self.ev(200, lanes=0, seconds=3600)]  # nothing tried, nothing left out
        v, note = targets.landing_throughput(quiet, self.now)
        self.assertAlmostEqual(v, 5.0, places=6)
        self.assertIn("1 of 1", note, "an empty train that tried no lane is not counted against the share")

    def test_a_train_outside_seven_days_is_not_counted(self):
        trains = [self.ev(100, lanes=30, seconds=1800), self.ev(200, lanes=20, seconds=1800),
                  self.ev(8 * DAY, lanes=500, seconds=3600)]
        v, _ = targets.landing_throughput(trains, self.now)
        self.assertAlmostEqual(v, 50.0, places=6, msg="the old train's 500 lanes are outside the window")

    def test_future_train_time_and_lanes_wait_for_their_own_window(self):
        # A five-minute refresh interval must not extend the measurement into the future.
        self.now = int(self.now)
        trains = [self.ev(7 * DAY, lanes=1, seconds=1800), self.ev(0, lanes=2, seconds=1800),
                  self.ev(-1, lanes=100, seconds=1800), self.ev(-2, left_out=["T-9"], seconds=1800)]
        rate, note = targets.landing_throughput(trains, self.now)
        self.assertEqual(rate, 3)
        self.assertIn("2 of 2", note)

    def test_train_window_uses_the_instant_including_offsets_and_subseconds(self):
        self.now = int(self.now)
        edge = c.iso(self.now - 7 * DAY + 3600)[:-1] + "+01:00"
        now = c.iso(self.now + 3600)[:-1] + "+01:00"
        trains = [dict(self.ev(0, lanes=1, seconds=1800), ts=edge),
                  dict(self.ev(0, lanes=2, seconds=1800), ts=now)]
        for stamp in (c.iso(self.now) + "junk", c.iso(self.now)[:-1] + ".001Z",
                      c.iso(self.now - 60)[:-1] + "-01:00", c.iso(self.now - 60)[:-1] + "+00:75"):
            trains.append(dict(self.ev(0, lanes=50, seconds=1800), ts=stamp))
        rate, note = targets.landing_throughput(trains, self.now)
        self.assertEqual(rate, 3)
        self.assertIn("2 of 2", note)

    def test_only_receipts_after_a_valid_landing_and_by_the_report_instant_count(self):
        self.now = int(self.now)
        tip, tree = self.head()
        c.log_event(self.p, "lane_landed", ts=c.iso(self.now + 3540)[:-1] + "+01:00", data={"tip": tip})
        c.log_event(self.p, "lane_landed", ts=c.iso(self.now - 15) + "junk", data={"tip": "a" * 40})
        path = self.pstate("postmerge/.full.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        ran = dict(sha=tip, tree=tree, complete=True, env="abc123", cmd="python3 plugin/tests/run.py")
        self.write_json(path, [dict(ran, at=stamp) for stamp in (
            c.iso(self.now - 30) + "junk", c.iso(self.now)[:-1] + ".001Z",
            c.iso(self.now - 1)[:-1] + "+01:00", c.iso(self.now - 1)[:-1] + "-01:00")])
        targets.refresh(self.p, self.now, force=True)
        self.assertIn("trunk verification unmeasured for all 1 landed tips", self.row()["note"])
        self.write_json(path, [dict(ran, at=c.iso(self.now + 3599)[:-1] + ".99+01:00")])
        targets.refresh(self.p, self.now, force=True)
        self.assertIn("historical trunk green confirmed for 1 of 1 landed tips", self.row()["note"])

    def test_no_train_in_the_window_is_unmeasured_not_zero(self):
        self.assertEqual(targets.landing_throughput([], self.now)[0], None)
        self.assertEqual(targets.landing_throughput([self.ev(8 * DAY, lanes=5, seconds=60)], self.now)[0], None)

    def test_a_receipted_landing_without_train_time_still_shows_its_own_coverage(self):
        tip, tree = self.head()
        c.log_event(self.p, "lane_landed", ts=c.iso(self.now - 60), data={"tip": tip, "tasks": ["T-1"]})
        path = self.pstate("postmerge/.full.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.write_json(path, [dict(sha=tip, tree=tree, complete=True, env="abc123",
                                    cmd="python3 plugin/tests/run.py", at=c.iso(self.now - 20))])
        targets.refresh(self.p, self.now, force=True)
        row = self.row()
        self.assertEqual((row["status"], row["actual"]), ("unmeasured", None))
        self.assertIn("no train time measured", row["note"])
        self.assertIn("historical trunk green confirmed for 1 of 1 landed tips", row["note"])

    def test_short_train_displays_the_nonzero_time_behind_the_rate(self):
        rate, note = targets.landing_throughput([self.ev(60, lanes=1, seconds=6)], self.now)
        self.assertEqual(rate, 600)
        self.assertIn("6 seconds", note)
        self.assertNotIn("0.00 train-hours", note)

    def test_a_malformed_train_row_is_read_as_no_time_and_no_lanes(self):
        bad = {"ts": "not a time", "event": "land_train", "data": {"lanes": "x", "seconds": "junk"}}
        good = self.ev(100, lanes=50, seconds=3600)
        v, _ = targets.landing_throughput([bad, good], self.now)
        self.assertAlmostEqual(v, 50.0, places=6)

    def test_invalid_hours_and_missing_lane_lists_cannot_move_the_rate(self):
        from sampo import measure
        good = self.ev(100, lanes=1, seconds=3600)
        for seconds in (None, -1, float("nan"), True, 10 ** 500):
            with self.subTest(seconds=seconds):
                rows = [good, self.ev(100, lanes=49, seconds=seconds)]
                self.assertEqual(targets.landing_throughput(rows, self.now)[0], 1.0)
        malformed = self.ev(100, lanes=30, seconds=3600)
        malformed["data"]["lanes"] = "T-1"
        unrelated = self.ev(100, lanes=100, seconds=60)
        unrelated["event"] = "other"
        rows = [good, malformed, unrelated]
        value, note = targets.landing_throughput(rows, self.now)
        self.assertEqual(value, measure.lanes_per_train_hour(rows, 0.0)["all"]["per_hour"])
        self.assertIn("1 of 1", note)

    def test_refresh_reads_the_land_train_events_and_the_row_shows_the_trunk_green_share(self):
        for lanes, left_out in ((30, []), (20, []), (0, ["T-9"])):
            c.log_event(self.p, "land_train", ts=c.iso(self.now),
                        data={"lanes": [f"T-{i}" for i in range(lanes)], "seconds": 1800, "left_out": left_out,
                              "at": self.now})
        out = targets.refresh(self.p, self.now, force=True)
        self.assertAlmostEqual(out["values"]["landing_throughput"], 33.33, delta=0.01)
        r = self.row()
        self.assertEqual(r["status"], "regressed", "33.3 is under the bar of 49.6")
        self.assertAlmostEqual(r["actual"], 33.33, delta=0.01)
        self.assertIn("landed one", r["note"])
        self.assertNotIn("trunk green", r["note"], "the land_train row has no trunk-state field: the note must not claim one")
        self.assertIn("2 of 3", r["note"])
        self.assertIn("trunk verification unmeasured", r["note"])

    def test_only_complete_uncached_passes_at_the_landed_tip_count_as_historical_trunk_green(self):
        # One train landing several lanes is one trunk tip. An unrelated green commit proves nothing about it.
        a, tree = self.head()
        subprocess.run(["git", "commit", "--allow-empty", "-qm", "another tip"], cwd=self.repo, check=True)
        b, old = self.head()[0], "c" * 40
        c.log_event(self.p, "land_train", ts=c.iso(self.now - 30), data={"lanes": ["T-1", "T-2"], "seconds": 60})
        for tip, age in ((a, 30), (a, 30), (b, 30), (old, 8 * DAY), ("truncated", 30)):
            c.log_event(self.p, "lane_landed", ts=c.iso(self.now - age), data={"tasks": ["T-1", "T-2"], "tip": tip})
        path = self.pstate("postmerge/.full.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        ran = dict(sha=a, tree=tree, complete=True, env="ab123456", cmd="python3 plugin/tests/run.py",
                   at=c.iso(self.now - 20))
        self.write_json(path, [ran, ran, dict(ran, sha=old)] + [dict(ran, sha=b, **bad) for bad in (
            dict(cached=True), dict(partial=True), dict(narrowed=True), dict(complete=False), dict(complete=1),
            dict(covered_by=a), dict(reused_from=a), dict(flaky=True), dict(env=""), dict(cmd=None), dict(tree=""),
            dict(at=c.iso(self.now + 100)), dict(at=c.iso(self.now - 60)))])
        targets.refresh(self.p, self.now, force=True)
        row = self.row()
        self.assertEqual(row["actual"], 120)
        self.assertIn("historical trunk green confirmed for 1 of 2 landed tips", row["note"])
        self.assertIn("1 unmeasured", row["note"])
        self.assertIn("uncached", row["note"])
        self.write_json(path, [])
        targets.refresh(self.p, self.now, force=True)
        self.assertIn("trunk verification unmeasured for all 2 landed tips", self.row()["note"])

    def test_the_commit_must_own_the_recorded_tree_in_one_local_batch(self):
        tip, tree = self.head()
        missing = [f"{n:040x}" for n in range(1, 40)]
        tips = {sha: self.now - 60 for sha in [tip, tree, *missing]}
        ran = dict(sha=tip, tree=tree, complete=True, env="abc123", cmd="python3 plugin/tests/run.py",
                   at=c.iso(self.now - 20))
        path = self.pstate("postmerge/.full.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # A tree id itself resolves as ^{tree}. None of these are the claimed commit/tree pair.
        bad = [dict(ran, tree="b" * 40), dict(ran, sha=tree)] + [dict(ran, sha=sha) for sha in missing]
        self.write_json(path, bad)
        self.assertIn("unmeasured for all 41 landed tips", targets._trunk_share(self.p, tips, self.now))
        self.write_json(path, bad + [ran, ran])
        with unittest.mock.patch.object(subprocess, "run", wraps=subprocess.run) as calls:
            note = targets._trunk_share(self.p, tips, self.now)
        self.assertIn("confirmed for 1 of 41 landed tips", note)
        calls.assert_called_once()
        with unittest.mock.patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertIn("unmeasured for all 41 landed tips", targets._trunk_share(self.p, tips, self.now))

    def test_at_or_over_the_bar_is_ok_and_under_it_regressed(self):
        self.write_json(self.pstate("targets.json"), {"ts": self.now, "values": {"landing_throughput": 49.6}})
        self.assertEqual(self.row()["status"], "ok")
        self.write_json(self.pstate("targets.json"), {"ts": self.now, "values": {"landing_throughput": 24.8}})
        self.assertEqual(self.row()["status"], "regressed")

    def test_a_full_pass_cannot_claim_checks_that_omit_or_contradict_its_suite(self):
        tip, tree = self.head()
        cmd = "python3 plugin/tests/run.py"
        c.log_event(self.p, "lane_landed", ts=c.iso(self.now - 60), data={"tip": tip, "tasks": ["T-1"]})
        path = self.pstate("postmerge/.full.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        receipt = dict(sha=tip, tree=tree, env="abc123", complete=True, cmd=cmd, at=c.iso(self.now - 20))
        self.write_json(path, [dict(receipt, checks=checks) for checks in (
            [], None, cmd, ["unrelated"], ["other", cmd], [cmd, None], [cmd, " "])])
        targets.refresh(self.p, self.now, force=True)
        self.assertIn("trunk verification unmeasured", self.row()["note"])
        self.write_json(path, [dict(receipt, checks=[cmd, "another required check"])])
        targets.refresh(self.p, self.now, force=True)
        self.assertIn("historical trunk green confirmed for 1 of 1 landed tips", self.row()["note"])

    def test_a_complete_label_does_not_turn_a_selective_or_cached_command_into_a_full_pass(self):
        tip, tree = self.head()
        tips = {tip: self.now - 60}
        path = self.pstate("postmerge/.full.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        suite = "python3 plugin/tests/run.py"
        ran = dict(sha=tip, tree=tree, env="abc123", complete=True, at=c.iso(self.now - 10))
        cases = (suite + " test_targets", suite + " -k Train", "SAMPO_CACHE_FULL=1 " + suite,
                 "FOREMAN_CACHE_FULL=1 " + suite, "true")
        self.write_json(path, [dict(ran, cmd=cmd, checks=[cmd]) for cmd in cases])
        self.assertIn("trunk verification unmeasured", targets._trunk_share(self.p, tips, self.now))
        self.write_json(path, [dict(ran, cmd=suite + " --jobs=4")])
        self.assertIn("confirmed for 1 of 1 landed tips", targets._trunk_share(self.p, tips, self.now))

    def test_an_alternate_suite_must_match_the_project_command(self):
        tip, tree = self.head()
        tips = {tip: self.now - 60}
        path = self.pstate("postmerge/.full.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        cmd = "verify all"
        self.write_json(path, [dict(sha=tip, tree=tree, env="abc123", complete=True, cmd=cmd, at=c.iso(self.now))])
        with unittest.mock.patch("sampo.lanes.pm_cmd", return_value="verify another suite"):
            self.assertIn("trunk verification unmeasured", targets._trunk_share(self.p, tips, self.now))
        with unittest.mock.patch("sampo.lanes.pm_cmd", return_value=cmd):
            self.assertIn("confirmed for 1 of 1 landed tips", targets._trunk_share(self.p, tips, self.now))

    def test_a_train_just_below_the_bar_does_not_round_up_to_a_pass(self):
        data = self.ev(10, lanes=31, seconds=2250)["data"]
        c.log_event(self.p, "land_train", ts=c.iso(self.now - 10), data=data)
        targets.refresh(self.p, self.now, force=True)
        self.assertEqual(self.row()["status"], "ok")
        # Two tenths of a second spent on an empty train put the real rate below 49.6.
        c.log_event(self.p, "land_train", ts=c.iso(self.now - 5), data={"lanes": [], "seconds": 0.2})
        targets.refresh(self.p, self.now, force=True)
        row = self.row()
        self.assertEqual(row["status"], "regressed")
        self.assertLess(row["actual"], row["target"])
        self.assertNotEqual(targets._fmt(row["actual"]), targets._fmt(row["target"]))

    def write_json(self, path, obj):
        with open(path, "w") as f:
            json.dump(obj, f)

    def pstate(self, name):
        return os.path.join(self.p.dir, name)


class ReworkBounced(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_distinct_bounced_lanes_do_not_replace_the_split_or_change_the_rounds(self):
        for tid in ("T-9001", "T-9001", "T-9002"):
            c.log_event(self.p, "precheck_bounced", task=tid, data={"checks": ["scope"]})
        c.log_event(self.p, "precheck_shadow", task="T-9003", data={"checks": ["numbers"]})
        c.log_event(self.p, "audit_prepped", task="T-9001", data={"tree": "aaa"})
        c.log_event(self.p, "changes_asked", task="T-9001", data={"tree": "bbb"})
        c.log_event(self.p, "lane_landed", task="T-9001", data={"tasks": ["T-9001"]})
        now = time.time()
        v = targets.refresh(self.p, now, force=True)["values"]
        self.assertEqual((v["rework_rounds"], v["rework_per_lane"]), (2.0, 1.0))
        note = v["notes"]["rework_rounds"]
        self.assertIn("1 prep + 1 delta ask", note)
        self.assertIn("2 lanes bounced before review", note)
        row = next(r for r in targets.evaluate(self.p, now) if r["name"] == "rework_rounds")
        self.assertEqual(row["note"], note)
        self.assertEqual(row["target"], 1.5)

    def test_bounce_without_a_landing_reports_no_invented_rate_and_ages_out(self):
        c.log_event(self.p, "precheck_bounced", task="T-9002", data={"checks": ["scope"]})
        now = time.time()
        v = targets.refresh(self.p, now, force=True)["values"]
        self.assertNotIn("rework_rounds", v)
        self.assertIn("1 lane bounced before review", v["notes"].get("rework_rounds", ""))
        aged = targets.refresh(self.p, now + 15 * DAY, force=True)["values"]
        self.assertNotIn("bounced", aged.get("notes", {}).get("rework_rounds", ""))


class LeadContextTarget(unittest.TestCase):  # T-14634: the lead_context target is a share of the configured lead window
    def row(self):
        return next(r for r in targets.load() if r["name"] == "lead_context")

    def verdict(self, reading):
        with unittest.mock.patch.object(targets, "load", return_value=[self.row()]), \
                unittest.mock.patch.object(targets, "_cached_reading", return_value=(reading, None)):
            return targets.evaluate(None, 0)[0]

    def test_T14634_the_target_is_half_the_configured_lead_window(self):
        self.assertEqual(targets.target_of(self.row()), setup.LEAD_WINDOW * 0.5)

    def test_T14634_a_long_window_session_within_its_share_is_not_a_regression(self):
        self.assertEqual(self.verdict(300_000)["status"], "ok")

    def test_T14634_a_session_above_its_share_is_a_regression(self):
        self.assertEqual(self.verdict(400_000)["status"], "regressed")
