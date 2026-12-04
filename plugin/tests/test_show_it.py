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
            "why does the cache miss on every second call?", "rename the helper and run the tests")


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

    def test_it_names_the_verbs_and_the_playbook_and_only_verbs_that_exist(self):
        self.assertIn("sampo shot", self.body)
        self.assertIn("sampo readme shots", self.body)
        self.assertIn("sampo smoke", self.body)
        self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "skills", "playbooks", "references", "ui", "visual-qa.md")))
        self.assertIn("../playbooks/references/ui/visual-qa.md", self.body)
        self.assertEqual(fm_mention_problems(self.body.replace("`sampo ", "`fm ")), [], "names only verbs that exist")
        for ref in re.findall(r"`((?:\.\./[\w-]+/)?references/[\w./-]+\.md)`", self.body):
            self.assertTrue(os.path.exists(os.path.join(PLUGIN, "skills", "show-it", ref)), ref)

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
