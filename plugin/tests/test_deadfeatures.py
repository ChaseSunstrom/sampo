"""T-5710: a feature that declared a real-use signal, landed 7 or more days ago and shows no real use in the last 14 days is
one 'Wire or retire: X' capture a day, worst first; a used feature is silent; a calling card counts only its real calls,
and a calling card counts only its real calls: a row whose via is bench or test is not real, and a row with no via is unknown, so not real either."""
import json
import os
import time
from unittest import mock

from test_outcomes import Base  # first: it puts plugin/lib on the path

from sampo import core as c
from sampo import callcards
from sampo import deadfeatures as d


class Dead(Base):
    def feature(self, signal, days=9):
        tid = self.done("Add the widget", "FEATURE", "true", "--outcome", signal)
        self.age(tid, days)
        return tid

    def briefs(self):
        return c.load_briefs(self.p)

    def hit(self, extra=()):
        return d.hit(self.p, self.briefs(), time.time(), extra)

    def test_selfcheck_never_reads_the_archive_without_an_eligible_signal(self):
        self.feature("file:widget.out", days=2)
        briefs = self.briefs()
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("no eligible feature")):
            self.assertIsNone(d.hit(self.p, briefs, time.time()))

    def test_selfcheck_shares_one_archive_read_for_daily_limit_and_duplicate_check(self):
        tid = self.feature("file:widget.out")
        briefs = self.briefs()
        with mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as reads:
            self.assertIn(tid, d.hit(self.p, briefs, time.time()))
        reads.assert_called_once_with(self.p, include_archive=True)

    def test_todays_filing_stops_the_automatic_check_but_keeps_other_suggestions_visible(self):
        tid = self.feature("file:widget.out")
        self.fm("capture", "Wire or retire: T-9999 Other task", "--source", "discovered")
        briefs = self.briefs()
        with mock.patch.object(d, "_declared", side_effect=AssertionError("already filed")):
            self.assertIsNone(d.hit(self.p, briefs, time.time()))
        self.assertEqual([r["task"] for r in d.dead_rows(self.p, briefs, time.time())], [tid])

    def test_a_silent_feature_gets_one_wire_or_retire_capture(self):
        tid = self.feature("file:widget.out")
        hit = self.hit()
        self.assertIsNotNone(hit)
        self.assertIn(tid, hit)
        self.assertEqual(hit.action[1:4], ["capture", "--source", "discovered"])
        self.assertTrue(hit.action[-1].startswith(f"Wire or retire: {tid} "))

    def test_a_used_feature_is_silent(self):
        self.feature("file:widget.out")
        with open(os.path.join(self.repo, "widget.out"), "w") as f:
            f.write("x\n")
        self.assertIsNone(self.hit())

    def test_a_young_feature_is_not_judged(self):
        self.feature("file:widget.out", days=3)
        self.assertIsNone(self.hit())

    def test_a_signal_that_cannot_be_read_is_never_called_dead(self):
        self.feature("gibberish")
        self.assertIsNone(self.hit())

    def test_one_filing_a_day_and_a_filed_feature_is_not_filed_again(self):
        tid = self.feature("file:widget.out")
        self.fm("capture", f"Wire or retire: {tid} Add the widget: no real use in 14 days", "--source", "discovered")
        self.assertEqual(d.dead_rows(self.p, self.briefs(), time.time()), [])
        self.assertIsNone(self.hit())

    def test_the_oldest_silent_feature_is_named_first(self):
        newer = self.feature("file:a.out", days=9)
        oldest = self.feature("file:b.out", days=20)
        rows = d.dead_rows(self.p, self.briefs(), time.time())
        self.assertEqual([r["task"] for r in rows], [oldest, newer])
        self.assertIn(oldest, self.hit())

    def test_rank_orders_by_age_then_per_turn_cost_then_task(self):
        rows = [{"task": "T-0002", "age_days": 9, "cost": None}, {"task": "T-0003", "age_days": 9, "cost": 4000},
                {"task": "T-0001", "age_days": 20, "cost": None}, {"task": "T-0004", "age_days": 9, "cost": None}]
        self.assertEqual([r["task"] for r in d.rank(rows)], ["T-0003", "T-0001", "T-0002", "T-0004"])

    def test_three_hundred_silent_features_still_make_one_hit(self):
        extra = [(f"seed:x{i}", f"feature {i}", "file:nope.out", c.iso(time.time() - 9 * 86400)) for i in range(300)]
        hit = self.hit(extra)
        self.assertIsNotNone(hit)
        self.assertIn("300 silent in all", hit)
        self.assertEqual(len(hit.action), 5)

    def test_a_card_counts_only_its_real_calls_by_via(self):
        now = time.time()
        path = callcards.calls_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)

        def row(at, via=None):
            r = {"at": at, "card": "x", "class": "x", "seconds": 1, "cached": False}
            if via is not None:
                r["via"] = via  # T-5613's row key: cli, smith, harness, bench, test, mcp
            return r

        old = c.iso(now - 2 * 86400)
        rows = [row(old, "bench"), row(old, "test"), row(old, "cli"), row(old, "mcp"), row(old)]
        with open(path, "w") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + "\n")
            f.write("{not json\n")  # a torn line is skipped
            f.write(json.dumps(row(c.iso(now - 30 * 86400), "cli")) + "\n")  # outside the 14-day window
        since = c.iso(now - d.DEAD_DAYS * d.DAY)
        # cli and mcp are real; bench and test are not; a row with no via is unknown, so not real either
        self.assertEqual(d.real_card_calls(since), 2)

    def test_a_call_through_record_call_carries_its_via_and_only_a_real_one_counts(self):
        """T-5613 made _record_call write a via (cli unless the process names itself): a plain call is real, a call under
        SAMPO_CARD_ORIGIN=test or bench is not, and a row with no via (an old one) is unknown, so not real."""
        path = callcards.calls_path()
        since = c.iso(time.time() - d.DEAD_DAYS * d.DAY)
        env = {k: v for k, v in os.environ.items() if k not in ("SAMPO_CARD_ORIGIN", "FOREMAN_CARD_ORIGIN")}
        with mock.patch.dict(os.environ, env, clear=True):
            callcards._record_call("x", {"status": "applied", "cached": False}, 1.0)
        with open(path) as f:
            self.assertEqual([json.loads(line)["via"] for line in f], ["cli"])
        self.assertEqual(d.real_card_calls(since), 1)
        for origin in ("test", "bench"):
            with mock.patch.dict(os.environ, {"SAMPO_CARD_ORIGIN": origin}):
                callcards._record_call("x", {"status": "applied", "cached": False}, 1.0)
        self.assertEqual(d.real_card_calls(since), 1)  # the test and bench rows added none
        with open(path, "a") as f:
            f.write(json.dumps({"at": c.now(), "card": "x", "class": "pass", "seconds": 1, "cached": False}) + "\n")
        self.assertEqual(d.real_card_calls(since), 1)  # no via: unknown

    def test_the_hit_names_the_window_it_judged_for_a_young_feature(self):
        self.feature("file:widget.out", days=9)
        hit = self.hit()
        self.assertIn("no real use in 9 days", hit)
        self.assertIn("no real use in 9 days", hit.action[-1])
        self.assertNotIn("14 days", hit.action[-1])

    def test_an_old_feature_is_judged_over_the_fourteen_day_window(self):
        self.feature("file:widget.out", days=20)
        hit = self.hit()
        self.assertIn("no real use in 14 days", hit)
        self.assertIn("no real use in 14 days", hit.action[-1])

    def test_an_archived_filing_is_not_filed_again(self):
        tid = self.feature("file:widget.out")
        self.fm("capture", f"Wire or retire: {tid} Add the widget: no real use in 14 days", "--source", "discovered")
        filed = [b for b in self.briefs() if str(b.title).startswith(d.FILED)]
        self.assertEqual(len(filed), 1)
        folder = os.path.join(self.p.dir, "archive", "2026-11")
        os.makedirs(folder, exist_ok=True)
        os.replace(filed[0].path, os.path.join(folder, os.path.basename(filed[0].path)))
        self.assertEqual(d.dead_rows(self.p, self.briefs(), time.time()), [])  # the filing still counts, archived or not
        self.assertIsNone(self.hit())

    def test_the_call_cards_feature_is_judged_on_its_real_calls(self):
        now = time.time()
        seed = (d.CARD_ID, "call cards are run on a real task", "verb:card", c.iso(now - 9 * 86400))
        self.assertIn(d.CARD_ID, [r["task"] for r in d.dead_rows(self.p, self.briefs(), now, [seed])])
        path = callcards.calls_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(json.dumps({"at": c.iso(now - 86400), "card": "x", "class": "x", "seconds": 1,
                                "cached": False, "via": "cli"}) + "\n")
        self.assertNotIn(d.CARD_ID, [r["task"] for r in d.dead_rows(self.p, self.briefs(), now, [seed])])

    def test_selfcheck_files_one_wire_or_retire_capture_and_is_silent_for_a_used_feature(self):
        from sampo import selfcheck
        self.assertIn(selfcheck.dead_feature, selfcheck.CHECKS)
        tid = self.feature("file:widget.out")
        spawned = []

        def spawn(p, argv):
            spawned.append(argv)
            return 1

        out = selfcheck.act(self.p, self.briefs(), time.time(), checks=(selfcheck.dead_feature,), spawn=spawn,
                            tell=lambda p, text: None)
        self.assertEqual([k for k, kind, _ in out], ["dead_feature"])
        self.assertEqual(len(spawned), 1)
        self.assertEqual(spawned[0][1:4], ["capture", "--source", "discovered"])
        self.assertIn(f"Wire or retire: {tid}", spawned[0][-1])
        with open(os.path.join(self.repo, "widget.out"), "w") as f:
            f.write("x\n")
        self.assertEqual(selfcheck.act(self.p, self.briefs(), time.time(), checks=(selfcheck.dead_feature,),
                                       spawn=spawn, tell=lambda p, text: None), [])


