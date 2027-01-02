"""What lanes left half-done in their first build: each class proves, where the user meets it, the part a first test only
proved in a helper (a finished builder brief, the review prep, the close of a lane)."""
# map-links: plugin/lib/sampo/lanes.py
import argparse
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import PLUGIN, ForemanTestCase

from sampo import core as c
from sampo import bus, cli, doctor, lanes, pilotsig, serve


UNIT = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n"


class WholeBrief(ForemanTestCase):
    """The text a builder really gets, from builder_brief to the file it reads."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("lane", "max", "20")

    def commit(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", rel], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", rel], check=True)

    def brief(self, scope, ac="ok :: true", step="do it"):
        tid = self.fm_json("task", "new", "x", "--type", "FEATURE", "--tier", "S", "--scope", scope, "--ac", ac,
                           "--step", step)["id"]
        self.fm("task", "set", tid, "approved=true")
        with contextlib.redirect_stdout(io.StringIO()):
            lanes.builder_brief(self.p, c.find_brief(self.p, tid), argparse.Namespace(model=None, json=False))
        with open(os.path.join(self.p.dir, "audits", f"{tid}.builder.md"), encoding="utf-8") as f:
            return f.read()

    def test_a_factory_scope_brief_tells_the_builder_to_stamp_the_security_record(self):  # T-11311
        self.commit("plugin/lib/sampo/factory/api.py", "def serve():\n    return 1\n")
        for scope in ("plugin/lib/sampo/factory/api.py", "plugin/lib/sampo/factory/new_part.py", "plugin/lib/sampo/**"):
            with self.subTest(scope=scope):
                text = self.brief(scope)
                self.assertEqual(text.count("## Factory security (T-10509)"), 1)
                self.assertIn("its `Hub code id:` line", text)
                self.assertIn("You don't write those", text)
        self.assertNotIn("## Factory security", self.brief("app/other.py"))

    def test_a_brief_marks_a_slow_check_its_steps_or_criteria_name_and_no_cheap_one(self):  # T-14811
        self.commit("plugin/tests/run.py", "")
        self.commit("plugin/tests/test_fast_equiv.py", UNIT)
        self.commit("plugin/tests/test_docs.py", UNIT)
        text = self.brief("app/a.py", ac="the scan passes :: python3 plugin/tests/run.py test_fast_equiv",
                          step="run a real _shape_run over the repo")
        self.assertEqual(text.count(lanes.HEAVY_NOTE), 2, "the criterion's line and the step's line")
        for line in text.splitlines():
            if lanes.HEAVY_NOTE in line:
                self.assertRegex(line, "test_fast_equiv|_shape_run")
        cheap = self.brief("app/a.py", ac="ok :: python3 plugin/tests/run.py test_docs", step="run test_docs")
        self.assertNotIn(lanes.HEAVY_NOTE, cheap)


class TrunkOfAMasterRepo(ForemanTestCase):
    def test_a_detached_checkout_of_a_master_only_repo_still_finds_trunk(self):  # T-13910: the lane's base is judged on it
        def git(*args):
            return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True).stdout.strip()
        git("commit", "-q", "--allow-empty", "-m", "newer")
        git("branch", "-m", "master")
        tip = git("rev-parse", "HEAD")
        git("checkout", "-q", "--detach", "HEAD~1")
        old = git("rev-parse", "HEAD")
        self.assertEqual(c._trunk_tip(self.repo, self.repo, old), tip, "trunk's tip, not the old commit checked out")
        git("branch", "main", old)
        self.assertEqual(c._trunk_tip(self.repo, self.repo, tip), old, "with both, main is the default as before")

    def test_a_lane_with_no_main_checkout_reads_trunk_from_its_default_branch(self):  # T-11494, T-9994: a bare repo's lane
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        bare, trunk, lane = (os.path.join(tmp, n) for n in ("app.git", "trunk", "lane"))

        def git(where, *args):
            return subprocess.run(["git", "-C", where, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                                  capture_output=True, text=True).stdout.strip()

        def commit(where, name):
            with open(os.path.join(where, name), "w", encoding="utf-8") as f:
                f.write("x\n")
            git(where, "add", name)
            git(where, "commit", "-qm", name)
            return git(where, "rev-parse", "HEAD")
        git(self.repo, "branch", "-M", "main")
        git(tmp, "clone", "-q", "--bare", self.repo, bare)
        git(bare, "worktree", "add", "-q", trunk, "main")
        start = git(trunk, "rev-parse", "HEAD")
        git(bare, "worktree", "add", "-q", "-b", "foreman/T-1", lane, "main")
        self.assertIsNone(c.main_worktree(lane))
        commit(lane, "own.txt")
        tip = commit(trunk, "trunk.txt")
        git(lane, "merge", "-q", "--no-edit", "main")
        b = SimpleNamespace(id="T-1", meta={"base": start})
        self.assertEqual(c.lane_base(lane, b), tip, "trunk.txt came with the merge: it is not the lane's own change")
        self.assertEqual(c._bare_trunk(lane), tip)
        self.assertEqual(c._bare_trunk(trunk), "", "the worktree with main out is no lane")
        self.assertEqual(c._bare_trunk(self.repo), "")


class PrintedOnATerminal(unittest.TestCase):
    def test_a_verbs_answer_shows_control_characters_as_codes_on_a_terminal_and_keeps_colour(self):  # T-14805
        class Screen(io.StringIO):
            tty = True

            def isatty(self):
                return self.tty
        text = "T-1: \x1b]0;owned\x07 \x1b[2Jgone\rforged \x9b1A \x1b[31mred\x1b[0m\ta\nb\r\n"
        for tty, want in ((True, "T-1: \\x1b]0;owned\\x07 \\x1b[2Jgone\\x0dforged \\x9b1A \x1b[31mred\x1b[0m\ta\nb\r\n\n"),
                          (False, text + "\n")):
            screen = Screen(newline="")
            screen.tty = tty
            with self.subTest(tty=tty), contextlib.redirect_stdout(screen):
                cli.out(SimpleNamespace(json=False), {}, text)
            self.assertEqual(screen.getvalue(), want)

            def verb(argv, row, console):  # a progress line on stderr holds task text too
                print(text, file=sys.stderr)
                raise SystemExit(2)
            err = Screen(newline="")
            err.tty = tty
            with self.subTest(stderr=tty), contextlib.redirect_stderr(err), mock.patch.object(cli, "_invoke", verb), \
                    mock.patch.object(cli, "_no_caller_rows", return_value=True), mock.patch.object(sys, "argv", ["sampo", "x"]):
                self.assertRaises(SystemExit, cli.main)
                self.assertIs(sys.stderr, err, "the stream is put back")
            self.assertEqual(err.getvalue(), want)


class RepoNearsTheArchiveCap(ForemanTestCase):
    def test_doctor_names_the_folder_that_fills_a_repo_before_its_scratch_copies_are_cut(self):  # T-14356
        os.makedirs(os.path.join(self.repo, "shots"))
        with open(os.path.join(self.repo, "shots", "big.png"), "wb") as f:
            f.write(b"x" * (3 << 20))
        subprocess.run(["git", "-C", self.repo, "add", "shots"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "shots"], check=True)
        p = SimpleNamespace(root=self.repo)
        self.assertEqual(doctor.check_repo_archive([p], cap=100 << 20).status, "PASS")
        near = doctor.check_repo_archive([p], cap=3 << 20)
        self.assertEqual((near.status, "most in shots 3" in near.detail), ("WARN", True), near.detail)

    def test_this_repo_fits_a_scratch_copy_whole(self):  # T-14356: past the cap every strict merge's repo-shape run is cut
        root = os.path.dirname(PLUGIN)
        if not os.path.exists(os.path.join(root, ".git")):
            self.skipTest("no git here: an installed copy")
        self.assertEqual(doctor.check_repo_archive([SimpleNamespace(root=root)]).status, "PASS")


class BatchReturnedHalfDone(unittest.TestCase):
    """T-13913 (T-9076): one worker builds a batch; it returned after some members, with no note why: the runner sends it on."""

    def waiting(self, done=("T-1",), child=None, note=False, **meta):
        lane = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, lane, True)
        if note:
            with open(os.path.join(lane, "ANDON.md"), "w") as f:
                f.write("which way?\n")
        ids = ["T-1", "T-2", "T-3"]
        host = SimpleNamespace(id="T-9", status="active", meta=dict(dict(
            run_batch=True, batch=ids, run_contracts=ids, lane_branch="foreman/T-9", returned_tip="a" * 40,
            builder="2026-12-01T00:00:00Z", builder_returned="2026-12-01T01:00:00Z"), **meta),
            steps=lambda: [SimpleNamespace(text=f"{t}: build it", done=t in done) for t in ids])
        with mock.patch.object(bus, "proc_state", return_value="stopped"), \
                mock.patch.object(serve, "_worker_holds", return_value=False), \
                mock.patch.object(serve, "_owns_retained", return_value=True), \
                mock.patch.object(pilotsig, "held", return_value=False), \
                mock.patch.object(pilotsig, "reviewing", return_value=False), \
                mock.patch.object(c, "intake_assigned", return_value=False), \
                mock.patch.object(cli, "_member_contract", side_effect=lambda b: b.id), \
                mock.patch.object(c, "find_brief", side_effect=lambda p, t: child or SimpleNamespace(
                    id=t, status="planned", meta={"batched_in": "T-9"})):
            return lanes._partial_run_batch(None, host, lane)

    def test_the_members_nobody_started_are_named(self):
        self.assertEqual(self.waiting(), "T-2, T-3")

    def test_a_finished_a_noted_a_reviewed_or_a_changed_batch_is_left_alone(self):
        self.assertEqual(self.waiting(done=("T-1", "T-2", "T-3")), "", "every member is built")
        self.assertEqual(self.waiting(done=()), "", "nothing was built: a stall, judged elsewhere")
        self.assertEqual(self.waiting(note=True), "", "its author named a blocker")
        self.assertEqual(self.waiting(accepted_at="2026-12-01T02:00:00Z"), "")
        self.assertEqual(self.waiting(child=SimpleNamespace(id="T-2", status="done", meta={"batched_in": "T-9"})), "")


class ChangesAskedReads(unittest.TestCase):
    def test_a_lane_whose_changes_asked_read_refused_is_not_read_again_on_each_turn(self):  # T-6899
        b = SimpleNamespace(meta={"lane": "/nowhere/lane", "returned_tip": "c" * 40})
        with mock.patch.object(lanes, "_changes_asked_ended", return_value=False) as read, \
                mock.patch.dict(lanes._CA_REFUSED, clear=True):
            for _ in range(3):  # the three stop checks of one turn
                self.assertFalse(lanes._ca_ended(None, b, None, fresh=False))
            self.assertEqual(read.call_count, 1)
            lanes._ca_ended(None, b, None, fresh=True)
            b.meta["returned_tip"] = "d" * 40
            lanes._ca_ended(None, b, None, fresh=False)
            self.assertEqual(read.call_count, 3, "a fresh read and a new return are read")


class CapOnAnOlderTip(unittest.TestCase):
    def test_a_give_up_on_a_tip_the_lane_moved_past_no_longer_frees_its_files(self):  # T-13912: the land takes the new tip
        lane = lambda **kw: SimpleNamespace(id="T-1", status="planned", meta=dict(resolve_reported="cap", **kw))  # noqa: E731
        old, new = "a" * 40, "b" * 40
        with mock.patch.object(lanes, "_stop", return_value=("", 0.0, "")):
            self.assertTrue(serve._off_land_path(lane(resolve_cap_tip=old), old, None), "given up on at this tip")
            self.assertFalse(serve._off_land_path(lane(resolve_cap_tip=old), new, None), "a new tip is on its way")
            self.assertTrue(serve._off_land_path(lane(), new, None), "a cap with no tip on record holds as before")


if __name__ == "__main__":
    unittest.main()
