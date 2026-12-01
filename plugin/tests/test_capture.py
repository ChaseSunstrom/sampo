"""T-9060: `sampo capture --new` always files a task, even when its title nearly repeats an open one. Without --new a
discovered or followup capture folds into an open task on a matching title or on a scope overlap beyond one shared
file; one named file in an open task's scope files a task of its own."""
from helpers import ForemanTestCase

from sampo import core as c


class CaptureNew(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def tasks(self):
        return c.load_briefs(self.p)

    def host(self, title, scope):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--scope", scope)["id"]

    def test_new_never_folds_onto_a_task_whose_scope_names_the_file(self):
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        before = len(self.tasks())
        out = self.fm("capture", "FIX: trunk is red: the scratch tree reset in plugin/lib/sampo/train.py fails after a "
                      "red union proof", "--new", "--source", "discovered").stdout
        self.assertIn("Captured as", out)
        self.assertNotIn(f"appended to {tid}", out)
        self.assertEqual(len(self.tasks()), before + 1, "a new task")
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Follow-ups captured").strip(), "", "the host's follow-ups are untouched")

    def test_new_never_folds_a_near_repeat_of_an_open_task(self):
        # --new files a task even when its title nearly repeats an open task of the same type: no refusal, no fold
        tid = self.host("Make the scratch tree reset survive a red union proof", "plugin/lib/sampo/train.py")
        before = len(self.tasks())
        r = self.fm("capture", "FIX: make the scratch tree reset survive a red union proof again", "--new",
                    "--source", "discovered")
        self.assertEqual(r.returncode, 0, "filed, not refused with exit 5")
        self.assertIn("Captured as", r.stdout)
        self.assertNotIn(f"folded into {tid}", r.stdout)
        self.assertNotIn("again", c.find_brief(self.p, tid).section("Log"))
        self.assertEqual(len(self.tasks()), before + 1, "a new task")

