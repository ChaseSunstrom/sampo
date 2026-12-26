"""T-5243: a milestone goes through the reviewed build merge, then its programme may follow."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/core.py plugin/lib/sampo/cli.py
# map-links: plugin/lib/sampo/bigview.py plugin/lib/sampo/lanes.py plugin/lib/sampo/train.py plugin/lib/sampo/close4.py
import test_big_giant_wave as wave

from sampo import big, core as c


class MilestoneClose(wave.Programme):
    def ready(self, integration=wave.close.CLOSE_OK):
        giant, (a, b) = self.programme(after=True)
        self.finish(a, self.expand(a, integration))
        return giant, a, b

    def test_merge_propagates_to_next_milestone_and_recovers_after_interruption(self):
        giant, a, b = self.ready()
        before = self.tip(giant)
        tip = self.tip(a)
        result = self.close(a)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("show", "-s", "--format=%P", head).split(), [before, tip])
        self.assertEqual(self.tip(giant), head)
        self.assertEqual(self.meta(a)["big_closed"], head)
        self.assertEqual([x["id"] for x in self.run_json(giant)["plan"]], [b])
        # A crash after the commit and bookkeeping, but before the programme ref moved.
        self.git("update-ref", f"refs/heads/big/{giant}", before, head)
        self.assertEqual(self.close(a).returncode, 0)
        self.assertEqual(self.tip(giant), head)
        self.assertEqual(self.close(a).returncode, 0)
        self.assertEqual(self.merges_since(before), [head])
        self.assertEqual(self.git("show", "HEAD:CHANGELOG.md").count(f"({a})"), 1)

    def test_divergent_programme_ref_is_left_intact_and_work_is_not_lost(self):
        giant, a, _ = self.ready()
        old = self.tip(giant)
        private = self.git("commit-tree", f"{old}^{{tree}}", "-p", old, "-m", "programme only")
        self.git("update-ref", f"refs/heads/big/{giant}", private, old)
        r = self.close(a)
        self.assertIn(f"sampo big sync {giant}", r.stdout + r.stderr)
        self.assertEqual(self.tip(giant), private)
        self.assertEqual(self.meta(a)["big_closed"], self.git("rev-parse", "HEAD"))
        self.assertNotEqual(self.git("rev-parse", "HEAD"), old)
        self.assertNotIn(private, self.git("rev-list", "HEAD").splitlines())

    def test_criteria_see_current_build_and_full_gate_must_still_pass(self):
        giant, a, _ = self.ready("criterion: current build :: test -f arrived.txt\n")
        before = self.tip(giant)
        head = self.commit("arrived.txt")
        red = self.close(a, env=wave.close.GATES_RED)
        self.assertNotEqual(red.returncode, 0)
        self.assertIn("full gates are red", red.stdout + red.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(self.tip(giant), before)
        self.assertNotIn("big_closed", self.meta(a))
        self.assertEqual(self.close(a).returncode, 0)

    def test_non_giant_big_ancestor_cannot_be_bypassed(self):
        a, kids = self.parent()
        other = self.make(title="Other parent")
        b = c.find_brief(self.p, a)
        b.meta["parent"] = other
        c.save_brief(self.p, b)
        self.finish(a, kids)
        before = self.snapshot(a)
        r = self.close(a)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(other, r.stdout + r.stderr)
        self.assertEqual(self.snapshot(a), before)
