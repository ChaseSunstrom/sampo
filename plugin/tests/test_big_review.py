"""T-5008 (slice of T-4224): `sampo big review ID` prints one audit brief for the combined diff of the big task's
integration branch (big/<ID>) since its cut, in the format `sampo audit prep` prints: one reviewer pass per wave,
not one per child. It writes the diff and the brief under audits/ and calls no model."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/core.py plugin/lib/sampo/cli.py
# map-links: plugin/lib/sampo/bigview.py plugin/lib/sampo/lanes.py plugin/lib/sampo/auditrun.py
import json
import os

import test_big_run as tbr

from sampo import big
from sampo import core as c


class Review(tbr.Base):
    def wave(self):
        """A big task whose branch got two children's merges, and a build head that moved on after the cut."""
        tid, kids = self.big()
        big.branch(self.p, c.find_brief(self.p, tid))
        self.git("checkout", "-q", f"big/{tid}")
        self.commit("parser.py", "def parse():\n    return 1\n", msg=f"Merge {kids['c1']}: Parser")
        self.commit("runner.py", "def run():\n    return 2\n", msg=f"Merge {kids['c2']}: Runner")
        self.git("checkout", "-q", "-")
        self.commit("elsewhere.txt", "not part of the wave\n")
        return tid, kids

    def diff_of(self, tid):
        with open(os.path.join(self.p.dir, "audits", f"{tid}.diff"), encoding="utf-8") as f:
            return f.read()

    def test_one_brief_for_the_waves_combined_diff(self):
        tid, _ = self.wave()
        out = self.fm("big", "review", tid).stdout
        self.assertIn("Review brief", out, "the format audit prep prints")
        diff = self.diff_of(tid)
        self.assertIn("parser.py", diff)
        self.assertIn("runner.py", diff, "both children's work is in the one diff")
        self.assertNotIn("elsewhere.txt", diff, "the build branch's own later commits are not the wave's")
        with open(os.path.join(self.p.dir, "audits", f"{tid}.review.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn(f"Read-only audit of task {tid}", text)
        self.assertIn(f"big/{tid}", text, "the brief says which range it reviews")
        self.assertIn(self.meta(tid)["big_cut"][:12], text)

    def test_json_carries_what_audit_prep_carries(self):
        tid, _ = self.wave()
        got = json.loads(self.fm("big", "review", tid, "--json").stdout)
        self.assertEqual(got["base"], self.meta(tid)["big_cut"])
        self.assertTrue(got["brief"].endswith(f"{tid}.review.md"))
        self.assertTrue(os.path.exists(got["brief"]))
        self.assertIn("lenses", got)

    def test_print_puts_the_brief_on_stdout(self):
        tid, _ = self.wave()
        out = self.fm("big", "review", tid, "--print").stdout
        self.assertIn(f"Read-only audit of task {tid}", out)

    def test_a_second_run_gives_the_same_brief(self):
        tid, _ = self.wave()
        first = json.loads(self.fm("big", "review", tid, "--json").stdout)
        again = json.loads(self.fm("big", "review", tid, "--json").stdout)
        self.assertEqual((first["base"], first["brief"]), (again["base"], again["brief"]))

    def test_after_a_sync_the_build_branchs_own_commits_are_not_the_waves(self):
        tid, _ = self.wave()
        self.fm("big", "sync", tid)
        self.assertEqual(self.git("show", f"big/{tid}:elsewhere.txt"), "not part of the wave", "the sync landed it")
        self.fm("big", "review", tid)
        diff = self.diff_of(tid)
        self.assertIn("parser.py", diff)
        self.assertNotIn("elsewhere.txt", diff, "the merge of the build branch is not work of the wave")

    def test_no_integration_branch_yet_is_refused_and_makes_none(self):
        tid, _ = self.big()
        r = self.fm("big", "review", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no integration branch", r.stdout + r.stderr)
        self.assertEqual(self.git("branch", "--list", "big/*"), "", "a review reads: it never cuts the branch")

    def test_a_branch_with_no_work_on_it_is_refused(self):
        tid, _ = self.big()
        big.branch(self.p, c.find_brief(self.p, tid))
        r = self.fm("big", "review", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("nothing", r.stdout + r.stderr)

    def test_a_task_that_is_not_big_is_refused(self):
        self.fm("task", "new", "Small thing", "--type", "FEATURE", "--tier", "S", "--ac", "x :: true", "--step", "do it")
        tid = "T-%04d" % max(c.id_num(b.id) for b in c.load_briefs(self.p))
        r = self.fm("big", "review", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not a big task", r.stdout + r.stderr)

    def test_a_missing_id_is_a_usage_error(self):
        r = self.fm("big", "review", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("needs the big task's ID", r.stdout + r.stderr)
