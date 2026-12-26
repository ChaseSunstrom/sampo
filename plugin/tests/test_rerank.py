"""T-12182: the standing compound-value ranking. A capture gets a compound score and flag from one cheap-model call; the
daily pass re-scores the open backlog, pins the oldest urgent tasks to the top, drops flagged dups, stale and noise
tasks nobody asked for (each with its reason on its log), and the queue orders by the score within its tiers."""
import json
import os
import shlex
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import models
from sampo import rerank


def scorer_for(table):
    """A fake cloud scorer: the rows it is given, each scored from table[id] (default: a neutral ok 3)."""
    def run(rows):
        out = [dict({"id": r["id"], "score": 3, "flag": "ok", "tag": "land", "why": "neutral"}, **table.get(r["id"], {}))
               for r in rows]
        return rerank.parse_scores(json.dumps(out), {r["id"] for r in rows})
    return run


class ParseScores(ForemanTestCase):
    def test_a_model_array_is_read_and_checked_row_by_row(self):
        text = ('Here you go: [{"id": "T-1", "score": 4, "flag": "dup", "tag": "Land!", "why": "same as T-2"},'
                ' {"id": "T-2", "score": 9, "flag": "ok"}, {"id": "T-3", "score": 2, "flag": "weird"},'
                ' {"id": "T-9", "score": 5, "flag": "ok"}, {"id": "T-4", "score": "x"}]')
        got = rerank.parse_scores(text, {"T-1", "T-2", "T-3", "T-4"})
        self.assertEqual(got, {
            "T-1": {"score": 4, "flag": "dup", "tag": "land", "why": "same as T-2"},
            "T-3": {"score": 2, "flag": "ok", "tag": "other", "why": ""}})  # out-of-range, unknown id, bad score dropped

    def test_ambiguous_or_malformed_judgments_leave_other_rows_intact(self):
        rows = [{"id": "a", "score": True}, {"id": "b", "score": 1.9}, {"id": "c", "score": 4},
                {"id": "c", "score": 1, "flag": "noise", "why": "discard"}, {"id": ["d"], "score": 2},
                {"id": "d", "score": "5"}]
        self.assertEqual(rerank.parse_scores(json.dumps(rows), set("abcd")),
                         {"d": {"score": 5, "flag": "ok", "tag": "other", "why": ""}})

    def test_a_why_cannot_break_the_frontmatter(self):
        got = rerank.parse_scores('[{"id": "T-1", "score": 3, "why": "[x] #1 true"}]', {"T-1"})
        self.assertEqual(got["T-1"]["why"], "x 1 true")
        got = rerank.parse_scores('[{"id": "T-1", "score": 3, "why": "true"}]', {"T-1"})
        self.assertEqual(got["T-1"]["why"], "")

    def test_no_array_means_nothing_scored(self):
        self.assertEqual(rerank.parse_scores("I cannot help with that.", {"T-1"}), {})
        self.assertEqual(rerank.parse_scores("[not json", {"T-1"}), {})


