"""T-10590: sampo lane merge --now IDS --why REASON lands chosen accepted lanes in minutes while the pipeline is stuck
(2026-12-03: three classes red on trunk made every train blame and cull every lane). It keeps the guard replay, the private
terms, the conflict check and a compile smoke; it runs only the touched classes, on trunk and on the merged tree at once,
forgives a class red on both and refuses a lane only for a class the merge newly turns red, named by an alone-probe, while the
others land. It needs the force-merge grant (the user's standing core yes), logs a fast_merge event, and its post-merge verify
runs behind: a red it finds files an urgent fix task. Toy repos: the gate is a counter, the affected tests are unittest files."""
# map-links: plugin/lib/sampo/fastmerge.py
import json
import os
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import unittest
from unittest import mock

from test_lane_train import TrainCase

from sampo import cli
from sampo import core as c
from sampo import fastmerge, lanes, selfgate, train

TEST = "import unittest\nclass {0}(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue({1})\n"
OLD = TEST.format("Old", "False")  # the class trunk is red on


class FastBase(TrainCase):
    def setUp(self):
        super().setUp()
        self.fm("check", "affected", "python3 -m unittest {tests}")
        self.p = c.find_project(self.repo)
        for k, v in (("FOREMAN_NO_BACKGROUND", "1"), ("FM_POSTMERGE_CMD", "true")):
            os.environ[k] = v
            self.addCleanup(os.environ.pop, k, None)

    def grant(self, on=True):
        c.update_meta(self.p, standing={"core": {"at": c.now(), "task": "T-0", "why": "test"}} if on else {})

    def trunk_red(self):
        """test_old.py: a class red on trunk, so a lane that touches it runs it on both sides."""
        with open(os.path.join(self.repo, "test_old.py"), "w") as f:
            f.write(OLD)
        self.git("add", "test_old.py")
        self.git("commit", "-qm", "a red class on trunk")

    def head(self):
        return self.git("rev-parse", "HEAD")

    def now(self, *ids, why="trunk is red on three classes"):
        return fastmerge.merge_now(self.p, list(ids), why)


class FastMergeClosesMerged(FastBase):
    """T-12609: only the explicit judged quick path owes a best-effort finish here."""

    def ready(self, ac="true"):
        self.grant()
        tid = self.lane(1, "test_fine.py", TEST.format("Fine", "True"), ac=ac)
        self.fm("task", "audit", tid, "self", "reviewed the lane diff", "no findings")
        return tid

    def test_a_quick_land_closes_its_audited_lane_with_real_checks_in_the_same_call(self):
        tid = self.ready()
        got = json.loads(self.fm("lane", "merge", "--now", tid, "--why", "test", "--json").stdout)
        self.assertEqual(got["merged"], [tid])
        self.assertEqual(got.get("closed"), [tid], got)
        self.assertEqual(got.get("hand"), [])
        self.assertEqual(c.find_brief(self.p, tid).status, "done")

    def test_a_failed_criterion_keeps_the_merge_open(self):
        tid = self.ready("false")
        got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        self.assertEqual(got.get("closed"), [])
        self.assertEqual([t for t, _ in got.get("hand", [])], [tid])
        self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_the_next_closer_can_recover_a_busy_lock_without_false_delivery(self):
        tid = self.ready()
        with c.lock(os.path.join(self.p.dir, "land"), timeout=0):
            got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        self.assertEqual(got.get("closed"), [])
        self.assertIn("busy", got.get("close_note", ""))
        self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_busy_first_follow_up_still_records_the_next_lanes_missing_audit(self):
        self.grant()
        first = self.lane(1, "one.txt")
        second = self.lane(2, "two.txt")
        follow = fastmerge._follow_up

        def busy_first(p, tid, target, why):
            if tid == first:
                with c.lock(p.dir, timeout=0):
                    return follow(p, tid, target, why)
            return follow(p, tid, target, why)

        with mock.patch.object(fastmerge, "_follow_up", side_effect=busy_first):
            got = self.now(first, second)
        self.assertEqual(got["merged"], [first, second], got)
        self.assertEqual(got["closed"], [])
        self.assertEqual(got["hand"], [(first, train.MISSING_AUDIT), (second, train.MISSING_AUDIT)])
        note = "quick merge follow-up: " + train.MISSING_AUDIT
        self.assertNotIn(note, c.find_brief(self.p, first).section("Log"))
        self.assertEqual(c.find_brief(self.p, second).section("Log").count(note), 1)
        self.assertIn(first, got["close_note"])
        self.assertNotIn(second, got["close_note"])
        self.assertNotIn(self.p.dir, got["close_note"])
        for tid in (first, second):
            self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_unreadable_private_terms_withhold_only_the_affected_reason_and_keep_follow_ups(self):
        from sampo import train
        tid = self.ready()
        second = self.lane(2, "second.txt")
        self.fm("task", "audit", second, "self", "reviewed the second lane", "no findings")
        reason = "withheld refusal detail"
        screen = c.redact_local

        def unreadable(text, *args, **kwargs):
            if reason in text:
                raise c.PrivateTermsUnreadable(c.PRIVATE_UNREADABLE)
            return screen(text, *args, **kwargs)

        left = [(tid, reason), (second, "missing proof")]
        with mock.patch.object(train, "close_landed", return_value=([], left)), \
                mock.patch.object(c, "redact_local", side_effect=unreadable):
            got = self.now(tid, second)
        self.assertEqual(got["merged"], [tid, second])
        self.assertEqual(got["closed"], [])
        self.assertEqual(got["hand"], [(tid, c.PRIVATE_UNREADABLE), (second, "missing proof")])
        for task, why in got["hand"]:
            row = c.find_brief(self.p, task)
            self.assertEqual(row.section("Log").count("quick merge follow-up: " + why), 1)
            self.assertNotIn(row.status, c.CLOSED)
        self.assertNotIn(reason, str(got))
        brief = c.find_brief(self.p, tid)
        self.assertNotIn(reason, brief.section("Log"))
        self.assertNotIn(brief.status, c.CLOSED)

    def test_close_error_cannot_undo_the_merge_or_claim_a_finish(self):
        from sampo import train
        tid = self.ready()
        with mock.patch.object(train, "close_landed", side_effect=OSError("private output")):
            got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        self.assertEqual(got.get("closed"), [])
        self.assertIn("OSError", got.get("close_note", ""))
        self.assertNotIn("private output", str(got))
        self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_no_postmerge_record_leaves_the_audited_lane_open(self):
        from sampo import train
        tid = self.ready()
        with mock.patch.object(lanes, "pm_record", return_value=None), mock.patch.object(train, "close_landed") as closer:
            got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        closer.assert_not_called()
        self.assertIn("verification was not registered", got["hand"][0][1])
        self.assertNotIn("no post-merge suite", fastmerge.render(got))
        self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_no_suite_identifies_the_missing_check_without_promising_a_run(self):
        tid = self.ready()
        os.environ.pop("FM_POSTMERGE_CMD")
        self.assertFalse(lanes.pm_cmd(self.repo, p=self.p))
        with mock.patch.object(train, "close_landed") as closer:
            got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        self.assertEqual(got["closed"], [])
        closer.assert_not_called()
        self.assertFalse(lanes.pm_records(self.p))
        self.assertIn("no post-merge suite configured", dict(got["hand"])[tid])
        report = fastmerge.render(got)
        self.assertIn("no post-merge suite configured", report)
        self.assertNotIn("verification still required", report)
        self.assertNotIn("Post-merge verification runs separately", report)
        self.assertNotIn("the verify behind runs", report)
        b = c.find_brief(self.p, tid)
        self.assertIn("no post-merge suite configured", b.section("Log"))
        self.assertNotIn(b.status, c.CLOSED)

    def test_capture_error_is_not_a_missing_suite_or_proof(self):
        tid = self.ready()
        with mock.patch.object(lanes, "pm_record", side_effect=OSError("private output")), \
                mock.patch.object(train, "close_landed") as closer:
            got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        self.assertEqual(got["closed"], [])
        closer.assert_not_called()
        self.assertIn("could not confirm post-merge verification", dict(got["hand"])[tid])
        self.assertNotIn("private output", str(got))
        self.assertNotIn("no post-merge suite", fastmerge.render(got))
        self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_registration_cannot_substitute_for_a_fresh_audit(self):
        self.grant()
        tid = self.lane(1, "one.txt")
        b = c.find_brief(self.p, tid)
        b.add_audit("self", "an older tip", "no findings", ts="2001-01-01T00:00:00Z")
        c.save_brief(self.p, b)
        got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        self.assertEqual(got["closed"], [])
        self.assertEqual(lanes.pm_records(self.p)[self.head()]["task"], tid)
        self.assertIn("audits predate the lane tip", dict(got["hand"])[tid])
        self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_a_newer_stop_is_neither_overwritten_nor_sent_for_close(self):
        from sampo import train
        tid = self.ready()
        def change(p, main):
            cli.mutate(p, tid, lambda b: b.meta.update(lane_stop="operator hold"), "test_hold")
        with mock.patch.object(lanes, "pm_spawn", side_effect=change), mock.patch.object(train, "close_landed") as closer:
            got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        closer.assert_not_called()
        self.assertEqual(c.find_brief(self.p, tid).meta["lane_stop"], "operator hold")
        self.assertNotIn("quick merge follow-up", c.find_brief(self.p, tid).section("Log"))

    def test_a_stop_during_the_prerun_is_rechecked_under_the_close_claim(self):
        from sampo import train
        tid = self.ready()
        def stop(*args):
            cli.mutate(self.p, tid, lambda b: b.meta.update(lane_stop="operator hold"), "test_hold")
        with mock.patch.object(train, "_land_prerun", side_effect=stop), mock.patch.object(train, "_close") as close:
            got = self.now(tid)
        self.assertEqual(got["merged"], [tid])
        close.assert_not_called()
        self.assertEqual(c.find_brief(self.p, tid).meta["lane_stop"], "operator hold")

    def test_force_without_judgement_keeps_the_standard_proof_outstanding(self):
        from sampo import train
        tid = self.ready()
        with mock.patch.object(train, "close_landed") as closer:
            got = fastmerge.merge_now(self.p, [tid], "test", skip_judge=True)
        self.assertEqual(got["merged"], [tid])
        closer.assert_not_called()
        b = c.find_brief(self.p, tid)
        self.assertNotIn(b.status, (*c.CLOSED, "blocked"))
        self.assertEqual(b.meta["lane_stop"].partition("|")[0].partition(" ")[0], "merged")
        self.assertIn("quick merge follow-up: merged without a judgement", b.section("Log"))
        self.assertIn("sampo lane land --merged closes it", b.section("Log"))


class ScratchTrees(FastBase):
    """T-11616: a quick land's sampo-fast tree is removed when the land is stopped by SIGTERM, and a tree a dead quick land
    left behind (a reboot, a kill -9) is swept at the next quick land. A tree whose owner is alive is never touched."""

    def sampo_fast_trees(self):
        return sorted(os.path.join(dp, d) for dp, dns, _ in os.walk(c.scratch_base()) for d in dns
                      if d.startswith("sampo-fast-"))

    def test_scratch_tree_is_removed_when_a_quick_land_is_sigterm_ed_during_its_judge(self):
        self.grant()
        a = self.lane(1, "test_fine.py", TEST.format("Fine", "True"))
        hit = []  # the test's own handler: a SIGTERM the land does not catch lands here, never ends the test run
        test_handler = lambda *args: hit.append(args)  # noqa: E731
        prev = signal.signal(signal.SIGTERM, test_handler)
        self.addCleanup(signal.signal, signal.SIGTERM, prev)

        def term(*args, **kw):  # the judge is cut off by SIGTERM with its tree out
            os.kill(os.getpid(), signal.SIGTERM)
            raise AssertionError("SIGTERM did not stop the judge")
        with mock.patch.object(fastmerge, "_interaction", side_effect=term):
            with self.assertRaises(SystemExit):
                self.now(a)
        self.assertEqual(self.sampo_fast_trees(), [], "the tree is removed and its lock released")
        self.assertNotIn("sampo-fast", self.git("worktree", "list"), "and unregistered from the repo")
        self.assertFalse(self.meta(a).get("lane_stop", "").startswith("merged"))
        self.assertIs(signal.getsignal(signal.SIGTERM), test_handler, "the land's handler is restored after it")
        self.assertEqual(hit, [], "the land's own handler took the signal")

    def test_no_scratch_tree_is_made_on_a_full_disk(self):  # T-14627: a quick land's judge and a big task's close check
        from sampo import big, lanes
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, {"FOREMAN_DISK_FREE": "8e9"}), \
                mock.patch.object(c, "scratch_tree", side_effect=AssertionError("a checkout on a full disk")):
            with self.assertRaises(lanes.VerifyDisk), fastmerge._tree(self.repo, "HEAD"):
                self.fail("the judge ran")
            with self.assertRaises(lanes.VerifyDisk):
                big._in_scratch(p, "HEAD", "true", 5)

    def test_scratch_tree_of_a_dead_quick_land_is_swept_at_the_next_quick_land_and_a_live_one_is_kept(self):
        self.grant()
        stale = c.scratch_tree("sampo-fast-", self.repo)  # left by a land that a reboot cut off: its lock says a dead pid
        c._SCRATCH.pop(stale)[0].close()
        with open(stale + ".lock", "w") as f:
            f.write("2147483646 0\n")
        live = c.scratch_tree("sampo-fast-", self.repo)  # its owner (this process) is alive
        self.addCleanup(c.scratch_release, live)
        a = self.lane(1, "test_fine.py", TEST.format("Fine", "True"))
        got = self.now(a)
        self.assertEqual(got["merged"], [a], got)
        self.assertFalse(os.path.exists(stale), "the dead quick land's tree is swept")
        self.assertFalse(os.path.exists(stale + ".lock"))
        self.assertTrue(os.path.isdir(live), "a tree whose owner is alive stays")
        self.assertEqual(self.sampo_fast_trees(), [live])


