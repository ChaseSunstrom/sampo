"""T-5203 (child c1 of T-4314): the yardstick reads this project's graded long-exam goals (research/genesis/exam.jsonl,
tier long) as the replay suite, kind replay:SIZE with the size of the task's brief. smith on a local profile is the
local arm; foreman and plain stamped "default" (or a Claude name) are the claude arm, plain under the bare harness;
a Haiku stamp is a smoke row on neither side; oracle and empty lines are skipped; gap pairs only tasks both arms ran.
No run happens here: temp-dir state with exam.jsonl lines and brief files."""
import json
import os
import sys
from unittest import mock

from helpers import SampoTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import core  # noqa: E402
from sampo import yardstick  # noqa: E402

PROFILES = {"lanbox": {"name": "lanbox", "kind": "openai", "base_url": "http://192.168.1.20:11434/v1", "model": "l"},
            "hosted": {"name": "hosted", "kind": "openai", "base_url": "https://api.example.test/v1", "model": "h"},
            "sonnet-api": {"name": "sonnet-api", "kind": "anthropic", "base_url": "https://api.anthropic.com/v1",
                           "model": "claude-sonnet-5-5"}}


class Replay(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.state = os.path.join(self.tmp, "state")

    def exam(self, slug, *lines):
        path = os.path.join(self.state, "projects", slug, "research", "genesis", "exam.jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for x in lines:
                f.write(x if isinstance(x, str) else json.dumps(x) + "\n")

    def line(self, agent, model, goals, run="r1", at="2026-11-20T10:00:00Z"):
        return {"tier": "long", "agent": agent, "run": run, "at": at, "model": model,
                "goals": [{"id": i, "true_done": ok} for i, ok in goals.items()]}

    def brief(self, slug, tid, tier):
        p = core.Project(slug, "", os.path.join(self.state, "projects", slug))
        core.save_brief(p, core.Brief({"id": tid, "title": f"{tid} title", "tier": tier, "type": "FEATURE",
                                       "status": "done"}, [], f"# {tid} title\n", []))

    def rows(self):
        return yardstick.rows(self.state, PROFILES)

    def by(self, agent_run_model_harness_arm):
        return [r for r in self.rows() if (r["run"], r["model"], r["harness"], r["arm"]) == agent_run_model_harness_arm]


class Arms(Replay):
    def test_arm_of_a_haiku_name_is_smoke_whatever_the_profile(self):
        self.assertEqual(yardstick.arm_of("haiku"), "smoke")
        self.assertEqual(yardstick.arm_of("claude-haiku-5-5"), "smoke")
        self.assertEqual(yardstick.arm_of("Haiku", PROFILES), "smoke")
        self.assertEqual(yardstick.arm_of("sonnet"), "claude")

    def test_arm_of_an_own_profile_is_local_and_a_remote_one_other(self):
        self.assertEqual(yardstick.arm_of("lanbox", PROFILES), "local")
        self.assertEqual(yardstick.arm_of("hosted", PROFILES), "other")
        self.assertEqual(yardstick.arm_of("sonnet-api", PROFILES), "claude")

    def test_replay_arms_smith_local_foreman_and_plain_claude_haiku_smoke(self):
        self.exam("proj",
                  self.line("smith", "lanbox", {"T-1": True}, run="s"),
                  self.line("smith", "hosted", {"T-1": True}, run="h"),
                  self.line("foreman", "default", {"T-1": True}, run="f"),
                  self.line("plain", "default", {"T-1": False}, run="p"),
                  self.line("foreman", "haiku", {"T-1": True}, run="k"))
        got = {(r["run"], r["arm"], r["harness"]) for r in self.rows()}
        self.assertEqual(got, {("s", "local", "sampo"), ("h", "other", "sampo"), ("f", "claude", "sampo"),
                               ("p", "claude", "bare"), ("k", "smoke", "sampo")})

    def test_unstamped_and_remote_session_lines_sit_on_neither_side(self):
        self.exam("proj", self.line("foreman", None, {"T-1": True}, run="u"),
                  self.line("smith", None, {"T-1": True}, run="v"))
        self.assertEqual({r["arm"] for r in self.rows()}, {"other"})


class Rows(Replay):
    def test_each_goal_is_a_row_with_its_brief_size_as_the_kind(self):
        self.brief("proj", "T-1", "S")
        self.brief("proj", "T-2", "l")  # a lowercase tier is still the tier
        self.exam("proj", self.line("foreman", "default", {"T-1": True, "T-2": False}))
        got = {r["id"]: (r["kind"], r["passed"], r["suite"], r["project"]) for r in self.rows()}
        self.assertEqual(got, {"T-1": ("replay:S", True, "replay", "proj"), "T-2": ("replay:L", False, "replay", "proj")})

    def test_a_goal_with_no_brief_is_question_size(self):
        self.exam("proj", self.line("foreman", "default", {"T-9": True}))
        self.assertEqual(self.rows()[0]["kind"], "replay:?")

    def test_oracle_and_empty_lines_are_skipped_and_so_is_a_short_or_untiered_line(self):
        self.exam("proj", self.line("oracle", "oracle", {"T-1": True}), self.line("empty", "", {"T-1": False}),
                  dict(self.line("foreman", "default", {"T-1": True}), tier="short"),
                  dict(self.line("foreman", "default", {"T-1": True}), goals="x"),
                  "not json\n")
        self.assertEqual(self.rows(), [])

    def test_the_newest_run_of_a_task_counts_once_per_arm(self):
        self.exam("proj", self.line("foreman", "default", {"T-1": False}, run="old", at="2026-11-01T00:00:00Z"),
                  self.line("foreman", "default", {"T-1": True}, run="new", at="2026-11-20T00:00:00Z"))
        rs = self.rows()
        self.assertEqual([(r["run"], r["passed"]) for r in rs], [("new", True)])

    def test_a_project_without_the_exam_file_has_no_replay_rows(self):
        os.makedirs(os.path.join(self.state, "projects", "bare-proj"))
        self.assertEqual(self.rows(), [])


class Gap(Replay):
    def test_gap_pairs_the_tasks_both_arms_ran_and_counts_the_rest(self):
        self.exam("proj",
                  self.line("smith", "lanbox", {"T-1": True, "T-2": False, "T-3": True}, run="s"),
                  self.line("foreman", "default", {"T-1": True, "T-2": True, "T-4": True}, run="f"),
                  self.line("plain", "default", {"T-1": True}, run="p"),
                  self.line("foreman", "haiku", {"T-3": True}, run="k"))
        g = yardstick.gap(self.rows())["replay:?"]
        self.assertEqual((g["paired"], g["claude_only"], g["local_only"], g["smoke"]), (2, 2, 1, 1))  # T-4, and plain's bare T-1
        self.assertEqual((g["claude_pass"], g["local_pass"]), (2, 1))
        self.assertAlmostEqual(g["gap"], 0.5)
        self.assertEqual(yardstick.gap(self.rows())["all"]["paired"], 2)

    def test_plain_bare_runs_are_claude_only_under_the_unfiltered_gap(self):
        self.exam("proj", self.line("plain", "default", {"T-1": True}))
        g = yardstick.gap(self.rows())["replay:?"]
        self.assertEqual((g["paired"], g["claude_only"]), (0, 1))
        self.assertIsNone(yardstick.gap(self.rows())["replay:?"]["gap"])

    def test_table_shows_the_paired_count_and_the_smoke_rows(self):
        self.exam("proj", self.line("smith", "lanbox", {"T-1": False}),
                  self.line("foreman", "default", {"T-1": True}),
                  self.line("foreman", "haiku", {"T-2": True}))
        lines = yardstick.table(yardstick.gap(self.rows()), min_paired=1).splitlines()
        self.assertIn("paired", lines[0])
        body = lines[1]
        self.assertTrue(body.startswith("replay:?") and "+100 pts" in body and "1 smoke" in body, lines)
        self.assertEqual(body.split()[-3], "1", body)  # the paired column: one task both arms ran


class Review(Replay):
    def test_a_file_that_vanishes_mid_read_skips_only_its_project(self):  # audit edge: getsize raced the isfile check
        self.exam("alpha", self.line("foreman", "default", {"T-1": True}, run="a"))
        self.exam("beta", self.line("foreman", "default", {"T-2": True}, run="b"))
        real = os.path.getsize
        gone = os.path.join(self.state, "projects", "alpha", "research", "genesis", "exam.jsonl")

        def getsize(path):
            if path == gone:
                raise FileNotFoundError(path)
            return real(path)
        with mock.patch("sampo.yardstick.os.path.getsize", side_effect=getsize):
            got = {r["project"] for r in self.rows()}
        self.assertEqual(got, {"beta"})

    def test_a_task_id_in_two_projects_takes_each_projects_own_brief_size(self):  # review: the tier cache was per id
        self.brief("alpha", "T-1", "S")
        self.brief("beta", "T-1", "L")
        self.exam("alpha", self.line("foreman", "default", {"T-1": True}, run="a"))
        self.exam("beta", self.line("foreman", "default", {"T-1": True}, run="b"))
        got = {r["project"]: r["kind"] for r in self.rows()}
        self.assertEqual(got, {"alpha": "replay:S", "beta": "replay:L"})

    def test_a_goal_the_grader_could_not_run_is_infrastructure_not_a_failure(self):  # review: error = runner or timeout
        self.exam("proj", dict(self.line("smith", "lanbox", {"T-1": True}, run="s")),
                  {**self.line("foreman", "default", {}, run="f"),
                   "goals": [{"id": "T-1", "true_done": False, "error": "the runner failed or timed out"}]})
        g = yardstick.gap(self.rows())["replay:?"]
        self.assertEqual((g["paired"], g["excluded_claude"], g["claude_only"]), (0, 1, 0))
        self.assertIsNone(g["claude"])

    def test_a_line_nested_past_the_parser_limit_is_skipped_and_the_rest_read(self):  # review: RecursionError
        self.exam("proj", "[" * 300000 + "\n", self.line("foreman", "default", {"T-1": True}, run="ok"))
        self.assertEqual([r["run"] for r in self.rows()], ["ok"])

