"""T-4913: the show-it skill: before a change the user sees closes, drive the real surface, capture it, check it like a
designer and put the proof in the close. Loaded by routing.json's show_words (a close request in plain words) and by the
verifying hint of a UI task; it names only verbs that exist and points at visual-qa.md instead of copying its checks."""
import json
import os
import re
import unittest

from helpers import PLUGIN, SampoTestCase, read_json, read_text

from sampo import core as c
from test_docs import fm_mention_problems, frontmatter

SKILL = os.path.join(PLUGIN, "skills", "show-it", "SKILL.md")
ROUTING = os.path.join(PLUGIN, "skills", "routing.json")

SHOW = ("show it", "Show it to me before you close", "screenshot the change", "take a screenshot of the new pane",
        "check the page like a designer", "Check the settings page like a designer", "show me the result",
        "do a visual check of the pane")
NOT_SHOW = ("fix the login", "show its owner in the table header", "add a retry to the uploader", "the show must go on later",
            "why does the cache miss on every second call?", "rename the helper and run the tests",
            "take a screenshot of the crash, then fix the login")  # T-13963: a shot that asks for a fix routes elsewhere


class ShotLocalhostGate(unittest.TestCase):  # T-13963: sampo shot takes this machine's own pages unless --remote says otherwise
    def test_a_remote_http_url_is_refused_without_remote_and_a_localhost_one_is_taken(self):
        from sampo import cli, shot
        self.assertEqual(shot._url("http://localhost:3000/login"), "http://localhost:3000/login")
        self.assertEqual(shot._url("http://127.0.0.1:8080/"), "http://127.0.0.1:8080/")
        with self.assertRaises(cli.UsageError):
            shot._url("https://example.com/")
        with self.assertRaises(cli.UsageError):
            shot._url("http://localhost.example.com/")
        self.assertEqual(shot._url("https://example.com/", remote=True), "https://example.com/")


class Routing(unittest.TestCase):
    def test_show_words_are_in_the_routing_table_and_it_stays_sound(self):
        r = read_json(ROUTING)
        self.assertTrue(r.get("show_words"), "routing.json needs show_words")
        self.assertIsNone(c.routing_problem(r))
        self.assertIn("show_words must", c.routing_problem(dict(r, show_words="show it")))
        self.assertIn("show_words must", c.routing_problem(dict(r, show_words=["x" * 61])))
        self.assertIn("sampo:show-it", c.SKILL_FOR["show"])

    def test_a_close_request_in_plain_words_is_classed_show_and_a_plain_fix_is_not(self):
        for text in SHOW:
            with self.subTest(text=text):
                self.assertEqual(c.ui_request(text), "show")
        for text in NOT_SHOW:
            with self.subTest(text=text):
                self.assertNotEqual(c.ui_request(text), "show")

    def test_a_readme_request_stays_the_readme_skills(self):
        self.assertEqual(c.ui_request("take a screenshot for the README"), "readme")
        self.assertEqual(c.ui_request("redesign the landing page"), "design")

    def test_a_new_look_or_a_screen_change_that_also_says_show_it_keeps_its_class(self):
        # review: "show" used to come first, so a design or ui request with a show word lost its skill note and its art route
        self.assertEqual(c.ui_request("Redesign the pricing page and show it"), "design")
        self.assertEqual(c.ui_request("redesign the landing page and show it to me"), "design")
        self.assertEqual(c.ui_request("Restyle the pricing page, show it"), "ui")
        self.assertEqual(c.ui_request("show it"), "show")

    def test_a_look_a_designer_would_make_is_a_design_and_plurals_route_like_one_page(self):  # T-13955
        for text in ("Make the settings page look like a designer made it", "style the cards like a designer would",
                     "It should look like a designer built it", "redesign the pages", "redesign our menus and show it",
                     "write three landing pages"):
            self.assertEqual(c.ui_request(text), "design", text)
        self.assertEqual(c.ui_request("clean up the user interfaces"), "ui")
        for text in ("look at the page like a designer", "check the pages like a designer"):
            self.assertEqual(c.ui_request(text), "show", text)

    def test_a_panels_request_that_also_says_show_it_keeps_its_class(self):
        # review round 2: "show" ran before "panels", so a diagram or dashboard to draw lost the board-panels skill
        self.assertEqual(c.ui_request("draw a dashboard of the queue and show it"), "panels")
        self.assertEqual(c.ui_request("Add a dashboard panel for the pipeline and show it"), "panels")

    def test_a_ui_task_at_the_verifying_stage_is_told_about_the_skill_and_a_plain_one_is_not(self):
        def hint(title, stage="verifying"):
            return c.skill_for(c.Brief.new("T-0001", title, "FEATURE", "S", now="2026-01-01T00:00:00Z"), stage)
        self.assertIn("sampo:show-it", hint("Restyle the pricing page with a dark mode"))
        self.assertIn("verification-loop", hint("Restyle the pricing page with a dark mode"), "the stage's own hint stays")
        self.assertNotIn("show-it", hint("Add a retry to the uploader"))
        self.assertNotIn("show-it", hint("Restyle the pricing page", "executing"), "only at the close, not while building")
        self.assertNotIn("show-it", hint("Add a retry to the uploader", "closing"))
        self.assertIn("sampo:show-it", hint("Draw a dashboard of the queue"), "every ui_request class gets it, panels too")

    def test_a_feature_that_changes_a_pane_or_a_commands_output_is_told_at_its_close(self):  # T-13963 (T-9597)
        def hint(title, kind="FEATURE"):
            return c.skill_for(c.Brief.new("T-0001", title, kind, "S", now="2026-01-01T00:00:00Z"), "verifying")
        for title in ("The SPEND pane names the all-in figure", "sampo next prints the stuck merge", "Shorter CLI output for doctor",
                      "The status line shows the cache ratio"):
            self.assertFalse(c.ui_request(title), title)
            self.assertIn("sampo:show-it", hint(title), title)
        self.assertNotIn("show-it", hint("Add a retry to the uploader"))
        self.assertNotIn("show-it", hint("Fingerprint each upload"), "a word that only holds print is none")
        self.assertNotIn("show-it", hint("sampo next prints the stuck merge", "CLEAN"), "a FEATURE only")


