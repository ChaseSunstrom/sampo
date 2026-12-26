"""T-14455 (recurrence batch 5, K33): the lead's brief is filled from a few words. The template carries the three clauses the
lead kept missing by hand on 2026-12-14: FOREMAN_NO_TEST_CACHE=1 for a red proof, no criterion that waits for its own
land, and the audits before accept. A filled brief is linted by the same check K31 uses, so a brief that can only pass
after its land is refused when it is written."""
import os
import unittest

from helpers import PLUGIN, ForemanTestCase, read_text
from sampo import core as c

TEMPLATE = os.path.join(PLUGIN, "templates", "lead-brief.md")
FIELDS = {"id": "T-9001", "title": "Fix the parser row count", "request": "The parser drops the last row.",
          "scope": "plugin/lib/sampo/parse.py", "criteria": "1) the last row is kept :: python3 plugin/tests/run.py test_parse.Rows",
          "steps": "1) fix the loop bound"}


class LeadBrief(unittest.TestCase):
    def test_a_few_words_fill_the_whole_brief(self):
        brief = c.lead_brief(FIELDS)
        self.assertIn("T-9001", brief)
        self.assertIn("The parser drops the last row.", brief)
        self.assertNotIn("$", brief, "every placeholder is filled")

    def test_the_three_standing_clauses_are_in_every_brief(self):
        brief = c.lead_brief(FIELDS)
        self.assertIn("FOREMAN_NO_TEST_CACHE=1", brief, "a red proof is not a cached green")
        self.assertIn("waits for its own land", brief.replace("\n", " "), "no criterion waits for its own land")
        self.assertIn("sampo audit prep T-9001", brief, "the audits run before accept")
        self.assertIn("five-lens", brief)

    def test_the_template_itself_is_clean_under_the_lint(self):
        self.assertEqual(c.brief_lint(read_text(TEMPLATE)), [], "the standing clauses name no post-land check")

    def test_a_filled_brief_that_waits_for_its_land_is_refused(self):
        bad = dict(FIELDS, criteria="1) the lane is on trunk :: git merge-base --is-ancestor T-9001 foreman/build")
        with self.assertRaises(ValueError) as ctx:
            c.lead_brief(bad)
        self.assertIn("line", str(ctx.exception))

    def test_the_request_text_is_not_linted_only_the_criteria_and_steps(self):  # review (intent, MEDIUM)
        brief = c.lead_brief(dict(FIELDS, request="The parser fix has landed in the lane; the user asked why rows drop."))
        self.assertIn("has landed", brief, "a request is the user's words, never refused by the lint")

    def test_a_missing_field_is_named_not_left_as_a_placeholder(self):
        partial = {k: v for k, v in FIELDS.items() if k != "scope"}
        with self.assertRaises(ValueError) as ctx:
            c.lead_brief(partial)
        self.assertIn("scope", str(ctx.exception))


    def test_command_only_circularity_is_refused(self):
        with self.assertRaisesRegex(ValueError, "criteria line 1"):
            c.lead_brief(dict(FIELDS, criteria="1. [ ] Ready :: git merge-base --is-ancestor HEAD main"))

    def test_the_handoff_checks_its_lane_even_when_the_lead_runs_elsewhere(self):
        root = "/fixtures/lane"
        fields = dict(FIELDS, criteria=f"1. Ready :: git -C {root} merge-base --is-ancestor HEAD main")
        with self.assertRaisesRegex(ValueError, "criteria line 1"):
            c.lead_brief(fields, root=root)
        self.assertIn("Ready", c.lead_brief(fields, root="/fixtures/elsewhere"))

    def test_dependency_is_admitted_but_this_lane_cannot_wait_on_its_own_merge(self):
        brief = c.lead_brief(dict(FIELDS, criteria="1. T-9000 is on trunk"))
        self.assertIn("T-9000 is on trunk", brief)
        with self.assertRaisesRegex(ValueError, "criteria line 1"):
            c.lead_brief(dict(FIELDS, criteria="1. T-9001 is on trunk"))

    def test_oversize_does_not_drop_a_clause_or_leak_the_request(self):
        with self.assertRaisesRegex(ValueError, "No checks were truncated") as ctx:
            c.lead_brief(dict(FIELDS, request="long request" * 1000))
        self.assertNotIn("long request", str(ctx.exception))

    def test_redaction_covers_request_and_titles(self):
        brief = c.lead_brief(dict(FIELDS, request="TOKEN=fixture-only-value", title="PASSWORD=fixture-only-title"))
        self.assertNotIn("fixture-only", brief)


class LeadBriefCommand(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.fm_json("task", "new", "Fix the final row", "--type", "FIX", "--tier", "S",
                                "--ac", "All rows read :: python3 -V", "--step", "read the final record")["id"]

    def test_show_is_read_only_and_matches_the_json_view(self):
        p = c.find_project(self.repo)
        before = c.find_brief(p, self.tid).render()
        text = self.fm("task", "show", self.tid, "--lead-brief").stdout
        obj = self.fm_json("task", "show", self.tid, "--lead-brief")
        self.assertEqual(text.strip(), obj["lead_brief"].strip())
        self.assertEqual(self.tid, obj["id"])
        for part in ("Fix the final row", "All rows read", "python3 -V", "read the final record", "audit prep"):
            self.assertIn(part, text)
        self.assertEqual(c.find_brief(p, self.tid).render(), before)
        self.assertIn("--lead-brief", self.fm("task", "show", "--help").stdout)

    def test_an_unshareable_check_is_never_printed_or_rewritten(self):
        from sampo import cli
        b = c.find_brief(c.find_project(self.repo), self.tid)
        b.detached = True
        b.add_ac("Test the fixture", "tool --password synthetic-value")
        with self.assertRaises(cli.UsageError) as ctx:
            cli._lead_brief(b)
        self.assertNotIn("synthetic-value", str(ctx.exception))

    def test_mixing_views_or_multiple_tasks_cannot_bypass_the_cap(self):
        for extra in ([self.tid], ["--full"], ["--section", "Steps"]):
            res = self.fm("task", "show", self.tid, *extra, "--lead-brief", check=False)
            self.assertNotEqual(res.returncode, 0)
            self.assertNotIn("Fix the final row", res.stdout)


if __name__ == "__main__":
    unittest.main()
