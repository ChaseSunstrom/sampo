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


class WidenScope(AuditCase):
    def test_one_accept_with_a_reason_takes_the_lanes_other_files_into_the_scope(self):
        """T-12345: the refusal names every file and the option; the next accept adds them, logs the reason and queues."""
        lane = os.path.join(self.tmp, "lane1")
        for n in range(10):
            with open(os.path.join(lane, f"g{n}.txt"), "w", encoding="utf-8") as f:
                f.write("x\n")
        self.git("add", "-A", cwd=lane)
        self.git("commit", "-qm", "More files", cwd=lane)
        b = c.find_brief(self.p, self.tid)
        b.meta["scope"] = ["f1.txt"]
        c.save_brief(self.p, b)
        code, text = self.accept()
        self.assertNotEqual(code, 0, text)
        self.assertIn("--widen", text)
        for n in range(10):  # the scope line alone stops at eight
            self.assertIn(f"g{n}.txt", text)
        self.assertNotEqual(self.accept("--widen", " ")[0], 0, "a blank reason is no reason")
        self.assertEqual(c.find_brief(self.p, self.tid).meta["scope"], ["f1.txt"], "a refused accept widens nothing")
        self.nothing_happened()
        with mock.patch.object(train, "_first_state", return_value="held"), \
                mock.patch("sampo.lanes.review_hold", return_value="held: a security finding is unanswered"):
            code, text = self.accept("--widen", "the fix needs its data files")
        self.assertNotEqual(code, 0, text)
        held = c.find_brief(self.p, self.tid)
        self.assertEqual(held.meta["scope"], ["f1.txt"], "the review hold is a refusal too")
        self.assertNotIn("widened at accept", held.section("Log"))
        self.assertIn("a security finding is unanswered", text)
        with mock.patch("sampo.lanes.awaiting_merge", return_value=[]):
            code, text = self.accept("--widen", "the fix needs its data files")
        self.assertIn("--widen not applied: the lane was not queued", text)
        self.assertEqual(c.find_brief(self.p, self.tid).meta["scope"], ["f1.txt"])
        code, text = self.accept("--widen", "the fix needs its data files")
        self.assertEqual(code, 0, text)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.meta["scope"], ["f1.txt", *(f"g{n}.txt" for n in range(10))])
        self.assertRegex(b.section("Log"), r"scope: widened at accept by g0\.txt.*: the fix needs its data files")
        self.assertTrue(self.spawned, text)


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