class UnfinishedJudge(unittest.TestCase):
    """T-14544: drive the judge, stopping before any publication or real test command."""

    cut = ("not run (deadline): 3\n  not run class: test_x.First\n  not run class: test_x.Middle\n"
           "  not run class: test_x.Last\nrun.py: stopped at its deadline\n")
    red = "  failed class: test_x.Bad\nFAILED (1 classes: test_x.Bad)\n"

    def setUp(self):
        import contextlib
        from types import SimpleNamespace

        self.lane = SimpleNamespace(id="T-1")
        self.kept = [(self.lane, "tip", "merge")]
        self.tests = ["test_x.py"]
        self.refused = {}

        def patch(key, **kw):
            return self.enterContext(mock.patch.object(fastmerge, key, **kw))

        patch("_g")
        patch("_tree", return_value=contextlib.nullcontext("trunk"))
        patch("_built", side_effect=lambda *args: contextlib.nullcontext(("candidate", self.kept, {})))
        patch("_interaction", side_effect=lambda *args: (list(self.tests), {}))
        patch("_head", return_value="merge")
        patch("_batch_held", return_value=False)
        self.runners = (fastmerge._run, fastmerge._run_trunk)
        self.run_merged = patch("_run")
        self.run_trunk = patch("_run_trunk", return_value=(0, ""))
        self.blame = patch("_blame", return_value={})
        self.files = self.enterContext(mock.patch.object(train, "_train_files", return_value=[]))
        self.enterContext(mock.patch.object(c, "load_factor", return_value=0.1))

    def judge(self, *outputs, shapes=False):
        self.run_merged.side_effect = outputs
        return fastmerge._judged(None, "main", "base", [(self.lane, "tip")], "check {tests}", self.refused,
                                 shapes=shapes)

    def test_a_wide_check_gets_time_for_its_files_once(self):
        # T-15210: 37 test files need 45 to 58 minutes on a busy host; 20 cut five merge tries, which had no red of their own
        import contextvars
        left = []

        def run(*args):
            left.append(fastmerge._judge_remaining())
            return 0, ""

        def judged(files):
            self.tests = [f"test_{n}.py" for n in range(files)]
            fastmerge._JUDGE_END.set(time.monotonic() + fastmerge.JUDGE_SECONDS)
            self.judge()
        self.run_merged.side_effect = run
        with mock.patch.object(self, "judge", lambda: fastmerge._judged(None, "main", "base", [(self.lane, "tip")], "check {tests}",
                                                                        self.refused, shapes=False)):
            with mock.patch.object(c, "load_factor", return_value=1.0):
                for files in (3, 37):
                    contextvars.copy_context().run(judged, files)
            quiet = list(left)
            with mock.patch.object(c, "load_factor", side_effect=lambda cap=9: min(cap, 9)):  # T-15531: 8 files were cut twice at load 55
                contextvars.copy_context().run(judged, 3)
        self.assertAlmostEqual(quiet[0], fastmerge.JUDGE_SECONDS, delta=30)
        self.assertAlmostEqual(quiet[-1], fastmerge.JUDGE_SECONDS + 27 * fastmerge.JUDGE_PER_FILE, delta=30)
        self.assertGreater(quiet[-1], 3500)
        self.assertAlmostEqual(left[-1], 3 * fastmerge.JUDGE_SECONDS, delta=30)

    def test_mixed_failed_and_not_run_cannot_be_forgiven_as_an_inherited_red(self):
        self.run_trunk.return_value = (1, self.red)
        with self.assertRaisesRegex(c.PolicyError, "test_x.First.*test_x.Middle"):
            self.judge((1, self.red + self.cut))
        self.blame.assert_not_called()
        self.assertFalse(self.refused)

    def test_timeout_names_all_unrun_classes_not_only_the_last_line(self):
        with self.assertRaises(c.PolicyError) as exc:
            self.judge((124, self.cut))
        for cls in ("First", "Middle", "Last"):
            self.assertIn("test_x." + cls, str(exc.exception))
        self.blame.assert_not_called()

    def test_a_timeout_on_an_individual_probe_names_the_missing_classes(self):
        self.run_merged.return_value = (124, self.cut)
        with self.assertRaisesRegex(c.PolicyError, "probe timed out.*test_x.First"):
            fastmerge._alone(None, "main", "base", self.lane, "tip", "check {tests}", self.tests,
                             ("green", set(), ""), {"test_x.Bad"})

    def test_a_timeout_on_the_deciding_rerun_cannot_become_an_interaction(self):
        with self.assertRaisesRegex(c.PolicyError, "test_x.First"):
            self.judge((1, self.red), (124, self.cut))
        self.blame.assert_called_once()
        self.assertFalse(self.refused)

    def test_outer_timeout_names_unconfirmed_modules_without_claiming_any_class_ran(self):
        with self.assertRaisesRegex(c.PolicyError, "unconfirmed modules.*test_x"):
            self.judge((124, "timed out after waiting for a CPU slot"))
        self.blame.assert_not_called()

    def test_the_base_comparison_cannot_forgive_a_timeout_with_a_named_red(self):
        self.run_trunk.return_value = (1, self.red + self.cut)
        with self.assertRaisesRegex(c.PolicyError, "trunk.*test_x.First"):
            self.judge((1, self.red))
        self.blame.assert_not_called()

    def test_a_cut_run_resumes_its_unrun_modules_and_lands_when_they_pass(self):
        import contextlib
        with tempfile.TemporaryDirectory() as wt, mock.patch.object(fastmerge, "_built") as built:
            open(os.path.join(wt, "test_x.py"), "w").close()
            built.return_value = contextlib.nullcontext((wt, self.kept, {}))
            kept, forgiven, _ = self.judge((1, self.cut), (0, ""))
        self.assertEqual(kept, self.kept)
        self.assertEqual(self.run_merged.call_args_list[1].args, (wt, "check {tests}", ["test_x.py"]))
        self.blame.assert_not_called()

    def test_a_resumed_run_cut_again_still_refuses_and_names_the_unrun_classes(self):
        import contextlib
        with tempfile.TemporaryDirectory() as wt, mock.patch.object(fastmerge, "_built") as built:
            open(os.path.join(wt, "test_x.py"), "w").close()
            built.return_value = contextlib.nullcontext((wt, self.kept, {}))
            with self.assertRaisesRegex(c.PolicyError, "test_x.First"):
                self.judge((1, self.cut), (124, self.cut))
        self.blame.assert_not_called()
        self.assertFalse(self.refused)

    def test_a_cut_without_run_py_header_count_or_ended_from_outside_is_not_resumed(self):
        for out in (self.cut.replace("not run (deadline): 3", "not run (deadline)"),
                    self.cut.replace("not run (deadline)", "not run (ended from outside)")):
            self.run_merged.reset_mock()
            with self.subTest(header=out.splitlines()[0]), self.assertRaisesRegex(c.PolicyError, "timed out"):
                self.judge((1, out))
            self.assertEqual(self.run_merged.call_count, 1)
        self.blame.assert_not_called()

    def test_budget_expired_after_selection_names_the_modules_and_starts_nothing(self):
        with tempfile.TemporaryDirectory() as wt, mock.patch.object(c, "run_command") as run:
            with open(os.path.join(wt, "test_x.py"), "w"):
                pass
            token = fastmerge._JUDGE_END.set(time.monotonic() - 1)
            try:
                for runner in self.runners:
                    with self.assertRaisesRegex(c.PolicyError, "deadline.*test_x"):
                        runner(wt, "check {tests}", self.tests)
            finally:
                fastmerge._JUDGE_END.reset(token)
            run.assert_not_called()

    def test_many_unrun_classes_report_the_admission_problem_and_the_omitted_count(self):
        out = "not run (worker or local admission deadline): 48\n" + "".join(
            f"  not run class: test_x.C{i:02d}\n" for i in range(48))
        with self.assertRaisesRegex(c.PolicyError, "worker or local admission deadline.*test_x.C00.*8 left out"):
            self.judge((124, out))

    def wide_now(self, files, *outputs):
        self.tests.extend(f"test_more_{n}.py" for n in range(389))
        self.files.return_value = files
        with mock.patch.object(c, "repo_shape_modules", return_value=["test_shape"]):
            return self.judge(*outputs, shapes=True)

    def test_explicit_wide_merge_checks_the_same_name_caller_before_the_hub(self):
        self.blame.return_value = {"T-1": "test_x.Bad"}
        self.assertEqual(self.wide_now(["x.py"], (1, self.red)), ([], set(), "base"))
        self.run_merged.assert_called_once_with("candidate", "check {tests}", ["test_x.py"])
        self.run_trunk.assert_called_once_with("trunk", "check {tests}", ["test_x.py"])
        self.blame.assert_called_once()

    def test_explicit_wide_green_screen_does_not_replace_the_full_selection_or_shapes(self):
        with self.assertRaisesRegex(c.PolicyError, "test_x.First"):
            self.wide_now(["test_x.py"], (0, ""), (124, self.cut))
        self.assertEqual([call.args[2] for call in self.run_merged.call_args_list],
                         [["test_x.py"], self.tests + ["plugin/tests/test_shape.py"]])
        self.run_trunk.assert_not_called()
        self.blame.assert_not_called()

    def test_explicit_wide_inherited_red_still_checks_the_complete_selection(self):
        self.run_trunk.return_value = (1, self.red)
        self.assertEqual(self.wide_now(["test_x.py"], (1, self.red), (1, self.red)),
                         (self.kept, {"test_x.Bad"}, "merge"))
        self.assertEqual([call.args[2] for call in self.run_merged.call_args_list],
                         [["test_x.py"], self.tests + ["plugin/tests/test_shape.py"]])
        self.run_trunk.assert_called_once_with("trunk", "check {tests}", ["test_x.py"])
        self.blame.assert_not_called()

    def test_an_uninterrupted_shared_red_can_still_be_forgiven(self):
        self.run_trunk.return_value = (1, self.red)
        self.assertEqual(self.judge((1, self.red)), (self.kept, {"test_x.Bad"}, "merge"))


class SelectedJudge(unittest.TestCase):
    """A native runner selected a file, unlike a comparison with no file on that side."""

    native = "python3 plugin/tests/run.py {names}"
    ran = "Ran 2 tests in 0.2s (1 jobs, 1 at a time)"

    def check(self, runner, out, code=0, template=native):
        with tempfile.TemporaryDirectory() as wt, mock.patch.object(c, "run_command", return_value=(code, out)) as run:
            with open(os.path.join(wt, "test_x.py"), "w"):
                pass
            result = runner(wt, template, ["test_x.py"])
            self.assertEqual(run.call_count, 1)
            return fastmerge._judge(result)

    def test_native_exit_zero_needs_a_complete_test_footer_on_both_sides(self):
        for runner in (fastmerge._run, fastmerge._run_trunk):
            for out in ("", "OK", self.ran, self.ran + "\nINCOMPLETE (ended from outside)",
                        "Ran 0 tests in 0.1s\n\nOK", "OK\n" + self.ran + "\n"):
                with self.subTest(runner=runner, out=out), self.assertRaisesRegex(c.PolicyError, "incomplete"):
                    self.check(runner, out)

    def test_skipped_or_hidden_failures_cannot_green_a_quick_merge(self):
        for out in (self.ran + "; skipped=1\n\nOK", self.ran + "; expected failures=2\n\nOK",
                    "  failed class: test_x.Red\n" + self.ran + "\n\nOK",
                    "left out (FOREMAN_SKIP_TESTS): test_x.Red\n" + self.ran + "\n\nOK"):
            with self.subTest(out=out), self.assertRaisesRegex(c.PolicyError, "incomplete"):
                self.check(fastmerge._run, out)
        with self.assertRaisesRegex(c.PolicyError, "incomplete"):
            self.check(fastmerge._run_trunk, self.ran + "; skipped=1\n\nFAILED (1 classes: test_x.Bad)", code=1)

    def test_recorded_reuse_and_joined_greens_still_count_for_the_merged_tree(self):
        zero = "Ran 0 tests in 0.1s (0 jobs, 1 at a time)"
        for total in (self.ran, zero + "; 2 more green in the cache",
                      zero + "; joined 1 class from a run beside this one (test_x.C: 2 of this run's tests)"):
            with self.subTest(total=total):
                self.assertEqual(self.check(fastmerge._run, total + "\n\nOK\n"), ("green", set(), ""))

    def test_a_missing_file_on_the_base_and_a_quiet_custom_check_are_distinct_from_a_missing_native_result(self):
        with tempfile.TemporaryDirectory() as wt, mock.patch.object(c, "run_command") as run:
            self.assertEqual(fastmerge._run_trunk(wt, self.native, ["test_new.py"]), (0, ""))
            run.assert_not_called()
        self.assertEqual(self.check(fastmerge._run, "", template="check {tests}"), ("green", set(), ""))


