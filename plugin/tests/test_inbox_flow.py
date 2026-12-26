"""T-13175: nothing sinks in the inbox. The in/out flow with its alarm, the user and steer asks that rise by age and get one
verdict each, the duplicates folded on every tick with no model key, and the 14-day premise triage."""
import json
import os
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import backlog, eco
from sampo import core as c

NOW = 1_800_000_000


def _ts(epoch):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))


class _Inbox(ForemanTestCase):
    def setUp(self):
        super().setUp()
        patch = mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""})  # no test reaches a cloud model
        patch.start()
        self.addCleanup(patch.stop)
        none = mock.patch.object(backlog, "default_ask", return_value=None)  # the claude CLI answers on a machine that has one
        none.start()
        self.addCleanup(none.stop)
        self.fm("init")
        self.p = c.find_project(self.repo)

    def file(self, title, source="discovered", days=0.0, now=NOW, ty=None, **meta):
        """A captured task of the given source, created `days` before `now`."""
        self.fm("capture", title, "--anyway", *(["--type", ty] if ty else []))
        tid = c.load_briefs(self.p)[-1].id
        with c.lock(self.p.dir):
            b = c.find_brief(self.p, tid)
            b.meta.update(source=source, created=_ts(now - days * 86400), **meta)
            c.save_brief(self.p, b)
        return tid

    def quiet(self, now=NOW):
        """A tick's result with the 'no model key' note left out: what the no-key tick did besides say it had no key."""
        return {k: v for k, v in (backlog.tick(self.p, now=now) or {}).items() if k != "skipped"}

    def get(self, tid):
        return c.find_brief(self.p, tid)

    def log(self, tid):
        return self.get(tid).section("Log")


class Flow(_Inbox):
    def test_flow_counts_captures_closes_net_and_the_oldest_undecided_user_ask(self):
        old = self.file("Show me the lane cost per day", "user", days=9)
        self.file("Trim the tick log rotation", "discovered", days=0.5)
        self.file("Rotate the lane audit trail daily", "discovered", days=2)
        self.file("Compact the old ledger months", "discovered", days=5)
        c.log_event(self.p, "task_done", task="T-9000", data={}, ts=_ts(NOW - 3600))
        c.log_event(self.p, "task_done", task="T-9001", data={}, ts=_ts(NOW - 5 * 86400))
        r = backlog.report(self.p, NOW)
        f = r["flow"]
        self.assertEqual((f["in_1d"], f["in_3d"], f["in_7d"]), (1, 2, 3))
        self.assertEqual((f["out_1d"], f["out_3d"], f["out_7d"]), (1, 1, 2))
        self.assertEqual((f["net_1d"], f["net_3d"], f["net_7d"]), (0, 1, 1))
        self.assertEqual((f["in_per_day"], f["out_per_day"]), (0.4, 0.3))
        self.assertEqual(r["oldest_undecided_user"]["id"], old)
        self.assertEqual(r["oldest_undecided_user"]["days"], 9)

    def test_flow_a_user_ask_with_a_verdict_is_no_longer_the_oldest_undecided(self):
        done = self.file("Show me the lane cost per day", "user", days=9, backlog_verdict="wanted")
        later = self.file("Add a legend to the cost chart", "steer", days=4)
        r = backlog.report(self.p, NOW)
        self.assertEqual(r["oldest_undecided_user"]["id"], later)
        self.assertEqual(r["oldest_user"]["id"], done, "the older line still names the oldest user ask")

    def test_flow_the_verb_prints_the_flow_line_and_json_carries_it(self):
        self.file("Show me the lane cost per day", "user", days=0, now=time.time())
        out = self.fm("backlog").stdout
        self.assertIn("flow:", out)
        self.assertIn("/day in", out)
        self.assertIn("oldest undecided user ask: T-0001", out)
        j = json.loads(self.fm("backlog", "--json").stdout)
        self.assertEqual(j["flow"]["in_7d"], 1)
        self.assertEqual(j["oldest_undecided_user"]["id"], "T-0001")
        self.assertEqual(j["alarm"], [])

    def test_flow_separates_assigned_work_from_the_asks_the_pass_can_reach(self):
        owner = self.file("Current batch", days=1, status="planned")
        member = self.file("Check queue metrics", "user", days=12, batched_in=owner)
        self.file("Improve the close summary", "steer", days=11, lane="held")
        ready = self.file("Publish the latest rate", "user", days=6)
        r = backlog.report(self.p, NOW)
        self.assertEqual((r["open"], r["captured"]), (4, 3))
        self.assertEqual(r["past_clock"], 1)
        self.assertEqual(r["past_clock_by"]["user"], 1)
        self.assertEqual(r["past_clock_assigned"], 2)
        self.assertEqual(r["oldest_undecided_user"]["id"], member)
        self.assertEqual(r["review_due"], {"ready": 1, "assigned": 2, "first": ready})
        self.assertIn(ready, backlog.flow_line(r))
        self.assertIn(member, r["alarm"][0])
        self.assertEqual(backlog.drain_user_asks(self.p, lambda _: '{"verdict":"wanted"}', NOW), {ready: "wanted"})
        self.assertEqual(backlog.report(self.p, NOW)["review_due"], {"ready": 0, "assigned": 2, "first": None})
        host = self.get(owner)
        host.meta["status"] = "dropped"
        c.save_brief(self.p, host)
        self.assertEqual(backlog.report(self.p, NOW)["review_due"], {"ready": 1, "assigned": 1, "first": member})

    def test_flow_the_exact_three_day_alarm_and_drain_agree(self):
        tid = self.file("Publish the oldest waiting request", "steer", days=3)
        self.assertTrue(backlog.report(self.p, NOW)["alarm"])
        self.assertEqual(backlog.drain_user_asks(self.p, lambda _: '{"verdict":"wanted"}', NOW), {tid: "wanted"})

    def test_flow_the_tick_keeps_one_net_figure_a_day(self):
        self.file("Trim the tick log rotation", "discovered", days=0.5)
        backlog.tick(self.p, now=NOW)
        backlog.tick(self.p, now=NOW + 60)
        days = backlog._state(self.p)["net_by_day"]
        self.assertEqual(days, {time.strftime("%Y-%m-%d", time.gmtime(NOW)): 1})