class Capture(ForemanTestCase):
    def setUp(self):
        super().setUp()
        no_cloud_key(self)
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_fixture_makes_no_default_model_calls_even_when_cli_is_installed(self):
        with mock.patch.object(rerank, "default_scorer", return_value=None) as route:
            rerank.score_capture(self.p, "T-1234")
            rerank.tick(self.p, now=1_800_000_000)
        route.assert_not_called()

    def test_daily_defers_capture_until_scheduled_pass_and_default_still_scores(self):
        tid, = capture_ids(self, "Shorten the builder's setup")
        with mock.patch.object(rerank, "default_scorer", return_value=scorer_for({})) as route:
            with mock.patch.dict(os.environ, {"FOREMAN_AUTO_RANK": "daily"}):
                self.assertIsNone(rerank.score_capture(self.p, tid))
                route.assert_not_called()
                self.assertEqual(rerank.tick(self.p, now=1_800_000_000)["scored"], 1)
                route.assert_called_once_with(rerank.CALL_S)
            with mock.patch.dict(os.environ):
                os.environ.pop("FOREMAN_AUTO_RANK", None)
                self.assertEqual(rerank.score_capture(self.p, tid)["score"], 3)
                route.assert_called_with(rerank.CAPTURE_S)

    def test_a_captured_task_gets_its_score_and_flag_on_the_brief(self):
        self.fm("capture", "Cut the verify step from 9 minutes to under 2 by caching the wheel build")
        tid = c.load_briefs(self.p)[-1].id
        got = rerank.score_capture(self.p, tid, scorer=scorer_for({tid: {"score": 5, "flag": "ok", "tag": "tests",
                                                                         "why": "shortens every train"}}))
        self.assertEqual(got["score"], 5)
        b = c.find_brief(self.p, tid)
        self.assertEqual((c.compound_score(b), b.meta["compound_flag"], b.meta["compound_tag"]), (5, "ok", "tests"))
        self.assertEqual(b.meta["compound_why"], "shortens every train")
        self.assertEqual(c.compound_score(b), 5)

    def test_no_model_key_or_offline_leaves_the_task_unscored(self):
        self.fm("capture", "Add a tooltip to the board's stage chips")
        tid = c.load_briefs(self.p)[-1].id
        with mock.patch.dict(os.environ, {"FOREMAN_AUTO_RANK": ""}), \
                mock.patch.object(rerank, "default_scorer", return_value=None):
            self.assertIsNone(rerank.score_capture(self.p, tid))
        with mock.patch.dict(os.environ, {"FOREMAN_NO_NET": "1"}):
            self.assertIsNone(rerank.score_capture(self.p, tid, scorer=scorer_for({})))
        self.assertIsNone(c.compound_score(c.find_brief(self.p, tid)))

    def test_a_failing_model_call_never_costs_the_capture(self):
        self.fm("capture", "Show the scorecard's last tick time on the board")
        tid = c.load_briefs(self.p)[-1].id

        def boom(rows):
            raise RuntimeError("timeout")
        self.assertIsNone(rerank.score_capture(self.p, tid, scorer=boom))
        self.assertIsNone(c.compound_score(c.find_brief(self.p, tid)))


def no_cloud_key(test):
    """Force the missing-key path. The fixture disables automatic calls including the CLI fallback."""
    patch = mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""})
    patch.start()
    test.addCleanup(patch.stop)


def capture_ids(test, *titles):
    """Captures each title in the test's repo and returns the new task ids in order."""
    out = []
    for t in titles:
        test.fm("capture", t)
        out.append(c.load_briefs(test.p)[-1].id)
    return out


