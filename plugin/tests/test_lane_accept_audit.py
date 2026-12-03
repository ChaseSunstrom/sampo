"""T-4391: `sampo lane accept ID --audit LENS HOW RESULT` takes three values per audit. Typed with two values and a second
--audit (accept ID --audit intent '<text>' --audit adversary '<text>') it once recorded one audit and exited 0 with
nothing said about the dropped one. How it got past nargs=3: Python 3.14's argparse lets an option with a fixed count
take the next option string as its last value when it is one short, so the second --audit became the first audit's
RESULT, and 'adversary' and the text fell into the command's task-id list (nargs="*"), which accept never read. Every
triple is now read before anything is recorded or started: a known lens, a non-empty how and result, no value that is
one of the command's own option strings, and no words left over. The real command runs here (a temp project and lane): nothing starts a check or a land."""
# map-links: plugin/lib/sampo/train.py
import contextlib
import io
import os
import subprocess
import types
import unittest
from unittest import mock

from test_lane_land import LandCase, OLD

from sampo import cli
from sampo import core as c
from sampo import train

TWO = ["--audit", "intent", "reviewed the diff", "--audit", "adversary", "tried to break it"]


class AuditCase(LandCase):
    def lane(self, *a, checked=False, **k):  # T-4767: accept's own tests start from a lane with no run on record
        return super().lane(*a, checked=checked, **k)

    def setUp(self):
        super().setUp()
        self.spawned = []
        for name, ret in (("_spawn_check", (os.getpid(), os.path.join(self.tmp, "check.log"))),
                          ("spawn_land", (4242, "land.log"))):
            m = mock.patch.object(train, name, side_effect=lambda *a, _r=ret, **k: self.spawned.append(name) or _r)
            m.start()
            self.addCleanup(m.stop)
        self.p = c.find_project(self.repo)
        self.tid = self.lane(1, "f1.txt", when=OLD)

    def accept(self, *argv, check_flag=True):
        """The CLI's own parser and dispatch, in this process (the starts above are replaced)."""
        out, err = io.StringIO(), io.StringIO()
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = cli.main(["lane", "accept", self.tid, *argv])
                except SystemExit as e:
                    code = e.code
        finally:
            os.chdir(here)
        return code or 0, out.getvalue() + err.getvalue()
    def audits(self):
        return [lens for lens, _, _ in c.find_brief(self.p, self.tid).audits()]

    def nothing_happened(self):
        self.assertEqual(self.audits(), [])
        self.assertEqual(self.spawned, [])
        self.assertEqual(train.first_ids(self.p), [])


class TwoValues(AuditCase):
    def test_two_values_refused(self):
        """The two-value form: refused, the form and the lens it could not read named, nothing recorded or started."""
        code, text = self.accept(*TWO)
        self.assertNotEqual(code, 0, text)
        self.assertIn("--audit LENS HOW RESULT", text)
        self.assertIn("could not read the intent audit", text)
        self.assertIn("RESULT is the option --audit", text)
        self.nothing_happened()


class Malformed(AuditCase):
    def test_eaten_flag_refused(self):
        code, text = self.accept("--audit", "intent", "how", "--no-check")
        self.assertNotEqual(code, 0, text)
        self.assertIn("--audit LENS HOW RESULT", text)
        self.nothing_happened()
        code, text = self.accept("--audit", "intent", "--audit", "adversary", "result")
        self.assertNotEqual(code, 0, text)
        self.assertIn("--audit LENS HOW RESULT", text)
        self.nothing_happened()

    def test_unknown_lens_refused(self):
        code, text = self.accept("--audit", "intent", "how", "ok", "--audit", "vibes", "how", "ok")
        self.assertNotEqual(code, 0, text)
        self.assertIn("vibes", text)
        self.assertIn("--audit LENS HOW RESULT", text)
        self.nothing_happened()

    def test_empty_how_or_result_refused(self):
        for bad in (("intent", "", "ok"), ("intent", "how", ""), ("intent", "  ", "ok")):
            code, text = self.accept("--audit", *bad)
            self.assertNotEqual(code, 0, text)
            self.assertIn("--audit LENS HOW RESULT", text)
            self.nothing_happened()