class CanaryUse(Base):
    """A detached session check leaves no Bash row for the drift canary's verb:canary signal (T-14778)."""

    def run_check(self, key, *, absent=False, cli_run=False, marker=""):
        from types import SimpleNamespace
        from sampo import cli, eco
        answers = {f["diff"]: f["expect"] for f in eco.JUDGE_FIXTURES}
        with (mock.patch.dict(os.environ, FOREMAN_HOME=self.repo, FOREMAN_STATE=c.state_dir(), _SAMPO_CANARY_START=marker),
              mock.patch.object(eco, "claude_version", return_value="2.1.0"),
              mock.patch.object(eco, "judge_keys", return_value={"prompt": key}),
              mock.patch.object(eco, "lens_judge", lambda lens: lambda diff: None if absent else answers[diff]),
              mock.patch.object(cli, "out") as out):
            if not cli_run:
                return eco.canary(if_changed=True, session_start=True)["ran"]
            self.assertEqual(eco.cmd_canary(SimpleNamespace(if_changed=True)), 0)
        return out.call_args.args[1]["ran"]

    def test_a_cli_call_cannot_claim_hook_credit_from_the_environment(self):
        self.assertFalse(self.run_check("first", cli_run=True))
        self.assertTrue(self.run_check("next", cli_run=True, marker="1"))
        self.assertFalse(any(e.get("kind") == "judge_canary" for e in c.global_events("")))

    def test_only_completed_session_checks_count_once_in_the_home_project(self):
        from sampo import outcomes
        tid = self.done("Check the judges", "FEATURE", "true", "--outcome", "verb:canary")
        self.age(tid, 9)
        self.assertFalse(self.run_check("first"))
        self.assertFalse(self.run_check("first"))
        self.assertFalse(self.run_check("next", absent=True))
        self.assertTrue(self.run_check("other", cli_run=True))  # a direct CLI call has its own Bash accounting
        self.assertIn(tid, d.hit(self.p, c.load_briefs(self.p), time.time()))
        self.assertTrue(self.run_check("last"))
        self.assertFalse(self.run_check("last"))
        self.assertIsNone(d.hit(self.p, c.load_briefs(self.p), time.time()))
        self.assertEqual({r["task"]: r["status"] for r in outcomes._evaluate(self.p)}[tid], "fired")
        rows = [e for e in c.global_events("") if e["kind"] == "judge_canary"]
        self.assertEqual(len(rows), 1)
        row, = rows
        self.assertEqual(set(row), {"ts", "kind", "project"})
        self.assertEqual(outcomes.used_counts(rows, self.p.slug)["verb:canary"], [(None, row["ts"])])
        self.assertFalse(outcomes.used_counts(rows, "elsewhere"))
        for e in (dict(row, project="elsewhere"), dict(row, agent_type="sampo:builder"),
                  dict(row, ts=c.iso(time.time() - 20 * 86400))):
            self.assertEqual(outcomes._fired(self.p, "verb", "canary", c.iso(time.time() - 9 * 86400),
                                             [e], self.p.slug), "silent")
        self.assertEqual(outcomes._fired(self.p, "verb", "canary other", "", rows, self.p.slug), "silent")

    def test_builder_and_worker_starts_still_run_the_check_without_claiming_use(self):
        from sampo import hooks
        from types import SimpleNamespace
        for pl, worker, lane in (({}, "", True), ({"agent_type": "sampo:builder"}, "", False),
                                 ({"agent_id": "child"}, "", False), ({}, "worker", False),
                                 ({"transcript_path": "/p/subagents/agent-id.jsonl"}, "", False), ({}, "", False)):
            with (self.subTest(payload=pl, worker=worker, lane=lane),
                  mock.patch.dict(os.environ, FOREMAN_WORKER_OF=worker, _SAMPO_CANARY_START="1"),
                  mock.patch.object(hooks, "subprocess") as sub):
                hooks._spawn_canary(SimpleNamespace(root=self.repo, lane=lane), pl)
                sub.Popen.assert_called_once()
                argv, = sub.Popen.call_args.args
                kwargs = sub.Popen.call_args.kwargs
                self.assertTrue(kwargs["start_new_session"])
                self.assertFalse("_SAMPO_CANARY_START" in kwargs.get("env", os.environ))
                if pl or worker or lane:
                    self.assertEqual(argv[1:], ["canary", "--if-changed"])
                else:
                    self.assertEqual(argv[1:3], ["-I", "-c"])
                    self.assertTrue(argv[3].endswith("eco.canary(if_changed=True, session_start=True)"))
                    self.assertEqual(argv[4:], [os.path.join(c.PLUGIN_ROOT, "lib")])

    def test_a_skipped_or_unrecorded_run_does_not_claim_use_and_reporting_is_optional(self):
        from sampo import eco
        self.run_check("first")
        with mock.patch.object(eco, "JUDGE_BUDGET_S", 0):
            self.assertFalse(self.run_check("next"))
        with mock.patch.object(eco, "_judge_mark", side_effect=c.LockTimeout("held")):
            self.assertTrue(self.run_check("next"))
        self.assertFalse(any(e.get("kind") == "judge_canary" for e in c.global_events("")))
        with mock.patch.object(c, "append_line", side_effect=OSError("read-only")):
            self.assertTrue(self.run_check("next"))
        self.assertFalse(self.run_check("next"), "an event write failure must not invalidate a judge check")
