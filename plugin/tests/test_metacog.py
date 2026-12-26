"""T-0690 (Intelligence — metacognition and calibration): stated confidence scored against what happened, a competence
atlas of where work tends not to hold, and close-outs that flag rewritten criteria and suspiciously smooth runs."""
import os

from helpers import ForemanTestCase

from sampo import core as c


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def done(self, title, *extra, files=(), conf=None):
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        tid = c.load_briefs(self.p)[-1].id
        if conf is not None:
            self.fm("task", "set", tid, f"confidence={conf}")
        if files:
            self.fm("task", "set", tid, "--section", "Files touched", "--text", "".join(f"- {f}\n" for f in files))
        self.fm("task", "finish", tid, "--audit", "self", "--run", "true", *extra)
        return tid

    def fix_of(self, tid):
        self.fm("capture", f"Crash in what {tid} added", "--type", "FIX", "--tier", "S")


class Calibrate(Base):
    def test_stated_confidence_is_scored_against_outcomes_in_the_digest(self):
        a = self.done("One", conf=90)
        self.done("Two", conf=90)
        self.fix_of(a)
        self.assertNotEqual(self.fm("task", "set", "T-0002", "confidence=150", check=False).returncode, 0)
        out = self.fm("digest").stdout
        # T-2337: the ledger scores them (a stated number is a write-once row); two rows is too few to print buckets
        # T-2610: One's loss landed inside its open window, so it waits with Two and is named apart
        self.assertRegex(out, r"Calibration ledger: too few \(0 of 20 scored, 2 pending\)\n1 task or choice bet\(s\) "
                              r"missed inside a 30-day window still open")
        self.assertNotEqual(self.fm("task", "set", a, "confidence=10", check=False).returncode, 0)


class Atlas(Base):
    def test_atlas_groups_outcomes_by_file_and_focus_cautions_on_a_weak_one(self):
        ids = [self.done(f"Task {i}", files=["lib/a.py", f"lib/ok{i}.py"]) for i in range(3)]
        self.fix_of(ids[0])
        self.fix_of(ids[1])
        out = self.fm("outcomes", "--atlas").stdout
        self.assertRegex(out, r"lib/a\.py: 2 of 3 needed a later fix or revert")
        self.fm("task", "new", "Touch a again", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                "--step", "s", "--scope", "lib/a.py")
        tid = c.load_briefs(self.p)[-1].id
        self.assertRegex(self.fm("focus", tid).stdout, r"Caution: lib/a\.py: 2 of 3 tasks that touched it needed")


    def test_weak_areas_list_needs_two_bad_tasks_like_caution(self):  # T-2764: one bad task is an anecdote
        sets = [["lib/a.py", "lib/b.py"], ["lib/a.py"], ["lib/a.py", "lib/b.py"], ["lib/b.py"]]
        ids = [self.done(f"Task {i}", files=f) for i, f in enumerate(sets)]
        self.fix_of(ids[0])
        self.fix_of(ids[1])
        out = self.fm("outcomes", "--atlas").stdout
        self.assertRegex(out, r"lib/a\.py: 2 of 3")
        self.assertNotIn("lib/b.py", out)


class Honest(Base):
    def test_finish_flags_criteria_edited_after_focus_and_smooth_runs(self):
        with open(os.path.join(self.repo, "p.txt"), "w") as f:
            f.write("ok\n")
        self.fm("task", "new", "Parser", "--type", "FEATURE", "--tier", "M", "--interpretation", "Reading 1: a. Reading 2: b.", "--approach",
                "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a", "--ac", "parses every input :: grep -q ok p.txt",
                "--step", "work in p.txt", "--focus")
        self.fm("task", "ac", "T-0001", "edit", "1", "--text", "parses the common inputs")
        r = self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "grep -q ok p.txt", "--lens", "intent: ok",
                    "--lens", "edge: ok", "--docs", "none: a test", "--lesson", "l", check=False)
        err = r.stdout + r.stderr
        self.assertIn("criteria edited after work started", err)
        self.assertIn("parses every input → parses the common inputs", err)
        self.assertIn("suspiciously smooth", err)
        flags = [e for e in c.ledger_tail(self.p, 200) if e.get("event") == "closeout_flags"]
        # T-10428: the warning remains, but the first recorded run came after the edit.
        self.assertEqual(flags[-1]["data"]["kinds"], ["smooth"])