class ThreeValues(AuditCase):
    def test_three_values_record_each_audit(self):
        code, text = self.accept("--audit", "intent", "read the diff", "no findings",
                                 "--audit", "adversary", "tried to break it", "none found")
        self.assertEqual(code, 0, text)
        self.assertEqual(sorted(self.audits()), ["adversary", "intent"])

    def test_three_values_once(self):
        code, text = self.accept("--audit", "intent", "read the diff", "no findings")
        self.assertEqual(code, 0, text)
        self.assertEqual(self.audits(), ["intent"])


class CloseStillRefuses(AuditCase):
    """T-4209: accept names the proof the close will still refuse a FIX lane for, advisory (the lane is still accepted)."""

    def as_type(self, kind, **sections):
        b = c.find_brief(self.p, self.tid)
        b.meta["type"] = kind
        for name, text in sections.items():
            b.set_section(name, text)
        c.save_brief(self.p, b)

    AUDIT = ("--audit", "intent", "read the diff", "no findings")

    def test_a_fix_with_no_red_green_proof_is_told_so(self):  # T-9061: the close gate refuses it before anything is recorded
        self.as_type("FIX")
        code, text = self.accept(*self.AUDIT)
        self.assertNotEqual(code, 0, text)
        self.assertRegex(text, rf"no red→green proof: sampo task prove {self.tid} --run")
        self.assertEqual(self.audits(), [], "nothing recorded: the close would refuse this lane")

    def test_a_fix_with_its_proof_waived_in_the_brief_is_not_told(self):
        self.as_type("FIX", **{"Regression test": "none: a doc line"})
        code, text = self.accept(*self.AUDIT)
        self.assertEqual(code, 0, text)
        self.assertNotIn("no red→green proof", text)

    def test_a_feature_lane_is_not_told(self):  # the control: only a FIX needs the proof
        code, text = self.accept(*self.AUDIT)
        self.assertEqual(code, 0, text)
        self.assertNotIn("no red→green proof", text)


class StackedBaseMovedOn(AuditCase):
    """T-5725 review: a stacked lane's base is its dependency's tip at brief time; the dependency may get another commit."""

    def stack(self):  # lane 1 is stacked on lane 2's tip (the brief's base), then lane 2 commits again
        dep = self.lane(2, "dep.txt", when=OLD)
        dpath = os.path.join(self.tmp, "lane2")
        lpath = os.path.join(self.tmp, "lane1")
        subprocess.run(["git", "-C", lpath, "merge", "-q", "--no-edit", f"foreman/lane2"], check=True, capture_output=True)
        b = c.find_brief(self.p, self.tid)
        b.meta["stacked_on"] = dep
        b.meta["depends_on"] = [dep]
        b.meta["big_base"] = subprocess.run(["git", "-C", dpath, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        c.save_brief(self.p, b)
        d = c.find_brief(self.p, dep)
        d.meta["lane"] = dpath
        c.save_brief(self.p, d)
        return dep, dpath

    def review(self):
        out = io.StringIO()
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                cli.main(["audit", "prep", self.tid])
        finally:
            os.chdir(here)
        with open(os.path.join(self.p.dir, "audits", f"{self.tid}.review.md"), encoding="utf-8") as f:
            return out.getvalue() + f.read()

    def test_review_and_accept_name_the_merge_when_the_dependency_moved_on(self):
        dep, dpath = self.stack()
        audit = ("--audit", "intent", "read the diff", "no findings")
        code, text = self.accept(*audit)
        self.assertNotIn("Stale base", text, "the dependency's tip is in this lane: nothing to say")
        self.assertNotIn("Stale base", self.review())
        with open(os.path.join(dpath, "more.txt"), "w") as f:
            f.write("later\n")
        subprocess.run(["git", "-C", dpath, "add", "more.txt"], check=True)
        subprocess.run(["git", "-C", dpath, "commit", "-qm", "dep again"], check=True, capture_output=True)
        tip = subprocess.run(["git", "-C", dpath, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        code, text = self.accept(*audit)
        self.assertIn("Stale base", text)
        self.assertIn(f"git merge {tip}", text)
        self.assertIn(dep, text)
        review = self.review()
        self.assertIn("Stale base", review)
        self.assertIn(f"git merge {tip}", review)


if __name__ == "__main__":
    unittest.main()