class ReviewedTree(AuditCase):
    def test_accept_reads_the_lane_once_before_criteria_and_once_after(self):
        lane = c.find_brief(self.p, self.tid).meta["lane"]
        events = []
        read = c.worktree_tree

        def capture(root, *args, **kw):
            if os.path.realpath(root) == os.path.realpath(lane) and not c.held_tree(root):
                events.append("snapshot")
            return read(root, *args, **kw)

        def passed(*args, **kw):
            events.append("criteria")
            return []

        with mock.patch.object(c, "worktree_tree", side_effect=capture), \
                mock.patch.object(train, "_criteria_red", side_effect=passed):
            code, text = self.accept("--audit", "intent", "read the diff", "no findings")
        self.assertEqual(code, 0, text)
        self.assertEqual(events, ["snapshot", "criteria", "snapshot"])
        self.assertEqual(self.audits(), ["intent"])

    def test_edit_after_audit_before_close_still_refuses_acceptance(self):
        review = train._accept_gaps

        def edited(b, path, *args, **kw):
            gaps = review(b, path, *args, **kw)
            self.assertEqual(gaps, [])
            with open(os.path.join(path, "f1.txt"), "a") as f:
                f.write("not reviewed\n")
            return gaps

        with mock.patch.object(train, "_accept_gaps", side_effect=edited):
            code, text = self.accept("--audit", "intent", "read the diff", "no findings")
        self.assertNotEqual(code, 0, text)
        self.assertRegex(text, "uncommitted or ignored changes|changed during review")
        self.nothing_happened()

    def test_main_checkout_fallback_never_receives_the_lane_snapshot(self):
        b = c.find_brief(self.p, self.tid)
        lane = b.meta["lane"]
        tree = c.worktree_tree(lane)
        self.assertTrue(tree)

        class Stop(Exception):
            pass

        with mock.patch.object(c, "find_project", return_value=None), \
                mock.patch.object(cli, "_task_view", side_effect=Stop) as view, self.assertRaises(Stop):
            train._close_refusals(self.p, b, lane, snapshot=tree)
        self.assertIs(view.call_args.args[0], self.p)
        self.assertIsNone(view.call_args.kwargs.get("snapshot"))

    def test_preflight_and_the_pilots_gap_read_each_capture_the_lane_once(self):
        from sampo import lanes
        b = c.find_brief(self.p, self.tid)
        lane = b.meta["lane"]
        read = c.worktree_tree
        for check in (lambda: lanes.preflight(self.p, b, self.repo, types.SimpleNamespace(no_check=False, json=False)),
                      lambda: lanes.accept_gaps(self.p, b, self.repo, lane)):
            seen = []

            def capture(root, *a, **k):
                if os.path.realpath(root) == os.path.realpath(lane) and not c.held_tree(root):  # a held answer reads no file
                    seen.append(root)
                return read(root, *a, **k)

            with self.subTest(check=check), mock.patch.object(c, "worktree_tree", side_effect=capture):
                check()
                self.assertEqual(len(seen), 1)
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

    def test_a_lead_accept_records_its_audits_with_the_tip_and_the_lead_flag(self):  # T-11483
        code, text = self.accept("--audit", "intent", "read the diff", "no findings")
        self.assertEqual(code, 0, text)
        lane = c.find_brief(self.p, self.tid).meta["lane"]
        tip = subprocess.run(["git", "-C", lane, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        evs = [e for e in c.ledger_events(self.p, ("audit",)) if e.get("task") == self.tid]
        self.assertEqual(len(evs), 1)
        self.assertEqual(evs[0].get("data", {}).get("tip"), tip[:12])
        self.assertIs(evs[0].get("data", {}).get("lead"), True)

    def test_a_repeat_lead_accept_still_logs_its_lead_audit(self):  # T-11483: a deduped audit logs no event unless the lead's is kept
        for _ in range(2):
            code, text = self.accept("--audit", "intent", "read the diff", "no findings")
            self.assertEqual(code, 0, text)
        lane = c.find_brief(self.p, self.tid).meta["lane"]
        tip = subprocess.run(["git", "-C", lane, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        evs = [e for e in c.ledger_events(self.p, ("audit",)) if e.get("task") == self.tid]
        self.assertEqual(len(evs), 2, "the repeat accept's audit is logged too")
        self.assertTrue(all(e.get("data", {}).get("lead") is True and e["data"].get("tip") == tip[:12] for e in evs))

    def test_an_accept_from_inside_a_lane_is_not_a_leads(self):  # T-11483: a builder's audits never answer a pilot's lens line
        lane = c.find_brief(self.p, self.tid).meta["lane"]
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            self.assertTrue(train._accept_from_main(self.p), "control: the main checkout is the lead's")
            os.chdir(lane)
            self.assertFalse(train._accept_from_main(self.p))
            os.chdir(self.repo)
            with mock.patch.dict(os.environ, {c.HEADLESS_ENV: "1"}):  # a headless pilot runs as a builder from main too
                self.assertFalse(train._accept_from_main(self.p))
            with mock.patch.dict(os.environ, {"FOREMAN_DRIVE_TASK": self.tid}):  # a builder's shell that cd'd out to main
                self.assertFalse(train._accept_from_main(self.p))
        finally:
            os.chdir(here)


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
        code, text = self.accept(*audit)  # T-10616: an idle lane takes the moved dependency in itself, and is not queued
        self.assertIn(f"{self.tid}: merged {tip[:12]}", text)
        self.assertNotIn("Stale base", self.review(), "merged in: nothing is stale any more")
        # N-07 (T-10616): the merge moved the lane's tip past the one it was reviewed at: that new tip is held until reviewed
        from sampo import lanes
        b = c.find_brief(self.p, self.tid)
        new_tip = self.head(os.path.join(self.tmp, "lane1"))
        self.assertNotEqual(new_tip, "", "the lane has a tip")
        self.assertTrue(lanes._review_hold(b, new_tip), "the merged tip has no review of its own: it is held")

    def head(self, path):
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def move_dep(self, dpath, name, text):
        with open(os.path.join(dpath, name), "w") as f:
            f.write(text)
        subprocess.run(["git", "-C", dpath, "add", name], check=True)
        subprocess.run(["git", "-C", dpath, "commit", "-qm", "dep again"], check=True, capture_output=True)
        return self.head(dpath)

    def test_a_moved_dependency_is_merged_into_an_idle_stacked_lane(self):  # T-10616
        from sampo import lanes
        dep, dpath = self.stack()
        tip = self.move_dep(dpath, "more.txt", "later\n")
        lpath = os.path.join(self.tmp, "lane1")
        before = self.head(lpath)
        line = lanes.restack_stale(self.p, c.find_brief(self.p, self.tid), busy=[])
        self.assertIn(f"{self.tid}: merged {tip[:12]}", line)
        self.assertNotEqual(self.head(lpath), before)
        self.assertEqual(subprocess.run(["git", "-C", lpath, "merge-base", "--is-ancestor", tip, "HEAD"]).returncode, 0)
        self.assertEqual(lanes.stale_stack(self.p, c.find_brief(self.p, self.tid)), "", "nothing is stale once merged")

    def test_a_moved_dependency_waits_while_a_builder_stands_in_the_lane(self):  # T-10616
        from sampo import lanes
        dep, dpath = self.stack()
        self.move_dep(dpath, "more.txt", "later\n")
        lpath = os.path.join(self.tmp, "lane1")
        before = self.head(lpath)
        line = lanes.restack_stale(self.p, c.find_brief(self.p, self.tid), busy=[lpath])
        self.assertIn("not merged: a builder is in the lane", line)
        self.assertEqual(self.head(lpath), before)

    def test_a_conflicting_merge_is_aborted_and_the_lane_is_left_as_it_was(self):  # T-10616
        from sampo import lanes
        dep, dpath = self.stack()
        lpath = os.path.join(self.tmp, "lane1")
        with open(os.path.join(lpath, "dep.txt"), "w") as f:
            f.write("lane edit\n")
        subprocess.run(["git", "-C", lpath, "commit", "-qam", "lane edits dep.txt"], check=True, capture_output=True)
        self.move_dep(dpath, "dep.txt", "dep edit\n")
        before = self.head(lpath)
        line = lanes.restack_stale(self.p, c.find_brief(self.p, self.tid), busy=[])
        self.assertIn("the merge conflicts: aborted", line)
        self.assertEqual(self.head(lpath), before)
        self.assertNotEqual(subprocess.run(["git", "-C", lpath, "rev-parse", "-q", "--verify", "MERGE_HEAD"],
                                           capture_output=True).returncode, 0, "no merge is left half done")
        self.assertEqual(len(list(c.ledger_events(self.p, ["stack_remerge_conflict"]))), 1)

    def test_a_merge_git_could_not_make_is_told_in_gits_words_and_asks_for_no_resolver(self):
        from sampo import lanes
        dep, dpath = self.stack()
        tip = self.move_dep(dpath, "more.txt", "later\n")
        lpath = os.path.join(self.tmp, "lane1")
        before = self.head(lpath)

        def tried(words):
            line = lanes.restack_stale(self.p, c.find_brief(self.p, self.tid), busy=[])
            self.assertRegex(line, r"git could not merge it \(exit \d+: .*" + words)
            self.assertIn("the lane is as it was; the next accept tries it again", line)
            self.assertNotRegex(line, "conflict|resolver")
            self.assertEqual(self.head(lpath), before)
        with mock.patch.object(c, "lane_call", return_value=None):  # git was never started
            tried("could not be listed")
        with open(os.path.join(lpath, "more.txt"), "w") as f:  # git refuses before it merges anything
            f.write("mine\n")
        tried("would be overwritten by merge")
        self.assertEqual(len(list(c.ledger_events(self.p, ["stack_remerge_failed"]))), 2)
        self.assertEqual(list(c.ledger_events(self.p, ["stack_remerge_conflict"])), [])
        os.remove(os.path.join(lpath, "more.txt"))
        self.assertIn(f"{self.tid}: merged {tip[:12]}", lanes.restack_stale(self.p, c.find_brief(self.p, self.tid), busy=[]))


class SwallowedOptionValues(AuditCase):
    """T-4414: a multi-value option reads the next option as one of its values (argparse does), so `--evidence CMD --why x`
    recorded "--why" as the RESULT. Each such form is refused before anything is written, and a full pair still passes."""

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = cli.main(list(argv))
                except SystemExit as e:
                    code = e.code
        finally:
            os.chdir(here)
        return code or 0, out.getvalue() + err.getvalue()

    def test_the_swallowed_flag_is_refused_and_nothing_is_written(self):
        before = list(c.find_brief(self.p, self.tid).evidence())
        for argv, option in ((("task", "step", self.tid, "done", "1", "--evidence", "CMD", "--why", "x"), "--evidence"),
                             (("task", "ac", self.tid, "check", "1", "--evidence", "CMD", "--why", "x"), "--evidence"),
                             (("relate", "--drop", "T-2", "--no-child"), "--drop"),
                             (("fold", "check", "--mark", "T-2", "--why", "x"), "--mark"),
                             (("exam", "models", "--compare", "base", "--trend"), "--compare")):
            code, text = self.run_cli(*argv)
            self.assertNotEqual(code, 0, (argv, text))
            self.assertIn(f"{option} read the option", text, argv)
            self.assertEqual(list(c.find_brief(self.p, self.tid).evidence()), before, argv)

    def test_a_full_pair_passes_and_an_empty_value_is_refused(self):
        step = cli._command_parser("task", "step")
        self.assertIsNone(cli._bad_option_value(step, [("CMD", "pytest -q"), ("RESULT", "3 passed")]))
        self.assertEqual(cli._bad_option_value(step, [("CMD", "pytest -q"), ("RESULT", " ")]), ("RESULT", " ", "empty"))


if __name__ == "__main__":
    unittest.main()