class DailyPass(ForemanTestCase):
    def setUp(self):
        super().setUp()
        no_cloud_key(self)
        self.fm("init")
        self.p = c.find_project(self.repo)

    def ids(self, *titles):
        return capture_ids(self, *titles)

    def test_the_pass_pins_urgent_drops_flagged_agent_tasks_and_keeps_the_users(self):
        urgent, user_stale, keep = self.ids(
            "Fix the lane merge that drops trunk additions",
            "Remind me of the Q3 invoice wording",
            "Add a legend to the cost chart")
        # Changing the source after user capture leaves asked=verbatim. Use real agent filings.
        self.fm("capture", "Export the tick log as CSV", "--source", "discovered")
        self.fm("capture", "The 2026-11-02 red on the docs check", "--source", "discovered")
        dup, stale = [b.id for b in c.load_briefs(self.p) if b.meta.get("source") == "discovered"]
        self.assertFalse(any(c.is_asked(c.find_brief(self.p, t)) for t in (dup, stale)))
        with c.lock(self.p.dir):
            b = c.find_brief(self.p, urgent)
            b.meta.update(priority="urgent", created="2026-01-01")
            c.save_brief(self.p, b)
            b = c.find_brief(self.p, user_stale)
            b.meta.update(source="user")
            c.save_brief(self.p, b)
        table = {dup: {"score": 2, "flag": "dup", "why": "same as the CSV export task"},
                 stale: {"score": 1, "flag": "stale", "why": "a dated red"},
                 user_stale: {"score": 1, "flag": "stale", "why": "old invoice ask"},
                 keep: {"score": 4, "flag": "ok", "tag": "ui"}}
        res = rerank.rescore(self.p, scorer_for(table), now=1_800_000_000)
        self.assertEqual(res["scored"], 5)
        after = {x.id: x for x in c.load_briefs(self.p)}
        self.assertEqual(c.compound_score(after[urgent]), 5)  # pinned to the top
        self.assertEqual(after[urgent].meta["compound_why"], "urgent: kept at the top")
        self.assertEqual(after[dup].status, "dropped")
        self.assertEqual(after[stale].status, "dropped")
        self.assertNotEqual(after[user_stale].status, "dropped")  # the user's own ask is never dropped
        self.assertNotEqual(after[keep].status, "dropped")
        self.assertIn("dropped by the compound re-rank (dup): same as the CSV export task", after[dup].render())
        with open(os.path.join(self.p.dir, "rerank.json"), encoding="utf-8") as f:
            state = json.load(f)
        self.assertEqual({d["id"] for d in state["drops"]}, {dup, stale})
        self.assertTrue(all(d["why"] for d in state["drops"]))

    def test_a_tick_runs_one_pass_a_day_and_says_when_no_model_is_set(self):
        self.ids("Speed up the lane pilot's first verify")
        with mock.patch.dict(os.environ, {"FOREMAN_AUTO_RANK": "daily"}), \
                mock.patch.object(rerank, "default_scorer", return_value=None):
            self.assertEqual(rerank.tick(self.p, now=1_800_000_000), {"skipped": "no ANTHROPIC_API_KEY and no claude CLI: the backlog stays as it is"})
        scorer = scorer_for({})
        self.assertEqual(rerank.tick(self.p, now=1_800_000_000, scorer=scorer)["scored"], 1)
        self.assertIsNone(rerank.tick(self.p, now=1_800_000_000 + 3600, scorer=scorer))  # within the day
        self.assertEqual(rerank.tick(self.p, now=1_800_000_000 + rerank.GAP_S + 1, scorer=scorer)["scored"], 1)

    def test_a_sensitive_project_is_never_read_by_a_cloud_model(self):
        self.ids("Tighten the land retry backoff")
        calls = []
        with mock.patch.dict(os.environ, {"FOREMAN_NO_NET": "1"}):
            self.assertIsNone(rerank.tick(self.p, now=1_800_000_000, scorer=lambda rows: calls.append(rows) or {}))
        self.assertEqual(calls, [])


