"""T-5244: a programme checks what actually landed and never merges or runs the full suite again."""
import test_big_giant_wave as wave

from sampo import core as c


class GiantClose(wave.Programme):
    def events(self, giant):
        return [e["data"] for e in c.ledger_events(self.p, ("big_close",)) if e.get("task") == giant]

    def landed(self, integration):
        giant, kids = self.programme(integration=integration)
        for kid in kids:
            self.finish(kid, self.expand(kid))
            self.close(kid, check=True)
        return giant, kids

    def test_checks_the_build_once_even_with_the_programme_ref_at_head(self):
        giant, _ = self.landed("criterion: sees current build :: test -f latest.txt\n")
        head = self.commit("latest.txt")
        self.git("update-ref", f"refs/heads/big/{giant}", head, self.tip(giant))
        for _ in range(2):
            self.close(giant, env=wave.close.GATES_RED, check=True)
            self.assertEqual(self.git("rev-parse", "HEAD"), head)
            self.assertEqual(self.tip(giant), head)
            self.assertEqual(self.meta(giant)["big_closed"], head)
            self.assertEqual([e["sha"] for e in self.events(giant)], [head])

    def test_red_criterion_does_not_record_or_move_anything(self):
        giant, _ = self.landed(wave.close.CLOSE_RED)
        self.commit("latest.txt")
        before = self.snapshot(giant)
        r = self.close(giant)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("integration criterion", r.stdout + r.stderr)
        self.assertEqual(before, self.snapshot(giant))
        self.assertEqual(self.events(giant), [])

    def test_open_and_done_without_a_merge_both_hold_the_programme(self):
        giant, (a, b) = self.programme()
        self.finish(a, self.expand(a))
        self.close(a, check=True)
        for status in ("planned", "done"):
            if status == "done":
                kid = c.find_brief(self.p, b)
                kid.meta["status"] = status
                kid.meta["big_closed"] = self.commit("note", msg=f"Merge {b}: only a subject")
                c.save_brief(self.p, kid)
            before = self.snapshot(giant)
            r = self.close(giant)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn(b, r.stdout + r.stderr)
            self.assertEqual(before, self.snapshot(giant))
        self.assertEqual(self.events(giant), [])

    def test_edited_outcome_cannot_reuse_the_old_milestone_proof(self):
        giant, _ = self.landed(wave.close.CLOSE_OK)
        b = c.find_brief(self.p, giant)
        b.set_section("Breakdown", b.section("Breakdown").replace("stage 1 works", "a new outcome"))
        c.save_brief(self.p, b)
        r = self.close(giant)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("changed since expansion", r.stdout + r.stderr)
        self.assertFalse(self.events(giant))

    def test_reverted_milestone_holds_even_an_already_recorded_close(self):
        giant, (_, b) = self.landed(wave.close.CLOSE_OK)
        self.close(giant, check=True)
        self.git("revert", "-m", "1", "--no-edit", self.meta(b)["big_closed"])
        before = self.snapshot(giant)
        r = self.close(giant)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(b, r.stdout + r.stderr)
        self.assertEqual(before, self.snapshot(giant))
        self.assertEqual(len(self.events(giant)), 1)
