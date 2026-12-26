"""T-10625: an urgent task whose scope is the lane pipeline (the train, lane land/verify/brief/accept/merge, the pilot, the
runner, serve) waits behind the jam it fixes: T-9594 (verify stalled, urgent) sat planned 17 h with no lane while the
runner was off, and T-10608 ranked 582nd of 589. Such a task now ranks first after the active ones in `sampo queue`,
`sampo next` and the inbox, the Next line names the oldest open one with its age and the command that starts its lane,
and its finished lane is named to `sampo lane merge --now` once that verb exists. Priority, scope and title only: no
brief body is read. No test here calls a model or the network."""
import os
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c

NOW = "2026-01-01T00:00:00Z"


def _b(id, title="a task", type="FIX", status="planned", priority="normal", scope=(), group=None, created=NOW):
    b = c.Brief.new(id, title, type, "S", scope=scope, now=created)
    b.meta["status"] = status
    b.meta["priority"] = priority
    if group:
        b.meta["group"] = group
    return b


def ids(q):
    return [b.id for b in q[0]]


class PipelineRank(unittest.TestCase):
    def test_an_urgent_task_with_a_pipeline_scope_path_leads_every_other_urgent_and_ordinary_task(self):
        briefs = [_b("T-0001", "a feature", "FEATURE"), _b("T-0002", "docs touch-up", priority="urgent"),
                  _b("T-0003", "verify stalled", priority="urgent", scope=["plugin/lib/sampo/lanes.py",
                                                                           "plugin/tests/test_postmerge.py"])]
        self.assertEqual(ids(c.order_queue(briefs)), ["T-0003", "T-0002", "T-0001"])

    def test_urgent_fast_merge_fix_is_next_without_displacing_active_work(self):
        briefs = [_b("T-0001", priority="urgent"), _b("T-0002", status="active"),
                  _b("T-0003", priority="urgent", scope=["plugin/lib/sampo/fastmerge.py"])]
        self.assertEqual(ids(c.order_queue(briefs)), ["T-0002", "T-0003", "T-0001"])

    def test_active_still_comes_first(self):
        briefs = [_b("T-0001", scope=["plugin/lib/sampo/train.py"], priority="urgent"),
                  _b("T-0002", status="active")]
        self.assertEqual(ids(c.order_queue(briefs)), ["T-0002", "T-0001"])

    def test_a_normal_priority_pipeline_task_and_a_non_pipeline_urgent_task_do_not_move(self):
        briefs = [_b("T-0001", "land fix", scope=["plugin/lib/sampo/train.py"]),
                  _b("T-0002", "ui tweak", "CLEAN", priority="urgent", scope=["plugin/lib/sampo/panels.py"]),
                  _b("T-0003", "other", "CLEAN")]
        self.assertFalse(c.pipeline_task(briefs[0]), "normal priority: raised by marking it urgent, not by a guess")
        self.assertFalse(c.pipeline_task(briefs[1]))
        self.assertEqual(ids(c.order_queue(briefs)), ["T-0002", "T-0003", "T-0001"], "today's order: urgent, then type")

    def test_a_scope_path_is_matched_whole_or_by_folder_and_ignores_a_symbol_suffix(self):
        for scope, want in ((["plugin/lib/sampo/train.py::land_key"], True), (["plugin/hooks/fast"], True),
                            (["plugin/tests/run.py"], True), (["plugin/bin/sampo"], True),
                            (["plugin/lib/sampo/lanepilot.py"], True), (["plugin/lib/sampo/serve.py"], True),
                            (["plugin/lib/sampo/train.pyc"], False), (["plugin/lib/sampo/panels.py"], False),
                            (["docs/map/train.md"], False), (["plugin/lib/sampo/core.py"], False)):
            self.assertEqual(c.pipeline_task(_b("T-0001", priority="urgent", scope=scope)), want, scope)

    def test_the_lanes_own_pipeline_files_are_all_pipeline_task_paths(self):
        from sampo import train
        for path in train.PIPELINE_PATHS:  # one list never drifts from the train's own
            self.assertTrue(c.pipeline_task(_b("T-0001", priority="urgent", scope=[path.rstrip("/") + ("/x" if path.endswith("/") else "")])), path)

    def test_with_no_scope_the_title_names_the_pipeline(self):
        for title, want in (("An urgent pipeline-defect task waits behind the jam", True), ("The train bisect loops", True),
                            ("lane land refuses a clean lane", True), ("sampo lane verify stalls", True),
                            ("The runner is off", True), ("The pilot never reviews", True), ("serve restarts twice", True),
                            ("lane merge --now", True), ("Rename a panel", False), ("Constrain a variable", False),
                            ("Observe the deserver", False)):
            self.assertEqual(c.pipeline_task(_b("T-0001", title, priority="urgent")), want, title)

    def test_a_scope_that_names_other_files_is_not_overridden_by_its_title(self):
        self.assertFalse(c.pipeline_task(_b("T-0001", "train the model", priority="urgent", scope=["plugin/lib/sampo/panels.py"])))

    def test_the_oldest_of_two_urgent_pipeline_tasks_goes_first_and_a_group_keeps_its_order(self):
        old = _b("T-0005", "verify stalled", priority="urgent", scope=["plugin/lib/sampo/lanes.py"], created="2026-01-01T00:00:00Z")
        new = _b("T-0002", "land hangs", priority="urgent", scope=["plugin/lib/sampo/train.py"], created="2026-01-02T00:00:00Z")
        plain = _b("T-0003", "a fix", group="g")
        mate = _b("T-0004", "a fix too", group="g")
        got = ids(c.order_queue([plain, mate, new, old]))
        self.assertEqual(got[:2], ["T-0005", "T-0002"], "the pipeline pair leads, the older first")
        self.assertEqual(got[2:], ["T-0003", "T-0004"], "the group's follow-on order is kept")

    def test_a_pipeline_task_interrupts_a_group_that_would_keep_its_members_together(self):
        first = _b("T-0001", "a fix", group="g")
        mate = _b("T-0002", "a fix too", group="g")
        late = _b("T-0003", "land hangs", priority="urgent", scope=["plugin/lib/sampo/train.py"])
        self.assertEqual(ids(c.order_queue([first, mate, late])), ["T-0003", "T-0001", "T-0002"])

    def test_a_dependency_still_comes_before_the_pipeline_task_that_waits_on_it(self):
        base = _b("T-0001", "groundwork", "CLEAN")
        top = _b("T-0002", "land hangs", priority="urgent", scope=["plugin/lib/sampo/train.py"])
        top.meta["depends_on"] = ["T-0001"]
        self.assertEqual(ids(c.order_queue([top, base])), ["T-0001", "T-0002"])

    def test_the_inbox_ranks_it_first_too(self):
        briefs = [_b("T-0001", "a feature", "FEATURE", status="captured"),
                  _b("T-0002", "ui", "CLEAN", status="captured", priority="urgent"),
                  _b("T-0003", "a fix", status="captured", priority="urgent", scope=["plugin/lib/sampo/lanes.py"]),
                  _b("T-0004", "a pipeline note", status="captured", scope=["plugin/lib/sampo/lanes.py"])]
        got = [b.id for b in c.rank_inbox(briefs)]
        self.assertEqual(got[:2], ["T-0003", "T-0002"], "the pipeline one, then the other urgent one")
        self.assertEqual(got[2:], ["T-0004", "T-0001"], "a normal-priority pipeline task keeps its type place (FIX, FEATURE)")