class UserAsk(_Inbox):
    def test_userask_a_steer_and_an_intake_capture_are_asks_never_discovered(self):
        for src in ("user", "steer", "intake"):
            tid = self.file(f"Show the {src} thing again", src, days=1)
            self.assertEqual(backlog.kind(self.get(tid)), "user", src)

    def test_userask_with_no_key_the_tick_raises_asks_past_their_clock_oldest_first(self):
        a = self.file("Show me the lane cost per day", "user", days=6)
        b = self.file("Add a legend to the cost chart", "steer", days=4)
        young = self.file("Plot the queue wait", "user", days=1)
        res = backlog.tick(self.p, now=NOW)
        self.assertEqual(res["raised"], [a, b], "oldest first, and no model key was needed")
        for tid in (a, b):
            x = self.get(tid)
            self.assertEqual((x.priority, c.compound_score(x), x.status), ("urgent", 5, "captured"))
        self.assertNotEqual(self.get(young).priority, "urgent")
        self.assertEqual(self.quiet(now=NOW + 5), {}, "a second tick changes nothing")

    def test_userask_the_queue_puts_the_older_ask_first(self):
        a = self.file("Show me the lane cost per day", "user", days=6, status="planned")
        b = self.file("Add a legend to the cost chart", "steer", days=4, status="planned")
        backlog.tick(self.p, now=NOW)
        order, _, _ = c.order_queue(c.load_briefs(self.p))
        self.assertEqual([x.id for x in order if x.id in (a, b)], [a, b])

    def test_userask_the_drain_gives_each_old_ask_one_verdict_and_closes_none(self):
        a = self.file("Show me the lane cost per day", "user", days=9)
        b = self.file("Add a legend to the cost chart", "steer", days=5)
        c_ = self.file("Show the lane cost per day chart", "user", days=4)
        young = self.file("Plot the lane wait", "user", days=1)
        replies = {a: {"verdict": "wanted", "why": "nothing builds it"},
                   b: {"verdict": "built", "why": "the chart has a legend since T-0100"},
                   c_: {"verdict": "superseded", "into": a, "why": "same ask"}}
        asked = []

        def ask(text):
            tid = next(t for t in replies if f"<ask>\n{t}:" in text)
            asked.append(tid)
            return json.dumps(replies[tid])
        got = backlog.drain_user_asks(self.p, ask, NOW)
        self.assertEqual(asked, [a, b, c_], "oldest first; the 1-day ask is not due")
        self.assertEqual(got, {a: "wanted", b: "built", c_: "superseded"})
        self.assertEqual(self.get(a).priority, "urgent")
        self.assertIn("still wanted and unbuilt", self.log(a))
        self.assertIn("looks built", self.log(b))
        self.assertIn(f"the same ask as {a}", self.log(c_))
        for tid in (a, b, c_):  # T-13175: the verdict's line starts as the other decision lines do
            self.assertIn("backlog decision:", self.log(tid))
        for tid in (a, b, c_):
            self.assertEqual(self.get(tid).status, "captured", "an ask is never closed, dropped or folded")
            self.assertTrue(self.get(tid).meta.get("backlog_verdict"))
        self.assertNotIn("backlog_verdict", self.get(young).meta)
        self.assertEqual(backlog.drain_user_asks(self.p, lambda t: self.fail("decided: not asked again"), NOW), {})

    def test_busy_drain_shares_calls_in_age_order_but_never_shares_answers(self):
        ids = [self.file(f"Different request number {i}", "user", days=12-i) for i in range(8)]
        prompts = []

        def ask(text):
            group = ids[len(prompts) * 4:len(prompts) * 4 + 4]
            prompts.append(text)
            return json.dumps({tid: "wanted" for tid in reversed(group)})

        with mock.patch.object(c, "render_inbox", wraps=c.render_inbox) as render:
            got = backlog.drain_user_asks(self.p, ask, NOW, limit=7)
            self.assertEqual(render.call_count, 2, "rebuild the views once per answered group")
        self.assertEqual(len(prompts), 2)
        self.assertEqual(list(got), ids[:7])
        self.assertEqual(list(got.values()), ["wanted"] * 7)
        for tid in ids:
            self.assertEqual(self.get(tid).status, "captured")
        self.assertNotIn("backlog_verdict", self.get(ids[7]).meta)
        # The remaining item can still use the single-request reply shape.
        self.assertEqual(backlog.drain_user_asks(self.p, lambda _: '{"verdict":"wanted"}', NOW), {ids[7]: "wanted"})

    def test_shared_drain_rejects_duplicate_foreign_and_cross_item_targets(self):
        ids = [self.file(f"Older ask number {i}", "user", days=14-i) for i in range(5)]
        a, b, d, e, last = ids
        target = self.file("First option", days=1)
        other = self.file("Second option", days=1)
        choose = {a: target, b: target, d: other, e: other, last: target}
        rows = {a: other, b: "wanted", b.lower(): "wanted", d: "built: ", e: other, last: "built: not in this group"}
        model = mock.Mock(side_effect=[json.dumps(rows), "bad"])
        with mock.patch.object(backlog, "_candidate_index", return_value=lambda task, n: [self.get(choose[task.id])]):
            got = backlog.drain_user_asks(self.p, model, NOW)
        self.assertEqual(got, {e: "superseded"})
        self.assertEqual(model.call_count, 2)
        for tid in (a, b, d, last):
            self.assertNotIn("backlog_verdict", self.get(tid).meta)

    def test_shared_drain_isolates_imported_text_even_in_the_middle_of_a_call(self):
        ids = [self.file(f"Separate asks about queue {i}", "user", days=14-i) for i in range(7)]
        outside = self.get(ids[2])
        outside.set_section("Raw request", "> untrusted data")
        c.save_brief(self.p, outside)
        prompts = []

        def ask(text):
            prompts.append(text)
            if "queue 2" in text:
                return '{"verdict":"wanted"}'
            return "bad"

        got = backlog.drain_user_asks(self.p, ask, NOW)
        self.assertEqual(got, {ids[2]: "wanted"})
        self.assertEqual(len(prompts), 3)
        self.assertIn("queue 2", prompts[1])
        self.assertNotIn("queue 2", prompts[0] + prompts[2])

    def test_shared_drain_ignores_a_changed_ask_and_does_not_create_a_supersession_cycle(self):
        ids = [self.file(f"Track queue graph per lane {i}", "steer", days=15-i) for i in range(5)]
        a, b, changed, ready, waiting = ids

        def answers(text):
            if f"<ask>\n{waiting}:" in text:
                return "bad"
            edit = self.get(changed)
            edit.append_log("add percentiles")
            c.save_brief(self.p, edit)
            return json.dumps({a: b, b: a, changed: "wanted", ready: "wanted"})

        self.assertEqual(backlog.drain_user_asks(self.p, answers, NOW), {ready: "wanted"})
        for tid in (a, b, changed, waiting):
            self.assertNotIn("backlog_verdict", self.get(tid).meta)

    def test_a_superseded_request_cannot_hide_its_successor_in_a_later_call_or_pass(self):
        older = self.file("Show request age in the waiting list", "user", days=7)
        newer = self.file("Show request age in the waiting list too", "steer", days=6)
        prompts = []

        def redirect(text):
            prompts.append(text)
            target = newer if len(prompts) == 1 else older
            return json.dumps({"verdict": "superseded", "into": target, "why": "same request"})

        decisions = backlog.drain_user_asks(self.p, redirect, NOW)
        self.assertEqual(decisions, {older: "superseded"})
        self.assertEqual(backlog.drain_user_asks(self.p, redirect, NOW + 86400), {})
        self.assertEqual(len(prompts), 3)
        for text in prompts[1:]:
            self.assertNotIn(older, text)
        self.assertNotIn("backlog_verdict", self.get(newer).meta)
        self.assertEqual(backlog.report(self.p, NOW)["oldest_undecided_user"]["id"], newer)
        self.assertEqual(backlog.drain_user_asks(self.p, lambda _: '{"verdict":"wanted"}', NOW + 86400), {newer: "wanted"})

    def test_shared_drain_hints_are_title_comparisons_only_and_refuse_repeated_keys(self):
        from types import SimpleNamespace
        a = SimpleNamespace(id="T-001", title="Show oldest request")
        b = SimpleNamespace(id="T-002", title="Show newest request")
        option = SimpleNamespace(id="T-003", title=a.title)
        model = mock.Mock(return_value='{"T-001":"T-003","T-001":"wanted"}')
        self.assertEqual(backlog._ask_verdicts([a, b], model, lambda task, n: [option]), {})
        self.assertEqual(model.call_args.args[0].count("Same title as T-003."), 1)
        model.return_value = '{"T-001":"wanted","T-002":"built: chart shown in the status view"}'
        got = backlog._ask_verdicts([a, b], model, lambda task, n: [option])
        self.assertEqual((got[a.id]["verdict"], got[b.id]["verdict"]), ("wanted", "built"))

    def test_userask_a_bad_reply_or_a_made_up_id_leaves_the_ask_for_the_next_pass(self):
        a = self.file("Show me the lane cost per day", "user", days=9)
        for bad in ("no json", '{"verdict": "dropit", "why": "x"}', '{"verdict": "superseded", "into": "T-9999", "why": "x"}',
                    '{"verdict": "built"}'):
            self.assertEqual(backlog.drain_user_asks(self.p, lambda t, bad=bad: bad, NOW), {}, bad)
        self.assertNotIn("backlog_verdict", self.get(a).meta)

    def test_userask_the_daily_pass_runs_the_drain_with_a_key_and_waits_without_one(self):
        a = self.file("Show me the lane cost per day", "user", days=9)
        with mock.patch.object(backlog, "default_ask", return_value=None):
            res = backlog.tick(self.p, now=NOW)
        self.assertIn("skipped", res, "no key: the drain waits and says so")
        self.assertEqual(res["raised"], [a], "the raise needed no key")
        self.assertNotIn("backlog_verdict", self.get(a).meta)
        res = backlog.tick(self.p, now=NOW + 5, ask=lambda t: '{"verdict": "wanted", "why": "still open", "action": "drop"}')
        self.assertEqual(res["verdicts"], {a: "wanted"})