class FastMerge(FastBase):
    def test_a_clean_lane_lands_a_new_red_is_named_and_a_weakened_guard_is_refused_while_trunk_red_is_forgiven(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")  # the class red on trunk, red on the merge too: forgiven
        b = self.lane(2, "test_bad.py", TEST.format("Bad", "False"))  # a class the merge newly turns red
        d = self.lane(3, "test_fine.py", TEST.format("Fine", "True"))
        e = self.lane(4, "test_weak.py", TEST.format("Weak", "True"))  # its guard replay finds a weakened guard

        def gate(p, lane, main, ref, files, **kw):
            self.assertIs(kw.get("timing"), False, "the hook bench is left out")
            return ["guard: rm -rf x: base block, branch allow"] if lane.id == e else []
        before = self.head()
        with mock.patch.object(selfgate, "gate", gate):
            got = self.now(a, b, d, e)
        self.assertEqual(sorted(got["merged"]), sorted([a, d]), got)
        self.assertEqual(sorted(got["refused"]), sorted([b, e]), got)
        self.assertIn("test_bad.Bad", got["refused"][b], "the alone-probe names the lane and the class")
        self.assertIn("guard", got["refused"][e])
        self.assertIn("test_old.Old", got["forgiven"], "a class red on trunk and on the merge is forgiven")
        for name, landed in (("test_fine.py", True), ("test_bad.py", False), ("test_weak.py", False)):
            self.assertEqual(os.path.exists(os.path.join(self.repo, name)), landed, name)
        self.assertEqual(self.git("rev-list", "--count", f"{before}..HEAD") != "0", True, "trunk moved forward")
        for tid in (a, d):
            self.assertTrue(self.meta(tid).get("lane_stop", "").startswith("merged"), self.meta(tid))
        for tid in (b, e):
            self.assertFalse(self.meta(tid).get("lane_stop", "").startswith("merged"))
        self.assertNotIn("sampo-fast", self.git("worktree", "list"), "the scratch trees are gone")

    def test_a_publication_timeout_undoes_the_quick_merge_marks_and_keeps_the_lane(self):
        self.grant()
        tid = self.lane(1, "ready.txt")
        before = self.head()
        with train.publication_lock(self.p), self.assertRaisesRegex(c.PolicyError, "fast-forward .* refused"):
            self.now(tid)
        self.assertEqual(self.head(), before)
        self.assertTrue(self.meta(tid)["lane_stop"].startswith("refused"))
        self.assertTrue(os.path.isdir(self.meta(tid)["lane"]))
        self.assertFalse(lanes.pm_records(self.p))
        events = c.ledger_tail(self.p, 100)
        self.assertTrue(any(e["event"] == "fast_merge_undone" for e in events))
        self.assertFalse(any(e["event"] == "lane_live" for e in events))
        self.assertTrue(any(e["event"] == "lane_merge" and e.get("task") == tid and e["data"].get("undone")
                            for e in events))
        self.assertEqual(self.now(tid)["merged"], [tid])

    def test_a_fast_forward_that_moved_trunk_and_then_said_no_is_a_landing(self):
        self.grant()
        tid, real = self.lane(1, "ready.txt"), train._fast_forward

        def cut(main, tip):  # git was ended, or timed out, after it had moved the ref
            self.assertTrue(c.GIT_APART, "git runs in a session of its own")
            real(main, tip)
            return subprocess.CompletedProcess([], 124, "", "timed out after 120 s"), ""
        with mock.patch.object(train, "_fast_forward", cut), mock.patch.object(lanes, "pm_record") as recorded:
            self.assertEqual(self.now(tid)["merged"], [tid])
        recorded.assert_called_once()
        self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), "its marks stay")
        events = [e["event"] for e in c.ledger_tail(self.p, 100)]
        self.assertIn("fast_forward_landed", events)
        self.assertNotIn("fast_merge_undone", events)
        self.assertFalse(c.GIT_APART)

    def test_changes_asked_after_the_last_read_stop_the_fast_forward_with_and_without_a_review_waiver(self):  # T-14134
        self.grant()
        real = train.publication_lock
        for n, past in ((1, False), (2, True)):
            with self.subTest(past_review=past):
                tid = self.lane(n, f"ready{n}.txt")
                before = self.head()

                def turned(p, tid=tid):  # the pilot asks for changes after every earlier read, before the lock is taken
                    cli.mutate(p, tid, lambda x: x.meta.update(changes_asked="lane-pilot", changes_asked_at="t2",
                                                               changes_asked_tree=""), "test_stamp", {})
                    return real(p)

                review = (lambda b, tip, memo=None: "held: not reviewed at this tip") if past else lanes.review_hold
                with mock.patch.object(lanes, "review_hold", review), mock.patch.object(train, "publication_lock", turned), \
                        self.assertRaisesRegex(c.PolicyError, "asked for changes"):
                    fastmerge.merge_now(self.p, [tid], "trunk is red on three classes", past_review=past)
                self.assertEqual(self.head(), before, "nothing reached trunk")
                self.assertTrue(self.meta(tid)["lane_stop"].startswith("refused"), "the merge marks are undone")
                self.assertTrue(os.path.isdir(self.meta(tid)["lane"]))

    def test_a_conflicting_lane_is_refused_and_the_rest_land(self):
        self.grant()
        a = self.lane(1, "same.txt", "one\n")
        b = self.lane(2, "same.txt", "two\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [a])
        self.assertIn("conflict", got["refused"][b])

    def test_it_refuses_without_the_force_merge_grant_and_lands_nothing(self):
        a = self.lane(1, "test_ok.py", TEST.format("Ok", "True"))
        before = self.head()
        with self.assertRaises(c.PolicyError) as cm:
            self.now(a)
        self.assertIn("grant", str(cm.exception))
        self.assertEqual(self.head(), before)
        r = self.fm("lane", "merge", "--now", a, "--why", "stuck", check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "test_ok.py")))

    def test_an_empty_request_is_a_usage_error_before_scope_filtering(self):
        with mock.patch("sampo.hitl.scope_filter", return_value=[]) as scope:
            for ids in ([], ["", None]):
                with self.assertRaisesRegex(cli.UsageError, "name the lanes"):
                    fastmerge.merge_now(self.p, ids, "test")
            scope.assert_not_called()
            result = fastmerge.merge_now(self.p, ["T-0001"], "test")
            scope.assert_called_once_with(["T-0001"], "lane merge", self.p)
            self.assertEqual(result, {"merged": [], "refused": {"T-0001": mock.ANY}, "forgiven": [], "judged": {}}, "and says why")

        # Restoring the old guard after the quiet return is behaviorally invisible.
        # Count the actual raise sites as well as exercising the two different paths.
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(fastmerge.merge_now))
        missing = [node for node in ast.walk(tree) if isinstance(node, ast.Raise)
                   and any(isinstance(part, ast.Constant) and isinstance(part.value, str)
                           and "name the lanes" in part.value for part in ast.walk(node))]
        self.assertEqual(len(missing), 1, "remove the unreachable duplicate missing-ID error")

    def test_it_needs_a_reason(self):
        self.grant()
        a = self.lane(1, "test_ok.py", TEST.format("Ok", "True"))
        with self.assertRaises(c.PolicyError):
            fastmerge.merge_now(self.p, [a], "  ")
        r = self.fm("lane", "merge", "--now", a, check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_quick_land_marks_verification_in_the_first_write_without_rereading_the_queue(self):
        self.grant()
        ids = [self.lane(i, f"test_{name}.py", TEST.format(name, "True")) for i, name in enumerate(("A", "B"), 1)]
        writes = []
        write = c.write_atomic

        def capture(path, data, *args, **kwargs):
            if os.path.dirname(path) == lanes._pm_dir(self.p) and path.endswith(".json"):
                writes.append(json.loads(data))
            return write(path, data, *args, **kwargs)

        with mock.patch.object(c, "write_atomic", side_effect=capture), \
                mock.patch.object(lanes, "pm_records", wraps=lanes.pm_records) as scans:
            self.assertCountEqual(self.now(*ids)["merged"], ids)
        self.assertEqual(scans.call_count, 0)
        self.assertCountEqual([r["task"] for r in writes], ids)
        self.assertCountEqual([e["task"] for e in c.ledger_tail(self.p, 100, ["lane_live"])], ids)
        self.assertTrue(all(r.get("fast_merge") is True and r["state"] == "pending" for r in writes))
        for row in writes:
            self.assertEqual(row["behind"], c.read_meta(self.p)["checks"])

    def test_the_cli_lands_the_lanes_and_the_ledger_holds_a_fast_merge_event_with_the_reason(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        r = self.fm("lane", "merge", "--now", f"{a},{d}", "--why", "pipeline blamed every lane")
        self.assertIn(a, r.stdout)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_d.py")), r.stdout + r.stderr)
        ev = c.ledger_events(self.p, ["fast_merge"])
        self.assertEqual(len(ev), 1)
        data = ev[0].get("data") or ev[0]
        self.assertIn("pipeline blamed every lane", str(data))
        for tid in (a, d):
            self.assertIn("pipeline blamed every lane", c.find_brief(self.p, tid).section("Log"))
        self.assertEqual(sorted(data["merged"]), sorted([a, d]))
        recs = lanes.pm_records(self.p)
        self.assertEqual(sorted(r["task"] for r in recs.values()), sorted([a, d]), "each merge waits for the verify behind")
        self.assertTrue(all(r.get("fast_merge") for r in recs.values()))

    def test_no_lane_blamed_alone_refuses_them_all_naming_the_interaction(self):
        """Each lane is green alone; together they turn a class red: nothing lands on a guess."""
        self.grant()
        a = self.lane(1, "test_x.py", TEST.format("X", "not __import__('os').path.exists('y.flag')"))
        b = self.lane(2, "y.flag", "1\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [])
        self.assertTrue(got["refused"][a] and got["refused"][b])
        self.assertIn("together", got["refused"][a])

    def test_trunks_side_runs_fresh_and_the_merged_side_reuses(self):
        """2026-12-04 08:48: trunk's side reused green records for classes red on trunk, so all 5 lanes were blamed for
        trunk's reds. Trunk's run is the one that says what is red there: it never reuses (origin probe)."""
        self.trunk_red()  # test_old.py on trunk: both sides run
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        seen = []

        def run_command(root, cmd, timeout=600, **kw):
            seen.append(kw.get("origin"))
            return 0, ""
        with mock.patch.object(c, "run_command", run_command):
            self.now(a)
        self.assertIn("probe", seen, "trunk's side runs fresh")
        self.assertIn("land", seen, "the merged side reuses as the gate does")

    def test_a_refusal_for_a_partial_run_names_the_skipped_classes(self):  # T-15613
        out = "\nrun.py: not every test ran in: test_a.Picky\nRan 3 tests in 0.1s\n\nOK (3 tests; skipped=1)\n"
        with self.assertRaises(c.PolicyError) as got:
            fastmerge._selected("python3 plugin/tests/run.py", ["test_a.py", "test_b.py"], (0, out))
        self.assertIn("skipped or partial tests in test_a.Picky", str(got.exception))
        self.assertNotIn("test_b", str(got.exception))

    def test_a_selected_runner_that_collected_nothing_cannot_land_or_blame_a_lane(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        before = self.head()
        for result in ((5, "no tests ran"), (0, "Ran 0 tests in 0.0s"), (False, "")):
            with self.subTest(result=result), mock.patch.object(fastmerge, "_run", return_value=result), \
                    mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
                with self.assertRaisesRegex(c.PolicyError, "incomplete"):
                    self.now(a)
                self.assertEqual(self.head(), before)

    def wide(self):
        return ["test_old.py"] + [f"test_wide_{i}.py" for i in range(cli.HUB_CAP)]

    def test_a_wide_green_judges_the_entire_merge_without_a_second_suite(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", TEST.format("Old", "True"))
        with mock.patch.object(fastmerge, "_interaction", return_value=(self.wide(), {})), \
                mock.patch.object(fastmerge, "_run", wraps=fastmerge._run) as merged, \
                mock.patch.object(fastmerge, "_run_trunk", wraps=fastmerge._run_trunk) as trunk:
            got = self.now(a)
        self.assertEqual(got["merged"], [a])
        self.assertTrue(set(self.wide()).issubset(merged.call_args.args[2]))
        trunk.assert_not_called()

    def test_a_wide_red_checks_only_its_named_modules_on_trunk(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched")
        previous = signal.getsignal(signal.SIGTERM)
        self.addCleanup(signal.signal, signal.SIGTERM, previous)
        with mock.patch.object(fastmerge, "_interaction", return_value=(self.wide(), {})), \
                mock.patch.object(fastmerge, "_run_trunk", wraps=fastmerge._run_trunk) as trunk:
            got = self.now(a)
        self.assertEqual(got["merged"], [a])
        self.assertIn("test_old.Old", got["forgiven"])
        self.assertEqual(trunk.call_count, 1)
        self.assertEqual(trunk.call_args.args[2], ["test_old.py"])
        self.assertIs(signal.getsignal(signal.SIGTERM), previous)

    def test_a_wide_inconclusive_run_cannot_fan_out_or_land(self):
        self.grant()
        a = self.lane(1, "test_old.py", OLD)
        before = self.head()
        with mock.patch.object(fastmerge, "_interaction", return_value=(self.wide(), {})), \
                mock.patch.object(fastmerge, "_run", return_value=(3, "no worker")), \
                mock.patch.object(fastmerge, "_run_trunk", return_value=(0, "")) as trunk, \
                mock.patch.object(fastmerge, "_blame", return_value={}) as blame:
            with self.assertRaisesRegex(c.PolicyError, "no verdict"):
                self.now(a)
        trunk.assert_not_called()
        blame.assert_not_called()
        self.assertEqual(self.head(), before)

    def test_one_judge_deadline_bounds_both_sides_and_the_parallel_probes(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched")
        seen = []

        def run(wt, cmd, timeout, **kw):
            seen.append((kw.get("origin"), timeout))
            if kw.get("origin") == "probe":
                return 0, ""
            return 1, "FAIL: test_it (test_old.Old.test_it)\n"
        with mock.patch.object(fastmerge, "JUDGE_SECONDS", 90, create=True), mock.patch.object(c, "load_factor", return_value=1.0), \
                mock.patch.object(c, "run_command", run), mock.patch.object(c, "load_scaled", return_value=3600):
            got = self.now(a)
        self.assertEqual(got["merged"], [])
        self.assertIn(a, got["refused"])
        self.assertEqual(sorted(origin for origin, _ in seen), ["land", "land", "probe"])
        self.assertTrue(all(0 < seconds <= 90 for _, seconds in seen), seen)
        self.assertLess(seen[-1][1], min(seconds for _, seconds in seen[:2]))

    def test_a_judge_that_finishes_after_expiry_cannot_land_or_blame_a_lane(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        before = self.head()

        def late(*args, **kw):
            time.sleep(0.2)
            return 0, ""
        with mock.patch.object(fastmerge, "JUDGE_SECONDS", 0.1, create=True), \
                mock.patch.object(c, "load_factor", return_value=1.0), mock.patch.object(fastmerge, "_run", late), \
                mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            with self.assertRaisesRegex(c.PolicyError, "deadline"):
                self.now(a)
        self.assertEqual(self.head(), before)

    def test_a_timed_out_individual_probe_cannot_blame_a_lane(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "False"))
        before = self.head()
        with mock.patch.object(fastmerge, "_run", side_effect=[
                (1, "FAIL: test_it (test_a.A.test_it)\n"), (124, "timed out")]):
            with self.assertRaisesRegex(c.PolicyError, "probe timed out"):
                self.now(a)
        self.assertEqual(self.head(), before)

    def test_a_merged_run_that_times_out_blames_no_lane_and_probes_none(self):
        """2026-12-04: the merged tree's run timed out at load and every lane went to an alone probe of the whole list
        (433 modules each). A run that proves nothing names no lane: nothing merges, nothing is probed."""
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        before = self.head()

        def run(wt, template, tests):  # trunk's tree has neither lane's file: green; the merged tree times out
            return (124, "timed out after 1200s") if os.path.exists(os.path.join(wt, "test_b.py")) else (0, "")
        with mock.patch.object(fastmerge, "_run", run), \
                mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            with self.assertRaises(c.PolicyError) as cm:
                self.now(a, b)
        self.assertIn("timed out", str(cm.exception))
        self.assertEqual(self.head(), before, "nothing merged")

    def test_a_run_with_no_verdict_on_trunk_too_blames_no_lane_and_says_how_it_ended(self):
        """2026-12-04: the touched tests ended red with no class named on trunk's tip as well, and each of 58 lanes was
        refused for it in turn. Now nothing lands, no lane is probed or blamed, and the refusal quotes the run's end."""
        self.trunk_red()  # test_old.py is on trunk, so trunk's tip runs the command too
        self.grant()
        self.fm("check", "affected", "echo 'the runner broke before any test' >&2; test -n '{tests}'; exit 3")
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        before = self.head()
        with mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            with self.assertRaises(c.PolicyError) as cm:
                self.now(a, b)
        self.assertIn("no verdict on trunk's tip either", str(cm.exception))
        self.assertIn("the runner broke before any test", str(cm.exception))
        self.assertIn("exit 3", str(cm.exception))
        self.assertEqual(self.head(), before, "nothing merged")

    def test_a_trunk_run_with_no_verdict_blames_no_lane_for_a_class_trunk_fails_too(self):
        """2026-12-04 10:21: trunk's 545-module run gave no verdict, so every red of the merged tree counted as new and 3
        lanes were refused for classes red on trunk. Trunk's tip reruns just the modules the merged tree turns red."""
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        d = self.lane(2, "test_fine.py", TEST.format("Fine", "True"))
        real, calls = fastmerge._run_trunk, []

        def run_trunk(wt, template, tests):
            calls.append(list(tests))
            return (124, "timed out after 1200s") if len(calls) == 1 else real(wt, template, tests)
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk), \
                mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            got = self.now(a, d)
        self.assertEqual(sorted(got["merged"]), sorted([a, d]), got)
        self.assertIn("test_old.Old", got["forgiven"])
        self.assertEqual([os.path.basename(t) for t in calls[1]], ["test_old.py"], "only the red module reruns on trunk")

    def test_a_trunk_rerun_with_no_verdict_either_merges_nothing_and_blames_no_lane(self):
        self.trunk_red()
        self.grant()
        a = self.lane(1, "test_old.py", OLD + "# touched\n")
        before = self.head()
        with mock.patch.object(fastmerge, "_run_trunk", lambda wt, template, tests: (124, "timed out after 1200s")), \
                mock.patch.object(fastmerge, "_blame", side_effect=AssertionError("no lane is probed")):
            with self.assertRaises(c.PolicyError) as cm:
                self.now(a)
        self.assertIn("no verdict", str(cm.exception))
        self.assertEqual(self.head(), before, "nothing merged")

    def test_a_red_module_trunk_never_judged_runs_on_trunk_before_any_lane_is_blamed(self):
        """A later round's test set, or a red in a module trunk's first run left out: trunk is asked about it first."""
        calls = []

        def run_trunk(wt, template, tests):
            calls.append(list(tests))
            return 1, "FAIL: test_it (test_b.B.test_it)\n"
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk):
            trunk, judged = fastmerge._cover("/x", "t {tests}", ["t/test_a.py", "t/test_b.py"], ("green", set(), ""),
                                             {"test_a"}, ("red", {"test_a.A", "test_b.B"}, ""))
        self.assertEqual(calls, [["t/test_b.py"]], "only the module trunk never judged")
        self.assertEqual((trunk[0], judged), ("red", {"test_a", "test_b"}))
        self.assertIn("test_b.B", trunk[1])
        self.assertEqual(fastmerge.verdict(("red", {"test_a.A", "test_b.B"}, ""), trunk), ({"test_a.A"}, {"test_b.B"}))

    def test_a_red_module_outside_the_touched_list_is_found_beside_it_in_trunks_tree(self):
        """2026-12-04 16:59: a 7-lane quick land ran 30 min, then refused 'trunk's tip cannot be asked about
        test_train_trunk_moved (no test path for it)': the merged run turned a module red that the touched list did not
        name. Its file sits beside the listed tests in trunk's tree, so trunk is asked about it there; a module with no
        file anywhere still blames no lane."""
        twt = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, twt, True)
        os.makedirs(os.path.join(twt, "t"))
        open(os.path.join(twt, "t", "test_c.py"), "w").close()
        calls = []

        def run_trunk(wt, template, tests):
            calls.append(list(tests))
            return 1, "FAIL: test_it (test_c.C.test_it)\n"
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk):
            trunk, judged = fastmerge._cover(twt, "t {tests}", ["t/test_a.py"], ("green", set(), ""), {"test_a"},
                                             ("red", {"test_c.C"}, ""))
        self.assertEqual(calls, [["t/test_c.py"]])
        self.assertEqual(fastmerge.verdict(("red", {"test_c.C"}, ""), trunk), (set(), {"test_c.C"}), "red on trunk too")
        with mock.patch.object(fastmerge, "_run_trunk", run_trunk), self.assertRaises(c.PolicyError):
            fastmerge._cover(twt, "t {tests}", ["t/test_a.py"], ("green", set(), ""), {"test_a"},
                             ("red", {"test_gone.G"}, ""))

    def test_a_names_runner_gets_only_test_modules_never_a_helper_of_the_tests_folder(self):
        """2026-12-04: plugin/tests/__init__.py in the affected list made run.py fail 'no test matches __init__' on both
        sides, so 20 lanes could not land. A {names} runner gets test modules only, of its own kind."""
        got = fastmerge._for_template(self.p, "python3 plugin/tests/run.py {names}",
                                      ["plugin/tests/test_a.py", "plugin/tests/__init__.py", "plugin/tests/helpers.py",
                                       "plugin/tests/fixtures/data.py", "ui/app.test.mjs"])
        self.assertEqual(got, ["plugin/tests/test_a.py"])
        self.assertEqual(fastmerge._for_template(self.p, "python3 -m pytest {tests}", ["t/test_b.py", "t/conftest.py"]),
                         ["t/test_b.py", "t/conftest.py"], "a {tests} runner takes paths: a helper there collects nothing")

    def test_an_unnamed_red_only_the_merge_shows_names_its_lane_with_how_the_run_ended(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_boom.py", TEST.format("Boom", "True"))
        self.fm("check", "affected", "test -e test_boom.py && echo 'runner: test_boom.py stops every run' && exit 3; "
                "python3 -m unittest {tests}")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [a], got)
        self.assertIn("test_boom.py stops every run", got["refused"][b], "the refusal says how the run ended")

    def test_a_test_another_runner_takes_is_not_handed_to_this_template(self):
        """2026-12-04: a JavaScript test in the affected list went to the Python runner, which failed 'no test matches'
        on trunk and on the merge alike, so nothing landed. The template runs only its own kind of test."""
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "ui.test.mjs", "export const t = 1;\n")
        got = self.now(a, b)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)

    def test_the_repo_shape_modules_run_too_so_a_text_sweep_catches_a_lane_no_import_reaches(self):
        """T-10628: --affected follows imports, so a test that reads the tree as text is never picked for a lane that
        adds a plain file; the quick land runs the repo-shape modules on both sides as the train judges them."""
        self.grant()
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "test_docs.py"), "w") as f:
            f.write("import os, unittest\nclass Sweep(unittest.TestCase):\n"
                    "    def test_it(self):\n        self.assertFalse(os.path.exists('STRAY.txt'))\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a repo-shape sweep that reads the tree")
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "STRAY.txt", "x\n")
        got = self.now(a, b)
        self.assertEqual(got["merged"], [a], got)
        self.assertIn(b, got["refused"])
        self.assertFalse(os.path.exists(os.path.join(self.repo, "STRAY.txt")))

    def test_a_red_found_behind_the_merge_files_an_urgent_fix(self):
        self.grant()
        suite = "grep -qx a bad.txt 2>/dev/null && echo 'FAIL: t (m.B.t)' && exit 1; exit 0"
        for k in ("FM_POSTMERGE_CMD", "FM_POSTMERGE_RERUN"):
            os.environ[k] = suite
            self.addCleanup(os.environ.pop, k, None)
        a = self.lane(1, "bad.txt", "a\n")
        self.now(a)
        lanes.pm_run(self.p, self.repo)
        fixes = [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "trunk-red" or "m.B" in b.title]
        self.assertTrue(fixes, [b.title for b in c.load_briefs(self.p)])
        self.assertEqual(fixes[0].meta.get("priority"), "urgent")
        self.assertIn("fast merge", fixes[0].title.lower())


