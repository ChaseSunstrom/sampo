"""T-6744 (T-4731): a scratch tree that is gone (no .git) reads as lost, never as a red run: the probe and base-red checks
and the lane and ship verify trees all use the same loss detection. Pinned on the helpers those checks call."""
import inspect
import os
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)

from sampo import lanes, train


class ScratchLossDetection(unittest.TestCase):
    def test_scratch_loss_detection(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            gone = os.path.join(tmp, "gone")
            with self.assertRaises(train._Lost):
                train._lost_check(gone)
            self.assertTrue(lanes._tree_lost(gone))
            kept = os.path.join(tmp, "kept")
            os.makedirs(kept)
            with open(os.path.join(kept, ".git"), "w", encoding="utf-8") as f:
                f.write("gitdir: /nowhere\n")
            train._lost_check(kept)  # no raise
            self.assertFalse(lanes._tree_lost(kept))
        self.assertIn("_lost_check(", inspect.getsource(train._probe_once), "the probe checks its tree")
        self.assertIn("_lost_check(", inspect.getsource(train._base_red_once), "the base-red check reads its tree")
        self.assertIn("_tree_lost(", inspect.getsource(lanes._pm_verify_claimed), "the ship verify tree is checked")


class ProbeRerunsAnUnparsedRed(unittest.TestCase):
    """T-3606: the probe's red with no parsed failure name reruns the whole affected command once before the base is
    blamed; a parsed failure keeps its own rerun of the named classes and blames the base with no rerun loop."""

    def probe(self, outputs, reset_rc=0, held=None, tests=("test_x.py",), own=(),
              stack=(), conflict=None, command="run-the-tests"):
        """_probe_once on stubs: each run of the affected command returns the next (exit, output) of `outputs`; the
        output's text stands for the names _failed reads ("PARSED" names test_x.X, anything else names none). `events`
        keeps the order of the runs and the git calls (self.events), so a reset's place is checked too."""
        import shutil
        import tempfile
        from unittest import mock
        from sampo import cli, core as c
        tmp = tempfile.mkdtemp(prefix="probe-rerun-")
        self.addCleanup(shutil.rmtree, tmp, True)
        wt = os.path.join(tmp, "wt")
        os.makedirs(wt)
        runs, left, events = [], list(outputs), []
        self.events = events
        self.affected_calls = []

        def fake_affected(pw, since=None, among=None):  # `among` narrows the tests like cli.affected does
            self.affected_calls.append(among)
            if among is None:
                return (command, list(tests), {"x.py"})
            return ("run-the-rest", [t for t in tests if t in among], {"x.py"})

        def fake_run(cwd, cmd, *args, **kwargs):
            runs.append(cmd)
            events.append(("run",))
            return left.pop(0)

        def fake_git(*args, **kwargs):
            events.append(("git", args))
            if "merge" in args and args[-1] == conflict:
                return mock.Mock(returncode=1, stdout="")
            return mock.Mock(returncode=reset_rc if "reset" in args else 0, stdout="")

        p = mock.Mock(slug="probe-test", dir=tmp, lane=None, root=tmp)
        b = mock.Mock()
        notes = []
        stubs = [mock.patch.object(train, "_git", side_effect=fake_git),
                 mock.patch.object(train, "_lane_git", side_effect=fake_git),  # T-6325: the merges go through it
                 mock.patch.object(train, "_lost_check"),
                 mock.patch.object(train, "_ran_green", return_value=held or {}),
                 mock.patch.object(train, "_first_failures", return_value={}),
                 mock.patch.object(train, "_failed", side_effect=lambda out: ["test_x.X"] if out == "PARSED" else []),
                 mock.patch.object(train, "verify_scratch", return_value=wt),
                 mock.patch.object(c, "scratch_release"),
                 mock.patch.object(c, "run_command", side_effect=fake_run),
                 mock.patch.object(c, "own_test_modules", return_value=set(own)),
                 mock.patch.object(cli, "_venv_env", return_value=({}, None)),
                 mock.patch.object(cli, "affected", side_effect=fake_affected)]
        for s in stubs:
            s.start()
            self.addCleanup(s.stop)
        why = train._probe_once(p, tmp, "base", b, "tip", notes, cli, stack)
        return why, runs, notes

    def test_a_stack_conflict_cannot_turn_a_known_red_lane_green(self):
        for conflict in ("ahead", "tip"):
            with self.subTest(conflict=conflict):
                why, runs, _ = self.probe([], stack=("ahead", "second"), conflict=conflict)
                self.assertIn("stack", why)
                self.assertFalse(runs)
        # A first probe which cannot build its tree still leaves the untested
        # lane to the normal merge gates. No prior red needs overturning.
        self.assertEqual(self.probe([], conflict="tip")[0], "")

    def test_a_stacked_recheck_needs_a_completed_test_run(self):
        self.assertTrue(self.probe([], stack=("ahead",), command=None)[0])
        for result in ((5, ""), (124, "timeout"), (0, "Ran 0 tests in 0s\nOK"),
                       (0, "  not run class: test_x.X\nOK"), (0, "OK (skipped=1)"),
                       (0, "run.py: no test matches test_x.X"), (0, "FAILED (failures=1)")):
            with self.subTest(result=result):
                why, runs, _ = self.probe([result], stack=("ahead",))
                self.assertTrue(why)
                self.assertEqual(len(runs), 1)

    def test_a_stacked_recheck_requires_a_real_pass_even_when_a_timing_can_be_downgraded(self):
        from unittest import mock
        with mock.patch.object(train, "_measured_once", side_effect=lambda invoke: (0, invoke()[1])):
            why, runs, _ = self.probe([(1, "timing-only failure")], stack=("ahead",))
        self.assertTrue(why)
        self.assertEqual(len(runs), 1)

    def test_a_native_stack_recheck_needs_a_positive_complete_run_footer(self):
        cmd = "python3 plugin/tests/run.py test_x"
        ran = "Ran 1 tests in 0.2s (1 jobs, 1 at a time)"
        for out in ("", "OK", ran, ran + "\nINCOMPLETE (stopped at its deadline)",
                    ran + "; skipped=1\n\nOK", ran + "; expected failures=1\n\nOK",
                    "Ran 0 tests in 0.1s (0 jobs); 1 more green in the cache\n\nOK"):
            with self.subTest(out=out):
                self.assertTrue(self.probe([(0, out)], stack=("ahead",), command=cmd)[0])
        self.assertFalse(self.probe([(0, ran + "\n\nOK\n")], stack=("ahead",), command=cmd)[0])
        self.assertTrue(self.probe([(0, "")], stack=("ahead",))[0])

    def test_a_stacked_recheck_cannot_use_an_earlier_standalone_pass(self):
        why, runs, _ = self.probe([(0, "Ran 1 test in 0.1s\nOK")], held={"test_x.py": "tree"}, stack=("ahead",))
        self.assertEqual(why, "")
        self.assertEqual(len(runs), 1)

    def test_an_unparsed_red_that_is_green_on_a_rerun_blames_no_one(self):
        why, runs, notes = self.probe([(1, "garbage"), (0, "")])
        self.assertEqual(why, "", "the rerun is green: the lane is not blamed")
        self.assertEqual(len(runs), 2, "the whole command ran once more before any base was blamed")
        self.assertTrue(any("flaky" in w for _, w in notes), notes)

    def test_an_unparsed_red_that_stays_red_blames_the_lane_with_its_exit(self):
        why, runs, notes = self.probe([(1, "garbage"), (1, "garbage"), (0, "")])
        self.assertEqual(why, "its affected tests fail with the lane merged onto the base: exit 1")
        self.assertEqual(len(runs), 3, "one rerun, then the bare base: green there, so the lane is blamed")

    def test_an_unparsed_red_that_is_red_on_the_base_too_is_not_the_lanes(self):
        why, runs, notes = self.probe([(1, "garbage"), (1, "garbage"), (1, "garbage")])
        self.assertEqual(why, "", "red on the bare base as well: the base's, left to the gates")
        self.assertEqual(len(runs), 3, "one rerun, then the bare base: no loop")
        self.assertTrue(any("base" in w for _, w in notes), notes)

    def test_the_bare_base_is_reset_between_the_rerun_and_the_base_run(self):
        self.probe([(1, "garbage"), (1, "garbage"), (0, "")])
        seq = ["reset" if e[0] == "git" and "reset" in e[1] else "run" for e in self.events
               if e[0] == "run" or "reset" in e[1]]
        self.assertEqual(seq, ["run", "run", "reset", "run"], "the base run must start from the base, not the lane")

    def test_a_failed_reset_before_the_base_run_is_a_lost_tree_not_a_verdict(self):
        with self.assertRaises(train._Lost):
            self.probe([(1, "garbage"), (1, "garbage"), (0, "")], reset_rc=1)

    def test_an_unparsed_red_cannot_borrow_a_different_base_failure(self):
        why, runs, _ = self.probe([(1, "lane"), (1, "lane"), (1, "another error")])
        self.assertIn("exit 1", why)
        self.assertEqual(len(runs), 3)

    def test_an_unparsed_red_cannot_be_excused_by_an_incomplete_or_named_rerun(self):
        for second in [(5, ""), (124, "timeout"), (0, "OK (skipped=1)"), (1, "PARSED")]:
            with self.subTest(second=second):
                why, runs, _ = self.probe([(1, "bad"), second])
                self.assertIn("exit 1", why)
                self.assertEqual(len(runs), 2)

    def test_a_disk_refusal_after_checkout_is_no_evidence_against_the_lane(self):
        line = "FAIL  disk                 8729 MB free on checkout, below the 9 GB test floor. No tests started."
        with self.assertRaisesRegex(lanes.VerifyDisk, lanes.VERIFY_DISK):
            self.probe([(75, line)])

    def test_no_unparsed_retry_for_invalid_selectors_signals_or_slow_runs(self):
        from sampo import cli
        for first in [(1, "run.py: no test matches invalid"), (137, "killed"), (127, "missing")]:
            why, runs, _ = self.probe([first])
            self.assertTrue(why)
            self.assertEqual(len(runs), 1)
        with unittest.mock.patch.object(cli, "_slow_gate", return_value=0):
            why, runs, _ = self.probe([(1, "bad")])
        self.assertTrue(why)
        self.assertEqual(len(runs), 1)

    def test_an_unparsed_red_that_could_be_the_lanes_own_test_is_never_excused(self):
        why, runs, _ = self.probe([(1, "bad"), (1, "bad")], own={"test_x"})
        self.assertIn("exit 1", why)
        self.assertEqual(len(runs), 2)

    def test_a_failed_reset_is_also_a_lost_tree_for_a_named_failure(self):
        with self.assertRaises(train._Lost):
            self.probe([(1, "PARSED"), (1, "PARSED"), (1, "PARSED")], reset_rc=1)

    def test_a_parsed_red_still_blames_the_base_without_a_rerun_loop(self):
        why, runs, notes = self.probe([(1, "PARSED"), (1, "PARSED"), (0, "")])
        self.assertTrue(why.startswith("its affected tests fail with the lane merged onto the base: "), why)
        self.assertIn("test_x.X", why)
        self.assertEqual(len(runs), 3, "the named class reruns, then the base: no whole-command rerun")

    def test_a_partly_held_probe_runs_only_the_classes_that_do_not_hold(self):
        # T-3643: test_a holds on its own green run, so only test_b runs: cli.affected gets among={test_b.py}
        why, runs, notes = self.probe([(0, "")], held={"test_a.py": "t" * 40}, tests=("test_a.py", "test_b.py"))
        self.assertEqual(why, "")
        self.assertEqual(self.affected_calls, [None, {"test_b.py"}], "the held class is left out of the narrowed set")
        self.assertEqual(len(runs), 1, "one run of the rest; the held class does not run")
        self.assertIn("run-the-rest", runs[0], "the narrowed command is the one that runs")
        self.assertTrue(any("1 of 2 test(s) still hold" in w and "running test_b.py" in w for _, w in notes), notes)


class StackReadmission(unittest.TestCase):
    """T-8145: stop before a train builds anything and inspect its selected prefix."""

    def candidates(self, retries):
        import json
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from sampo import big, cli, core as c, release

        root = self.enterContext(tempfile.TemporaryDirectory())
        p = c.Project("stack", root, root, None)
        ids = ["a", *retries]
        self.batches = []
        candidates = []

        def fan(argvs, main, jobs):
            batch, out = [], []
            self.batches.append(batch)
            for argv in argvs:
                job = json.loads(argv[-1])
                tid, stack = job["id"], tuple(job["stack"])
                batch.append((tid, stack))
                rc, why = (0, "" if tid == "a" else train.PROBE_RED + ": test_x.X")
                if stack:
                    rc, why = retries[tid](stack)
                text = train.MARK + json.dumps({"why": why, "seen": [], "info": {}})
                out.append(SimpleNamespace(returncode=rc, stdout=text, stderr=""))
            return out

        def brief(p, tid):
            return SimpleNamespace(id=tid, meta={"lane_branch": tid}, status="active",
                                   verify_cmds=lambda: [(1, "check")])

        class Selected(Exception):
            pass

        def capture(p, main, base, rows):
            candidates.extend(b.id for b, tip in rows)
            raise Selected

        def patch(module, key, **kw):
            self.enterContext(mock.patch.object(module, key, **kw))

        patch(c, "private_terms", return_value=[])
        patch(release, "say_no_list")
        patch(c, "read_meta", return_value={"checks": ["check"]})
        patch(c, "host_strain", return_value=False)
        patch(big, "target", return_value="integration")
        patch(cli, "need_brief", side_effect=brief)
        patch(cli, "suite_gate", return_value=False)
        patch(train, "paused_stop", return_value="")
        patch(train, "_integration_base", return_value="base")
        def resolve(main, *args):
            # A branch selector is not the commit returned by rev-parse. The stack
            # uses the symbolic test tips a, b, ... regardless of their ref names.
            if args[-1] == "base^{tree}":
                return SimpleNamespace(stdout="base-tree")
            self.assertEqual(args[:2], ("rev-parse", "--verify"))
            refs = {f"refs/heads/{tid}^{{commit}}": tid for tid in ids}
            return SimpleNamespace(stdout=refs[args[-1]])

        patch(train, "_git", side_effect=resolve)
        patch(train, "_ref_ok", return_value=True)
        patch(train, "_holds", return_value=[""] * len(ids))
        patch(train, "wait_prefetch", return_value=0)
        patch(train, "_precheck_lookup", return_value=(None, ""))
        patch(train, "_precheck_keep")
        patch(train, "_fan", side_effect=fan)
        patch(train, "_map_budget", side_effect=capture)
        with self.assertRaises(Selected):
            train._run(p, root, ids, target="integration")
        return candidates

    def test_recovered_lane_joins_the_next_stack_without_replaying_earlier_probes(self):
        selected = self.candidates({"b": lambda stack: (0, "" if stack == ("a",) else "missing helper"),
                                    "red": lambda stack: (0, "still red"),
                                    "c": lambda stack: (0, "" if stack == ("a", "b") else "missing b")})
        self.assertEqual(selected, ["a", "b", "c"])
        self.assertEqual([t for t, _ in self.batches[0]], ["a", "b", "red", "c"])
        self.assertEqual([row for batch in self.batches[1:] for row in batch],
                         [("b", ("a",)), ("red", ("a", "b")), ("c", ("a", "b"))])

    def test_a_failed_child_cannot_promote_a_red_lane_even_with_a_green_marker(self):
        self.assertEqual(self.candidates({"b": lambda stack: (124, "")}), ["a"])

    def test_stack_still_stops_on_a_lost_worktree_or_a_disk_refusal(self):
        from sampo import core as c
        for why in (train.WT_GONE, train.VERIFY_DISK):
            with self.subTest(why=why), self.assertRaises(c.PolicyError):
                self.candidates({"b": lambda stack: (0, why)})


if __name__ == "__main__":
    unittest.main()