class CurrentScore(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = "T-0001"
        b = c.Brief.new(self.tid, "Rerank me", "FEATURE", "S", raw="old", source="discovered", status="planned")
        c.save_brief(self.p, b)
        self.noise = scorer_for({self.tid: {"score": 1, "flag": "noise", "why": "old"}})

    def test_the_ranker_respects_backlog_protections_and_verbatim_asks(self):
        table = {}
        for n, (source, title, asked) in enumerate((("steer", "User steering", ""),
                                                    ("intake", "Via intake", ""),
                                                    ("followup", "Request from a user", "verbatim"),
                                                    ("discovered", "Trunk red on main", "")), start=2):
            tid = f"T-{n:04d}"
            b = c.Brief.new(tid, title, "FIX", "S", raw="keep", source=source, status="planned")
            b.meta["asked"] = asked
            c.save_brief(self.p, b)
            table[tid] = {"flag": "noise", "why": "looks dated"}
        res = rerank.rescore(self.p, scorer_for(table))
        self.assertEqual(res["dropped"], [])
        for tid in table:
            self.assertEqual(c.find_brief(self.p, tid).status, "planned")

    def test_an_invalid_drop_decision_keeps_the_request(self):
        for score, why in ((True, "empty"), (1.9, "old"), (1, None), (1, ["no"]), (1, "  ")):
            with self.subTest(score=score, why=why):
                c.save_brief(self.p, c.Brief.new(self.tid, "Keep", "FEATURE", "S", raw="old",
                                                 source="discovered", status="planned"))
                score_it = scorer_for({self.tid: {"score": score, "flag": "noise", "why": why}})
                self.assertFalse(rerank.rescore(self.p, score_it)["dropped"])
                self.assertEqual(c.find_brief(self.p, self.tid).status, "planned")

    def test_a_previous_flag_is_not_permission_to_drop_on_an_empty_pass(self):
        rerank.score_capture(self.p, self.tid, scorer=self.noise)
        res = rerank.rescore(self.p, lambda rows: {})
        self.assertEqual(res["dropped"], [])
        self.assertEqual(c.find_brief(self.p, self.tid).status, "planned")

    def test_new_owner_and_content_during_a_call_invalidate_its_score(self):
        def claimed(rows):
            with c.lock(self.p.dir):
                b = c.find_brief(self.p, self.tid)
                b.meta.update(status="active", builder="new", compound_score=5)
                c.save_brief(self.p, b)
            return self.noise(rows)
        self.assertEqual(rerank.rescore(self.p, claimed)["scored"], 0)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual((b.status, b.meta["builder"], c.compound_score(b)), ("active", "new", 5))

    def test_path_resolution_is_batched_before_any_score_replaces_a_file(self):
        for n in range(2, 8):
            c.save_brief(self.p, c.Brief.new(f"T-{n:04d}", "Task", "FIX", "S", raw="one", status="planned"))
        expected = {b.id: rerank._snapshot(b) for b in c.load_briefs(self.p)}
        got = self.noise([v[2] for v in expected.values()])
        with mock.patch.object(c, "brief_paths", wraps=c.brief_paths) as scans, mock.patch.object(c, "regen_views"):
            written = rerank.apply_scores(self.p, got, "2026-02-03", expected)
        self.assertEqual(len(written), 7)
        self.assertLessEqual(scans.call_count, 1)

    def test_capture_does_not_overwrite_a_new_score_for_the_same_request(self):
        def concurrent(rows):
            b = c.find_brief(self.p, self.tid)
            b.meta.update(compound_score=4)
            c.save_brief(self.p, b)
            return self.noise(rows)
        self.assertIsNone(rerank.score_capture(self.p, self.tid, scorer=concurrent))
        self.assertEqual(c.compound_score(c.find_brief(self.p, self.tid)), 4)

    def test_a_claim_just_before_the_drop_is_preserved(self):
        from sampo import cli
        mutate = cli.mutate

        def race(p, tid, *args, **kwargs):
            b = c.find_brief(p, tid)
            b.meta.update(status="active", builder="new")
            c.save_brief(p, b)
            return mutate(p, tid, *args, **kwargs)

        with mock.patch.object(cli, "mutate", side_effect=race):
            res = rerank.rescore(self.p, self.noise)
        self.assertEqual(res["dropped"], [])
        self.assertEqual(c.find_brief(self.p, self.tid).status, "active")


class QueueOrder(ForemanTestCase):
    def setUp(self):
        super().setUp()
        no_cloud_key(self)
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_the_queue_orders_by_score_inside_the_tiers_and_unscored_reads_as_three(self):
        a, b, cc = self.fm_ids("Make the lane pilot retry a red verify once", "Rename the board's cost tab",
                               "Document the scorecard's bars")
        with c.lock(self.p.dir):
            for tid, score in ((a, 2), (cc, 5)):
                x = c.find_brief(self.p, tid)
                x.meta["compound_score"] = score
                c.save_brief(self.p, x, touch=False)
        queue = [x.id for x in c.order_queue(c.load_briefs(self.p))[0]]
        self.assertLess(queue.index(cc), queue.index(b))  # 5 before unscored (3)
        self.assertLess(queue.index(b), queue.index(a))  # unscored (3) before 2

    def test_a_score_never_passes_an_urgent_task_or_a_running_one(self):
        a, b = self.fm_ids("Cut the card index build time", "Polish the queue's empty state")
        with c.lock(self.p.dir):
            x = c.find_brief(self.p, a)
            x.meta.update(compound_score=1, priority="urgent")
            c.save_brief(self.p, x, touch=False)
            y = c.find_brief(self.p, b)
            y.meta["compound_score"] = 5
            c.save_brief(self.p, y, touch=False)
        queue = [x.id for x in c.order_queue(c.load_briefs(self.p))[0]]
        self.assertLess(queue.index(a), queue.index(b))

    def fm_ids(self, *titles):
        ids = capture_ids(self, *titles)
        with c.lock(self.p.dir):  # the queue holds only runnable tasks: planned ones
            for tid in ids:
                x = c.find_brief(self.p, tid)
                x.meta["status"] = "planned"
                c.save_brief(self.p, x, touch=False)
        return ids


def cloud_profile():
    """The keyed Anthropic profile the daily pass uses, with the claude CLI fallback on (T-13180)."""
    return dict(next(iter(models._cloud("anthropic", keyed=False))), model=rerank.MODEL, cli_fallback=True)


def cli_reply(rows):
    """A claude -p reply as the CLI returns it: the scored rows as the model's JSON array."""
    return {"text": json.dumps([{"id": r["id"], "score": 4, "flag": "ok", "tag": "land", "why": "from the cli"}
                                for r in rows]), "tool_calls": [], "usage": {"in": 0, "out": 0}, "stop": "end"}


class Fallback(ForemanTestCase):
    """T-13180: a keyed cloud call that gets HTTP 401, or has no key, runs the subscription's claude -p in the same tier
    (sampo ideas' route), so the daily pass and the capture score keep working. Only the callers that opt in."""

    def test_a_401_from_the_api_falls_back_to_the_claude_cli(self):
        err = models.ModelError("https://api.anthropic.com/v1/messages: HTTP 401: invalid x-api-key", 401)
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-test-not-real"}), \
                mock.patch.object(models, "_send", side_effect=err), \
                mock.patch.object(models, "_cli_fallback", return_value={"text": "ok", "tool_calls": [], "usage": {}}) as cli:
            got = models.complete(cloud_profile(), [{"role": "user", "content": "score these"}], max_tokens=50)
        self.assertEqual(got["text"], "ok")
        cli.assert_called_once()

    def test_a_401_without_the_opt_in_still_raises(self):
        err = models.ModelError("https://api.anthropic.com/v1/messages: HTTP 401", 401)
        prof = dict(cloud_profile(), cli_fallback=False)
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-test-not-real"}), \
                mock.patch.object(models, "_send", side_effect=err), mock.patch.object(models, "_cli_fallback") as cli:
            with self.assertRaises(models.ModelError):
                models.complete(prof, [{"role": "user", "content": "x"}], max_tokens=50)
        cli.assert_not_called()

    def test_a_500_is_not_answered_by_the_cli(self):
        err = models.ModelError("https://api.anthropic.com/v1/messages: HTTP 500: overloaded", 500)
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-test-not-real"}), \
                mock.patch.object(models, "_send", side_effect=err), mock.patch.object(models, "_cli_fallback") as cli:
            with self.assertRaises(models.ModelError):
                models.complete(cloud_profile(), [{"role": "user", "content": "x"}], max_tokens=50)
        cli.assert_not_called()

    def test_no_key_scores_through_the_cli(self):
        no_cloud_key(self)
        with mock.patch.object(models, "_cli_fallback", side_effect=lambda prof, msgs, timeout, tools=None, why="": cli_reply([{"id": "T-1"}])) as cli:
            run = rerank.default_scorer(60)
            self.assertIsNotNone(run)
            got = run([{"id": "T-1", "title": "x"}])
        self.assertEqual(got["T-1"]["score"], 4)
        cli.assert_called_once()

    def test_no_key_and_no_claude_cli_says_so(self):
        no_cloud_key(self)
        with mock.patch("shutil.which", return_value=None):
            self.assertIsNone(rerank.default_scorer(60))


class ClaudeCliRoute(ForemanTestCase):
    """T-13180: the fallback is claude -p --model haiku run as sampo ideas runs its children: a fresh private folder, the
    sanitized env without ANTHROPIC_API_KEY, the prompt on stdin, no tools."""

    def run_fallback(self, **kw):
        done = mock.Mock(returncode=0, stdout=json.dumps({"type": "result", "result": "scored", "total_cost_usd": 0.001}),
                         stderr="")
        with mock.patch("subprocess.run", return_value=done) as run, \
                mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-ant-stale-0000"}):
            got = models._cli_fallback(cloud_profile(), [{"role": "user", "content": "rank T-0001"}], 60, **kw)
        return got, run

    def test_the_fallback_runs_claude_in_the_haiku_tier(self):
        got, run = self.run_fallback()
        argv = run.call_args.args[0]
        self.assertIn("claude", os.path.basename(argv[0]) + " ".join(argv))
        self.assertIn("-p", argv)
        self.assertEqual(argv[argv.index("--model") + 1], "haiku")
        self.assertEqual(got["text"], "scored")

    def test_the_prompt_goes_on_stdin_never_on_the_command_line(self):
        _, run = self.run_fallback()
        self.assertIn("rank T-0001", run.call_args.kwargs["input"])
        self.assertFalse(any("rank T-0001" in str(a) for a in run.call_args.args[0]))

    def test_the_child_runs_in_a_fresh_folder_without_the_key(self):
        _, run = self.run_fallback()
        cwd, env = run.call_args.kwargs["cwd"], run.call_args.kwargs["env"]
        self.assertNotEqual(os.path.realpath(cwd), os.path.realpath(os.getcwd()))
        self.assertNotIn("ANTHROPIC_API_KEY", env)

    def test_the_claude_alias_follows_the_model_family(self):
        self.assertEqual(models._claude_alias("claude-haiku-5-5"), "haiku")
        self.assertEqual(models._claude_alias("claude-sonnet-5-5"), "sonnet")
        self.assertEqual(models._claude_alias("claude-opus-5-5"), "opus")

    def test_a_tools_call_is_refused_rather_than_run_without_them(self):
        with mock.patch("subprocess.run") as run:
            with self.assertRaises(models.ModelError):
                models._cli_fallback(cloud_profile(), [{"role": "user", "content": "hi"}], 60, tools=[{"name": "t"}])
        run.assert_not_called()


class NeverReadsKey(ForemanTestCase):
    """T-13180: the fallback neither reads the key value nor puts it on the claude command line."""

    def test_the_fallback_never_reads_the_key(self):
        done = mock.Mock(returncode=0, stdout=json.dumps({"type": "result", "result": "ok"}), stderr="")
        with mock.patch.object(models, "secret", side_effect=AssertionError("the key was read")), \
                mock.patch("subprocess.run", return_value=done) as run:
            models._cli_fallback(cloud_profile(), [{"role": "user", "content": "hi"}], 60)
        self.assertFalse(any("sk-" in str(a) for a in run.call_args.args[0]))


class ChunkRecovery(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.start = 1_800_000_000
        for i in range(121):
            c.save_brief(self.p, c.Brief.new(f"T-{i+1:04d}", "Request", "FEATURE", "M", raw="help", status="planned"))

    def test_timeout_reduces_batch_and_three_failures_escalate_across_ticks(self):
        calls = []
        def fail(rows):
            calls.append(len(rows))
            raise models.ModelError("the CLI timed out after 60 s", transient=True)
        for day in range(4):
            result = rerank.tick(self.p, now=self.start + day*rerank.GAP_S, scorer=fail)
        self.assertEqual(calls, [120, 24, 12])
        self.assertIn("paused", result["skipped"])
        self.assertIn("paused", rerank.concern(self.p))
        self.assertNotEqual(self.fm("night", "--resume-ranking", "--dry-run", check=False).returncode, 0)
        self.assertIn("resumed", self.fm("night", "--resume-ranking").stdout)
        self.assertEqual(rerank._state(self.p)["last_pass"], self.start + 2*rerank.GAP_S)
        res = rerank.tick(self.p, now=self.start + 4*rerank.GAP_S, scorer=scorer_for({}))
        self.assertEqual(res["chunk"], 12)
        self.assertEqual(res["streak"], 0)
        self.assertEqual(res["scored"], 121)
        self.assertEqual(rerank.concern(self.p), "")

    def test_resume_does_not_race_a_scheduled_tick(self):
        import fcntl
        with open(os.path.join(self.p.dir, "tick.lock"), "a") as lease:
            fcntl.flock(lease, fcntl.LOCK_EX)
            with self.assertRaisesRegex(ValueError, "scheduled tick"):
                rerank.resume(self.p)
        self.assertFalse(rerank.resume(self.p))

    def test_empty_answer_stops_a_pass_and_partial_progress_survives(self):
        call = mock.Mock(return_value={})
        rerank.rescore(self.p, call, self.start)
        self.assertEqual(call.call_count, 1)
        answered = []
        def partial(rows):
            if answered:
                raise TimeoutError()
            answered.append(len(rows))
            return scorer_for({})(rows)
        got = rerank.rescore(self.p, partial, self.start + rerank.GAP_S)
        self.assertEqual(answered, [24])
        self.assertEqual(got["scored"], 24)
        self.assertTrue(got["concern"])
        self.assertEqual(rerank._state(self.p)["streak"], 1)

    def test_legacy_record_of_zero_and_timeout_uses_a_smaller_first_probe(self):
        path = os.path.join(self.p.dir, "rerank.json")
        c.write_atomic(path, json.dumps({"last_scored": 0, "errors": ["CLI timed out after 60 s"]}))
        calls = []
        rerank.rescore(self.p, lambda rows: calls.append(len(rows)) or {}, self.start)
        self.assertEqual(calls, [24])


class ZeroScoredAlarm(ForemanTestCase):
    """T-13180: a pass that scores nothing, or errors on every chunk, raises a concern on its state."""

    def setUp(self):
        super().setUp()
        no_cloud_key(self)
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_a_pass_that_scores_zero_tasks_raises_a_concern(self):
        capture_ids(self, "Speed up the lane pilot's first verify")
        res = rerank.rescore(self.p, lambda rows: {}, now=1_800_000_000)
        self.assertEqual(res["scored"], 0)
        self.assertIn("scored 0", res["concern"])
        with open(os.path.join(self.p.dir, "rerank.json"), encoding="utf-8") as f:
            st = json.load(f)
        self.assertEqual(st["concern"], res["concern"])

    def test_a_pass_whose_every_chunk_errors_raises_a_concern(self):
        capture_ids(self, "Show the scorecard's last tick time on the board")

        def boom(rows):
            raise models.ModelError("HTTP 401: invalid x-api-key")
        res = rerank.rescore(self.p, boom, now=1_800_000_000)
        self.assertIn("HTTP 401", res["concern"])

    def test_a_pass_that_scores_clears_the_concern(self):
        capture_ids(self, "Cut the card index build time")
        rerank.rescore(self.p, lambda rows: {}, now=1_800_000_000)
        res = rerank.rescore(self.p, scorer_for({}), now=1_800_000_000 + rerank.GAP_S + 1)
        self.assertEqual(res["concern"], "")

    def test_the_concern_is_read_back_for_the_next_line(self):
        capture_ids(self, "Tighten the land retry backoff")
        res = rerank.rescore(self.p, lambda rows: {}, now=1_800_000_000)
        self.assertIn("scored 0", rerank.concern(self.p))