class Interaction(FastBase):
    """T-10700: 20 accepted lanes touching no core module made one cli.affected call over the merge's whole file union (368
    of 810 modules, 42+ minutes, 2026-12-04). Each lane was green at its accept with its own tests, so the merge judges what
    lanes can break together: the tests two lanes reach, the tests of a file two lanes change, each lane's changed tests, a
    lane's tests that files trunk moved under it reach, and the repo-shape modules. An affected failure falls back wide."""

    # the toy selector: a file reaches its map links, and a test file reaches itself (cli.affected's `own`)
    REACH = {"a.txt": ["t_only_a.py", "t_big.py"], "b.txt": ["t_only_b.py", "t_big.py"], "c.txt": ["t_only_c.py"],
             "s1.txt": ["t_shared.py", "t_one.py"], "s2.txt": ["t_shared.py", "t_two.py"], "drift.txt": ["t_drift.py"],
             "d.txt": ["t_drift.py", "t_not_drifted.py"], "same.txt": ["t_same.py"]}

    def setUp(self):
        super().setUp()
        self.grant()
        self.asked = []  # every `only` the selector was asked about

        def affected(q, since=None, only=None, **kw):
            self.asked.append(sorted(only))
            if self.broken and any(f in self.broken for f in only) and len(only) <= len(self.broken):
                raise RuntimeError("the run cache is unreadable")
            ts = {t for f in only for t in self.REACH.get(f, [])} | {f for f in only if f.startswith("test_")}
            return "cmd", sorted(ts), set(only)
        self.broken = ()
        self.ran = []

        def run(wt, template, tests):
            self.ran.append(sorted(tests))
            return 0, ""
        self.enter(mock.patch.object(cli, "affected", affected))
        self.enter(mock.patch.object(fastmerge, "_run", run))
        self.shape = [f"plugin/tests/{m}.py" for m in c.repo_shape_modules()]

    def enter(self, patcher):
        patcher.start()
        self.addCleanup(patcher.stop)

    def judged(self):
        return self.ran[0]

    def test_disjoint_lanes_judge_their_own_tests_and_the_shape_modules_not_the_wide_union(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "b.txt", "2\n")
        d = self.lane(3, "test_c.py", TEST.format("C", "True"))
        got = self.now(a, b, d)
        self.assertEqual(sorted(got["merged"]), sorted([a, b, d]), got)
        ran = self.judged()
        self.assertIn("test_c.py", ran, "a lane's own changed test always runs")
        self.assertTrue(set(self.shape) <= set(ran), "the repo-shape modules run")
        # t_big.py is what the wide call gives for a.txt and b.txt together; two lanes reach it, so it stays: the one test
        # reached by two lanes; but t_only_a.py and t_only_b.py are each lane's alone: green at its accept, left to the verify
        self.assertIn("t_big.py", ran, "a test two lanes reach stays")
        self.assertNotIn("t_only_a.py", ran)
        self.assertNotIn("t_only_b.py", ran)

    def test_a_test_only_one_lane_reaches_is_left_to_its_accept_and_the_verify_behind(self):
        a = self.lane(1, "c.txt", "1\n")
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        self.now(a, b)
        ran = self.judged()
        self.assertNotIn("t_only_c.py", ran)
        self.assertIn("test_b.py", ran)

    def test_two_lanes_reaching_one_test_keep_it(self):
        a = self.lane(1, "s1.txt", "1\n")
        b = self.lane(2, "s2.txt", "2\n")
        self.now(a, b)
        ran = self.judged()
        self.assertIn("t_shared.py", ran)
        self.assertNotIn("t_one.py", ran)
        self.assertNotIn("t_two.py", ran)

    def test_one_selection_per_file_set_per_round_keeps_shared_and_unstamped_tests(self):
        # One lane has all four files, two have overlapping subsets and two left at the same base.
        a, b, d = (mock.Mock(id=str(i), meta={}) for i in range(3))
        b.meta["accepted_tip"], d.meta["accepted_tip"] = "b", "d"
        files = ["a.txt", "b.txt", "c.txt", "test_c.py"]
        lanes = {"a": list(reversed(files)), "b": files[:2], "d": files[:3]}
        moved = {"a": ["drift.txt"], "b": ["same.txt"], "d": ["drift.txt"]}
        kept = [(a, "a", ""), (b, "b", ""), (d, "d", "")]
        with mock.patch.object(fastmerge, "_lane_files", side_effect=lambda *x: lanes[x[-1]]), \
                mock.patch.object(fastmerge, "_trunk_moved", side_effect=lambda *x: moved[x[-1]]):
            for rnd in (1, 2):
                tests, stats = fastmerge._interaction(self.p, self.repo, self.repo, "HEAD", kept,
                                                      "python3 -m unittest {tests}", files)
                self.assertEqual(stats["fallback"], "")
                self.assertEqual(set(tests), {"t_only_a.py", "t_only_b.py", "t_only_c.py", "t_big.py", "test_c.py"})
                self.assertCountEqual(self.asked, [files, files[:2], files[:3], ["drift.txt"], ["same.txt"]] * rnd)

    def test_a_file_two_lanes_change_keeps_the_tests_it_reaches(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "b.txt", "2\n")
        # two lanes cannot commit one file apart without a conflict (the merge would leave one out), so the shared file is
        # said by the seam that lists a lane's files
        files = {self.git("rev-parse", "foreman/lane1"): ["a.txt", "same.txt"],
                 self.git("rev-parse", "foreman/lane2"): ["b.txt", "same.txt"]}
        with mock.patch.object(fastmerge, "_lane_files", lambda git, main, base, tip: files[tip]):
            self.now(a, b)
        self.assertIn("t_same.py", self.judged(), "same.txt is changed by both lanes")

    def test_a_lane_whose_tests_files_trunk_changed_since_its_base_reach_keeps_them(self):
        a = self.lane(1, "d.txt", "1\n")  # reaches t_drift.py and t_not_drifted.py
        b = self.lane(2, "c.txt", "2\n")
        with open(os.path.join(self.repo, "drift.txt"), "w") as f:  # trunk moves under both lanes; drift.txt reaches t_drift.py
            f.write("moved\n")
        self.git("add", "drift.txt")
        self.git("commit", "-qm", "trunk moves")
        got = self.now(a, b)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)
        ran = self.judged()
        self.assertIn("t_drift.py", ran, "trunk's change reaches a test the lane also reaches: its accept never saw them together")
        self.assertNotIn("t_not_drifted.py", ran)
        self.assertNotIn("t_only_c.py", ran)

    def test_tests_lanes_share_past_the_cap_go_to_the_verify_behind_not_the_judge(self):
        # T-11614: 14 lanes on the hub files shared nearly every test: the judge ran 265 test files twice, then probed
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "b.txt", "2\n")
        d = self.lane(3, "test_c.py", TEST.format("C", "True"))
        with mock.patch.object(fastmerge, "SHARED_CAP", 0):
            got = self.now(a, b, d)
        self.assertEqual(sorted(got["merged"]), sorted([a, b, d]), got)
        ran = self.judged()
        self.assertNotIn("t_big.py", ran, "past the cap, what lanes share is the verify's")
        self.assertIn("test_c.py", ran, "a lane's own changed test still runs")
        self.assertTrue(set(self.shape) <= set(ran), "the repo-shape modules still run")
        j = (c.ledger_events(self.p, ["fast_merge"])[0].get("data") or {}).get("judged") or {}
        self.assertEqual(j.get("shared_left"), 1, j)
        self.assertIn("lanes share were left to the verify", fastmerge.render(got))

    def test_trunk_drift_past_the_cap_goes_to_the_verify_behind_not_the_judge(self):
        # T-11529: T-8029, far behind trunk, judged about 240 test files for a 3-file change and ran an hour
        a = self.lane(1, "d.txt", "1\n")  # reaches t_drift.py and t_not_drifted.py
        b = self.lane(2, "c.txt", "2\n")
        with open(os.path.join(self.repo, "drift.txt"), "w") as f:
            f.write("moved\n")
        self.git("add", "drift.txt")
        self.git("commit", "-qm", "trunk moves")
        with mock.patch.object(fastmerge, "MOVED_CAP", 0):
            got = self.now(a, b)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)
        self.assertNotIn("t_drift.py", self.judged(), "past the cap, trunk's drift is the verify's")
        j = (c.ledger_events(self.p, ["fast_merge"])[0].get("data") or {}).get("judged") or {}
        self.assertEqual(j.get("moved_left"), 1, j)
        self.assertIn("left to the verify", fastmerge.render(got))

    def test_an_affected_failure_for_a_lane_falls_back_to_the_wide_union(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "c.txt", "2\n")
        self.broken = ("c.txt",)  # only the single-lane call for c.txt fails; the wide call (both files) answers
        self.now(a, b)
        ran = self.judged()
        self.assertTrue({"t_only_a.py", "t_only_c.py", "t_big.py"} <= set(ran), ran)

    def test_a_lane_whose_tip_moved_past_its_accept_keeps_its_own_tests_it_never_ran_at_that_tip(self):
        a = self.lane(1, "a.txt", "1\n")  # accepted at this tip: its own tests ran green here
        b = self.lane(2, "c.txt", "2\n")
        lane1 = os.path.join(self.tmp, "lane1")
        with open(os.path.join(lane1, "a2.txt"), "w") as f:  # the builder moved the lane after its accept
            f.write("more\n")
        self.git("add", "a2.txt", cwd=lane1)
        self.git("commit", "-qm", "a lane commit after its accept", cwd=lane1)
        got = fastmerge.merge_now(self.p, [a, b], "trunk is red on three classes", past_review=True)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)
        self.assertIn("t_only_a.py", self.judged(), "a tip past its accept: the lane's own tests were not run at that tip")

    def test_the_sizes_narrowed_and_wide_are_in_the_ledger_event_and_the_result(self):
        a = self.lane(1, "a.txt", "1\n")
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        got = self.now(a, b)
        data =(c.ledger_events(self.p, ["fast_merge"])[0].get("data") or {})
        j = data.get("judged") or {}
        self.assertEqual(j.get("lanes"), 2, data)
        self.assertGreater(j["wide"], j["narrow"], j)
        self.assertEqual(j["narrow"], len(self.judged()) - len(self.shape), "the count is the lane-derived tests, shape apart")
        self.assertIn("narrowed", fastmerge.render(got))


