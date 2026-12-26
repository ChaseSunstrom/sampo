"""T-0112: a taste profile from what the user kept, dropped, steered and corrected: fm taste shows it with its evidence,
and a brainstorm pack carries the same lines so ideas lean toward what they accept."""
import json
import os
import sys
import unittest

from helpers import ForemanTestCase

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))


class Taste(ForemanTestCase):
    def test_kept_dropped_and_steered_work_make_the_profile_and_reach_the_pack(self):
        from sampo import core as c
        from sampo import ideas
        self.fm("init")
        self.fm("capture", "Animated band", "--type", "FEATURE", "--tier", "M")
        self.fm("capture", "Telemetry upload", "--type", "FEATURE", "--tier", "M")
        self.fm("task", "drop", "T-0002", "no network calls, keep it local")
        self.fm("task", "new", "Quiet output", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "a",
                "--focus")
        self.fm("task", "log", "T-0003", "steer: spell out codes, no jargon")
        self.fm("task", "finish", "T-0003", "--run", "true", "--audit", "self check")
        out = self.fm("taste").stdout
        for needle in ("no network calls, keep it local", "spell out codes, no jargon", "Quiet output"):
            self.assertIn(needle, out)
        data = json.loads(self.fm("taste", "--json").stdout)
        self.assertTrue(data["dropped"] and data["steered"] and data["kept"])
        pack = ideas.user_voice(c.find_project(self.repo))
        self.assertIn("dropped: Telemetry upload — no network calls, keep it local", pack)
        self.assertIn("steered: spell out codes, no jargon", pack)


class CorrectionClusters(ForemanTestCase):
    """T-1042: a correction met twice, in similar words, is proposed as a ready fm rule add line."""
    def setUp(self):
        from sampo import core as c
        super().setUp()
        self.fm("init")
        self.c, self.p = c, c.find_project(self.repo)

    def correct(self, *texts):
        for t in texts:
            self.c.log_event(self.p, "correction", data={"text": t})

    def corrections(self):
        return self.fm_json("taste")["corrections"]

    def test_two_similar_corrections_propose_a_ready_rule_and_one_does_not(self):
        import shlex
        self.correct("no, don't use mocks in db tests")
        self.assertEqual(self.corrections(), [], "one correction is not a pattern")
        self.correct("stop mocking the database")
        got = self.corrections()
        self.assertEqual([(x["words"], x["count"]) for x in got], [(["mock"], 2)])
        self.assertIn("fm rule add", got[0]["suggest"])
        self.assertIn("Corrections met twice", self.fm("taste").stdout)
        self.fm(*shlex.split(got[0]["suggest"])[1:])  # the line runs as given
        self.assertEqual(self.corrections(), [], "a rule that covers it ends the proposal")

    def test_a_veto_or_a_decline_suppresses_it(self):
        self.correct("no, don't use mocks in db tests", "stop mocking the database")
        self.c.add_veto(self.p, "never use mocks")
        self.assertEqual(self.corrections(), [], "a recorded veto covers it")
        self.correct("never touch the lockfile", "don't edit the lockfile by hand")
        self.assertEqual([x["words"] for x in self.corrections()], [["lockfile"]])
        self.fm("taste", "decline", "1")
        self.assertEqual(self.corrections(), [], "a declined cluster isn't proposed again")

    def test_one_shared_common_word_is_not_a_cluster(self):
        for i in range(20):
            self.c.log_event(self.p, "prompt", data={"text": f"run the tests for part {i}"})
        self.correct("no, the tests are flaky", "wrong, those tests time out")
        self.assertEqual(self.corrections(), [], "a word the user says all the time isn't a shared correction")

    def test_a_common_word_drops_out_of_a_wider_cluster(self):
        for i in range(20):
            self.c.log_event(self.p, "prompt", data={"text": f"run the tests for part {i}"})
        self.correct("no, the tests are flaky", "wrong, those flaky tests")
        self.assertEqual([x["words"] for x in self.corrections()], [["flaky"]])

    def test_shared_filler_words_are_not_a_cluster(self):
        self.correct("no, I already said it would break because you didn't wait",
                     "wrong, I think it would fail because you already didn't check")
        self.assertEqual(self.corrections(), [])

    def test_bare_adopt_and_decline_leave_corrections_alone(self):
        self.correct("no, don't use mocks in db tests", "stop mocking the database")
        for action in ("adopt", "decline"):
            self.assertNotEqual(self.fm("taste", action, check=False).returncode, 0, f"a bare {action} is steers only")
        self.assertEqual(self.c.vetoes(self.p), [])
        self.assertEqual(len(self.corrections()), 1)
        self.fm("taste", "adopt", "1")  # an explicit N takes it
        self.assertEqual([v["words"] for v in self.c.vetoes(self.p)], [["mock"]])
        self.assertEqual(self.corrections(), [])

    def test_es_plurals_stem_so_the_rule_matches_the_command(self):
        import re
        import shlex
        self.correct("stop deleting branches", "no, leave my branches alone")
        got = self.corrections()
        self.assertEqual([x["words"] for x in got], [["branch"]])
        self.assertTrue(re.search(shlex.split(got[0]["suggest"])[3], "git branch -D x"))
        meta = self.c.read_meta(self.p)
        meta["taste_declined"] = [["branches"]]  # a steer proposal's decline keeps its words unstemmed
        self.c.write_meta(self.p, meta)
        self.assertEqual(self.corrections(), [], "a decline matches on stems")

    def test_the_prompt_hook_feeds_it_and_its_own_vetoes_do_not_hide_it(self):
        for text in ("no, don't use mocks in db tests", "stop mocking the database"):
            self.hook("UserPromptSubmit", {"prompt": text})
        self.assertEqual(len(self.c.vetoes(self.p)), 2, "each correction records its veto")
        self.assertEqual([(x["words"], x["count"]) for x in self.corrections()], [(["mock"], 2)])