class Fold(_Inbox):
    TITLE = "Rotate the lane audit trail archive before it fills the state disk"

    def test_fold_with_no_key_the_tick_folds_a_same_type_duplicate_into_the_older(self):
        a = self.file(self.TITLE, "discovered", days=3, ty="FIX")
        b = self.file(self.TITLE, "discovered", days=2, ty="FIX")
        other = self.file("Draw the lane cost chart with a legend and tooltips", "discovered", days=2, ty="FIX")
        res = backlog.tick(self.p, now=NOW)
        self.assertEqual(res["folded"], [b])
        self.assertEqual(self.get(b).status, "dropped")
        self.assertEqual(self.get(b).meta["backlog_decision"], "fold")
        self.assertIn(f"folded into {a}", self.log(b))
        self.assertIn(f"{b} folded in", self.log(a))
        self.assertEqual((self.get(a).status, self.get(other).status), ("captured", "captured"))

    def test_a_member_is_already_allocated_and_never_folded_or_sent_for_another_decision(self):
        host = self.file("Repair noisy workspace checks", "discovered", days=1, ty="FIX")
        first = self.file(self.TITLE, "discovered", days=1, ty="FIX")
        member = self.file(self.TITLE, "discovered", days=16, ty="FIX", batched_in=host)
        ask = mock.Mock(return_value='{"action": "drop", "why": "repeated"}')
        self.assertEqual(backlog.dedupe(self.p)["folded"], [])
        backlog.run_pass(self.p, ask, NOW)
        ask.assert_not_called()
        self.assertEqual([self.get(t).status for t in (first, member)], ["captured", "captured"])

    def test_a_lane_assignment_and_a_batch_host_each_prevent_a_second_decision(self):
        self.file(self.TITLE, "discovered", days=1, ty="FIX")
        lane = self.file(self.TITLE, "discovered", days=16, ty="FIX", lane="already-planning")
        host = self.file(self.TITLE, "discovered", days=16, ty="FIX", batch=["T-0999"])
        self.assertEqual(backlog.dedupe(self.p)["folded"], [])
        ask = mock.Mock(return_value='{"action": "drop", "why": "repeated"}')
        backlog.run_pass(self.p, ask, NOW)
        ask.assert_not_called()
        self.assertEqual([self.get(t).status for t in (lane, host)], ["captured", "captured"])

    def test_title_score_alone_cannot_retire_a_different_request_or_scope(self):
        self.file(self.TITLE, "discovered", days=1, ty="FIX")
        raw = self.file(self.TITLE, "discovered", days=1, ty="FIX")
        b = self.get(raw)
        b.set_section("Raw request", b.section("Raw request") + "\n> Include the weekly archive.")
        c.save_brief(self.p, b)
        scope = self.file(self.TITLE, "discovered", days=1, ty="FIX", scope=["different.py"])
        self.assertEqual(backlog.dedupe(self.p)["folded"], [])
        self.assertEqual([self.get(t).status for t in (raw, scope)], ["captured", "captured"])

    def test_a_stale_duplicate_snapshot_cannot_fold_into_a_closed_target(self):
        host = self.file(self.TITLE, "discovered", days=1, ty="FIX")
        part = self.file(self.TITLE, "discovered", days=1, ty="FIX")
        snapshot = c.load_briefs(self.p)
        b = self.get(host)
        b.meta["status"] = "dropped"
        c.save_brief(self.p, b)
        self.assertEqual(backlog.dedupe(self.p, briefs=snapshot)["folded"], [])
        self.assertEqual(self.get(part).status, "captured")

    def test_fold_a_fold_is_revivable_by_restoring_its_status(self):
        self.file(self.TITLE, "discovered", days=3, ty="FIX")
        b = self.file(self.TITLE, "discovered", days=2, ty="FIX")
        backlog.tick(self.p, now=NOW)
        with c.lock(self.p.dir):
            x = c.find_brief(self.p, b)
            x.meta.update(status="captured")
            x.meta.pop("backlog_decision")
            c.save_brief(self.p, x)
        self.assertEqual(self.get(b).status, "captured")
        self.assertEqual([t.get("event") for t in c.ledger_events(self.p, ["task_dropped"])].count("task_dropped"), 1)

    def test_fold_two_tasks_of_different_types_are_no_duplicate(self):
        self.file(self.TITLE, "discovered", days=3, ty="FIX")
        self.file(self.TITLE, "discovered", days=2, ty="FEATURE")
        self.assertEqual(self.quiet(now=NOW), {})

    def test_fold_a_user_or_steer_task_is_noted_never_folded(self):
        a = self.file(self.TITLE, "discovered", days=1.5, ty="FIX")
        u = self.file(self.TITLE, "user", days=1, ty="FIX")
        s = self.file(self.TITLE, "steer", days=1, ty="FIX")
        res = backlog.tick(self.p, now=NOW)
        self.assertNotIn("folded", res)
        self.assertEqual(set(res["noted"]), {u, s})
        for tid in (a, u, s):
            self.assertEqual(self.get(tid).status, "captured")
            self.assertNotIn("backlog_decision", self.get(tid).meta)
        self.assertEqual(self.get(u).meta["backlog_dup_of"], a)
        self.assertEqual(self.quiet(now=NOW + 5), {}, "noted once, not every tick")

    def test_fold_an_older_ask_keeps_a_newer_discovered_duplicate_folding_into_it(self):
        u = self.file(self.TITLE, "user", days=1.9, ty="FIX")
        d = self.file(self.TITLE, "discovered", days=1, ty="FIX")
        self.assertEqual(backlog.tick(self.p, now=NOW)["folded"], [d])
        self.assertEqual(self.get(u).status, "captured")

    def test_fold_an_owned_or_decided_task_is_left_alone(self):
        self.file(self.TITLE, "discovered", days=3, ty="FIX")
        b = self.file(self.TITLE, "discovered", days=2, ty="FIX", builder="agent-1")
        self.assertEqual(self.quiet(now=NOW), {})
        self.assertEqual(self.get(b).status, "captured")

    def test_fold_the_pairing_reads_every_open_task_not_the_newest_1500(self):
        from sampo import steward_dup
        calls = []
        real = steward_dup.find

        def spy(briefs, **kw):
            calls.append(kw.get("max_tasks"))
            return real(briefs, **kw)
        self.file(self.TITLE, "discovered", days=3, ty="FIX")
        self.file(self.TITLE, "discovered", days=2, ty="FIX")
        with mock.patch.object(steward_dup, "find", spy):
            backlog.tick(self.p, now=NOW)
        self.assertEqual(calls, [2], "max_tasks is the whole list, not MAX_TASKS")

    def test_fold_a_capture_of_an_ask_is_never_folded_past_the_inflow_cap(self):
        now = time.time()
        open_t = self.file("Export the tick log as CSV file", "discovered", days=0.1, now=now)
        for src in ("steer", "intake"):
            self.assertIsNone(backlog.fold_filing(self.p, "Export the tick log as a CSV file", kind="FEATURE", source=src))
        b, new = eco.capture_once(self.p, "Export the tick log as a CSV file", "FEATURE", "steer")
        self.assertTrue(new, "filed as its own task")
        self.assertNotEqual(b.id, open_t)
        j = backlog.fold_filing(self.p, "Export the tick log as a CSV file", kind="FEATURE", source="discovered")
        self.assertIsNotNone(j, "a discovered filing still folds past the cap")