class HoldFirst(FastBase):
    """T-11014: every hold is judged before the gate, so a held lane never enters it, and with every lane held no gate
    runs at all. A review that turns while the gate runs is the one hold the start cannot see: it is judged again just
    before the fast-forward (test_a_review_that_turns_while_the_gate_runs_refuses_the_batch)."""
    HELD = "held: not reviewed at this tip: the review is running (test)"

    def test_a_lane_held_at_the_start_never_enters_the_gate_and_the_rest_land(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        real, real_judged, seen = lanes.review_hold, fastmerge._judged, []

        def spy(p, main, base, live, *args, **kw):
            seen.append([b.id for b, _ in live])
            return real_judged(p, main, base, live, *args, **kw)
        with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD if b.id == a else real(b, tip, memo)), \
                mock.patch.object(fastmerge, "_judged", spy):
            got = self.now(a, d)
        self.assertEqual(seen, [[d]], "the gate judges only the lane no hold names")
        self.assertEqual(got["merged"], [d], got)
        self.assertIn("review is running", got["refused"][a])

    def test_with_every_lane_held_no_gate_runs_at_all_and_each_lane_says_why(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        before = self.head()
        with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD), \
                mock.patch.object(fastmerge, "_judged", side_effect=AssertionError("no gate when every lane is held")), \
                mock.patch.object(fastmerge, "_run", side_effect=AssertionError("no test run when every lane is held")):
            got = self.now(a, d)
        self.assertEqual(got["merged"], [], got)
        self.assertEqual(sorted(got["refused"]), sorted([a, d]), got)
        self.assertIn("review is running", got["refused"][a])
        self.assertEqual(self.head(), before, "nothing reached trunk")

    def test_a_review_that_turns_while_the_gate_runs_refuses_the_batch(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        before = self.head()
        real, real_judged, turned = lanes.review_hold, fastmerge._judged, [False]

        def judged(*args, **kw):
            out = real_judged(*args, **kw)
            turned[0] = True  # the review of a starts after the start check and while the gate runs
            return out
        with mock.patch.object(lanes, "review_hold",
                               lambda b, tip, memo=None: self.HELD if turned[0] and b.id == a else real(b, tip, memo)), \
                mock.patch.object(fastmerge, "_judged", judged):
            got = self.now(a, d)
        self.assertEqual(got["merged"], [], got)
        self.assertEqual(sorted(got["refused"]), sorted([a, d]), got)
        self.assertIn("review is running", got["refused"][a])
        self.assertEqual(self.head(), before, "nothing reached trunk: the batch waits for a run of its own")

    def test_new_review_request_on_the_red_lane_stops_the_round_before_blame(self):
        """T-11040: dropping the red lane must not hide a review change from the final batch check."""
        self.grant()
        bad = self.lane(1, "test_a.py", TEST.format("A", "False"))
        other = self.lane(2, "test_d.py", TEST.format("D", "True"))
        before, verdict = self.head(), fastmerge.verdict

        def stamp(*args):
            result = verdict(*args)
            if result[0]:
                cli.mutate(self.p, bad, lambda x: x.meta.update(changes_asked="lane-pilot", changes_asked_at="t1",
                                                               changes_asked_tree=""), "test_stamp", {})
            return result

        with mock.patch.object(fastmerge, "verdict", stamp), \
                mock.patch.object(fastmerge, "_blame", wraps=fastmerge._blame) as probe:
            result = self.now(bad, other)
        self.assertEqual(probe.call_count, 0, "no isolation runs should start after the hold")
        self.assertEqual(result["merged"], [], result)
        self.assertIn("asked for changes", result["refused"][bad])
        self.assertIn("nothing merged", result["refused"][other])
        self.assertEqual(self.head(), before)

    def test_a_block_during_isolation_stops_the_split_even_with_a_review_waiver(self):
        self.grant()
        bad = self.lane(1, "test_a.py", TEST.format("A", "False"))
        other = self.lane(2, "test_d.py", TEST.format("D", "True"))
        before = self.head()

        def block(*args):
            cli.mutate(self.p, bad, lambda x: x.meta.update(status="blocked"), "test_block")
            return {bad: "red in isolation"}

        with mock.patch.object(fastmerge, "_blame", block):
            result = fastmerge.merge_now(self.p, [bad, other], "test waiver", past_review=True)
        self.assertEqual(result["merged"], [], result)
        self.assertIn("blocked", result["refused"][bad])
        self.assertIn("nothing merged", result["refused"][other])
        self.assertEqual(self.head(), before)

    def test_a_pilot_stamp_written_to_the_brief_during_the_gate_refuses_the_batch(self):
        """T-11014 (maintainer audit): the re-judge reads each brief fresh, so a changes_asked mark the pilot writes to
        disk mid-gate refuses the batch; the land's copy from its start would miss it."""
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        before = self.head()
        real_judged = fastmerge._judged

        def judged(p, *args, **kw):
            out = real_judged(p, *args, **kw)
            cli.mutate(p, a, lambda x: x.meta.update(changes_asked="lane-pilot", changes_asked_at="t1",
                                                     changes_asked_tree=""), "test_stamp", {})
            return out
        with mock.patch.object(fastmerge, "_judged", judged):
            got = self.now(a, d)
        self.assertEqual(got["merged"], [], got)
        self.assertIn("asked for changes", got["refused"][a])
        self.assertEqual(self.head(), before, "nothing reached trunk")


    def test_review_waiver_and_skipped_judge_never_waive_a_block_during_the_merge(self):
        self.grant()
        tid = self.lane(1, "note.txt")
        before = self.head()
        build = fastmerge._merged_only

        def change(*args, **kw):
            result = build(*args, **kw)
            cli.mutate(self.p, tid, lambda b: b.meta.update(status="blocked"), "test_block")
            return result

        with mock.patch.object(fastmerge, "_merged_only", side_effect=change):
            got = fastmerge.merge_now(self.p, [tid], "test waiver", skip_judge=True, past_review=True)
        self.assertEqual(got["merged"], [])
        self.assertIn("blocked", got["refused"][tid])
        self.assertEqual(self.head(), before)


class SkipJudge(FastBase):
    """T-11620: the user's force merge (2026-12-07: 'if it's going to take too long, you can just force merge
    everything'): --skip-judge lands every lane that passes its holds, merges clean and compiles, with no test run first;
    a red lane can land too. A queued post-merge check files a fix on red."""

    def test_help_does_not_promise_a_wide_run_without_registration(self):
        help_text = " ".join(self.fm("lane", "--help").stdout.split())
        block = help_text.rsplit("--skip-judge", 1)[1].split("--run ", 1)[0]
        self.assertIn("only if queued", block)
        self.assertIn("close still requires verification", block)

    def test_skip_judge_lands_without_running_a_test_and_says_so_in_the_ledger(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "False"))  # red: the judge would leave it out; the force lands it
        with mock.patch.object(fastmerge, "_run", side_effect=AssertionError("a test ran")), \
                mock.patch.object(fastmerge, "_run_trunk", side_effect=AssertionError("a test ran")):
            got = fastmerge.merge_now(self.p, [a, b], "force: the user asked", skip_judge=True)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)
        ev = [e for e in c.ledger_events(self.p, ("fast_merge",)) if (e.get("data") or {}).get("merged")]
        self.assertTrue((ev[-1].get("data") or {}).get("skip_judge"), ev[-1])

    def test_skip_judge_still_leaves_out_a_lane_that_does_not_compile(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        bad = self.lane(2, "broken.py", "def f(:\n")
        from sampo import train  # the smoke compiles Sampo's own tree only: here it is told which tree is broken

        def smoke(wt):
            return "SyntaxError: broken.py" if os.path.exists(os.path.join(wt, "broken.py")) else ""
        with mock.patch.object(fastmerge, "_run", side_effect=AssertionError("a test ran")), \
                mock.patch.object(train, "_live_smoke", smoke):
            got = fastmerge.merge_now(self.p, [a, bad], "force: the user asked", skip_judge=True)
        self.assertEqual(got["merged"], [a], got)
        self.assertIn(bad, got["refused"])


class PrintedTips(FastBase):
    """T-11954 review (LOW): a lane that got a commit after the lead's batch printed its tip is refused under the train lock,
    where the tip is read again, so nothing lands at a tip the lead did not read."""

    def lane_tip(self, tid):
        from sampo import train
        return train._lane_tip(self.repo, c.find_brief(self.p, tid))

    def commit_in_lane(self, n, name, text):
        """A commit on lane n's branch, in its worktree (TrainCase.lane's path), after the batch printed its tip."""
        path = os.path.join(self.tmp, f"lane{n}")
        with open(os.path.join(path, name), "w") as f:
            f.write(text)
        self.git_in(path, "add", "-A")
        self.git_in(path, "commit", "-qm", "a commit the lead never read")

    def git_in(self, path, *args):
        import subprocess
        subprocess.run(["git", "-C", path, *args], check=True, capture_output=True)

    def test_a_lane_whose_tip_moved_after_the_printed_tip_is_left_out_and_named(self):  # T-13457: per lane, not the batch
        import subprocess
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "True"))
        printed = {a: self.lane_tip(a), b: self.lane_tip(b)}
        self.commit_in_lane(1, "test_late.py", TEST.format("L", "True"))
        got = fastmerge.merge_now(self.p, [a, b], "stuck: the user asked it merged", printed=printed)
        self.assertIn(a, got["refused"], "the moved lane is left out, named")
        self.assertEqual(got["merged"], [b], "the lane that did not move lands")
        late = subprocess.run(["git", "-C", self.repo, "cat-file", "-e", "HEAD:test_late.py"], capture_output=True)
        self.assertNotEqual(late.returncode, 0, "the commit the lead never read is not on trunk")

    def test_printed_tips_still_matching_land_normally(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        got = fastmerge.merge_now(self.p, [a], "stuck: the user asked it merged", printed={a: self.lane_tip(a)})
        self.assertEqual(got["merged"], [a], got)


    def test_a_lane_that_moves_after_the_locked_check_is_left_out_not_landed(self):
        """T-11954 review (security, MEDIUM), with T-13457: the tip checked under the lock and the tip merged are one value.
        A lane whose branch moved past the printed commit is left out and named: neither the commit the lead never read nor
        the printed one lands, and the lead prints the lane again."""
        import subprocess
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        printed = {a: self.lane_tip(a)}
        self.commit_in_lane(1, "test_late.py", TEST.format("L", "True"))
        got = fastmerge.merge_now(self.p, [a], "stuck: the user asked it merged", printed=printed)
        self.assertIn(a, got["refused"], got)
        self.assertEqual(got["merged"], [])
        late = subprocess.run(["git", "-C", self.repo, "cat-file", "-e", "HEAD:test_late.py"], capture_output=True)
        self.assertNotEqual(late.returncode, 0, "the commit the lead never read stayed off trunk")


class PastReview(FastBase):
    """T-11444: the user's word (2026-12-07): stuck work is merged directly. --past-review lands a lane its review hold alone
    keeps out (a pilot ask no accept clears, a tip no review names), with every other hold kept; a SECURITY lane's review
    hold is never passed; the ledger's fast_merge event says which lanes went past their review."""
    HELD = "held: not reviewed at this tip: lens intent asked for changes at this tip (test)"

    def test_a_lane_held_only_by_its_review_lands_and_the_ledger_says_it_went_past_it(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD):
            got = fastmerge.merge_now(self.p, [a], "stuck: the user asked it merged", past_review=True)
        self.assertEqual(got["merged"], [a], got)
        ev = [e for e in c.ledger_events(self.p, ("fast_merge",)) if (e.get("data") or {}).get("merged")]
        self.assertEqual((ev[-1].get("data") or {}).get("past_review"), {a: self.HELD}, ev[-1])

    def test_a_lane_whose_diff_touches_hook_or_guard_code_keeps_its_review_hold(self):
        self.grant()  # T-11444 review: a FEATURE lane into hooks/ or a guard file is never passed, whatever its type
        for n, path in ((1, "hooks/test_h.py"), (2, "myguard.py")):
            a = self.lane(n, path, TEST.format(f"H{n}", "True"))
            with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD):
                got = fastmerge.merge_now(self.p, [a], "stuck: the user asked it merged", past_review=True)
            self.assertEqual(got["merged"], [], got)
            self.assertIn("--past-review refused", got["refused"][a])

    def test_a_lane_editing_agent_steering_prose_keeps_its_review_hold(self):
        self.grant()  # T-11985 review: prose that steers an agent (CLAUDE.md, skills/) is code for this check, not docs
        for n, path in ((1, "CLAUDE.md"), (2, "skills/x.md")):
            a = self.lane(n, path, f"steer {n}\n")
            with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD):
                got = fastmerge.merge_now(self.p, [a], "stuck: the user asked it merged", past_review=True)
            self.assertEqual(got["merged"], [], got)
            self.assertIn("--past-review refused", got["refused"][a])

    def test_a_security_lane_keeps_its_review_hold(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        cli.mutate(self.p, a, lambda x: x.meta.__setitem__("type", "SECURITY"), "test_type", {})
        before = self.head()
        with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD):
            got = fastmerge.merge_now(self.p, [a], "stuck: the user asked it merged", past_review=True)
        self.assertEqual(got["merged"], [], got)
        self.assertIn("not reviewed", got["refused"][a])
        self.assertEqual(self.head(), before, "nothing reached trunk")

    def test_without_the_flag_the_review_hold_still_refuses(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD):
            got = self.now(a)
        self.assertEqual(got["merged"], [], got)
        self.assertIn("not reviewed", got["refused"][a])


