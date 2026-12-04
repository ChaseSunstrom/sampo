"""T-3039: the provenance lines Sampo writes for its own notes ("(noticed by an agent; research X)", "Captured by fm
check", "(a follow-up captured on T-N)") never enter a brief's Raw request. Raw request is the user's words: a provenance
line in it read as a clause of the ask and made false 'Sampo's own words' meaning rows (355 of 599). The mark that a
brief is Sampo's note moves to its meta (noted: true), so the user-or-notes split and the user's-asks count hold."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import cli  # noqa: E402
from sampo import core as c  # noqa: E402


NOTE = "(noticed by an agent; research sampo-ui)"


class T3039StripProvenance(unittest.TestCase):
    def test_T_3039_a_noticed_by_line_is_cut_and_marked(self):
        clean, noted = c.strip_provenance(f"Fix the stale lock\n{NOTE}")
        self.assertEqual(clean, "Fix the stale lock")
        self.assertTrue(noted)

    def test_T_3039_a_quoted_block_form_is_cut_too(self):
        clean, noted = c.strip_provenance("> Fix the stale lock\n> (noticed by an agent in T-0002)\n")
        self.assertEqual(clean, "> Fix the stale lock")
        self.assertTrue(noted)

    def test_T_3039_captured_by_check_is_cut(self):
        clean, noted = c.strip_provenance("Captured by fm check: the lint is red\nkeep the rest")
        self.assertEqual(clean, "keep the rest")
        self.assertTrue(noted)

    def test_T_3039_the_users_own_words_pass_untouched(self):
        text = "Say what a noticed by an agent line is, in the docs.\nAnd keep (the words) as they are."
        self.assertEqual(c.strip_provenance(text), (text, False))

    def test_T_3039_the_baseline_capture_note_is_cut_from_raw(self):
        # the text _baseline writes: pinned through its helper, so a one-line wording fails here
        b = c.Brief.new("T-0907", "Baseline", "FIX", "S", raw=cli._baseline_text("Baseline red: `x` fails y."), source="discovered")
        self.assertNotIn("Captured by", b.section("Raw request"))
        self.assertTrue(c.is_noted(b))

    def test_T_3039_a_provenance_phrase_mid_sentence_is_not_cut(self):
        text = "The lint says (noticed by an agent) is a label users see."
        self.assertEqual(c.strip_provenance(text), (text, False))


class T3039BriefRawStaysClean(unittest.TestCase):
    def test_T_3039_a_new_brief_keeps_provenance_out_of_raw_and_marks_it(self):
        b = c.Brief.new("T-0900", "Fix the stale lock", "FIX", "S", raw=f"Fix the stale lock\n{NOTE}",
                        source="discovered")
        self.assertNotIn("noticed by an agent", b.section("Raw request"))
        self.assertEqual(b.section("Raw request").strip(), "> Fix the stale lock")
        self.assertTrue(c.is_noted(b))

    def test_T_3039_a_user_brief_without_provenance_is_not_noted(self):
        b = c.Brief.new("T-0901", "Fix the stale lock", "FIX", "S", raw="Fix the stale lock", source="user")
        self.assertFalse(c.is_noted(b))
        self.assertNotIn("noted", b.meta)

    def test_T_3039_a_legacy_raw_line_still_marks_the_brief(self):
        b = c.Brief.new("T-0902", "Fix the stale lock", "FIX", "S", raw="Fix the stale lock", source="user")
        b.set_section("Raw request", "> Fix the stale lock\n> (noticed by an agent in T-0002)\n")
        self.assertTrue(c.is_noted(b))

    def test_T_3039_a_users_request_quoting_the_phrase_mid_line_is_not_noted(self):
        b = c.Brief.new("T-0904", "Stop the lines", "FIX", "S", raw="Stop '(noticed by an agent; x)' lines", source="user")
        self.assertFalse(c.is_noted(b))
        self.assertIn("noticed by an agent", b.section("Raw request"))

    def test_T_3039_a_legacy_baseline_line_written_mid_line_still_marks_the_brief(self):
        b = c.Brief.new("T-0905", "Baseline", "FIX", "S", raw="Baseline", source="user")
        b.set_section("Raw request", "> Baseline red: `x` fails y. Captured by sampo check: the gates are red, so fix this.\n")
        self.assertTrue(c.is_noted(b))

    def test_T_3039_a_baseline_line_on_its_own_line_is_kept_out_of_raw(self):
        b = c.Brief.new("T-0906", "Baseline", "FIX", "S", raw="Baseline red: `x` fails y.\nCaptured by sampo check: the gates are red.",
                        source="discovered")
        self.assertEqual(b.section("Raw request").strip(), "> Baseline red: `x` fails y.")
        self.assertTrue(c.is_noted(b))

    def test_T_3039_the_mark_survives_a_save_and_reload(self):
        b = c.Brief.new("T-0903", "Fix the stale lock", "FIX", "S", raw=f"Fix the stale lock\n{NOTE}", source="discovered")
        again = c.Brief.parse(b.render())
        self.assertTrue(c.is_noted(again))
        self.assertNotIn("noticed by an agent", again.section("Raw request"))


class T3039WhoseWords(unittest.TestCase):
    def meaning(self, b):
        # one unproven clause, so _need_meaning labels it; the tower is preset so no tower is read
        with mock.patch("sampo.recall.meaning_unproven", return_value=[("Make the rune page fast", "no check")]):
            return c._need_meaning({"b": b, "p": None, "shared": {"tower": set()}})

    def test_T_3039_a_note_sampo_wrote_is_labelled_notes_not_the_users(self):
        b = c.Brief.new("T-0910", "Fix the stale lock", "FIX", "S", raw=f"Make the rune page fast\n{NOTE}", source="user")
        self.assertEqual(self.meaning(b)["whose"], "notes")

    def test_T_3039_the_users_own_ask_is_labelled_user(self):
        b = c.Brief.new("T-0911", "Fix the stale lock", "FIX", "S", raw="Make the rune page fast", source="user")
        self.assertEqual(self.meaning(b)["whose"], "user")

    def test_T_3039_users_words_leaves_a_note_out_and_keeps_the_users_own(self):
        noted = c.Brief.new("T-0912", "Fix the stale lock", "FIX", "S", raw=f"Fix the stale lock\n{NOTE}", source="discovered")
        user = c.Brief.new("T-0913", "Fix the stale lock", "FIX", "S", raw="Fix the stale lock", source="user")
        self.assertFalse(c._users_words(noted))
        self.assertTrue(c._users_words(user))


if __name__ == "__main__":
    unittest.main()