class _Fixture(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def make(self, title, type="FIX"):
        return self.fm_json("task", "new", title, "--type", type, "--tier", "S", "--ac", "ok :: true", "--step", "a")["id"]

    def briefs(self, **by_id):
        """The project's briefs with in-memory changes: by_id {id: {meta key: value}}."""
        out = c.load_briefs(self.p)
        for b in out:
            b.meta.update(by_id.get(b.id, {}))
        return out

    @staticmethod
    def hours_ago(h):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - h * 3600))

    def nxt(self, briefs):
        return c.next_for(self.p, briefs, checks=False)


class PipelineNext(_Fixture):
    URGENT = {"priority": "urgent", "scope": ["plugin/lib/sampo/lanes.py"]}

    def test_the_line_names_the_oldest_open_urgent_pipeline_task_with_its_age_and_the_command_that_starts_its_lane(self):
        a, b_, plain = self.make("verify stalled"), self.make("land hangs"), self.make("a plain fix")
        got = self.briefs(**{a: dict(self.URGENT, created=self.hours_ago(17)), b_: dict(self.URGENT, created=self.hours_ago(3))})
        pick, _, action = self.nxt(got)
        self.assertEqual(pick.id, a, "the queue's pick is that task too")
        self.assertIn(f"urgent pipeline task {a}", action)
        self.assertIn("17 h", action)
        self.assertIn(f"sampo lane new {a}", action)
        self.assertNotIn(f"urgent pipeline task {b_}", action, "only the oldest is named")
        self.assertNotIn(plain + " (", action)

    def test_idle_the_line_leads_a_finished_lane_waiting_on_a_merge(self):
        from sampo import lanes as slanes
        a = self.make("verify stalled")
        got = self.briefs(**{a: dict(self.URGENT, created=self.hours_ago(5))})
        with mock.patch.object(slanes, "awaiting_merge", return_value=["T-0099"]):
            _, _, action = self.nxt(got)
        self.assertLess(action.index(f"urgent pipeline task {a}"), action.index("lane merge"), action)

    def test_with_an_active_task_the_line_follows_its_action(self):
        a, work = self.make("verify stalled"), self.make("ordinary work")
        got = self.briefs(**{a: dict(self.URGENT, created=self.hours_ago(5)), work: {"status": "active"}})
        pick, _, action = self.nxt(got)
        self.assertEqual(pick.id, work)
        self.assertGreater(action.index(f"urgent pipeline task {a}"), action.index(work), action)

    def test_an_active_task_keeps_recovery_without_a_lane_directory(self):
        from sampo import lanes
        work = self.make("ordinary work")
        other = self.make("prior work")
        for marker in ({"hand_close": True}, {"pilot_outcome": "waiting"}, {"lane": "/nowhere/lane"}, {}):
            with self.subTest(marker=marker), mock.patch.object(lanes, "recovery_line", return_value="check recovery"):
                if not marker:
                    os.makedirs(os.path.join(self.p.dir, "postmerge"), exist_ok=True)
                got = self.briefs(**{work: {"status": "active"}, other: marker})
                self.assertIn("check recovery", self.nxt(got)[2])

    def test_it_runs_with_the_runner_off_and_on(self):
        a = self.make("verify stalled")
        got = self.briefs(**{a: dict(self.URGENT, created=self.hours_ago(2))})
        for state in ("off", "on"):
            self.fm("drive", state)
            self.assertIn(f"urgent pipeline task {a}", self.nxt(got)[2], state)

    def test_only_a_free_pipeline_task_gets_a_start_command(self):
        held, other = self.make("held fix"), self.make("outside")
        for mark in ({"batched_in": other}, {"depends_on": [other]}, {"run_kept": "/pending/work"},
                     {"confirm": True}, {"hand_close": True}):
            with self.subTest(mark=mark):
                got = self.briefs(**{held: dict(self.URGENT, **mark), other: {"status": "active", "lane": "/other"}})
                self.assertEqual(c.pipeline_wait_line(got), "")
        for mark in ({"batched_in": other}, {"depends_on": [other]}):
            got = self.briefs(**{held: dict(self.URGENT, **mark), other: {"status": "done"}})
            self.assertIn(f"sampo lane new {held}", c.pipeline_wait_line(got))

    def test_absent_when_none_is_open(self):
        self.make("a plain fix")
        n = self.make("a pipeline fix, but normal priority")
        got = self.briefs(**{n: {"scope": ["plugin/lib/sampo/lanes.py"]}})
        self.assertNotIn("urgent pipeline task", self.nxt(got)[2])
        ui = self.make("an urgent ui fix")
        got = self.briefs(**{ui: {"priority": "urgent", "scope": ["plugin/lib/sampo/panels.py"]}})
        self.assertNotIn("urgent pipeline task", self.nxt(got)[2], "a non-pipeline urgent task is not named")

    def test_absent_for_one_with_a_lane_or_a_closed_or_blocked_one(self):
        lane, done, blocked = self.make("lane one"), self.make("done one"), self.make("blocked one")
        got = self.briefs(**{lane: dict(self.URGENT, builder="x", lane="/nowhere/lane"),
                             done: dict(self.URGENT, status="done"), blocked: dict(self.URGENT, status="blocked")})
        self.assertNotIn("urgent pipeline task", self.nxt(got)[2])

    def test_the_oldest_without_a_lane_is_named_when_an_older_one_has_one(self):
        held, free = self.make("held one"), self.make("free one")
        got = self.briefs(**{held: dict(self.URGENT, builder="x", lane="/nowhere/lane", created=self.hours_ago(40)),
                             free: dict(self.URGENT, created=self.hours_ago(4))})
        self.assertIn(f"urgent pipeline task {free}", self.nxt(got)[2])

    def test_an_age_past_two_days_is_in_days(self):
        a = self.make("verify stalled")
        got = self.briefs(**{a: dict(self.URGENT, created=self.hours_ago(75))})
        self.assertIn("3 d", self.nxt(got)[2])