class PastReviewChangesAsked(FastBase):
    """T-13992: a lane whose pilot asked for changes that it has not answered never passes its review hold, and nothing
    lands from an object store whose alternates file names a store that can't be read (fail closed)."""
    HELD = "held: not reviewed at this tip: lens intent asked for changes at this tip (test)"

    def test_a_lane_with_pending_changes_asked_keeps_its_review_hold(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        cli.mutate(self.p, a, lambda x: x.meta.__setitem__("changes_asked", True), "test_changes", {})
        before = self.head()
        with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: self.HELD):
            got = fastmerge.merge_now(self.p, [a], "stuck: the user asked it merged", past_review=True)
        self.assertEqual(got["merged"], [], got)
        self.assertIn("changes_asked", got["refused"][a])
        self.assertEqual(self.head(), before, "nothing reached trunk")

    def test_alternates_naming_an_unreadable_store_refuse_the_land(self):
        main = tempfile.mkdtemp(prefix="t13992-")
        self.addCleanup(shutil.rmtree, main, True)
        objects = os.path.join(main, ".git", "objects")
        os.makedirs(os.path.join(objects, "info"))
        alt = os.path.join(objects, "info", "alternates")

        def git(root, *args):
            class R:
                returncode, stdout = 0, os.path.relpath(alt, root) + "\n"
            return R()

        self.assertEqual(fastmerge._alternates_unreadable(main, git), "", "no alternates file: nothing borrowed")
        with open(alt, "w") as f:
            f.write("# comment\n/nonexistent/store/objects\n")
        self.assertIn("can't be read", fastmerge._alternates_unreadable(main, git))
        with open(alt, "w") as f:
            f.write("")
        self.assertEqual(fastmerge._alternates_unreadable(main, git), "", "an empty file names no store")


class Speed(FastBase):
    def test_ten_toy_lanes_land_in_under_a_minute(self):
        self.trunk_red()
        self.grant()
        ids = [self.lane(n, f"test_l{n}.py", TEST.format(f"L{n}", "True")) for n in range(1, 11)]
        t0 = time.monotonic()
        got = self.now(*ids)
        took = time.monotonic() - t0
        self.assertEqual(sorted(got["merged"]), sorted(ids), got)
        self.assertEqual(got["refused"], {})
        self.assertLess(took, 60, f"ten lanes took {took:.1f} s")
        self.assertEqual(self.gate_runs(), 0, "the hook bench, the gate and the bisection are left out")


