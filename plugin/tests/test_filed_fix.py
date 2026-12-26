"""K02 (recurrence batch 6): a repeat of a failure names the fix filed for it and how far that fix got."""
from helpers import ForemanTestCase

from sampo import core as c
from sampo import recall


class FiledFix(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_no_hint_for_the_fix_itself_or_an_unrelated_or_dropped_capture(self):
        err = "sed: -e expression #1, char 3: unknown command: ','"
        for t in ("T-0901", "T-0902", "T-0903"):
            recall.note_failure(self.p, t, err)
        fix, = c.load_briefs(self.p)
        sig = recall.failure_signature(err)
        self.assertIsNone(recall.seen_before(self.p, sig, fix.id))
        self.assertIsNone(recall._filed_fix(self.p, "another failure", fix.id))
        fix.meta["status"] = "dropped"
        c.save_brief(self.p, fix)
        self.assertIsNone(recall.seen_before(self.p, sig, "T-0904"))

    def test_a_repeat_names_the_filed_fix_and_how_far_it_got(self):
        err = "sed: -e expression #1, char 3: unknown command: ','"
        for t in ("T-0901", "T-0902", "T-0903"):
            recall.note_failure(self.p, t, err)
        fix = [b.id for b in c.load_briefs(self.p, include_archive=True) if b.title.startswith("Recurring failure")][0]
        hint = recall.note_failure(self.p, "T-0904", err) or ""
        self.assertIn(f"known obstacle {fix} (captured", hint, "the filed fix and its status, not a bare failure")
        b = c.find_brief(self.p, fix)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        hint = recall.note_failure(self.p, "T-0905", err) or ""
        self.assertIn(f"known obstacle {fix} (done", hint, "a closed fix reads as done")