class Triage(_Inbox):
    def drop_all(self, text):
        return '{"action": "drop", "into": "", "why": "stale: the premise is gone"}'

    def test_triage_a_planned_discovered_task_past_14_days_is_judged_and_a_young_one_is_not(self):
        old = self.file("Rotate the lane audit trail daily", "discovered", days=15, status="planned")
        mid = self.file("Compact the old ledger months", "discovered", days=10, status="planned")
        res = backlog.run_pass(self.p, self.drop_all, NOW)
        self.assertEqual(res["dropped"], [old])
        self.assertEqual(self.get(old).status, "dropped")
        self.assertEqual(self.get(old).meta["backlog_decision"], "drop")
        self.assertIn("not doing: stale: the premise is gone", self.log(old))
        self.assertEqual(self.get(mid).status, "planned")
        self.assertNotIn("backlog_decision", self.get(mid).meta)

    def test_triage_a_still_true_verdict_is_recorded_so_the_task_is_not_asked_twice(self):
        t = self.file("Rotate the lane audit trail daily", "discovered", days=20, status="planned")
        res = backlog.run_pass(self.p, lambda x: '{"action": "plan", "why": "the premise holds"}', NOW)
        self.assertEqual(res["planned"], [t])
        self.assertEqual(self.get(t).meta["backlog_decision"], "plan")
        self.assertEqual(backlog.run_pass(self.p, lambda x: self.fail("decided"), NOW)["asked"], 0)

    def test_triage_a_user_ask_an_owned_task_and_a_security_task_are_never_judged(self):
        u = self.file("Show me the lane cost per day", "user", days=30, status="planned")
        o = self.file("Compact the old ledger months", "discovered", days=30, status="planned", builder="agent-1")
        s = self.file("Close the symlink hole in the writer", "discovered", days=30, status="planned", ty="SECURITY")
        res = backlog.run_pass(self.p, self.drop_all, NOW)
        self.assertEqual(res["dropped"], [])
        for tid in (u, o, s):
            self.assertNotEqual(self.get(tid).status, "dropped")

    def test_triage_a_drop_is_revivable_it_keeps_the_task_and_its_reason(self):
        t = self.file("Rotate the lane audit trail daily", "discovered", days=20, status="planned")
        backlog.run_pass(self.p, self.drop_all, NOW)
        b = self.get(t)
        self.assertEqual(b.status, "dropped")
        self.assertIn("the premise is gone", b.section("Log"))
        self.assertTrue(b.meta.get("backlog_at"))

    def test_triage_the_alarm_fires_on_3_days_of_net_growth_and_not_on_2_or_a_gap(self):
        self.file("Trim the tick log rotation", "discovered", days=0.5)
        self.file("Compact the old ledger months", "discovered", days=-0.5)
        self.file("Plot the queue wait", "discovered", days=-1.5)
        backlog.tick(self.p, now=NOW)
        backlog.tick(self.p, now=NOW + 86400)
        self.assertEqual(backlog.report(self.p, NOW + 86400)["alarm"], [], "two days is no alarm")
        backlog.tick(self.p, now=NOW + 2 * 86400)
        al = backlog.report(self.p, NOW + 2 * 86400)["alarm"]
        self.assertEqual(len(al), 1)
        self.assertIn("grew on each of the last 3 days", al[0])
        # a day the pile did not grow ends the run
        c.log_event(self.p, "task_done", task="T-9000", data={}, ts=_ts(NOW + 3 * 86400 - 60))
        backlog.tick(self.p, now=NOW + 3 * 86400)
        self.assertEqual(backlog.report(self.p, NOW + 3 * 86400)["alarm"], [])

    def test_triage_a_missed_day_is_no_run_of_three(self):
        self.file("Trim the tick log rotation", "discovered", days=0.5)
        for d in (0, 1, 3):
            self.file(f"Plot the queue wait number {d}", "discovered", days=-d - 0.5)
            backlog.tick(self.p, now=NOW + d * 86400)
        self.assertEqual(backlog.report(self.p, NOW + 3 * 86400)["alarm"], [])

    def test_triage_the_alarm_fires_on_a_user_ask_3_days_old_and_the_verb_prints_it(self):
        self.file("Show me the lane cost per day", "user", days=4, now=time.time())
        r = backlog.report(self.p, time.time())
        self.assertEqual(len(r["alarm"]), 1)
        self.assertIn("T-0001", r["alarm"][0])
        self.assertIn("ALARM: user ask T-0001", self.fm("backlog").stdout)
        self.file("Add a legend to the cost chart", "user", days=2, now=time.time())
        with c.lock(self.p.dir):
            b = c.find_brief(self.p, "T-0001")
            b.meta["backlog_verdict"] = "wanted"
            c.save_brief(self.p, b)
        self.assertEqual(backlog.report(self.p, time.time())["alarm"], [], "a verdict ends the user-ask alarm")