class Skill(unittest.TestCase):
    def setUp(self):
        self.text = read_text(SKILL, encoding="utf-8")
        self.meta, self.body = frontmatter(SKILL)

    def test_frontmatter_and_size(self):
        self.assertEqual(self.meta.get("name"), "show-it")
        self.assertTrue(self.meta["description"].startswith("Use whenever "))
        self.assertLessEqual(len(self.meta["description"]), 100)
        self.assertNotEqual(self.meta.get("disable-model-invocation"), "true")
        self.assertLess(len(self.text), 6000)
        core = self.text.index("## The core")
        after = self.text.find("\n## ", core + 5)
        self.assertGreater(after, 0)
        self.assertLessEqual(after, 3000, "the core ends inside the first 3,000 characters")

    def test_the_skill_names_the_steers_it_rests_on(self):  # T-13963 (T-10779)
        grounds = next(line for line in self.body.splitlines() if line.startswith("Grounds: "))
        self.assertRegex(grounds, r"T-3755.*T-4188")

    def test_shot_evidence_uses_a_local_example_and_explains_remote_opt_in(self):
        self.assertIn("localhost", self.body)
        self.assertIn("--remote", self.body)
        self.assertIn('--run "sampo shot index.html ', self.body)
        self.assertNotRegex(self.body, r'--run "[^"]*(?:URL|https?://|--remote)')

    def test_it_names_the_verbs_and_the_playbook_and_only_verbs_that_exist(self):
        self.assertIn("sampo shot", self.body)
        self.assertIn("sampo readme shots", self.body)
        self.assertIn("sampo smoke", self.body)
        self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "skills", "playbooks", "references", "ui", "visual-qa.md")))
        self.assertIn("../playbooks/references/ui/visual-qa.md", self.body)
        self.assertEqual(fm_mention_problems(self.body.replace("`sampo ", "`fm ")), [], "names only verbs that exist")
        for ref in re.findall(r"`((?:\.\./[\w-]+/)?references/[\w./-]+\.md)`", self.body):
            self.assertTrue(os.path.exists(os.path.join(PLUGIN, "skills", "show-it", ref)), ref)

    def test_a_destructive_demo_is_dry_run_first_in_the_skill(self):  # T-13162
        core = self.body.split("## The core", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(core, r"destructive command[^\n]*`sampo guard try [^`\n]+`[^\n]*never run")

    def test_a_destructive_demo_is_dry_run_first_in_visual_qa(self):  # T-13162: the note lives in visual-qa.md, which show-it step 4 names
        qa = read_text(os.path.join(PLUGIN, "skills", "playbooks", "references", "ui", "visual-qa.md"), encoding="utf-8")
        self.assertIn("## Destructive demos", qa)
        note = qa[qa.index("## Destructive demos"):].split("\n## ", 1)[0]
        self.assertIn("dry-run first", note)
        self.assertIn("sampo guard try 'COMMAND'", note)

    def test_it_points_at_visual_qa_and_does_not_copy_its_checks(self):
        qa = read_text(os.path.join(PLUGIN, "skills", "playbooks", "references", "ui", "visual-qa.md"), encoding="utf-8")
        lines = {re.sub(r"\s+", " ", ln).strip() for ln in qa.splitlines() if len(ln.strip()) > 60}
        copied = [ln for ln in self.body.splitlines() if re.sub(r"\s+", " ", ln).strip() in lines]
        self.assertEqual(copied, [], "a line copied from visual-qa.md")
        self.assertLess(len(self.body), 5000)

    def test_it_covers_each_surface_and_puts_the_proof_in_the_close(self):
        low = self.body.lower()
        for word in ("page", "pane", "cli output", "readme", "empty", "cut", "overlap", "dark", "light", "evidence"):
            self.assertIn(word, low, word)


class Hook(SampoTestCase):
    def test_a_prompt_that_asks_to_see_it_names_the_skill_once(self):
        self.fm("init")
        out = self.hook("UserPromptSubmit", {"prompt": "screenshot the change and show it", "session_id": "s-show"})
        ctx = json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Skill sampo:show-it", ctx)
        self.assertIn("Show-it request:", ctx, "the note names its class")
        out = self.hook("UserPromptSubmit", {"prompt": "show it again", "session_id": "s-show"})
        self.assertNotIn("show-it", out.stdout, "once a session")
        out = self.hook("UserPromptSubmit", {"prompt": "fix the login", "session_id": "s-plain"})
        self.assertNotIn("show-it", out.stdout, "a plain fix is not told about it")


if __name__ == "__main__":
    unittest.main()