class Waiter(FastBase):
    """T-12471: a quick merge waiting for the trunk lock leaves a marker under merge-waiting/ (pid, pid start ticks, ids,
    since). A train about to take the lock yields to a live marker older than itself, for at most QM_YIELD_S. A marker
    whose pid is gone or reused is ignored and removed. merge_now removes its own marker on every exit path."""

    def markers(self):
        d = os.path.join(self.p.dir, "merge-waiting")
        return sorted(os.listdir(d)) if os.path.isdir(d) else []

    def write_marker(self, pid, start, since, ids=("T-7",)):
        d = os.path.join(self.p.dir, "merge-waiting")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{pid}.json"), "w") as f:
            json.dump({"pid": pid, "start": start, "since": since, "ids": list(ids)}, f)

    def budget(self, seconds):
        os.environ["QM_YIELD_S"] = str(seconds)
        self.addCleanup(os.environ.pop, "QM_YIELD_S", None)

    def test_a_live_waiter_older_than_the_train_holds_it_back_until_it_is_done(self):
        self.budget(60)
        self.write_marker(os.getpid(), c.proc_ticks(os.getpid()), time.time() - 60)
        entered = threading.Event()

        def run():
            with train._train_run_lock(self.p):
                entered.set()
        t = threading.Thread(target=run, daemon=True)
        t.start()
        time.sleep(1.5)
        self.assertFalse(entered.is_set(), "the train took the lock ahead of a live quick-merge waiter")
        os.remove(os.path.join(self.p.dir, "merge-waiting", f"{os.getpid()}.json"))
        self.assertTrue(entered.wait(30), "the train did not take the lock once the waiter was done")
        t.join(30)

    def test_a_waiter_past_the_yield_budget_does_not_hold_the_train_longer(self):
        self.budget(1)
        self.write_marker(os.getpid(), c.proc_ticks(os.getpid()), time.time() - 60)
        t0 = time.monotonic()
        with train._train_run_lock(self.p):
            took = time.monotonic() - t0
        self.assertGreaterEqual(took, 0.9, "the train did not yield at all")
        self.assertLess(took, 30, f"the train waited {took:.1f} s past a 1 s budget")

    def test_a_waiter_that_arrived_after_the_train_does_not_hold_it_back(self):
        self.budget(60)
        self.write_marker(os.getpid(), c.proc_ticks(os.getpid()), time.time() + 60)
        t0 = time.monotonic()
        with train._train_run_lock(self.p):
            took = time.monotonic() - t0
        self.assertLess(took, 5, "a newer waiter held the train back")

    def test_a_stacked_serial_rerun_yields_to_a_live_waiter_like_any_train(self):
        # T-12471 review: the stack's serial rerun is a train boundary too, so it takes the lock through the same yield
        with mock.patch.object(train, "_train_run_lock") as lock, \
                mock.patch.object(train, "_run", side_effect=RuntimeError("base moved")), \
                mock.patch.object(train, "_run_held", return_value={"verify_owed": False}):
            train._stacked(self.p, self.p.root, ["T-7"], {"tip": "a" * 40, "base": "b" * 40}, False, {})
        self.assertTrue(lock.call_args.kwargs.get("waiters", True), "the stacked rerun skipped the waiter yield")

    def test_a_dead_pid_waiter_is_ignored_and_removed(self):
        self.budget(60)
        self.write_marker(2147483646, 0, time.time() - 60)
        t0 = time.monotonic()
        with train._train_run_lock(self.p):
            took = time.monotonic() - t0
        self.assertLess(took, 1.5, "a dead waiter held the train back")
        self.assertEqual(self.markers(), [], "the dead waiter's marker is removed")

    def test_a_reused_pid_waiter_is_ignored_and_removed(self):
        self.budget(60)
        self.write_marker(os.getpid(), c.proc_ticks(os.getpid()) + 1, time.time() - 60)
        t0 = time.monotonic()
        with train._train_run_lock(self.p):
            took = time.monotonic() - t0
        self.assertLess(took, 1.5, "a reused pid held the train back")
        self.assertEqual(self.markers(), [], "the reused pid's marker is removed")

    def test_a_marker_mid_write_is_neither_read_nor_removed(self):
        # T-12471 review: a waiter's <pid>.json.tmp is not yet a marker: a train must neither yield to it nor delete it.
        pid = os.getpid()
        self.write_marker(pid, c.proc_ticks(pid), time.time() - 60)
        d = os.path.join(self.p.dir, "merge-waiting")
        os.replace(os.path.join(d, f"{pid}.json"), os.path.join(d, f"{pid}.json.tmp"))
        self.assertEqual(train._live_waiters(d), [])
        self.assertEqual(self.markers(), [f"{pid}.json.tmp"])

    def test_merge_now_writes_a_waiter_marker_before_its_lock_wait_and_removes_it_after(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        seen = []
        real = lanes.train_lock

        def spy(p, timeout=None):
            seen.append(self.markers())
            return real(p, timeout=timeout)
        with mock.patch.object(lanes, "train_lock", side_effect=spy):
            got = self.now(a)
        self.assertEqual(got["merged"], [a], got)
        self.assertTrue(seen, "merge_now never took the lock")
        self.assertIn(f"{os.getpid()}.json", seen[0], "no waiter marker while merge_now waited for the lock")
        self.assertEqual(self.markers(), [], "the marker is gone once the lock is held")

    def test_a_withdrawn_grant_or_pause_during_the_wait_stops_the_merge(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        before = self.head()
        with mock.patch.object(fastmerge, "_land") as land:
            with mock.patch.object(train, "paused_stop", side_effect=["", "paused during the wait"]):
                with self.assertRaisesRegex(c.PolicyError, "paused"):
                    self.now(a)
            with mock.patch.object(fastmerge, "_grant", side_effect=[True, False]):
                with self.assertRaisesRegex(c.PolicyError, "grant"):
                    self.now(a)
            land.assert_not_called()
        self.assertEqual(self.markers(), [])
        self.assertEqual(self.head(), before)

    def test_a_queued_merge_keeps_its_marker_past_one_lock_wait_until_the_train_boundary(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        entered = threading.Event()
        results, errors = [], []
        real = lanes.train_lock

        def queued(p, timeout):
            entered.set()
            return real(p, timeout=timeout)

        def merge():
            try:
                results.append(self.now(a))
            except Exception as exc:
                errors.append(str(exc))

        with mock.patch.dict(os.environ, QM_WAIT_S="5"), mock.patch.object(fastmerge, "LOCK_WAIT_S", 0.1):
            with mock.patch.object(lanes, "train_lock", side_effect=queued), real(self.p, timeout=5):
                worker = threading.Thread(target=merge, daemon=True)
                worker.start()
                started = entered.wait(5)
                worker.join(0.45)
                kept = self.markers()
            worker.join(30)
        self.assertTrue(started)
        self.assertFalse(worker.is_alive())
        self.assertEqual(kept, [f"{os.getpid()}.json"], errors)
        self.assertFalse(errors)
        self.assertEqual(results[0]["merged"], [a])
        self.assertEqual(self.markers(), [])

    def test_the_manual_queue_wait_is_finite_and_can_be_shortened(self):
        for value in ("nan", "-1", "inf", "oops", "1e24"):
            with mock.patch.dict(os.environ, QM_WAIT_S=value):
                self.assertEqual(fastmerge._queue_wait_s(), 3600)
        with mock.patch.dict(os.environ, QM_WAIT_S="15"):
            self.assertEqual(fastmerge._queue_wait_s(), 15)

    def test_merge_now_removes_its_waiter_marker_when_the_lock_wait_times_out(self):
        self.grant()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with lanes.train_lock(self.p, timeout=5):
            with mock.patch.dict(os.environ, QM_WAIT_S="0.3"):
                with self.assertRaises(c.PolicyError) as cm:
                    self.now(a)
        self.assertIn("trunk lock", str(cm.exception))
        self.assertEqual(self.markers(), [], "the marker is removed on the timeout path")

    def test_merge_now_removes_its_waiter_marker_when_refused_without_a_grant(self):
        self.grant(on=False)
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with self.assertRaises(c.PolicyError) as cm:
            self.now(a)
        self.assertIn("grant", str(cm.exception))
        self.assertEqual(self.markers(), [])


class ChangedTestsFirst(FastBase):
    def setUp(self):
        super().setUp()
        self.rest = [f"test_more_{i}.py" for i in range(cli.HUB_CAP + 1)]
        self.calls = []

    def land(self, ids, changed, run=None):
        actual = fastmerge._run

        def check(wt, template, tests):
            self.calls.append(list(tests))
            return run(tests) if run else actual(wt, template, tests)
        with mock.patch.object(fastmerge, "_interaction", return_value=(self.rest + changed, {})), \
                mock.patch.object(fastmerge, "_run", side_effect=check):
            return fastmerge.merge_now(self.p, ids, "default land", main=self.repo, default=True)

    def test_a_new_red_is_isolated_before_the_expensive_suite(self):
        good = self.lane(1, "test_a.py", TEST.format("A", "True"))
        bad = self.lane(2, "test_b.py", TEST.format("B", "False"))
        result = self.land([good, bad], ["test_a.py", "test_b.py"])
        self.assertEqual(result["merged"], [good], result)
        self.assertIn(bad, result["refused"])
        self.assertEqual(self.calls[0], ["test_a.py", "test_b.py"])
        self.assertEqual([ts for ts in self.calls if self.rest[0] in ts], [self.calls[-1]])

    def test_source_change_screens_the_matching_unchanged_test_before_the_wide_suite(self):
        for name, source in (("watch.py", "READY = True\n"),
                             ("test_watch.py", "import watch\n" + TEST.format("Station", "watch.READY"))):
            with open(os.path.join(self.repo, name), "w") as stream:
                stream.write(source)
            self.git("add", name)
        self.git("commit", "-qm", "existing caller of the view")
        lane = self.lane(1, "watch.py", "READY = False\n")
        before = self.head()
        result = self.land([lane], ["test_watch.py"])
        self.assertEqual(self.calls[0], ["test_watch.py"])
        self.assertFalse(any(self.rest[0] in ts for ts in self.calls))
        self.assertIn(lane, result["refused"])
        self.assertEqual(self.head(), before)

    def test_a_green_screen_cannot_hide_a_failure_in_the_remaining_suite(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        before = self.head()
        with self.assertRaisesRegex(c.PolicyError, "no verdict"):
            self.land([a], ["test_a.py"], lambda ts: (3, "runner died") if self.rest[0] in ts else (0, ""))
        self.assertEqual(self.calls, [["test_a.py"], self.rest + ["test_a.py"]])
        self.assertEqual(self.head(), before)

    def test_an_inconclusive_screen_never_fans_out_or_lands(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        before = self.head()
        with self.assertRaisesRegex(c.PolicyError, "no verdict"):
            self.land([a], ["test_a.py"], lambda ts: (124, "timeout"))
        self.assertEqual(self.calls, [["test_a.py"]])
        self.assertEqual(self.head(), before)

    def test_a_known_failure_still_requires_the_full_merged_suite(self):
        self.trunk_red()
        a = self.lane(1, "test_old.py", OLD + "# changed")
        result = self.land([a], ["test_old.py"])
        self.assertEqual(result["merged"], [a], result)
        self.assertEqual(self.calls, [["test_old.py"], self.rest + ["test_old.py"]])
        self.assertIn("test_old.Old", result["forgiven"])


class DefaultQuickPath(FastBase):
    """T-13167: a reviewed lane with green affected checks lands by the quick land, no train, no force-merge grant."""

    def _probe_count(self, factor, expected):
        self.trunk_red()
        a = self.lane(1, "test_old.py", TEST.format("Old", "True"))
        with mock.patch.object(c, "load_factor", return_value=factor), \
                mock.patch.object(fastmerge, "_interaction", return_value=(["test_old.py"], {})), \
                mock.patch.object(fastmerge, "_run", wraps=fastmerge._run) as merged, \
                mock.patch.object(fastmerge, "_run_trunk", wraps=fastmerge._run_trunk) as trunk:
            got = train._quick_land(self.p, self.repo, [a])
        self.assertEqual(got["merged"], [a], got)
        self.assertEqual(merged.call_count, 1)
        self.assertEqual(merged.call_args.args[2], ["test_old.py"])
        self.assertEqual(trunk.call_count, expected)

    def test_a_busy_green_quick_land_runs_only_the_merged_suite(self):
        self._probe_count(1.5, 0)

    def test_a_quiet_quick_land_keeps_parallel_probes(self):
        self._probe_count(1, 1)

    def test_a_busy_explicit_merge_judges_the_merged_tree_first_too(self):
        # T-15210: both sides of a 37-module check ran at once on a loaded host, and neither ended in the 20 minutes they share
        self.grant()
        a = self.lane(1, "test_old.py", TEST.format("Old", "True"))
        with mock.patch.object(c, "load_factor", return_value=2), \
                mock.patch.object(fastmerge, "_interaction", return_value=(["test_old.py"], {})), \
                mock.patch.object(fastmerge, "_run", wraps=fastmerge._run) as merged, \
                mock.patch.object(fastmerge, "_run_trunk", wraps=fastmerge._run_trunk) as trunk:
            got = self.now(a)
        self.assertEqual(got["merged"], [a], got)
        self.assertEqual(merged.call_count, 1)
        trunk.assert_not_called()

    def test_a_busy_red_needs_a_fresh_verdict_on_the_failed_module(self):
        self.trunk_red()
        a = self.lane(1, "test_old.py", OLD + "# touched")
        with mock.patch.object(c, "load_factor", return_value=2), \
                mock.patch.object(fastmerge, "_interaction", return_value=(["test_old.py", "test_extra.py"], {})), \
                mock.patch.object(fastmerge, "_run_trunk", wraps=fastmerge._run_trunk) as trunk:
            got = fastmerge.merge_now(self.p, [a], "default land", main=self.repo, default=True)
        self.assertEqual(got["merged"], [a], got)
        self.assertIn("test_old.Old", got["forgiven"])
        self.assertEqual(trunk.call_count, 1)
        self.assertEqual(trunk.call_args.args[2], ["test_old.py"])

    def test_a_busy_inconclusive_run_cannot_land_or_fan_out(self):
        a = self.lane(1, "test_old.py", OLD)
        before = self.head()
        with mock.patch.object(c, "load_factor", return_value=2), \
                mock.patch.object(fastmerge, "_run", return_value=(124, "timeout")), \
                mock.patch.object(fastmerge, "_run_trunk", return_value=(0, "")) as trunk, \
                mock.patch.object(fastmerge, "_blame") as blame:
            with self.assertRaisesRegex(c.PolicyError, "no verdict"):
                fastmerge.merge_now(self.p, [a], "default land", main=self.repo, default=True)
        trunk.assert_not_called()
        blame.assert_not_called()
        self.assertEqual(self.head(), before)

    def test_a_reviewed_lane_lands_without_a_train_or_a_grant(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with mock.patch.object(train, "train", side_effect=AssertionError("a train ran")):
            got = train._quick_land(self.p, self.repo, [a])
        self.assertEqual(got["merged"], [a], got)
        self.assertEqual(got["left_out"], [])
        self.assertGreater(got["merged_at"], 0)
        self.assertFalse(c.ledger_tail(self.p, 100, ["lane_live"]))  # the land owns this record
        train._train_times(self.p, "L", 1, got, {a: c.find_brief(self.p, a)}, 1)
        self.assertEqual([e["task"] for e in c.ledger_tail(self.p, 100, ["lane_live"])], [a])
        self.assertIn("test_a.py", self.git("show", "--stat", "HEAD") + self.git("log", "-3", "--stat"))

    def test_the_default_land_keeps_the_review_hold(self):
        # security review: the default land is no --past-review: a lane its review hold names is left out, not merged
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        d = self.lane(2, "test_d.py", TEST.format("D", "True"))
        held = "held: not reviewed at this tip (test)"
        real = lanes.review_hold
        with mock.patch.object(lanes, "review_hold", lambda b, tip, memo=None: held if b.id == a else real(b, tip, memo)), \
                mock.patch.object(train, "train", side_effect=AssertionError("a train ran")):
            got = train._quick_land(self.p, self.repo, [a, d])
        self.assertEqual(got["merged"], [d], got)
        self.assertIn(a, [i for i, _ in got["left_out"]])

    def test_a_gated_project_or_the_full_gate_trains(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        c.update_meta(self.p, train_mode="gated")
        self.assertIsNone(train._quick_land(self.p, self.repo, [a]))
        c.update_meta(self.p, train_mode=None)
        with mock.patch.dict(os.environ, {"FOREMAN_FULL_GATE": "1"}):
            self.assertIsNone(train._quick_land(self.p, self.repo, [a]))

    def test_a_lane_the_judge_refuses_is_left_out_not_trained(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "test_b.py", TEST.format("B", "False"))
        with mock.patch.object(train, "train", side_effect=AssertionError("a train ran")):
            got = train._quick_land(self.p, self.repo, [a, b])
        self.assertEqual(got["merged"], [a], got)
        self.assertEqual([i for i, _ in got["left_out"]], [b])

    def test_a_held_trunk_lock_is_a_lock_timeout_for_the_land_loop_not_a_refusal(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with mock.patch.object(fastmerge, "LOCK_WAIT_S", 0.2), lanes.train_lock(self.p):
            with self.assertRaises(c.LockTimeout):
                train._quick_land(self.p, self.repo, [a])

    def test_no_affected_command_trains(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        with mock.patch.object(c, "read_meta", return_value={}):
            self.assertIsNone(train._quick_land(self.p, self.repo, [a]))

    def test_the_shape_modules_stay_off_the_merge_path(self):
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "test_docs.py"), "w") as f:
            f.write("import os, unittest\nclass Sweep(unittest.TestCase):\n"
                    "    def test_it(self):\n        self.assertFalse(os.path.exists('STRAY.txt'))\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a repo-shape sweep that reads the tree")
        b = self.lane(2, "STRAY.txt", "x\n")
        got = train._quick_land(self.p, self.repo, [b])
        self.assertEqual(got["merged"], [b], got)


class QuickReviewEvidence(FastBase):
    """T-13413, T-13415, T-13425. A routing decision is valid only for the same inputs."""

    def test_route_passes_both_reviewed_commits_without_a_waiver(self):
        tid = self.lane(1, "example.txt", "first version\n")
        head = self.head()
        tip = self.git("rev-parse", "foreman/lane1")
        with mock.patch.object(lanes, "_return_shape", return_value="") as shape, \
                mock.patch.object(fastmerge, "merge_now", return_value={"merged": [], "refused": {}}) as merge:
            train._quick_land(self.p, self.repo, [tid])
        shape.assert_called_once_with(self.repo, tip, head, tid, strict=True)
        self.assertEqual(merge.call_args.kwargs["printed"], {tid: tip})
        self.assertEqual(merge.call_args.kwargs["printed_base"], {tid: head})
        self.assertFalse(merge.call_args.kwargs["past_review"])

    def test_audit_time_cannot_replace_a_matching_tree(self):
        brief = mock.Mock()
        brief.audits.return_value = [("intent", "2001-01-01", "reviewed"), ("quality", "2099-01-01", "other"),
                                     ("adversary", "2099-01-01", "")]
        self.assertEqual(train._counted_lenses(brief, tree="reviewed"), {"intent"})
        self.assertEqual(train._counted_lenses(brief, tree=""), set())


class IntegratedBatch(FastBase):
    """T-3649. Two individually accepted changes can cost too much together."""

    def assert_batch_held(self, quick):
        self.grant()
        self.fm("lane", "mode", "gated")
        names = ("plugin/lib/one.py", "plugin/lib/two.py")
        ids = [self.lane(i, name, "COUNT = 1\n") for i, name in enumerate(names, 1)]
        base = self.head()
        judged = []

        def budget(project, brief, main, ref, files, **kwargs):
            if set(names) <= set(files):
                judged.append(ref)
                return ["combined footprint too large"]
            return []

        with mock.patch.object(selfgate, "applies", return_value=True), \
                mock.patch.object(selfgate, "gate", side_effect=budget):
            with self.assertRaisesRegex(c.PolicyError, "combined footprint"):
                if quick:
                    fastmerge.merge_now(self.p, ids, "fixture", skip_judge=True)
                else:
                    train.train(self.p, self.repo, ids, defer_verify=True)
        self.assertEqual(self.head(), base)
        self.assertEqual(len(judged), 1)
        for path in names:
            self.assertEqual(self.git("show", f"{judged[0]}:{path}"), "COUNT = 1")

    def test_gated_train_checks_the_combined_tree(self):
        self.assert_batch_held(False)

    def test_quick_merge_checks_the_combined_tree(self):
        self.assert_batch_held(True)


class RenamedGatePaths(FastBase):
    """T-13793. Moving a gate file still changes the original path."""

    def test_train_and_hook_and_judge_read_the_source_of_a_rename(self):
        paths = ("plugin/lib/sampo/train.py", "plugin/settings.json")
        for i, path in enumerate(paths):
            full = os.path.join(self.repo, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w") as out:
                out.write(f"# fixture {i}\n")
        self.git("add", *paths)
        self.git("commit", "-qm", "base with train and hook inputs")
        self.git("config", "diff.renames", "true")
        self.git("checkout", "-qb", "moved")
        for i, path in enumerate(paths):
            self.git("mv", path, f"ordinary-{i}.txt")
        self.git("commit", "-qm", "move both files")
        tip = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "-")
        with mock.patch.object(train, "_git", wraps=train._git) as read:
            self.assertEqual([check(self.repo, tip) for check in (train.pipeline_lane, train.hook_lane, train.judge_lane)],
                             [True, True, True])
            self.assertEqual(read.call_count, 1)

    def test_an_unreadable_diff_requires_the_train_without_caching_a_guess(self):
        tip = "missing"
        with mock.patch.object(train, "_git", return_value=mock.Mock(returncode=1)):
            self.assertTrue(train.pipeline_lane(self.repo, tip))
            self.assertNotIn(tip, train._PIPE_TIPS)
            self.assertIsNone(train._touches_pipeline_funcs(self.repo, tip, ["plugin/lib/sampo/cli.py"]))

        def unread(main, *args, **kw):  # the files are read, the functions in one of them are not
            return mock.Mock(returncode=int("-U0" in args), stdout="plugin/lib/sampo/cli.py\0plugin/lib/sampo/core.py\0")
        for flags in (train._PIPE_TIPS, train._HOOK_TIPS, train._JUDGE_TIPS):
            self.addCleanup(flags.pop, tip, None)
        with mock.patch.object(train, "_git", side_effect=unread):
            self.assertTrue(train.pipeline_lane(self.repo, tip))
            self.assertNotIn(tip, train._PIPE_TIPS)
            self.assertEqual((train.hook_lane(self.repo, tip), train.judge_lane(self.repo, tip)), (True, False), "what was read stands")


class PipelineLaneTrains(FastBase):
    """T-13167: a lane that changes the pipeline's own modules still trains first, alone."""

    def test_a_lane_touching_the_train_or_the_quick_land_is_no_quick_land(self):
        for n, f in ((1, "plugin/lib/sampo/train.py"), (2, "plugin/lib/sampo/fastmerge.py")):
            a = self.lane(n, f, "# changed\n")
            self.assertIsNone(train._quick_land(self.p, self.repo, [a]), f)
        self.assertNotIn("STRAY", self.git("log", "-1", "--format=%s"))

    def test_one_pipeline_lane_in_a_batch_sends_the_whole_batch_to_the_train(self):
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "plugin/lib/sampo/lanes.py", "# changed\n")
        self.assertIsNone(train._quick_land(self.p, self.repo, [a, b]))
        self.assertTrue(train.pipeline_lane(self.repo, train._lane_tip(self.repo, cli.need_brief(self.p, b))))


class ShapeSchedule(unittest.TestCase):
    def rows(self, count):
        return {str(i): dict(n=i, sha=str(i), fast_merge=True, at=c.iso(1000)) for i in range(1, count + 1)}

    def test_small_batches_use_the_stored_utc_timestamp_and_the_exact_due_boundary(self):
        rows = self.rows(2)
        with mock.patch.object(lanes, "pm_records", return_value=rows), mock.patch.object(c, "read_meta", return_value={}):
            due = 1000 + fastmerge.SHAPE_EVERY_S
            self.assertFalse(fastmerge.shape_due(None, now=due - 1))
            self.assertTrue(fastmerge.shape_due(None, now=due))
            rows["1"]["at"] = 990
            self.assertTrue(fastmerge.shape_due(None, now=due - 10))
            rows["1"]["at"] = "invalid"
            self.assertFalse(fastmerge.shape_due(None, now=due - 1))

    def test_one_read_per_decision_even_with_an_existing_green_mark(self):
        rows = self.rows(459)
        with mock.patch.object(lanes, "pm_records", return_value=rows) as records, \
                mock.patch.object(c, "read_meta", return_value={"shape_green": "453"}):
            self.assertTrue(fastmerge.shape_due(None, now=1000))
            self.assertEqual(records.call_count, 1)

    def test_failed_history_with_partial_output_keeps_every_merge_due(self):
        old, green = "1" * 40, "2" * 40
        rows = {old: dict(n=1, sha=old, fast_merge=True, at=1)}
        git = mock.Mock(side_effect=[mock.Mock(returncode=0), mock.Mock(returncode=124, stdout=old + "\n")])
        with mock.patch.object(lanes, "pm_records", return_value=rows), \
                mock.patch.object(c, "read_meta", return_value={"shape_green": green}), \
                mock.patch.object(fastmerge, "_g", return_value=git):
            self.assertEqual(fastmerge._shape_rows(None, "main"), (green, list(rows.values())))
            self.assertEqual(git.call_count, 2)

    def test_bisect_considers_the_last_eligible_merges_only_and_keeps_order(self):
        rows = self.rows(459)
        git = mock.Mock(side_effect=lambda _, *args: mock.Mock(returncode=int(args[-2] in ("458", "456"))))
        got = fastmerge._shape_window(git, "root", "tip", list(rows.values()))
        expected = [sha for sha in rows if sha not in ("458", "456")][-fastmerge.SHAPE_WINDOW:]
        self.assertEqual(got, expected)
        self.assertEqual(git.call_count, fastmerge.SHAPE_WINDOW + 2)


class ShapeOrdinaryMark(FastBase):
    """A green trunk commit can be a release note with no post-merge sequence number."""

    def commit_tip(self, label):
        self.git("commit", "--allow-empty", "-qm", label)
        return self.head()

    def test_a_green_commit_between_quick_merges_covers_only_its_ancestors(self):
        old = self.head()
        green = self.commit_tip("release notes")
        c.update_meta(self.p, shape_green=green)
        self.commit_tip("ordinary change")
        rows = {old: dict(n=1, sha=old, fast_merge=True, at=1)}
        with mock.patch.object(lanes, "pm_records", return_value=rows), \
                mock.patch.object(fastmerge, "_shape_at", return_value=("red", {"A"}, "test failure")) as judge:
            self.assertFalse(fastmerge.shape_due(self.p, now=10000))
            self.assertEqual(fastmerge.shape_run(self.p, self.repo)["state"], "idle")
            judge.assert_not_called()
            # A forced check still tests this tip. A failure here must never implicate an already covered merge.
            self.assertEqual(fastmerge.shape_run(self.p, self.repo, force=True)["state"], "red")
            judge.assert_called_once_with(self.p, self.repo, self.head())
            new = self.commit_tip("next quick merge")
            rows[new] = dict(n=2, sha=new, fast_merge=True, at=10000)
            self.assertEqual(fastmerge._shape_rows(self.p), (green, [rows[new]]))
            self.assertFalse(fastmerge.shape_due(self.p, now=10001))
            self.assertTrue(fastmerge.shape_due(self.p, now=10000 + fastmerge.SHAPE_EVERY_S))

    def test_unreadable_or_diverged_green_history_never_hides_work(self):
        old = self.head()
        other = self.commit_tip("other branch")
        self.git("checkout", "-q", "--detach", old)
        self.commit_tip("new branch")
        rows = {old: dict(n=1, sha=old, fast_merge=True, at=1)}
        with mock.patch.object(lanes, "pm_records", return_value=rows):
            for mark in (other, "f" * 40, ""):
                c.update_meta(self.p, shape_green=mark)
                self.assertTrue(fastmerge.shape_due(self.p, now=10000), mark)


class ShapeAttribution(unittest.TestCase):
    """T-13464, T-13465. A later trunk failure is not evidence about a quick merge."""

    def run_shape(self, candidate, parent=("green", set(), ""), pauses=(False,), filed=None):
        from sampo import ahead

        rows = [{"sha": "quick", "task": "T-1"}]
        def git(_, *args):
            return mock.Mock(stdout="parent" if args[-1] == "quick^1" else "head", returncode=0)

        observations = {"head": ("red", {"A", "B"}, ""), "quick": candidate, "parent": parent}
        with mock.patch.object(ahead, "paused", side_effect=list(pauses) + [pauses[-1]] * 6), \
                mock.patch.object(fastmerge, "_shape_rows", return_value=("", rows)), \
                mock.patch.object(fastmerge, "_g", return_value=git), \
                mock.patch.object(fastmerge, "_shape_at", side_effect=lambda p, m, sha: observations[sha]) as judge, \
                mock.patch.object(c, "update_meta") as self.meta, mock.patch.object(lanes, "pm_records", return_value={}), \
                mock.patch.object(lanes, "trunk_red_capture", side_effect=filed, return_value=("T-5", True)) as self.filed, \
                mock.patch.object(c, "log_event"), \
                mock.patch.object(lanes, "_pm_rec", return_value={"state": "kept", "fix": "T-9"}), \
                mock.patch.object(lanes, "_pm_revert", side_effect=AssertionError("trunk is never taken back")), \
                mock.patch.object(lanes, "pm_set") as mark, mock.patch.object(lanes, "_pm_keep") as keep:
            result = fastmerge.shape_run(None, "main", force=True)
        return result, mark, keep, [x.args[-1] for x in judge.call_args_list]

    def test_a_green_or_unrelated_last_merge_is_never_blamed(self):
        for candidate in (("green", set(), ""), ("red", {"C"}, ""), ("unnamed", set(), "unclear"),
                          ("timeout", set(), "time")):
            with self.subTest(candidate=candidate):
                result, mark, keep, checked = self.run_shape(candidate)
                self.assertEqual(result["state"], "timeout" if candidate[0] == "timeout" else "red")
                mark.assert_not_called()
                keep.assert_not_called()
                self.assertEqual(checked, ["head", "quick"])
                if candidate[0] == "timeout":  # a cut run is no answer: nothing is filed, and the next hour asks again
                    self.assertFalse(self.filed.called or self.meta.called)
                else:
                    self.assertEqual((result["fix"], self.filed.call_args.args[2]), ("T-5", ["A", "B"]))
                    self.meta.assert_called_once_with(None, shape_red="head")

    def test_an_unexplained_red_with_no_fix_filed_is_no_final_answer(self):
        result, *_ = self.run_shape(("green", set(), ""), filed=OSError("full"))
        self.assertEqual(result["state"], "red")
        self.meta.assert_not_called()
        result, mark, *_ = self.run_shape(("red", {"A"}, ""), ("timeout", set(), "time"))
        self.assertEqual(result["state"], "timeout", "the parent's run was cut")
        self.assertFalse(mark.called or self.filed.called or self.meta.called)

    def test_only_current_failures_new_since_the_parent_are_attributed(self):
        _, mark, keep, checked = self.run_shape(("red", {"A", "B", "C"}, ""), ("red", {"B"}, ""))
        self.assertEqual(checked, ["head", "quick", "parent"])
        mark.assert_called_once_with(None, "quick", state="red", classes=["A"])
        keep.assert_called_once_with(None, "main", "quick")
        self.assertEqual(self.filed.call_args.args[2], ["B"], "what the merge does not explain gets a fix as well")
        self.meta.assert_called_once_with(None, shape_red="head")

    def test_mid_run_pause_stops_new_probes_and_files_nothing(self):
        result, mark, keep, checked = self.run_shape(("red", {"A"}, ""), pauses=(False, True))
        self.assertEqual(result["state"], "paused")
        self.assertEqual(checked, ["head"])
        mark.assert_not_called()
        keep.assert_not_called()


class ShapeBisectRevert(FastBase):
    """T-13167: the out-of-band trunk shape run bisects a red over the merges since the last green."""

    def sweep(self):
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "test_docs.py"), "w") as f:
            f.write("import os, unittest\nclass Sweep(unittest.TestCase):\n"
                    "    def test_it(self):\n        self.assertFalse(os.path.exists('STRAY.txt'))\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a repo-shape sweep that reads the tree")

    def test_a_red_is_bisected_to_its_merge_which_stays_with_its_fix_filed(self):
        self.sweep()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        b = self.lane(2, "STRAY.txt", "x\n")
        d = self.lane(3, "test_d.py", TEST.format("D", "True"))
        got = train._quick_land(self.p, self.repo, [a])
        self.assertEqual(got["merged"], [a])
        self.assertEqual(fastmerge.shape_run(self.p, self.repo, force=True)["state"], "green")
        for i in (b, d):
            self.assertEqual(train._quick_land(self.p, self.repo, [i])["merged"], [i])
        self.assertTrue(os.path.exists(os.path.join(self.repo, "STRAY.txt")))
        for i in (a, b, d):  # the land closes what it merged
            br = cli.need_brief(self.p, i)
            br.meta["status"] = "done"
            c.save_brief(self.p, br)
        head = self.git("rev-parse", "HEAD")
        res = fastmerge.shape_run(self.p, self.repo, force=True)
        self.assertEqual(res["state"], "kept", res)
        self.assertEqual(res["culprit"], b)
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "trunk stays")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "STRAY.txt")))
        self.assertEqual(cli.need_brief(self.p, res["fix"]).meta["priority"], "urgent")
        with mock.patch.object(fastmerge, "_shape_at", side_effect=AssertionError("the same trunk run again")):
            self.assertEqual(fastmerge.shape_run(self.p, self.repo)["state"], "idle")
        with mock.patch.object(fastmerge, "_shape_at", return_value=("red", set(res["names"]), "")) as judge:
            self.assertEqual(fastmerge.shape_run(self.p, self.repo, force=True)["state"], "red")
            judge.assert_called_once()  # the red is on record with its fix: no bisect again
        brief = cli.need_brief(self.p, b)
        self.assertEqual(brief.meta.get("status"), "done", "no task reopens")
        with open(brief.path, encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(any("Sweep" in n or "test_docs" in n or "test_it" in n for n in res["names"]), res)
        for n in res["names"]:
            self.assertIn(n, text, "the task's log names the red")
        self.assertTrue(lanes._pm_rec(self.p, res["sha"])["owed_suite"], "its own verify had not run: the record owes it")

    def test_a_red_the_parent_already_had_blames_no_merge(self):
        # security review: the bisect's pick is confirmed: a red its first parent shows too is no merge's
        self.sweep()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        train._quick_land(self.p, self.repo, [a])
        with mock.patch.object(fastmerge, "_shape_at", return_value=("red", {"test_docs.Sweep"}, "")):
            res = fastmerge.shape_run(self.p, self.repo, force=True)
        self.assertEqual(res["state"], "red", res)
        self.assertIn("parent", res["said"])
        self.assertEqual(cli.need_brief(self.p, res["fix"]).meta["trunk_red"], ["test_docs.Sweep"], "trunk's red has its fix")
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_a.py")), "nothing was reverted")

    def test_a_paused_project_runs_no_shape_run(self):
        c.update_meta(self.p, paused=True)
        with mock.patch.object(fastmerge, "_shape_at", side_effect=AssertionError("a shape run ran")):
            self.assertEqual(fastmerge.shape_run(self.p, self.repo, force=True)["state"], "paused")

    def test_a_green_run_moves_the_mark_and_a_quiet_trunk_is_not_run_again(self):
        self.sweep()
        a = self.lane(1, "test_a.py", TEST.format("A", "True"))
        train._quick_land(self.p, self.repo, [a])
        self.assertEqual(fastmerge.shape_run(self.p, self.repo, force=True)["state"], "green")
        self.assertEqual(fastmerge.shape_run(self.p, self.repo)["state"], "idle")


if __name__ == "__main__":
    unittest.main()