class PipelineLand(_Fixture):
    URGENT = {"priority": "urgent", "scope": ["plugin/lib/sampo/lanes.py"]}

    def action(self, briefs, done, verb):
        from sampo import lanes as slanes
        with mock.patch.object(slanes, "awaiting_merge", return_value=done), \
                mock.patch.object(c, "merge_now_exists", return_value=verb):
            return self.nxt(briefs)[2]

    def test_a_finished_urgent_pipeline_lane_is_named_to_merge_now_with_a_why_once_the_verb_exists(self):
        a = self.make("verify stalled")
        got = self.briefs(**{a: dict(self.URGENT, status="active", lane="/nowhere/l", builder="x")})
        action = self.action(got, [a], True)
        self.assertIn(f"sampo lane merge {a} --now", action)
        self.assertIn("urgent pipeline fix", action, "a why: a train its own defect slows would hold it")
        self.assertNotIn(f"`sampo lane merge {a}`", action)

    def test_without_the_verb_it_is_named_to_the_usual_land_hint(self):
        a = self.make("verify stalled")
        got = self.briefs(**{a: dict(self.URGENT, status="active", lane="/nowhere/l", builder="x")})
        action = self.action(got, [a], False)
        self.assertIn(f"sampo lane merge {a}", action)
        self.assertNotIn("--now", action)

    def test_a_non_pipeline_finished_lane_keeps_the_usual_hint_with_the_verb(self):
        n = self.make("ordinary")
        got = self.briefs(**{n: {"status": "active", "lane": "/nowhere/l", "builder": "x"}})
        action = self.action(got, [n], True)
        self.assertIn(f"sampo lane merge {n}", action)
        self.assertNotIn("--now", action)

    def test_a_mix_names_the_pipeline_lane_to_now_and_the_rest_to_the_usual_hint(self):
        a, n, m = self.make("verify stalled"), self.make("ordinary"), self.make("ordinary two")
        held = {"status": "active", "lane": "/nowhere/l", "builder": "x"}
        got = self.briefs(**{a: dict(self.URGENT, **held), n: held, m: held})
        action = self.action(got, [a, n, m], True)
        self.assertIn(f"sampo lane merge {a} --now", action)
        self.assertIn("sampo lane land (2 lanes", action, "the other two are the usual land")
        self.assertEqual(action.count("--now"), 1)

    def test_the_verb_check_reads_the_lane_parser_and_never_raises(self):
        self.assertIsInstance(c.merge_now_exists(), bool)

    def test_ranking_600_briefs_reads_no_body_and_costs_under_50_ms(self):
        def stub(i):
            m = {"id": f"T-{i:04d}", "type": "FIX", "status": "planned", "priority": "urgent" if i % 3 == 0 else "normal",
                 "scope": ["plugin/lib/sampo/lanes.py"] if i % 6 == 0 else ["plugin/lib/sampo/panels.py"], "created": NOW}
            return c.Brief(m, None, f"# task {i}\n", None, path="/nonexistent/brief.md")  # a body read would raise
        briefs = [stub(i) for i in range(600)]
        t0 = time.perf_counter()
        flags = [c.pipeline_task(b) for b in briefs]
        extra = time.perf_counter() - t0
        self.assertEqual(sum(flags), 100)
        self.assertLess(extra, 0.05, f"the predicate cost {extra * 1000:.1f} ms for 600 briefs")
        got = c.order_queue(briefs)[0]
        self.assertEqual(len(got), 600)
        self.assertTrue(all(c.pipeline_task(b) for b in got[:100]) and not any(c.pipeline_task(b) for b in got[100:]))


if __name__ == "__main__":
    unittest.main()