class RuleFromCorrection(ForemanTestCase):
    """T-13051: a user correction recorded with fm looks learn becomes one named rule line under DESIGN.md's ## Rules."""
    DESIGN = "# DESIGN.md: Demo\n\n## Direction\n\naudacity: bold\n\n## Gates\n\nnone\n"

    def setUp(self):
        super().setUp()
        from sampo import taste
        self.taste = taste
        self.path = os.path.join(self.tmp, "DESIGN.md")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(self.DESIGN)

    def read(self):
        with open(self.path, encoding="utf-8", newline="") as f:
            return f.read()

    def test_a_correction_lands_once_as_a_named_line_under_rules_and_nothing_else_moves(self):
        got = self.taste.rule_from_correction("no mocks in db tests, use the real database", self.path)
        self.assertTrue(got["added"])
        self.assertEqual(got["rule"], "no-mocks-in-db")
        text = self.read()
        line = "- **no-mocks-in-db**: no mocks in db tests, use the real database"
        self.assertEqual(text.count(line), 1)
        self.assertTrue(text.startswith(self.DESIGN), "every other section is kept byte for byte")
        self.assertGreater(text.index(line), text.index("## Rules"))

    def test_a_repeat_of_the_same_correction_does_not_duplicate_the_rule(self):
        self.taste.rule_from_correction("keep the mono font in tables", self.path)
        again = self.taste.rule_from_correction("keep   the mono font  in tables", self.path)
        self.assertFalse(again["added"], "the same words, spaced differently, are the same rule")
        self.assertEqual(self.read().count("- **keep-the-mono-font**"), 1)

    def test_the_line_goes_into_an_existing_rules_section_not_the_next_one(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(self.DESIGN + "\n## Rules\n\n- **old-rule**: keep it\n\n## Notes\n\nhello\n")
        self.taste.rule_from_correction("no gradients on buttons", self.path)
        text = self.read()
        self.assertLess(text.index("- **old-rule**"), text.index("- **no-gradients-on-buttons**"))
        self.assertLess(text.index("- **no-gradients-on-buttons**"), text.index("## Notes"))
        self.assertTrue(text.endswith("## Notes\n\nhello\n"))

    def test_fm_looks_learn_with_a_correction_writes_the_rule_into_the_repos_design_md(self):
        path = os.path.join(self.repo, "DESIGN.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.DESIGN)
        args = ("looks", "learn", "--correction", "no gradients on buttons")
        self.assertIn("Rule added to DESIGN.md: no-gradients-on-buttons", self.fm(*args).stdout)
        self.assertIn("Rule already in DESIGN.md", self.fm(*args).stdout)
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read().count("- **no-gradients-on-buttons**"), 1)

    def test_two_corrections_with_the_same_first_words_get_distinct_names(self):
        self.taste.rule_from_correction("no mocks in db tests for the cache", self.path)
        second = self.taste.rule_from_correction("no mocks in db tests for the queue", self.path)
        self.assertEqual(second["rule"], "no-mocks-in-db-2")
        text = self.read()
        self.assertIn("- **no-mocks-in-db**: no mocks in db tests for the cache", text)
        self.assertIn("- **no-mocks-in-db-2**: no mocks in db tests for the queue", text)

    def test_a_crlf_design_file_keeps_its_line_ends_and_one_rules_heading(self):
        with open(self.path, "w", encoding="utf-8", newline="") as f:
            f.write(self.DESIGN.replace("\n", "\r\n") + "\r\n## Rules\r\n\r\n- **old**: keep\r\n")
        self.taste.rule_from_correction("no shadows on cards", self.path)
        text = self.read()
        self.assertEqual(text.count("## Rules"), 1)
        self.assertIn("- **no-shadows-on-cards**: no shadows on cards\r\n", text)
        self.assertNotRegex(text.replace("\r\n", ""), r"\n", "every line end is CRLF")

    def test_a_non_utf8_design_file_is_refused_and_not_rewritten(self):
        with open(self.path, "wb") as f:
            f.write(b"# DESIGN.md\n\xff\xfe broken\n")
        with self.assertRaises(ValueError):
            self.taste.rule_from_correction("no gradients", self.path)
        with open(self.path, "rb") as f:
            self.assertEqual(f.read(), b"# DESIGN.md\n\xff\xfe broken\n")

    def test_run_from_a_subfolder_the_rule_goes_to_the_projects_design_md_and_not_a_new_one(self):
        sub = os.path.join(self.repo, "web")
        os.makedirs(sub)
        os.makedirs(os.path.join(self.repo, "docs"), exist_ok=True)
        docs = os.path.join(self.repo, "docs", "DESIGN.md")
        with open(docs, "w", encoding="utf-8") as f:
            f.write(self.DESIGN)
        self.fm("looks", "learn", "--correction", "no emoji in headings", cwd=sub)
        self.assertFalse(os.path.exists(os.path.join(sub, "DESIGN.md")), "no stray DESIGN.md in the folder run from")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "DESIGN.md")), "docs/DESIGN.md is the one that exists")
        with open(docs, encoding="utf-8") as f:
            self.assertIn("- **no-emoji-in-headings**: no emoji in headings", f.read())

    def test_an_empty_correction_is_refused_and_writes_nothing(self):
        with self.assertRaises(ValueError):
            self.taste.rule_from_correction("   ", self.path)
        self.assertEqual(self.read(), self.DESIGN)


if __name__ == "__main__":
    unittest.main()
