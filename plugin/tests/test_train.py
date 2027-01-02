# map-class-imports: fastmerge
"""T-4851: the lane check's log. `check started ... log check/ID.log` named a file the check process's own stdout was
(sampo lane accept starts it so), but _run_check held the check's output in memory and printed none of it: every such log
was 0 bytes (T-4147, T-4139, T-4189), and a check cut off at its deadline (60 of 1546 classes in 1200 s) left nothing to
read. Now the check's lines are written to that stdout as they arrive, the result is still read from the same text, and
a hold for a cut-off check names the log."""
# map-links: plugin/lib/sampo/train.py, plugin/lib/sampo/hunkmerge.py
import ast
import contextlib
import functools
import glob
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

import test_land_merged
import test_lane_land
import test_release
from helpers import ForemanTestCase, read_text, site_marks, sleep_of
from test_accept_check import AcceptCase, stub
from test_express_lane import ExpressBase
from test_lane_train import OLD, AffectedBase, TrainCase


class RedReasonNamesTheTest(unittest.TestCase):
    def test_the_failing_test_name_is_kept_when_the_exception_line_is_above_the_tail(self):  # T-6673 (T-4703)
        from sampo import train as strain
        out = ("DeprecationError: noise above the test\nFAIL: test_exam (mod.Exam.test_exam)\n"
               "AssertionError: 1 != 2\n" + "  filler\n" * 30)
        why = strain._why_red({"cmd": "python3 -m unittest mod", "out": out, "failing": None, "tail": []})
        self.assertIn("FAIL: test_exam (mod.Exam.test_exam)", why)
        self.assertIn("DeprecationError: noise above the test", why)
from test_land_ship import ShipCase
from test_postmerge import PmCase

from sampo import cli
from sampo import core as c
from sampo import lanepilot
from sampo import lanes as slanes
from sampo import map as smap
from sampo import hunkmerge, pymerge
from sampo import train

LIB = os.path.dirname(os.path.dirname(os.path.abspath(train.__file__)))

# the process sampo lane accept starts: its stdout is the log file; it runs one check and leaves what _run_check gave back
RUNNER = (
    "import json, sys\n"
    "from sampo import train\n"
    "wall, out, cwd, *argv = sys.argv[1:]\n"
    "train.CHECK_WALL_S = float(wall)\n"
    "r, timed_out = train._run_check(argv, cwd)\n"
    "json.dump({'stdout': r.stdout, 'rc': r.returncode, 'timed_out': timed_out, 'result': train._result_of(r)}, open(out, 'w'))\n"
)
# a check that prints a class line, waits for the test to have seen it in the log, then prints the rest and its result
LINES = (
    "import json, os, sys, time\n"
    "print('class test_a.A ok', flush=True)\n"
    "end = time.time() + 60\n"
    "while not os.path.exists(sys.argv[1]) and time.time() < end:\n"
    "    time.sleep(0.05)\n"
    "print('class test_b.B ok', flush=True)\n"
    "print(json.dumps({'exit': 0, 'failed': [], 'cut_off': False, 'tests': [], 'changed': []}, indent=2))\n"
)
HANG = "import time\nprint('class test_a.A ok', flush=True)\nprint('class test_b.B ok', flush=True)\ntime.sleep(600)\n"


def read(path):
    with open(path) as f:
        return f.read()


class NestedStart(unittest.TestCase):  # T-3455 (T-3442): a run.py nested in a slot takes no slot and never waits on the pool. Regression guard: cpu_slot already yields None under SAMPO_SLOT on base, so this round's diff does not turn it red-first.
    def test_nested_start_takes_no_slot_and_does_not_wait_on_the_pool(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "run_nested_start", os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py"))
        run = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(run)
        with mock.patch.dict(os.environ, {"SAMPO_SLOT": "1"}):
            t0 = time.monotonic()
            with run.cpu_slot(wait=600) as got:
                self.assertIsNone(got, "a nested run.py must not hold a pool slot")
            self.assertLess(time.monotonic() - t0, 5, "a nested start waited on the slot pool")


class MirroredEnvNames(unittest.TestCase):  # T-6650 (T-3472): core.mirror_env moves SAMPO_X to FOREMAN_X at import, so train's constant reads take either name
    def test_hold_jobs_lane_checks_shape_runs_and_batch_wall_read_either_name(self):
        from sampo import train
        for fn, suffix, want in ((train.hold_jobs, "HOLD_JOBS", 2), (train.lane_checks, "LANE_CHECKS", 5),
                                 (train.shape_runs, "SHAPE_RUNS", 6), (train.shape_batch_wall, "SHAPE_BATCH_WALL_S", 77)):
            for name in ("FOREMAN_" + suffix, "SAMPO_" + suffix):  # the moved name, and a SAMPO_ name set after import
                with mock.patch.dict(os.environ, {name: str(want)}):
                    for other in ("FOREMAN_" + suffix, "SAMPO_" + suffix):
                        if other != name:
                            os.environ.pop(other, None)
                    self.assertEqual(fn(), want, f"{fn.__name__} ignored {name}")


class ReusePass(ForemanTestCase):  # T-3654 (T-3548): a close on the train's code tree reuses its pass; its own writes are no change. Regression guard: the code it exercises is unchanged by this diff, so it is not red-first proof.
    def setUp(self):
        super().setUp()
        from test_close_step_times import CloseStepTimes
        CloseStepTimes.fixture(self)  # it calls self.write, defined below

    def write(self, rel, text):  # the file write the close-step fixture uses, over this test's repo
        os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def test_reuse_pass_a_close_on_the_trains_code_tree_reuses_it_and_its_own_writes_keep_it(self):
        p, names = self.p, ["test_calc"]
        # T-10769 (in T-14120): a changed CHANGELOG reuses the pass only when a runner reads it clean, so the repo needs one
        # (a stand-in that passes; written before the record, so the code tree the record holds includes it)
        self.write("plugin/tests/run.py", "import sys\nsys.exit(0)  # a stand-in runner: test_docs.Judgment reads clean\n")
        c.log_event(p, "check_run", data={
            "tree": "0" * 12, "code_tree": c.code_tree(self.repo), "env": c.env_id(), "train": ["T-1"],
            "results": [{"cmd": "python3 tests/run.py", "exit": 0, "affected": names}]})

        def hit(why):
            snap = c.worktree_tree(self.repo)
            return cli._cached_pass(p, list(c.read_meta(p).get("checks") or []), snap[:12], (),
                                    c.code_tree(self.repo, snap), names, why)

        self.assertTrue(hit([]), "the train's pass on this code tree was not reused")
        self.write("CHANGELOG.md", "# notes\n")
        self.assertTrue(hit([]), "a close's own changelog line counted as a code change")
        self.write("calc.py", "def add(a, b):\n    return a - b\n")
        why = []
        self.assertIsNone(hit(why), "a code change reused a pass it does not match")
        self.assertTrue(why, "the miss must say why")


class CheckLog(AcceptCase):
    def runner(self, argv, wall=300):
        """_run_check in a process of its own whose stdout is a log file, as the detached check's is: (Popen, log, result file)."""
        log, res = os.path.join(self.tmp, "check-run.log"), os.path.join(self.tmp, "check-run.json")
        with open(log, "w") as out:
            proc = subprocess.Popen([sys.executable, "-c", RUNNER, str(wall), res, self.repo, *argv], stdout=out,
                                    stderr=subprocess.STDOUT, env={**os.environ, "PYTHONPATH": LIB})
        self.addCleanup(proc.kill)
        return proc, log, res

    def until(self, done, seconds=30):
        end = time.time() + seconds
        while time.time() < end:
            if done():
                return True
            time.sleep(0.05)
        return False

    def test_check_log_lines_arrive_while_the_check_runs_and_the_result_is_read_as_before(self):  # check_log_lines
        gate = os.path.join(self.tmp, "gate")
        proc, log, res = self.runner([sys.executable, "-c", LINES, gate])
        seen = self.until(lambda: "class test_a.A ok" in read(log))
        text = read(log)
        open(gate, "w").close()
        self.assertEqual(proc.wait(timeout=60), 0)
        self.assertTrue(seen, "the first class line is in the log before the check ends")
        self.assertNotIn("class test_b.B ok", text, "the second line came after the gate: the first was read while it ran")
        done = read(log)
        self.assertIn("class test_a.A ok", done)
        self.assertIn("class test_b.B ok", done)
        self.assertIn('"exit": 0', done, "the result is in the log too")
        got = json.loads(read(res))
        self.assertEqual((got["rc"], got["timed_out"]), (0, False))
        self.assertEqual(got["result"]["exit"], 0, "_check_result's text is the whole output, as before")
        self.assertIn("class test_a.A ok", got["stdout"])

    def test_check_log_lines_an_empty_or_unterminated_last_line_is_kept(self):  # check_log_lines
        code = "import sys; sys.stdout.write('no newline at the end')"
        proc, log, res = self.runner([sys.executable, "-c", code])
        self.assertEqual(proc.wait(timeout=60), 0)
        self.assertEqual(read(log), "no newline at the end")
        self.assertEqual(json.loads(read(res))["stdout"], "no newline at the end")

    def test_check_log_cut_a_check_killed_at_its_deadline_leaves_its_lines_in_the_log(self):  # check_log_cut
        proc, log, res = self.runner([sys.executable, "-c", HANG], wall=3)
        t0 = time.time()
        self.assertEqual(proc.wait(timeout=90), 0)
        self.assertLess(time.time() - t0, 60, "the reader did not hold the runner past the kill")
        got = json.loads(read(res))
        self.assertTrue(got["timed_out"])
        self.assertEqual(got["rc"], 124)
        done = read(log)
        self.assertIn("class test_a.A ok", done)
        self.assertIn("class test_b.B ok", done)
        self.assertIn("class test_b.B ok", got["stdout"])

    def test_check_log_cut_the_hold_for_a_check_cut_off_twice_names_the_log(self):  # check_log_cut
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(124, cut_off=True))
        self.child(tid, 1, stub(124, cut_off=True), tries=2)
        log = os.path.join(self.tmp, "check.log")
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")
        self.assertIn(log, train._check_hold(self.brief(tid), self.tip(1), self.repo))
        self.assertIn(log, self.accept(tid))

    def test_check_log_cut_a_check_that_ended_without_a_result_names_the_log(self):  # check_log_cut
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, [sys.executable, "-c", "print('boom')"], tries=2)
        said = [x for x in self.brief(tid).section("Log").splitlines() if "no result" in x]
        self.assertTrue(said and os.path.join(self.tmp, "check.log") in said[-1], said)


class CullAllRed(unittest.TestCase):
    """T-5880: a class red in every lane's subset tree is no lane's: the cull reruns it once on the base alone and parks no
    lane for it (the 10:05 land parked 16 of 16 lanes for test_fast_equiv.Passthrough, a flake under load)."""

    @staticmethod
    def shape(extra=None, flake=False):
        """Every subset is red on test_x.K; `extra` {lane: class} adds a red class when that lane is in the subset. `flake`:
        the class passes when the whole batch is run afresh."""
        def run(sel, fresh=False):
            if fresh and flake:
                return train.ShapeVerdict("green", "", 1.0)
            names = ["test_x.K"] + [v for k, v in (extra or {}).items() if k in sel]
            return train.ShapeVerdict("red", ", ".join(names), 1.0, ids=tuple(f"{n}.test_old" for n in names))
        return run

    def cull(self, rerun, ids=("a", "b", "c"), extra=None, flake=False):
        asked, notes = [], []

        def base_rerun(names):
            asked.append(names)
            return train.ShapeVerdict(rerun, names if rerun == "red" else "", 1.0, ids=(f"{names}.test_old",) if rerun == "red" else ())
        got = train._shape_cull(list(ids), self.shape(extra, flake), base_rerun=base_rerun, notes=notes)
        return got, asked, notes

    def test_cull_all_red_a_base_that_is_red_on_the_rerun_parks_no_lane_and_names_the_class(self):
        got, asked, notes = self.cull("red")
        self.assertEqual(got, {}, "nothing parked: the class is red without any lane")
        self.assertEqual(asked, ["test_x.K"], "one rerun of the class, on the base")
        self.assertEqual(notes, [("test_x.K", "red", 3)])

    def test_cull_all_red_a_base_that_is_green_on_the_rerun_is_a_flake_and_parks_no_lane_either(self):
        got, asked, notes = self.cull("green", flake=True)
        self.assertEqual(got, {})
        self.assertEqual(asked, ["test_x.K"])
        self.assertEqual(notes, [("test_x.K", "green", 3)])

    def test_cull_all_red_a_class_that_stays_red_on_the_whole_batch_never_lands_it(self):
        # T-10646 review: green on the base is no pass of the batch's own tree, and that tree is what would land
        got, _, _ = self.cull("green")
        self.assertEqual(sorted(got), ["a", "b", "c"], "the parks go back")

    def test_cull_all_red_a_lane_with_a_red_class_of_its_own_stays_parked_for_that_one_only(self):
        got, asked, notes = self.cull("green", extra={"b": "test_y.M"})
        self.assertEqual(list(got), ["b"])
        self.assertEqual(got["b"][1], "test_y.M")
        self.assertNotIn("test_x.K", got["b"][0])
        self.assertEqual(asked, ["test_x.K", "test_y.M"], "each named class is judged on the base once")

    def test_cull_a_class_in_only_some_trees_is_not_logged_as_red_in_all(self):
        # the land.log line says 'red in all N subset trees': only a class in every tree is noted, not b's own test_y.M
        got, asked, notes = self.cull("green", extra={"b": "test_y.M"})
        self.assertEqual(list(got), ["b"], "b keeps its own class parked")
        self.assertEqual(notes, [("test_x.K", "green", 3)])

    def test_cull_a_class_red_in_only_some_lanes_trees_is_judged_by_its_base_verdict(self):
        # T-7857: a class named by a parked lane is never that lane's red when it is red on the base
        def shape(sel, fresh=False):
            return train.ShapeVerdict("red", "test_x.K", 1.0, ids=("test_x.K.t",)) if "b" in sel else train.ShapeVerdict("green", "", 1.0)
        def base(verdict):
            asked = []

            def rerun(n):
                asked.append(n)
                return train.ShapeVerdict(verdict, n if verdict == "red" else "", 1.0, ids=(f"{n}.t",) if verdict == "red" else ())
            return rerun, asked
        notes = []
        rerun, asked = base("green")
        got = train._shape_cull(["a", "b", "c"], shape, base_rerun=rerun, notes=notes)
        self.assertEqual(list(got), ["b"], "green on the base: b is the culprit")
        self.assertEqual((asked, notes), (["test_x.K"], []), "a note says 'red in all' only for a class red in every tree")
        notes = []
        rerun, asked = base("red")
        got = train._shape_cull(["a", "b", "c"], shape, base_rerun=rerun, notes=notes)
        self.assertEqual(got, {}, "red on the base: no lane is blamed for it")
        self.assertEqual((asked, notes), (["test_x.K"], []))

    def test_cull_a_red_base_frees_only_the_lane_whose_failing_tests_it_covers(self):
        # second review of T-10646: the base red on K.old said nothing of K.new, which lane a breaks
        K, old, new = "test_x.K", "test_x.K.old", "test_x.K.new"

        def cull(base, mine, whole=None):
            def shape(sel, fresh=False):
                got = (whole if whole and len(sel) == 3 else mine) if "a" in sel else ()
                return train.ShapeVerdict("red", K, 1.0, ids=got) if "a" in sel else train.ShapeVerdict("green", "", 1.0)
            return train._shape_cull(["a", "b", "c"], shape, alone=lambda i: shape([i]), base_rerun=lambda k: base)
        red = lambda *ids: train.ShapeVerdict("red", K, 1.0, ids=ids)  # noqa: E731
        got = cull(red(old), (old, new))
        self.assertEqual(list(got), ["a"], "its new failure keeps a parked; b and c land")
        self.assertIn(new, got["a"][0])
        self.assertNotIn(old, got["a"][0])
        self.assertEqual(got["a"][1], K)
        for base in (red(), red(f"{K}.(more)"), train.ShapeVerdict("cut", "", 1.0)):
            self.assertEqual(list(cull(base, (old,))), ["a"], f"a base that names no test, or gives no verdict, frees nobody: {base}")
        self.assertEqual(list(cull(red(old), ())), ["a"], "nor is a lane freed whose own run names none")
        self.assertEqual(list(cull(red(old), (old, f"{K}.(more)"))), ["a"], "nor one whose list was cut")
        self.assertEqual(cull(red(old, new), (old,)), {}, "the base covers all a was red on")
        self.assertEqual(list(cull(red(old), (old,), whole=(old, new))), ["a"],
                         "covered alone, but the whole batch fails a test the base doesn't: the park goes back")

    def test_cull_a_base_rerun_red_only_on_other_classes_keeps_the_park(self):
        # T-8440: a base whose runner is red on test_docs, asked for test_run alone, says nothing of test_run
        def shape(sel, fresh=False):
            return (train.ShapeVerdict("red", "test_run", 1.0, ids=("test_run.Run.t",)) if "a" in sel
                    else train.ShapeVerdict("green", "", 1.0))
        for ids in (["a"], ["a", "b"]):
            got = train._shape_cull(ids, shape, base_rerun=lambda k: train.ShapeVerdict("red", "test_docs", 1.0))
            self.assertEqual((list(got), got["a"][1]), (["a"], "test_run"), ids)
        got = train._shape_cull(["a"], shape, base_rerun=lambda k: train.ShapeVerdict("red", "test_run.Run", 1.0, ids=("test_run.Run.t",)))
        self.assertEqual(got, {}, "a class inside the asked module, red on the base, is no lane's")

    def test_cull_all_red_no_base_rerun_given_parks_as_before_and_a_cut_rerun_parks_nothing(self):
        self.assertEqual(sorted(train._shape_cull(["a", "b"], self.shape())), ["a", "b"])
        with self.assertRaises(train.c.PolicyError) as e:
            train._shape_cull(["a", "b"], self.shape(), base_rerun=lambda n: train.ShapeVerdict("cut", "", 1.0))
        self.assertIn("no lane parked", str(e.exception))

    def test_cull_base_reruns_on_a_partial_park_stop_at_the_search_budget(self):  # T-7871: each may take a 30 min wall
        def shape(sel, fresh=False):
            return train.ShapeVerdict("red", "test_x.K, test_y.M", 1.0) if "a" in sel else train.ShapeVerdict("green", "", 1.0)
        asked = []

        def rerun(k):
            asked.append(k)
            return train.ShapeVerdict("green", "", 100.0)
        got = train._shape_cull(["a", "b", "c"], shape, budget=50, base_rerun=rerun)
        self.assertEqual((list(got), got["a"][1]), (["a"], "test_x.K, test_y.M"))
        self.assertEqual(asked, ["test_x.K"], "the first rerun spent the budget: the second class stays the lane's, unjudged")

    def test_cull_a_cut_base_rerun_on_a_partial_park_keeps_the_park(self):
        # T-7857: the base rerun runs for any park; a cut one parks as before (the class stays the parked lane's red)
        def shape(sel, fresh=False):
            return train.ShapeVerdict("red", "test_x.K", 1.0) if "b" in sel else train.ShapeVerdict("green", "", 1.0)
        got = train._shape_cull(["a", "b", "c"], shape, base_rerun=lambda n: train.ShapeVerdict("cut", "", 1.0))
        self.assertEqual(list(got), ["b"])
        self.assertIn("test_x.K", got["b"][1])


class ShapeKnownRed(unittest.TestCase):
    """T-5982: a repo-shape class red on the base is forgiven (T-5805), and one red in every lane's tree dropped (T-5880),
    only when no lane changed or names its module; unknown own (None) forgives nothing."""

    def live(self, own, merged="test_x.K, test_y.M", base=("test_x.K",), *, evidence=True):
        def run(*args, tests, **kwargs):
            if evidence:
                tests.extend(name.strip() + ".test_failure" for name in merged.split(","))
            return "red", merged

        ids = [name + ".test_failure" for name in base] if evidence else []
        with mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_shape_run", side_effect=run), \
                mock.patch.object(train, "_base_shape_red", return_value=list(base)), \
                mock.patch.object(train, "_base_shape_tests", return_value=ids), \
                mock.patch.object(train, "_trunk_red_capture") as cap:
            return train._live_shape("wt", object(), "main", "base", own=own), cap

    def test_class_names_alone_cannot_forgive_an_unowned_failure(self):
        got, cap = self.live([], merged="test_x.K", evidence=False)
        self.assertEqual((got.verdict, got.names), ("red", "test_x.K"))
        cap.assert_not_called()

    def test_a_base_red_class_is_forgiven_when_no_lane_owns_its_module(self):
        got, cap = self.live([], merged="test_x.K")
        self.assertEqual(got.verdict, "green")
        cap.assert_called_once()

    def test_a_base_red_class_in_a_module_a_lane_changed_is_that_lanes_red(self):
        got, cap = self.live(["test_x"], merged="test_x.K")
        self.assertEqual((got.verdict, got.names), ("red", "test_x.K"))
        got, _ = self.live(["test_x"])
        self.assertEqual(got.names, "test_x.K, test_y.M", "the owned base-red class stays beside the new one")
        cap.assert_not_called()

    def test_an_unknown_own_forgives_nothing_and_a_callable_is_asked_only_for_a_red_tree(self):
        self.assertEqual(self.live(None, merged="test_x.K")[0].verdict, "red")
        asked = []
        self.assertEqual(self.live(lambda: asked.append(1) or [], merged="test_x.K")[0].verdict, "green")
        self.assertEqual(asked, [1])
        with mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_shape_run", return_value=("green", "")):
            train._live_shape("wt", object(), "main", "base", own=lambda: asked.append(2) or [])
        self.assertEqual(asked, [1], "a green tree needs no diff")

    def test_the_cull_never_drops_a_class_as_no_lanes_when_a_lane_owns_its_module(self):
        shape = CullAllRed.shape()
        for own, parked in (([], 0), (["test_x"], 2), (None, 2)):
            asked = []
            got = train._shape_cull(["a", "b"], shape, own=own, base_rerun=lambda k: asked.append(k) or train.ShapeVerdict(
                "red", k, 1.0, ids=(f"{k}.test_old",)))
            self.assertEqual((len(got), bool(asked)), (parked, parked == 0), own)


class ShapeUnownedTrunkRed(unittest.TestCase):  # T-10842: a red run.py's records show on trunk is known with or without an open FIX
    def known(self, classes, red, fixes=()):
        with mock.patch.object(train, "_base_shape_cached", return_value=[]), \
                mock.patch.object(train, "_fix_classes", return_value=set(fixes)), \
                mock.patch.object(train, "_flaky_classes", return_value={}), \
                mock.patch.object(train, "_known_red", return_value=red) as known_red, \
                mock.patch.object(train, "_trunk_red_capture") as cap:
            got = train._known_shape(object(), "main", "base", classes, (), merged_tests=False)
        return got, known_red, cap

    def test_a_trunk_red_with_no_fix_is_known_and_gets_one_owner_fix(self):
        got, _known_red, cap = self.known(["test_x.K", "test_y.M"], {"test_x.K": 5.0})
        self.assertEqual(got, {"test_x.K": "trunk red"})
        cap.assert_called_once_with(mock.ANY, "base", ["test_x.K"])

    def test_a_trunk_red_already_owned_by_an_open_fix_files_nothing_new(self):
        got, _known_red, cap = self.known(["test_x.K"], {"test_x.K": 5.0}, fixes=["test_x.K"])
        self.assertEqual(got, {"test_x.K": "trunk red"})
        cap.assert_not_called()

    def test_an_unavailable_runner_or_record_excuses_nothing_and_files_nothing(self):
        got, _known_red, cap = self.known(["test_x.K"], None, fixes=["test_x.K"])
        self.assertEqual(got, {})
        cap.assert_not_called()

    def test_a_class_not_red_on_trunk_is_not_known(self):
        got, _known_red, cap = self.known(["test_x.K"], {})
        self.assertEqual(got, {})
        cap.assert_not_called()


class LiveShapeBases(unittest.TestCase):  # T-7771: the base runs kept per sha, so two lands on different bases don't evict each other
    @staticmethod
    def entry(sha, red=("test_x.K",)):
        return {"sha": sha, "red": list(red), "at": "2026-12-21T00:00:00Z", "tests": [f"{red[0]}.test_failure"]}

    def test_each_base_keeps_its_own_entry_and_the_newest_four_stay(self):
        meta = {}
        for sha in ("a", "b", "c", "d", "e"):
            meta[train.LIVE_SHAPE_BASE] = train._shape_store(meta, self.entry(sha))
        self.assertEqual(list(meta[train.LIVE_SHAPE_BASE]), ["b", "c", "d", "e"], "the newest last, four at most")
        meta[train.LIVE_SHAPE_BASE] = train._shape_store(meta, self.entry("c", ("test_y.M",)))
        self.assertEqual(list(meta[train.LIVE_SHAPE_BASE]), ["b", "d", "e", "c"], "a re-run base moves to the newest end")

    def test_a_base_looks_up_its_own_entry_and_the_old_one_entry_shape_still_reads(self):
        kept = train._shape_store({}, self.entry("a"))
        kept = train._shape_store({train.LIVE_SHAPE_BASE: kept}, self.entry("b", ("test_y.M",)))
        meta = {train.LIVE_SHAPE_BASE: kept}
        with mock.patch.object(train.c, "read_meta", return_value=meta):
            self.assertEqual(train._base_shape_cached(object(), "a"), ["test_x.K"])
            self.assertEqual(train._base_shape_cached(object(), "b"), ["test_y.M"])
            self.assertIsNone(train._base_shape_cached(object(), "z"))
            got = train.base_red_known(object(), "z")
            self.assertEqual((got["sha"], got["current"]), ("b", False), "no entry for the base: the newest one, not current")
        old = {train.LIVE_SHAPE_BASE: self.entry("a")}
        with mock.patch.object(train.c, "read_meta", return_value=old):
            self.assertEqual(train._base_shape_cached(object(), "a"), ["test_x.K"])
            self.assertIsNone(train._base_shape_cached(object(), "b"))


class ShipLastSeenInLine(unittest.TestCase):  # T-4300: an in-line ship's end is printed by its land, so the record is already seen
    def end(self, seen=None):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        p = types.SimpleNamespace(dir=d)
        kw = {} if seen is None else {"seen": seen}
        with mock.patch.object(train.c, "log_event"), mock.patch.object(train.c, "repeat_check"):
            train._ship_end(p, "T-1", "h" * 40, 0, "shipped\n", 0.0, 1.0, **kw)
        with open(os.path.join(d, "ship-last.json")) as f:
            return json.load(f)

    def test_the_in_line_ship_end_is_written_as_seen_and_a_detached_one_as_unseen(self):
        self.assertTrue(self.end(seen=True)["seen"])
        self.assertFalse(self.end()["seen"], "the default stays unseen: a detached ship's end is still to be printed")


class ShapeCullKnownRed(unittest.TestCase):
    """T-10409: the shape cull and the gate's blame never park a lane for a class already red on trunk (the base cache, an
    open trunk-red FIX that run.py's records confirm), a flake on record, or a new test a lane merged a moment ago added: the
    train read none of them, so 365 train reds across 263 lanes parked lanes for what none of them broke (a merged lane's new
    test alone parked 8 for 22.5 h). A lane's own tests are never excused, and an unknown own set excuses nothing."""

    def source(self, cached=(), fixes=(), merged=(), flaky=None, confirmed=None):
        """Every source of _known_shape stubbed; `confirmed` the classes run.py's records show red (default: the fixes')."""
        sure = {k: 5 for k in (fixes if confirmed is None else confirmed)}
        return [mock.patch.object(train, "_base_shape_cached", return_value=list(cached)),
                mock.patch.object(train, "_base_shape_tests", return_value=[]),
                mock.patch.object(train, "_fix_classes", return_value=set(fixes)),
                mock.patch.object(train, "_known_red", return_value=sure),
                mock.patch.object(train, "_just_merged_tests", return_value=set(merged)),
                mock.patch.object(train, "_flaky_classes", return_value=set(flaky or ()))]

    def known(self, classes, own=(), **src):
        with contextlib.ExitStack() as st:
            for m in self.source(**src):
                st.enter_context(m)
            return train._known_shape(object(), "main", "base", classes, own)

    def test_a_historical_label_cannot_clear_the_live_batch_or_its_subsets(self):
        for source in (dict(merged=["test_c"]), dict(flaky=["test_c.C"])):
            with self.subTest(source=source):
                k = "test_c.C"
                known = lambda ks: self.known(ks, **source)
                for ids in [(), (k + ".test_one#new",), (k + ".(more)",)]:
                    v = train.ShapeVerdict("red", k, ids=ids)
                    self.assertEqual(train._drop_known(v, known), v)
                self.assertEqual(set(train._shape_cull(["a", "b"], lambda sel, fresh=False: v,
                                                       known=known)), {"a", "b"})

    def test_each_source_names_its_classes_and_what_no_source_knows_stays_the_batchs(self):
        got = self.known(["test_a.A", "test_b.B", "test_c.C", "test_d.D", "test_e.E"], cached=["test_a.A"], fixes=["test_b.B"],
                         merged=["test_c"], flaky=["test_d.D"])
        self.assertEqual(sorted(got), ["test_a.A", "test_b.B", "test_c.C", "test_d.D"])
        self.assertEqual(len(set(got.values())), 4, "each says which source knew it")

    def test_a_fix_class_run_py_does_not_show_red_now_is_stale_and_excuses_nothing(self):
        self.assertEqual(self.known(["test_b.B"], fixes=["test_b.B"], confirmed=[]), {})

    def test_an_unreadable_red_record_excuses_no_class_named_by_a_fix(self):
        # T-10848: a missing runner, timeout or invalid record returns None.
        # Metadata alone cannot stand in for current test evidence.
        with contextlib.ExitStack() as st:
            for patch in self.source(cached=["test_base.Red"], fixes=["test_fix.Red", "test_own.Red"]):
                st.enter_context(patch)
            probe = st.enter_context(mock.patch.object(train, "_known_red", return_value=None))
            got = train._known_shape(object(), "main", "base", ["test_base.Red", "test_fix.Red", "test_own.Red"],
                                     own=["test_own"])
        probe.assert_called_once_with("main", ["test_fix.Red"])  # T-10842: asked about the classes no source knew yet
        self.assertEqual(got, {"test_base.Red": "red on the base"})

    def test_a_lanes_own_class_is_never_known_and_an_unknown_own_set_knows_nothing(self):
        src = dict(cached=["test_a.A"], fixes=["test_b.B"], merged=["test_c"], flaky=["test_d.D"])
        names = ["test_a.A", "test_b.B", "test_c.C", "test_d.D"]
        self.assertEqual(self.known(names, own=["test_a", "test_c"], **src).keys(), {"test_b.B", "test_d.D"})
        self.assertEqual(self.known(names, own=None, **src), {})

    def test_the_gates_blame_skips_the_just_merged_source_but_keeps_the_rest(self):
        names = ["test_a.A", "test_c.C", "test_d.D"]
        with contextlib.ExitStack() as st:
            for m in self.source(cached=["test_a.A"], merged=["test_c"], flaky=["test_d.D"]):
                st.enter_context(m)
            got = train._known_shape(object(), "main", "base", names, (), merged_tests=False)
        self.assertEqual(sorted(got), ["test_a.A", "test_d.D"], "a git log cannot tell a merged lane's test from this lane's own")

    def test_the_cull_parks_no_lane_for_a_known_class_and_still_parks_one_for_its_own(self):
        shape = CullAllRed.shape({"b": "test_y.M"})
        asked = []
        got = train._shape_cull(["a", "b", "c"], shape, known=lambda ks: {k: "trunk red" for k in ks if k == "test_x.K"},
                                base_rerun=lambda k: asked.append(k) or train.ShapeVerdict("green", "", 1.0))
        self.assertEqual((list(got), got["b"][1]), (["b"], "test_y.M"))
        self.assertNotIn("test_x.K", asked, "a known class needs no base rerun")
        none = train._shape_cull(["a", "b", "c"], CullAllRed.shape(), known=lambda ks: {k: "base red" for k in ks})
        self.assertEqual(none, {})

    def test_a_class_one_lane_owns_is_still_known_for_the_lanes_judged_without_it(self):
        """T-10842: T-6309 changed test_hooks.py, and the batch-wide own set kept test_hooks.FmSwitchPrompt (red on trunk)
        on T-6201 and T-10406 too: the 14:12 train of 2026-12-05 parked all three after 85 min. Judged per tree, the lane
        that owns the class is parked for it alone, alone or in a subset."""
        asked = []

        def known_sel(sel, ks):
            asked.append(sorted(sel))
            return {k: "trunk red" for k in ks if k == "test_x.K" and "a" not in sel}  # lane a owns test_x
        got = train._shape_cull(["a", "b", "c"], CullAllRed.shape(), known_sel=known_sel,
                                alone=lambda i: train.ShapeVerdict("red", "test_x.K", 1.0))
        self.assertEqual(list(got), ["a"])
        self.assertIn(["b"], asked, "each lane alone is judged with its own tests, not the batch's")
        self.assertIn(["b", "c"], asked, "the subset left is judged with its lanes' own tests")

    def test_a_base_red_class_one_parked_lane_owns_stays_its_own_and_frees_the_others(self):
        """T-10842: the base rerun skipped every class some lane of the batch owned, so a red the base carries parked lanes
        that never touched its module. Now it is held back only for the lane that owns it."""
        owns = {"a": ["test_x"]}
        for base, want in (("red", ["a"]), ("green", ["a", "b", "c"])):  # green on the base: no flake call while a lane owns it
            asked = []
            got = train._shape_cull(["a", "b", "c"], CullAllRed.shape(), own=["test_x"],
                                    base_rerun=lambda k: asked.append(k) or train.ShapeVerdict(
                                        base, k if base == "red" else "", 1.0, ids=(f"{k}.test_old",) if base == "red" else ()),
                                    own_sel=lambda sel: [m for i in sel for m in owns.get(i, [])],
                                    alone=lambda i: train.ShapeVerdict("red", "test_x.K", 1.0, ids=("test_x.K.test_old",)))
            self.assertEqual(sorted(got), want, base)
            self.assertEqual(asked, ["test_x.K"], "the base reruns the class the free lanes name")
        self.assertEqual(sorted(train._shape_cull(["a", "b", "c"], CullAllRed.shape(), known=lambda ks: {})), ["a", "b", "c"])

    def test_the_cull_spends_no_fresh_second_searching_for_a_known_class(self):
        runs = []

        def shape(sel, fresh=False):
            runs.append(sel)
            return train.ShapeVerdict("red", "test_x.K", 1.0)
        self.assertEqual(train._shape_cull(["a", "b", "c", "d"], shape, known=lambda ks: {k: "flaky" for k in ks}), {})
        self.assertEqual(len(runs), 1, "the batch's one run is green once the known class is out of it: no bisect")

    def test_a_cut_verdict_is_never_read_as_known_green(self):
        with self.assertRaises(c.PolicyError):
            train._shape_cull(["a", "b"], lambda sel, fresh=False: train.ShapeVerdict("cut", "no verdict", 1.0),
                              known=lambda ks: {k: "base red" for k in ks})

    def test_the_live_gate_drops_known_classes_from_its_red_and_is_green_when_they_were_all_of_it(self):
        def live(known, merged="test_x.K, test_y.M"):
            with mock.patch.object(train, "_shape_tree", return_value=True), \
                    mock.patch.object(train, "_shape_run", return_value=("red", merged)), \
                    mock.patch.object(train, "_base_shape_red", return_value=[]):
                return train._live_shape_known("wt", object(), "main", "base", own=[], known=known)
        got = live(lambda ks: {"test_x.K": "flaky"})
        self.assertEqual((got.verdict, got.names), ("red", "test_y.M"))
        self.assertEqual(live(lambda ks: {k: "flaky" for k in ks}).verdict, "green")
        self.assertEqual(live(None).names, "test_x.K, test_y.M", "no known source given: as before")

    def test_just_merged_tests_are_the_test_files_added_inside_the_window_only(self):
        with tempfile.TemporaryDirectory() as d:
            def git(*a, when=None):
                env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                           GIT_COMMITTER_EMAIL="t@t", **({"GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when} if when else {}))
                subprocess.run(["git", *a], cwd=d, env=env, check=True, capture_output=True)

            def add(rel, text="x\n", when=None):
                os.makedirs(os.path.dirname(os.path.join(d, rel)) or d, exist_ok=True)
                with open(os.path.join(d, rel), "w") as f:
                    f.write(text)
                git("add", rel)
                git("commit", "-qm", rel, when=when)
            git("init", "-q", "-b", "main")
            add("plugin/tests/test_old.py", when="2020-01-01T00:00:00Z")
            add("plugin/tests/test_old2.py", when="2020-01-01T00:00:00Z")
            git("checkout", "-q", "-b", "lane")
            add("plugin/tests/test_new.py")
            add("plugin/tests/test_old2.py", "changed\n")  # an edit is no new test
            add("plugin/lib/mod.py")
            git("checkout", "-q", "main")
            git("merge", "-q", "--no-ff", "-m", "merge lane", "lane")
            add("plugin/tests/test_plain.py")  # a plain commit on trunk is no lane's merge: its new test is not just merged
            sha =subprocess.run(["git", "rev-parse", "HEAD"], cwd=d, capture_output=True, text=True).stdout.strip()
            self.assertEqual(train._just_merged_tests(d, sha), {"test_new"})
            with self.assertRaises(c.PolicyError):  # T-14145: a list git cannot read refuses; it is never read as none
                train._just_merged_tests(d, "no-such-ref")

    def test_fix_classes_are_the_classes_of_the_open_trunk_red_briefs_only(self):
        def brief(tid, red, status):
            return types.SimpleNamespace(id=tid, status=status, meta={"trunk_red": red} if red is not None else {})
        briefs = [brief("T-1", ["test_a.A", "test_b.B"], "planned"), brief("T-2", ["test_z.Z"], "done"),
                  brief("T-3", None, "planned"), brief("T-4", "not a list", "planned")]
        with mock.patch.object(train.c, "load_briefs", return_value=briefs):
            self.assertEqual(train._fix_classes(object()), {"test_a.A", "test_b.B"})

    def test_a_flake_on_record_is_known_only_with_enough_recent_fails(self):
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        flaky = {"test_a.A": {"fails": 3, "passes": 1, "last": now}, "test_b.B": {"fails": 1, "passes": 0, "last": now},
                 "test_c.C": {"fails": 5, "passes": 2, "last": "2001-01-01T00:00:00Z"}}
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "flakes.json"), "w") as f:
                json.dump({"flaky": flaky}, f)
            self.assertEqual(train._flaky_classes(types.SimpleNamespace(dir=d)), {"test_a.A"})
            self.assertEqual(train._flaky_classes(types.SimpleNamespace(dir=os.path.join(d, "none"))), set())


class ShapeEvidence(unittest.TestCase):
    def test_an_incomplete_batch_never_blames_the_lanes_or_reads_the_base(self):
        from sampo import core, train
        read = mock.Mock()
        with self.assertRaisesRegex(core.PolicyError, "nothing landed.*no verdict"):
            train.require_shape_evidence(train.ShapeVerdict("cut"), "base", read)
        read.assert_not_called()

    def test_a_red_tree_needs_a_base_verdict_only_for_its_repository_failures(self):
        from sampo import core, train
        read = mock.Mock(return_value=None)
        train.require_shape_evidence(train.ShapeVerdict("red", "extra"), "base", read)
        read.assert_not_called()
        red = train.ShapeVerdict("red", "matching", repo_reds="matching")
        with self.assertRaisesRegex(core.PolicyError, "base abcdef123 has no verdict"):
            train.require_shape_evidence(red, "abcdef123456", read)
        read.assert_called_once_with()
        train.require_shape_evidence(red, "abcdef123456", lambda: [])


class ShapeSteps(unittest.TestCase):
    """T-11013: each step of the train's shape phase (batch, extras, cull, bisect, alone, base) logs one lane_train_step
    event with its own seconds, the lanes it judged and the slot wait of its runs (their records' waited_wall_s). A step
    counts only the time its nested steps do not, and a run's wait goes to the innermost step, so nothing is counted twice."""

    def events(self, log):
        return [call.kwargs["data"] for call in log.call_args_list if call.args[1] == "lane_train_step"]

    def test_a_step_logs_its_own_seconds_and_the_wait_of_its_runs_in_the_innermost_step_only(self):
        with mock.patch.object(train.c, "log_event") as log, train._step_sink(types.SimpleNamespace(dir="/x")):
            with train._shape_step("cull", 3):
                time.sleep(0.05)
                with train._shape_step("bisect", 1):
                    time.sleep(0.2)
                    train._step_waited(1.5)
        got = {d["step"]: d for d in self.events(log)}
        self.assertEqual(set(got), {"cull", "bisect"})
        self.assertEqual((got["bisect"]["lanes"], got["bisect"]["waited_s"]), (1, 1.5))
        self.assertEqual(got["cull"]["waited_s"], 0)
        self.assertGreaterEqual(got["bisect"]["seconds"], 0.2)
        self.assertLess(got["cull"]["seconds"], 0.2, "the cull leaves out the bisect's seconds")

    def test_a_batch_or_extras_inside_an_open_cull_step_is_the_cull_s_time_and_wait(self):
        with mock.patch.object(train.c, "log_event") as log, train._step_sink(types.SimpleNamespace(dir="/x")):
            with train._shape_step("cull", 3):
                with train._shape_step("batch", 3):
                    train._step_waited(2.0)
        self.assertEqual([(d["step"], d["waited_s"]) for d in self.events(log)], [("cull", 2.0)])

    def test_a_step_with_no_project_to_log_to_logs_nothing(self):
        with mock.patch.object(train.c, "log_event") as log:
            with train._shape_step("base", 0), train._step_sink(None):
                pass
        log.assert_not_called()

    def test_the_cull_and_bisect_steps_log_one_event_per_run(self):
        def shape(sel, fresh=False):
            return train.ShapeVerdict("red", "test_x.X", 1.0) if "b" in sel else train.ShapeVerdict("green", "", 1.0)
        with mock.patch.object(train.c, "log_event") as log, train._step_sink(types.SimpleNamespace(dir="/x")):
            parked = train._shape_cull(["a", "b", "c"], shape)
        self.assertEqual(list(parked), ["b"])
        self.assertEqual([(d["step"], d["lanes"]) for d in self.events(log)],
                         [("cull", 3), ("bisect", 1), ("bisect", 2), ("bisect", 1), ("cull", 2)])

    def test_a_run_s_slot_wait_is_read_from_its_record_even_when_it_is_green(self):
        with mock.patch.object(train.c, "run_command", return_value=(0, "")), \
                mock.patch.object(train.c, "run_record", return_value={"waited_wall_s": 4.0}) as rec, \
                mock.patch.object(train.c, "new_run_id", return_value="rid"), \
                mock.patch.object(train.c, "repo_shape_cmd", return_value="python3 plugin/tests/run.py test_x"), \
                mock.patch.object(train.c, "log_event") as log, train._step_sink(types.SimpleNamespace(dir="/x")):
            with train._shape_step("base", 0):
                self.assertEqual(train._shape_run("wt", 10, "test_x.X", priority=True)[0], "green")
        rec.assert_called_once()
        self.assertEqual(self.events(log)[0]["waited_s"], 4.0)

    def test_the_batch_and_the_extras_log_the_lanes_they_judged(self):
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green", "", 1.0)), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_x"]), \
                mock.patch.object(train, "_extra_recent", return_value=[]), \
                mock.patch.object(train, "_extra_order", side_effect=lambda p, extra: extra), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train, "_extra_run", return_value=([], [], 1.0)), \
                mock.patch.object(train.c, "log_event") as log:
            train._live_shape("wt", types.SimpleNamespace(dir="/x"), "main", "base", files=["plugin/lib/x.py"], own=(), lanes=3)
        self.assertEqual([(d["step"], d["lanes"]) for d in self.events(log)], [("batch", 3), ("extras", 3)])

    def test_the_base_rerun_logs_a_base_step(self):
        with mock.patch.object(train, "_git", return_value=types.SimpleNamespace(returncode=0)), \
                mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_shape_run", return_value=("green", "")), \
                mock.patch.object(train.c, "scratch_tree", return_value="/scratch/base"), \
                mock.patch.object(train.c, "scratch_release"), \
                mock.patch.object(train.shutil, "rmtree"), \
                mock.patch.object(train.c, "log_event") as log:
            got = train._base_shape_rerun(types.SimpleNamespace(dir="/x"), "main", "base", "test_x.X")
        self.assertEqual(got.verdict, "green")
        self.assertEqual([(d["step"], d["lanes"]) for d in self.events(log)], [("base", 0)])


class ShapeExtraRed(unittest.TestCase):
    """T-7756: a red only the live gate's extra modules gave (T-7666) needs no repo-shape verdict of the base: every land
    from 12:58 on 2026-11-28 stopped with "the repo-shape run of the base ... has no verdict" for a red extra, because the
    split's guard read a cached base verdict only a repo-shape red writes."""

    def verdict(self, merged, classes=None, base=()):
        with mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_shape_run", return_value=("red", merged)), \
                mock.patch.object(train, "_base_shape_red", return_value=list(base)) as asked, \
                mock.patch.object(train, "_trunk_red_capture"):
            return train._repo_shape_verdict("wt", object(), "main", "base", classes=classes), asked

    def test_a_narrowed_run_red_only_on_extra_modules_asks_no_base_run(self):
        got, asked = self.verdict("test_suite_hygiene.SuiteHygiene", classes="test_suite_hygiene.SuiteHygiene")
        asked.assert_not_called()
        self.assertEqual((got.verdict, got.names, got.repo_reds), ("red", "test_suite_hygiene.SuiteHygiene", ""))

    def test_a_narrowed_run_red_on_a_repo_shape_class_asks_the_base_and_names_only_that_class(self):
        merged = "test_docs.PluginFiles, test_suite_hygiene.SuiteHygiene"
        got, asked = self.verdict(merged, classes=merged)
        asked.assert_called_once()
        self.assertEqual(got.repo_reds, "test_docs.PluginFiles")

    def test_a_whole_run_red_names_all_its_reds_as_repo_shape_and_a_green_none(self):
        got, asked = self.verdict("test_left_out.LeftOut")
        asked.assert_called_once()
        self.assertEqual(got.repo_reds, "test_left_out.LeftOut")
        with mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_shape_run", return_value=("green", "")):
            self.assertEqual(train._repo_shape_verdict("wt").repo_reds, "")

    def test_live_shape_an_extra_only_red_carries_no_repo_shape_reds_and_a_mixed_red_its_repo_shape_ones(self):
        def live(rep):
            with mock.patch.object(train, "_repo_shape_verdict", return_value=rep), \
                    mock.patch.object(train, "_live_extra_names", return_value=["test_suite_hygiene"]), \
                    mock.patch.object(train.os.path, "isfile", return_value=True), \
                    mock.patch.object(train, "_extra_run", return_value=(["test_suite_hygiene.SuiteHygiene"], [], 1.0)), \
                    mock.patch.object(train, "_base_extra_red", return_value=([], [])), \
                    mock.patch.object(train, "_live_unrun"), mock.patch.object(train, "_trunk_red_capture"):
                return train._live_shape("wt", object(), "main", "base", files=["plugin/lib/sampo/x.py"], own=[])
        got = live(train.ShapeVerdict("green", "", 1.0))
        self.assertEqual((got.verdict, got.names, got.repo_reds), ("red", "test_suite_hygiene.SuiteHygiene", ""))
        got = live(train.ShapeVerdict("red", "test_docs.PluginFiles", 1.0, "test_docs.PluginFiles"))
        self.assertEqual((got.names, got.repo_reds), ("test_docs.PluginFiles, test_suite_hygiene.SuiteHygiene",
                                                     "test_docs.PluginFiles"))

    def test_the_maps_test_paths_become_run_py_modules_and_a_test_run_py_cannot_run_is_no_extra(self):
        # the map names tests by path: read as modules, every affected module was "no such module" and never ran
        linked = ["plugin/tests/test_bx.py", "plugin/tests/test_docs.py", "web/tests/test_ui.py",
                  "plugin/tests/helpers.py", "plugin/tests/test_notes.md"]
        with mock.patch("sampo.map.load", return_value={"tests": {}}), mock.patch("sampo.map.tests_for", return_value=linked):
            got = train._live_extra_names(object(), ["plugin/lib/sampo/x.py"])
        self.assertEqual(got, [*(m for m in train.live_scan_modules() if m not in c.repo_shape_modules()), "test_bx"])


class BaseVerdictPerSha(ForemanTestCase):
    """T-10408: a trunk-red class is judged once per base sha (the verdict is kept in meta and read across trains), the
    base's judgment of the likeliest reds runs beside the extras (not after them), a base run the wall cut defers to the
    verdict already kept instead of failing closed, extras run in risk order (recent reds, then the modules the touched
    files link, then the whole-tree scans), and a train that landed no lane is recorded (83 of them ran unrecorded)."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.base_calls, self.extra_calls, self.unrun = [], [], []

    def live(self, extras, merged_red, base=None, base_sha="b1", own=(), during=None):
        """_live_shape on a merged tree whose extras `extras` ran red on `merged_red`; `base(modules) -> (red, unrun)` is
        the base's run (default: green)."""
        def base_run(main, sha, modules, wall, sigs=None):
            self.base_calls.append(list(modules))
            red, unrun = (base or (lambda m: ([], [])))(modules)
            if sigs is not None:  # the same failure text on both sides: the base's red is forgiven
                sigs.update({n: ("same",) for n in red})
            return red, unrun

        def extra_run(wt, names, wall, sigs=None, tests=None):
            self.extra_calls.append(list(names))
            if during:
                during()
            if sigs is not None:
                sigs.update({n: ("same",) for n in merged_red})
            return list(merged_red), [], 1.0
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green", "", 1.0)), \
                mock.patch.object(train, "_live_extra_names", return_value=list(extras)), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train, "_extra_run", side_effect=extra_run), \
                mock.patch.object(train, "_base_extra_red", side_effect=base_run), \
                mock.patch.object(train, "_live_unrun", side_effect=lambda p, names, secs, why: self.unrun.append((names, why))), \
                mock.patch.object(train, "_trunk_red_capture"):
            return train._live_shape("wt", self.p, "main", base_sha, files=["plugin/lib/sampo/x.py"], own=own)

    def test_a_class_red_on_the_base_is_judged_once_per_base_sha_and_parks_no_lane(self):
        base = lambda m: (["test_a.K"], [])  # noqa: E731
        got = self.live(["test_a", "test_b"], ["test_a.K"], base)
        self.assertEqual((got.verdict, self.base_calls), ("green", [["test_a"]]), "the base's red is forgiven, no lane to blame")
        got = self.live(["test_a", "test_b"], ["test_a.K"], base)  # the next train, the same base: no second judgment
        self.assertEqual((got.verdict, self.base_calls), ("green", [["test_a"]]))
        got = self.live(["test_a", "test_b"], ["test_a.K"], base, base_sha="b2")  # a moved base is judged anew
        self.assertEqual((got.verdict, len(self.base_calls)), ("green", 2))

    def test_the_forgiven_red_holds_for_every_lane_of_the_batch_but_not_a_lane_that_owns_the_module(self):
        base = lambda m: (["test_a.K"], [])  # noqa: E731
        # two lanes ride the base; each lane's own modules (here test_x, test_y) are other modules than the base's red
        got = self.live(["test_a", "test_x", "test_y"], ["test_a.K"], base, own=["test_x", "test_y"])
        self.assertEqual((got.verdict, self.base_calls), ("green", [["test_a"]]), "no lane of the batch is parked")
        # the same red in a module one of the lanes owns is that lane's: never forgiven
        got = self.live(["test_a", "test_x"], ["test_a.K"], base, base_sha="b3", own=["test_a", "test_x"])
        self.assertEqual((got.verdict, got.names), ("red", "test_a.K"))

    def test_a_base_green_module_is_kept_too_and_a_class_the_merge_added_stays_red(self):
        got = self.live(["test_a"], ["test_a.K"])
        self.assertEqual((got.verdict, got.names), ("red", "test_a.K"))
        got = self.live(["test_a"], ["test_a.K"])
        self.assertEqual((got.verdict, len(self.base_calls)), ("red", 1), "green on the base is a verdict kept as well")

    def test_a_cached_failure_lacking_proof_is_rerun_once_without_retesting_the_green_module(self):
        train._extra_base_keep(self.p, "b1", {"test_a": ["test_a.K"], "test_b": []})
        c.update_meta(self.p, live_extra_base_sigs={"b1": {"test_a.K": ["legacy message only"]}})
        for _ in range(2):
            sigs = {}
            def check(main, base, modules, wall, sigs):
                self.base_calls.append(modules)
                sigs["test_a.K"] = ("fresh",)
                return ["test_a.K"], []
            with mock.patch.object(train, "_base_extra_red", side_effect=check):
                got = train._base_extra_judged(self.p, "main", "b1", ["test_a", "test_b"], 10, sigs=sigs)
            self.assertEqual(got, (["test_a.K"], []))
            self.assertEqual(sigs, {"test_a.K": ("fresh",)})
        self.assertEqual(self.base_calls, [["test_a"]])

    def test_keeping_a_verdict_writes_one_snapshot_and_cannot_reuse_displaced_proof(self):
        with mock.patch.object(c, "write_meta", wraps=c.write_meta) as writes:
            train._extra_base_keep(self.p, "b1", {"test_a": ["test_a.K"]}, sigs={"test_a.K": ("old",)})
        self.assertEqual(writes.call_count, 1)
        train._extra_base_keep(self.p, "b1", {"test_a": []})
        train._extra_base_keep(self.p, "b1", {"test_a": ["test_a.K"]})
        self.assertNotIn("test_a.K", train._extra_base_sigs(self.p, "b1"))
        got = self.live(["test_a"], ["test_a.K"])
        self.assertEqual((got.verdict, self.base_calls), ("red", [["test_a"]]))

    def test_a_timed_out_base_run_defers_to_the_cached_verdict_instead_of_failing_closed(self):
        # T-9056: a kept red forgives only the failure text it was judged with, so the kept verdict carries its text
        train._extra_base_keep(self.p, "b1", {"test_a": ["test_a.K"]}, sigs={"test_a.K": ("same",)})
        cut = lambda m: ([], list(m))  # noqa: E731
        got = self.live(["test_a"], ["test_a.K"], cut)
        self.assertEqual((got.verdict, self.base_calls, self.unrun), ("green", [], []), "the kept verdict answers, no run")
        # a module the kept verdicts lack is asked; its cut run names the merged red unrun (time, not the lane's), and a
        # red in a module the lane owns still fails closed (T-12137)
        got = self.live(["test_a", "test_b"], ["test_a.K", "test_b.M"], cut)
        self.assertEqual((got.verdict, self.base_calls), ("green", [["test_b"]]))
        self.assertIn("no time left", self.unrun[-1][1])
        got = self.live(["test_a", "test_b"], ["test_a.K", "test_b.M"], cut, base_sha="b9", own=["test_b"])
        self.assertEqual((got.verdict, got.names), ("red", "test_b.M"))
        # the cut run kept nothing for test_b, and a later train on the same base judges it
        got = self.live(["test_a", "test_b"], ["test_a.K", "test_b.M"], lambda m: (["test_b.M"], []))
        self.assertEqual((got.verdict, self.base_calls[-1]), ("green", ["test_b"]))

    def test_a_cut_run_keeps_the_modules_it_judged_and_drops_a_partly_run_red_one(self):
        with mock.patch.object(train, "_base_extra_red", return_value=(["test_a.K"], ["test_c"])):
            red, unrun = train._base_extra_judged(self.p, "main", "b1", ["test_a", "test_b", "test_c"], 60)
        self.assertEqual((red, unrun), (["test_a.K"], ["test_c"]))
        self.assertEqual(train._extra_base_cached(self.p, "b1"), {"test_b": []},
                         "test_a's run was cut (its red may be partial): kept for nothing; test_c never ran")

    def test_a_lane_own_module_is_never_forgiven_by_a_kept_verdict(self):
        train._extra_base_keep(self.p, "b1", {"test_a": ["test_a.K"]})
        got = self.live(["test_a"], ["test_a.K"], own=["test_a"])
        self.assertEqual((got.verdict, got.names), ("red", "test_a.K"))

    def test_the_base_judgment_of_a_recent_red_runs_beside_the_extras_not_after_them(self):
        train._extra_note_red(self.p, ["test_a"])
        started, beside = threading.Event(), []

        def during():  # the extras are running: the base's judgment must already have begun
            beside.append(started.wait(10))

        def base(modules):
            started.set()
            return (["test_a.K"], [])
        got = self.live(["test_a", "test_b"], ["test_a.K"], base, during=during)
        self.assertEqual(beside, [True], "the base run started while the extras ran")
        self.assertEqual((got.verdict, self.base_calls), ("green", [["test_a"]]), "judged once: no second, sequential run")

    def test_green_modules_stop_speculative_base_runs_but_a_new_failure_still_gets_judged(self):
        train._extra_note_red(self.p, ["test_old", "test_missing", "test_hot"])
        self.live(["test_old", "test_hot"], ["test_hot.K"])
        self.assertEqual(train._extra_recent(self.p), ["test_hot", "test_missing"])
        self.live(["test_old", "test_hot"], [], base_sha="b2")
        self.assertEqual(self.base_calls, [["test_old", "test_hot"], ["test_hot"]])
        self.assertEqual(self.extra_calls[-1], ["test_hot", "test_old"])
        got = self.live(["test_old"], ["test_old.New"], base_sha="b3")
        self.assertEqual((got.verdict, self.base_calls[-1]), ("red", ["test_old"]))

    def test_an_unfinished_run_cannot_retire_a_recent_red(self):
        train._extra_note_red(self.p, ["test_old"])
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green", "", 1.0)), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_old"]), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train, "_extra_run", return_value=([], ["test_old"], 1.0)), \
                mock.patch.object(train, "_base_extra_red", return_value=([], [])), \
                mock.patch.object(train, "_live_unrun"):
            train._live_shape("wt", self.p, "main", "b1", files=["plugin/lib/sampo/x.py"])
        self.assertEqual(train._extra_recent(self.p), ["test_old"])

    def test_a_red_no_recent_red_names_is_judged_after_the_extras_as_before(self):
        got = self.live(["test_a", "test_b"], ["test_b.M"], lambda m: (["test_b.M"], []))
        self.assertEqual((got.verdict, self.base_calls), ("green", [["test_b"]]))

    def test_extras_run_recent_reds_first_then_the_touched_files_modules_then_the_scans(self):
        scans = list(train.LIVE_SCANS[:2])
        train._extra_note_red(self.p, ["test_old"])
        train._extra_note_red(self.p, [scans[1], "test_new"])  # the latest red set leads
        got = train._extra_order(self.p, [*scans, "test_aff", "test_new", "test_old", "test_aff2"])
        self.assertEqual(got, [scans[1], "test_new", "test_old", "test_aff", "test_aff2", scans[0]])
        self.live([*scans, "test_aff"], [])
        self.assertEqual(self.extra_calls, [[scans[1], "test_aff", scans[0]]])

    def test_a_red_extra_is_noted_as_a_recent_red_for_the_next_train(self):
        self.live(["test_a", "test_b"], ["test_b.M"])
        self.assertEqual(train._extra_recent(self.p)[:1], ["test_b"])
        for i in range(train.EXTRA_RECENT_KEEP + 5):
            train._extra_note_red(self.p, [f"test_m{i}"])
        self.assertEqual(len(train._extra_recent(self.p)), train.EXTRA_RECENT_KEEP, "the list is bounded")

    def test_the_cache_retires_the_oldest_sha_even_when_it_sorts_last(self):
        for base in ("ff", "bb", "aa", "cc"):
            train._extra_base_keep(self.p, base, {"test_a": ["test_a.K"]}, sigs={"test_a.K": (base,)})
        self.assertEqual(train._extra_base_cached(self.p, "ff"), {})
        self.assertEqual(train._extra_base_sigs(self.p, "ff"), {})
        self.assertEqual(train._extra_base_sigs(self.p, "aa"), {"test_a.K": ("aa",)})
        train._extra_base_keep(self.p, "bb", {"test_b": []})
        train._extra_base_keep(self.p, "dd", {"test_a": []})
        self.assertEqual(train._extra_base_sigs(self.p, "aa"), {})
        self.assertEqual(train._extra_base_cached(self.p, "bb"), {"test_a": ["test_a.K"], "test_b": []})

    def test_the_kept_verdicts_cover_a_few_bases_and_a_broken_meta_asks_again(self):
        for i in range(train.EXTRA_BASE_KEEP + 2):
            train._extra_base_keep(self.p, f"s{i}", {"test_a": []})
        self.assertIsNone(train._extra_base_cached(self.p, "s0") or None)
        self.assertEqual(train._extra_base_cached(self.p, f"s{train.EXTRA_BASE_KEEP + 1}"), {"test_a": []})
        c.update_meta(self.p, **{train.LIVE_EXTRA_BASE: "junk"})
        self.assertEqual(train._extra_base_cached(self.p, "s9"), {})
        self.assertEqual(train._extra_recent(object()), [], "no project: nothing recent, no error")

    def test_the_base_run_leaves_out_a_module_the_base_does_not_have(self):
        wt = tempfile.mkdtemp(prefix="base-")
        self.addCleanup(shutil.rmtree, wt, True)  # T-12837: the fixture's folder goes with the test
        os.makedirs(os.path.join(wt, "plugin", "tests"))
        with open(os.path.join(wt, "plugin", "tests", "test_have.py"), "w") as f:
            f.write("")
        ran = []
        with mock.patch.object(c, "scratch_tree", return_value=wt), mock.patch.object(c, "scratch_release"), \
                mock.patch.object(train, "_git", return_value=mock.Mock(returncode=0)), \
                mock.patch.object(train, "_shape_tree", return_value=True), \
                mock.patch.object(train, "_extra_run", side_effect=lambda w, names, wall, sigs=None: ran.append(list(names)) or ([], [], 0.0)):
            got = train._base_extra_red("main", "b1", ["test_have", "test_new"], 60)
        self.assertEqual((got, ran), (([], []), [["test_have"]]), "test_new is not on the base: green there, never run")

    def test_a_train_that_landed_no_lane_is_recorded_and_never_sets_the_typical_time(self):
        got = {"merged": [], "left_out": ["T-1", "T-2"], "minutes": {"gate": 1.5}}
        row = train._train_times(self.p, "L-0", 1, got, {}, 900.0)
        self.assertEqual(row["lanes"], [])
        ev = c.ledger_tail(self.p, 50, ["land_train"])[-1]["data"]
        self.assertEqual((ev["land"], ev["lanes"], ev["left_out"], ev["seconds"], ev["gate_s"]), ("L-0", [], ["T-1", "T-2"], 900.0, 90.0))
        for i in range(3):
            train._train_times(self.p, "L-1", i, {"merged": ["T-9"], "left_out": [], "minutes": {}}, {}, 100.0)
        for i in range(10):
            train._train_times(self.p, "L-2", i, {"merged": [], "left_out": ["T-1"], "minutes": {}}, {}, 1.0)
        hold = {"at": time.time() - 5000, "lanes": ["T-9"], "pid": 1}
        with mock.patch.object(train, "train_hold", return_value=hold):
            self.assertEqual(train.overdue_train(self.p)["typical"], 100, "the zero-lane trains' seconds are not the typical")


PIPE_FILE = "plugin/lib/sampo/train.py"
PLAIN_PIPE_FILE = "plugin/lib/sampo/hooksmoke.py"  # T-10627: a pipeline file that is not the train's judging code


class PipelineLanesTrainFirst(ExpressBase):
    """T-5735: a lane whose diff touches the pipeline's own files (train.py, lanes.py ...) is express whatever its type
    and trains ahead of the others with no --first, so a fix to the pipeline is in use within the hour."""

    def setUp(self):
        super().setUp()
        # The close's self docs gate (T-14901, T-0491): a lane that adds a lib module must find it named on trunk's
        # MASTER.md as sampo/X. These lanes add the pipeline's modules, so the map on trunk names them.
        with open(os.path.join(self.repo, "MASTER.md"), "w") as f:
            f.write("# Map\n\n" + "\n".join(f"- sampo/{m}" for m in ("train", "release", "lanes", "hooksmoke"))
                    + "\n\nCommands: " + ", ".join(f"`fm {v}`" for v in ("big", "gate", "release", "run")) + "\n")
        self.git("add", "MASTER.md")
        self.git("commit", "-qm", "the module map")

    def made_with_pipeline(self, n=4, type_=None, pipe_file=PIPE_FILE):
        """n ordinary lanes, then one that writes a pipeline file (valid python: the live land compiles the tree)."""
        ids = [self.lane(i, f"{i}.txt", when="2026-01-01T00:00:00") for i in range(1, n + 1)]
        pid = self.lane(n + 1, pipe_file, text="x = 1\n", when="2026-01-01T00:00:00")
        self.audited(*ids, pid)
        for tid in (*ids, pid):
            self.returned(tid, f"Lane {tid}")
        if type_:
            self.fm("task", "set", pid, f"type={type_}")
        return ids, pid

    def assert_train_done(self, ids, result):
        # Keep the specific refusal in the runner's bounded failure tail even when many later closes succeeded.
        statuses = {tid: self.brief(tid).status for tid in ids}
        self.assertEqual(len(statuses), 21)
        left = {tid: status for tid, status in statuses.items() if status != "done"}
        if left:
            lines = (result.stderr + "\n" + result.stdout).splitlines()
            related = [line for line in lines if any(tid in line for tid in left)]
            self.fail(f"{len(statuses)} lanes, still open {left}\n" + "\n".join(related)[-1400:])

    def test_pipeline_lane_among_20_feature_lanes_trains_first_when_live(self):
        ids, pid = self.made_with_pipeline(20, pipe_file=PLAIN_PIPE_FILE)
        self.fm("lane", "mode", "live")
        r = self.land("--batch", "10")
        # T-5932: it leads the first train (merged first); the ordinary lanes fill that train up to the batch
        self.assertEqual(self.trains(r)[0], ", ".join([pid] + ids[:9]), r.stderr)
        self.assert_train_done((*ids, pid), r)
        self.assertIn(f"{pid} touches the pipeline", r.stderr)

    def test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train(self):
        # T-5932: the live default is uncapped (one train for all): 21 lanes, past TRAIN_BATCH (8)
        ids, pid = self.made_with_pipeline(20, pipe_file=PLAIN_PIPE_FILE)
        self.fm("lane", "mode", "live")
        r = self.land()
        self.assertEqual(self.trains(r), [", ".join([pid] + ids)], r.stderr)
        self.assert_train_done((*ids, pid), r)

    def test_the_land_restarts_on_what_the_shared_code_watch_reports(self):
        # T-5735: the land's own restart (T-3973) asks the same CodeWatch the verify pass and the follow ask
        from sampo import core as c
        ids, pid = self.made_with_pipeline(2)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        p = c.find_project(self.repo)
        with mock.patch.object(train.CodeWatch, "changed", lambda self: True), mock.patch.object(sys, "stderr", io.StringIO()):
            got = train.land(p, self.repo, 1)
        self.assertTrue(got["restart"])
        self.assertEqual(got["trains"], 1, "restarted at the first boundary, the rest left for the new code")

    def test_loaded_code_drift_the_land_s_own_watch_sees_a_merged_train_module_and_restarts_it(self):
        # T-4046: no stub of CodeWatch.changed here: the land's own watch reads a stamp that moved after the land began
        from sampo import core as c
        ids, pid = self.made_with_pipeline(2)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        p = c.find_project(self.repo)
        reads = []

        def stamp():
            reads.append(1)
            return (("plugin/lib/sampo/train.py", 2 if len(reads) > 1 else 1, 100),)
        with mock.patch.object(train, "_code_stamp", stamp), mock.patch.object(sys, "stderr", io.StringIO()):
            got = train.land(p, self.repo, 1)
        self.assertTrue(got["restart"], "a train merged a change to train.py: the land restarts at its boundary")
        self.assertEqual(got["trains"], 1, "restarted at the first boundary, the rest left for the new code")

    def test_the_land_restarts_when_a_real_lane_changes_sampo_modules_with_no_stub(self):  # T-7549: the real CodeWatch and restart
        from sampo import core as c
        ids, pid = self.made_with_pipeline(2)  # the pipeline lane writes plugin/lib/sampo/train.py
        p = c.find_project(self.repo)
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "lib", "sampo"))
        mod = os.path.join(root, "lib", "sampo", "train.py")
        with open(mod, "w", encoding="utf-8") as f:
            f.write("x = 1\n")
        real_init = train.CodeWatch.__init__

        def booted_then_a_merged_change(self_, stamp=None):
            real_init(self_, stamp)  # the stamp the land starts on, read by the real CodeWatch (no stub on changed)
            with open(mod, "w", encoding="utf-8") as f:  # a train merges a change to a Sampo module after that stamp
                f.write("x = 2  # merged by a train\n")
        with mock.patch.object(c, "PLUGIN_ROOT", root), \
                mock.patch.object(train.CodeWatch, "__init__", booted_then_a_merged_change), \
                mock.patch.object(sys, "stderr", io.StringIO()):
            got = train.land(p, self.repo, 1)
        self.assertTrue(got["restart"], "the real CodeWatch saw the module change and the land restarted")
        self.assertEqual(got["trains"], 1, "restarted at the first boundary, the rest left for the new code")

    def test_class_load_and_class_wall_are_gone_from_train(self):  # T-7550: the record carries the raw run wall only
        src = open(train.__file__, encoding="utf-8").read()
        self.assertNotIn("class_load", src)
        self.assertNotIn("class_wall", src)

    def test_pipeline_lane_merge_and_first_use_reach_the_ledger_through_the_real_land(self):
        from sampo import core as c
        ids, pid = self.made_with_pipeline(1)
        r = self.land("--batch", "2")
        self.assertEqual(self.trains(r)[0], pid, r.stderr)
        p = c.find_project(self.repo)
        self.assertEqual(c.ledger_tail(p, 50, ["pipeline_used"]), [], "merged, not yet on a process that started after it")
        self.land("--batch", "2")  # the next land starts on the merged code: the fix is first in use
        used = c.ledger_tail(p, 50, ["pipeline_used"])
        self.assertEqual([e["task"] for e in used], [pid], used)
        self.assertEqual(sorted(used[0]["data"]), ["filed", "merged", "used"])

    def test_pipeline_lane_of_feature_type_trains_alone_ahead_of_the_rest_when_gated(self):
        ids, pid = self.made_with_pipeline(3)
        self.assertEqual(self.brief(pid).type, "FEATURE")
        r = self.land("--batch", "4")
        self.assertEqual(self.trains(r), [pid, ", ".join(ids)], r.stderr)

    def test_pipeline_lanes_live_lead_one_train_with_the_ordinary_lanes_up_to_the_batch(self):
        ids, pid = self.made_with_pipeline(3, pipe_file=PLAIN_PIPE_FILE)
        second = self.lane(9, "plugin/lib/sampo/release.py", text="y = 2\n", when="2026-01-01T00:00:00")
        self.audited(second)
        self.returned(second, "Lane release")
        self.fm("lane", "mode", "live")
        r = self.land("--batch", "5")
        self.assertEqual(self.trains(r), [", ".join([pid, second] + ids)], r.stderr)

    def test_judge_lane_trains_alone_first_when_live(self):
        # T-10627: a lane that changes the train's own judging code (train.py ...) trains alone in train 1: the land then
        # restarts on it and judges the ordinary lanes with the new code (here no restart: the real code is unchanged)
        ids, pid = self.made_with_pipeline(5)
        other = self.lane(9, "plugin/lib/sampo/release.py", text="y = 2\n", when="2026-01-01T00:00:00")  # pipeline, not a judge
        self.audited(other)
        self.returned(other, "Lane release")
        self.fm("lane", "mode", "live")
        r = self.land()
        self.assertEqual(self.trains(r), [pid, ", ".join([other] + ids)], r.stderr)
        self.assertEqual([self.brief(t).status for t in (*ids, other, pid)], ["done"] * 7, r.stdout + r.stderr)
        self.assertIn(f"{pid} changes the train's own judging code", r.stderr)

    def judges_and_ordinary(self, n=3):
        ids, pid = self.made_with_pipeline(n)
        second = self.lane(9, "plugin/lib/sampo/lanes.py", text="y = 2\n", when="2026-01-01T00:00:00")
        self.audited(second)
        self.returned(second, "Lane lanes")
        self.fm("lane", "mode", "live")
        return ids, pid, second

    def test_judge_lanes_train_together_ahead_of_the_ordinary_lanes_when_live(self):
        ids, pid, second = self.judges_and_ordinary()
        r = self.land("--batch", "9")
        self.assertEqual(self.trains(r), [", ".join([pid, second]), ", ".join(ids)], r.stderr)

    def test_a_batch_of_one_trains_each_judge_lane_before_the_ordinary_lanes(self):
        ids, pid, second = self.judges_and_ordinary()
        r = self.land("--batch", "1")
        self.assertEqual(self.trains(r)[:3], [pid, second, ids[0]], r.stderr)

    def test_judge_lane_train_is_followed_by_the_restart(self):
        from sampo import core as c
        ids, pid = self.made_with_pipeline(3)
        self.fm("lane", "mode", "live")
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        p = c.find_project(self.repo)
        with mock.patch.object(train.CodeWatch, "changed", lambda self: True), mock.patch.object(sys, "stderr", io.StringIO()):
            got = train.land(p, self.repo)  # the live default batch: one train for all, unless the judge lane leads alone
        self.assertTrue(got["restart"])
        self.assertEqual((got["trains"], got["landed"]), (1, [pid]), "the judge lane merged alone, the rest left for the new code")
        self.assertTrue(all(self.brief(t).status != "done" for t in ids), "no ordinary lane was judged by the old code")

    def test_judge_lane_is_the_files_that_decide_a_train_and_no_others(self):
        for f in ("train.py", "lanes.py", "bisecthunk.py", "greenref.py", "selfgate.py", "reverify.py"):
            self.assertTrue(train.touches_judge(["README.md", "plugin/lib/sampo/" + f]), f)
        for f in ("README.md", "plugin/lib/sampo/cli.py", "plugin/lib/sampo/hooks.py", "plugin/hooks/hooks.json",
                  "plugin/lib/sampo/release.py", "plugin/tests/test_train.py", "plugin/tests/run.py"):
            self.assertFalse(train.touches_judge([f]), f)
        self.assertFalse(train.touches_judge([]))

    def test_judge_lane_is_judged_once_per_tip(self):
        tid = self.lane(1, PIPE_FILE, text="x = 1\n")
        tid2 = self.lane(2, PLAIN_PIPE_FILE, text="x = 1\n")
        tips = [self.git("rev-parse", f"foreman/lane{n}") for n in (1, 2)]
        train._JUDGE_TIPS.clear()
        real, calls = train._git, []
        with mock.patch.object(train, "_git", lambda cwd, *a, **kw: calls.append(a) or real(cwd, *a, **kw)):
            self.assertEqual([train.judge_lane(self.repo, t) for t in tips], [True, False])
            self.assertEqual([train.judge_lane(self.repo, t) for t in tips], [True, False])
        self.assertEqual(len(calls), 2, "the second ask for each tip ran no git process")
        self.assertFalse(train.judge_lane(self.repo, ""), "no tip, no judge lane")
        self.assertTrue(tid and tid2)

    def test_judge_paths_are_pipeline_files_that_exist(self):
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(train.__file__)))))
        self.assertEqual(sorted(os.path.basename(f) for f in train.JUDGE_PATHS),
                         ["bisecthunk.py", "greenref.py", "lanes.py", "reverify.py", "selfgate.py", "train.py"])
        for f in train.JUDGE_PATHS:
            self.assertTrue(os.path.exists(os.path.join(root, f)), f"{f} is named in JUDGE_PATHS and is not there")
            self.assertIn(f, train.PIPELINE_PATHS, f"{f} judges a train: it is a pipeline file too")

    def test_pipeline_files_cover_the_train_ship_gates_hooks_and_test_runner_and_no_others(self):
        for f in (PIPE_FILE, "plugin/lib/sampo/lanes.py", "plugin/bin/sampo", "plugin/lib/sampo/release.py",
                  "plugin/lib/sampo/hooks.py", "plugin/hooks/hooks.json", "plugin/hooks/hook", "plugin/tests/run.py",
                  "plugin/lib/sampo/selfgate.py", "plugin/lib/sampo/hooksmoke.py"):
            self.assertTrue(train.touches_pipeline(["README.md", f]), f)
        # cli.py and core.py are monoliths every verb touches: only their named pipeline functions count (PIPELINE_FUNCS)
        self.assertFalse(train.touches_pipeline(["README.md", "plugin/lib/sampo/cli.py", "plugin/lib/sampo/core.py",
                                                 "plugin/tests/test_train.py", "plugin/lib/sampo/measure.py"]))
        self.assertFalse(train.touches_pipeline([]))

    def test_pipeline_paths_and_functions_name_files_and_functions_that_exist(self):
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(train.__file__)))))
        for f in train.PIPELINE_PATHS:
            self.assertTrue(os.path.exists(os.path.join(root, f)), f"{f} is named in PIPELINE_PATHS and is not there")
        for f, names in train.PIPELINE_FUNCS.items():
            with open(os.path.join(root, f), encoding="utf-8") as fh:
                text = fh.read()
            for n in names:
                self.assertRegex(text, rf"(?m)^def {n}\(", f"{f} has no top-level def {n}")

    def test_pipeline_lane_by_function_a_change_in_a_named_cli_function_counts_and_another_does_not(self):
        base = "def alpha(x):\n    return 1\n\n\ndef task_finish(p, args):\n    return 1\n"
        cli = os.path.join(self.repo, "plugin", "lib", "sampo", "cli.py")
        os.makedirs(os.path.dirname(cli), exist_ok=True)
        with open(cli, "w") as fh:
            fh.write(base)
        self.git("add", "plugin")
        self.git("commit", "-qm", "base cli")
        close = self.lane(1, "plugin/lib/sampo/cli.py", text=base.replace("(p, args):\n    return 1",
                                                                           "(p, args):\n    return 2"))
        other = self.lane(2, "plugin/lib/sampo/cli.py", text=base.replace("def alpha(x):\n    return 1",
                                                                           "def alpha(x):\n    return 5"))
        added = self.lane(3, "plugin/lib/sampo/cli.py", text=base + "\n\ndef _check_affected(p, args):\n    return 0\n")
        train._PIPE_TIPS.clear()
        tips = {n: self.git("rev-parse", f"foreman/lane{n}") for n in (1, 2, 3)}
        self.assertTrue(train.pipeline_lane(self.repo, tips[1]), "task_finish changed")
        self.assertFalse(train.pipeline_lane(self.repo, tips[2]), "alpha changed: not a pipeline function")
        self.assertTrue(train.pipeline_lane(self.repo, tips[3]), "a named function added")
        self.assertTrue(close and other and added)

    def test_pipeline_lane_is_judged_once_per_tip(self):
        from unittest import mock
        tid = self.lane(1, PIPE_FILE, text="x = 1\n")
        tip = self.git("rev-parse", "foreman/lane1")
        train._PIPE_TIPS.clear()
        real = train._git
        calls = []

        def counting(cwd, *a, **kw):
            calls.append(a)
            return real(cwd, *a, **kw)
        with mock.patch.object(train, "_git", counting):
            self.assertTrue(train.pipeline_lane(self.repo, tip))
            self.assertTrue(train.pipeline_lane(self.repo, tip))
            self.assertEqual(len(calls), 1, "the second ask for the same tip ran no git process")
            self.git("commit", "--allow-empty", "-qm", "again", cwd=os.path.join(self.tmp, "lane1"))
            new = self.git("rev-parse", "foreman/lane1")
            self.assertNotEqual(new, tip)
            self.assertTrue(train.pipeline_lane(self.repo, new))
            self.assertEqual(len(calls), 2, "a new tip is judged again")
        self.assertFalse(train.pipeline_lane(self.repo, ""), "no tip, no pipeline lane")
        self.assertTrue(tid)

    def test_pipeline_flag_makes_any_type_express_and_sorts_it_first(self):
        from test_express_lane import brief
        self.assertTrue(train.is_express(brief(), True))
        self.assertFalse(train.is_express(brief(), False))
        urgent, plain = brief(priority="urgent", id="T-1"), brief(id="T-2")
        plain_pipe = brief(id="T-9")
        self.assertLess(train.land_key(plain_pipe, True), train.land_key(urgent))
        self.assertLess(train.land_key(urgent), train.land_key(plain))
        # T-7428: the lane the queue waits on goes first in its group, never past a pipeline fix, an urgent lane or these
        user = brief(id="T-1", meta={"source": "user"})
        self.assertLess(train.land_key(user, False, 0), train.land_key(plain, False, 99), "the user's own ask stays ahead")
        self.assertLess(train.land_key(brief(id="T-9", type="SECURITY")), train.land_key(plain, False, 99))
        self.assertLess(train.land_key(plain, False, 3), train.land_key(plain, False, 2))
        self.assertLess(train.land_key(urgent), train.land_key(plain, False, 99))

    def test_the_lane_most_queued_tasks_wait_on_lands_first(self):  # T-7428, in T-11458
        from sampo import serve

        def brief(tid, scope, status="planned", **meta):
            return types.SimpleNamespace(id=tid, status=status, meta={"scope": scope, **meta}, type="FIX", priority="normal")
        rows = [brief("T-1", ["a.py"], "active", lane="/w/1"), brief("T-2", ["b.py"], "active", lane="/w/2"),
                brief("T-3", ["b.py"]), brief("T-4", ["b.py", "x.py"]), brief("T-5", ["a_test.py"]),
                brief("T-6", ["b.py"], lane="/w/6"), brief("T-7", [])]  # its own lane, no scope: neither waits
        with mock.patch.object(serve, "_pairs", return_value={"a.py": ["a_test.py"]}), \
                mock.patch.object(serve, "_hubs", return_value=("changelog.d", "CHANGELOG.md")):
            waits = train.unblock_counts(None, ["T-1", "T-2"], rows)
            self.assertEqual(waits, {"T-1": 1, "T-2": 2}, "a co-change companion of a.py counts")
            self.assertEqual(train.unblock_counts(None, ["T-1"], rows[:2]), {}, "no queue")
        self.assertEqual([b.id for b in sorted(rows[:2], key=lambda b: train.land_key(b, False, waits[b.id]))], ["T-2", "T-1"])
        with mock.patch.object(serve, "_pairs", side_effect=RuntimeError("no map")), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(train.unblock_counts(None, ["T-1", "T-2"], rows), {}, "an order never holds a land")
        self.assertIn("keep their usual order", err.getvalue())


class CodeStampReexec(unittest.TestCase):
    """T-5735: a long-running loop (the verify pass, the watch follow) takes up new Sampo code at its next unit
    boundary: the code stamp it started on is compared there, and a changed one re-executes the same command."""

    def lib(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "lib", "sampo"))
        path = os.path.join(root, "lib", "sampo", "mod.py")
        with open(path, "w") as f:
            f.write("x = 1\n")
        return root, path

    def test_code_stamp_changes_when_a_module_changes(self):
        root, path = self.lib()
        with mock.patch.object(train.c, "PLUGIN_ROOT", root):
            watch = train.CodeWatch()
            self.assertFalse(watch.changed())
            with open(path, "w") as f:
                f.write("x = 22\n")
            self.assertTrue(watch.changed())
            self.assertFalse(train.CodeWatch().changed(), "a process started after the change has the new stamp")

    def test_code_stamp_reexec_runs_the_same_command_only_when_the_code_changed(self):
        root, path = self.lib()
        seen = []
        with mock.patch.object(train.c, "PLUGIN_ROOT", root), mock.patch.dict(os.environ, {"SAMPO_NO_REEXEC": ""}):
            watch = train.CodeWatch()
            self.assertFalse(train.reexec_on_new_code(watch, lambda *a: seen.append(a)))
            self.assertEqual(seen, [], "unchanged code: the loop goes on as it is")
            with open(path, "w") as f:
                f.write("x = 22\n")
            self.assertTrue(train.reexec_on_new_code(watch, lambda *a: seen.append(a)))
        self.assertEqual(len(seen), 1)
        exe, argv = seen[0]
        self.assertEqual(exe, sys.executable)
        self.assertEqual(argv[0], sys.executable)
        self.assertEqual(argv[1:], list(sys.orig_argv[1:]))

    def test_code_stamp_reexec_can_be_switched_off_and_a_missing_module_dir_is_no_change(self):
        root, path = self.lib()
        with mock.patch.object(train.c, "PLUGIN_ROOT", root):
            watch = train.CodeWatch()
            with open(path, "w") as f:
                f.write("x = 22\n")
            with mock.patch.dict(os.environ, {"SAMPO_NO_REEXEC": "1"}):
                self.assertFalse(train.reexec_on_new_code(watch, lambda *a: self.fail("exec while switched off")))
            shutil.rmtree(os.path.join(root, "lib"))
            self.assertFalse(watch.changed(), "a stamp that cannot be read is no change")

    def test_code_stamp_a_failing_execv_is_logged_once_and_the_loop_goes_on_on_the_old_code(self):
        root, path = self.lib()
        err, calls = io.StringIO(), []

        def boom(*a):
            calls.append(a)
            raise OSError(8, "Exec format error")
        with mock.patch.object(train.c, "PLUGIN_ROOT", root), mock.patch.dict(os.environ, {"SAMPO_NO_REEXEC": ""}), \
                mock.patch.object(sys, "stderr", err):
            watch = train.CodeWatch()
            with open(path, "w") as f:
                f.write("x = 22\n")
            self.assertFalse(train.reexec_on_new_code(watch, boom), "a refused exec is no re-exec")
            self.assertFalse(train.reexec_on_new_code(watch, boom), "and is not tried again at every boundary")
            self.assertEqual(len(calls), 1)
            self.assertIn("could not restart on new code", err.getvalue())
            self.assertIn("Exec format error", err.getvalue())
            with open(path, "w") as f:
                f.write("x = 333\n")  # a later change is a new reason to try
            self.assertFalse(train.reexec_on_new_code(watch, boom))
            self.assertEqual(len(calls), 2)

    def test_code_stamp_the_stamp_is_taken_at_import_so_a_change_during_start_up_is_seen(self):
        root, path = self.lib()
        with mock.patch.object(train.c, "PLUGIN_ROOT", root):
            at_import = train._code_stamp()
            with open(path, "w") as f:
                f.write("x = 22\n")
            self.assertTrue(train.CodeWatch(at_import).changed(), "the code on disk moved after this process loaded")
        self.assertIsNotNone(train._BOOT_STAMP, "taken when train.py was imported")

    def test_code_stamp_an_unreadable_sampo_folder_is_no_change_for_the_watch(self):  # T-6231: None, never a dict with None
        ghost = tempfile.mkdtemp()  # T-12837: the folder that makes the path one that can't exist: it goes with the test
        self.addCleanup(shutil.rmtree, ghost, True)
        with mock.patch.object(train.c, "PLUGIN_ROOT", os.path.join(ghost, "nope")):
            self.assertIsNone(train._code_stamp())
            self.assertFalse(train.CodeWatch(stamp={"": ()}).changed(), "a stamp that can't be read is asked again, no change")

    def _pm_run_with_probe(self, merges):
        """Let a real probe claim and release the oldest pending record. The verification stub drains
        the queue, so the next boundary can re-exec only if this pass has made no HEAD probe."""
        from sampo import lanes
        execs = []
        folder = self.enterContext(tempfile.TemporaryDirectory())
        for n in range(merges):
            with open(os.path.join(folder, f"m{n}.json"), "w", encoding="utf-8") as f:
                json.dump({"sha": f"m{n}", "state": "pending", "n": n, "task": f"T-{n + 1}"}, f)
        records = lanes.pm_records
        with mock.patch.object(train.CodeWatch, "changed", lambda self: True), \
                mock.patch.dict(os.environ, {"SAMPO_NO_REEXEC": ""}), \
                mock.patch.object(train.os, "execv", lambda *a: execs.append(a)), \
                mock.patch.object(lanes, "_pm_dir", return_value=folder), \
                mock.patch.object(lanes, "verify_disk_stop", return_value=""), \
                mock.patch.object(lanes, "pm_verify", return_value=True) as verify, \
                mock.patch.object(lanes, "pm_records", lambda p: {} if verify.called else records(p)), \
                mock.patch.object(lanes, "ship_yield", lambda *a, **kw: 0), \
                mock.patch.object(lanes, "_git", lambda *a, **k: mock.Mock(stdout="abc\n")), \
                mock.patch.object(lanes, "_pm_known_hold_past", lambda p: False), \
                mock.patch.object(lanes, "_pm_green_at", lambda *a, **k: False), \
                mock.patch.object(lanes, "pm_rerun_cmd", lambda *a: ""), \
                mock.patch.object(lanes, "_pm_release", wraps=lanes._pm_release) as release, \
                mock.patch("sampo.measure.note_pipeline_used", lambda p: None):
            lanes.pm_run(None, "main")
            verify.assert_called_once_with(None, "main", "m0")
            if merges > 1:
                release.assert_called_once()
                claim = release.call_args.args[1]
                self.assertTrue(claim["attempt"])
                self.assertEqual((claim["state"], claim["sha"], claim["run_at"]), ("running", "m0", "abc"))
                self.assertEqual(records(None)["m0"], dict(claim, state="pending"))
            else:
                release.assert_not_called()
        return len(execs)

    def test_code_stamp_a_verify_pass_with_a_head_probe_behind_it_does_not_re_exec(self):
        # probed (the red HEAD runs already made) is lost on exec: a re-exec would rerun that full suite
        self.assertEqual(self._pm_run_with_probe(2), 1, "the boundary before the probe may exec; none after it")

    def test_code_stamp_a_verify_pass_with_no_probe_re_execs_at_every_boundary(self):
        self.assertEqual(self._pm_run_with_probe(1), 2)

    def test_code_stamp_is_asked_between_the_verify_pass_s_units_never_inside_one(self):
        from sampo import lanes
        events = []
        with mock.patch.object(train, "reexec_on_new_code", lambda w: events.append("boundary")), \
                mock.patch.object(lanes, "pm_records", lambda p: {} if "unit" in events else {"r": {"state": "red"}}), \
                mock.patch.object(lanes, "_pm_settle", lambda *a: events.append("settle")), \
                mock.patch.object(lanes, "_pm_keep", lambda *a: events.append("unit") or True):
            lanes.pm_run(None, "main")
        self.assertEqual(events, ["boundary", "unit", "boundary"])

    def test_code_stamp_is_asked_between_the_watch_follow_s_rounds(self):
        from sampo import watch
        calls = []

        def boundary(w):
            calls.append(1)
            if len(calls) == 2:
                raise KeyboardInterrupt
        out = io.StringIO()
        with mock.patch.object(train, "reexec_on_new_code", boundary), mock.patch.object(sys, "stdout", out):
            watch._follow(lambda: {"a": 1}, lambda v: [], 0.01, refresh=0)
        self.assertEqual(len(calls), 2)
        self.assertEqual(out.getvalue(), '{"a": 1}\n', "the first round was whole before the boundary after it")


class CodeStampOneName(unittest.TestCase):
    """T-6380: one code stamp reader, train._code_stamp (an unreadable folder reads None there). CodeWatch has no reader
    of its own, and the stamp at import (_BOOT_STAMP) is the one process_watch hands to a loop."""

    def test_the_watch_has_no_reader_of_its_own(self):
        self.assertFalse(hasattr(train.CodeWatch, "_read"), "the watch reads through train._code_stamp, the one name")

    def test_the_watch_takes_and_compares_its_stamp_through_that_name(self):
        with mock.patch.object(train, "_code_stamp", return_value=("a",)) as stamp:
            watch = train.CodeWatch()
            self.assertEqual(watch.stamp, ("a",))
            stamp.return_value = ("b",)
            self.assertTrue(watch.changed())
        self.assertGreaterEqual(stamp.call_count, 2)

    def test_an_unreadable_folder_reads_none_from_that_name(self):
        ghost = tempfile.mkdtemp()  # T-12837: the folder that makes the path one that can't exist: it goes with the test
        self.addCleanup(shutil.rmtree, ghost, True)
        with mock.patch.object(train.c, "PLUGIN_ROOT", os.path.join(ghost, "nope")):
            self.assertIsNone(train._code_stamp())
            self.assertFalse(train.CodeWatch(stamp=("a",)).changed(), "a stamp that can't be read is asked again, no change")

    def test_an_import_read_mid_rename_retries_before_the_loops_first_scan(self):
        import runpy

        root = self.enterContext(tempfile.TemporaryDirectory())
        folder = os.path.join(root, "lib", "sampo")
        os.makedirs(folder)
        path = os.path.join(folder, "a.py")
        with open(path, "w") as f:
            f.write("a = 1\n")
        stat, calls = os.stat, []

        def between_renames(name, *args, **kwargs):
            if name == path:
                calls.append(name)
                if len(calls) == 1:
                    raise FileNotFoundError(path)
            return stat(name, *args, **kwargs)

        with mock.patch.object(train.c, "PLUGIN_ROOT", root), mock.patch.object(os, "stat", between_renames):
            loaded = runpy.run_path(train.__file__, run_name="sampo._stamp_fixture")
            with open(path, "w") as f:
                f.write("a = 222\n")  # a merge during the initial queue scan
            self.assertTrue(loaded["process_watch"]().changed())
        self.assertEqual(len(calls), 3, "one failed read, one import retry and one boundary")

    def test_an_initially_unreadable_watch_recovers_without_guessing_a_change(self):
        with mock.patch.object(train, "_BOOT_STAMP", None), \
                mock.patch.object(train, "_code_stamp", side_effect=[None, None, ("a",), ("a",), ("b",)]):
            watch = train.process_watch()
            self.assertFalse(watch.changed())
            self.assertFalse(watch.changed(), "first readable stamp is the baseline")
            self.assertFalse(watch.changed())
            self.assertTrue(watch.changed(), "later code changes must not go unnoticed forever")

    def test_the_watch_of_a_loop_starts_on_the_stamp_taken_at_import(self):
        with mock.patch.object(train, "_BOOT_STAMP", ("at-import",)), \
                mock.patch.object(train, "_code_stamp", return_value=("now",)):
            self.assertEqual(train.process_watch().stamp, ("at-import",))
            self.assertTrue(train.process_watch().changed())


class ExpressTrainsTogether(ExpressBase):
    """T-5726: live, the express lanes (performance, security, urgent) named --first train together as one train, capped
    at an explicit --batch; T-5857: the ordinary lanes ride in that train, after them; T-6307: gated too, the express
    lanes ready at one boundary train together (one gate run), with no ordinary lane in that train (T-5023)."""

    def test_express_live_lanes_train_together_ahead_of_the_ordinary_ones(self):
        ids = self.made(5)
        self.fm("lane", "mode", "live")
        self.fm("task", "set", ids[1], "type=PERFORMANCE")
        self.fm("task", "set", ids[3], "type=SECURITY")
        self.review(ids[3])
        self.fm("task", "set", ids[4], "priority=urgent")
        self.queue(ids[0], ids[1], ids[3], ids[4])
        r = self.land("--batch", "5")
        self.assertEqual(self.trains(r), [f"{ids[1]}, {ids[3]}, {ids[4]}, {ids[0]}, {ids[2]}"], r.stderr)
        self.assertEqual([self.brief(t).status for t in ids], ["done"] * 5, r.stdout + r.stderr)

    def test_express_live_train_is_capped_at_the_batch_size(self):
        ids = self.made(4)
        self.fm("lane", "mode", "live")
        for t in ids[:3]:
            self.fm("task", "set", t, "type=PERFORMANCE")
        self.queue(*ids[:3])
        r = self.land("--batch", "2")
        # T-5932: the batch is no larger than the express count: the first ordinary lane takes the last slot
        self.assertEqual(self.trains(r), [f"{ids[0]}, {ids[3]}", f"{ids[1]}, {ids[2]}"], r.stderr)

    def test_express_live_explicit_batch_2_keeps_a_slot_for_the_ordinary_lane(self):
        ids = self.made(3)
        self.fm("lane", "mode", "live")
        self.fm("task", "set", ids[1], "type=PERFORMANCE")
        self.fm("task", "set", ids[2], "type=SECURITY")
        self.review(ids[2])
        self.queue(ids[1], ids[2])
        r = self.land("--batch", "2")
        self.assertEqual(self.trains(r), [f"{ids[1]}, {ids[0]}", ids[2]], r.stderr)
        self.assertEqual([self.brief(t).status for t in ids], ["done"] * 3, r.stdout + r.stderr)

    def test_express_live_explicit_batch_1_stays_strict_priority(self):
        # T-5932: no slot to keep at --batch 1: one lane per train, the express lanes first
        ids = self.made(3)
        self.fm("lane", "mode", "live")
        self.fm("task", "set", ids[1], "type=PERFORMANCE")
        self.fm("task", "set", ids[2], "type=SECURITY")
        self.review(ids[2])
        self.queue(ids[1], ids[2])
        r = self.land("--batch", "1")
        self.assertEqual(self.trains(r), [ids[1], ids[2], ids[0]], r.stderr)
        self.assertEqual([self.brief(t).status for t in ids], ["done"] * 3, r.stdout + r.stderr)

    def _two_express_five_ordinary(self, *args):
        ids = self.made(7)
        self.fm("lane", "mode", "live")
        self.fm("task", "set", ids[5], "type=PERFORMANCE")
        self.fm("task", "set", ids[6], "priority=urgent")
        self.queue(ids[5], ids[6])
        r = self.land(*args)
        self.assertEqual([self.brief(t).status for t in ids], ["done"] * 7, r.stdout + r.stderr)
        return [ids[5], ids[6]] + ids[:5], r  # the order they train in: express first

    def test_express_live_train_fills_with_the_ordinary_lanes_up_to_the_batch(self):
        """T-5932: 2 express and 5 ordinary ready lanes are one train of 7, express first."""
        order, r = self._two_express_five_ordinary("--batch", "8")
        self.assertEqual(self.trains(r), [", ".join(order)], r.stderr)

    def test_express_live_train_of_an_explicit_batch_4_runs_4_then_3(self):
        order, r = self._two_express_five_ordinary("--batch", "4")
        self.assertEqual(self.trains(r), [", ".join(order[:4]), ", ".join(order[4:])], r.stderr)

    def test_express_live_default_batch_does_not_cap_the_train(self):
        order, r = self._two_express_five_ordinary()
        self.assertEqual(self.trains(r), [", ".join(order)], r.stderr)

    def test_express_gated_lanes_train_together_ahead_of_the_ordinary_ones(self):
        # T-6307: gated, the express lanes ready here are one train (one gate run); the ordinary lanes are another
        ids = self.made(4)
        self.fm("task", "set", ids[1], "type=PERFORMANCE")
        self.fm("task", "set", ids[3], "type=SECURITY")
        self.review(ids[3])
        self.queue(ids[0], ids[1], ids[3])
        r = self.land("--batch", "4")
        self.assertEqual(self.trains(r), [f"{ids[1]}, {ids[3]}", f"{ids[0]}, {ids[2]}"], r.stderr)

    def test_express_live_log_line_says_it_trains_with_the_other_express_lanes(self):
        ids = self.made(3)
        self.fm("lane", "mode", "live")
        self.fm("task", "set", ids[1], "type=PERFORMANCE")
        self.queue(ids[1])
        r = self.land("--batch", "3")
        self.assertIn(f"{ids[1]} is express (performance, security or urgent): it trains next, first in the train, ahead of the ordinary lanes",
                      r.stderr)


class ExpressBatch(ExpressBase):
    """T-6307: express lanes (performance, security, urgent) ready at one train boundary ride one train together, ahead
    of the ordinary lanes, with one gate run for that train, gated (the default) as well as live. On 2026-11-25 07:28-07:55
    four express lanes rode four one-lane trains of ~9 min of gate each (36 min serial)."""

    def test_two_express_lanes_ready_at_one_boundary_land_in_one_train_with_one_gate_run(self):
        ids = self.made(4)
        self.fm("task", "set", ids[1], "type=PERFORMANCE")
        self.fm("task", "set", ids[3], "priority=urgent")
        self.queue(ids[1], ids[3])
        r = self.land()
        # the express pair is one train (one gate run) and the ordinary pair the next: 2 gate runs, not 3 (one per express lane)
        self.assertEqual(self.trains(r), [f"{ids[1]}, {ids[3]}", f"{ids[0]}, {ids[2]}"], r.stderr)
        self.assertEqual(self.gate_runs(), 2, r.stdout + r.stderr)
        self.assertEqual([self.brief(t).status for t in ids], ["done"] * 4, r.stdout + r.stderr)

    def test_express_batch_is_capped_at_an_explicit_batch_and_the_ordinary_lanes_follow(self):
        ids = self.made(4)
        self.fm("task", "set", ids[2], "type=PERFORMANCE")
        self.fm("task", "set", ids[3], "type=SECURITY")
        self.review(ids[3])
        self.queue(ids[2], ids[3])
        r = self.land("--batch", "2")
        self.assertEqual(self.trains(r), [f"{ids[2]}, {ids[3]}", f"{ids[0]}, {ids[1]}"], r.stderr)
        self.assertEqual(self.gate_runs(), 2, r.stdout + r.stderr)


class InsertionUnionLib(AffectedBase):
    """T-5937: a lane whose conflicts are pure insertions in .py files of plugin/lib and plugin/tests (mixed with map
    files) merges without parking when each unioned file compiles, binds no top-level name twice, and the tests a lib
    file reaches pass on the union. The fixture's rule test (test_doctor) is the one a lib change reaches: it is red
    when plugin/lib/xthing.py holds BOOM."""
    LIB = "plugin/lib/xthing.py"
    BASE = "def old():\n    return 0\n"
    DOCTOR = ("import os\nimport unittest\n\n\nclass Doctor(unittest.TestCase):\n    def test_it(self):\n"
              "        if os.path.exists('plugin/lib/xthing.py'):\n"
              "            with open('plugin/lib/xthing.py') as f:\n                self.assertNotIn('BOOM', f.read())\n")

    def setUp(self):
        super().setUp()
        self.commit("plugin/tests/test_doctor.py", self.DOCTOR)

    @staticmethod
    def fn(name, body="1"):
        return f"\n\ndef {name}():\n    return {body}\n"

    def commit(self, name, text, cwd=None):
        path = os.path.join(cwd or self.repo, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        self.git("add", name, cwd=cwd)
        self.git("commit", "-qm", f"write {name}", cwd=cwd)

    def based(self, name=LIB, text=BASE):
        self.commit(name, text)

    def also(self, n, name, text):
        """One more file in lane n's commit history."""
        self.commit(name, text, cwd=os.path.join(self.tmp, f"lane{n}"))

    def read(self, name):
        with open(os.path.join(self.repo, name)) as f:
            return f.read()

    def parked(self, r, tid, files=LIB):
        self.assertIn(f"left out {tid}: conflicts with an earlier lane in the train: {files}", r.stdout + r.stderr)

    def test_two_lanes_that_each_append_a_function_to_a_lib_file_both_land(self):
        self.based()
        a = self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        b = self.lane(2, self.LIB, self.BASE + self.fn("lane_two", "2"))
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        for tid in (a, b):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertEqual(self.read(self.LIB), self.BASE + self.fn("lane_one") + self.fn("lane_two", "2"))
        self.assertIn(f"merged {b} keeping both sides' added lines in {self.LIB}", r.stdout)
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_lane_and_a_trunk_that_moved_under_it_each_adding_a_function_at_one_spot_merge(self):
        self.based()
        a = self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        self.commit(self.LIB, self.BASE + self.fn("trunk_two", "2"))
        r = self.train(a)
        self.assertNotIn("left out", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout + r.stderr)
        text = self.read(self.LIB)
        self.assertIn("def lane_one", text)
        self.assertIn("def trunk_two", text)
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_lib_file_a_test_file_and_a_map_entry_in_one_conflict_set_all_union(self):
        tf, mp = "plugin/tests/test_xthing.py", "docs/map/ops.md"
        entry = "- `ops.py`: does the work.\n"
        for name, text in ((self.LIB, self.BASE), (tf, "import unittest\n"), (mp, entry)):
            self.based(name, text)
        a = self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        b = self.lane(2, self.LIB, self.BASE + self.fn("lane_two", "2"))
        for n, tag in ((1, "one"), (2, "two")):
            self.also(n, tf, "import unittest\n" + f"\n\nclass T{tag}(unittest.TestCase):\n    pass\n")
            self.also(n, mp, entry.rstrip("\n") + f" Lane {tag} adds this.\n")
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        for tid in (a, b):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertIn("def lane_one", self.read(self.LIB))
        self.assertIn("def lane_two", self.read(self.LIB))
        self.assertIn("class Tone", self.read(tf))
        self.assertIn("class Ttwo", self.read(tf))
        self.assertIn("Lane one adds this. Lane two adds this.", self.read(mp))
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_Resolve_two_lanes_that_each_add_the_same_import_beside_their_own_both_land(self):
        """T-6014 (T-5736, T-5859): the conflict shape a resolver gave up on, through the train's own union."""
        base = "import os\n\n\ndef old():\n    return 0\n"
        self.based(self.LIB, base)
        a = self.lane(1, self.LIB, base.replace("import os\n", "import os\nimport tempfile\nimport textwrap\n"))
        b = self.lane(2, self.LIB, base.replace("import os\n", "import os\nimport tempfile\nimport time\n"))
        r = self.train(a, b, check=False)
        self.assertNotIn("left out", r.stdout + r.stderr)
        for tid in (a, b):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        text = self.read(self.LIB)
        for name in ("tempfile", "textwrap", "time"):
            self.assertEqual(text.count(f"import {name}\n"), 1, text)
        self.assertEqual(self.git("ls-files", "-u"), "")

    def clashing_tip(self, name, theirs, mine):
        """Lane 1's tip (`theirs` in `name`), the trunk having moved to `mine` there."""
        self.based(name, self.BASE)
        self.lane(1, name, theirs)
        self.commit(name, mine)
        return self.git("rev-parse", "foreman/lane1")

    def shape_of(self, name, theirs, mine):
        """T-6014: clash_shape of that tip against the trunk's HEAD."""
        return train.clash_shape(self.repo, "HEAD", self.clashing_tip(name, theirs, mine))

    def test_Resolve_clash_shape_names_the_four_shapes_of_a_conflict_and_a_clean_merge_as_none(self):
        self.assertEqual(self.shape_of(self.LIB, self.BASE.replace("return 0", "return 1"),
                                       self.BASE.replace("return 0", "return 2")), "same-line")

    def test_Resolve_clash_shape_a_pure_insertion_on_both_sides_is_union_able(self):
        self.assertEqual(self.shape_of(self.LIB, self.BASE + self.fn("one"), self.BASE + self.fn("two", "2")), "union-able")

    def test_Resolve_clash_shape_a_file_the_train_never_unions_is_non_python(self):
        self.assertEqual(self.shape_of("notes.txt", self.BASE + "one\n", self.BASE + "two\n"), "non-python")

    def test_Resolve_clash_shape_a_merge_that_is_clean_has_no_shape(self):
        self.based(self.LIB, self.BASE)
        self.lane(1, "plugin/lib/other.py", "X = 1\n")
        self.assertEqual(train.clash_shape(self.repo, "HEAD", self.git("rev-parse", "foreman/lane1")), "")

    def test_Resolve_clash_shape_bounds_every_git_call_it_makes_by_the_timeout_it_is_given(self):
        tip = self.clashing_tip(self.LIB, self.BASE + self.fn("one"), self.BASE + self.fn("two", "2"))
        real, seen = subprocess.run, []

        def run(cmd, *a, **k):
            seen.append((next((x for x in cmd if x in ("merge-tree", "cat-file")), None), k.get("timeout")))
            return real(cmd, *a, **k)
        with mock.patch.object(train.subprocess, "run", side_effect=run):
            train.clash_shape(self.repo, "HEAD", tip, timeout=7)
        calls = [x for x in seen if x[0] in ("merge-tree", "cat-file")]
        self.assertGreaterEqual(len(calls), 4, seen)  # the merge-tree and a blob read per stage
        self.assertEqual({t for _, t in calls}, {7}, calls)

    def test_a_same_line_edit_in_a_lib_file_still_parks(self):
        self.based()
        a = self.lane(1, self.LIB, self.BASE.replace("return 0", "return 1"))
        b = self.lane(2, self.LIB, self.BASE.replace("return 0", "return 2"))
        r = self.train(a, b, check=False)
        self.parked(r, b)
        self.assertIn("return 1", self.read(self.LIB))

    def test_a_test_file_hunk_that_changed_base_lines_still_parks(self):  # T-5895: only a pure insertion is unioned
        other = "plugin/tests/test_other.py"
        self.based(other, "X = 1\n")
        a = self.lane(1, other, "X = 2\n")
        b = self.lane(2, other, "X = 3\n")
        r = self.train(a, b, check=False)
        self.parked(r, b, other)
        self.assertIn("X = 2", self.read(other))

    def test_a_union_that_does_not_compile_still_parks(self):
        """Each side compiles alone; `x = 1` then `global x` in one body is a SyntaxError no per-block parse sees."""
        self.based(self.LIB, "def f():\n    pass\n")
        a = self.lane(1, self.LIB, "def f():\n    pass\n    x = 1\n")
        b = self.lane(2, self.LIB, "def f():\n    pass\n    global x\n")
        r = self.train(a, b, check=False)
        self.parked(r, b)
        self.assertNotIn("global x", self.read(self.LIB))

    def test_a_def_both_lanes_added_still_parks(self):
        self.based()
        a = self.lane(1, self.LIB, self.BASE + self.fn("same", "1"))
        b = self.lane(2, self.LIB, self.BASE + self.fn("same", "2"))
        r = self.train(a, b, check=False)
        self.parked(r, b)
        self.assertEqual(self.read(self.LIB).count("def same"), 1)

    def test_a_lane_that_repeats_a_name_in_its_own_inserted_block_still_parks(self):
        # T-5937 review: the repeat check compared the merge with each side, so two copies the lane wrote itself
        # (the union's own repeat) passed; the trunk's appended block is what makes the conflict, the lane's is repeated
        self.based()
        a = self.lane(1, self.LIB, self.BASE + self.fn("twice") + self.fn("twice", "2"))
        trunk = self.BASE + self.fn("trunk_two", "2")
        self.commit(self.LIB, trunk)
        r = self.train(a, check=False)
        self.assertIn("no repeated name", r.stdout + r.stderr)
        self.assertFalse(str(self.meta(a).get("lane_stop", "")).startswith("merged"), r.stdout + r.stderr)
        self.assertEqual(self.read(self.LIB), trunk)

    def test_a_lane_importing_two_submodules_of_one_package_beside_a_trunk_def_still_merges(self):
        # T-5937 review: `import xpkg.a` and `import xpkg.b` both bind xpkg; that is one package, not a repeated name
        self.based()
        a = self.lane(1, self.LIB, self.BASE + "import xpkg.a\nimport xpkg.b\n" + self.fn("lane_one"))
        self.commit(self.LIB, self.BASE + self.fn("trunk_two", "2"))
        r = self.train(a)
        self.assertNotIn("left out", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout + r.stderr)
        text = self.read(self.LIB)
        self.assertIn("import xpkg.b", text)
        self.assertIn("def trunk_two", text)
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_one_file_that_is_not_a_pure_insertion_parks_the_whole_set(self):
        self.based()
        other = "plugin/lib/ything.py"
        self.based(other, "a = 1\n")
        a = self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        b = self.lane(2, self.LIB, self.BASE + self.fn("lane_two", "2"))
        self.also(1, other, "a = 2\n")
        self.also(2, other, "a = 3\n")
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: conflicts with an earlier lane in the train", r.stdout)
        self.assertNotIn("def lane_two", self.read(self.LIB))
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_name_bound_under_a_top_level_if_or_try_counts_as_bound(self):
        """T-5937 review: a def inside a top-level try or if binds at module scope; two such blocks with one name are a
        repeat, and two with distinct names still union."""
        base = b"def old():\n    return 0\n"
        ours = base + b"try:\n    def same():\n        return 1\nexcept ImportError:\n    pass\n"
        theirs = base + b"if True:\n    def same():\n        return 2\n"
        self.assertIsNone(train._insertion_union(ours, base, theirs))
        ours = base + b"try:\n    def one():\n        return 1\nexcept ImportError:\n    pass\n"
        theirs = base + b"if True:\n    def two():\n        return 2\n"
        self.assertIsNotNone(train._insertion_union(ours, base, theirs))

    def test_bound_statement_forms_each_binds_its_names_at_module_scope(self):
        """T-8056 review: a name bound by a for target, a with-as, an except-as, a while, else or finally block, a
        match capture (sequence star, class-pattern as, mapping rest) or a walrus at module scope is bound; a name
        inside a def body is not."""
        cases = {
            "for k in range(3):\n    pass\n": {"k"},
            "with open('f') as fh:\n    pass\n": {"fh"},
            "try:\n    pass\nexcept OSError as err:\n    pass\n": {"err"},
            "while go():\n    wh = 1\n": {"wh"},
            "if c():\n    pass\nelse:\n    el = 1\n": {"el"},
            "try:\n    pass\nfinally:\n    fin = 1\n": {"fin"},
            "match v:\n    case [a, *rest]:\n        pass\n": {"a", "rest"},
            "match v:\n    case Point(x=px) as pt:\n        pass\n": {"px", "pt"},
            "match v:\n    case {'k': mv, **kw}:\n        pass\n": {"mv", "kw"},
            "if (n := 3):\n    pass\n": {"n"},
            "(m := 4)\n": {"m"},
            # T-8048: a name bound inside a block nested in an if, try or with is still a module-scope name
            "if c():\n    try:\n        with open('f') as nf:\n            pass\n    except OSError:\n        pass\n": {"nf"},
            "try:\n    if c():\n        for nk in range(2):\n            pass\nexcept OSError:\n    pass\n": {"nk"},
            # T-8449: a 3.12 `type X = ...` statement binds X, at module scope or nested in an if or try
            "type Alias = int\n": {"Alias"},
            "if c():\n    type NestedAlias = int\n": {"NestedAlias"},
            "try:\n    type TryAlias = int\nexcept ImportError:\n    pass\n": {"TryAlias"},
            # T-8449 review: a walrus in an except clause's type expression, and in a lambda's default, binds here
            "try:\n    pass\nexcept (ExcT := OSError):\n    pass\n": {"ExcT"},
            "f = lambda q=(dflt := 5): q\n": {"dflt"},
        }
        for src, want in cases.items():
            with self.subTest(src=src):
                got = set(pymerge._bound(src))
                self.assertTrue(want <= got, f"{sorted(got)} misses {sorted(want - got)}")
        self.assertNotIn("inner", pymerge._bound("def f():\n    inner = 1\n"))

    def test_a_shard_edit_is_not_a_pure_addition_and_a_new_bullet_is_moved_whole(self):  # T-8449: the map union's helper
        before = "# Shard\n\n- `a.py`\n  one\n"
        self.assertEqual(train._pure_additions(before, before + "- `b.py`\n  two\n"), [("b.py", ["- `b.py`", "  two"])])
        self.assertIsNone(train._pure_additions(before, "# Shard\n\n- `a.py`\n  changed\n- `b.py`\n  two\n"))

    def test_a_compile_error_in_the_union_is_refused_by_the_union_itself(self):
        base = b"def f():\n    pass\n"
        self.assertIsNone(train._insertion_union(base + b"    x = 1\n", base, base + b"    global x\n"))
        self.assertIsNotNone(train._insertion_union(base + b"    x = 1\n", base, base + b"    y = 2\n"))

    def test_a_lib_union_whose_affected_test_fails_parks_the_lane(self):
        """The union compiles and repeats no name, but the test the lib file reaches is red on it: the lane is left
        out for that, the merge undone, the first lane's function still there."""
        self.based()
        a = self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        b = self.lane(2, self.LIB, self.BASE + self.fn("lane_two", "'BOOM'"))
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: its union keeping both sides' added lines in {self.LIB} fails the tests that file "
                      "reaches", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        self.assertNotIn("BOOM", self.read(self.LIB))
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_force_merge_keeps_a_lib_union_with_no_proof_run(self):
        """T-12669: the user's force merge (--skip-judge, T-11620) runs no test before it lands, the union proof included:
        on 2026-12-10 a 41-lane force merge spent 2 h 24 min in per-lane union proofs (up to 3 x 900 s each) and landed
        nothing. The union still compiles and binds no name twice; the verify behind runs the wide set."""
        from sampo import fastmerge
        self.based()
        a = self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        b = self.lane(2, self.LIB, self.BASE + self.fn("lane_two", "'BOOM'"))  # red on the union: a proof would refuse it
        c.update_meta(self.p, standing={"core": {"at": c.now(), "task": "T-0", "why": "test"}})
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "1", "FM_POSTMERGE_CMD": "true"}), \
                mock.patch.object(train, "_union_proof", side_effect=AssertionError("a union proof ran")):
            got = fastmerge.merge_now(self.p, [a, b], "force: the user asked", skip_judge=True)
        self.assertEqual(sorted(got["merged"]), sorted([a, b]), got)
        self.assertIn("def lane_two", self.git("show", f"HEAD:{self.LIB}"))

    TABLE = "TABLE = {\n    'a': 1,\n}\n"

    def driven(self):
        """T-10732: the sampo-py driver wired as the repo does: .gitattributes committed, the driver in the shared config."""
        from sampo import pymerge
        self.commit(".gitattributes", "plugin/lib/**/*.py merge=sampo-py\nplugin/tests/**/*.py merge=sampo-py\n")
        pymerge.ensure(self.repo)

    def test_the_sampo_py_driver_unions_two_table_entries_and_the_train_records_the_union(self):
        """T-10732: git runs the driver for the file both lanes changed and it unions the entries, so the merge is clean:
        the train still names the union (the ledger), as it names one it made itself."""
        self.driven()
        self.based(self.LIB, self.TABLE)
        a = self.lane(1, self.LIB, self.TABLE.replace("}\n", "    'b': 2,\n}\n"))
        b = self.lane(2, self.LIB, self.TABLE.replace("}\n", "    'c': 3,\n}\n"))
        r = self.train(a, b)
        self.assertNotIn("left out", r.stdout)
        for tid in (a, b):
            self.assertTrue(self.meta(tid)["lane_stop"].startswith("merged"), r.stdout)
        self.assertEqual(self.read(self.LIB), "TABLE = {\n    'a': 1,\n    'b': 2,\n    'c': 3,\n}\n")
        self.assertIn(f"merged {b} keeping both sides' added lines in {self.LIB}", r.stdout)
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_table_union_the_driver_made_is_proved_by_the_tests_its_file_reaches(self):
        """T-10732: the clean merge of a driver union runs _union_proof on the lib file; a file only one lane changed does not."""
        from sampo import core as c
        self.driven()
        self.based(self.LIB, self.TABLE)
        self.based("plugin/lib/other.py", "X = 1\n")
        tids = [self.lane(1, self.LIB, self.TABLE.replace("}\n", "    'b': 2,\n}\n")),
                self.lane(2, self.LIB, self.TABLE.replace("}\n", "    'c': 3,\n}\n"))]
        self.also(1, "plugin/lib/other.py", "X = 2\n")
        p, wt = c.find_project(self.repo), os.path.join(self.tmp, "union-wt")
        self.git("worktree", "add", "-q", "--detach", wt, "HEAD")
        briefs = {b.id: b for b in c.load_briefs(p)}
        seen, kept = [], {}
        with mock.patch.object(train, "_union_proof", side_effect=lambda *a: seen.append(a[3]) or ""):
            for n, tid in ((1, tids[0]), (2, tids[1])):
                self.assertTrue(train._merge_in(wt, briefs[tid], self.git("rev-parse", f"foreman/lane{n}"), [], kept=kept, p=p))
        self.assertEqual(seen, [[self.LIB]], "lane 2's driver union was proved; lane 1 (no union) and other.py were not")
        self.assertEqual(kept, {tids[1] + train.UNION_KEY: [self.LIB]})

    def test_a_table_union_the_driver_made_that_fails_its_tests_parks_the_lane(self):
        self.driven()
        self.based(self.LIB, self.TABLE)
        a = self.lane(1, self.LIB, self.TABLE.replace("}\n", "    'b': 2,\n}\n"))
        b = self.lane(2, self.LIB, self.TABLE.replace("}\n", "    'c': 'BOOM',\n}\n"))
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}: the sampo-py merge driver kept both sides' added lines in {self.LIB}, and it fails "
                      "the tests that file reaches", r.stdout)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        self.assertNotIn("BOOM", self.read(self.LIB))
        self.assertEqual(self.git("ls-files", "-u"), "")

    def test_a_clean_merge_the_ledger_does_not_name_is_no_driver_union(self):
        """T-10732: one lane alone changes the file, so the driver (named, wired) writes no union and the ledger names none."""
        self.driven()
        self.based(self.LIB, self.TABLE)
        a = self.lane(1, self.LIB, self.TABLE.replace("}\n", "    'b': 2,\n}\n"))
        r = self.train(a)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout)
        self.assertNotIn("keeping both sides", r.stdout)

    def test_a_test_file_union_runs_no_affected_tests_of_its_own(self):
        """Only a union of a plugin/lib file is proved before the merge commit; the gate judges a test file's."""
        from sampo import core as c
        tf = "plugin/tests/test_xthing.py"
        self.based(tf, "import unittest\n")
        self.based()
        tids = []
        for n, who in ((1, "One"), (2, "Two")):
            tids.append(self.lane(n, tf, "import unittest\n\n\nclass %s(unittest.TestCase):\n    pass\n" % who))
            self.also(n, self.LIB, self.BASE + self.fn("lane_" + who.lower()))
        p, wt = c.find_project(self.repo), os.path.join(self.tmp, "union-wt")
        self.git("worktree", "add", "-q", "--detach", wt, "HEAD")
        briefs = {b.id: b for b in c.load_briefs(p)}
        seen = []
        with mock.patch.object(train, "_union_proof", side_effect=lambda *a: seen.append(a[3]) or ""):
            for n, tid in ((1, tids[0]), (2, tids[1])):
                self.assertTrue(train._merge_in(wt, briefs[tid], self.git("rev-parse", f"foreman/lane{n}"), [], kept={}, p=p))
        self.assertEqual(seen, [[self.LIB]], "the lib file's union was proved once, the test file's was not")

    def test_a_hook_or_bin_script_is_no_union_candidate(self):
        """Only plugin/lib and plugin/tests .py files are unioned: the same append clash in a hook script parks."""
        hook = "plugin/hooks/guardthing.py"
        self.based(hook, self.BASE)
        a = self.lane(1, hook, self.BASE + self.fn("lane_one"))
        b = self.lane(2, hook, self.BASE + self.fn("lane_two", "2"))
        p = c.find_project(self.repo)
        for n, tid in ((1, a), (2, b)):  # a hook script is sensitive (T-6537): its lane needs the lane pilot's adversary review
            br = c.find_brief(p, tid)  # (marked [review]; a builder's own audit does not count)
            br.add_audit("adversary", "read the diff as an attacker", "ok", tree=c.worktree_id(os.path.join(self.tmp, f"lane{n}")), review=True)
            c.save_brief(p, br)
        r = self.train(a, b, check=False)
        self.parked(r, b, hook)
        self.assertEqual([train._unionable([f]) for f in (hook, "plugin/bin/x.py", "x.py", "plugin/lib/a/b.py",
                                                        "plugin/tests/test_a.py", "docs/map/ops.md", "MASTER.md")],
                         [False, False, False, True, True, True, True])

    def proof(self, affected, ran=None):
        """_union_proof's answer with cli.affected and the run of its command stubbed (no process is started)."""
        from sampo import cli, core as c
        p = c.find_project(self.repo)
        with mock.patch.object(cli, "affected", **({"side_effect": affected} if isinstance(affected, Exception)
                                                  else {"return_value": affected})), \
                mock.patch.object(train.c, "run_command", **({"side_effect": ran} if isinstance(ran, list)
                                                              else {"return_value": ran or (0, "")})):
            return train._union_proof(p, self.repo, "HEAD", [self.LIB])

    def test_a_class_red_on_the_base_too_is_not_blamed_on_the_union(self):
        """The red classes rerun once on the tree before the merge (as the probe does): red there is the base's."""
        aff, red = ("true", ["t.py"], set()), (1, "FAIL: test_it (test_a.A.test_it)\nFAILED (failures=1)")
        green = (0, "")
        self.assertEqual(self.proof(aff, [red, red, red]), "", "red on the base too")
        self.assertIn("test_a.A", self.proof(aff, [red, red, green]), "red again on the merge, green on the base: the union's")
        head = self.git("rev-parse", "HEAD")
        self.proof(aff, [red, red, red])
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "the merged commit is restored after the base rerun")

    def test_a_class_red_once_and_green_on_a_rerun_of_the_merged_tree_is_a_flake_not_the_unions(self):
        """The red classes run once more on the merge before the base: green there, the union is not blamed."""
        aff, red = ("true", ["t.py"], set()), (1, "FAIL: test_it (test_a.A.test_it)\nFAILED (failures=1)")
        self.assertEqual(self.proof(aff, [red, (0, "")]), "")

    def test_an_incomplete_union_check_cannot_clear_an_earlier_failure(self):
        aff = ("true", ["t.py"], set())
        failure = "FAIL: test_it (test_a.A.test_it)\nFAILED (failures=1)\n"
        red, green = (1, failure), (0, "")
        cut = "not run (deadline): 1\n  not run class: test_b.B\n"
        for bad in ((0, cut), (1, failure + cut), (124, failure), (5, failure), (0, "Ran 0 tests in 0s"),
                    (0, "OK (skipped=1)"), (1, failure + "run.py: no test matches test_b.B\n")):
            for i in range(3):
                with self.subTest(stage=i, check=bad):
                    why = self.proof(aff, [red] * i + [bad, green, red])
                    self.assertTrue(why and not why.startswith("failing "), "inconclusive results must stay uncached")

    def test_a_proof_leaves_no_untracked_file_in_the_tree_the_gate_judges_next(self):
        """A test run may write files: they are cleaned after the proof, green or red, so no later gate sees them."""
        from sampo import core as c
        self.based()
        tids = [self.lane(n, self.LIB, self.BASE + self.fn(f"lane_{n}", str(n))) for n in (1, 2)]
        p, wt = c.find_project(self.repo), os.path.join(self.tmp, "union-wt")
        self.git("worktree", "add", "-q", "--detach", wt, "HEAD")
        briefs, start = {b.id: b for b in c.load_briefs(p)}, self.git("rev-parse", "HEAD")

        def proof(why):
            def run(*a):
                with open(os.path.join(a[1], "junk.txt"), "w") as f:
                    f.write("left by a test run")
                return why
            return run
        for why in ("", "failing t.A"):
            train._UNION_PROOFS.clear()
            self.git("reset", "-q", "--hard", start, cwd=wt)
            with mock.patch.object(train, "_union_proof", side_effect=proof(why)):
                for n, tid in ((1, tids[0]), (2, tids[1])):
                    train._merge_in(wt, briefs[tid], self.git("rev-parse", f"foreman/lane{n}"), [], kept={}, p=p)
            self.assertFalse(os.path.exists(os.path.join(wt, "junk.txt")), f"proof {why!r}")

    def test_a_new_failure_on_rerun_neither_blames_the_first_class_nor_passes_the_union(self):
        aff, red = ("true", ["t.py"], set()), (1, "FAIL: test_it (test_a.A.test_it)\nFAILED (failures=1)")
        other, crash = (1, "FAIL: test_it (test_b.B.test_it)\nFAILED (failures=1)"), (1, "Traceback: boom")
        why = self.proof(aff, [red, other])
        self.assertIn("test_b.B", why)
        self.assertNotIn("test_a.A", why)
        self.assertFalse(why.startswith("failing "), "a new failure has no base comparison to cache")
        self.assertIn("test_a.A", self.proof(aff, [red, crash, (0, "")]), "a rerun that names no class stays red")

    def wedging_doctor(self):
        """The repo's lib test leaves a git lock in the scratch tree's git dir when the lib holds BOOM: no reset works."""
        doctor = self.DOCTOR.replace("            with open", "            s = open('plugin/lib/xthing.py').read()\n"
                                     "            if 'BOOM' in s:\n"
                                     "                g = open('.git').read().split(':', 1)[1].strip()\n"
                                     "                open(os.path.join(g, 'index.lock'), 'w').close()\n"
                                     "            with open")
        self.commit("plugin/tests/test_doctor.py", doctor)

    def test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on(self):
        """The lib test leaves a git lock in the scratch tree's git dir, so the reset after its red proof fails: the
        train rebuilds the tree once and retries, then leaves that one lane out; the lane before it still lands."""
        self.wedging_doctor()
        self.based()
        a = self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        b = self.lane(2, self.LIB, self.BASE + self.fn("lane_two", "'BOOM'"))
        r = self.train(a, b, check=False)
        self.assertIn(f"left out {b}", r.stdout + r.stderr)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged"), r.stdout + r.stderr)
        self.assertNotIn("BOOM", self.read(self.LIB))

    def test_a_third_lane_whose_tree_wedges_stops_the_train_with_nothing_landed(self):  # T-13908
        self.wedging_doctor()
        self.based()
        lanes_ = [self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))]
        lanes_ += [self.lane(n, self.LIB, self.BASE + self.fn(f"lane_{n}", "'BOOM'")) for n in (2, 3, 4)]
        head = self.git("rev-parse", "HEAD")
        r = self.train(*lanes_, check=False)
        self.assertIn("would not reset, twice each", r.stdout + r.stderr)
        self.assertIn("no lane blamed", r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "nothing landed")
        for tid in lanes_:
            self.assertFalse(str(self.meta(tid).get("lane_stop") or "").startswith("merged"))

    def test_a_rebuild_reuses_the_proof_of_a_union_it_already_made(self):
        """build() merges again for each bisection rebuild: each distinct union is proved once, red or green."""
        from sampo import core as c
        self.based()
        tids = [self.lane(n, self.LIB, self.BASE + self.fn(f"lane_{n}", str(n))) for n in (1, 2)]
        p, wt = c.find_project(self.repo), os.path.join(self.tmp, "union-wt")
        self.git("worktree", "add", "-q", "--detach", wt, "HEAD")
        briefs = {b.id: b for b in c.load_briefs(p)}
        tips, start = [self.git("rev-parse", f"foreman/lane{n}") for n in (1, 2)], self.git("rev-parse", "HEAD")
        calls = []
        with mock.patch.object(train, "_union_proof", side_effect=lambda *a: calls.append(a[3]) or ""):
            for _ in range(3):
                self.git("reset", "-q", "--hard", start, cwd=wt)
                for tid, tip in zip(tids, tips):
                    self.assertTrue(train._merge_in(wt, briefs[tid], tip, [], kept={}, p=p))
        self.assertEqual(calls, [[self.LIB]], "three builds, one proof")

    def test_a_tree_that_will_not_reset_after_a_red_proof_is_lost_not_left_out(self):
        from sampo import core as c
        self.based()
        tids = [self.lane(n, self.LIB, self.BASE + self.fn(f"lane_{n}", str(n))) for n in (1, 2)]
        p, wt = c.find_project(self.repo), os.path.join(self.tmp, "union-wt")
        self.git("worktree", "add", "-q", "--detach", wt, "HEAD")
        briefs = {b.id: b for b in c.load_briefs(p)}
        real, log = train._git, []

        def git(cwd, *a, **k):
            if a[:2] == ("reset", "-q") or a[:1] == ("reset",):
                return mock.Mock(returncode=128, stdout="", stderr="boom")
            return real(cwd, *a, **k)
        self.assertTrue(train._merge_in(wt, briefs[tids[0]], self.git("rev-parse", "foreman/lane1"), log, kept={}, p=p))
        with mock.patch.object(train, "_union_proof", return_value="failing t.A"), \
                mock.patch.object(train, "_git", side_effect=git):
            with self.assertRaises(train._Lost):
                train._merge_in(wt, briefs[tids[1]], self.git("rev-parse", "foreman/lane2"), log, kept={}, p=p)
        self.assertEqual(log, [], "no lane was logged as left out")

    def test_the_proof_of_a_lib_union_is_green_only_when_its_affected_tests_ran_and_passed(self):
        self.assertEqual(self.proof(("true", ["t.py"], {self.LIB})), "")
        # T-5937 review: no test reaches the lib file (or no command names any): nothing to prove, so the union merges
        self.assertEqual(self.proof((None, [], {self.LIB})), "", "no command")
        self.assertEqual(self.proof(("true", [], {self.LIB})), "", "no tests")
        for name, args in {"no affected command": (RuntimeError("no affected-tests command"),),
                           "red": (("true", ["t.py"], set()), (1, "FAIL: test_a.A.test_it")),
                           "timeout": (("true", ["t.py"], set()), (124, "")),
                           "ran none": (("true", ["t.py"], set()), (5, ""))}.items():
            self.assertNotEqual(self.proof(*args), "", name)

    def test_a_same_line_clash_in_a_py_file_is_refused_before_any_run_and_says_why(self):
        """The up-front probe names a .py conflict that is no pure insertion at once; a pure insertion goes on."""
        from sampo import core as c
        self.based()
        a = self.lane(1, self.LIB, self.BASE.replace("return 0", "return 1"))
        self.commit(self.LIB, self.BASE.replace("return 0", "return 2"))
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        why = train._probe(p, self.repo, base, None, self.git("rev-parse", "foreman/lane1"), [], tests=False)
        self.assertIn(f"conflicts with the base: {self.LIB}", why)
        self.assertIn("not a pure insertion", why)
        r = self.train(a, check=False)
        self.assertIn(f"{a}: conflicts with the base: {self.LIB} (not a pure insertion", r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 0, "no gate run for it")

    def test_a_pure_insertion_clash_with_the_base_is_not_refused_up_front(self):
        from sampo import core as c
        self.based()
        self.lane(1, self.LIB, self.BASE + self.fn("lane_one"))
        self.commit(self.LIB, self.BASE + self.fn("trunk_two", "2"))
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        self.assertEqual(train._probe(p, self.repo, base, None, self.git("rev-parse", "foreman/lane1"), [], tests=False), "")

    def test_a_non_compiling_or_repeating_clash_with_the_base_is_refused_up_front(self):
        from sampo import core as c
        self.based(self.LIB, "def f():\n    pass\n")
        self.lane(1, self.LIB, "def f():\n    pass\n    global x\n")  # the trunk's lines come first in the union
        self.commit(self.LIB, "def f():\n    pass\n    x = 1\n")
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        why = train._probe(p, self.repo, base, None, self.git("rev-parse", "foreman/lane1"), [], tests=False)
        self.assertIn(f"conflicts with the base: {self.LIB}", why)


class RedUnionProofCache(AffectedBase):
    """T-8049: _proved keeps a red union whose failing classes were named (it survived its rerun and the base check), so
    each rebuild of the same merged tree reuses it; a timeout, a run of no test or a bare exit code may be a busy
    machine's, so it is proved again. The fixture is InsertionUnionLib's, its helpers borrowed rather than re-run."""
    LIB = InsertionUnionLib.LIB
    BASE = InsertionUnionLib.BASE
    DOCTOR = InsertionUnionLib.DOCTOR
    fn = staticmethod(InsertionUnionLib.fn)
    commit = InsertionUnionLib.commit
    based = InsertionUnionLib.based

    def setUp(self):
        super().setUp()
        self.commit("plugin/tests/test_doctor.py", self.DOCTOR)

    def builds(self, why, n=2):
        """n builds of the same two-lane union in one scratch tree; returns how many times the proof ran and the logs."""
        from sampo import core as c
        self.based()
        tids = [self.lane(k, self.LIB, self.BASE + self.fn(f"lane_{k}", str(k))) for k in (1, 2)]
        p, wt = c.find_project(self.repo), os.path.join(self.tmp, "union-wt")
        self.git("worktree", "add", "-q", "--detach", wt, "HEAD")
        briefs = {b.id: b for b in c.load_briefs(p)}
        tips, start = [self.git("rev-parse", f"foreman/lane{k}") for k in (1, 2)], self.git("rev-parse", "HEAD")
        train._UNION_PROOFS.clear()
        calls, logs = [], []
        with mock.patch.object(train, "_union_proof", side_effect=lambda *a: calls.append(a[3]) or why):
            for _ in range(n):
                self.git("reset", "-q", "--hard", start, cwd=wt)
                log = []
                self.assertTrue(train._merge_in(wt, briefs[tids[0]], tips[0], log, kept={}, p=p))
                self.assertIsNone(train._merge_in(wt, briefs[tids[1]], tips[1], log, kept={}, p=p))
                logs.append(log)
        return calls, logs

    def test_a_named_class_red_is_proved_once_per_merged_tree(self):
        calls, logs = self.builds("failing t.A", n=2)
        self.assertEqual(len(calls), 1, "a red union naming its classes is proved once for the same merged tree")
        for log in logs:
            self.assertEqual(len(log), 1, "the lane is logged left out on every build")
            self.assertIn("failing t.A", log[0][1])

    def test_a_timeout_red_is_proved_again(self):
        calls, logs = self.builds("their tests timed out", n=2)
        self.assertEqual(len(calls), 2, "a timeout may be a busy machine's: it is proved again")
        for log in logs:
            self.assertIn("their tests timed out", log[0][1])

    def test_a_base_red_cannot_excuse_the_same_union_against_a_different_start_tree(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        old = self.git("rev-parse", "HEAD")
        self.based()
        fixed = self.git("rev-parse", "HEAD")
        self.commit(self.LIB, self.BASE + self.fn("merged"))
        wt = os.path.join(self.tmp, "union-wt")
        self.git("worktree", "add", "-q", "--detach", wt, "HEAD")
        with mock.patch.object(train, "_UNION_PROOFS", {}), \
                mock.patch.object(train, "_union_proof", side_effect=["", "failing test_x.A"]) as prove:
            self.assertEqual(train._proved(p, wt, old, [self.LIB]), "")
            self.assertEqual(train._proved(p, wt, fixed, [self.LIB]), "failing test_x.A")
            self.assertEqual(train._proved(p, wt, fixed, [self.LIB]), "failing test_x.A")
            self.assertEqual(prove.call_count, 2)


class ResolveUnionImports(unittest.TestCase):
    """T-6014: two lanes that each add an import line at the same spot, one of them the same line, were refused as a
    shared name (T-5736, T-5859 gave up on exactly that): the repeated import line is now kept once; a different import
    of the same name, an indented import and a name any other statement binds twice still refuse."""

    BASE = "import os\nimport sys\n\n\ndef f():\n    return 0\n"

    def union(self, ours, theirs, base=None):
        return train._insertion_union(ours.encode(), (base or self.BASE).encode(), theirs.encode())

    def test_the_same_import_both_lanes_added_is_kept_once(self):
        ours = self.BASE.replace("import sys\n", "import sys\nimport tempfile\nimport textwrap\n")
        theirs = self.BASE.replace("import sys\n", "import sys\nimport tempfile\nimport time\n")
        got = self.union(ours, theirs)
        self.assertIsNotNone(got)
        text = got.decode()
        for name in ("tempfile", "textwrap", "time"):
            self.assertEqual(text.count(f"import {name}\n"), 1, text)
        self.assertIn("def f():", text)

    def test_a_from_import_both_lanes_added_is_kept_once(self):
        ours = self.BASE.replace("import sys\n", "import sys\nfrom a import b\n")
        theirs = self.BASE.replace("import sys\n", "import sys\nfrom a import b\nfrom a import c\n")
        got = self.union(ours, theirs)
        self.assertIsNotNone(got)
        self.assertEqual(got.decode().count("from a import b\n"), 1)
        self.assertIn("from a import c\n", got.decode())

    def test_a_lane_whose_only_added_import_the_other_also_added_leaves_an_empty_block(self):
        """The dedupe empties one side's block (git still conflicts: one side added a second import beside it)."""
        one = self.BASE.replace("import os\n", "import os\nimport tempfile\n")
        two = self.BASE.replace("import os\n", "import os\nimport tempfile\nimport time\n")
        for ours, theirs in ((two, one), (one, two)):
            got = self.union(ours, theirs, self.BASE)
            self.assertIsNotNone(got)
            text = got.decode()
            self.assertEqual((text.count("import tempfile\n"), text.count("import time\n")), (1, 1), text)
            self.assertIn("def f():", text)

    def test_the_repeated_import_filter_keeps_every_other_line_of_the_block(self):
        mine = [b"import tempfile\n", b"import time\n"]
        other = [b"import tempfile\n", b"X = 1\n", b"import tempfile  # again\n"]
        self.assertEqual(train._without_repeated_imports(mine, other), [b"X = 1\n", b"import tempfile  # again\n"])
        self.assertEqual(train._without_repeated_imports(mine, [b"import tempfile\n"]), [])
        self.assertIs(train._without_repeated_imports([b"X = 1\n"], other), other)

    def test_two_lanes_adding_only_the_same_import_still_merge_clean(self):
        ours = self.BASE.replace("import sys\n", "import sys\nimport tempfile\n")
        self.assertIsNone(self.union(ours, ours))  # git's own merge is clean: no conflict for the union to resolve

    def test_a_different_import_of_the_same_name_still_refuses(self):
        ours = self.BASE.replace("import sys\n", "import sys\nfrom a import b\n")
        theirs = self.BASE.replace("import sys\n", "import sys\nfrom c import b\n")
        self.assertIsNone(self.union(ours, theirs))

    def test_an_import_line_inside_a_string_is_not_deduped(self):
        base = 'import os\nDOC = """\n"""\n'
        ours = 'import os\nDOC = """\n"""\nX = """\nimport tempfile\n"""\n'
        theirs = 'import os\nDOC = """\n"""\nY = """\nimport tempfile\n"""\n'
        got = self.union(ours, theirs, base)
        if got is not None:  # both strings stay whole
            self.assertEqual(got.decode().count("import tempfile\n"), 2)

    def test_an_indented_import_both_lanes_added_still_refuses(self):
        base = "def f():\n    pass\n"
        ours = "def f():\n    pass\n    import tempfile\n"
        theirs = "def f():\n    pass\n    import tempfile\n    import time\n"
        self.assertIsNone(self.union(ours, theirs, base))


class BehindBase(PmCase):
    """T-5936: the behind verify of a merged head ran the whole suite (13,000 tests, 100% of the CPU for hours) after every
    merge. Now it runs the shape modules and only the classes cli.affected picks from the head's own change, and the whole
    suite once per sweep: when PM_SWEEP_S or PM_SWEEP_EVERY merged heads have passed since the last one. A partial verify is
    recorded `partial`: it never stands as a full run (sampo ship's pass list, a close's proof, the sentinel). Over a fake
    map and stand-ins for the runners: run.py writes `full` (and its argv) to the mark, the shape pass `shape`, the affected
    template `part` and the module names it was given."""
    MAP = {"tests": {"plugin/tests/test_a.py": ["plugin/lib/sampo/a.py"], "plugin/tests/test_b.py": ["plugin/lib/sampo/b.py"]},
           "gates": [], "pairs": {}, "broke": {}}
    RUNNER = "import os, sys\nwith open(os.environ['PM_MARK'], 'a') as f:\n    f.write(' '.join(['full'] + sys.argv[1:]) + '\\n')\n" \
             "if os.environ.get('PM_FAIL'):\n    print('FAIL: t (test_a.A.t)')\n    sys.exit(1)\n"

    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_SHAPE=f"echo shape >> {self.mark}", PM_MARK=self.mark)
        for rel, text in {"plugin/tests/run.py": self.RUNNER, "plugin/tests/test_a.py": "a\n", "plugin/tests/test_b.py": "b\n",
                          "plugin/lib/sampo/a.py": "a\n", "plugin/lib/sampo/b.py": "b\n", "notes/readme.txt": "n\n"}.items():
            os.makedirs(os.path.dirname(os.path.join(self.repo, rel)), exist_ok=True)
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "suite")
        self.template("echo part {names} >> $PM_MARK")  # $PM_MARK, not the path: cli.affected reads a word that is a file as the runner
        load =mock.patch.object(smap, "load", return_value=self.MAP)
        load.start()
        self.addCleanup(load.stop)
        self.n = 0

    def template(self, cmd):
        self.fm("check", "affected", cmd)

    def head(self, rel):
        """A lane that appends a line to rel, merged on trunk with a --no-ff merge and recorded pending: the merged head."""
        self.n += 1
        self.git("checkout", "-qb", f"b-h{self.n}", self.trunk)
        with open(os.path.join(self.repo, rel), "a") as f:
            f.write(f"{self.n}\n")
        self.git("add", "-A")
        self.git("commit", "-qm", f"h{self.n}")
        self.git("checkout", "-q", self.trunk)
        return self.merge(f"h{self.n}", self.task())

    def verify(self):
        """pm_run over what is pending; what ran, in order (the mark is cleared for the next one)."""
        slanes.pm_run(self.p, self.repo)
        ran = self.ran()
        if os.path.exists(self.mark):
            os.remove(self.mark)
        return ran

    def swept(self):
        """The first head is the sweep (no record of one: due); the next ones are the test's."""
        self.head("plugin/lib/sampo/a.py")
        self.assertEqual(self.verify(), ["shape", "full"], "the first head runs the whole suite")

    def sweep_state(self):
        with open(os.path.join(slanes._pm_dir(self.p), ".sweep")) as f:
            return json.load(f)


class BehindAffected(BehindBase):
    """T-5936: what the behind verify runs (BehindBase's fixture)."""

    def test_behind_affected_a_head_that_changes_one_module_runs_its_classes_and_the_shape_pass_only(self):
        self.swept()
        sha = self.head("plugin/lib/sampo/b.py")
        self.assertEqual(self.verify(), ["shape", "part", "test_b"], "test_a, which reaches nothing b.py has, does not run")
        r = self.rec(sha)
        self.assertEqual((r["state"], r.get("partial")), ("green", True))

    def test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run(self):
        self.swept()
        runs = [self.verify() if self.head("plugin/lib/sampo/a.py") else None for _ in range(10)]
        self.assertEqual(runs[:9], [["shape", "part", "test_a"]] * 9, "heads 2 to 10 run what they reach")
        self.assertEqual(runs[9], ["shape", "full"], "the 11th head: ten have passed since the last full run")
        self.assertEqual(self.head("plugin/lib/sampo/a.py") and self.verify(), ["shape", "part", "test_a"], "and the count starts over")

    def test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached(self):
        # round 2 (HIGH): a sweep that recorded no pass left ship no fully verified commit: it ran its own suite.
        # T-6565: a sweep runs cached (~11k CPU s each uncached); the first, then the daily or 20th run, drops the cache
        self.swept()
        self.assertEqual(len(slanes.pm_full_passes(self.p)), 1)
        self.assertNotIn("cached", slanes.pm_full_passes(self.p)[0], "no uncached run on record: the first sweep is one")
        for rounds in (2, 3):
            for _ in range(9):
                self.head("plugin/lib/sampo/a.py")
                self.assertEqual(self.verify(), ["shape", "part", "test_a"])
                self.assertEqual(len(slanes.pm_full_passes(self.p)), rounds - 1, "a partial verify adds no pass")
            sha = self.head("plugin/lib/sampo/a.py")
            self.assertEqual(self.verify(), ["shape", "full"])
            passes = slanes.pm_full_passes(self.p)
            self.assertEqual(len(passes), rounds, "the sweep (the 11th head, the 21st) is a pass ship can push")
            self.assertEqual(passes[-1]["sha"], sha)
            self.assertTrue(passes[-1].get("cached"), "a sweep with the uncached run not due runs SAMPO_CACHE_FULL=1")
            self.assertFalse(self.rec(sha).get("uncached"))

    def test_behind_affected_a_sweep_with_the_uncached_run_due_runs_without_the_cache(self):
        self.swept()
        for _ in range(9):
            self.head("plugin/lib/sampo/a.py")
            self.verify()
        with open(os.path.join(slanes._pm_dir(self.p), ".uncached"), "w") as f:
            json.dump({"t": 0, "k": 0}, f)  # the last uncached run a day ago
        sha = self.head("plugin/lib/sampo/a.py")
        seen = []
        real = c.run_command
        with mock.patch.object(c, "run_command", side_effect=lambda wt, cmd, *a, **k: seen.append(cmd) or real(wt, cmd, *a, **k)):
            self.assertEqual(self.verify(), ["shape", "full"])
        self.assertIn("python3 plugin/tests/run.py", seen)
        self.assertFalse([x for x in seen if "SAMPO_CACHE_FULL" in x], "the due run drops the cache")
        self.assertNotIn("cached", slanes.pm_full_passes(self.p)[-1])
        self.assertTrue(self.rec(sha).get("uncached"))

    def test_behind_affected_a_partial_green_is_logged_partial_and_a_sweeps_is_not(self):
        self.swept()
        self.head("plugin/lib/sampo/b.py")
        self.verify()
        done = [e["data"] for e in c.ledger_tail(self.p, 500) if e.get("event") == "lane_verified"]
        self.assertEqual([bool(d.get("partial")) for d in done], [False, True], "the sentinel reads the sweep as a full run only")

    def test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green(self):
        self.swept()
        for _ in range(9):
            self.head("plugin/lib/sampo/a.py")
            self.verify()
        self.assertEqual(self.sweep_state()["k"], 9)
        self.assertTrue(slanes._pm_sweep_due(self.p, 5), "ten heads: due")
        self.assertEqual(self.sweep_state()["k"], 9, "asking restarts nothing: a sweep that does not go green is due again")
        passes = len(slanes.pm_full_passes(self.p))
        shas = [self.head("plugin/lib/sampo/a.py"), self.head("plugin/lib/sampo/b.py")]
        self.assertEqual(self.verify(), ["shape", "full"], "two pending heads, a sweep due: one probe, the whole suite at HEAD")
        self.assertEqual(self.sweep_state()["k"], 0, "the probe's green full run restarted the counts")
        self.assertEqual(len(slanes.pm_full_passes(self.p)), passes + 1, "an uncached pass of HEAD for ship")
        for sha in shas:
            self.assertFalse(self.rec(sha).get("partial"))

    def test_behind_affected_a_requeued_merges_full_run_is_no_pass_so_it_leaves_the_sweep_counts(self):
        self.swept()
        for _ in range(4):
            self.head("plugin/lib/sampo/a.py")
            self.verify()
        self.assertEqual(self.sweep_state()["k"], 4)
        passes = len(slanes.pm_full_passes(self.p))
        sha = self.head("plugin/lib/sampo/a.py")
        slanes.pm_set(self.p, sha, after_reverts=[sha])
        self.assertEqual(self.verify(), ["shape", "full"], "a requeued merge runs the whole suite")
        self.assertEqual(len(slanes.pm_full_passes(self.p)), passes, "another tree: no pass for ship")
        self.assertEqual(self.sweep_state()["k"], 4, "and no pass, so the counts are not reset")

    def test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again(self):
        # round 3: a sweep that ends flaky records no pm_full_pass; resetting left ship no new commit for 10 heads
        self.swept()
        for _ in range(9):
            self.head("plugin/lib/sampo/a.py")
            self.verify()
        passes = len(slanes.pm_full_passes(self.p))
        self.env(PM_FAIL="1", FM_POSTMERGE_RERUN="exit 0")  # the whole suite red on test_a.A, green alone
        sha = self.head("plugin/lib/sampo/b.py")
        self.assertEqual(self.verify(), ["shape", "full"], "the 11th head: the sweep")
        r = self.rec(sha)
        self.assertEqual((r["state"], r.get("flaky")), ("green", ["test_a.A"]), "excused as flaky")
        self.assertEqual(len(slanes.pm_full_passes(self.p)), passes, "an excused run is no pass")
        self.assertTrue(slanes._pm_sweep_due(self.p, 1), "so the counts stay due")
        self.env(PM_FAIL="")
        nxt = self.head("plugin/lib/sampo/b.py")
        self.assertEqual(self.verify(), ["shape", "full"], "the next head sweeps again")
        self.assertEqual(len(slanes.pm_full_passes(self.p)), passes + 1)
        self.assertEqual(slanes.pm_full_passes(self.p)[-1]["sha"], nxt)
        self.assertEqual(self.sweep_state()["k"], 0)

    def test_behind_affected_three_hours_since_the_last_full_run_make_the_next_head_a_full_run(self):
        self.swept()
        st = self.sweep_state()
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), ".sweep"), json.dumps({**st, "t": st["t"] - 3 * 3600 - 5}))
        self.head("plugin/lib/sampo/a.py")
        self.assertEqual(self.verify(), ["shape", "full"])
        self.head("plugin/lib/sampo/a.py")
        self.assertEqual(self.verify(), ["shape", "part", "test_a"], "the sweep restarted the clock")

    def test_behind_affected_a_partial_verify_is_no_full_pass_for_ship_nor_proof_of_its_tree(self):
        self.swept()
        passes = slanes.pm_full_passes(self.p)
        self.assertEqual(len(passes), 1, "the sweep is the full pass sampo ship may push")
        sha = self.head("plugin/lib/sampo/b.py")
        self.verify()
        self.assertEqual(slanes.pm_full_passes(self.p), passes, "a partial verify adds none: ship keeps its fully verified commit")
        ctree = c.code_tree(self.repo, sha)
        self.assertIsNone(cli._pm_green_rec(self.p, ctree), "the partial record proves no full run on its tree")
        self.assertFalse(cli._pm_covers(self.p), "and the sentinel's full run is not skipped for it")
        self.assertEqual(self.rec(sha)["state"], "green")

    def test_behind_affected_a_head_no_test_reaches_runs_the_shape_pass_alone(self):
        self.swept()
        sha = self.head("notes/readme.txt")
        self.assertEqual(self.verify(), ["shape"])
        self.assertEqual((self.rec(sha)["state"], self.rec(sha).get("partial")), ("green", True))

    def test_behind_affected_no_affected_command_or_a_failing_selection_runs_the_whole_suite(self):
        self.swept()
        self.head("plugin/lib/sampo/a.py")
        with mock.patch.object(cli, "affected", side_effect=RuntimeError("no map")):
            self.assertEqual(self.verify(), ["shape", "full"])
        sha = self.head("plugin/lib/sampo/a.py")
        self.assertEqual(self.verify(), ["shape", "part", "test_a"], "a head that fell back to full counted as a sweep")
        self.assertTrue(self.rec(sha).get("partial"))

    def test_behind_affected_an_own_verify_command_is_never_narrowed(self):
        self.swept()
        self.env(FM_POSTMERGE_CMD=f"echo whole >> {self.mark}")
        self.head("plugin/lib/sampo/a.py")
        self.assertEqual(self.verify(), ["shape", "whole"], "the operator's command is the suite: cli.affected's template is not it")

    def test_behind_affected_several_pending_heads_are_covered_by_one_partial_probe_marked_partial(self):
        self.swept()
        a, b = self.head("plugin/lib/sampo/a.py"), self.head("plugin/lib/sampo/b.py")
        self.assertEqual(self.verify(), ["shape", "part", "test_a", "test_b"], "one probe of the range, both modules")
        for sha in (a, b):
            r = self.rec(sha)
            self.assertEqual((r["state"], r.get("partial"), r.get("narrowed")), ("green", True, False))
        self.assertIsNone(cli._pm_green_rec(self.p, c.code_tree(self.repo, b)))

    def test_behind_affected_a_red_affected_class_is_judged_and_kept_as_a_full_run_red_is(self):
        self.swept()
        self.template("echo part {names} >> $PM_MARK; echo 'FAIL: t (test_a.A.t)'; exit 1")
        self.env(FM_POSTMERGE_RERUN="exit 1")
        sha = self.head("plugin/lib/sampo/a.py")
        self.verify()
        r = self.rec(sha)
        self.assertEqual(r["state"], "kept")
        self.assertEqual(r.get("classes"), ["test_a.A"])
        self.assertTrue(r.get("partial"))

    def test_behind_affected_a_timed_out_sweep_is_a_sweep_again_on_its_retry(self):
        self.swept()
        sha = self.head("plugin/lib/sampo/a.py")
        slanes.pm_set(self.p, sha, sweep=True)
        self.assertEqual(self.verify(), ["shape", "full"], "a record that was to be a full run stays one")
        self.assertFalse(self.rec(sha).get("partial"))


class BehindKnownRed(BehindBase):
    """T-5982: the live train runs no gate of its own, so the behind run is where a lane's own criterion meets the merged
    head. 2026-11-22 15:01: `test_lane_land -k stale` (a lane's own criterion) went red on trunk because no map link and no
    run-cache class tied that module to the lane's diff, and the partial run never named it. The modules a landed lane's
    criteria name now always run, whole, beside what its change reaches."""

    def own_head(self, rel, ac):
        """A merge of a lane (touching rel) whose one criterion is `ac`'s command, recorded pending."""
        tid = json.JSONDecoder().raw_decode(self.fm("task", "new", "Own", "--type", "FEATURE", "--tier", "S", "--ac", ac,
                                                    "--step", f"see it pass: {ac}", "--json").stdout)[0]["id"]  # T-8612: it names its test
        self.n += 1
        self.git("checkout", "-qb", f"b-o{self.n}", self.trunk)
        with open(os.path.join(self.repo, rel), "a") as f:
            f.write(f"{self.n}\n")
        self.git("add", "-A")
        self.git("commit", "-qm", f"o{self.n}")
        self.git("checkout", "-q", self.trunk)
        return self.merge(f"o{self.n}", tid)

    def test_a_landed_lanes_own_criterion_module_runs_though_nothing_links_it_to_the_change(self):
        self.swept()
        sha = self.own_head("plugin/lib/sampo/b.py", "stale :: python3 plugin/tests/run.py test_a -k stale")
        self.assertEqual(self.verify(), ["shape", "part", "test_a", "test_b"],
                         "test_a is the criterion's own, run whole; test_b is what b.py reaches")
        self.assertEqual(self.rec(sha)["state"], "green")

    def test_a_red_in_the_criterions_module_holds_the_merge_not_the_suite_that_ignored_it(self):
        self.swept()
        self.env(PM_FAIL="1", FM_POSTMERGE_RERUN="exit 1")  # the class stays red alone: no flake
        self.template("echo part {names} >> $PM_MARK; echo 'FAIL: t (test_a.A.t)'; test -z \"$PM_FAIL\"")
        sha = self.own_head("plugin/lib/sampo/b.py", "stale :: python3 plugin/tests/run.py test_a -k stale")
        self.assertEqual(self.verify()[:3], ["shape", "part", "test_a"])
        self.assertNotEqual(self.rec(sha)["state"], "green", "the red the criterion's module shows is not passed over")

    def test_two_lanes_landed_together_each_green_alone_run_every_lanes_criterion_on_the_combined_head(self):
        """A live train lands two lanes in one batch: the one behind run judges the merged head of both, so lane a's
        criterion module (test_b, linked to nothing a touches) runs beside what lane b's change reaches; a red there
        holds the merge (not green)."""
        self.swept()
        self.env(PM_FAIL="1", FM_POSTMERGE_RERUN="exit 1")  # the class stays red alone: no flake
        self.template("echo part {names} >> $PM_MARK; echo 'FAIL: t (test_b.B.t)'; test -z \"$PM_FAIL\"")
        first = self.own_head("notes/readme.txt", "alone :: python3 plugin/tests/run.py test_b -k alone")
        second = self.own_head("plugin/lib/sampo/a.py", "other :: true")
        ran = self.verify()
        self.assertEqual(ran[:2], ["shape", "part"], ran)
        self.assertIn("test_b", ran[2:], "lane one's own criterion module runs on the combined head")
        for sha in (first, second):
            self.assertNotEqual(self.rec(sha)["state"], "green", f"{ran} {self.rec(first)} {self.rec(second)}")

    def test_a_criterion_that_names_no_test_module_adds_nothing(self):
        self.swept()
        self.own_head("plugin/lib/sampo/b.py", "ok :: true")
        self.assertEqual(self.verify(), ["shape", "part", "test_b"])

    def test_pm_own_files_names_the_modules_of_every_listed_task_once_and_skips_a_missing_brief(self):
        a = json.JSONDecoder().raw_decode(self.fm("task", "new", "A", "--type", "FEATURE", "--tier", "S", "--ac",
                                                  "a :: python3 plugin/tests/run.py test_a test_b -k x", "--step", "add x to test_a and test_b",  # T-13314: no class Cls in test_b, refused at ac add
                                                  "--json").stdout)[0]["id"]
        self.assertEqual(slanes._pm_own_files(self.p, [a, a, "T-9999999"]),
                         ["plugin/tests/test_a.py", "plugin/tests/test_b.py"])
        self.assertEqual(slanes._pm_own_files(self.p, ()), [])


class StandingShip(AcceptCase):
    """T-5938: `sampo ship auto on` is a standing publish grant: with no task holding one, the land's ship still runs, on
    a grant that is never spent; a task's own publish grant wins and is spent as before. Nothing here starts a process:
    the ship's command is stubbed, so no pid of a stub reaches os.kill."""
    SHIPPED = "shipped 1 commit to origin main at " + "ab" * 20 + " (the publish grant is spent)."

    def on(self, why="the user: keep pushing to main"):
        from sampo import core
        core.update_meta(self.p, standing_ship={"on": True, "by": "test-session", "why": why, "at": core.now()})

    def run_ship(self, keep=False, pushes=False):
        def child(argv, env=None, timeout=None):
            if pushes:  # T-6764: the ship's own push spends the task's grant (release._push_main -> _spend), not _ship
                from sampo import release
                release._spend(self.p, argv[-1], "ship")
            return 0, self.SHIPPED, ""
        with mock.patch.object(train, "_sampo", side_effect=child) as ran:
            got = train._ship(self.p, keep, self.repo)
        return got, ran

    def spent(self, tid):
        return "publish" not in (self.brief(tid).meta.get("allow") or [])

    def test_off_there_is_no_grant_and_no_ship(self):
        self.assertIsNone(train._grant_of(self.p))
        got, ran = self.run_ship()
        self.assertIsNone(got)
        ran.assert_not_called()

    def test_an_inline_ship_that_finds_a_ship_running_joins_it_no_longer_than_the_land_waits(self):
        """T-6887: the non-background _ship() waited up to 1800 s on a running detached ship; the land's bound applies
        (FOREMAN_LAND_SHIP_WAIT_S, default 0: not waited for), so the ship is named as not started and nothing sleeps."""
        self.on()
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_LAND_SHIP_WAIT_S", "SAMPO_LAND_SHIP_WAIT_S")}
        sleep_side, _ = sleep_of(train.__name__, "the inline ship waited for a running ship")
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(train, "_ship_alive", return_value={"pid": 4242}), \
                mock.patch.object(train, "_sampo", return_value=(0, self.SHIPPED, "")) as ran, \
                mock.patch.object(train.time, "sleep", side_effect=sleep_side):
            t0 = time.monotonic()
            got = train._ship(self.p, False, self.repo)
        self.assertLess(time.monotonic() - t0, 5, "the inline ship waited on the running ship")
        self.assertIn("4242", got[1])
        self.assertIn("not shipping beside it", got[1])
        ran.assert_not_called()

    def test_an_inline_ship_with_no_wait_does_not_say_it_is_waiting(self):  # review: "waiting up to 0s" misled
        """The default bound is 0: the inline ship says it is not waiting, not that it waits up to 0 s."""
        import io
        self.on()
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_LAND_SHIP_WAIT_S", "SAMPO_LAND_SHIP_WAIT_S")}
        err = io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(train, "_ship_alive", return_value={"pid": 4242}), \
                mock.patch("sys.stderr", err):
            train._ship(self.p, False, self.repo)
        self.assertNotIn("waiting up to", err.getvalue())
        self.assertIn("not waiting", err.getvalue())
        self.assertNotIn("=0", err.getvalue(), "unset is not '=0': the message names the default honestly")  # review T-8266

    def test_on_a_standing_grant_is_given_when_no_task_holds_one(self):
        from sampo import core
        self.on()
        g = train._grant_of(self.p)
        self.assertEqual(g.id, core.STANDING_SHIP)
        self.assertNotIn("publish", g.meta.get("allow") or [], "it is no task's grant: nothing for a spend to clear")

    def test_the_standing_grant_is_never_spent_by_a_ship_of_either_kind(self):
        from sampo import core, release
        self.on()
        for keep in (True, False):
            got, ran = self.run_ship(keep)
            self.assertEqual(got[0], core.STANDING_SHIP)
            self.assertEqual(ran.call_args[0][0], ["ship", "--task", core.STANDING_SHIP])
            self.assertEqual(train._grant_of(self.p).id, core.STANDING_SHIP, "still given after the ship")
        train._settle(self.p, core.STANDING_SHIP, 0, self.SHIPPED, {"final": True})
        train._settle(self.p, core.STANDING_SHIP, 0, self.SHIPPED, {"final": False, "land_pid": os.getpid()})
        self.assertFalse(train._give_back(self.p, core.STANDING_SHIP))
        release._spend(self.p, core.STANDING_SHIP, "test")  # the push's own spend: a no-op
        self.assertTrue(core.read_meta(self.p)["standing_ship"]["on"])
        self.assertEqual(train._grant_of(self.p).id, core.STANDING_SHIP)

    def test_the_ship_names_the_standing_grant_only_while_it_is_on(self):
        from sampo import core, release
        with self.assertRaises(Exception):
            release._named_grant(self.p, core.STANDING_SHIP, land=True)
        self.on()
        self.assertEqual(release._named_grant(self.p, core.STANDING_SHIP, land=True).id, core.STANDING_SHIP)
        self.fm("ship", "auto", "off")
        with self.assertRaises(Exception):
            release._named_grant(self.p, core.STANDING_SHIP, land=True)

    def test_only_the_lands_own_ship_may_name_the_standing_grant(self):
        """Round 2: any caller naming it (an agent's `sampo ship --task standing-ship`) is refused: the grant is the land's."""
        from sampo import core, release
        self.on()
        with self.assertRaises(Exception) as e:
            release._named_grant(self.p, core.STANDING_SHIP)
        self.assertIn("land's own ship", str(e.exception))
        r = self.fm("ship", "--task", core.STANDING_SHIP, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("land's own ship", r.stderr + r.stdout)

    def test_a_standing_ship_takes_no_test_or_remote_override(self):
        from sampo import core
        self.on()
        for extra in (["--test", "true"], ["--remote", "/elsewhere"]):
            with self.subTest(extra=extra):
                r = self.fm("ship", "--task", core.STANDING_SHIP, *extra, env={core.LAND_SHIP_ENV: "land"}, check=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("takes no --test or --remote", r.stderr + r.stdout)
        r = self.fm("ship", "--task", core.STANDING_SHIP, env={core.LAND_SHIP_ENV: "land"}, check=False)
        self.assertNotIn("land's own ship", r.stderr + r.stdout, "the land's marker is honoured")
        self.assertNotIn("takes no --test", r.stderr + r.stdout)

    def test_the_lands_ship_carries_the_marker_for_the_standing_grant_alone(self):
        """In line and detached: the env the land gives its ship says the land runs it (a task's own grant needs none)."""
        import sys
        from sampo import core
        self.on()
        got, ran = self.run_ship(keep=False)
        self.assertEqual(ran.call_args.kwargs["env"].get(core.LAND_SHIP_ENV), "land")
        probe = [sys.executable, "-c", f"import os; print('marker=' + os.environ.get({core.LAND_SHIP_ENV!r}, 'none'))"]
        rc, out = train._ship_run(self.repo, core.STANDING_SHIP, "a" * 40, argv=probe)  # a real child: no stubbed pid
        self.assertEqual(rc, 0)
        self.assertIn("marker=land", out)
        rc, out = train._ship_run(self.repo, "T-1", "a" * 40, argv=probe)
        self.assertIn("marker=none", out)
        b = self.brief(self.a_lane(1))
        b.meta["allow"] = ["publish"]
        core.save_brief(self.p, b)
        got, ran = self.run_ship(keep=False)
        self.assertEqual(got[0], b.id)
        self.assertNotIn(core.LAND_SHIP_ENV, ran.call_args.kwargs.get("env") or {})

    def test_the_marker_is_taken_in_both_spellings_and_never_reaches_a_task_grants_ship_in_line(self):
        """T-5938 review: FOREMAN_ and its SAMPO_ mirror. release.ship pops both (the short-circuit popped one); the in-line
        ship hands a task's grant's ship neither."""
        from sampo import core, release
        both = {core.LAND_SHIP_ENV: "land", "SAMPO_" + core.LAND_SHIP_ENV.partition("_")[2]: "land"}
        # T-8835: release._land_marker pops the FOREMAN_ name only, because core.mirror_env (run at import) moves a SAMPO_
        # name to it; the test runs that mirror on the same environment the process would have had
        with mock.patch.dict(os.environ, both):
            core.mirror_env(os.environ)
            self.assertTrue(release._land_marker())
            self.assertFalse([k for k in both if k in os.environ], "both spellings are gone from the ship's own env")
            self.assertFalse(release._land_marker())
        with mock.patch.dict(os.environ, {"SAMPO_" + core.LAND_SHIP_ENV.partition("_")[2]: "land"}):
            core.mirror_env(os.environ)
            self.assertTrue(release._land_marker(), "the SAMPO_ spelling alone is the marker too")
        b = self.brief(self.a_lane(1))
        b.meta["allow"] = ["publish"]
        core.save_brief(self.p, b)
        with mock.patch.dict(os.environ, both):
            core.mirror_env(os.environ)  # T-8835: the import-time mirror, as in a real process
            got, ran = self.run_ship(keep=False)
        self.assertEqual(got[0], b.id)
        sent = ran.call_args.kwargs.get("env") or {}
        self.assertFalse([k for k in both if k in sent], "a task grant's ship carries no marker: " + str(sent.keys() & both.keys()))

    def test_auto_is_the_subcommand_only_for_exactly_auto_on_off_or_status(self):
        """Round 2: a branch named auto still ships."""
        import types
        from sampo import cli, core, release
        for commits, is_auto in ((["auto", "on"], True), (["auto", "off"], True), (["auto", "status"], True),
                                 (["auto"], False), (["auto", "x"], False), (["auto", "on", "extra"], False),
                                 (["x", "auto", "on"], False), ([], False)):
            with self.subTest(commits=commits), mock.patch.object(cli, "cmd_ship_auto") as auto, \
                    mock.patch.object(release, "ship") as ship, mock.patch.object(cli, "resolve", return_value=self.p), \
                    mock.patch.object(core, "ship_pause", return_value=None):  # a real project: the ship takes the land lock in its folder
                release.cmd_ship(types.SimpleNamespace(commits=commits, why=None))
                self.assertEqual((auto.called, ship.called), (is_auto, not is_auto))

    def say(self, text, session="s-1"):
        """The user's prompt as the prompt hook records it: a signed ledger event (the existing record of their words)."""
        from sampo import core
        core.log_event(self.p, "prompt", data={"text": text, "mode": "default", "headless": False}, session=session,
                       seal=core.prompt_sealer()[0])

    def test_a_prompt_with_no_flag_is_a_quote_only_when_it_was_logged_before_the_hook_wrote_one(self):
        """T-5938 review: the old shape (no `headless`) is accepted for a prompt older than PROMPT_FLAG_FROM alone: a
        flag-less prompt logged now (an older plugin copy, a hand-built call) is no quote, signed or not."""
        from sampo import core
        core.log_event(self.p, "prompt", data={"text": self.QUOTE, "mode": "default"}, session="s-1", seal=core.prompt_sealer()[0])
        self.assertTrue(self.ship_auto("on", why=self.QUOTE)[0])
        self.assertIsNone(core.standing_ship(self.p))
        with mock.patch.object(core, "PROMPT_FLAG_FROM", "2999-01-01T00:00:00Z"):  # as if the event predates the change
            err, _ = self.ship_auto("on", why=self.QUOTE)
        self.assertEqual(err, "")
        self.assertTrue(core.standing_ship(self.p))

    QUOTE = "make sure to keep pushing to main"

    def ship_auto(self, *words, why=None, p=None):
        """`sampo ship auto WORDS --why WHY` run in this process (the signed prompts are verified under this test's own key
        file, which a child process never has): (the refusal's text or "", what it printed)."""
        import argparse
        import contextlib
        from sampo import cli
        buf = io.StringIO()
        args = argparse.Namespace(commits=["auto", *words], why=why, json=False, project=None)
        with mock.patch.object(cli, "resolve", return_value=p or self.p), contextlib.redirect_stdout(buf):
            try:
                cli.cmd_ship_auto(args)
                return "", buf.getvalue()
            except cli.UsageError as e:
                return str(e), buf.getvalue()

    def test_on_needs_a_verbatim_quote_of_the_users_words_and_keeps_it(self):
        from sampo import core
        for why in (None, "keep pushing to main now", "make sure to keep pushing to main"):  # none; not said; not said
            with self.subTest(why=why):
                err, _ = self.ship_auto("on", why=why)
                self.assertIn("--why", err)
                self.assertIsNone(core.standing_ship(self.p))
        self.assertIn("prompt", err, "it names where it looked: the prompts on the ledger")
        self.say("should we keep pushing to main?")  # a real question is no ask, nor a quote (T-6359: a polite one is)
        self.assertTrue(self.ship_auto("on", why="should we keep pushing to main")[0])
        self.assertIsNone(core.standing_ship(self.p))
        self.say("please make sure to keep pushing to main")
        for why in ("keep pushing", "the user said hi there friend"):  # under four words; not in their words
            self.assertTrue(self.ship_auto("on", why=why)[0], why)
        err, _ = self.ship_auto("on", why="make sure  to keep pushing to main")
        self.assertEqual(err, "")  # whitespace and case don't matter, the words do
        self.assertEqual(core.standing_ship(self.p)["why"], "make sure to keep pushing to main")
        self.assertTrue(core.standing_ship(self.p)["by"])

    def test_the_quote_must_be_about_the_push_not_any_four_words_the_user_said(self):
        from sampo import core
        self.say("please make sure to keep pushing to main")
        self.assertTrue(self.ship_auto("on", why="please make sure")[0])
        self.assertIsNone(core.standing_ship(self.p))

    def test_an_earlier_phrase_with_push_or_main_in_it_is_no_keep_pushing_ask(self):
        """Round 3: the quote is found in a prompt that itself asks to keep main pushed, not in any prompt that holds the words."""
        from sampo import core
        for said in ("what does the push to main do for this task", "we should not push to main yet, ok", "never keep pushing to main",
                     "is it fine to keep pushing to main?", "keep pushing to main branches only"):
            self.say(said)
            for why in (said.rstrip("?"), "push to main for this task", "keep pushing to main", "to main yet, ok"):
                self.assertTrue(self.ship_auto("on", why=why)[0], (said, why))
        self.assertIsNone(core.standing_ship(self.p))

    def test_a_prompt_the_lane_pilot_sent_is_no_quote(self):
        from sampo import core
        core.log_event(self.p, "prompt", data={"text": "keep pushing to main", "mode": "default", "headless": True},
                       session="s-9", seal=core.prompt_sealer()[0])
        self.assertTrue(self.ship_auto("on", why="keep pushing to main")[0])
        self.assertIsNone(core.standing_ship(self.p))

    def test_a_quote_from_a_machine_text_or_an_unsigned_line_is_no_quote(self):
        from sampo import core
        core.log_event(self.p, "prompt", data={"text": "please always " + self.QUOTE}, session="s-1")  # no seal: not genuine
        self.assertTrue(self.ship_auto("on", why=self.QUOTE)[0])
        self.assertIsNone(core.standing_ship(self.p))

    def test_why_is_refused_on_anything_but_auto_on(self):
        self.say(self.QUOTE)
        for args in (["ship", "auto", "off"], ["ship", "auto", "status"], ["ship"], ["ship", "HEAD"], ["ship", "--check"]):
            with self.subTest(args=args):
                r = self.fm(*args, "--why", self.QUOTE, check=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("--why is for", r.stderr + r.stdout)

    def test_on_and_off_are_refused_in_a_lane_and_for_the_headless_pilot(self):
        from sampo import core
        self.say(self.QUOTE)
        self.a_lane(1)
        lane = os.path.join(self.tmp, "lane1")
        lane_p = core.find_project(lane, create=False)
        self.assertTrue(getattr(lane_p, "lane", None), "the lane's own project says it is a lane")
        err, _ = self.ship_auto("on", why=self.QUOTE, p=lane_p)
        self.assertIn("main checkout", err)
        with mock.patch.dict(os.environ, {"FOREMAN_PILOT_HEADLESS": "1"}):
            err, _ = self.ship_auto("on", why=self.QUOTE)
        self.assertIn("main checkout", err)
        self.assertIsNone(core.standing_ship(self.p))
        self.assertEqual(self.ship_auto("on", why=self.QUOTE)[0], "", "the main session may")
        self.assertIn("main checkout", self.ship_auto("off", p=lane_p)[0], "round 3: off is the main session's too")
        with mock.patch.dict(os.environ, {"FOREMAN_PILOT_HEADLESS": "1"}):
            self.assertIn("main checkout", self.ship_auto("off")[0])
        self.assertTrue(core.standing_ship(self.p), "still on: a lane's off did nothing")
        self.assertEqual(self.ship_auto("status", p=lane_p)[0], "", "status stays open to any session")
        self.assertEqual(self.ship_auto("off")[0], "", "the main session may")

    def test_the_prompt_hook_turns_it_on_from_plain_words(self):
        """1c: 'keep pushing to main' in the user's own short sentence, like the other plain-word verbs."""
        for words in ("keep pushing to main", "Keep main pushed.", "please keep shipping to main",
                      "and can you make sure to keep pushing to main?"):  # T-6359: a polite ask counts
            self.assertEqual((self.find_ship_verb(words) or {}).get("on"), True, words)
        for words in ("don't keep pushing to main", "should we keep pushing to main?", "keep pushing to main branches only",
                      "keep pushing to main if CI is green", "do not keep main pushed", "set the budget to unlimited",
                      "```keep pushing to main```"):
            self.assertIsNone(self.find_ship_verb(words), words)

    def find_ship_verb(self, words):
        from sampo import userwords
        for v, args in userwords.find(words):
            if v.name == "standing-ship":
                return args
        return None

    def test_the_hook_verb_records_the_users_words_as_the_quote(self):
        from sampo import core, userwords
        self.say("keep pushing to main")
        lines = userwords.apply(self.p, "keep pushing to main", session="s-1")
        self.assertTrue(any("standing ship" in x for x in lines), lines)
        rec = core.standing_ship(self.p)
        self.assertEqual(rec["why"], "keep pushing to main")
        self.assertIn("prompt hook", rec["by"])

    def test_a_tasks_own_grant_wins_and_is_spent_as_today(self):
        self.on()
        tid = self.a_lane(1)
        b = self.brief(tid)
        b.meta["allow"] = ["publish"]
        from sampo import core
        core.save_brief(self.p, b)
        self.assertEqual(train._grant_of(self.p).id, tid)

        pushes = []

        def pushed(argv, **kw):  # T-5308/T-6764: a push spends the grant itself (release._push_main), not the ship's wrapper
            from sampo import release
            with mock.patch.object(release, "_git", return_value=mock.Mock(stdout="")) as git:  # the push itself is stubbed
                release._push_main(self.p, argv[2], "ab" * 20, "origin", "fm ship")
            pushes.append(git.call_args[0][1:])
            return 0, self.SHIPPED, ""
        with mock.patch.object(train, "_sampo", side_effect=pushed) as ran:
            got = train._ship(self.p, False, self.repo)
        self.assertEqual(pushes, [("push", "-q", "origin", "ab" * 20 + ":refs/heads/main")], "the spend is followed by the push")
        self.assertEqual(got[0], tid)
        self.assertEqual(ran.call_args[0][0], ["ship", "--task", tid])
        self.assertTrue(self.spent(tid), "the task's own grant is spent by its last ship")
        self.assertEqual(train._grant_of(self.p).id, core.STANDING_SHIP, "the task's grant is gone: the standing one remains")

    def test_cli_on_records_who_and_why_and_off_and_status_follow(self):
        from sampo import core
        self.say("please keep pushing to main now")
        err, text = self.ship_auto("on", why="keep pushing to main")
        self.assertEqual(err, "")
        self.assertIn("on", text)
        rec = core.read_meta(self.p)["standing_ship"]
        self.assertTrue(rec["on"])
        self.assertEqual(rec["why"], "keep pushing to main")
        self.assertTrue(rec["by"] and rec["at"])
        self.assertIn("keep pushing to main", self.ship_auto("status")[1])
        self.ship_auto("off")
        self.assertIsNone(train._grant_of(self.p))
        self.assertIn("off", self.ship_auto("status")[1])


class SlimGate(TrainCase):
    """T-5935: the live front gate does only what the train's changed files call for: the hook bench runs when a lane
    changes a file the hooks load, the repo-shape run takes the classes whose inputs changed, the base bench runs once
    per base, and each land_train event says where its seconds went."""

    def hook_map(self, *files):
        from sampo import core as c
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "hook-modules.json"), "w", encoding="utf-8") as f:
            json.dump({"sha": self.git("rev-parse", "HEAD"), "map": {"Stop": list(files)}}, f)
        return p

    def timed(self, p, name, text="x = 1\n"):
        """(the rows _live_timing gave, the files the self-change gate was asked about) for a commit that adds `name`."""
        from sampo import selfgate
        base = self.git("rev-parse", "HEAD")
        os.makedirs(os.path.dirname(os.path.join(self.repo, name)), exist_ok=True)
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        self.git("add", name)
        self.git("commit", "-qm", f"change {name}")
        calls, self.quick = [], []  # the gate asked with its bench / without it (timing=False)
        with mock.patch.object(selfgate, "gate", lambda *a, **k: (calls if k.get("timing", True) else self.quick).append(a[4]) or []):
            rows = train._live_timing(p, self.repo, self.repo, base)
        return rows, calls

    def test_slim_a_train_that_touches_no_hook_loaded_file_runs_no_bench(self):
        mapped = "plugin/lib/sampo/core.py"
        p = self.hook_map(mapped)
        for name, called in (("docs/board.md", False), ("plugin/web/page.js", False),
                             ("plugin/lib/sampo/unloaded.py", False), (mapped, True)):
            rows, calls = self.timed(p, name)
            self.assertEqual(bool(calls), called, f"{name}: the self-change gate (and its bench) ran: {calls}")
            self.assertEqual(rows, [])
            self.assertEqual(bool(self.quick), name.startswith("plugin/") and not called,
                             f"{name}: a skipped bench still ran the footprint and verb rows on a plugin change: {self.quick}")

    def test_slim_two_lanes_each_under_the_footprint_ratchet_are_held_when_the_merged_tree_crosses_it(self):
        from sampo import selfgate
        os.makedirs(os.path.join(self.repo, "plugin", "lib"))
        with open(os.path.join(self.repo, "plugin", "lib", "fmguard.py"), "w") as f:
            f.write("x = 1\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "a Sampo tree")
        p = self.hook_map("plugin/lib/sampo/core.py")  # the bench is skipped: neither new file is one a hook loads
        base = self.git("rev-parse", "HEAD")
        for name in ("plugin/web/a.js", "plugin/web/b.js"):  # two lanes, each +1.5% alone (under the 2% ratchet)
            os.makedirs(os.path.join(self.repo, os.path.dirname(name)), exist_ok=True)
            with open(os.path.join(self.repo, name), "w") as f:
                f.write("1\n")
        self.git("add", "plugin")
        self.git("commit", "-qm", "both lanes merged")
        sizes = iter([{"rules chars": 1000}, {"rules chars": 1030}])  # base, then the merged tree: +3%
        with mock.patch.object(selfgate, "_footprint", lambda *a: next(sizes)), \
                mock.patch.object(selfgate, "_corpus", lambda: []), mock.patch.object(selfgate, "_verdicts", lambda *a: []), \
                mock.patch.object(selfgate, "_paired", side_effect=AssertionError("the bench ran")):
            rows = train._live_timing(p, self.repo, self.repo, base)
        self.assertEqual(len(rows), 1, rows)
        self.assertTrue(rows[0].startswith("footprint rules chars 1000 -> 1030"), rows)
        from sampo import core as c
        self.assertTrue(c.read_meta(p).get(train.LIVE_TIMING_HOLD), "the next land judges each lane")

    def test_slim_with_no_hook_map_a_docs_only_train_runs_no_bench_but_a_plugin_file_does(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        self.assertFalse(self.timed(p, "docs/board.md")[1])
        self.assertTrue(self.timed(p, "plugin/lib/sampo/unknown.py")[1], "an unknown map times as before")

    def test_slim_a_skipped_bench_is_logged_and_clears_a_standing_timing_hold(self):
        from sampo import core as c
        p = self.hook_map("plugin/lib/sampo/core.py")
        c.update_meta(p, **{train.LIVE_TIMING_HOLD: "old"})
        self.timed(p, "docs/board.md")
        self.assertFalse(c.read_meta(p).get(train.LIVE_TIMING_HOLD))
        self.assertTrue(c.ledger_tail(p, 50, ["live_timing_skipped"]))

    def test_slim_only_the_shape_classes_whose_inputs_changed_run(self):
        # test_rename_scan git-greps the whole repo for the old namespace: it runs for every narrowed train
        self.assertEqual(train.shape_classes(["docs/board.md", "research/x.md"]), ["test_rename_scan"])
        self.assertEqual(train.shape_classes(["docs/map/ops-1.md"]), ["test_docs", "test_rename_scan"])
        self.assertEqual(train.shape_classes(["CHANGELOG.md", "docs/board.md"]), ["test_docs", "test_rename_scan"])
        self.assertEqual(train.shape_classes(["research/models/frozen.json"]), ["test_docs", "test_rename_scan"],
                         "the site build reads the frozen models")
        self.assertIsNone(train.shape_classes(["MASTER.md"]), "test_rename_scan scans the front docs too")
        self.assertIsNone(train.shape_classes(["docs/board.md", "bench/a.txt"]), "a file no rule knows may reach any class")
        self.assertIsNone(train.shape_classes(["plugin/lib/sampo/x.py"]), "the plugin is every class's input")
        self.assertIsNone(train.shape_classes(["docs/board.md", "plugin/tests/test_a.py"]))
        self.assertIsNone(train.shape_classes([]), "no file list: every class, as before")
        self.assertIsNone(train.shape_classes(None))

    def test_slim_live_shape_runs_no_class_for_docs_and_the_subset_for_a_map_page(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        ran = []

        def shape_run(wt, wall=None, classes=None, priority=False, tests=None):
            ran.append(classes)
            return "green", ""
        with mock.patch.object(train, "_shape_tree", lambda wt: True), mock.patch.object(train, "_shape_run", shape_run):
            self.assertEqual(train._live_shape(self.repo, p, self.repo, "b", files=["docs/board.md"]).verdict, "green")
            self.assertEqual(ran, ["test_rename_scan"], "a docs-only train still runs the old-namespace grep, nothing else")
            train._live_shape(self.repo, p, self.repo, "b", files=["docs/map/ops-1.md"])
            self.assertEqual(ran[1:], ["test_docs, test_rename_scan"])
            train._live_shape(self.repo, p, self.repo, "b", files=["plugin/lib/sampo/x.py"])
            train._live_shape(self.repo, p, self.repo, "b")
            self.assertEqual(ran[2:], [None, None], "a plugin change, or no list, runs the whole set")

    def test_slim_the_base_bench_runs_once_per_base(self):
        from sampo import selfgate
        benches = []
        slow = {"Stop": {"p95": 10.0, "cpu_p95": 10.0}}
        with mock.patch.object(selfgate, "_bench", lambda plugin: benches.append(plugin) or (slow, {})), \
                mock.patch.object(selfgate, "_load_pc", lambda: 0.5):
            cache = {}
            selfgate._paired("base", "head-1", cache)
            first = len(benches)
            self.assertEqual(first, 2 * selfgate.PAIRS, "the first train benches base and head")
            selfgate._paired("base", "head-2", cache)  # a second train on the same base: only the head again
            self.assertEqual(len(benches) - first, selfgate.PAIRS)
            self.assertEqual(benches.count("base"), selfgate.PAIRS, "the base's bench ran once")

    def test_slim_each_land_train_event_carries_per_phase_seconds(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        got = {"merged": ["T-1"], "left_out": [], "minutes": {},
               "phases": {"holds": 3.21, "smoke": 0.4, "shape": 12.0, "timing": 0.0}}
        train._train_times(p, "L-1", 1, got, {}, 20.0, closes=5.5)
        ev = c.ledger_tail(p, 50, ["land_train"])[-1]["data"]
        self.assertEqual(ev["phases"], {"holds": 3.2, "smoke": 0.4, "shape": 12.0, "timing": 0.0, "closes": 5.5})
        train._train_times(p, "L-1", 2, {"merged": ["T-2"], "left_out": [], "minutes": {}}, {}, 20.0)
        self.assertEqual(c.ledger_tail(p, 50, ["land_train"])[-1]["data"]["phases"],
                         {"holds": 0.0, "smoke": 0.0, "shape": 0.0, "timing": 0.0, "closes": 0.0},
                         "an old-shaped result still records every phase")

    def test_short_pipeline_stages_keep_seconds_in_the_speed_record_and_wait_estimate(self):
        from sampo import core as c
        p = c.find_project(self.repo)
        got = {"merged": ["T-1"], "minutes": {"gate": 0.0, "confirm": 0.0, "land": 0.0},
               "stage_s": {"gate": 1.04, "land": 2.8}}
        with mock.patch.object(train, "_lane_stages", return_value={"T-1": {}}):
            train._train_times(p, "L-1", 1, got, {}, 20.0)
        summary, live = c.ledger_tail(p, 2)
        self.assertEqual((summary["event"], live["event"], live["task"]), ("land_train", "lane_live", "T-1"))
        data = summary["data"]
        self.assertEqual(data["stages"], {"precheck": 0.0, "gate": 1.0, "land": 2.8})
        self.assertEqual((data["gate_s"], data["wait_s"]), (1.0, 19.0))
        self.assertEqual(data["lanes_stages"]["T-1"]["land"], 2.8)
        got["minutes"] = {"gate": 0.5, "confirm": 0.2, "land": 0.3}
        for prior in (None, {"gate": True, "land": -1}):
            got["stage_s"] = prior
            train._train_times(p, "L-1", 2, got, {}, 70.0)
            data = c.ledger_tail(p, 50, ["land_train"])[-1]["data"]
            self.assertEqual(data["stages"], {"precheck": 0.0, "gate": 42.0, "land": 18.0})

    def test_slim_a_live_train_hands_its_changed_files_to_the_shape_and_timing_phases(self):
        from sampo import core as c
        self.fm("lane", "mode", "live")
        tid = self.lane(1, "docs/board.md")
        p = c.find_project(self.repo)
        seen = {}

        def shape(wt, p=None, main=None, base=None, classes=None, files=None, own=(), lanes=0):
            seen.setdefault("shape", files)
            return train.ShapeVerdict("green")

        def timing(p, main, wt, base, files=None, told=None):
            seen.setdefault("timing", files)
            told.append("the lane pipeline's speed was not compared: a reason")
            return []
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "true", "FOREMAN_NO_BACKGROUND": "1"}), \
                mock.patch.object(train, "_live_shape", shape), mock.patch.object(train, "_live_timing", timing):
            got = train.train(p, self.repo, [tid])
        self.assertEqual(seen["shape"], ["docs/board.md"])
        self.assertEqual(seen["timing"], ["docs/board.md"])
        self.assertIn(("gate", "the lane pipeline's speed was not compared: a reason"), got["notes"], "a note of the land's report")
        self.assertEqual(sorted(got["stage_s"]), ["gate", "land"])
        self.assertTrue(all(isinstance(v, float) and v >= 0 for v in got["stage_s"].values()))
        gate = ("assemble", "smoke", "shape", "timing", "checks")
        land = ("prepare", "publish", "record")
        self.assertEqual(set(got["phases"]), {"holds", *gate, *land})
        for stage, parts in (("gate", gate), ("land", land)):
            self.assertAlmostEqual(got["stage_s"][stage], sum(got["phases"][k] for k in parts), places=6)
        self.assertTrue(all(isinstance(v, float) and v >= 0 for v in got["phases"].values()), got["phases"])


class DeadAskAfterAccept(test_lane_land.LandCase):  # T-10182
    """T-10182 (T-9032: accepted at f56b0912, its builder committed fcd5c6ed after the accept, the land held it 22 h with no
    owner): a changes ask that is dead (capped) at a tip whose accepted tip is an ancestor of it is not held silently: the
    land asks the lane pilot once for that delta (_review_ask), as it asks any lane whose tip moved past its review."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.p = c.find_project(self.repo)

    def test_dead_ask_after_accept_is_asked_on_the_delta_not_held_silently(self):
        tid = self.lane(1, "acc.txt", when=test_lane_land.OLD)
        self.returned(tid, "Lane 1")
        b = self.brief(tid)
        path = b.meta["lane"]
        self.assertTrue(b.meta.get("accepted_tip"), "control: the lane was accepted at its commit")
        b.meta.update(changes_asked="lane-pilot", changes_asked_at="2026-11-25T00:00:00Z",
                      changes_asked_tree=c.worktree_id(path))
        b.append_log("blocked: the cap is lost (resumed 3 times by the queue runner: no more resumes)")
        c.save_brief(self.p, b)
        with open(os.path.join(path, "fix.txt"), "w") as f:
            f.write("fix\n")
        os.utime(os.path.join(path, "fix.txt"), (1767225600, 1767225600))  # quiet (2026-01-01): the lane is finished, as T-9032's was
        self.git("add", "fix.txt", cwd=path)
        with mock.patch.dict(os.environ, {"GIT_AUTHOR_DATE": test_lane_land.OLD, "GIT_COMMITTER_DATE": test_lane_land.OLD}):
            self.git("commit", "-qm", "the builder's commit after the accept", cwd=path)
        out = self.land(check=False).stderr
        held = [ln for ln in out.splitlines() if ln.startswith(f"sampo lane land: {tid}:")]
        self.assertTrue(held, out)
        self.assertNotIn("changes asked, and no fix round is left", held[0], out)
        self.assertIn("lane pilot:", held[0], out)

    def test_a_review_hold_at_the_accepted_tip_itself_is_named_not_held_as_a_dead_ask(self):
        # T-11355: T-11091, T-11207 and five Factory lanes (2026-12-07) sat as "changes asked, and no fix round is left",
        # or silently, at their accepted tips: the delta test counted the accept stamp itself as a commit after the accept
        tid = self.lane(1, "acc.txt", when=test_lane_land.OLD)
        self.returned(tid, "Lane 1")
        b = self.brief(tid)
        path = b.meta["lane"]
        old_tree = c.worktree_id(path)
        with open(os.path.join(path, "fix.txt"), "w") as f:
            f.write("fix\n")
        os.utime(os.path.join(path, "fix.txt"), (1767225600, 1767225600))
        self.git("add", "fix.txt", cwd=path)
        with mock.patch.dict(os.environ, {"GIT_AUTHOR_DATE": test_lane_land.OLD, "GIT_COMMITTER_DATE": test_lane_land.OLD}):
            self.git("commit", "-qm", "the fix round's commit, accepted after", cwd=path)
        tip = self.git("rev-parse", "HEAD", cwd=path).strip()
        b = self.brief(tid)
        # the pilot asked for changes on the old tree (capped), the lead accepted the fix at the new tip, an earlier land
        # already named a dead ask at that very tip, and a lens of the pilot still says changes needed there
        b.meta.update(changes_asked="lane-pilot", changes_asked_at="2026-11-25T00:00:00Z", changes_asked_tree=old_tree,
                      accepted_tip=tip, reviewed_tip=tip, dead_ask_said=tip)
        b.append_log("blocked: the cap is lost (resumed 3 times by the queue runner: no more resumes)")
        c.save_brief(self.p, b)
        c.log_event(self.p, "pilot_lens", task=tid, data={"lens": "adversary", "scope": "tip", "since": "", "tip": tip[:12],
                                                          "cached": False, "verdict": "changes needed"})
        res = self.land(check=False)
        out = res.stderr + res.stdout
        held = [ln for ln in out.splitlines() if ln.startswith(f"sampo lane land: {tid}:")]
        self.assertTrue(held, out)
        self.assertNotIn("changes asked, and no fix round is left", held[0], out)
        self.assertIn("asked for changes at this tip", held[0], out)
        self.assertIn("lane pilot:", held[0], out)

    def test_dead_ask_after_accept_is_stamped_only_once_the_pilot_is_asked(self):  # T-10182: a land with no ask stamps nothing
        tid = self.lane(1, "acc.txt", when=test_lane_land.OLD)
        self.returned(tid, "Lane 1")
        b = self.brief(tid)
        path = b.meta["lane"]
        b.meta.update(changes_asked="lane-pilot", changes_asked_at="2026-11-25T00:00:00Z",
                      changes_asked_tree=c.worktree_id(path))
        b.append_log("blocked: the cap is lost (resumed 3 times by the queue runner: no more resumes)")
        c.save_brief(self.p, b)
        with open(os.path.join(path, "fix.txt"), "w") as f:
            f.write("fix\n")
        os.utime(os.path.join(path, "fix.txt"), (1767225600, 1767225600))
        self.git("add", "fix.txt", cwd=path)
        with mock.patch.dict(os.environ, {"GIT_AUTHOR_DATE": test_lane_land.OLD, "GIT_COMMITTER_DATE": test_lane_land.OLD}):
            self.git("commit", "-qm", "the builder's commit after the accept", cwd=path)
        first = self.land(check=False).stderr
        self.assertTrue(any(ln.startswith(f"sampo lane land: {tid}:") and "lane pilot:" in ln for ln in first.splitlines()), first)
        # the pilot was off, so no ask was made: the tip is not stamped, and the next land names the lane's owner again
        # rather than holding it silently (the reviewer's finding on the stamp-before-ask)
        self.assertNotIn("dead_ask_said", self.brief(tid).meta, "an unasked delta is not stamped as named")
        second = self.land(check=False).stderr
        # T-10411: an unchanged hold is not printed per lane again; the pass's still-held summary names the owner instead
        self.assertFalse(any(ln.startswith(f"sampo lane land: {tid}:") for ln in second.splitlines()), second)
        self.assertTrue(any(ln.startswith("sampo lane land: still held:") and "lane pilot:" in ln for ln in second.splitlines()),
                        second)
        self.assertNotIn("lane pilot: asked", second, "the pilot is off: still no ask")

    def test_dead_ask_after_a_rewritten_tip_is_asked_not_held_silently(self):  # T-10182: amend or reset: no ancestor
        tid = self.lane(1, "acc.txt", when=test_lane_land.OLD)
        self.returned(tid, "Lane 1")
        b = self.brief(tid)
        path = b.meta["lane"]
        b.meta.update(changes_asked="lane-pilot", changes_asked_at="2026-11-25T00:00:00Z",
                      changes_asked_tree=c.worktree_id(path))
        b.append_log("blocked: the cap is lost (resumed 3 times by the queue runner: no more resumes)")
        c.save_brief(self.p, b)
        with open(os.path.join(path, "acc.txt"), "w") as f:  # the builder rewrites its commit: the accepted tip is gone
            f.write("rewritten\n")
        os.utime(os.path.join(path, "acc.txt"), (1767225600, 1767225600))
        self.git("add", "acc.txt", cwd=path)
        with mock.patch.dict(os.environ, {"GIT_AUTHOR_DATE": test_lane_land.OLD, "GIT_COMMITTER_DATE": test_lane_land.OLD}):
            self.git("commit", "-q", "--amend", "-m", "the builder's amended commit", cwd=path)
        out = self.land(check=False).stderr
        held = [ln for ln in out.splitlines() if ln.startswith(f"sampo lane land: {tid}:")]
        self.assertTrue(held, out)
        self.assertNotIn("changes asked, and no fix round is left", held[0], out)
        self.assertIn("lane pilot:", held[0], out)


class HeldConflictRecorded(test_lane_land.LandCase):  # T-10182
    """T-10182: a held lane was left out before the sort's clash check, so a lane that conflicts with trunk while it waits
    on its review never got a conflict record: no lane_stop, no lane say merge-trunk, no resolver (T-9032: 6 trunk conflicts)."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.p = c.find_project(self.repo)

    def test_held_conflict_recorded(self):
        with open(os.path.join(self.repo, "same.txt"), "w") as f:
            f.write("main\n")
        a = self.lane(1, "same.txt", "lane\n", when=test_lane_land.OLD, reviewed=False)
        self.git("add", "same.txt")
        self.git("commit", "-qm", "main moves")
        self.returned(a, "Lane 1")
        parks, err = [], io.StringIO()
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        with self.in_project(), contextlib.redirect_stderr(err), \
                mock.patch.object(train, "_pilot_parks", lambda p, parked, tick=True: parks.append(list(parked))), \
                mock.patch.object(train, "_ask_pilot", lambda p, t, again=False: None), \
                mock.patch.dict(os.environ, env, clear=True):
            train.land(self.p, self.repo, 1)
        self.assertTrue(str(self.brief(a).meta.get("lane_stop") or "").startswith("conflict"), err.getvalue())
        self.assertIn(a, [i for call in parks for i, _ in call], err.getvalue())

    def test_held_conflict_a_hung_merge_tree_does_not_stall_the_land(self):  # T-10182 review: bounded and guarded
        import subprocess
        a = self.lane(1, "same.txt", "lane\n", when=test_lane_land.OLD, reviewed=False)
        self.returned(a, "Lane 1")
        parks, err = [], io.StringIO()
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        hung = mock.Mock(side_effect=subprocess.TimeoutExpired("git merge-tree", 60))
        with self.in_project(), contextlib.redirect_stderr(err), \
                mock.patch.object(train, "_refused_clash", hung), \
                mock.patch.object(train, "_pilot_parks", lambda p, parked, tick=True: parks.append(list(parked))), \
                mock.patch.object(train, "_ask_pilot", lambda p, t, again=False: None), \
                mock.patch.dict(os.environ, env, clear=True):
            train.land(self.p, self.repo, 1)  # must return: a hung clash read leaves the held lane alone, not the whole land
        self.assertTrue(hung.called, "control: the held lane's clash was read")
        for call in hung.call_args_list:
            self.assertEqual(call.kwargs.get("timeout"), 60, "the held clash read is time-limited")


class LeftoverBase(test_lane_land.LandCase):
    """T-5912: 2026-11-22 from 11:33 a land spent its time on about twenty leftover closes that could not pass (each failed
    on the same trunk-red classes) before its first train. Leftovers now wait for the first train's merges, run up to
    `_close_par` at once, and one whose last refusal names only classes red on trunk is skipped until they go green."""
    RED = "test_x.RedOne"
    GATE = "python3 plugin/tests/run.py test_x"

    def red_why(self, *names):
        """A gate's refusal as _why_red writes it (the form a close's Log line carries)."""
        return f"{self.GATE} on 3 affected test module(s), failing {', '.join(names or (self.RED,))}; blamed: nothing"

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.p = c.find_project(self.repo)

    def refuse(self, tid, why):
        """The Log line a refused close writes (train._close's own format), for the brief and lane tip as they are now."""
        b = c.find_brief(self.p, tid)
        sha = train._git(b.meta["lane"], "rev-parse", "--short", "HEAD").stdout.strip()
        b.append_log(f"land: close refused: {why} @ {train._brief_hash(b)} {sha} {train._code_id()}")
        c.save_brief(self.p, b)

    def new_lane(self, n=9):
        tid = self.lane(n, f"new{n}.txt", when=test_lane_land.OLD)
        self.audited(tid)
        self.returned(tid, f"Lane {n}")
        return tid

    def run_land(self, known=None, par=1, close=None):
        """A land in this process; `known(main, classes)` replaces the known-red question, `close` the close itself.
        Returns (result, stderr text, events: ('train', ids) / ('trained', ids) / ('close', id) in the order they came)."""
        events, err = [], io.StringIO()
        real_close, real_train = train._close, train.train

        def closing(p, main, tid, *a, **k):
            events.append(("close", tid))
            return close(p, main, tid, *a, **k) if close else real_close(p, main, tid, *a, **k)

        def trained(p, main, ids, *a, **k):
            events.append(("train", list(ids)))
            try:
                return real_train(p, main, ids, *a, **k)
            finally:
                events.append(("trained", list(ids)))
        with self.in_project(), contextlib.redirect_stderr(err), mock.patch.object(train, "_close", closing), \
                mock.patch.object(train, "train", trained), mock.patch.object(train, "_close_par", (lambda *a: par()) if callable(par) else (lambda *a: par)), \
                mock.patch.object(train, "KNOWN_RED_POLL_S", 0.0), \
                mock.patch.object(train, "_known_red", known or (lambda main, classes: {})):
            got = train.land(self.p, self.repo, 1)
        return got, err.getvalue(), events


class DoneLeftoverLane(LeftoverBase):
    """T-10419. Only open close work belongs in the count. The API still exposes every retained lane."""

    def test_the_headline_and_details_agree_without_dropping_retained_lanes(self):
        from sampo import handclose
        from types import SimpleNamespace
        left = [("T-1", "merged and closed; its lane stays: fresh work"),
                ("T-2", "no audit recorded"),
                ("T-3", "merged; a process is working in its lane: left for a later land"),
                ("T-4", train._DEFAULT_BEHIND + " (main)")]
        got = dict(landed=["T-1"], trains=1, parked=[], closed=[], hand=left.copy(), lines=[],
                   restart=False, stopped="", ship_grant="")
        with mock.patch.object(train, "land", return_value=got), mock.patch.object(handclose, "after_land", return_value=""), \
                mock.patch.object(train, "close_cpu_hour", return_value=None), mock.patch("sampo.cli.out", return_value=0) as out:
            train._land_report(self.p, SimpleNamespace(batch=1), self.repo, time.time())
        data, text = out.call_args.args[1:]
        self.assertEqual(data["hand"], left)
        self.assertIn("1 left for a hand close", text)
        self.assertIn("hand close T-2: no audit recorded", text)
        for tid in ("T-1", "T-3", "T-4"):
            self.assertIn(f"kept lane {tid}:", text)
            self.assertNotIn(f"hand close {tid}:", text)
            self.assertNotIn(f"focus {tid}", text)


    def test_kept_lane_progress_is_distinct_and_does_not_hide_an_unrelated_refusal(self):
        left = [("T-1", "merged and closed; its lane stays: wait"),
                ("T-2", "gate refused: merged and closed; its lane stays in the message")]
        with mock.patch.object(train, "_held_settled"), mock.patch.object(train, "_land_prerun"), \
                mock.patch.object(train, "_close", side_effect=[(why, "") for _, why in left]), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(train.close_landed(self.p, self.repo, ["T-1", "T-2"]), ([], left))
        self.assertIn("kept lane T-1:", err.getvalue())
        self.assertIn("left for a hand close T-2:", err.getvalue())
        self.assertEqual(train._real_hand(left), left[1:])


class RetainedDoneLanes(LeftoverBase):
    def retained(self):
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.git("checkout", "-qb", "foreman/build")
        c.write_atomic(os.path.join(self.p.dir, "run.integration-branch"), "foreman/build\n")
        tid = self.lane(1, "kept.txt", when=test_lane_land.OLD)
        b = self.brief(tid)
        tip = self.git("rev-parse", "HEAD", cwd=b.meta["lane"])
        self.git("merge", "--ff-only", tip)
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)
        b.meta.update(status="done", reviewed_tip=tip)
        c.save_brief(self.p, b)
        # The first close still exercises the actual removal guard and logs its diagnosis.
        why, _ = train._close(self.p, self.repo, tid)
        self.assertIn("not merged; its lane stays", why)
        return self.brief(tid)

    def test_default_behind_keeps_the_warning_without_starting_another_closer(self):
        b = self.retained()
        before = b.render()
        got, err, events = self.run_land()
        self.assertNotIn(("close", b.id), events, err)
        self.assertIn(f"kept lane {b.id}:", err)
        self.assertIn("foreman/build", dict(got["hand"])[b.id])
        self.assertIn("main", dict(got["hand"])[b.id])
        self.assertNotIn("task finish", " ".join(train._hand_close_lines(got["hand"])))
        self.assertEqual(self.brief(b.id).render(), before)
        self.assertTrue(os.path.isdir(b.meta["lane"]))

    def test_default_catching_up_restores_normal_close_checks(self):
        b = self.retained()
        self.git("checkout", "-q", "main")
        self.git("merge", "--ff-only", "foreman/build")
        self.git("checkout", "-q", "foreman/build")
        _, err, events = self.run_land(close=lambda *a, **kw: ("check again", ""))
        self.assertIn(("close", b.id), events, err)

    def test_no_hold_for_requeued_changed_or_commit_pending_task_or_unreadable_history(self):
        b = self.retained()

        def retained(x):
            return train._retained_done(self.p, self.repo, "foreman/build", [x])

        self.assertIn(b.id, retained(b))
        first = c.Brief.parse(b.render())
        first.clear_section("Log")
        self.assertEqual(retained(first), {})
        self.assertEqual(train._retained_done(self.p, self.repo, "other", [b]), {})
        for mark in (train.QUEUED_AGAIN, train.PENDING_COMMIT):
            copy = c.Brief.parse(b.render())
            if mark == train.PENDING_COMMIT:
                copy.append_mark(mark)
            else:
                copy.append_log(mark)
            self.assertEqual(retained(copy), {})
        copy = c.Brief.parse(b.render())
        copy.add_ac("new requirement", "false")
        self.assertEqual(retained(copy), {})
        real = train._git
        for fault in ("worktree", "rev-parse", "merge-base", "rev-list"):
            def broken(root, *args, **kw):
                if args[0] == fault:
                    return subprocess.CompletedProcess(args, 124, "", "timed out")
                return real(root, *args, **kw)
            with mock.patch.object(train, "_git", broken):
                self.assertEqual(retained(b), {}, fault)
        self.git("checkout", "-q", "--detach", cwd=b.meta["lane"])
        self.assertEqual(retained(b), {})

    def test_a_lane_with_new_work_or_a_tip_outside_build_cannot_be_filtered(self):
        b = self.retained()
        self.git("-c", "user.name=test", "-c", "user.email=t@t", "commit", "--allow-empty", "-qm", "new",
                 cwd=b.meta["lane"])
        self.assertEqual(train._retained_done(self.p, self.repo, "foreman/build", [b]), {})
        self.refuse(b.id, "not merged; its lane stays: changed tip")
        self.assertEqual(train._retained_done(self.p, self.repo, "foreman/build", [self.brief(b.id)]), {})


class LeftoverKnownRed(LeftoverBase):
    def red_now(self, main, classes):
        return {k: 7.0 for k in classes if k == self.RED}

    def test_a_leftover_refused_only_on_known_red_classes_is_skipped_with_one_line(self):
        a, b = self.leftovers(2)
        self.refuse(a, self.red_why())
        self.new_lane()
        got, err, events = self.run_land(self.red_now)
        closed = [t for k, t in events if k == "close"]
        self.assertNotIn(a, closed, err)
        self.assertIn(b, closed, "a leftover with no such refusal closes as before")
        self.assertEqual(len(re.findall(rf"(?m)^sampo lane land: {a}: close skipped: .*{self.RED}", err)), 1, err)
        hand = dict(got["hand"])
        self.assertIn("red on trunk", hand[a], hand)
        self.assertEqual(c.find_brief(self.p, a).status, "active", "left merged and open: no verdict on it")

    def test_trunk_red_retry_skip_is_not_closed_again_at_each_train_boundary(self):  # T-6137: the land's observable, not _red_retry's
        a, b = self.leftovers(2)
        self.refuse(a, self.red_why())
        self.new_lane(9)
        self.new_lane(10)
        got, err, events = self.run_land(self.red_now)
        self.assertGreaterEqual(len([1 for k, _ in events if k == "train"]), 1, err)
        self.assertNotIn(a, [t for k, t in events if k == "close"], "a doomed close is not re-run at a train boundary")
        self.assertEqual(len(re.findall(rf"(?m)^sampo lane land: {a}: close skipped: ", err)), 1, err)
        self.assertIn(b, [t for k, t in events if k == "close"], "the leftover with no such refusal still closes")

    def test_the_skipped_leftover_is_requeued_when_the_classes_go_green(self):
        a, b = self.leftovers(2)
        self.refuse(a, self.red_why())
        self.new_lane()
        asked = []

        def red_then_green(main, classes):
            asked.append(set(classes))
            return self.red_now(main, classes) if len(asked) == 1 else {}
        got, err, events = self.run_land(red_then_green)
        closed = [t for k, t in events if k == "close"]
        self.assertIn(a, closed, err)
        self.assertIn(f"sampo lane land: {a}: its failing classes are no longer red on trunk: the close is queued again", err)
        self.assertNotIn(a, [t for t, why in got["hand"] if "red on trunk" in why], got["hand"])
        self.assertEqual(asked[0], {self.RED}, "only the skipped lane's classes are asked about")

    def own_leftover(self, n):
        """T-5982: a merged, open leftover whose own diff is the red class's test file (test_x.py)."""
        tid = self.lane(n, "test_x.py", when=test_lane_land.OLD)
        self.audited(tid)
        self.returned(tid, f"Lane {n}")
        self.train(tid)
        return tid

    def test_a_leftover_that_changed_the_red_test_itself_is_closed_not_waited_out(self):
        a, = self.leftovers(1)
        o = self.own_leftover(2)
        self.refuse(a, self.red_why())
        self.refuse(o, self.red_why())
        self.new_lane()
        got, err, events = self.run_land(self.red_now)
        closed = [t for k, t in events if k == "close"]
        self.assertNotIn(a, closed, err)
        self.assertIn(o, closed, "its own test is red: no known-red wait, the close runs and holds the verdict")
        self.assertNotIn(f"{o}: close skipped", err)

    def test_a_fix_the_refusal_waits_for_never_owns_a_lanes_own_red_test(self):
        a, = self.leftovers(1)
        o = self.own_leftover(2)
        fix = self.fm_json("task", "new", "Trunk red", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")["id"]
        b = c.find_brief(self.p, fix)
        b.meta["trunk_red"] = [self.RED]
        c.save_brief(self.p, b)
        why = self.red_why()
        self.assertEqual(train._fix_open(self.p, why, a), fix, "a lane that left the test alone waits for the FIX")
        self.assertEqual(train._fix_open(self.p, why, o), "", "a lane that changed the test itself does not")
        self.assertFalse(train._fix_wait(self.p, self.repo, o, why))
        self.assertNotIn("close_waits_on", c.find_brief(self.p, o).meta)

    def test_a_hand_filed_fix_owns_the_classes_set_by_trunk_red(self):  # T-10848: task set trunk_red+= makes the FIX's wait
        a, = self.leftovers(1)
        fix = self.fm_json("task", "new", "Trunk red", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")["id"]
        self.fm("task", "set", fix, f"trunk_red+={self.RED}")
        why = self.red_why()
        self.assertIn(self.RED, train._fix_classes(self.p))
        self.assertEqual(train._fix_open(self.p, why, a), fix)
        self.fm("task", "set", fix, f"trunk_red-={self.RED}")
        self.assertNotIn(self.RED, train._fix_classes(self.p))
        self.assertEqual(train._fix_open(self.p, why, a), "")
        feature = self.fm_json("task", "new", "Feature", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")["id"]
        for argv, said in ((("task", "set", fix, "trunk_red+=test_x"), "trunk_red takes test classes"),  # no module-only name
                           (("task", "set", feature, f"trunk_red+={self.RED}"), "trunk_red goes on a FIX task")):
            p = self.fm(*argv, check=False)
            self.assertNotEqual(p.returncode, 0, argv)
            self.assertIn(said, p.stderr + p.stdout, argv)
        self.assertNotIn("test_x", train._fix_classes(self.p))

    def test_a_refusal_naming_a_class_that_is_not_red_is_closed_as_before(self):
        a, b = self.leftovers(2)
        self.refuse(a, self.red_why(self.RED, "test_y.Other"))
        self.new_lane()
        got, err, events = self.run_land(self.red_now)
        self.assertIn(a, [t for k, t in events if k == "close"], err)
        self.assertNotIn("close skipped", err)

    def test_a_refusal_the_brief_or_tip_has_outlived_is_not_trusted(self):
        a, = self.leftovers(1)
        self.refuse(a, self.red_why())
        b = c.find_brief(self.p, a)
        sha = train._git(b.meta["lane"], "rev-parse", "--short", "HEAD").stdout.strip()
        self.assertEqual(train._refusal_classes(b, sha), {self.RED})
        self.assertEqual(train._refusal_classes(b, "0" * 7), set(), "the lane moved")
        b = c.find_brief(self.p, a)
        b.sections = [(h, t if h.strip() == "Log" else t + "\nmore words\n") for h, t in b.sections]
        c.save_brief(self.p, b)
        self.assertEqual(train._refusal_classes(c.find_brief(self.p, a), sha), set(), "the brief changed")
        self.refuse(a, self.red_why() + " tail…")
        self.assertEqual(train._refusal_classes(c.find_brief(self.p, a), sha), set(), "a line cut short may hide a class")
        self.refuse(a, "the audit asks for changes")
        self.assertEqual(train._refusal_classes(c.find_brief(self.p, a), sha), set(), "no failing class named")
        self.refuse(a, self.red_why())
        b = c.find_brief(self.p, a)
        b.append_log(f"{train.QUEUED_AGAIN}: T-1 landed")
        c.save_brief(self.p, b)
        self.assertEqual(train._refusal_classes(c.find_brief(self.p, a), sha), set(), "a released FIX ends the refusal")

    def test_a_refusal_the_environment_made_is_held_until_the_brief_or_tip_changes_too(self):  # T-4957 review (intent)
        a, = self.leftovers(1)
        self.refuse(a, "criterion 1 timed out after 900s")
        b = c.find_brief(self.p, a)
        sha = train._git(b.meta["lane"], "rev-parse", "--short", "HEAD").stdout.strip()
        self.assertEqual(train._refused_before(b, sha, until_change=True), "criterion 1 timed out after 900s",
                         "an unchanged brief and tip hold the refusal, whatever its reason")
        self.assertIsNone(train._refused_before(b, "0" * 7, until_change=True), "the lane moved: retried")

    def test_the_classes_come_only_from_the_structured_failed_test_parts(self):
        R, G = self.RED, self.GATE
        both = {R, "test_y.Other"}
        for why in (  # the gate's reason (a test note with a comma and a nested parenthesis), finish's evidence line, run.py's lines
                f"{G} on 3 affected test module(s), failing {R} (test_a: AssertionError: x (y), z), test_y.Other; "
                f"blamed: it changed test_x.py tail",
                f"✗ exit 1 · 2 of 2 failed: {R}, test_y.Other · {G} → ✗ exit 1 · Ran 4 tests",
                f"criterion 1: {G} → ✗ exit 1 · failed class: {R} failed class: test_y.Other"):
            self.assertEqual(train._failed_named(why), both, why)
        for why in (
                f"make lint → ✗ exit 2 · test_x.RedOne is not formatted",  # a lint failure that mentions a red class
                f"make build failed: cannot import test_x.RedOne",  # a build failure's text
                f"make build on 3 affected test module(s), failing {R}",  # a gate that is no run.py
                f"✗ exit 1 · 2 of 2 failed: {R} · {G} → ✗ exit 1 · failed class: {R}; make lint → ✗ exit 2 · {R} is long",
                f"{G} on 3 affected test module(s), failing {R}, 3 left out",  # not every class is known
                f"{G} on 3 affected test module(s), failing {R} (test_a: cut",  # a note that never closes
                f"2 of 2 failed: {R}, 3 left out · {G} → ✗ exit 1",
                f"the audit asks for changes; {R} is red"):
            self.assertEqual(train._failed_named(why), set(), why)

    def test_a_refusal_that_failed_a_build_or_lint_command_is_closed_though_it_names_a_red_class(self):
        a, b = self.leftovers(2)
        self.refuse(a, f"✗ exit 1 · 2 of 2 failed: {self.RED} · {self.GATE} → ✗ exit 1 · failed class: {self.RED}; "
                       f"make lint → ✗ exit 2 · {self.RED} is long")
        self.new_lane()
        got, err, events = self.run_land(self.red_now)
        self.assertIn(a, [t for k, t in events if k == "close"], err)
        self.assertNotIn("close skipped", err)

    def test_run_py_s_answer_is_read_and_a_run_py_that_cannot_answer_knows_nothing_red(self):
        main = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, main, True)
        self.assertIsNone(train._known_red(main, {self.RED}), "no run.py there: unknown, not 'none red' (T-6707)")
        os.makedirs(os.path.join(main, "plugin", "tests"))
        run_py = os.path.join(main, "plugin", "tests", "run.py")
        for src, want in (
                ("import json, sys\nargs = sys.argv[1:]\nassert args[0] == '--known-red'\n"
                 "print(json.dumps({k: 3.5 for k in args[1::2]} | {'test_z.Extra': 1}))\n", {self.RED: 3.5}),
                ("import sys\nsys.exit(3)\n", None), ("print('not json')\n", None), ("print('[1]')\n", None)):
            with open(run_py, "w") as f:
                f.write(src)
            self.assertEqual(train._known_red(main, {self.RED}), want, src)

    def test_t6707_review_more_than_known_red_max_classes_are_all_asked_and_all_answered(self):
        # T-6707 review: run.py takes KNOWN_RED_MAX names a question; a union over that is asked in batches, so a class past
        # the first batch is answered too (not read as 'not red', which retried a lane whose class was still red)
        main = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, main, True)
        os.makedirs(os.path.join(main, "plugin", "tests"))
        with open(os.path.join(main, "plugin", "tests", "run.py"), "w") as f:
            f.write("import json, sys\nargs = sys.argv[1:]\nprint(json.dumps({k: 2.0 for k in args[1::2]}))\n")
        names = {f"test_z.Class{i:02d}" for i in range(train.KNOWN_RED_MAX + 5)}
        self.assertEqual(set(train._known_red(main, names)), names)


class T4412RetryAfterLanding(LeftoverBase):
    """T-4412: a land left a lane out for a red class (T-4359, T-4362 on the map shard's cap); a later train in the same run
    landed what made it red (T-4408), but the lane stayed parked until a new land run. Now, after a landing, a lane left out
    for failing classes that trunk no longer shows red is tried once more in the same run; the train's end says what landed
    and what did not."""

    def run_out_first(self, known):
        """Two lanes, one per train: `a` is left out for RED on its first train, `b` lands, then `a` is tried again."""
        a, b = self.new_lane(9), self.new_lane(10)
        real, calls = train.train, []

        def fake(p, main, ids, *args, **kw):
            calls.append(list(ids))
            if list(ids) == [a] and calls.count([a]) == 1:  # the first train's red gate: nothing merged, `a` left out
                return {"merged": [], "left_out": [(a, self.red_why())], "gate_runs": 0, "probes": 0, "tip": "", "branch": ""}
            return real(p, main, ids, *args, **kw)
        with mock.patch.object(train, "train", fake):
            got, err, events = self.run_land(known)
        return a, b, got, err, events, calls

    def test_a_lane_left_out_for_a_class_that_a_later_landing_fixed_lands_in_the_same_run(self):
        asked = []

        def green(main, classes):
            asked.append(set(classes))
            return {}
        a, b, got, err, events, calls = self.run_out_first(green)
        self.assertEqual(calls, [[a], [b], [a]], err)
        self.assertIn(a, got["landed"], (got, err))
        self.assertEqual(asked, [{self.RED}], "only the left-out lane's classes are asked about, once")
        self.assertIn(f"sampo lane land: {a}: tried again: its failing classes are no longer red on trunk", err)
        self.assertNotIn(a, [t for t, _ in got["parked"]], got["parked"])

    def test_a_lane_whose_class_is_still_red_is_not_tried_again(self):
        def still_red(main, classes):
            return {k: 7.0 for k in classes}
        a, b, got, err, events, calls = self.run_out_first(still_red)
        self.assertEqual(calls, [[a], [b]], err)
        self.assertNotIn(a, got["landed"], got)
        self.assertIn(a, [t for t, _ in got["parked"]], got["parked"])

    def test_a_land_stopped_on_a_train_names_the_lanes_that_neither_landed_nor_parked(self):
        real = train.train
        a, b = self.new_lane(9), self.new_lane(10)

        def fake(p, main, ids, *args, **kw):
            if list(ids) == [a]:
                raise c.PolicyError("the base is red: nothing landed")  # a stop, not a park: no `left` on it
            return real(p, main, ids, *args, **kw)
        with mock.patch.object(train, "train", fake):
            got, err, events = self.run_land()
        self.assertEqual(sorted(got["untrained"]), sorted([a, b]), got)
        self.assertNotIn(a, [t for t, _ in got["parked"]], got["parked"])

    def test_a_retried_lane_that_is_left_out_again_is_not_tried_a_third_time(self):
        real = train.train
        a, b = self.new_lane(9), self.new_lane(10)
        calls = []

        def fake(p, main, ids, *args, **kw):
            calls.append(list(ids))
            if list(ids) == [a]:  # red on every try: the retry is the one try after a landing
                return {"merged": [], "left_out": [(a, self.red_why())], "gate_runs": 0, "probes": 0, "tip": "", "branch": ""}
            return real(p, main, ids, *args, **kw)
        with mock.patch.object(train, "train", fake):
            got, err, events = self.run_land(lambda main, classes: {})
        self.assertEqual(calls, [[a], [b], [a]], err)
        self.assertNotIn(a, got["landed"], got)
        self.assertIn(a, [t for t, _ in got["parked"]], got["parked"])


class LeftoverOrder(LeftoverBase):
    def test_the_leftovers_close_after_the_first_train_not_in_front_of_it(self):
        left = self.leftovers(3)
        new = self.new_lane()
        got, err, events = self.run_land()
        kinds = [k for k, _ in events]
        self.assertEqual(events[0], ("train", [new]), events)
        done = kinds.index("trained")
        closes = [i for i, k in enumerate(kinds) if k == "close"]
        self.assertTrue(closes and min(closes) > done, f"no close begins before the first train has merged: {events}")
        self.assertEqual(sorted(t for k, t in events if k == "close"), sorted(left + [new]), events)
        self.assertEqual(events[done + 1], ("close", new), "the train's own lane closes first")

    def test_with_nothing_to_train_the_leftovers_close_at_once(self):
        left = self.leftovers(2)
        got, err, events = self.run_land()
        self.assertEqual(sorted(t for k, t in events if k == "close"), sorted(left), events)
        self.assertNotIn("train", [k for k, _ in events])

    def land_concurrency(self, par, n=4):
        self.leftovers(n)
        lock, now, most = threading.Lock(), [0], [0]

        def slow(p, main, tid, *a, **k):
            with lock:
                now[0] += 1
                most[0] = max(most[0], now[0])
            time.sleep(0.4)
            with lock:
                now[0] -= 1
            return "", f"closed {tid}"
        self.run_land(par=par, close=slow)
        return most[0]

    def test_leftover_closes_run_in_parallel_up_to_the_budget(self):
        self.assertEqual(self.land_concurrency(3), 3)

    def test_one_close_at_a_time_when_the_host_has_no_room(self):
        self.assertEqual(self.land_concurrency(1), 1)

    def test_the_close_budget_is_asked_again_when_the_leftovers_are_drained(self):
        self.leftovers(2)
        asked = []
        self.run_land(par=lambda: asked.append(1) or 1)
        self.assertGreaterEqual(len(asked), 2, "once for the closer, once at the drain: the host's load changes in an hour")

    def test_the_budget_follows_the_hosts_idle_cores_and_is_never_below_one_nor_above_the_cap(self):
        for cpus, load, want in ((16, 0.5, 3), (16, 9.0, 1), (16, 15.9, 1), (4, 0.0, 1), (64, 0.0, train.LEFTOVER_CLOSERS)):
            with mock.patch("os.cpu_count", return_value=cpus), mock.patch("os.getloadavg", return_value=(load, 0, 0)):
                self.assertEqual(train._close_par(), want, (cpus, load))
        with mock.patch("os.getloadavg", side_effect=OSError):
            self.assertGreaterEqual(train._close_par(), 1)


class CloserParallel(unittest.TestCase):
    """T-5912: the closer's extra threads take a leftover's batch only after one leftover has finished (T-10780: a train's
    own lane's batch any time)."""

    def test_the_extra_threads_wait_for_the_first_leftover_before_taking_another(self):
        go, began, lock = threading.Event(), [], threading.Lock()

        def work(ids):
            with lock:
                began.append(ids[0])
            go.wait(10)
            return True  # the close passed: its gate pass is on record for the others to reuse
        closer = train._Closer(3)
        closer.work = work
        closer.put(["T-1"], left=True)
        closer.put(["T-2"], left=True)
        closer.put(["T-3"], left=True)
        closer.put(["T-9"])  # a lane the train merged: T-10780: an extra thread takes it at once (the train judged it)
        time.sleep(0.3)
        self.assertEqual(sorted(began), ["T-1", "T-9"], "no other leftover beside the first until it has finished")
        go.set()
        closer.join()
        self.assertEqual(sorted(began), ["T-1", "T-2", "T-3", "T-9"], began)
        self.assertTrue(closer.idle())

    def test_a_trains_own_lanes_close_up_to_par_at_once(self):  # T-10780: they closed one at a time, 165 s each
        now, most, lock = [0], [0], threading.Lock()

        def work(ids):
            with lock:
                now[0] += 1
                most[0] = max(most[0], now[0])
            time.sleep(0.2)
            with lock:
                now[0] -= 1
            return True
        closer = train._Closer(3)
        closer.work = work
        for t in ("T-1", "T-2", "T-3", "T-4", "T-5", "T-6"):
            closer.put([t])
        closer.join()
        self.assertEqual(most[0], 3, "par at once, no more")
        self.assertTrue(closer.idle())

    def test_a_live_land_closes_wider_on_a_host_with_room_and_three_when_loaded(self):
        p = object()
        with mock.patch.object(train, "live_mode", return_value=True), mock.patch("os.cpu_count", return_value=32):
            for load, want in ((0.0, train.LIVE_CLOSERS_MAX), (24.0, 4), (31.0, train.LEFTOVER_CLOSERS), (60.0, train.LEFTOVER_CLOSERS)):
                with mock.patch("os.getloadavg", return_value=(load, 0, 0)):
                    self.assertEqual(train._close_par(p), want, load)

    def test_a_refused_leftover_starts_no_extra_thread_only_a_passing_close_does(self):
        # T-5912 round 2: a refused close records no gate pass, so letting the others begin beside it ran the full gate up to 3 times
        lock, now, most, order = threading.Lock(), [0], [0], []

        def work(ids):
            with lock:
                now[0] += 1
                most[0] = max(most[0], now[0])
                order.append(ids[0])
            time.sleep(0.1)
            with lock:
                now[0] -= 1
            return ids[0] == "T-3"  # T-1 and T-2 are refused, T-3 passes
        closer = train._Closer(3)
        closer.work = work
        for t in ("T-1", "T-2", "T-3", "T-4", "T-5"):
            closer.put([t], left=True)
        closer.join()
        self.assertEqual(order[:3], ["T-1", "T-2", "T-3"], "one at a time while every close is refused")
        self.assertEqual(sorted(order), ["T-1", "T-2", "T-3", "T-4", "T-5"], order)
        self.assertEqual(most[0], 2, "beside each other only after T-3 passed (T-4 and T-5), never before")

    def test_the_budget_is_set_again_at_a_drain_and_wakes_the_extras(self):
        closer = train._Closer(1)
        closer.set_par(3)
        self.assertEqual(closer.par, 3)
        closer.set_par(0)
        self.assertEqual(closer.par, 1, "never below one")

    def test_a_closer_of_one_never_runs_two_at_once(self):
        lock, now, most = threading.Lock(), [0], [0]

        def work(ids):
            with lock:
                now[0] += 1
                most[0] = max(most[0], now[0])
            time.sleep(0.05)
            with lock:
                now[0] -= 1
        closer = train._Closer(1)
        closer.work = work
        for t in ("T-1", "T-2", "T-3"):
            closer.put([t], left=True)
        closer.join()
        self.assertEqual(most[0], 1)


# T-5982: a lane's own tests are never excused as known red (a class red on the base too, a trunk red, a baseline red)
KNOWN_ENV = ("# map-links: a.txt\nimport os, unittest\n\n\nclass {0}(unittest.TestCase):\n    def test_it(self):\n"
             "        self.assertFalse(os.environ.get('GATE_ENV_RED'), 'known red here')\n")


class OwnTestsKnownRed(unittest.TestCase):
    # every criterion shape the real briefs hold (state/projects/*/tasks/*.md verify commands), and the modules each names
    FORMS = [
        ("python3 plugin/tests/run.py test_a", ["test_a"]),
        ("python3 plugin/tests/run.py test_a test_b test_c", ["test_a", "test_b", "test_c"]),
        ("python3 plugin/tests/run.py test_a -k stale", ["test_a"]),
        ("python3 plugin/tests/run.py -k test_a", []),
        ("python3 plugin/tests/run.py test_a.PostMergeVerify", ["test_a"]),
        ("python3 plugin/tests/run.py test_a.Lanes.test_x", ["test_a"]),
        ("python3 plugin/tests/run.py test_a::Lanes test_b::C::test_y", ["test_a", "test_b"]),
        ("nice -n 10 python3 plugin/tests/run.py test_a 2>&1 | tail -30", ["test_a"]),
        ("env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_a", ["test_a"]),
        ("python/cpython-3.12-linux-x86_64-gnu/bin/python3.12 plugin/tests/run.py test_a", ["test_a"]),
        ("python3 plugin/tests/run.py test_a test_b && cd mods/foreman-ui && ~/.local/bin/claude plugin test .", ["test_a", "test_b"]),
        ("python3 -m unittest test_a", ["test_a"]),
        ("python3 -m unittest -q test_a test_b", ["test_a", "test_b"]),
        ("python3 -m unittest plugin.tests.test_a.Cls.test_x", ["test_a"]),
        (".venv/bin/python -m unittest discover -s ../tests -p test_a.py", ["test_a"]),
        (".venv/bin/python -m unittest discover -s ../tests -p 'test_a*.py'", ["test_a*"]),
        (".venv/bin/python -m unittest discover -s ../tests -p 'test_*.py'", []),
        (".venv/bin/python test_a.py", ["test_a"]),
        ("bash -c 'cd app && ../.venv/bin/python -m unittest discover -s ../tests -p test_a.py -q'", ["test_a"]),
        ("pytest plugin/tests/test_a.py::C::test_y -k word", ["test_a"]),
        ("pytest plugin/tests/test_a.py plugin/tests/test_b.py", ["test_a", "test_b"]),
        ("python3 -m pytest plugin.tests.test_a", ["test_a"]),
        ("true", []),
        ("", []),
    ]

    def test_every_criterion_form_in_the_real_briefs_names_its_whole_modules(self):
        for cmd, want in self.FORMS:
            self.assertEqual(c.own_test_modules([], [cmd]), want, cmd)

    def test_own_modules_come_from_the_diff_and_the_verify_commands(self):
        own = c.own_test_modules(["plugin/tests/test_a.py", "plugin/lib/sampo/x.py", "docs/a.md", "tests/b_test.py"],
                                 ["python3 plugin/tests/run.py test_b test_run -k KnownRed", "true", "pytest t/test_c.py -k test_x"])
        self.assertEqual(own, ["b_test", "test_a", "test_b", "test_c", "test_run"])
        self.assertIsNone(c.own_test_modules(None, ["x"]), "a diff that could not be listed: unknown")

    def test_a_name_is_own_by_its_module_whatever_a_k_word_says(self):
        """-k words never narrow: the train's reds are class-level (`mod.Class`), which no word matches (`-k stale` against
        test_lane_land.LaneLand), so a module a criterion names is the lane's whole."""
        own = c.own_test_modules(["plugin/tests/test_a.py"], ["python3 plugin/tests/run.py test_lane_land -k stale"])
        for n in ("test_a.Any.test_x", "plugin/tests/test_a.py::Any::test_x", "test_lane_land.LaneLand", "test_a",
                  "test_lane_land::LaneLand", "plugin.tests.test_lane_land.LaneLand", "test_lane_land.LaneLand.test_other"):
            self.assertTrue(c.is_own_test(n, own), n)
        for n in ("test_run.Other", "test_b.KnownRed", "test_ab.Any", "test_lane.LaneLand"):
            self.assertFalse(c.is_own_test(n, own), n)
        self.assertTrue(c.is_own_test("test_zzz.Any", None), "unknown own: every test counts as the lane's")
        self.assertTrue(c.is_own_test("test_a_more.X", c.own_test_modules([], ["run.py test_a*"])), "a glob names its modules")


class GateKnownRed(__import__("test_train_flaky").Gate):
    """The train gate with two base-red (known red) tests: the lane that edits one is held with it named; the one it
    left alone is the base's and does not hold the gate."""
    def setUp(self):
        super().setUp()
        self.red = {"GATE_ENV_RED": "1"}
        self.base("plugin/tests/test_mine.py", KNOWN_ENV.format("Mine"))
        self.base("plugin/tests/test_idle.py", KNOWN_ENV.format("Idle"))
        self.green_env()

    def test_a_lane_that_edits_a_known_red_test_is_held_with_it_named_and_an_untouched_one_passes(self):
        a = self.lane(1, "plugin/tests/test_mine.py", KNOWN_ENV.format("Mine") + "# the lane's own edit\n")
        b = self.lane(2, "b.txt")
        r = self.train(a, b, check=False, env=self.red)
        out = r.stdout + r.stderr
        held = self.fm("task", "show", a).stdout
        self.assertIn("left out of a merge train: its merge turns the gates red", held, out)
        self.assertIn("test_mine.Mine", held)
        self.assertIn("blamed: it changed plugin/tests/test_mine.py, the failing test", held)
        self.assertNotIn("put back", held, "its own edit of a red test is never put back as the base's")
        self.assertNotIn("left out of a merge train", self.fm("task", "show", b).stdout)
        self.assertNotIn("own edit", open(os.path.join(self.repo, "plugin/tests/test_mine.py")).read(), out)
        self.assertFalse(self.landed("b.txt") and self.landed("a.txt"), out)

    def test_two_lanes_each_green_alone_and_red_combined_are_held_by_the_new_test_of_one_of_them(self):
        """The 15:01 shape: lane a adds a.txt, lane b adds the test that is red once a.txt is in the tree. Neither is red
        alone; the combined tree's gate runs b's own new test (a changed test file is the lane's own, whatever links it)
        and the red holds the pair back: not both land."""
        both = ("# map-links: b.txt\nimport os, unittest\n\n\nclass Both(unittest.TestCase):\n    def test_it(self):\n"
                "        self.assertFalse(os.path.exists('a' + '.txt'), 'red with the other lane in')\n")
        a = self.lane(1, "a.txt")
        b = self.lane(2, "plugin/tests/test_both.py", both)
        r = self.train(a, b, check=False)
        out = r.stdout + r.stderr
        held = self.fm("task", "show", b).stdout
        self.assertIn("left out of a merge train", held, out)
        self.assertIn("test_both.Both", held + out)
        self.assertFalse(self.landed("a.txt") and os.path.exists(os.path.join(self.repo, "plugin/tests/test_both.py")), out)

    def test_the_known_red_test_no_lane_touched_is_the_bases_and_blames_no_lane(self):
        b = self.lane(1, "a.txt")
        r = self.train(b, check=False, env=self.red)
        out = r.stdout + r.stderr
        self.assertNotIn("its merge turns the gates red", out)
        self.assertNotIn("left out of a merge train", self.fm("task", "show", b).stdout)


class CloseKnownRed(ForemanTestCase):
    """T-5982: a close refused for linked tests that were already red in the last full run is excused as its baseline's,
    except a test the task itself changed: that red is its own."""
    RUNS_TEST_RUNNER = True

    SRC = "def add(a, b):\n    return a + b\n"
    TEST = ("import unittest\nimport sys, os\nsys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))\nimport calc\n\n\n"
            "class Calc(unittest.TestCase):\n    def test_add(self):\n        self.assertEqual(calc.add(1, 2), 3)\n")

    def setUp(self):
        super().setUp()
        self.fm("init")
        os.makedirs(os.path.join(self.repo, "tests"))
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py"), os.path.join(self.repo, "tests", "run.py"))
        for rel, text in (("calc.py", self.SRC), ("tests/test_calc.py", self.TEST), (".gitignore", "__pycache__/\n")):
            with open(os.path.join(self.repo, rel), "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "suite"], check=True)
        self.fm("check", "add", "python3 tests/run.py")
        self.fm("check", "affected", "python3 tests/run.py {names}")
        with open(os.path.join(self.repo, "calc.py"), "w") as f:
            f.write("def add(a, b):\n    return a - b\n")  # red before the task, recorded by a full run
        # a one-test suite of its own: it neither waits for nor is refused over the machine's full-suite slot
        r = self.fm("check", check=False, env={"FOREMAN_SENTINEL": "off", "SAMPO_NO_SUITE_SLOT": "1"})
        self.assertIn("test_calc", r.stdout + r.stderr, "the full run recorded the red")

    def finish(self, rel, text):
        tid = self.fm_json("task", "new", "Change", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", rel)["id"]
        self.fm("focus", tid)
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)
        return self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False,
                       env={"FOREMAN_SENTINEL": "off"})

    def test_a_task_that_edits_the_red_test_itself_is_refused_not_excused(self):
        r = self.finish("tests/test_calc.py", self.TEST + "# the task's own edit\n")
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertNotIn("its baseline task owns them", out)
        self.assertIn("test_calc", out)
        self.assertIn("never a baseline's", out)

    def test_a_task_that_leaves_the_red_test_alone_is_still_excused_as_the_baselines(self):
        r = self.finish("calc.py", "def add(a, b):\n    return a - b  # still\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("already red", r.stdout + r.stderr)


class KnownRedPerTest(unittest.TestCase):  # T-14056: a known-red excuse is judged per failing test, not per class
    KNOWN = staticmethod(lambda ks: {k: "red on the base" for k in ks})

    def test_a_class_with_a_failing_id_the_base_was_not_red_on_is_still_blamed(self):
        from sampo import train
        v = train.ShapeVerdict("red", "test_a.Cls", 1.0, "test_a.Cls", "test_a.Cls.test_new")
        self.assertEqual(train._drop_known(v, self.KNOWN), v)

    def test_only_the_class_with_the_new_id_stays_red(self):
        from sampo import train
        v = train.ShapeVerdict("red", "test_a.Cls, test_b.Other", 1.0, "test_a.Cls, test_b.Other", "test_a.Cls.test_new")
        got = train._drop_known(v, self.KNOWN)
        self.assertEqual((got.verdict, got.names, got.repo_reds), ("red", "test_a.Cls", "test_a.Cls"))

    def test_a_class_with_no_fresh_id_is_excused_as_before(self):
        from sampo import train
        v = train.ShapeVerdict("red", "test_a.Cls", 1.0, "test_a.Cls", "")
        self.assertEqual(train._drop_known(v, self.KNOWN).verdict, "green")

    def judged(self, ids, tests, fixes=(), source="trunk"):
        """The verdict on a run red on test_a.Cls through `ids`, when trunk's record names `tests` (None: it can't say)."""
        from sampo import train
        named = {} if tests is None else {"test_a.Cls": tests}
        with mock.patch.object(train, "_base_shape_cached", return_value=["test_a.Cls"] if source == "base" else []), \
                mock.patch.object(train, "_base_shape_tests", return_value=(tests or []) if source == "base" else []), \
                mock.patch.object(train, "_fix_classes", return_value=set(fixes)), \
                mock.patch.object(train, "_known_red", return_value={"test_a.Cls": 5}), \
                mock.patch.object(train, "_known_red_tests", return_value=named), \
                mock.patch.object(train, "_trunk_red_capture"), \
                mock.patch.object(train, "_just_merged_tests", return_value=set()), \
                mock.patch.object(train, "_flaky_classes", return_value=set()):
            v = train.ShapeVerdict("red", "test_a.Cls", 1.0, "test_a.Cls", "", tuple(ids))
            return train._drop_known(v, lambda ks: train._known_shape(object(), "main", "base", ks)).verdict

    def test_a_class_red_on_trunk_through_one_test_excuses_no_other_test_of_it(self):
        a, b = "test_a.Cls.test_a", "test_a.Cls.test_b"
        for source in ("trunk", "base"):
            with self.subTest(source=source):
                self.assertEqual(self.judged([a], [a], source=source), "green")
                self.assertEqual(self.judged([a, b], [a], source=source), "red", "the lane broke another test")
                self.assertEqual(self.judged([b], [a], fixes=["test_a.Cls"], source=source), "red", "an open FIX is no excuse for it")
        more = "test_a.Cls.(more)"
        for tests in ([a], [a, more]):
            self.assertEqual(self.judged([a, more], tests), "red", "a list that was cut off may hide a test trunk is not red on")

    def test_a_run_that_names_no_test_is_not_excused_by_a_record_that_names_some(self):
        a = "test_a.Cls.test_a"
        for source in ("trunk", "base"):
            with self.subTest(source=source):  # the class's process died: that is no failure of test_a
                self.assertEqual(self.judged([], [a], fixes=["test_a.Cls"], source=source), "red")

    def test_a_trunk_red_with_no_test_to_compare_needs_an_open_fix(self):
        a = "test_a.Cls.test_a"
        for ids, source in (([a], "trunk"), ([], "trunk"), ([a], "base"), ([], "base")):
            with self.subTest(ids=ids, source=source):
                self.assertEqual(self.judged(ids, None, source=source), "red")
                self.assertEqual(self.judged(ids, None, fixes=["test_a.Cls"], source=source), "green")


class PilotSweepRequestRace(unittest.TestCase):  # T-14970: a land's code-change request survives a sweep that takes the lock
    def _plan(self):
        from sampo import lanepilot
        t = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, t, True)
        return types.SimpleNamespace(dir=t, root=t), os.path.join(t, lanepilot.SWEEP_DIR)

    def test_refused_start_with_a_sweep_now_holding_the_lock_keeps_the_request(self):
        from sampo import pilotsig
        p, directory = self._plan()
        with mock.patch.object(pilotsig, "_off", return_value=False), \
                mock.patch.object(train, "_start_pilot_sweep", return_value=False), \
                mock.patch.object(c, "lock_held", side_effect=[False, True]):
            train._changed_pilot_sweep(p, request=True)
        self.assertTrue(os.path.isdir(os.path.join(directory, "code-changed")), "the request is kept for the next sweep")

    def test_a_started_sweep_takes_the_request(self):
        from sampo import pilotsig
        p, directory = self._plan()
        with mock.patch.object(pilotsig, "_off", return_value=False), \
                mock.patch.object(train, "_start_pilot_sweep", return_value=True), \
                mock.patch.object(c, "lock_held", return_value=False):
            train._changed_pilot_sweep(p, request=True)
        self.assertFalse(os.path.exists(os.path.join(directory, "code-changed")), "a started sweep delivers it")


class ExcuseSitesKnownRed(unittest.TestCase):
    """T-5982: every function of train.py, lanes.py and cli.py that excuses or forgives a red (inherited, base red,
    known red, baseline, forgiven) consults the lane's own tests, or is listed here with the reason it need not. A new
    excuse site fails this until it does one or the other, so a lane's own tests are never excused by a path nobody swept."""
    # inherit(?!able): os.set_inheritable (an fd's flag, T-5733's land handoff) is no excuse; every other name with
    # "inherit" in it still is (inherited, inherit_ldd, _inherit_lane)
    EXCUSE = re.compile(r"inherit(?!able)|base_red|known_red|base_bad|base_green|base_shape|forgiv|excus|trunk_red|based\b|"
                        r"known_bad|baseline|known_flaky")
    OWN = re.compile(r"is_own_test|own_test_modules|_lane_own|owned_of|own_tests|_known_own|_pm_own_mods|_pm_own_files|"
                     r"^owns?$")
    SEEDS = {
        "train.py": ["base_split", "base_red", "_base_red_once", "_probe_once", "_fix_open", "_red_waiting", "_live_shape",
                     "_shape_cull"],
        "lanes.py": ["_pm_judge", "_pm_verify_claimed", "pm_quarantine"],
        "cli.py": ["_close_affected"],
    }
    ALLOW = {  # (file, function): why it needs no own set
        ("lanes.py", "_pm_clear_inherited"): "clears trunk's recorded reds only after a whole-suite green on sha; it removes excuses and excuses nothing",
        ("train.py", "_shape_stage"): "T-12806: excuses nothing itself: its trunk comparison is _shape_trunk_forgive, which takes the lane's own test modules (own_test_modules) before any class is forgiven",
        ("train.py", "_base_red"): "runs the base once and hands the lane's own set to _base_red_once, which decides",
        ("train.py", "_base_red_capture"): "captures a FIX for a red already decided inherited by base_split/_base_red_once",
        ("train.py", "_trunk_red_files"): "T-13310: lists the files trunk changed since its last red base for the hazard card; it "
                                          "decides nothing about any lane's red and excuses nothing",
        ("train.py", "_trunk_red_files_shown"): "T-13310: the red event's display of _trunk_red_files ('(could not be read)' for "
                                                "an unreadable blame); it decides nothing and excuses nothing",
        ("train.py", "_base_shape_entry"): "validates the base's kept entry only; _fresh_shape decides with the lane's own set",
        ("train.py", "_base_shape_cached"): "caches the base's own red list; the forgiveness is _live_shape/_shape_cull",
        ("train.py", "base_red_known"): "T-10645: reads the cached base run for the builder brief; it excuses no lane",
        ("lanes.py", "base_red_lines"): "T-10645: tells a builder at spawn which classes are red on trunk; it excuses nothing",
        ("train.py", "_base_shape_red"): "computes the base's red list only; _live_shape/_shape_cull decide who it forgives",
        ("train.py", "_base_shape_rerun"): "reruns the base's shape classes only; the forgiveness stays in _live_shape",
        ("train.py", "_base_shape_tests"): "reads the base's failing test ids only; _fresh_shape decides with the lane's own set",
        ("train.py", "_trunk_red_capture"): "files a FIX for a red already decided trunk's; it excuses nothing",
        ("cli.py", "_baseline_text"): "the text of the urgent baseline FIX a red full gate files; it excuses nothing",
        ("train.py", "_land_trains"): "T-4412: asks _known_red only which of a parked lane's own failing classes are red on trunk; a retried lane is queued into a train whose gates run its own tests again",
        ("train.py", "clear_fixed_parks"): "T-7881: absence of a known red only offers the lane for another attempt. "
                                            "The train still gates the lane and its own tests.",
        ("train.py", "retry_left"): "T-4412: the same question for a left-out lane: it queues the lane again, and the train's gates run its own tests; it excuses nothing",
        ("train.py", "_union_proof"): "'based' here is a git base, not an excuse",
        ("train.py", "base_check"): "delegates to base_split, which takes the lane's own set",
        ("train.py", "shape_split"): "calls _live_shape/_shape_cull with own=own_tests",
        ("train.py", "base_judged"): "nested in shape_split: refuses a repo-shape red whose base run has no verdict; "
                                     "it stops the land and forgives nothing",
        ("train.py", "rerun_base"): "T-10842: reruns one class on the base and keeps a red there; known_in, its only reader, "
                                    "leaves out the lanes' own tests (c.is_own_test) before it excuses anything",
        ("train.py", "_known_red"): "asks run.py which classes are red on trunk; _red_waiting removes the lane's own first",
        ("train.py", "_fresh_run"): "T-10727: runs only the lane's own test modules (_fresh_modules: core.own_test_modules); "
                                    "a red that is red on trunk too gives no verdict ('cut'), never a pass: the train still judges it",
        ("lanes.py", "merge"): "'based' here is a git base, not an excuse",
        ("lanes.py", "based"): "nested in merge: a git base, not an excuse",
        ("lanes.py", "_pm_missing_inputs"): "Checks for the replay baseline file before starting the suite. "
                                              "A missing file stops verification. This function never reads a test verdict.",
        ("lanes.py", "trunk_red_owned"): "T-8894: reads the classes an open trunk-red task owns from its meta; it judges no test",
        ("lanes.py", "trunk_red_owners"): "T-8894: lists the open tasks that own trunk-red classes (briefs only); it excuses nothing",
        ("lanes.py", "trunk_red_owner"): "T-8894: names the open task owning a class set so a sighting joins it; it excuses nothing",
        ("lanes.py", "_trunk_red_sighting"): "T-8894: logs a trunk-red sighting on the owning task (the classes are already "
                                             "decided inherited, own excluded); it excuses nothing",
        ("lanes.py", "trunk_red_key"): "T-14969: builds the title of the trunk-red task from classes already judged; it excuses nothing",
        ("lanes.py", "trunk_red_capture"): "T-8894: files or joins the one trunk-red task for classes the caller already judged "
                                           "inherited (own excluded); it changes no verdict",
        ("lanes.py", "_pm_behind_settle"): "T-5083: checks the first parent for identical failing lines",
        ("lanes.py", "_pm_trunk_red"): "files a FIX for the classes _pm_judge already decided inherited (own excluded)",
        ("lanes.py", "_pm_known_red"): "lists the inherited records _pm_trunk_red wrote (own excluded when written); it excuses nothing",
        ("lanes.py", "_pm_trunk_red_culprit"): "T-10453: bisects a trunk red to the lane that turned it red (its probes and the "
                                               "budget); it excuses nothing, the verdict is the caller's",
        ("lanes.py", "_trunk_red_probe_cap"): "T-10453: reads the probe budget (FM_TRUNK_RED_PROBES); it excuses nothing",
        ("lanes.py", "_trunk_red_probe_cmd"): "T-10453: builds the bisect's probe command (classes run alone, skipped where "
                                              "they are absent); it excuses nothing",
        ("lanes.py", "_trunk_red_bisected"): "T-10453: reads whether an open trunk-red FIX already holds its bisect; it "
                                             "excuses nothing",
        ("lanes.py", "_pm_green_at"): "reruns those inherited classes on a due sweep (T-6573); a rerun failure holds the merge "
                                      "pending, it excuses no red, and the lane's own tests were never in those records",
        ("lanes.py", "_pm_known_rerun"): "T-6573: runs trunk's inherited classes alone in a tree before a sweep's whole suite and "
                                         "returns (code, output); its callers _pm_green_at/pm_verify hold on a failure and "
                                         "_pm_known_stands decides, so it excuses no red and judges no lane's tests",
        ("lanes.py", "_pm_semantic"): "T-5791: files an express FIX for repo-shape classes the merged lane passed alone "
                                      "(_pm_green_alone, its own brief's check_shape) and does not revert; it excuses no test",
        ("lanes.py", "_pm_pass"): "T-9594: excuses only what _pm_excused returns for every pending record, which leaves "
                                  "out each record's own test modules (c.is_own_test)",
        ("lanes.py", "_pm_check"): "T-9079: excuses a red or conflict record only when _pm_excused says so, which leaves out "
                                   "the record's own test modules (c.is_own_test); with no lanes named it stays strict",
        ("lanes.py", "_base_red_classes"): "T-10640: lists the base-red captures' classes for a brief's foresight card; "
                                           "it excuses nothing",
        ("lanes.py", "foresight_card"): "T-10640: writes the brief's foresight card, base-red classes among its lines; "
                                        "it judges no test",
        ("cli.py", "_concern_links"): "inherit_concerns is a concern-link option, not a red excuse",
        ("cli.py", "_cmd_check"): "sampo check (the main thread's tree), not a lane gate; it only calls _baseline",
        ("cli.py", "_baseline"): "captures a baseline FIX from an unchanged tree sampo check ran; no lane's tests are judged",
        ("cli.py", "_no_target_smoke"): "T-7044: excuses only a plain `sampo smoke` run that answers NO_TARGET (smoke.is_check), "
                                        "never a test file; the lane's own tests are not among the runs it sees",
        ("cli.py", "_known_flaky"): "reads the flaky list for _baseline's capture; no lane's tests are judged",
        ("cli.py", "task_prove"): "T-6108 (a rule the culprit states): a test-only diff's own changed tests prove a FIX "
                                  "from the start tree, where they must fail by name; they are proved, never excused",
        ("cli.py", "record"): "task_prove's nested writer: labels the evidence line of the baseline proof above; decides nothing",
        # T-7922: T-7667's baseline close; _baseline_forgiven is the one that decides, and it takes the diff's own set
        ("cli.py", "_baseline_red"): "reads the base run's reds and the filed classes for _baseline_forgiven; decides nothing",
        ("cli.py", "_baseline_scope"): "writes the close's lines naming what _baseline_forgiven forgave and why; decides nothing",
        ("cli.py", "_task_finish_body"): "calls _baseline_forgiven, which refuses a red in the baseline diff's own tests (c.is_own_test)",
        # T-8434: T-7044's no-target smoke; it excuses only a plain `sampo smoke` that says it has no target, and only when
        # every red run left is one: no test of any lane is excused by it
        ("cli.py", "_no_target_smoke"): "excuses only red `sampo smoke` runs that say NO_TARGET, and only when every red run "
                                        "is one; a red test is never excused by it",
        # T-12730: these name trunk-red or inherited in passing; none of them excuses a red test
        ("lanes.py", "trunk_heartbeat"): "T-10454: runs trunk HEAD's whole suite in a throwaway worktree and files a red as a "
                                         "trunk-red FIX through trunk_red_capture; it judges no lane's own tests",
        ("cli.py", "_check_trunk_red"): "T-10848: validates FIX type and syntax of class names for the task editor",
        ("cli.py", "task_set"): "T-10848: edits the FIX class list through _check_trunk_red without judging results",
        ("cli.py", "_fold_trunk_red"): "T-9975: folds duplicate open trunk-red FIX tasks already on disk; it excuses no test",
        ("cli.py", "cmd_next"): "shares the next-task snapshot with duplicate cleanup and reloads on change. "
                                "It does not examine test results or authorize landing a failing lane.",
        ("cli.py", "_invoke"): "dispatches _fold_trunk_red only for fold and judges no test",
        ("cli.py", "_narrow_links"): "removes known red classes from reuse so they run again",
    }

    def allowed(self):
        """The table's reasons and the ones written where the site is (T-10739)."""
        marked = site_marks("excuse-site")
        self.assertFalse(set(marked) & set(self.ALLOW), "a site is marked or in the table, not both")
        return {**self.ALLOW, **marked}

    @classmethod
    def tearDownClass(cls):
        cls.funcs.cache_clear()
        super().tearDownClass()

    @classmethod
    @functools.lru_cache(maxsize=1)
    def funcs(cls):
        """The four checks read the same three modules. Share their identifier sets for this class run only."""
        out = {}
        for f in cls.SEEDS.keys() | {"train.py", "lanes.py", "cli.py"}:
            with open(os.path.join(LIB, "sampo", f), encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for fn in ast.walk(tree):
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                ids = {fn.name}
                for n in ast.walk(fn):
                    if isinstance(n, ast.Name):
                        ids.add(n.id)
                    elif isinstance(n, ast.Attribute):
                        ids.add(n.attr)
                    elif isinstance(n, ast.arg):
                        ids.add(n.arg)
                    elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        ids.add(n.name)
                out.setdefault((f, fn.name), set()).update(ids)
        return out

    def test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not(self):
        funcs = self.funcs()
        bad = sorted(k for k, ids in funcs.items()
                     if any(self.EXCUSE.search(i) for i in ids) and not any(self.OWN.search(i) for i in ids)
                     and k not in self.allowed())
        self.assertLessEqual(len(self.ALLOW), 68, "the table only shrinks: write the reason where the site is, # excuse-site: WHY")
        self.assertEqual(bad, [], "an excuse site that never asks which tests the lane owns: take the lane's own set "
                                  "(c.is_own_test) or write # excuse-site: WHY on its def line")

    def test_the_fix_class_editors_reference_only_the_class_name_validator(self):
        # A future call to a verdict helper in either editor needs a fresh review.
        for name in ("task_set", "_check_trunk_red"):
            hits = {i for i in self.funcs()[("cli.py", name)] if self.EXCUSE.search(i)}
            self.assertEqual(hits, {"_check_trunk_red"}, name)

    def test_the_named_excuse_sites_each_consult_the_lanes_own_tests(self):
        funcs = self.funcs()
        for f, names in self.SEEDS.items():
            for n in names:
                self.assertIn((f, n), funcs, f"{f}:{n} is gone: update SEEDS")
                self.assertTrue(any(self.OWN.search(i) for i in funcs[(f, n)]), f"{f}:{n} no longer consults own tests")

    def test_the_allowlist_holds_no_stale_or_reasonless_entry(self):
        funcs = self.funcs()
        for k, why in self.allowed().items():
            self.assertIn(k, funcs, f"{k} is gone: drop it from ALLOW")
            self.assertTrue(why.strip(), f"{k} has no reason")
            self.assertTrue(any(self.EXCUSE.search(i) for i in funcs[k]),
                            f"{k} is no excuse site any more: drop it from ALLOW")

    def test_the_base_red_put_back_and_the_base_split_ask_the_lane_not_a_frozen_list(self):
        funcs = self.funcs()
        self.assertIn("owned_of", funcs[("train.py", "base_red")])
        self.assertIn("_known_own", funcs[("train.py", "base_split")])
        self.assertNotIn("own_tests", funcs[("train.py", "base_split")])  # the None-collapsing list is not what it reads

    def test_a_lane_whose_diff_is_unknown_is_unlisted_and_adds_no_module_to_the_others(self):
        owned = {"a": ["test_a"], "b": None, "c": ["test_c", "test_a"]}.get
        self.assertEqual(train._unlisted(["a", "b", "c"], owned), ["b"])
        self.assertEqual(train._known_own(["a", "b", "c"], owned), ["test_a", "test_c"])
        self.assertEqual(train._known_own(["b"], owned), [])
        self.assertEqual(train._unlisted(["a", "c"], owned), [])


class PmKnownRed(ForemanTestCase):
    """T-5982: the behind-verify excuses a class red on the merge's first parent too (inherited, no revert), except a test
    file the merge itself changed: that class stays the merge's and the merge is reverted."""
    SUITE = "[ -f base_red.txt ] && echo 'FAIL: t (test_m.A.t)' && exit 1; exit 0"  # test_m.A is red while base_red.txt exists

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        for k in ("FM_POSTMERGE_CMD", "FM_POSTMERGE_RERUN"):
            os.environ[k] = self.SUITE
            self.addCleanup(os.environ.pop, k, None)
        self.tid = self.fm_json("task", "new", "Landed", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                "--step", "s")["id"]

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True).stdout.strip()

    def land(self, name):
        self.git("checkout", "-qb", f"b-{name}")
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(name)
        self.git("add", "-A")
        self.git("commit", "-qm", name)
        self.git("checkout", "-q", "-")
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {name}", f"b-{name}")
        sha = self.git("rev-parse", "HEAD")
        with mock.patch.object(slanes, "pm_spawn"):
            slanes.pm_record(self.p, sha, self.tid, self.repo)
        return sha

    def test_a_merge_that_changed_the_red_test_file_answers_for_it_and_is_not_inherited(self):
        slanes.pm_set(self.p, self.land("base_red.txt"), state="green")  # test_m.A red on trunk before the merge
        sha = self.land("test_m.py")  # the merge's own test file: its class is the merge's
        slanes.pm_run(self.p, self.repo)
        r = slanes.pm_records(self.p)[sha]
        self.assertEqual((r["state"], r["classes"]), ("kept", ["test_m.A"]))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "test_m.py")), "it stays on trunk")

    def test_a_merge_whose_task_criterion_names_the_red_module_answers_for_it_and_is_not_inherited(self):
        """A merge that changed no test file, its task's own criterion runs the module: red there is the merge's."""
        self.tid = self.fm_json("task", "new", "Names it", "--type", "FEATURE", "--tier", "S", "--ac",
                                "ok :: python3 plugin/tests/run.py test_m -k stale", "--step",
                                "write plugin/tests/run.py")["id"]  # T-8273: a verify on a missing file needs a step that writes it
        slanes.pm_set(self.p, self.land("base_red.txt"), state="green")
        sha = self.land("other.txt")
        slanes.pm_run(self.p, self.repo)
        r = slanes.pm_records(self.p)[sha]
        self.assertEqual((r["state"], r["classes"]), ("kept", ["test_m.A"]))
        self.assertEqual(slanes._pm_own_mods(self.p, [self.tid]), ["test_m"])

    def test_a_merge_that_changed_no_test_file_inherits_the_trunks_red(self):
        slanes.pm_set(self.p, self.land("base_red.txt"), state="green")
        sha = self.land("other.txt")
        slanes.pm_run(self.p, self.repo)
        r = slanes.pm_records(self.p)[sha]
        self.assertEqual((r["state"], r["classes"]), ("inherited", ["test_m.A"]))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "other.txt")), "not reverted")


class ReviewBeforeTrain(LeftoverBase):
    """T-5968: the 15:01 live land trained lanes whose builder had only returned, unreviewed (T-5706's round 6 and T-5884
    reached trunk that way and turned tests red). A lane trains only once its review is recorded at its tip, in both modes."""
    HELD = "held: not reviewed at this tip"
    merge_reviewed = False  # the fixture never stamps a merge's lane: that is the hold under test

    def unreviewed(self, n=1, **kw):
        tid = self.lane(n, f"rev{n}.txt", when=test_lane_land.OLD, reviewed=False, **kw)
        self.returned(tid, f"Lane {n}")
        return tid

    def hold(self, tid):
        b = self.brief(tid)
        with self.in_project():
            return train._lane_hold(self.p, b, train._lane_tip(self.repo, b), self.repo)

    def test_a_live_lane_with_no_review_is_held_and_asked_of_the_pilot(self):
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        self.assertTrue((self.hold(tid) or "").startswith(self.HELD), self.hold(tid))
        asked = []
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}  # the ask is made only where a land may background
        with mock.patch.object(train, "_ask_pilot", lambda p, t, again=False: asked.append(t)), mock.patch.dict(os.environ, env, clear=True):
            got, err, events = self.run_land()
        self.assertEqual(asked, [tid], "the land asks the lane pilot once")
        self.assertNotIn(("train", [tid]), events)
        self.assertNotIn("rev1.txt", self.git("ls-files"), "nothing reached trunk")

    def test_the_gated_train_holds_it_too(self):
        tid = self.unreviewed()
        self.assertTrue((self.hold(tid) or "").startswith(self.HELD))
        r = self.train(tid, check=False)
        self.assertNotIn("rev1.txt", self.git("ls-files"), r.stdout + r.stderr)
        self.assertIn(self.HELD, r.stdout + r.stderr)

    def test_lane_train_and_first_and_merge_hold_it_in_live_mode(self):
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        for argv in (("lane", "train", tid), ("lane", "train", tid, "--first"), ("lane", "merge", tid),
                     ("lane", "merge", tid, "--unverified")):
            r = self.fm(*argv, check=False)
            self.assertNotIn("rev1.txt", self.git("ls-files"), f"{argv}: {r.stdout + r.stderr}")
        self.assertIn("not reviewed at this tip", self.fm("lane", "merge", tid, check=False).stderr)

    def test_audits_on_the_lane_tree_or_an_accept_release_it(self):
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        path = self.brief(tid).meta["lane"]
        self.assertTrue(self.hold(tid))
        self.fm("task", "audit", tid, "self", "one reviewer pass on the branch", "no findings", cwd=path)
        self.assertFalse(self.hold(tid), self.hold(tid))
        accepted = self.unreviewed(2)
        self.stamp_accepted(accepted)
        self.assertFalse(self.hold(accepted))

    def test_audits_for_a_later_tree_never_release_an_earlier_tip(self):  # T-5968 review 1: the tip argument is read
        tid = self.unreviewed()
        path = self.brief(tid).meta["lane"]
        old = self.git("rev-parse", "HEAD", cwd=path)
        with open(os.path.join(path, "later.txt"), "w") as f:
            f.write("later\n")
        self.git("add", "later.txt", cwd=path)
        self.git("commit", "-qm", "later", cwd=path)
        self.fm("task", "audit", tid, "self", "one reviewer pass on the branch", "no findings", cwd=path)
        new = self.git("rev-parse", "HEAD", cwd=path)
        b = self.brief(tid)
        self.assertEqual(slanes.review_hold(b, new), "", "the audits cover the tip they were recorded at")
        self.assertTrue(slanes.review_hold(b, old).startswith(self.HELD), "but never the tip before it")

    def test_an_accepted_lane_trains_as_before(self):
        self.fm("lane", "mode", "live")
        tid = self.lane(1, "ok.txt", when=test_lane_land.OLD)
        self.returned(tid)
        self.assertFalse(self.hold(tid))
        self.train(tid)
        self.assertIn("ok.txt", self.git("ls-files"))

    def test_a_tip_that_moved_after_the_accept_is_held_until_reviewed_again(self):
        self.fm("lane", "mode", "live")
        tid = self.lane(1, "moved.txt", when=test_lane_land.OLD)
        path = self.brief(tid).meta["lane"]
        self.assertFalse(self.hold(tid))
        with open(os.path.join(path, "more.txt"), "w") as f:
            f.write("later\n")
        self.git("add", "more.txt", cwd=path)
        self.git("commit", "-qm", "after the accept", cwd=path)
        self.assertTrue((self.hold(tid) or "").startswith(self.HELD))
        self.fm("lane", "train", tid, check=False)
        self.assertNotIn("moved.txt", self.git("ls-files"))
        self.stamp_accepted(tid)
        self.assertFalse(self.hold(tid))

    def test_the_ask_goes_to_pilotsig_once_and_never_raises(self):
        from sampo import pilotsig
        with mock.patch.object(pilotsig, "spawn", return_value=None) as sp:
            train._ask_pilot(self.p, "T-1")
        sp.assert_called_once_with(self.p, "T-1", again=False)
        err = io.StringIO()
        with mock.patch.object(pilotsig, "spawn", side_effect=OSError("no fork")), contextlib.redirect_stderr(err):
            train._ask_pilot(self.p, "T-1")
        self.assertIn("no review started", err.getvalue())

    def test_a_returned_but_unaccepted_lane_is_never_trained_by_the_live_land(self):
        # the 16:44 land trained T-5968's own first commit this way: the builder had returned, nothing had accepted it
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        self.assertFalse(self.brief(tid).meta.get("accepted_tip"))
        got, err, events = self.run_land()
        self.assertEqual([e for e in events if e[0] in ("train", "trained")], [], err)
        self.assertNotIn("rev1.txt", self.git("ls-files"), "nothing reached trunk")
        self.assertIn("not reviewed at this tip", err + str(got))

    def ask_state(self, tid, **meta):
        b = self.brief(tid)
        b.meta.update(meta)
        return b

    def test_the_hold_line_says_what_became_of_the_pilot(self):  # T-5968 review 3
        from sampo import pilotsig
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        tip = train._lane_tip(self.repo, self.brief(tid))
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        with self.in_project(), mock.patch.dict(os.environ, env, clear=True):
            b = self.brief(tid)
            self.assertEqual(train._review_ask(self.p, b, tip, False, set())[0], " [lane pilot: off; review it by hand]")
            with mock.patch.object(pilotsig, "held", return_value=True):
                note, reviewing = train._review_ask(self.p, b, tip, True, set())
            self.assertEqual((note, reviewing), (" [lane pilot: reviewing it now]", True))
            asked = set()
            with mock.patch.object(pilotsig, "held", return_value=False), \
                    mock.patch.object(pilotsig, "spawn", return_value=4242) as sp:
                self.assertEqual(train._review_ask(self.p, b, tip, True, asked), (" [lane pilot: asked]", True))
                sp.assert_called_once_with(self.p, tid, again=False)
                note, reviewing = train._review_ask(self.p, b, tip, True, asked)
                self.assertEqual((note, reviewing), (" [lane pilot: asked, none running now]", False))
                self.assertEqual(sp.call_count, 1, "once per land")
            with mock.patch.object(pilotsig, "held", return_value=False), mock.patch.object(pilotsig, "spawn", return_value=None):
                self.assertEqual(train._review_ask(self.p, b, tip, True, set()), (" [lane pilot: not started]", False))
            ret = "2026-11-22T16:00:00"
            reported = self.ask_state(tid, builder_returned=ret, pilot_done_for=ret, pilot_done_tip=tip, pilot_outcome="changes")
            with mock.patch.object(pilotsig, "held", return_value=False), mock.patch.object(pilotsig, "spawn") as sp:
                note, reviewing = train._review_ask(self.p, reported, tip, True, set())
            self.assertEqual((note, reviewing), (" [lane pilot: reported changes at this tip and recorded no review]", False))
            sp.assert_not_called()
            moved = self.ask_state(tid, builder_returned=ret, pilot_done_for=ret, pilot_done_tip="0" * 40, pilot_outcome="changes")
            with mock.patch.object(pilotsig, "held", return_value=False), \
                    mock.patch.object(pilotsig, "spawn", return_value=4243) as sp:
                note, reviewing = train._review_ask(self.p, moved, tip, True, set())
            self.assertEqual((note, reviewing), (" [lane pilot: asked again, the tip moved since it reported]", True))
            sp.assert_called_once_with(self.p, tid, again=True)

    def test_a_land_of_only_review_held_lanes_waits_for_the_pilot_and_trains_the_lane_it_accepted(self):  # T-5968 review 3
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        looks = []

        def ask(p, b, sha, background, asked):
            looks.append(len(looks))
            if len(looks) == 3:
                self.stamp_accepted(tid)  # the pilot's accept lands while the land waits
            return " [lane pilot: reviewing it now]", True
        with mock.patch.object(train, "_review_ask", ask), mock.patch.object(train, "STALE_POLL_S", 0.0), \
                mock.patch.object(train, "CLOSE_POLL_S", 0.01), mock.patch.dict(os.environ, env, clear=True):
            got, err, events = self.run_land()
        self.assertGreaterEqual(len(looks), 3, "the land kept looking while the pilot was at work")
        self.assertIn(("train", [tid]), events, err)
        self.assertIn("rev1.txt", self.git("ls-files"))

    def test_an_active_delta_review_is_never_mistaken_for_a_capped_changes_ask(self):
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        b = self.brief(tid)
        b.meta["accepted_tip"] = self.git("rev-parse", "HEAD")
        c.save_brief(self.p, b)
        looks = []

        def ask(p, b, sha, background, asked):
            looks.append(sha)
            if len(looks) == 3:
                self.stamp_accepted(tid)
            return " [lane pilot: reviewing it now]", True

        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        with mock.patch.object(train, "_review_ask", ask), mock.patch.object(train, "STALE_POLL_S", 0.0), \
                mock.patch.object(train, "CLOSE_POLL_S", 0.01), mock.patch.object(train, "STALE_WAIT_S", 30), \
                mock.patch.dict(os.environ, env, clear=True):
            _, err, events = self.run_land()
        self.assertIn(("train", [tid]), events, err)
        self.assertNotIn("dead_ask_said", self.brief(tid).meta)

    def test_an_old_notice_at_a_delta_cannot_suppress_a_review_after_cooldown(self):
        self.fm("lane", "mode", "live")
        tid = self.unreviewed()
        b = self.brief(tid)
        tip = train._lane_tip(self.repo, b)
        b.meta.update(accepted_tip=self.git("rev-parse", "HEAD"), dead_ask_said=tip,
                      pilot_exc_tip=tip, pilot_exc_tries="1", pilot_exc_at=c.iso(c.clock().timestamp() - 3600))
        c.save_brief(self.p, b)
        env = {k: v for k, v in os.environ.items() if k != "FOREMAN_NO_BACKGROUND"}
        with mock.patch.object(train, "_ask_pilot", return_value=None) as start, mock.patch.dict(os.environ, env, clear=True):
            _, err, events = self.run_land()
        start.assert_called_once()
        self.assertNotIn(("train", [tid]), events, err)
        self.assertIn(self.HELD, err)

    def test_a_new_change_request_in_the_same_train_invalidates_a_green_review(self):
        tid, memo = self.unreviewed(), {}
        self.stamp_accepted(tid)
        b = self.brief(tid)
        tip = train._lane_tip(self.repo, b)
        with self.in_project():
            self.assertFalse(slanes.review_hold(b, tip, memo))
            b.meta["changes_asked"] = "new-round"
            self.assertIn("changes_asked", slanes.review_hold(b, tip, memo))
            b.meta.pop("changes_asked")
            self.assertFalse(slanes.review_hold(b, tip, memo))
            b.meta.pop("accepted_tip")
            self.assertTrue(slanes.review_hold(b, tip, memo).startswith(self.HELD))

    def test_a_review_memo_tracks_replaced_evidence_and_expires_even_when_green(self):
        b, memo = self.brief(self.unreviewed()), {}
        tip = train._lane_tip(self.repo, b)
        with mock.patch.object(slanes, "_review_hold", side_effect=["", "changed", "", "expired"]) as look, \
                mock.patch.object(b, "audits", return_value=[("owner", "now", "a")]) as audits, \
                mock.patch.object(slanes.time, "monotonic", return_value=0) as clock:
            self.assertFalse(slanes.review_hold(b, tip, memo))
            self.assertFalse(slanes.review_hold(b, tip, memo))
            audits.return_value = [("owner", "now", "b")]
            self.assertEqual(slanes.review_hold(b, tip, memo), "changed")
            b.meta["reviewed_tip"] = tip
            self.assertFalse(slanes.review_hold(b, tip, memo))
            clock.return_value = slanes.REVIEW_MEMO_S
            self.assertEqual(slanes.review_hold(b, tip, memo), "expired")
            self.assertEqual(look.call_count, 4)

    def test_the_review_look_is_made_once_per_lane_and_tip_in_a_land(self):  # T-5968 review 4
        tid = self.unreviewed()
        b = self.brief(tid)
        tip = train._lane_tip(self.repo, b)
        memo, calls = {}, []
        real = slanes._review_hold
        with self.in_project(), mock.patch.object(slanes, "_review_hold", lambda *a, **k: calls.append(1) or real(*a, **k)):
            first = train._lane_hold(self.p, b, tip, self.repo, memo)
            for _ in range(5):
                train._lane_hold(self.p, b, tip, self.repo, memo)
        self.assertTrue(first.startswith(self.HELD))
        self.assertEqual(len(calls), 1, "five more polls read the memo")
        self.stamp_accepted(tid)
        with self.in_project():
            self.assertFalse(train._lane_hold(self.p, self.brief(tid), tip, self.repo, memo), "an accept is seen at once")


class EveryPathToTrunkIsReviewed(unittest.TestCase):
    """T-5968 class sweep: every call site that moves lane commits onto a trunk (a git merge, a fast-forward, the train's
    merge, lanes.merge, a land_holds call) is in one of two tables, so a new path fails here until it is placed: GATED
    (the function reaches lanes.review_hold, directly or through land_holds without review=False) or ALLOWED with the
    reason it needs no lane review."""
    GATED = {
        ("lanes.py", "merge"): "land_holds, the shared hold, before its git merge (lane merge, race pick, hand close)",
        ("lanes.py", "pick"): "lanes.merge",
        ("lanes.py", "_cmd_lane"): "lanes.merge",  # T-13430 review 3: cmd_lane's land stage runs first, then this body
        ("lanes.py", "land_holds"): "calls review_hold first",
        ("train.py", "_held"): "land_holds: every train hold (--first, lane train, the land) runs it",
        ("train.py", "_lane_hold"): "review_hold: the land's lane selection, so an unreviewed lane is never batched",
        ("train.py", "accept"): "review_hold on the proposed stamp before the lane is queued",
        ("lanepilot.py", "gate"): "review_hold before reusing a review",
        ("lanepilot.py", "_awaiting"): "review_hold identifies accepted tips that still need independent review",
        ("lanepilot.py", "_accept_once"): "review_hold on the accepted revision before reporting success",
        ("train.py", "prefetch_run.check"): "land_holds with review on: runs a lane's checks ahead only past the holds; moves no commit",
        ("train.py", "_run"): "trains only lanes _holds (_held) let through",
        ("train.py", "_publish_wave"): "T-5007: rechecks review_hold on every child before advancing big/ID",
        ("train.py", "_run.merge1"): "trains only lanes _holds (_held) let through",
        ("train.py", "_batch_once"): "trains only lanes _holds (_held) let through",
        ("train.py", "_shape_batch_once"): "trains only lanes _holds (_held) let through",
        ("train.py", "_merge_in"): "trains only lanes _holds (_held) let through",
        ("train.py", "_fast_forward"): "fast-forwards only the batch _run built from held-checked lanes",
        ("serve.py", "_integrate_asked"): "review_hold on the tip the builder left, before the land stage is asked and its rebase (test_land_doors)",
        # T-10590: the fast merge (sampo lane merge --now) replays every lane's land_holds before any merge
        ("fastmerge.py", "_holds.one"): "is lanes.land_holds with review on: review_hold first",
        ("fastmerge.py", "_close_merged.hold"): "T-12609 checks review_hold at the landed tip again under the close claim",
        ("fastmerge.py", "_built"): "merges into its scratch tree only the lanes _holds let through",
        ("fastmerge.py", "_publish"): "_land's last step: fast-forwards trunk only to the batch _built made from held-checked, judged lanes",
    }
    ALLOWED = {
        ("lanes.py", "_start"): "fast-forwards the lane's own new branch to its base (the helper of the start entry)",
        ("big.py", "_close_task"): "big/ID has no lane tip: _unreviewed holds every commit no child was reviewed at (test_big_join.PieceNobodyReviewed)",
        ("big.py", "_merge"): "_close_task's merge of big/ID",
        ("pr.py", "train"): "pull requests are reviewed on GitHub, not as lanes (review=False)",
        ("secscan.py", "run_engines"): "T-10525: its merge is secscan.merge, a ledger merge of findings; the engines read the tree and move no lane commit",
        ("lanes.py", "_start"): "fast-forwards the lane's own new branch to its base (T-7053 moved it from start to _start)",
        ("lanes.py", "_held_stalls"): "the andon reads review_hold to count finished lanes held past a land; it moves no commit",
        ("lanes.py", "_trial_verify"): "T-4257: a trial merge of the lane with trunk in a scratch worktree (bisecthunk.scratch_worktree), nothing reaches a trunk",
        ("lanes.py", "_review_held"): "T-10336: builder_brief reads review_hold to leave review-held lanes out of its caps; it moves no commit",
        ("lanes.py", "review_hold_now"): "T-11014: review_hold on the brief as it stands now; moves no commit (its callers, the re-judge in fastmerge._land and train._run, are gated)",
        # T-11921 (T-10644): lane preflight reads the refusals accept, close and the land would give; land_holds runs with
        # review=False and record=False, and the review hold is read by review_hold itself: it stamps and moves nothing
        ("lanes.py", "preflight"): "the read-only preflight: it lists what accept, close and the land would refuse, records and merges nothing",
        # T-10524: secscan.ingest_file's merge is the findings ledger's (secscan.merge: SARIF findings into a JSON file under the
        # state folder), not git's: no lane commit reaches a trunk
        ("secscan.py", "ingest_file"): "merges SARIF findings into the project's security ledger under the state folder, not a lane commit",
        # T-5748: merges trunk INTO the changes-asked lane's own branch (its tip moves, no trunk does); the land re-merges it
        # T-8869: and commits a dead builder's uncommitted files there as WIP first (the same branch)
        ("lanes.py", "changes_brief"): "merges trunk into the lane's own branch, reaching no trunk: the land re-merges and re-audits",
        # T-4349: sampo lane sync merges trunk (or lane --onto's accepted tip) INTO the lane's own branch, in its worktree
        # T-13905: sync_lane's merge, resolve and commit now live in this helper (sync_lane backs them out on any failure)
        ("lanes.py", "_sync_merge"): "merges trunk or another lane's accepted tip into this lane's own branch, reaching no trunk: "
                                     "the land re-merges and re-audits the lane",
        ("louhi.py", "_lanes_drill.do"): "a drill's scratch repo",
        ("mapmerge.py", "main"): "merges map files, not lane commits",
        # T-7922: T-7750 builds the revert off the worktree, then fast-forwards main to that one commit
        ("lanes.py", "_pm_revert"): "fast-forwards trunk to the revert of a red merge it built: takes a merge off, lands no lane",
        ("release.py", "_push"): "fast-forwards a release branch from trunk",
        ("train.py", "_probe_once"): "a scratch probe, nothing reaches a trunk",
        ("train.py", "_run.shape_split.split.alone"): "merges one lane into a scratch tree for its alone probe; nothing reaches a trunk",
        ("train.py", "_fresh_run"): "T-10727: merges the waiting lane into a scratch tree of trunk's head to rerun its own tests; nothing reaches a trunk",
        ("update.py", "_apply"): "updates the installed plugin, not a lane",
        ("serve.py", "_open"): "T-7978: CodeLane fast-forwards its own new lane to the earlier lane's tip it is stacked on, reaching no "
                               "trunk: the land holds it until that one has landed (stacked_on) and reviews it as any lane",
        ("train.py", "_run.hook_alone"): "T-14101: merges one lane into a scratch tree of its own to see whether its hook smoke fails alone; nothing reaches a trunk",
        ("train.py", "speculate"): "T-12194: the shadow gate's merge in a detached scratch worktree, removed with its ghost ref in every case; no branch moves",
        ("lanes.py", "restack_stale"): "T-10616: merges the dependency's new tip into the stacked lane's own branch, reaching no trunk: the review asks again at the new tip",
        ("lanes.py", "preflight"): "T-10644: a read-only preview of the refusals accept, the close and the land would give "
                                   "(land_holds with review=False); it moves no commit",
        ("secscan.py", "ingest_file"): "merges SARIF findings into the security ledger, not lane commits",
    }
    GITMERGE = {"--ff-only", "--no-ff", "--no-commit", "--no-edit", "--squash"}
    NAMES = {"_fast_forward", "_merge_in", "land_holds", "review_hold"}
    FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
    SRC_OF = {"lanes.py": {"land_holds", "merge"}, "train.py": {"_lane_hold", "_held", "accept"},
              "lanepilot.py": {"gate", "_awaiting", "_accept_once"}, "serve.py": {"_integrate_asked"}}

    @classmethod
    def _qual(cls, fn, parents):
        names = [fn.name]
        while fn in parents:
            fn = parents[fn]
            if isinstance(fn, cls.FUNCS):
                names.append(fn.name)
        return ".".join(reversed(names))

    # Three checks share _sites. Separate jobs would each parse all of lib/sampo.
    run_whole = True
    _memo = []

    @classmethod
    def _sites(cls):
        """({(file, function): [lines]} for each call site, {(file, function): its source}); scanned once per run."""
        if not cls._memo:
            cls._memo.append(cls._scan())
        return cls._memo[0]

    @classmethod
    def _scan(cls):
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        out, src = {}, {}
        for f in sorted(glob.glob(os.path.join(root, "*.py"))):
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
            tree = ast.parse(text)
            parents = {ch: n for n in ast.walk(tree) for ch in ast.iter_child_nodes(n)}
            base = os.path.basename(f)
            for n in ast.walk(tree):
                if isinstance(n, cls.FUNCS) and n.name in cls.SRC_OF.get(base, ()):  # (the source of every function is slow)
                    src[(base, cls._qual(n, parents))] = ast.get_source_segment(text, n) or ""
                if not isinstance(n, ast.Call):
                    continue
                fn = n.func
                name = fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else ""
                cs = [a.value for a in ast.walk(n) if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                lane_merge = name == "merge" and (isinstance(fn, ast.Name) or (
                    isinstance(fn.value, ast.Name) and fn.value.id == "lanes"))
                if name in cls.NAMES or lane_merge or ("merge" in cs and set(cs) & cls.GITMERGE):
                    up = n
                    while up in parents and not isinstance(up, cls.FUNCS):
                        up = parents[up]
                    out.setdefault((base, cls._qual(up, parents) if isinstance(up, cls.FUNCS) else "<module>"),
                                   []).append(n.lineno)
        return out, src

    def test_every_call_site_is_placed(self):
        sites, _ = self._sites()
        self.assertLessEqual(len(self.ALLOWED), 28, "the table only shrinks: write the reason where the site is, # trunk-path: WHY")
        marked = set(site_marks("trunk-path"))
        self.assertFalse(marked & (set(self.GATED) | set(self.ALLOWED)), "a site is marked or in a table, not both")
        known = set(self.GATED) | set(self.ALLOWED) | marked
        self.assertFalse(set(self.GATED) & set(self.ALLOWED))
        self.assertEqual(sorted(set(sites) - known), [], "a new path to a trunk: place it in GATED, or write # trunk-path: WHY on its def line (T-5968)")
        self.assertEqual(sorted(known - set(sites)), [], "a placed site that is gone: drop it from the table")

    def test_the_gated_roots_really_reach_the_review_hold(self):
        _, src = self._sites()
        lanes_src = src[("lanes.py", "land_holds")]
        self.assertIn("review_hold(b, tip)", lanes_src)
        merge_src = src[("lanes.py", "merge")]
        self.assertIn("land_holds(p, b, main, tip)", merge_src)
        # T-9133: the guard, self-change and private holds come before the wait that runs the lane's classes on its merged tree
        self.assertLess(merge_src.index("land_holds(p, b, main, tip)"), merge_src.index("pm_wait(p, main, [b.id], tip, files="))
        self.assertIn("lanes.review_hold(b, sha", src[("train.py", "_lane_hold")])
        accept = src[("train.py", "accept")]
        self.assertLess(accept.index("lanes.review_hold("), accept.index("how, started = _queue("))
        for entry in ("gate", "_awaiting", "_accept_once"):
            self.assertIn("lanes.review_hold(", src[("lanepilot.py", entry)])
        self.assertIn("land_holds(", src[("train.py", "_held")])
        self.assertNotIn("review=False", src[("train.py", "_held")])
        own = src[("serve.py", "_integrate_asked")]
        order = [own.index(x) for x in ("lanes.review_hold(", "door.ask()", '"rebase"', "door.put(")]
        self.assertEqual(order, sorted(order), "held first, then asked, then moved")

    # T-5968 review 8: the paths a reader asks about that never put a lane's commits on a trunk, each with its reason; the
    # test below keeps the reason true (no call site in the file, no review stamp written by it)
    NOT_PATHS = {
        "smith.py": "smith undo puts a worker's own edits and commits back in its scratch tree; it merges nothing to a trunk",
        "recover.py": "recover and its holds (release, refuse_held) relaunch a builder in the lane, whose work is reviewed again "
                      "(the reset pops accepted_tip and reviewed_tip) before any path above lets it through",
        "pilotsig.py": "the resolver and the stopped-lane builder commit in the lane's worktree: the lane tip moves, so the "
                       "review hold holds it until the pilot or a lead accepts that tip; it stamps no review itself",
    }

    def test_the_paths_that_reach_no_trunk_stay_that_way(self):
        sites, _ = self._sites()
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        for f, why in self.NOT_PATHS.items():
            self.assertEqual([k for k in sites if k[0] == f], [], f"{f}: {why}")
        with open(os.path.join(root, "pilotsig.py"), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        stamps = {n.slice.value for n in ast.walk(tree) if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant)
                  and n.slice.value in ("accepted_tip", "reviewed_tip")
                  and isinstance(n.ctx, ast.Store)}
        self.assertEqual(stamps, set(), "a pilot's resolver or stopped-lane run never stamps a review: only an accept does")
        with open(os.path.join(root, "recover.py"), encoding="utf-8") as fh:
            self.assertNotIn("accepted_tip", fh.read(), "recover never stamps one")

    def test_the_bypasses_are_only_the_allowed_ones(self):
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "sampo")
        class Sites(ast.NodeVisitor):
            # (file, innermost enclosing function) of each land_holds that is not a call with review=True: a new one in any other
            # function fails. Any other reference to the name counts as off too (an alias h = lanes.land_holds, a bare name, a
            # getattr(lanes, "land_holds") string), so an odd spelling cannot hide a site
            def __init__(self, name):
                self.name, self.stack, self.found, self.called = name, ["<module>"], set(), set()

            def visit_FunctionDef(self, n):
                self.stack.append(n.name)
                self.generic_visit(n)
                self.stack.pop()

            visit_AsyncFunctionDef = visit_FunctionDef

            def _ref(self, n, name):
                if name == "land_holds" and id(n) not in self.called:
                    self.found.add((self.name, self.stack[-1]))

            def visit_Attribute(self, n):
                self._ref(n, n.attr)
                self.generic_visit(n)

            def visit_Name(self, n):
                self._ref(n, n.id)

            def visit_Constant(self, n):
                if isinstance(n.value, str) and n.value == "land_holds":
                    self.found.add((self.name, self.stack[-1]))

            def visit_Call(self, n):
                # any review that is not the literal True (review=0, a variable, review=... in **kwargs) or a 7th positional
                # (land_holds(p, b, main, tip, base, timing, review)) counts as off
                if getattr(n.func, "attr", getattr(n.func, "id", "")) == "land_holds":
                    self.called.add(id(n.func))
                    if (len(n.args) > 6
                            or any(k.arg is None or (k.arg == "review" and not (isinstance(k.value, ast.Constant)
                                                                             and k.value.value is True))
                                   for k in n.keywords)):
                        self.found.add((self.name, self.stack[-1]))
                self.generic_visit(n)

        for src, want in (("h = lanes.land_holds\ndef f(p):\n    h(p, b, main, tip, review=False)\n", True),
                          ("def f(p):\n    getattr(lanes, 'land_holds')(p, b, main, tip, review=False)\n", True),
                          ("def f(p):\n    lanes.land_holds(p, b, main, tip, review=True)\n", False)):
            v = Sites("snippet.py")
            v.visit(ast.parse(src))
            self.assertEqual(bool(v.found), want, src)

        off = set()
        for f in glob.glob(os.path.join(root, "*.py")):
            with open(f, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            v = Sites(os.path.basename(f))
            v.visit(tree)
            off |= v.found
        # T-11444: fastmerge.one's is the lead's --past-review (the user's word, 2026-12-07: stuck work is merged directly),
        # which never passes a security lane (fastmerge._review_pass); every other land path keeps the review hold
        # T-11921: lanes.preflight's is the read-only report (its ALLOWED reason above), which records and merges nothing
        # serve._integrate_asked's: the review hold is read on the tip the builder left (its GATED reason above)
        self.assertEqual(off, {("lanepilot.py", "gate"), ("big.py", "_close_task"), ("pr.py", "train"),
                               ("serve.py", "_integrate_asked"), ("fastmerge.py", "one"), ("lanes.py", "preflight")}, off)


class ShipNoWait(ShipCase):
    """T-6858: a land that finds a ship running (another land's) joins it, records the join and goes on: the join's memo
    already makes that ship go again on the new trunk when it is done, so the land never waits for it. On 2026-11-25 the
    19:08 land sat 30 min on 'ship joined ... goes again when done', and the 19:39 land logged nothing meanwhile."""

    def test_a_land_that_starts_its_own_ship_does_not_wait_for_it_either(self):
        # T-6858 review: the land's own detached ship (T-4239) was awaited for up to 1800 s; the land now reports it running
        from types import SimpleNamespace
        got = {"landed": [], "merged_earlier": [], "trains": 0, "train_times": [], "hand": [], "parked": [],
               "closed": [], "stopped": "", "lines": [], "restart": False, "ship_asked": True, "ship_own": True, "ship_failed": None,
               "ship_grant": None, "ship": ""}
        args = SimpleNamespace(batch=1, merged=False, first=None, bg=False, drop_empty=False)
        env = {k: v for k, v in os.environ.items() if k not in ("FOREMAN_LAND_SHIP_WAIT_S", "SAMPO_LAND_SHIP_WAIT_S")}
        for bad in ("", "abc", "nan", "inf", "-5"):  # the default, and values that must never mean a wait (T-6896 review)
            with self.subTest(wait=bad), mock.patch.dict(os.environ, env, clear=True):
                if bad:
                    os.environ["FOREMAN_LAND_SHIP_WAIT_S"] = bad
                self.go_own_ship(got, args, bad)

    def go_own_ship(self, got, args, bad):
        # only train's own sleeps count: a child's wait (the subprocess poll) sleeps for real, and is not the land waiting
        sleep_side, sleeps = sleep_of(train.__name__, "the land slept: it waited for its own ship")
        with mock.patch.object(train, "land", return_value=dict(got)), mock.patch.object(train, "_stamp_output"), \
                mock.patch.object(train, "_ship_alive", return_value=True), \
                mock.patch.object(cli, "out", side_effect=lambda a, g, t: t), \
                mock.patch.object(train.time, "sleep", side_effect=sleep_side):
            # T-6896: the sleep raises at once. A bare mock with _ship_alive always True busy-looped _ship_wait for 1800 s,
            # each pass recording calls on both mocks: 38.7 GB in 5 min on 2026-11-25 22:29, and the kernel's OOM kill
            # took the lead session's whole tmux scope with it
            t0 = time.monotonic()
            text = train.cmd_land(self.p, args, self.repo)
        self.assertLess(time.monotonic() - t0, 5, "the land waited for its own ship")
        self.assertEqual(sleeps, [], "the land slept: it waited for its own ship")
        self.assertIn("ship still running", text)

    def test_a_land_that_joins_a_running_ship_finishes_without_waiting_for_it(self):
        ids = self.lanes_ready(1)
        ship = subprocess.Popen(["sleep", "600"])  # a fake running ship: a real process this test ends, never a stub's pid
        path = train._ship_marker(self.p)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        c.write_atomic(path, json.dumps({"pid": ship.pid, "ticks": train._ticks(ship.pid), "started": time.time(),
                                         "want": "e" * 40, "ship_head": "e" * 40, "again": False, "final": False,
                                         "grant": ids[0], "log": os.path.join(self.p.dir, "ship.log")}))
        try:
            t0 = time.monotonic()
            r = self.fm("lane", "land", "--batch", "1", env={"SAMPO_LAND_SHIP_WAIT_S": "240"}, timeout=600)
            took = time.monotonic() - t0
            out = r.stdout + r.stderr
            self.assertIsNone(ship.poll(), "the fake ship is still running: nothing ended it")
            self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")), out)  # the land merged its lane
            self.assertIn(ids[0], [b.id for b in c.load_briefs(self.p) if b.status in c.CLOSED], out)  # and closed it
            self.assertIn("ship joined", out)
            self.assertNotIn("ship still running", out, "the land waited for the other land's ship")
            self.assertLess(took, 200, f"the land took {took:.0f}s: it waited for the running ship\n{out}")
            m = train._read_marker(self.p) or {}
            self.assertEqual(m.get("want"), self.git("rev-parse", "HEAD"), "the join asks for the new trunk")
            self.assertIs(m.get("again"), True, "the running ship goes again on the new trunk when it is done")
        finally:
            ship.kill()
            ship.wait()
            with contextlib.suppress(OSError):
                os.remove(path)


class OverlapSplitKeepsOthers(unittest.TestCase):
    """T-6360: _overlap_split keeps each lane that overlaps no lane already kept (greedy, in batch order) and defers only
    the overlapping ones, in order. It used to cut the batch at its first overlapping lane, so every lane after it waited
    a train of its own (T-6183 waited behind T-6310). lane_overlap.overlap caps its rows at MAX_PAIRS, so the split must
    test each pair itself, not read the capped list."""

    def split(self, ids, facts, fold=None, pairs=None, unreadable=(), why=None):
        """T-7134: fold {lane: status} is a lane folded onto the running tip (default clean); pairs {(lane, lane): status}
        merges two kept lanes (default clean); unreadable lanes have no tip. A tip is the lane's name here."""
        from sampo import lane_overlap
        fold, pairs = fold or {}, pairs or {}
        by = {t: mock.Mock(meta={"lane": t}) for t in ids}

        def fake_fold(repo, run, tip):
            st = fold.get(tip, "clean")
            return st, {"clean": run + "+" + tip, "union": run, "conflict": run, "error": None}[st]

        with mock.patch.object(c, "_git", return_value="base\n"), \
                mock.patch.object(lane_overlap, "facts", side_effect=lambda lane, base: facts[lane]), \
                mock.patch.object(train, "_lane_head", side_effect=lambda lane: None if lane in unreadable else lane), \
                mock.patch.object(train, "_fold", side_effect=fake_fold), \
                mock.patch.object(train, "_merge_status", side_effect=lambda repo, a, b: pairs.get((a, b), "clean")):
            return train._overlap_split("/nowhere", ids, by, why)

    def test_b_waits_and_c_trains_now_in_batch_order(self):
        facts = {"A": {"defs": ["f"], "files": []}, "B": {"defs": ["f"], "files": []},
                 "C": {"defs": ["g"], "files": []}}
        self.assertEqual(self.split(["A", "B", "C"], facts), (["A", "C"], ["B"]))

    def test_every_deferred_lane_keeps_its_order(self):
        facts = {"A": {"defs": ["f"], "files": []}, "B": {"defs": ["f"], "files": []},
                 "C": {"defs": ["g"], "files": []}, "D": {"defs": [], "files": ["x.py"]},
                 "E": {"defs": ["f"], "files": []}}
        self.assertEqual(self.split(["A", "B", "C", "D", "E"], facts), (["A", "C", "D"], ["B", "E"]))

    def test_a_lane_overlapping_only_a_deferred_lane_is_kept(self):
        facts = {"A": {"defs": ["f"], "files": []}, "B": {"defs": ["f", "g"], "files": []},
                 "C": {"defs": ["g"], "files": []}}
        self.assertEqual(self.split(["A", "B", "C"], facts), (["A", "C"], ["B"]))

    def test_more_overlapping_pairs_than_the_listed_cap_still_defer_every_one(self):
        ids = [f"L{i}" for i in range(10)]
        facts = {t: {"defs": [], "files": ["shared.py"]} for t in ids}
        self.assertEqual(self.split(ids, facts, fold={t: "conflict" for t in ids[1:]}), (["L0"], ids[1:]))

    def test_no_overlap_keeps_the_whole_batch(self):
        facts = {"A": {"defs": ["f"], "files": []}, "B": {"defs": ["g"], "files": []}}
        self.assertEqual(self.split(["A", "B"], facts), (["A", "B"], []))

    # T-7134: a file-only overlap rides the train when its tip merges onto the running train tip (fold) and onto each
    # kept lane it shares a file with (pairs); a def overlap, a real conflict and a git error still defer.
    def test_a_file_overlap_that_merges_clean_onto_the_train_tip_stays(self):
        facts = {"A": {"defs": ["f"], "files": ["cli.py"]}, "B": {"defs": ["g"], "files": ["cli.py"]}}
        self.assertEqual(self.split(["A", "B"], facts, fold={"B": "clean"}), (["A", "B"], []))

    def test_a_file_overlap_the_train_unions_stays(self):
        facts = {"A": {"defs": ["f"], "files": ["cli.py"]}, "B": {"defs": ["g"], "files": ["cli.py"]}}
        self.assertEqual(self.split(["A", "B"], facts, fold={"B": "union"}), (["A", "B"], []))

    def test_a_file_overlap_that_conflicts_on_the_train_tip_defers(self):
        facts = {"A": {"defs": ["f"], "files": ["cli.py"]}, "B": {"defs": ["g"], "files": ["cli.py"]}}
        self.assertEqual(self.split(["A", "B"], facts, fold={"B": "conflict"}), (["A"], ["B"]))

    def test_a_git_error_defers_a_file_overlap(self):
        facts = {"A": {"defs": ["f"], "files": ["cli.py"]}, "B": {"defs": ["g"], "files": ["cli.py"]}}
        self.assertEqual(self.split(["A", "B"], facts, fold={"B": "error"}), (["A"], ["B"]))

    def test_a_lane_whose_tip_git_cannot_read_defers_a_file_overlap(self):
        facts = {"A": {"defs": ["f"], "files": ["cli.py"]}, "B": {"defs": ["g"], "files": ["cli.py"]}}
        self.assertEqual(self.split(["A", "B"], facts, fold={"B": "clean"}, unreadable=("B",)), (["A"], ["B"]))

    def test_a_def_overlap_defers_even_when_the_merge_is_clean(self):
        facts = {"A": {"defs": ["f"], "files": ["cli.py"]}, "B": {"defs": ["f"], "files": ["cli.py"]}}
        self.assertEqual(self.split(["A", "B"], facts, fold={"B": "clean"}), (["A"], ["B"]))

    def test_a_file_overlap_that_conflicts_with_a_kept_lane_defers(self):
        facts = {"A": {"defs": ["f"], "files": ["cli.py"]}, "B": {"defs": ["g"], "files": ["cli.py"]}}
        self.assertEqual(self.split(["A", "B"], facts, fold={"B": "clean"}, pairs={("A", "B"): "conflict"}),
                         (["A"], ["B"]))

    def test_clean_file_overlaps_keep_the_batch_order(self):
        facts = {"A": {"defs": ["f"], "files": []}, "B": {"defs": ["f"], "files": []},
                 "C": {"defs": [], "files": ["x.py"]}, "D": {"defs": [], "files": ["x.py"]}}
        self.assertEqual(self.split(["A", "B", "C", "D"], facts, fold={"D": "clean"}), (["A", "C", "D"], ["B"]))

    # T-10639: two lanes that add different env names to one list merge clean and still break each other: a shared rule key
    # puts the later one in the next round, the grouping is said, and a lane with other rules keeps its place
    LIST = "list:plugin/tests/run.py::OPERATOR_SWITCHES"

    def test_two_lanes_adding_env_names_to_one_list_land_in_separate_rounds_though_each_merges_clean(self):
        facts = {"A": {"defs": [], "files": ["plugin/tests/run.py"], "rules": [self.LIST]},
                 "B": {"defs": [], "files": ["plugin/tests/run.py"], "rules": [self.LIST]},
                 "C": {"defs": [], "files": ["x.py"], "rules": ["list:x.py::OTHER"]}}
        why = {}
        got = self.split(["A", "B", "C"], facts, fold={"B": "clean"}, why=why)
        self.assertEqual(got, (["A", "C"], ["B"]))
        self.assertEqual(why, {"B": {"with": "A", "rules": [self.LIST]}}, "the grouping names the lane and the shared keys")

    def test_a_third_lane_on_the_list_waits_behind_a_kept_lane_not_a_deferred_one(self):
        facts = {t: {"defs": [], "files": [], "rules": [self.LIST]} for t in "ABC"}
        self.assertEqual(self.split(["A", "B", "C"], facts), (["A"], ["B", "C"]))

    def test_a_lone_lane_sharing_a_rule_with_nobody_in_the_batch_stays_and_lanes_without_rules_are_unchanged(self):
        facts = {"A": {"defs": [], "files": [], "rules": [self.LIST]}, "B": {"defs": [], "files": []}}
        why = {}
        self.assertEqual(self.split(["A", "B"], facts, why=why), (["A", "B"], []))
        self.assertEqual(why, {})
        self.assertEqual(self.split(["A"], facts), (["A"], []))


class ReadMapFifo(unittest.TestCase):
    """T-7335: a path may change between _map_path and open. Never let the train wait for a FIFO writer."""

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires a FIFO")
    def test_a_fifo_swapped_in_after_the_check_is_refused_without_waiting(self):
        from sampo import train
        with tempfile.TemporaryDirectory() as tree:
            path = os.path.join(tree, "MASTER.md")
            with open(path, "wb") as f:
                f.write(b"map")
            real_open = os.open

            def swapped(name, flags):
                self.assertTrue(flags & os.O_NONBLOCK, "opening this FIFO would block the entire train")
                self.assertTrue(flags & os.O_NOFOLLOW)
                os.unlink(name)
                os.mkfifo(name)
                return real_open(name, flags)

            with mock.patch.object(os, "open", side_effect=swapped):
                with self.assertRaisesRegex(OSError, "regular"):
                    train._read_map(tree, ["MASTER.md"])

    def test_a_map_shard_reached_through_a_link_is_refused_and_its_target_never_read(self):
        # T-13441: a lane commits MASTER.md, or a directory of the map, as a link to a file outside its tree
        from sampo import train
        with tempfile.TemporaryDirectory() as tree, tempfile.TemporaryDirectory() as outside:
            target = os.path.join(outside, "MASTER.md")
            with open(target, "w") as f:
                f.write("the user's own file")
            os.symlink(target, os.path.join(tree, "MASTER.md"))
            with self.assertRaisesRegex(OSError, "not a regular file"):
                train._read_map(tree, ["MASTER.md"])
            os.symlink(outside, os.path.join(tree, "docs"))
            with self.assertRaisesRegex(OSError, "a parent directory is a link"):
                train._read_map(tree, ["docs/MASTER.md"])

    def test_regular_map_bytes_survive_and_a_missing_file_has_no_entry(self):
        from sampo import train
        with tempfile.TemporaryDirectory() as tree:
            with open(os.path.join(tree, "MASTER.md"), "wb") as f:
                f.write(b"map\r\n\xff")
            result = train._read_map(tree, ["MASTER.md", "docs/map/new.md"])
            self.assertEqual(result, {"MASTER.md": "map\r\n\udcff"})


class OverlapSplitMergeStatus(unittest.TestCase):
    """T-7134: _merge_status, _fold and _lane_tip on a real git repo: a clean merge, a conflict, a commit git can't read,
    and the merge commit _fold makes for a clean lane."""

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo, True)
        self.git("init", "-q")
        self.base = self.commit("1\n2\n3\n4\n5\n6\n7\n8\n9\n")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              capture_output=True, text=True, check=True).stdout.strip()

    def commit(self, text, parent=None):
        if parent:
            self.git("checkout", "-q", "--detach", parent)
        with open(os.path.join(self.repo, "x.txt"), "w") as fh:
            fh.write(text)
        self.git("add", "x.txt")
        self.git("commit", "-q", "-m", "edit")
        return self.git("rev-parse", "HEAD")

    def test_NoMergeDrivers_all_trials_ignore_a_repository_driver_and_keep_the_conflict(self):
        from sampo import lane_preview, lanes, selfgate
        a = self.commit("first\n", self.base)
        b = self.commit("second\n", self.base)
        with open(os.path.join(self.repo, ".gitattributes"), "w") as fh:
            fh.write("x.txt merge=trial-check\n")
        self.git("config", "merge.trial-check.driver", "true")
        real = subprocess.run

        def guarded(cmd, *args, **kwargs):
            if "merge-tree" in cmd:
                self.assertIn("merge.trial-check.driver=" + c.GIT_TEXT_MERGE, cmd)
                self.assertNotIn("GIT_CONFIG_COUNT", kwargs.get("env", os.environ))
            return real(cmd, *args, **kwargs)

        with mock.patch.object(subprocess, "run", side_effect=guarded), mock.patch.dict(os.environ, {"GIT_CONFIG_COUNT": "0"}):
            with self.subTest("lanes"):
                self.assertEqual(lanes._git(self.repo, "merge-tree", "--write-tree", a, b).returncode, 1)
            with self.subTest("preview"):
                self.assertEqual(lane_preview._conflicts(self.repo, a, b, 10), (["x.txt"], ""))
            with self.subTest("gate"):
                self.assertEqual(selfgate._landed(self.repo, a, b), b)
            with self.subTest("train"):
                self.assertEqual(train._clash(self.repo, a, b), (["x.txt"], ""))
                self.assertEqual(train._merge_status(self.repo, a, b), "conflict")
                self.assertEqual(train._sim_merge(self.repo, a, b, 10)[1], ["x.txt"])
                self.assertEqual(train._fold(self.repo, a, b), ("conflict", a))

    def test_NoMergeDrivers_the_driver_lookup_respects_the_trial_timeout(self):
        with mock.patch.object(c, "_config_keys", wraps=c._config_keys) as keys:
            self.assertIsNone(train._clash(self.repo, self.base, self.base, timeout=2))
        self.assertEqual([call.args[1] for call in keys.call_args_list], [2])

    def test_NoMergeDrivers_unreadable_config_cannot_pass_as_a_clean_merge(self):
        from sampo import lane_preview, selfgate
        a = self.commit("first\n", self.base)
        b = self.commit("second\n", self.base)
        with mock.patch.object(c, "driver_args", return_value=None):
            files, why = train._refused_clash(self.repo, a, b)
            self.assertEqual((files, why), ([], train._CLASH_UNREAD + " (exit 127: the git drivers could not be listed)"))
            with self.assertRaisesRegex(subprocess.SubprocessError, "could not be listed"):
                train._seen_clash(self.repo, a, b)
            self.assertNotIn("conflict", train._probe(None, self.repo, a, mock.Mock(id="T-1"), b, []))
            self.assertEqual(train._merge_status(self.repo, a, b), "error")
            self.assertIsNone(train._sim_merge(self.repo, a, b, 10))
            self.assertIsNone(lane_preview._conflicts(self.repo, a, b, 10)[0])
            self.assertEqual(selfgate._landed(self.repo, a, b), b)

    def test_a_merge_git_could_not_make_is_told_in_gits_words_and_is_no_conflict(self):
        """The first full run's reds on the workers: git was never started, and each lane was left out for a conflict."""
        a = self.commit("first\n", self.base)
        b = self.commit("second\n", self.base)
        self.git("checkout", "-q", "--detach", a)
        brief = mock.Mock(id="T-1", title="the lane", meta={}, spec_set=["id", "title", "meta"])

        def left_out(tip):
            log = []
            with mock.patch.object(train, "_merge_msg", return_value="Merge T-1"):
                self.assertIsNone(train._merge_in(self.repo, brief, tip, log, kept={}))
            self.assertEqual((self.git("rev-parse", "HEAD"), self.git("status", "--porcelain", "-uno")), (a, ""), "the tree is as it was")
            return log[-1][1]
        with mock.patch.object(c, "lane_call", return_value=None):
            never = left_out(b)
        self.assertRegex(never, r"^git could not merge it \(exit 127: .*could not be listed\)$")
        unknown = left_out("0" * 40)
        self.assertRegex(unknown, r"^git could not merge it \(exit \d+: .*not something we can merge")
        for why in (never, unknown):
            self.assertEqual((train._park_kind(why), train.clash_files(why)), (("refused", "leased"), []), "tried again, no resolver and no red")
        real = left_out(b)
        self.assertEqual((real, train._park_kind(real)[0]), ("conflicts with an earlier lane in the train: x.txt", "conflict"))

    def test_abnormal_or_truncated_trial_results_are_never_clean_or_unionable(self):
        for code, raw in ((-9, ""), (129, ""), (2, "fatal"), (0, ""), (0, "a" * 41 + "\0"),
                          (0, self.base), (1, self.base + "\0"), (1, "partial\0")):
            with self.subTest(code=code, raw=raw), mock.patch.object(
                    train, "_trial_merge", return_value=subprocess.CompletedProcess([], code, raw, "")):
                self.assertEqual(train._refused_clash(self.repo, self.base, self.base), ([], train._CLASH_UNREAD))
                self.assertEqual(train._merge_status(self.repo, self.base, self.base), "error")
                self.assertIsNone(train._sim_merge(self.repo, self.base, self.base, 10))
                self.assertEqual(train._fold(self.repo, self.base, self.base), ("error", self.base))

    def test_sweep_drops_stale_clean_results_on_a_failed_read(self):
        from sampo import lane_fresh
        for result in (subprocess.CompletedProcess([], 128, "", ""), subprocess.TimeoutExpired("git", 60)):
            memo = {"clean": {"T-1": ("tip", "old", 3.0)}}
            with self.subTest(result=result), mock.patch.object(train, "_trial_merge", side_effect=[result]) as read:
                for _ in range(2):
                    lane_fresh.sweep([("T-1", "tip")], "new", memo,
                                     lambda t: train._refused_clash(self.repo, "new", t))
                self.assertNotIn("T-1", memo["clean"])
                self.assertEqual(read.call_count, 1, "a failed pair must not spin on every sweep")

    def test_waiting_lane_reads_use_only_the_requested_checkout(self):
        reply = subprocess.CompletedProcess([], 0, "a" * 40 + "\n", "")
        with mock.patch.dict(os.environ, GIT_SAMPO_FIXTURE="outer"), mock.patch.object(subprocess, "run", return_value=reply) as run:
            with mock.patch.object(train, "_merge_result", return_value=("clean", self.base)):
                train._fold(self.repo, self.base, self.base)
            with mock.patch.object(train, "_insertion_union", return_value=None):
                train._trial_clash(self.repo, {"plugin/tests/a.py": {str(i): ("100644", self.base) for i in (1, 2, 3)}}, 60)
            reply.stdout = "a.py\0"
            self.assertEqual(train._moved(self.repo, self.base, self.base), {"a.py"})
        self.assertGreaterEqual(run.call_count, 5)
        for call in run.call_args_list:
            with self.subTest(command=call.args[0]):
                self.assertIn("env", call.kwargs)
                self.assertNotIn("GIT_SAMPO_FIXTURE", call.kwargs["env"])

    def test_moved_rejects_truncated_path_lists(self):
        reply = subprocess.CompletedProcess([], 0, "a.py\0b", "")
        with mock.patch.object(subprocess, "run", return_value=reply):
            self.assertIsNone(train._moved(self.repo, self.base, self.base))

    def test_fresh_run_uses_the_paired_project_env_without_parent_git_settings(self):
        env = {"PATH": "/usr/bin", "GIT_SAMPO_FIXTURE": "outer", "SAMPO_CPU_GATE": "1"}
        with (mock.patch.object(train, "cpu_env", return_value=env),
              mock.patch.object(train, "pm_rerun_cmd", return_value="true"),
              mock.patch.object(c, "run_command", return_value=(0, "")) as run):
            self.assertEqual(train._fresh_run(None, self.repo, None, self.base, self.base, ["test_a"]), ("green", []))
        got = run.call_args.kwargs["env"]
        self.assertNotIn("GIT_SAMPO_FIXTURE", got)
        self.assertEqual(got["SAMPO_CPU_GATE"], "1")

    def test_NoMergeDrivers_fold_uses_one_trial_for_both_the_status_and_the_tree(self):
        a = self.commit("one\n2\n3\n4\n5\n6\n7\n8\n9\n", self.base)
        b = self.commit("1\n2\n3\n4\n5\n6\n7\n8\nnine\n", self.base)
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as run:
            self.assertEqual(train._fold(self.repo, a, b)[0], "clean")
        self.assertEqual(sum("merge-tree" in args[0] for args, kwargs in run.call_args_list), 1)

    def test_edits_to_different_lines_merge_clean(self):
        a = self.commit("one\n2\n3\n4\n5\n6\n7\n8\n9\n", self.base)
        b = self.commit("1\n2\n3\n4\n5\n6\n7\n8\nnine\n", self.base)
        self.assertEqual(train._merge_status(self.repo, a, b), "clean")

    def test_edits_to_the_same_line_conflict(self):
        a = self.commit("one\n2\n3\n4\n5\n6\n7\n8\n9\n", self.base)
        c = self.commit("uno\n2\n3\n4\n5\n6\n7\n8\n9\n", self.base)
        self.assertEqual(train._merge_status(self.repo, a, c), "conflict")

    def test_a_commit_git_cannot_read_is_an_error(self):
        self.assertEqual(train._merge_status(self.repo, self.base, "0" * 40), "error")

    def test_fold_makes_a_merge_commit_of_a_clean_lane(self):
        a = self.commit("one\n2\n3\n4\n5\n6\n7\n8\n9\n", self.base)
        b = self.commit("1\n2\n3\n4\n5\n6\n7\n8\nnine\n", self.base)
        st, new = train._fold(self.repo, a, b)
        self.assertEqual(st, "clean")
        self.assertEqual(self.git("rev-parse", new + "^1"), a)
        self.assertEqual(self.git("rev-parse", new + "^2"), b)

    def test_fold_keeps_the_running_tip_on_a_conflict(self):
        a = self.commit("one\n2\n3\n4\n5\n6\n7\n8\n9\n", self.base)
        c = self.commit("uno\n2\n3\n4\n5\n6\n7\n8\n9\n", self.base)
        self.assertEqual(train._fold(self.repo, a, c), ("conflict", a))

    def test_lane_head_is_the_folder_head_or_none(self):
        self.assertEqual(train._lane_head(self.repo), self.git("rev-parse", "HEAD"))
        self.assertIsNone(train._lane_head(""))
        self.assertIsNone(train._lane_head(os.path.join(self.repo, "nope")))

    def test_a_linked_worktree_on_a_branch_reads_its_head_as_git_does(self):  # T-14821: the one file reader, a ref HEAD
        wt = os.path.join(tempfile.mkdtemp(), "wt")
        self.addCleanup(shutil.rmtree, os.path.dirname(wt), True)
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "t14821", wt, "HEAD"], check=True)
        git_head = subprocess.run(["git", "-C", wt, "rev-parse", "HEAD"], capture_output=True, text=True,
                                  check=True).stdout.strip()
        self.assertEqual(train._lane_head(wt), git_head)

    def test_the_train_asks_the_hooks_reader_not_a_copy_of_it(self):  # T-14821: a second reader fails here
        from sampo import hooks
        with mock.patch.object(hooks, "_lane_head", return_value="a" * 40) as reader:
            self.assertEqual(train._lane_head(self.repo), "a" * 40)
        reader.assert_called_once_with(self.repo)


class CliLandOneGate(ExpressBase):
    """T-4030 (catch-it-earlier for T-3119): `sampo lane land` lands several green lanes as one train with one self-change
    gate run. The train existed for the land; nothing ran the CLI form and counted its gate runs, so the per-process
    checks went unseen."""

    def test_cli_land_one_gate_three_green_lanes_are_one_train_with_one_gate_run(self):
        ids = self.made(3)
        r = self.land()
        self.assertEqual(self.trains(r), [f"{ids[0]}, {ids[1]}, {ids[2]}"], r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 1, r.stdout + r.stderr)
        self.assertEqual([self.brief(t).status for t in ids], ["done"] * 3, r.stdout + r.stderr)
        passed = {e["task"]: e["data"]["gates"] for e in c.ledger_events(c.find_project(self.repo), ["gate_passed"])
                  if e["data"]["where"] == "land"}  # T-6448: the land's own close gates count their passes too
        self.assertEqual(passed, dict.fromkeys(ids, ["close:held", "close:fields", "close:run", "close:commit"]))


class Stacked(TrainCase):
    """T-5934: a train that starts while another train gates stacks on that train's pending tip: its gate runs beside the
    first one's, and it fast-forwards trunk only once the first has put trunk at its base. A red first train makes it
    rerun on the new base, so its lanes land on what trunk really is."""
    def setUp(self):
        super().setUp()
        self.fm("check", "rm", "1")
        self.log = os.path.join(self.tmp, "gate-log")  # per gate run, "S|E pid epoch": its start and its end
        # Hold both gates until their starts are visible. The second CLI can take longer than
        # three seconds just to reach the gate on a busy host. The loop also bounds orphaned checks.
        self.release = os.path.join(self.tmp, "release-gates")
        # "T pid CLEAN|RED" says whether BREAK was on the tree the run gated (no BREAK: a base without the red lane)
        self.fm("check", "add", f"echo S $$ $(date +%s.%N) >> {self.log}; "
                                f"echo T $$ $(test -e BREAK && echo RED || echo CLEAN) >> {self.log}; "
                                f"n=0; while test ! -f {self.release} && test $n -lt 700; do sleep 0.1; n=$((n+1)); done; "
                                f"echo E $$ $(date +%s.%N) >> {self.log}; test ! -e BREAK")

    def gate_spans(self):
        """[(start, end, pid, state)] of every gate run that has ended, by epoch seconds, in start order."""
        rows = read(self.log).split("\n") if os.path.exists(self.log) else []
        spans, opened, states = {}, {}, {}
        for row in rows:
            parts = row.split()
            if len(parts) == 3 and parts[0] == "T":
                states[parts[1]] = parts[2]
            elif len(parts) == 3 and parts[0] == "S":
                opened[parts[1]] = float(parts[2])
            elif len(parts) == 3 and parts[0] == "E" and parts[1] in opened:
                spans[parts[1]] = (opened.pop(parts[1]), float(parts[2]), parts[1], states.get(parts[1]))
        return sorted(spans.values())

    def gate_runs(self):
        """[(start, end)] of every gate run that has ended, by epoch seconds, in start order."""
        return [(s, e) for s, e, _, _ in self.gate_spans()]

    def until(self, done, seconds=60):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if done():
                return True
            time.sleep(0.1)
        return False

    def land_in_background(self, tid):
        """`sampo lane train TID` in a thread: (thread, [result])."""
        out = []
        t = threading.Thread(target=lambda: out.append(self.fm("lane", "train", tid, check=False, env=self.worker_env,
                                                              timeout=90)))
        t.start()
        return t, out

    def names_on_trunk(self):
        return self.git("ls-tree", "--name-only", "HEAD").split()

    def gate_together(self, a, b):
        # Direct unittest has no parent slot. Reserve the same single worker that run.py supplies,
        # so our two waiting fixture commands cannot queue behind one another in a one-slot pool.
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.worker_env, _ = stack.enter_context(c._command_slot(self.repo, "sampo lane train", {}, 60))
        self.assertIsNotNone(self.worker_env, "could not reserve the train test worker")
        runs = []
        try:
            for tid in (a, b):
                worker, out = self.land_in_background(tid)
                runs.append((worker, out))
                def started():
                    return os.path.exists(self.log) and read(self.log).count("S ") >= len(runs)
                self.until(lambda: started() or not worker.is_alive())
                self.assertTrue(started(), out[0].stderr if out else f"{tid} never reached its gate")
            self.assertNotIn("E ", read(self.log), "both gates must be running before either finishes")
        finally:
            with open(self.release, "w"):
                pass
            for worker, _ in runs:
                worker.join(180)
        for worker, out in runs:
            self.assertFalse(worker.is_alive(), "a train did not finish after the gates were released")
            self.assertTrue(out, "a train returned no result")
        return runs[0][1], runs[1][1]

    def test_second_train_gates_while_the_first_gates(self):
        a = self.lane(1, "a.txt")
        b = self.lane(2, "b.txt")
        self.stamp_accepted(a)
        self.stamp_accepted(b)
        first_out, second_out = self.gate_together(a, b)
        self.assertEqual(first_out[0].returncode, 0, first_out[0].stderr)
        self.assertEqual(second_out[0].returncode, 0, second_out[0].stderr)
        (s1, e1), (s2, e2) = self.gate_runs()  # two gate runs: the first train's and the second's
        self.assertLess(s2, e1, f"the second gate started at {s2:.2f}, after the first's ended at {e1:.2f}: trains queued")
        self.assertIn("a.txt", self.names_on_trunk())
        self.assertIn("b.txt", self.names_on_trunk())

    def test_a_red_first_train_makes_the_second_rerun_on_the_new_base(self):
        a = self.lane(1, "BREAK")  # the first train's merged tree is red: its lane is left out
        b = self.lane(2, "b.txt")
        self.stamp_accepted(a)
        self.stamp_accepted(b)
        first_out, second_out = self.gate_together(a, b)
        self.assertEqual(second_out[0].returncode, 0, second_out[0].stderr)
        self.assertIn("b.txt", self.names_on_trunk())
        self.assertNotIn("BREAK", self.names_on_trunk())  # the second lane landed on the base trunk really is
        spans = self.gate_spans()
        self.assertEqual([state for _, _, _, state in spans[:2]], ["RED", "RED"], spans)
        first_end = min(e for _, e, _, _ in spans)  # the first train's own gate runs (its bisection reruns included) end later
        clean = [s for s, _, _, state in spans if s > first_end and state == "CLEAN"]
        self.assertTrue(clean, f"no gate ran on the corrected base (no BREAK) after the red one ended: {spans}")


class StackRecord(unittest.TestCase):  # T-5934 review: the stacking rules for the gating train's record, unit by unit
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        os.makedirs(os.path.join(self.dir, "train"))
        self.p = mock.Mock(dir=self.dir)

    def write(self, rec):
        with open(os.path.join(self.dir, "train", train.STACK_FILE), "w") as f:
            f.write(rec if isinstance(rec, str) else json.dumps(rec))

    def record(self, **kw):
        rec = {"pid": 4242, "base": "trunk0", "tip": "tip1", "ids": ["T-1"]}
        rec.update(kw)
        return rec

    def test_a_reused_pid_with_other_start_ticks_is_no_stack(self):  # T-8761: the record's ticks name its process
        self.write(self.record(ticks=7))
        with mock.patch.object(c, "proc_ticks", return_value=8):
            self.assertIsNone(train._stack_for(self.p, ["T-2"]))
        with mock.patch.object(c, "proc_ticks", return_value=7):
            self.assertEqual(train._stack_for(self.p, ["T-2"]), self.record(ticks=7))

    def test_a_live_gating_train_of_other_lanes_is_stacked_on(self):
        self.write(self.record())
        with mock.patch.object(train.os, "kill"):
            self.assertEqual(train._stack_for(self.p, ["T-2"]), self.record())

    def test_a_dead_gating_train_is_no_stack(self):
        self.write(self.record())
        with mock.patch.object(train.os, "kill", side_effect=ProcessLookupError):
            self.assertIsNone(train._stack_for(self.p, ["T-2"]))

    def test_a_record_naming_one_of_our_lanes_is_no_stack(self):
        self.write(self.record(ids=["T-1", "T-2"]))
        with mock.patch.object(train.os, "kill"):
            self.assertIsNone(train._stack_for(self.p, ["T-2"]))

    def test_a_malformed_record_is_no_stack(self):
        bad = ["not json", "[1, 2]", '"text"', json.dumps({"base": "b", "tip": "t", "ids": []}),
               json.dumps({"pid": "x", "base": "b", "tip": "t"}), json.dumps(self.record(base="")),
               json.dumps(self.record(tip=None))]
        for text in bad:
            with self.subTest(record=text):
                self.write(text)
                with mock.patch.object(train.os, "kill"):
                    self.assertIsNone(train._stack_for(self.p, ["T-2"]))

    def test_no_record_is_no_stack(self):
        self.assertIsNone(train._stack_for(self.p, ["T-2"]))


class StackLand(unittest.TestCase):  # T-5934 review: a stacked train's landing checks trunk and the post-merge red first
    def setUp(self):
        self.stack = train._Stack(mock.Mock(), "/repo", {"tip": "tip1", "base": "trunk0"})
        self.addCleanup(self.stack.close)
        mock.patch.object(train, "train_lock", return_value=contextlib.nullcontext()).start()
        mock.patch.object(train, "_train_running", return_value=contextlib.nullcontext()).start()
        self.pm = mock.patch.object(train, "_pm_check").start()
        self.addCleanup(mock.patch.stopall)

    def land(self, head, branch="main"):
        def fake_git(root, *args):
            return mock.Mock(stdout=head if args[0] == "rev-parse" else branch)
        with mock.patch.object(train, "_git", side_effect=fake_git):
            return self.stack.land(branch, ["T-2"])

    def test_trunk_moved_off_the_base_restacks_before_any_red_check(self):
        with self.assertRaises(train._Restack):
            self.land("other")
        self.pm.assert_not_called()
        self.assertFalse(self.stack.landed)

    def test_a_red_landed_merge_refuses_the_stack_before_it_lands(self):
        self.pm.side_effect = c.PolicyError("merges wait: the full suite is red on a landed merge")
        with self.assertRaises(c.PolicyError):
            self.land("tip1")
        self.pm.assert_called_once_with(self.stack.p, "/repo", ["T-2"], None)  # T-9079: the lanes it lands, for the excuse; T-9133: the tip (none here)
        self.assertFalse(self.stack.landed)

    def test_trunk_on_the_base_with_no_red_lands_after_the_check(self):
        self.land("tip1")
        self.pm.assert_called_once_with(self.stack.p, "/repo", ["T-2"], None)

    def test_a_serial_rerun_that_cannot_get_the_lock_is_a_refusal_not_a_crash(self):
        with mock.patch.object(train, "_run", side_effect=RuntimeError("base moved")), \
                mock.patch.object(train, "_train_run_lock", side_effect=c.LockTimeout("lock busy")), \
                mock.patch.object(c, "log_event"):
            with self.assertRaises(c.PolicyError):
                train._stacked(mock.Mock(), "/repo", ["T-2"], {"tip": "tip1", "base": "trunk0"}, False, None)


def dead_end_tasks(p, tid):
    """The open discovered tasks the dead end filed for lane `tid` (their raw request carries its key line)."""
    key = f"lane exceptions: {tid}"
    out = []
    for x in c.load_briefs(p):
        if x.status in c.CLOSED or x.id == tid:
            continue
        with open(x.path, encoding="utf-8") as f:
            if key in f.read():
                out.append(x.id)
    return out


class DeadEndTask(ForemanTestCase):  # T-7421: the try that reaches EXCEPTION_TRIES files one task, and resumes on findings
    def lane(self, title):
        tid = json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                 "--step", "fix it", "--scope", f"{title}.py", "--json").stdout)["id"]
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, f"{tid}.py"), "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", "work"], check=True)
        p = c.find_project(self.repo)
        return tid, path, train._lane_tip(self.repo, c.find_brief(p, tid))

    def exceptions(self, tid, tip, n, why="", findings=()):
        p = c.find_project(self.repo)
        for _ in range(n):
            lanepilot._note_exception(p, tid, tip, why, findings)
        return p

    @mock.patch.dict(os.environ, {"SAMPO_DEFER_AS_TASK": "1"})
    def test_T7421_the_try_at_the_limit_files_one_discovered_task_with_findings_and_tip(self):
        tid, path, tip = self.lane("dead")
        p = self.exceptions(tid, tip, train.EXCEPTION_TRIES - 1, "lens refused", ["the stamp is never cleared"])
        self.assertEqual(dead_end_tasks(p, tid), [], "below the limit nothing is filed")
        p = self.exceptions(tid, tip, 1, "lens refused", ["the stamp is never cleared"])
        filed = dead_end_tasks(p, tid)
        self.assertEqual(len(filed), 1, "the try at the limit files one task")
        t = c.find_brief(p, filed[0])
        self.assertEqual(t.meta.get("source"), "discovered")
        with open(t.path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("the stamp is never cleared", text, "the lens findings ride on the task")
        self.assertIn(tip[:12], text, "and the tip")

    @mock.patch.dict(os.environ, {"SAMPO_DEFER_AS_TASK": "1"})
    def test_T7421_more_tries_at_the_same_tip_reuse_the_open_task(self):
        tid, path, tip = self.lane("again")
        p = self.exceptions(tid, tip, train.EXCEPTION_TRIES, "lens refused", ["x"])
        first = dead_end_tasks(p, tid)
        p = self.exceptions(tid, tip, 2, "lens refused", ["x"])
        self.assertEqual(dead_end_tasks(p, tid), first, "one open task for the lane, not one per exception")

    @mock.patch.dict(os.environ, {"SAMPO_DEFER_AS_TASK": "0"})
    def test_T7421_findings_a_builder_can_act_on_resume_the_builder_with_them(self):
        tid, path, tip = self.lane("resume")
        p = self.exceptions(tid, tip, train.EXCEPTION_TRIES, "changes needed: x", ["the stamp is never cleared"])
        b = c.find_brief(p, tid)
        self.assertEqual(b.meta.get("run_kept"), path, "the lane is taken back, in its own worktree")
        self.assertIn("the stamp is never cleared", b.meta.get("resume_why", ""), "the builder gets the findings")
        self.assertEqual(b.meta.get("pilot_exc_tip"), tip, "its tip is still the one that raised")

    @mock.patch.dict(os.environ, {"SAMPO_DEFER_AS_TASK": "0"})
    def test_T7421_a_dead_end_with_no_fix_to_make_leaves_a_diagnosis_on_its_parent(self):
        tid, path, tip = self.lane("parked")
        p = self.exceptions(tid, tip, train.EXCEPTION_TRIES, "boom: pilot crashed", [])
        self.assertEqual(dead_end_tasks(p, tid), [])
        b = c.find_brief(p, tid)
        self.assertIn("boom: pilot crashed", b.section("Log"))
        self.assertNotIn("run_kept", b.meta, "a crash is no builder fault: the lane is not resumed on it")
        self.assertFalse(b.meta.get("resume_why"))


class BuiltOnBlockedBaseIsNamed(unittest.TestCase):  # T-7324: a finished lane held 'built on X' while X is blocked is named in sampo next
    def test_built_on_a_blocked_base_names_the_held_lane_and_the_block_reason(self):
        from test_train_stacked_hold import BLOCK_LINE, FakeBrief
        lane = FakeBrief("T-6309", "verifying", {"stacked_on": "T-5731"})
        base = FakeBrief("T-5731", "blocked", {"lane_stop": "red_after_merge 2026-11-30T20:00:00Z"}, log=BLOCK_LINE)
        lines = slanes.blocked_base_holds([lane, base], ["T-6309"])
        self.assertEqual(len(lines), 1)
        self.assertIn("T-6309 is held: built on T-5731, which is blocked", lines[0])
        self.assertIn("stopped a third time (red after merge) after 2 recoveries", lines[0])

    def test_a_base_that_is_not_blocked_names_no_hold(self):
        from test_train_stacked_hold import FakeBrief
        lane = FakeBrief("T-6309", "verifying", {"stacked_on": "T-5731"})
        base = FakeBrief("T-5731", "active", {})
        self.assertEqual(slanes.blocked_base_holds([lane, base], ["T-6309"]), [])

    def test_built_on_a_blocked_base_is_in_the_action_sampo_next_prints(self):
        from test_train_stacked_hold import BLOCK_LINE, FakeBrief

        class Brief(FakeBrief):  # the fields core's ranking reads on a real brief
            priority = "normal"
        lane = Brief("T-6309", "verifying", {"stacked_on": "T-5731"})
        base = Brief("T-5731", "blocked", {"lane_stop": "red_after_merge 2026-11-30T20:00:00Z"}, log=BLOCK_LINE)
        p = mock.Mock(root="/nowhere", dir="/nowhere/.sampo")
        with mock.patch.object(slanes, "awaiting_merge", return_value=["T-6309"]), \
                mock.patch.object(slanes, "recovery_line", return_value=""), \
                mock.patch.object(c, "effective_autonomy", return_value="standard"), mock.patch.object(c, "panicked", return_value=False), \
                mock.patch.object(c, "read_meta", return_value={}):
            _, _, action = c.next_for(p, [lane, base], checks=False)
        self.assertIn("T-6309 is held: built on T-5731, which is blocked (T-5731 stopped a third time", action)

    def test_a_held_lane_that_is_not_finished_is_not_named_here(self):
        from test_train_stacked_hold import BLOCK_LINE, FakeBrief
        lane = FakeBrief("T-6309", "active", {"stacked_on": "T-5731"})
        base = FakeBrief("T-5731", "blocked", {}, log=BLOCK_LINE)
        self.assertEqual(slanes.blocked_base_holds([lane, base], []), [])


class PmHoldMergedTree(test_lane_land.PmHoldBase):
    """T-9133: the train's hold on a red or conflict verify record lets a merge through when the merged tree passes the
    record's red classes, on the serial run and on a stacked train's land."""

    def test_unrelated_train_lands_without_running_or_clearing_conflicted_module(self):
        # T-14437: preflight, built tip and final check must agree about which conflict applies.
        self.record(self.rec_sha, classes=("test_broken.Example",))
        tid = self.lane(1, "unrelated.txt")
        r = self.train(tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "unrelated.txt")))
        self.assertEqual(self.class_runs(), 0)
        self.assertEqual(slanes.pm_records(self.p)[self.rec_sha]["state"], "conflict")

    def test_train_still_holds_a_change_to_the_conflict_test_module(self):
        self.record(self.rec_sha, classes=("test_broken.Example",))
        tid = self.lane(1, "plugin/tests/test_broken.py", text="# still broken")
        head = self.git("rev-parse", "HEAD")
        r = self.train(tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("merges wait", r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(self.class_runs(), 1)

    def test_stacked_check_uses_the_actual_tip_and_fails_closed_on_an_unreadable_diff(self):
        self.record(self.rec_sha, classes=("test_broken.Example",))
        tid = self.lane(1, "unrelated.txt")
        stack, branch = self.stack()
        with self.in_project():
            with mock.patch.object(slanes, "_pm_land_files", return_value=None), self.assertRaises(c.PolicyError):
                slanes._pm_check(self.p, self.repo, [tid], self.tip_of(tid))
            stack.land(branch, [tid], tip=self.tip_of(tid))
        self.assertEqual(self.class_runs(), 0)

    def test_unrelated_files_never_skip_a_pending_revert(self):
        self.record(self.rec_sha, state="red", classes=("test_broken.Example",))
        tid = self.lane(1, "unrelated.txt")
        with self.in_project(), self.assertRaises(c.PolicyError):
            slanes.pm_wait(self.p, self.repo, [tid], self.tip_of(tid))
        self.assertEqual(self.class_runs(), 1)

    def test_a_train_of_the_fix_lane_lands_over_the_record(self):
        tid = self.lane(1, "FIX.txt")
        r = self.train(tid, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "FIX.txt")), "the fix lane landed")
        self.assertGreaterEqual(self.class_runs(), 1)

    def test_a_train_of_a_lane_that_leaves_the_class_red_holds_and_names_it(self):
        tid = self.lane(1, "other.txt")
        head = self.git("rev-parse", "HEAD")
        r = self.train(tid, check=False)
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertIn("merges wait", out)
        self.assertIn("m.X", out)
        self.assertEqual(self.git("rev-parse", "HEAD"), head, "nothing landed")

    def test_a_train_with_a_record_naming_no_class_holds_before_it_builds_anything(self):
        self.record(self.rec_sha, classes=("suite exit 1",))
        tid = self.lane(1, "FIX.txt")
        r = self.train(tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.gate_runs(), 0, "no gate ran for a hold no class run can judge")
        self.assertEqual(self.class_runs(), 0)

    def test_a_train_of_a_lane_that_conflicts_with_trunk_never_runs_the_class(self):
        tid = self.lane(1, "FIX.txt", text="lane\n")
        with open(os.path.join(self.repo, "FIX.txt"), "w") as f:
            f.write("trunk\n")
        self.git("add", "FIX.txt")
        self.git("commit", "-qm", "trunk FIX")
        r = self.train(tid, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.class_runs(), 0)

    def stack(self):
        head = self.git("rev-parse", "HEAD")
        s = train._Stack(self.p, self.repo, {"tip": head, "base": head})
        self.addCleanup(s.close)
        return s, self.git("symbolic-ref", "--short", "HEAD")

    def test_a_stacked_land_of_the_fix_goes_through(self):
        tid = self.lane(1, "FIX.txt")
        s, branch = self.stack()
        tip = self.tip_of(tid)
        with self.in_project():
            train.pm_wait(self.p, self.repo, None, tip)  # the train judges the merged tip before it takes the train lock
            s.land(branch, [tid], tip=tip)  # under the lock: reads that verdict, runs nothing
        self.assertEqual(self.class_runs(), 1)

    def test_a_stacked_land_nobody_judged_is_held_not_run_under_the_train_lock(self):
        tid = self.lane(1, "FIX.txt")
        s, branch = self.stack()
        with self.in_project(), self.assertRaises(c.PolicyError) as cm:
            s.land(branch, [tid], tip=self.tip_of(tid))
        self.assertIn("m.X", str(cm.exception))
        self.assertEqual(self.class_runs(), 0)

    def test_a_stacked_land_that_leaves_the_class_red_is_held_before_it_lands(self):
        tid = self.lane(1, "other.txt")
        s, branch = self.stack()
        tip = self.tip_of(tid)
        with self.in_project(), self.assertRaises(c.PolicyError) as cm:
            with contextlib.suppress(c.PolicyError):
                train.pm_wait(self.p, self.repo, None, tip)
            s.land(branch, [tid], tip=tip)
        self.assertIn("m.X", str(cm.exception))
        self.assertFalse(s.landed)

    def test_a_stacked_land_with_no_tip_is_held_as_before(self):
        s, branch = self.stack()
        with self.in_project(), self.assertRaises(c.PolicyError):
            s.land(branch, ["T-2"])
        self.assertEqual(self.class_runs(), 0)


import test_big_close  # noqa: E402  (beside its only user, a T-9133 block that sits apart from the file's import head)


class PmHoldMergedTreeBig(test_big_close.Base):
    """T-9133: `sampo big close`'s stage 4 lets the merge through when the merged tree passes the record's red classes."""
    CLASS_RUNS = "echo r >> {log}"

    def setUp(self):
        super().setUp()
        self.log = os.path.join(self.tmp, "class-runs")
        self.rerun = "FM_POSTMERGE_RERUN"
        self.landed = self.git("rev-parse", "HEAD")

    def record(self, classes=("m.X",)):
        os.makedirs(lanes_pm_dir(self.p), exist_ok=True)
        row = {"sha": self.landed, "task": "T-1", "state": "conflict", "classes": list(classes), "n": 1, "at": c.now()}
        c.write_atomic(os.path.join(lanes_pm_dir(self.p), f"{self.landed}.json"), json.dumps(row))

    def env(self, rerun):
        return {**test_big_close.GATES_OK, "FM_POSTMERGE_RERUN": rerun.format(log=self.log)}

    def runs(self):
        return len(open(self.log).read().split()) if os.path.exists(self.log) else 0

    def test_a_close_whose_merged_tree_passes_the_class_lands_over_the_conflict_record(self):
        tid, kids = self.parent()
        self.finish(tid, kids)
        self.record()
        head = self.git("rev-parse", "HEAD")
        r = self.close(tid, env=self.env("echo r >> {log}; exit 0"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.merges_since(head)), 1, "the close merged")
        self.assertEqual(self.runs(), 1, "the class ran once, on the merged tree, before the locks")

    def test_a_close_whose_merged_tree_leaves_the_class_red_is_held_naming_it(self):
        tid, kids = self.parent()
        self.finish(tid, kids)
        self.record()
        before = self.snapshot(tid)
        r = self.close(tid, env=self.env("echo r >> {log}; echo 'FAIL: t (m.X.t)'; exit 1"))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("merges wait", r.stdout + r.stderr)
        self.assertIn("m.X", r.stdout + r.stderr)
        self.assertEqual(self.snapshot(tid), before, "held: nothing merged")

    def test_a_close_over_a_record_naming_no_class_is_held_and_runs_nothing(self):
        tid, kids = self.parent()
        self.finish(tid, kids)
        self.record(classes=("suite exit 1",))
        r = self.close(tid, env=self.env("echo r >> {log}; exit 0"))
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("merges wait", r.stdout + r.stderr)
        self.assertEqual(self.runs(), 0)


def lanes_pm_dir(p):
    return slanes._pm_dir(p)


class AffectedHub(ForemanTestCase):  # T-3983: a hub module's affected set is capped, and the cap is said
    def test_a_hub_linked_to_120_tests_runs_at_most_40_and_prints_the_count(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            hub = "plugin/lib/sampo/train.py"
            os.makedirs(os.path.join(root, "plugin", "lib", "sampo"))
            os.makedirs(os.path.join(root, "plugin", "tests"))
            with open(os.path.join(root, hub), "w", encoding="utf-8") as f:
                f.write("def run_it():\n    return 1\n")
            tests = [f"plugin/tests/test_mod{i:03d}.py" for i in range(119)] + ["plugin/tests/test_train.py"]
            for t in tests:
                with open(os.path.join(root, t), "w", encoding="utf-8") as f:
                    f.write("def test_a():\n    pass\n")
            m = {"tests": {}, "gates": []}  # no map link names the hub: every linked test is kept by folder
            err = io.StringIO()
            with mock.patch.object(smap, "tests_for", return_value=tests), \
                    mock.patch.object(smap, "changed_symbols", return_value={hub: {"zz_no_such_name"}}), \
                    mock.patch("sys.stderr", err):
                picked = cli._hub_tests(mock.Mock(root=root), m, "HEAD", [hub], {})
        self.assertLessEqual(len(picked[hub]), 40, len(picked[hub]))
        self.assertIn("plugin/tests/test_train.py", picked[hub], "the test named after the hub is always kept")
        self.assertIn("120", err.getvalue(), err.getvalue())
        self.assertIn(hub, err.getvalue(), err.getvalue())

    def test_a_non_python_code_hub_is_capped_too(self):  # T-3983: a .ts hub has no symbol map; it ran every link
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            hub = "web/app.ts"
            os.makedirs(os.path.join(root, "web"))
            os.makedirs(os.path.join(root, "plugin", "tests"))
            with open(os.path.join(root, hub), "w", encoding="utf-8") as f:
                f.write("export const run = 1;\n")
            tests = [f"plugin/tests/test_mod{i:03d}.py" for i in range(119)] + ["plugin/tests/test_app.py"]
            for t in tests:
                with open(os.path.join(root, t), "w", encoding="utf-8") as f:
                    f.write("def test_a():\n    pass\n")
            m = {"tests": {}, "gates": []}
            err = io.StringIO()
            with mock.patch.object(smap, "tests_for", return_value=tests), \
                    mock.patch.object(smap, "changed_symbols", return_value={}), \
                    mock.patch("sys.stderr", err):
                picked = cli._hub_tests(mock.Mock(root=root), m, "HEAD", [hub], {})
        self.assertLessEqual(len(picked[hub]), 40, len(picked[hub]))
        self.assertIn("plugin/tests/test_app.py", picked[hub], "the test named after the hub is kept first")
        self.assertIn("120", err.getvalue(), err.getvalue())

    def test_a_code_change_no_symbol_maps_to_is_capped_too(self):  # T-3983: no symbol mapped = every link ran before
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            hub = "plugin/lib/sampo/train.py"
            os.makedirs(os.path.join(root, "plugin", "lib", "sampo"))
            os.makedirs(os.path.join(root, "plugin", "tests"))
            with open(os.path.join(root, hub), "w", encoding="utf-8") as f:
                f.write("def run_it():\n    return 1\n")
            tests = [f"plugin/tests/test_mod{i:03d}.py" for i in range(119)] + ["plugin/tests/test_train.py"]
            for t in tests:
                with open(os.path.join(root, t), "w", encoding="utf-8") as f:
                    f.write("def test_a():\n    pass\n")
            m = {"tests": {}, "gates": []}
            err = io.StringIO()
            with mock.patch.object(smap, "tests_for", return_value=tests), \
                    mock.patch.object(smap, "changed_symbols", return_value={}), \
                    mock.patch("sys.stderr", err):
                picked = cli._hub_tests(mock.Mock(root=root), m, "HEAD", [hub], {})
        self.assertLessEqual(len(picked[hub]), 40, len(picked[hub]))
        self.assertIn("plugin/tests/test_train.py", picked[hub], "the named test is kept first")
        self.assertIn("no symbol", err.getvalue(), err.getvalue())

    def test_a_capped_hub_run_streams_its_progress_lines(self):  # T-3983: a long hub run is not silent while it runs
        # the detail _hub_tests hands the run (not a hand-made one): a capped hub keeps its linked count, so progress streams
        import tempfile
        hub = "plugin/lib/sampo/train.py"
        for names_known, tests in ((True, [f"plugin/tests/test_mod{i:03d}.py" for i in range(119)]),
                                   (False, [f"plugin/tests/test_mod{i:03d}.py" for i in range(119)])):
            with tempfile.TemporaryDirectory() as root:
                os.makedirs(os.path.join(root, "plugin", "lib", "sampo"))
                os.makedirs(os.path.join(root, "plugin", "tests"))
                with open(os.path.join(root, hub), "w", encoding="utf-8") as f:
                    f.write("def run_it():\n    return 1\n")
                for t in tests:
                    with open(os.path.join(root, t), "w", encoding="utf-8") as f:
                        f.write("def test_a():\n    pass\n")
                m = {"tests": {}, "gates": []}
                detail = {}
                syms = {hub: {"run_it"}} if names_known else {}
                with mock.patch.object(smap, "tests_for", return_value=tests), \
                        mock.patch.object(smap, "changed_symbols", return_value=syms), \
                        mock.patch("sys.stderr", io.StringIO()):
                    cli._hub_tests(mock.Mock(root=root), m, "HEAD", [hub], detail, None)
            self.assertEqual(detail[hub]["linked"], 119, detail)
            self.assertTrue(cli._streams_progress(False, detail), detail)
        self.assertFalse(cli._streams_progress(False, {"plugin/lib/sampo/train.py": {"mode": "symbols", "linked": 10}}))
        self.assertFalse(cli._streams_progress(False, {}))
        self.assertTrue(cli._streams_progress(True, {}), "a held run streams its progress as before (T-4479)")


class CheckQueued(ForemanTestCase):  # T-4497: a dead queued check clears its check_queued; the slot wait is first-come
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "queued lane", "--type", "FIX", "--tier", "S", "--ac", "a :: true", "--step", "s", "--focus")
        self.p = c.find_project(self.repo, create=False)
        self.tid = c.load_briefs(self.p)[0].id

    def test_a_dead_queued_check_clears_its_check_queued(self):
        train._set_check(self.p, self.tid, check_state="running", check_tip="t1", check_pid="999999", check_queued="1")
        with train._check_turn(self.p, name="t", n=1):
            pass
        self.assertNotIn("check_queued", cli.need_brief(self.p, self.tid).meta)

    def test_the_slot_wait_is_first_come_not_a_race_for_a_free_slot(self):
        # the queue is check/queue-NAME/: one file per waiter, named by its arrival (ns), pid and start ticks (T-8761)
        queue = os.path.join(self.p.dir, "check", "queue-t")
        os.makedirs(queue, exist_ok=True)
        older = subprocess.Popen(["sleep", "30"])
        self.addCleanup(older.kill)
        with open(os.path.join(queue, f"{1:020d}-{older.pid}-{c.proc_ticks(older.pid)}"), "w", encoding="utf-8"):
            pass
        with train._check_turn(self.p, name="t", n=1, until=lambda: True) as got:
            self.assertFalse(got, "an older live waiter is ahead: a free slot is not this one's")
        older.kill()
        older.wait()
        with train._check_turn(self.p, name="t", n=1) as got:
            self.assertTrue(got, "the older waiter is gone: the free slot is ours")


class StaleParkEcho(TrainCase):
    def test_a_park_judged_at_an_old_tip_is_said_to_wait_to_be_rejudged_not_echoed_as_a_fresh_park(self):
        """T-5958: the land's `--first T-N` line re-printed the park's reason as if the lane were parked now, after the
        lane's tip had moved to a commit the park never judged. It now says the tip moved, naming both tips, and that
        the lane waits to be judged again; a tip still the judged one keeps the park's reason."""
        tid = self.lane(1, "BREAK", when=OLD)
        self.fm("lane", "merge", tid, check=False)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        judged = b.meta["lane_stop_tip"]
        path = b.meta["lane"]
        self.git("rm", "-q", "BREAK", cwd=path)
        subprocess.run(["git", "-C", path, "commit", "-qm", "fix"], check=True, capture_output=True,
                       env=dict(os.environ, GIT_AUTHOR_DATE=OLD, GIT_COMMITTER_DATE=OLD))
        now = self.git("rev-parse", "HEAD", cwd=path)
        why = "conflicts with main"
        moved = train._first_state(c.find_brief(p, tid), tid, why, set(), judged=judged, now_tip=now)
        self.assertIn("waits to be re-judged", moved, moved)
        self.assertIn(judged[:12], moved, moved)
        self.assertIn(now[:12], moved, moved)
        self.assertNotIn("parked: conflicts", moved, moved)
        same = train._first_state(c.find_brief(p, tid), tid, why, set(), judged=now, now_tip=now)
        self.assertEqual(same, "parked: conflicts with main", same)


class TrunkRedUrgent(ForemanTestCase):  # T-9171: the express trunk-red FIX is urgent whether new or an open one filed earlier
    CLASSES = ["test_docs.Agents", "test_map.Tree"]

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.key = "Trunk red: " + ", ".join(sorted(self.CLASSES))

    def file_earlier(self):  # what lanes._pm_trunk_red files: the same key, at normal priority
        from sampo import eco
        b, new = eco.trunk_red_file(self.p, f"{self.key}\n\nfailed on a first parent.", self.key, self.CLASSES)
        self.assertTrue(new)
        self.assertEqual(c.find_brief(self.p, b.id).meta.get("priority"), "normal")
        return b

    def test_an_open_same_key_trunk_red_fix_is_made_urgent(self):
        b = self.file_earlier()
        train._trunk_red_capture(self.p, "a" * 40, list(self.CLASSES))
        got = c.find_brief(self.p, b.id)
        self.assertEqual(got.meta.get("priority"), "urgent", "an open same-key FIX stayed behind urgent work")
        self.assertEqual([x.id for x in c.load_briefs(self.p) if x.meta.get("trigger") == "trunk-red"], [b.id],
                         "the open FIX is raised, not duplicated")

    def test_a_closed_same_key_fix_is_left_alone_and_a_new_urgent_one_is_filed(self):
        b = self.file_earlier()
        closed = c.find_brief(self.p, b.id)
        closed.meta["status"] = "done"
        c.save_brief(self.p, closed)
        train._trunk_red_capture(self.p, "a" * 40, list(self.CLASSES))
        self.assertEqual(c.find_brief(self.p, b.id).meta.get("priority"), "normal", "a closed FIX is not touched")
        fresh = [x for x in c.load_briefs(self.p) if x.meta.get("trigger") == "trunk-red" and x.id != b.id]
        self.assertEqual(len(fresh), 1)
        self.assertEqual(fresh[0].meta.get("priority"), "urgent")
        self.assertEqual(fresh[0].status, "planned")


class EventWake(ForemanTestCase):
    """T-8172: a poll waits for an event on the state file (inotify on its folder), so a write wakes it at once; with no
    event the wait still returns at its fallback timeout. The poll sites of train and lanes wait this way, not in a bare
    sleep, so a write does not wait out the poll interval."""

    def state_file(self):
        path = os.path.join(self.tmp, "state.json")
        with open(path, "w") as f:
            f.write("{}")
        return path

    def test_a_write_wakes_the_wait_before_its_timeout(self):
        from sampo import core as c
        path = self.state_file()

        def write_later():
            time.sleep(0.3)
            with open(path, "w") as f:
                f.write('{"n": 2}')
        t = threading.Thread(target=write_later)
        t.start()
        t0 = time.monotonic()
        woke = c.wait_state(path, 30.0)
        elapsed = time.monotonic() - t0
        t.join()
        self.assertTrue(woke, "the write ends the wait")
        self.assertLess(elapsed, 10.0, "woken by the write, not by the 30 s fallback")

    def test_turn_wakes_for_a_project_write_a_ticket_or_a_slot_close(self):
        import select
        p = types.SimpleNamespace(dir=self.tmp)
        real_select = select.select
        for entry in ("meta.json", "check/queue-t/next", "check/t-0.lock"):
            with self.subTest(entry=entry):
                events = []

                def write_when_armed(read, write, errors, timeout):
                    # The inotify watches are registered, so there is no writer race.
                    self.assertFalse(events, "a matching event ends the wait on its first wake")
                    with open(os.path.join(p.dir, entry), "a"):
                        pass
                    ready = real_select(read, write, errors, timeout)
                    events.append(bool(ready[0]))
                    return ready

                with (mock.patch.object(train, "_clear_dead_queued"),
                      mock.patch.object(train, "_take_slot", side_effect=[False, True]),
                      mock.patch.object(select, "select", side_effect=write_when_armed),
                      train._check_turn(p, name="t", n=1) as held):
                    self.assertTrue(held)
                self.assertEqual(events, [True], "the write, not the timeout, woke the turn")

    def test_keep_rechecks_first_on_a_wake_without_rescanning_all_lanes(self):
        p = types.SimpleNamespace(dir=self.tmp)
        with (mock.patch.object(train, "paused_stop", return_value=""),
              mock.patch.object(c, "panicked", return_value=False),
              mock.patch.object(train, "_keep_seen", return_value=set()) as scan,
              mock.patch.object(train, "first_ids", side_effect=[[], ["T-1"]]),
              mock.patch.object(c, "wait_watch", return_value=True) as wait):
            self.assertEqual(train._keep_stop(p, set(), None, 30.0), "")
        scan.assert_called_once_with(p, only=None)
        wait.assert_called_once()
        watches, fallback = wait.call_args.args
        self.assertIn((os.path.join(p.dir, "land-first"), "ids"), watches)
        self.assertEqual(fallback, train.KEEP_PAUSE_POLL_S)

    def test_a_meta_write_wakes_the_shared_poll_wait(self):
        # T-8172 review: write_meta writes meta.json, which the ledger alone never named; the poll must wake for it too
        from sampo import core as c
        folder = os.path.join(self.tmp, "proj-meta")
        os.makedirs(folder, exist_ok=True)
        open(os.path.join(folder, "ledger.jsonl"), "w").close()
        p = types.SimpleNamespace(dir=folder)

        def write_later():
            time.sleep(0.3)
            with open(os.path.join(folder, "meta.json"), "w") as f:
                f.write("{}")
        t = threading.Thread(target=write_later)
        t.start()
        t0 = time.monotonic()
        woke = c.wait_ledger(p, 30.0)
        elapsed = time.monotonic() - t0
        t.join()
        self.assertTrue(woke, "a meta.json write ends the poll's wait")
        self.assertLess(elapsed, 10.0, "woken by the write, not by the 30 s fallback")

    def test_no_event_returns_at_the_fallback_timeout(self):
        from sampo import core as c
        path = self.state_file()
        t0 = time.monotonic()
        woke = c.wait_state(path, 0.4)
        self.assertFalse(woke, "no event: the wait ends at its timeout")
        self.assertGreaterEqual(time.monotonic() - t0, 0.35)

    def test_a_ledger_append_wakes_the_shared_poll_wait_before_its_timeout(self):
        # the three poll sites (train's close and post-merge waits, lanes' ship yield) all wait through wait_ledger
        from sampo import core as c
        folder = os.path.join(self.tmp, "proj")
        os.makedirs(folder, exist_ok=True)
        ledger = os.path.join(folder, "ledger.jsonl")
        open(ledger, "w").close()
        p = types.SimpleNamespace(dir=folder)

        def append_later():
            time.sleep(0.3)
            with open(ledger, "a") as f:
                f.write('{"event": "x"}\n')
        t = threading.Thread(target=append_later)
        t.start()
        t0 = time.monotonic()
        woke = c.wait_ledger(p, 30.0)
        elapsed = time.monotonic() - t0
        t.join()
        self.assertTrue(woke, "the ledger append ends the wait")
        self.assertLess(elapsed, 10.0, "woken by the append, not by the 30 s fallback")

    def test_a_state_write_with_no_ledger_event_wakes_the_poll_wait(self):
        # T-8172: a brief saved under tasks/ or a state file written in the project folder logs no ledger event
        from sampo import core as c
        folder = os.path.join(self.tmp, "proj")
        os.makedirs(os.path.join(folder, "tasks"), exist_ok=True)
        open(os.path.join(folder, "ledger.jsonl"), "w").close()
        p = types.SimpleNamespace(dir=folder)
        for target in (os.path.join(folder, "tasks", "T-1-x.md"), os.path.join(folder, "state.json")):
            def write_later(target=target):
                time.sleep(0.3)
                with open(target, "w") as f:
                    f.write("x")
            t = threading.Thread(target=write_later)
            t.start()
            t0 = time.monotonic()
            woke = c.wait_ledger(p, 30.0)
            elapsed = time.monotonic() - t0
            t.join()
            self.assertTrue(woke, f"a write to {os.path.basename(target)} ends the wait")
            self.assertLess(elapsed, 10.0, "woken by the write, not by the 30 s fallback")

    def test_the_poll_sites_wait_on_the_event_not_a_bare_sleep(self):
        from helpers import PLUGIN
        src = read_text(os.path.join(PLUGIN, "lib", "sampo", "train.py"))
        lanes = read_text(os.path.join(PLUGIN, "lib", "sampo", "lanes.py"))
        for bare in ("time.sleep(CLOSE_POLL_S)", "time.sleep(max(0.0, min(PM_POLL_S, left)))"):
            self.assertNotIn(bare, src, f"train's poll waits on the state event: {bare}")
        self.assertNotIn("time.sleep(min(1.0, max(0.0, end - time.monotonic())))", lanes)
        self.assertNotIn("time.sleep(min(SHIP_YIELD_POLL, max(0.0, limit - (time.monotonic() - t0))))", lanes)


class TrunkRedDedupe(ForemanTestCase):
    """T-8894: 192 trunk-red captures, about 60 open duplicates nobody worked (five named test_private_sink_inventory): the
    two capture sites titled a set in one order and keyed it in another, and a sighting of a subset filed its own task.
    One open task owns a class set; a sighting of the set (any order) or a subset of it joins that task."""
    A, B, C = "test_a.A", "test_b.B", "test_c.C"
    SHA1, SHA2 = "1111111aaaaaaaa", "2222222bbbbbbbb"

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = cli._create(self.p, "a merged task", "FEAT", "S", "done", raw="x", net=False).id

    def reds(self):
        return [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "trunk-red"]

    def shape(self, classes, sha):
        train._trunk_red_capture(self.p, sha, classes)

    def verify(self, classes, sha):
        slanes._pm_trunk_red(self.p, self.tid, sha, classes)

    def test_trunk_red_dedupe_the_same_set_in_another_order_joins_the_open_task(self):
        self.shape([self.A, self.B], self.SHA1)
        (first,) = self.reds()
        self.shape([self.B, self.A], self.SHA2)
        (only,) = self.reds()
        self.assertEqual(only.id, first.id)
        self.assertEqual(only.meta.get("trunk_red"), [self.A, self.B])
        self.assertEqual(only.meta.get("priority"), "urgent")
        self.assertIn(self.SHA2[:9], only.section("Log"), "the sighting is logged with its sha")

    def test_trunk_red_dedupe_a_subset_joins_and_a_superset_files_its_own(self):
        self.shape([self.A, self.B], self.SHA1)
        self.shape([self.A], self.SHA2)
        self.assertEqual(len(self.reds()), 1, "a subset of an owned set files nothing")
        self.shape([self.A, self.B, self.C], self.SHA2)
        self.assertEqual(len(self.reds()), 1, "T-7772: one standing FIX: a class the open FIX lacks joins it, files none")
        self.assertEqual(c.find_brief(self.p, self.reds()[0].id).meta["trunk_red"], [self.A, self.B, self.C])
        self.shape([self.C, self.A], self.SHA1)
        self.assertEqual(len(self.reds()), 1, "a set the standing FIX holds is a repeat, not a third")

    def test_trunk_red_dedupe_either_capture_site_joins_the_other(self):
        self.verify([self.B, self.A], self.SHA1)
        (first,) = self.reds()
        self.shape([self.A], self.SHA2)
        self.assertEqual([b.id for b in self.reds()], [first.id])
        self.assertIn(self.SHA2[:9], c.find_brief(self.p, first.id).section("Log"))
        self.verify([self.B], self.SHA2)  # the verify finds a train-filed task, and says so on the merge's task
        self.assertEqual([b.id for b in self.reds()], [first.id])
        self.assertIn(f"{first.id} is the open FIX for it", c.find_brief(self.p, self.tid).section("Log"))

    def test_trunk_red_dedupe_a_sighting_of_the_same_sha_logs_once(self):
        self.shape([self.A], self.SHA1)
        self.shape([self.A], self.SHA2)
        self.shape([self.A], self.SHA2)
        self.assertEqual(c.find_brief(self.p, self.reds()[0].id).section("Log").count(self.SHA2[:9]), 1)

    def test_trunk_red_dedupe_a_task_filed_by_the_plan_alone_owns_its_classes(self):
        from sampo import eco
        b, _ = eco.trunk_red_file(self.p, "Trunk red: test_a.A\n\nold.", "Trunk red: test_a.A", [self.A])
        self.assertEqual(b.meta.get("trunk_red"), [self.A], "the filing stamps the owner meta with the plan")
        self.shape([self.A], self.SHA1)
        (only,) = self.reds()
        self.assertEqual(only.id, b.id)
        self.assertEqual(only.meta.get("trunk_red"), [self.A], "the older capture owns its classes from the sighting on")

    def test_trunk_red_dedupe_a_closed_owner_owns_nothing(self):
        self.shape([self.A], self.SHA1)
        (first,) = self.reds()
        cli.mutate(self.p, first.id, lambda x: x.meta.update(status="done"), "test_close", {})
        self.shape([self.A], self.SHA2)
        open_ = [b for b in self.reds() if b.status not in c.CLOSED]
        self.assertEqual(len(open_), 1, "red again after its task closed: one new open task")
        self.assertNotEqual(open_[0].id, first.id)

    def test_trunk_red_dedupe_owner_lowest_number_first_and_ignores_non_lists(self):
        a = cli._create(self.p, "x", "FIX", "S", "planned", raw="x", net=False)
        b = cli._create(self.p, "y", "FIX", "S", "planned", raw="y", net=False)
        b.meta["trunk_red"] = [self.A]
        a.meta["trunk_red"] = "test_a.A"  # not a list: owns nothing
        c.save_brief(self.p, a)
        c.save_brief(self.p, b)
        self.assertEqual(slanes.trunk_red_owner(self.p, [self.A]), b.id)
        self.assertEqual(slanes.trunk_red_owner(self.p, [self.A], skip=b.id), "")
        self.assertEqual(slanes.trunk_red_owner(self.p, []), "")


class TrunkRedOffPath(ForemanTestCase):
    """T-8894 MUST: never slow a train. The owner lookup reads briefs: no subprocess, no test run; and a lookup or a capture
    that fails never changes the train's verdict (the capture is the train's own, wrapped, and returns nothing)."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_trunk_red_off_path_the_lookup_and_the_capture_start_no_process(self):
        boom = OSError("no process may start here")
        with mock.patch("subprocess.run", side_effect=boom), mock.patch("subprocess.Popen", side_effect=boom), \
                mock.patch("os.system", side_effect=boom):
            train._trunk_red_capture(self.p, "abcdef012", ["test_a.A", "test_b.B"])
            train._trunk_red_capture(self.p, "abcdef013", ["test_a.A"])
            self.assertTrue(slanes.trunk_red_owner(self.p, ["test_b.B"]))
        self.assertEqual(len([b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "trunk-red"]), 1)

    def test_trunk_red_off_path_a_failing_lookup_never_raises_into_the_train(self):
        with mock.patch.object(slanes, "trunk_red_owner", side_effect=RuntimeError("lookup broke")):
            self.assertIsNone(train._trunk_red_capture(self.p, "abcdef012", ["test_a.A"]))
        self.assertEqual([b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "trunk-red"], [])
        self.assertTrue(c.ledger_events(self.p, ["live_shape_capture_failed"]), "the failure is in the ledger, not in the verdict")

    def test_trunk_red_off_path_a_failing_verify_capture_leaves_the_verdict(self):
        tid = cli._create(self.p, "a merged task", "FEAT", "S", "done", raw="x", net=False).id
        with mock.patch.object(slanes, "trunk_red_owner", side_effect=RuntimeError("lookup broke")):
            self.assertIsNone(slanes._pm_trunk_red(self.p, tid, "abcdef012", ["test_a.A"]))
        self.assertIn("already fail on abcdef012", c.find_brief(self.p, tid).section("Log"))


RUN_STUB = """import os, sys
with open({log!r}, "a") as f:
    f.write("run.py " + " ".join(sys.argv[1:]) + "\\n")
if sys.argv[1:] and os.path.exists({gone!r}):  # a recorded class renamed or deleted: run.py's own refusal
    sys.stderr.write("run.py: no test matches " + " ".join(sys.argv[1:]) + "\\n")
    sys.exit(1)
if os.path.exists({red!r}):
    print("FAIL: t (test_a.A.test_it)")
    sys.exit(1)
"""


class ShipRedFirst(test_release.ShipRecordsCase):
    """T-6196: a ship with an open baseline task whose failing classes are recorded runs those classes first, alone: one
    still red refuses the ship at once and the suite never runs; all green, the suite runs as before."""

    def setUp(self):
        super().setUp()
        self.first_log = os.path.join(self.tmp, "first.log")
        self.red = os.path.join(self.tmp, "red.txt")
        self.gone = os.path.join(self.tmp, "gone.txt")
        os.makedirs(os.path.join(self.repo, "plugin", "tests"), exist_ok=True)
        with open(os.path.join(self.repo, "plugin", "tests", "run.py"), "w") as f:
            f.write(RUN_STUB.format(log=self.first_log, red=self.red, gone=self.gone))
        test_release.sh(self.repo, "add", "plugin/tests/run.py")
        test_release.sh(self.repo, "commit", "-qm", "add the runner")

    def baseline(self, failing):
        p = c.find_project(self.repo)
        cli.mutate(p, self.tid, lambda x: x.meta.update(priority="urgent", baseline=True), "baseline_red",
                   {"cmd": "python3 plugin/tests/run.py", "failing": failing})

    def first_runs(self):
        try:
            with open(self.first_log) as f:
                return f.read().split("\n")[:-1]
        except OSError:
            return []

    def test_no_open_baseline_runs_no_class_first(self):
        r = self.ship()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.first_runs(), [], "no baseline names a class: none runs first")
        self.assertIn("full", self.runs())

    def test_an_inherited_trunk_red_class_runs_first_with_no_open_baseline(self):
        """T-6831 review: a class trunk is red on by an inherited record (T-6573) runs first with or without an open baseline
        task (the ask: while trunk is known red): still red, the ship refuses at once and the suite does not run."""
        from sampo import release
        p = c.find_project(self.repo)
        head = subprocess.check_output(["git", "-C", self.repo, "rev-parse", "HEAD"]).decode().strip()
        os.makedirs(slanes._pm_dir(p), exist_ok=True)
        c.write_atomic(os.path.join(slanes._pm_dir(p), f"{head}.json"),
                       json.dumps({"sha": head, "n": 1, "state": "inherited", "classes": ["test_a.A"]}))
        self.assertEqual(release._recorded_red(p), {"test_a.A": "trunk"}, "no open baseline: the inherited red runs first")
        open(self.red, "w").close()
        res = release._baseline_red_first(p, self.repo, {})
        self.assertNotEqual(res[0], 0, res)
        self.assertEqual(self.first_runs(), ["run.py test_a.A"], "the inherited red class ran first, alone")
        self.assertIn("test_a.A", res[1], "the still-red class is named in the refusal's output")
        self.assertNotIn("full", self.runs(), "a still-red inherited class refuses before the suite")

    def test_no_inherited_red_and_no_open_baseline_runs_no_class_first(self):
        """T-6831 review: with neither an open baseline task nor an inherited trunk red, no class runs first."""
        from sampo import release
        p = c.find_project(self.repo)
        self.assertEqual(release._recorded_red(p), {}, "nothing is red: no class runs first")
        self.assertIsNone(release._baseline_red_first(p, self.repo, {}))
        self.assertEqual(self.first_runs(), [], "no class ran")

    def test_a_recorded_class_still_red_refuses_at_once_and_the_suite_never_runs(self):
        self.baseline(["test_a.A.test_it"])
        open(self.red, "w").close()
        r = self.ship()
        out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out)
        self.assertEqual(self.first_runs(), ["run.py test_a.A"], "only the recorded class ran first")
        self.assertIn("still red", out)
        self.assertNotIn("full", self.runs(), "a red recorded class refuses the ship before the suite")
        self.assertNotIn("add a", self.main_log(), "nothing reached main")

    def test_a_package_prefixed_recorded_name_runs_its_class_first(self):  # T-6831: plugin.tests.test_a.A.test_it
        self.baseline(["plugin.tests.test_a.A.test_it"])
        open(self.red, "w").close()
        r = self.ship()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.first_runs(), ["run.py test_a.A"], "the prefix is dropped: the class runs, not the package")
        self.assertNotIn("full", self.runs())

    def test_a_test_printing_the_no_match_words_drops_no_class(self):  # T-12459: a run that ran is no runner's line
        from sampo import release
        self.baseline(["test_a.A.test_it"])
        p = c.find_project(self.repo)
        out = "run.py: no test matches test_a.A\nFAILED (failures=1)\n"
        with mock.patch.object(c, "run_command", return_value=(1, out)):
            res = release._red_first_runs(p, self.repo, {}, None)
        self.assertEqual(res, (1, out), "a red class refuses: the words in a test's output drop no class")

    def test_run_pys_own_no_match_line_drops_the_gone_class_and_the_suite_runs(self):
        from sampo import release
        self.baseline(["test_a.A.test_it"])
        p = c.find_project(self.repo)
        runs = [(1, "run.py: no test matches test_a.A\n"), (0, "ok\n")]
        with mock.patch.object(c, "run_command", side_effect=runs):
            res = release._red_first_runs(p, self.repo, {}, None)
        self.assertIsNone(res, "the one recorded class is gone: none is left, so the suite runs")

    def test_a_timed_out_recorded_run_refuses_and_the_suite_never_runs(self):
        # a loaded machine cuts the red classes' own run at its bound: no pass either, so the ship refuses
        from sampo import release
        self.baseline(["test_a.A.test_it"])
        p = c.find_project(self.repo)
        # T-6573: a timeout is no pass either: the known red stands, so the ship refuses and the suite does not run
        with mock.patch.object(c, "run_command", return_value=(124, "timed out after 900s")):
            res = release._baseline_red_first(p, self.repo, {})
        self.assertEqual(res, (124, "timed out after 900s"), "a timeout refuses; the suite never runs")

    def test_a_run_that_stops_at_its_own_deadline_refuses_and_the_suite_never_runs(self):
        # run.py ends itself under FM_RUN_DEADLINE (870 s of the 900 s bound): its own words, not Popen's
        from sampo import release
        self.baseline(["test_a.A.test_it"])
        p = c.find_project(self.repo)
        out = "INCOMPLETE (stopped at its deadline)\nrun.py: stopped at its deadline\n"
        with mock.patch.object(c, "run_command", return_value=(124, out)):
            res = release._baseline_red_first(p, self.repo, {})
        self.assertEqual(res, (124, out), "a deadline stop refuses; the suite never runs")

    def test_a_sigterm_mid_recorded_run_refuses_and_the_run_is_cut_not_the_ship(self):
        # T-6831: the land's cap sends SIGTERM while the recorded classes run: the run ends (watch raises), the ship refuses
        from sampo import release
        self.baseline(["test_a.A.test_it"])
        p = c.find_project(self.repo)
        seen = {}

        def run(path, cmd, seconds, **kw):
            seen["watch"] = kw.get("watch")
            os.kill(os.getpid(), signal.SIGTERM)  # the handler records it; the next watch() call ends the run
            seen["watch"]()  # run_command's watch, called between polls: raises once the signal arrived
            return 0, "unreachable"
        with mock.patch.object(c, "run_command", side_effect=run):
            res = release._baseline_red_first(p, self.repo, {})
        self.assertIsNotNone(res, "a cut run is a refusal, never the suite")
        self.assertEqual(res[0], 143)
        self.assertIsNotNone(seen.get("watch"), "the recorded run is watched, so SIGTERM ends it")

    def test_a_sigterm_that_lands_after_the_last_watch_of_a_green_recorded_run_still_refuses(self):
        # T-6831: the land's cap can arrive after the run's last watch tick and before the handler is restored; a green run
        # must not then let the ship run the suite past the cap
        from sampo import release
        self.baseline(["test_a.A.test_it"])
        p = c.find_project(self.repo)

        def run(path, cmd, seconds, **kw):
            os.kill(os.getpid(), signal.SIGTERM)  # no watch tick follows: the run comes back green
            return 0, ""
        with mock.patch.object(c, "run_command", side_effect=run):
            res = release._baseline_red_first(p, self.repo, {})
        self.assertIsNotNone(res, "a cap that arrived during the recorded run refuses; the suite never runs")
        self.assertEqual(res[0], 143)

    def test_a_recorded_class_matching_no_test_is_dropped_and_the_rest_run_first(self):
        # the no-match error stops run.py before any class runs: the rest of the recorded classes still get their run
        from sampo import release
        self.baseline(["test_a.A.test_it", "test_old.Gone.test_it"])
        p = c.find_project(self.repo)
        cmds = []

        def run(path, cmd, seconds, **kw):
            cmds.append(cmd)
            if "test_old.Gone" in cmd:
                return 1, "run.py: no test matches test_old.Gone\n"
            return 1, "FAILED (1 classes: test_a.A)"
        with mock.patch.object(c, "run_command", side_effect=run):
            res = release._baseline_red_first(p, self.repo, {})
        self.assertEqual(res, (1, "FAILED (1 classes: test_a.A)"), "the still-red class refuses at once")
        self.assertEqual(len(cmds), 2, cmds)
        self.assertTrue(cmds[1].endswith("test_a.A") and "test_old" not in cmds[1], cmds[1])

    def test_a_recorded_class_that_matches_no_test_is_no_verdict_and_the_suite_decides(self):
        self.baseline(["test_old.Gone.test_it"])  # renamed or deleted since the baseline was recorded
        open(self.gone, "w").close()
        r = self.ship()
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertNotIn("refused at once", out, "a class that matches nothing does not refuse every ship")
        self.assertEqual(self.runs(), ["full"], "the suite decides")

    def test_recorded_classes_green_then_the_suite_runs_as_before(self):
        self.baseline(["test_a.A.test_it"])
        r = self.ship()
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertEqual(self.first_runs(), ["run.py test_a.A"])
        self.assertEqual(self.runs(), ["full"], "all green: the suite runs once, as before")
        self.assertIn("add d", self.main_log())


class BehindVerifyRedOnly(BehindBase):
    """T-6573: a behind-verify sweep while trunk is red on known classes (an inherited record) reruns only those classes
    until they go green: while one still fails, no full run stands in for them, the sweep stays due and the head waits;
    once they pass, the sweep runs the whole suite as before (follow-up to T-6565)."""

    def test_a_sweep_while_trunk_is_red_reruns_only_the_known_class_and_runs_no_full_suite(self):
        self.swept()
        inherited = self.head("plugin/lib/sampo/b.py")
        slanes.pm_set(self.p, inherited, state="inherited", classes=["test_a.A"])  # trunk red on test_a.A before it
        path = os.path.join(slanes._pm_dir(self.p), ".sweep")
        c.write_atomic(path, json.dumps({"t": time.time(), "k": 9}))  # the next head makes ten: a sweep is due
        self.env(FM_POSTMERGE_RERUN="echo rerun {classes} >> $PM_MARK; echo 'FAIL: t (test_a.A.t)'; exit 1")
        sha = self.head("plugin/lib/sampo/a.py")
        ran = self.verify()
        self.assertEqual(ran, ["shape", "rerun", "test_a.A"], "only the known class ran: no full run stood in for it")
        self.assertEqual(self.rec(sha)["state"], "pending", "the head waits: it is neither red nor green")
        self.assertEqual(self.sweep_state()["k"], 9, "the sweep stays due: the counts do not restart")

    def test_once_the_known_class_goes_green_the_sweep_runs_the_whole_suite(self):
        self.swept()
        inherited = self.head("plugin/lib/sampo/b.py")
        slanes.pm_set(self.p, inherited, state="inherited", classes=["test_a.A"])
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), ".sweep"), json.dumps({"t": time.time(), "k": 9}))
        self.env(FM_POSTMERGE_RERUN="echo rerun {classes} >> $PM_MARK; exit 0")
        sha = self.head("plugin/lib/sampo/a.py")
        self.assertEqual(self.verify(), ["shape", "rerun", "test_a.A", "full"], "green alone: the whole suite decides")
        self.assertEqual(self.rec(sha)["state"], "green")
        self.assertEqual(self.sweep_state()["k"], 0, "a full pass went green: the counts start over")
        self.assertEqual(slanes._pm_known_red(self.p), [], "T-6831: the whole suite is green: the older red class is "
                         "no longer known red, so its later regression is judged, not rerun and held for ever")

    def test_a_timed_out_known_class_rerun_holds_the_sweep_and_runs_no_full_suite(self):
        """T-6831: a known-red rerun that hits its bound is no verdict: the head waits, no full run stands in for it."""
        self.swept()
        inherited = self.head("plugin/lib/sampo/b.py")
        slanes.pm_set(self.p, inherited, state="inherited", classes=["test_a.A"])
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), ".sweep"), json.dumps({"t": time.time(), "k": 9}))
        self.env(FM_POSTMERGE_RERUN="echo rerun {classes} >> $PM_MARK; echo 'timed out after 900s'; exit 124")
        sha = self.head("plugin/lib/sampo/a.py")
        ran = self.verify()
        self.assertNotIn("full", ran, ran)
        self.assertEqual(self.rec(sha)["state"], "pending", "timed out: neither red nor green")
        self.assertEqual(self.sweep_state()["k"], 9, "the sweep stays due")

    def test_a_timed_out_known_class_holds_on_every_pass_and_runs_no_full_suite(self):
        """T-6831 review: the known-red rerun holds on every pass while the red stands, whatever the hold count: no full
        suite stands in for it, and a hold is never the terminal timeout."""
        self.swept()
        inherited = self.head("plugin/lib/sampo/b.py")
        slanes.pm_set(self.p, inherited, state="inherited", classes=["test_a.A"])
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), ".sweep"), json.dumps({"t": time.time(), "k": 9}))
        self.env(FM_POSTMERGE_RERUN="echo rerun {classes} >> $PM_MARK; echo 'timed out after 900s'; exit 124")
        sha = self.head("plugin/lib/sampo/a.py")
        self.verify()
        self.assertEqual((self.rec(sha)["state"], self.rec(sha).get("holds")), ("pending", 1), "first hold: still waiting")
        self.verify()
        self.assertEqual((self.rec(sha)["state"], self.rec(sha).get("holds")), ("pending", 2), "second hold: counted")
        ran = self.verify()
        self.assertEqual((self.rec(sha)["state"], self.rec(sha).get("holds")), ("pending", 3), "third hold: still held")
        self.assertNotIn("full", ran, "no hold count lets the whole suite stand in for the known red")

    def test_the_probe_holds_on_every_pass_while_the_known_red_stands(self):
        """T-6831 review: the head probe holds on every pass while the known red stands: no hold count lets the whole suite
        stand in for it."""
        self.swept()
        inherited = self.head("plugin/lib/sampo/b.py")
        slanes.pm_set(self.p, inherited, state="inherited", classes=["test_a.A"])
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), ".sweep"), json.dumps({"t": time.time(), "k": 9}))
        self.env(FM_POSTMERGE_RERUN="echo rerun {classes} >> $PM_MARK; echo 'FAIL: t (test_a.A.t)'; exit 1")
        first = self.head("plugin/lib/sampo/a.py")
        self.head("plugin/lib/sampo/b.py")
        self.verify()
        self.assertEqual(self.rec(first)["state"], "pending", "first pass: held")
        self.verify()
        self.assertEqual(self.rec(first).get("holds"), 2, "second pass: the second hold is counted, not a timeout")
        ran = self.verify()
        self.assertEqual(self.rec(first).get("holds"), 3, "third pass: still held, the count caps nothing")
        self.assertNotIn("full", ran, "no whole suite stands in for the known red")
        self.assertNotEqual(self.rec(first)["state"], "timeout", "a hold is never the terminal timeout")

    def test_a_known_class_rerun_that_names_no_red_class_does_not_hold_the_sweep(self):
        """A stale class (renamed, gone) reruns red with no class named: no verdict, so the sweep is not held for ever."""
        self.swept()
        inherited = self.head("plugin/lib/sampo/b.py")
        slanes.pm_set(self.p, inherited, state="inherited", classes=["test_a.A"])
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), ".sweep"), json.dumps({"t": time.time(), "k": 9}))
        self.env(FM_POSTMERGE_RERUN="echo rerun {classes} >> $PM_MARK; exit 5")
        self.head("plugin/lib/sampo/a.py")
        self.assertEqual(self.verify(), ["shape", "rerun", "test_a.A", "full"])

    def test_two_heads_waiting_the_probe_of_the_head_holds_the_same_way(self):
        """Two pending heads: the probe of HEAD (_pm_green_at) takes the same hold: no full run, nothing blamed on a head."""
        self.swept()
        inherited = self.head("plugin/lib/sampo/b.py")
        slanes.pm_set(self.p, inherited, state="inherited", classes=["test_a.A"])
        c.write_atomic(os.path.join(slanes._pm_dir(self.p), ".sweep"), json.dumps({"t": time.time(), "k": 9}))
        self.env(FM_POSTMERGE_RERUN="echo rerun {classes} >> $PM_MARK; echo 'FAIL: t (test_a.A.t)'; exit 1")
        first = self.head("plugin/lib/sampo/a.py")
        second = self.head("plugin/lib/sampo/b.py")
        ran = self.verify()
        self.assertNotIn("full", ran, ran)
        self.assertEqual(ran[-2:], ["rerun", "test_a.A"], ran)
        for sha in (first, second):
            self.assertEqual(self.rec(sha)["state"], "pending")
        self.assertEqual(self.sweep_state()["k"], 9)


class TrainRecordNamesTheSets(ForemanTestCase):
    """T-12187: count selection escapes using the exact merge, independent of the landing decision."""
    SUITE = "python3 plugin/tests/run.py"

    def test_train_record_names_the_picked_and_the_failed(self):
        self.fm("init")
        p = c.find_project(self.repo)
        template = self.SUITE + " {names}"
        files = ["plugin/tests/test_direct.py", "plugin/tests/test_dep.py"]

        def affected(project, since, dependent):
            dependent.update(modules=10, picked={files[1]}, verify={"plugin/tests/test_deferred.py"})
            return self.SUITE, files[:], []

        with mock.patch.dict(os.environ, FOREMAN_FULL_GATE="0"), \
                mock.patch.object(c, "read_meta", return_value={"affected": template}), \
                mock.patch.object(cli, "affected", affected), mock.patch.object(cli, "gate_width", return_value=2), \
                mock.patch.object(cli, "suite_gate", return_value=self.SUITE), \
                mock.patch.object(cli, "_uncovered_runner", return_value=None):
            result = train._affected_gate(p, self.repo, "base", [self.SUITE])
            self.assertEqual(result, (self.SUITE, template, files))
            proposal = c.ledger_tail(p, 1, ["lane_train_dependents"])[0]["data"]
            self.assertEqual((proposal["picked"], proposal["gate_picked"]), (1, sorted(files)))
            wave = train._affected_gate(p, self.repo, "base", [self.SUITE], integration=True)
            self.assertEqual(wave[2], files + ["plugin/tests/test_deferred.py"])
            os.environ["FOREMAN_FULL_GATE"] = "1"
            self.assertIsNone(train._affected_gate(p, self.repo, "base", [self.SUITE]))

        sel = train._GateSelection()
        sel.observe({"cmd": self.SUITE, "affected": ["test_direct", "test_dep", "test_covered"],
                     "exit": 1, "failing": ["test_direct.First"]}, self.SUITE)
        sel.observe({"cmd": self.SUITE, "affected": ["test_direct.First"], "exit": 0}, self.SUITE)
        sha = "a" * 40
        got = {"merged": ["T-1"], "left_out": [], "stage_s": {"gate": 12.4},
               "selection": sel.record([(types.SimpleNamespace(id="T-1"), sha)])}
        train._train_times(p, "L-1", 1, got, {}, 16)
        # A per-lane live event follows the train. The tail limit applies before filtering.
        event = c.ledger_tail(p, 10, ["land_train"])[-1]["data"]
        self.assertEqual(event["gate_picked"], ["test_covered", "test_dep", "test_direct", "test_direct.First"])
        self.assertEqual((event["merge_shas"], event["failed_tests"]), ({"T-1": sha}, ["test_direct.First"]))
        self.assertEqual(event["gate_s"], 12.4)
        rec = {"task": "T-1", "sha": sha, "run_at": sha, "state": "pending"}
        with mock.patch.object(slanes, "_pm_rec", return_value=rec) as lookup:
            self.assertIsNone(next(train.selection_records(p))["escaped"])
            rec.update(state="red", classes=["test_late.Red"])
            settled = next(train.selection_records(p))
            lookup.assert_called_with(p, sha)
        self.assertEqual(settled["failed_tests"], ["test_direct.First", "test_late.Red"])
        self.assertTrue(settled["escaped"])
        self.assertEqual(event["failed_tests"], ["test_direct.First"])

    def test_train_records_move_the_escape_and_the_gate_wall(self):
        now = 1_800_000_000
        shas = [c * 40 for c in "abcde"]
        rows = [{"event": "land_train", "ts": c.iso(now - age), "data": {
            "lanes": ["T-1"], "gate_kind": "affected", "gate_s": sec, "gate_picked": ["test_direct", "test_dep"],
            "failed_tests": ["test_gate_only.A"], "merge_shas": {"T-1": sha}}}
                for sha, age, sec in zip(shas, [28 * 86400, 9, 1, 28 * 86400 + 1, -2], [15, 2, 7, 1, 99])]
        rows.append({"event": "lane_verified", "ts": c.iso(now), "task": "T-1",
                     "data": {"sha": shas[0], "receipt": "one"}})
        pm = {sha: {"sha": sha, "task": "T-1", "run_at": sha, "state": "green"} for sha in shas}
        pm[shas[1]].update(state="reverted", classes=["test_dep.GreenInGate"])
        pm[shas[2]].update(state="red", classes=["test_new.Y", "test_new.Z"])
        with mock.patch.object(c, "ledger_events", return_value=rows), \
                mock.patch.object(slanes, "_pm_rec", side_effect=lambda p, sha: pm[sha]) as lookup:
            s = train.selection_summary(None, now=now)
        self.assertEqual([call.args[1] for call in lookup.call_args_list], shas[:3])
        self.assertEqual((s["trains"], s["measured"], s["escapes"], s["escape_per_100"]), (3, 3, 1, 33.33))
        self.assertEqual((s["gate_wall_samples"], s["gate_wall_p50"], s["gate_wall_p90"]), (3, 7, 15))

    def test_incomplete_coverage_is_unknown_and_cannot_dilute_the_escape_rate(self):
        sha, other = "a" * 40, "b" * 40
        row = dict(sha=sha, run_at=sha, task="T-1", state="red", classes=["test_late.Late"])
        data = dict(merge_shas={"T-1": sha}, lanes=["T-1"], gate_kind="affected",
                    gate_picked=["test_x"], gate_s=1, failed_tests=[])
        events = [{"event": "land_train", "ts": c.now(), "data": data},
                  {"event": "lane_verified", "ts": c.now(), "task": "T-1",
                   "data": {"sha": sha, "receipt": "partial", "partial": True}}]
        with mock.patch.object(c, "ledger_events", return_value=events), mock.patch.object(slanes, "_pm_rec") as lookup:
            for rec in (None, dict(row, run_at=other), dict(row, sha=other), dict(row, task="T-9"),
                        dict(row, covered_by=other), dict(row, classes=["suite exit 1"]), dict(row, state="timeout"),
                        dict(row, state="green", classes=[]), dict(row, state="green", partial=True, classes=[])):
                lookup.return_value = rec
                self.assertIsNone(train.selection_summary(None)["escape_per_100"], rec)
            lookup.return_value = row
            data["gate_picked"] = ["test_late.Late.test_one"]
            self.assertEqual(next(train.selection_records(None))["selection_status"], "ambiguous")
            data.update(merge_shas={"T-1": "../other"})
            lookup.reset_mock()
            self.assertIsNone(train.selection_summary(None)["escape_per_100"])
            lookup.assert_not_called()
            data.update(merge_shas={"T-1": sha}, gate_picked_n=201)
            self.assertEqual(next(train.selection_records(None))["selection_status"], "truncated")
            data.update(gate_kind="full", gate_picked=None)
            self.assertEqual(next(train.selection_records(None))["selection_status"], "full")
            data.update(lanes=[])
            self.assertEqual(next(train.selection_records(None))["selection_status"], "no_landing")
            data.update(lanes=["T-1", "T-2"], merge_shas={"T-1": sha, "T-2": other},
                        gate_kind="affected", gate_picked=["test_one"], gate_picked_n=1)
            lookup.side_effect = [row, None]
            partial = next(train.selection_records(None))
            self.assertEqual(partial["failed_tests"], row["classes"])
            self.assertFalse(partial["verify_complete"])
            self.assertIsNone(partial["escaped"])


class TrainSelectionWire(AffectedBase):
    def test_a_failed_gate_and_green_confirm_keep_the_real_selector_and_surviving_merge(self):
        pair = ("import os, unittest\nclass Pair(unittest.TestCase):\n    def test_it(self):\n"
                "        self.assertFalse(os.path.exists('b.txt'))\n")
        a, b = self.lane(1, "test_pair.py", pair), self.lane(2, "b.txt")
        got, _ = json.JSONDecoder().raw_decode(self.fm("lane", "train", f"{a},{b}", "--json").stdout)
        self.assertEqual(got["merged"], [a])
        event = got["selection"]
        self.assertEqual(event["merge_shas"], {a: got["tip"]})
        self.assertEqual(event["failed_tests"], ["test_pair.Pair"])
        self.assertIn("test_pair", event["gate_picked"])
        self.assertIn("test_doctor", event["gate_picked"])
        self.assertFalse(os.path.exists(os.path.join(self.repo, "b.txt")))


class SharedBudget(unittest.TestCase):  # T-5542: lanes that grow one map file past its room are named before round one
    def test_two_lanes_that_fit_the_room_together_both_stay(self):
        room = {"MASTER.md": 100}
        self.assertEqual(train.budget_left_out(room, [("T-1", {"MASTER.md": 60}), ("T-2", {"MASTER.md": 40})]), [])

    def test_the_lane_that_takes_the_room_past_the_cap_is_left_out_and_named(self):
        got = train.budget_left_out({"MASTER.md": 100}, [("T-1", {"MASTER.md": 60}), ("T-2", {"MASTER.md": 50})])
        self.assertEqual([i for i, _ in got], ["T-2"])
        self.assertIn("MASTER.md", got[0][1])
        self.assertIn("110", got[0][1], "the bytes it would take name the overrun")

    def test_a_lane_left_out_takes_no_room_from_the_lanes_after_it(self):
        got = train.budget_left_out({"MASTER.md": 100}, [("T-1", {"MASTER.md": 150}), ("T-2", {"MASTER.md": 90})])
        self.assertEqual([i for i, _ in got], ["T-1"])

    def test_a_file_with_no_room_figure_or_no_growth_is_never_refused(self):
        self.assertEqual(train.budget_left_out({}, [("T-1", {"MASTER.md": 999})]), [])
        self.assertEqual(train.budget_left_out({"MASTER.md": 1}, [("T-1", {"MASTER.md": 0})]), [])

    def test_a_lane_over_the_room_is_taken_out_of_the_candidates_and_never_merges(self):  # T-6808: named AND left out
        b1, b2 = types.SimpleNamespace(id="T-1"), types.SimpleNamespace(id="T-2")
        cands = [(b1, "t1"), (b2, "t2")]
        over = train.budget_left_out({"MASTER.md": 100}, [("T-1", {"MASTER.md": 60}), ("T-2", {"MASTER.md": 50})])
        kept, left = train.room_left_out(cands, over)
        self.assertEqual([b.id for b, _ in kept], ["T-1"])
        self.assertEqual([i for i, _ in left], ["T-2"])
        self.assertIn("MASTER.md", left[0][1])


class SameClassBlame(unittest.TestCase):  # T-5542: a class blamed on a different lane in the next round stops the train
    def test_the_same_class_blamed_on_one_lane_each_round_is_no_move(self):
        seen = {}
        train.blame_moved(seen, {"T-1": ("its diff touches", "test_map.Map")})
        train.blame_moved(seen, {"T-1": ("its diff touches", "test_map.Map")})
        self.assertEqual(seen, {"test_map.Map": "T-1"})

    def test_a_class_blamed_on_another_lane_in_the_next_round_stops_and_names_it(self):
        seen = {}
        train.blame_moved(seen, {"T-1": ("r", "test_docs.MapShards")})
        with self.assertRaises(c.PolicyError) as got:
            train.blame_moved(seen, {"T-2": ("r", "test_docs.MapShards")})
        self.assertIn("test_docs.MapShards", str(got.exception))
        self.assertIn("T-1", str(got.exception))
        self.assertIn("T-2", str(got.exception))

    def test_blame_with_no_class_name_is_never_a_move(self):
        seen = {}
        train.blame_moved(seen, {"T-1": ("r", "")})
        train.blame_moved(seen, {"T-2": ("r", "")})
        self.assertEqual(seen, {})


class MergeAdditionProof(ForemanTestCase):
    """T-12183: even a successful Git merge can lose an insertion before the ordinary tests see it."""

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, check=True, text=True).stdout.strip()

    def trees(self, count=1):
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.b = types.SimpleNamespace(id="T-9911", title="Check insertion", meta={})
        self.paths = [f"lane part {n}.py" for n in range(count)]

        def commit(lines):
            for path in self.paths:
                with open(os.path.join(self.repo, path), "w") as f:
                    f.write(lines)
            self.git("add", "--", *self.paths)
            self.git("commit", "-qm", "fixture")
            return self.git("rev-parse", "HEAD")

        base = "begin = 1\nkeep = 2\nend = 3\n"
        self.git("checkout", "-qb", "fixture-trunk")
        commit(base)
        self.git("checkout", "-qb", "fixture-lane")
        self.tip = commit("lane_only = 4\n" + base)
        self.git("checkout", "-q", "fixture-trunk")
        self.before = commit(base + "trunk_only = 5\n")

    @staticmethod
    def omit_lane(run):
        # Simulate a driver returning success with only the trunk text. Use real merged commits/indexes.
        def read(wt, *args, **kwargs):
            if "merge" in args:
                i = args.index("merge") + 1
                args = (*args[:i], "-s", "ours", *args[i:])
            return run(wt, *args, **kwargs)
        return read

    def test_clean_git_result_that_loses_an_insertion_is_parked_and_filed_once(self):
        self.trees()
        with mock.patch.object(train, "_lane_git", side_effect=self.omit_lane(train._lane_git)):  # T-6325: the merge goes through it
            for _ in range(2):
                log = []
                self.assertIsNone(train._merge_in(self.repo, self.b, self.tip, log, p=self.p, prove=False))
                self.assertEqual(self.git("rev-parse", "HEAD"), self.before)
                self.assertIn("lane part 0.py:1", log[0][1])
                self.assertNotIn("lane_only", log[0][1])
        fixes = [b for b in c.load_briefs(self.p) if b.type == "FIX"]
        self.assertEqual(len(fixes), 1)
        self.assertIn(self.b.id, fixes[0].title)

    def test_an_incomplete_batch_read_holds_without_accusing_a_lane_or_filing_a_fix(self):
        self.trees()
        with mock.patch.object(cli, "_git_bytes", return_value=b""):
            log = []
            self.assertIsNone(train._merge_in(self.repo, self.b, self.tip, log, p=self.p))
        self.assertIn("could not inspect", log[0][1])
        self.assertEqual(self.git("rev-parse", "HEAD"), self.before)
        self.assertFalse([b for b in c.load_briefs(self.p) if b.type == "FIX"])

    def test_trial_merge_catches_loss_before_the_criteria_run(self):
        self.trees()
        with (mock.patch.object(slanes, "_git", side_effect=self.omit_lane(slanes._git)),
              mock.patch.object(slanes, "_verify_once") as verify,
              self.assertRaisesRegex(c.PolicyError, "lane part 0.py:1")):
            slanes._trial_verify(self.b, self.p, self.repo, self.tip, self.paths)
        verify.assert_not_called()
        self.assertEqual(self.git("rev-parse", "HEAD"), self.before)

    def test_many_shared_files_use_three_git_reads_and_preserve_both_sides(self):
        self.trees(24)
        self.git("merge", "--no-ff", "-qm", "combined", self.tip)
        head = self.git("rev-parse", "HEAD")
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as run:
            self.assertIsNone(train._missing_addition(self.repo, self.before, self.tip, head))
        self.assertLessEqual(run.call_count, 3)
        self.assertIn("trunk", train._missing_addition(self.repo, self.before, self.tip, self.tip))
        self.assertEqual(self.git("rev-parse", "HEAD"), head)

    def test_repeated_neighbours_cannot_turn_a_replacement_into_a_proven_insertion(self):
        old = "begin\nend\nbegin\nreplace this\nend"
        lane = old.replace("replace this", "replacement")
        self.assertIsNone(train._lost_line("item", old, old, lane, old))

    def test_many_tiny_lines_do_not_expand_a_bounded_blob_into_unbounded_line_tables(self):
        many = "x\n" * 300000
        self.assertIsNone(train._lost_line("item", "header", "header", "new\nheader\n" + many, "header"))

    def test_moved_lines_deleted_context_and_table_commas_are_not_lost_additions(self):
        base = 'table = {\n    "a": 1\n}\nold = 3\n'
        trunk = 'table = {\n    "a": 1,\n    "trunk": 2\n}\n'
        lane = 'table = {\n    "a": 1,\n    "lane": 4\n}\nold = 3\n'
        merged = 'table = {\n    "a": 1,\n    "lane": 4,\n    "trunk": 2\n}\n'
        self.assertIsNone(train._lost_line("table.py", base, trunk, lane, merged))
        self.assertEqual(train._lost_line("table.py", base, trunk, lane, trunk), ("lane", 3))
        self.assertEqual(train._lost_line("table.py", base, trunk, lane, lane), ("trunk", 3))
        self.assertIsNone(train._lost_line("item", "a\nb", "b", "b\na", "b"))
        self.assertIsNone(train._lost_line("item", "a", "b", "c", "b and c"))
        self.assertIsNone(train._lost_line("item", "a\nb\nc", "a\nx\nc", "a\ny\nc", "a\nx\nc"))
        self.assertIsNone(train._lost_line("item", "a\nb\nc", "a\nc", "a\nb\nx\nc", "a\nc"))


class LeaseAtAdmission(unittest.TestCase):
    """T-8969 (T-8299 follow-up): a builder's lease is judged once per lane, when the lane is admitted to the batch (its
    first build, before any gate). A lease taken while the gate runs (a 35-65 min run) parks nothing: the subset builds and
    the kept build merge the admitted lanes again without judging them against it, and an event names the lease the lane
    landed over. A lease already held at admission still leaves the lane out before a gate runs, and a lane parked for a
    lease that ends during a land is judged again in the land's next batch. The fake lease store is bus._leases."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="lease-admission-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        with open(os.path.join(self.repo, "a.py"), "w") as f:
            f.write("def f():\n    return 1\n\n\ndef g():\n    return 2\n")
        self.git("add", "a.py")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-qb", "lane")
        with open(os.path.join(self.repo, "a.py"), "w") as f:
            f.write("def f():\n    return 3\n\n\ndef g():\n    return 2\n")
        self.git("commit", "-qam", "change f")
        self.tip = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "main")
        self.store = {}  # the fake lease store: bus._leases() reads it
        patch = mock.patch("sampo.bus._leases", side_effect=lambda: dict(self.store))
        patch.start()
        self.addCleanup(patch.stop)
        self.p = types.SimpleNamespace(slug="proj")
        self.b = types.SimpleNamespace(id="T-1", title="lane")

    def git(self, *args):
        r = subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True, check=True)
        return r.stdout

    def lease(self, sym="f", task="T-2", key="lease-1"):
        self.store[key] = {"file": "a.py", "symbol": sym, "project": "proj", "task": task, "session": "s-2",
                           "by": "scope", "until": time.time() + 3600, "advisory": False}

    def judge(self, admitted, log=None):
        return train._lease_clashed(self.p, self.b, self.repo, self.tip, [] if log is None else log, admitted=admitted)

    def test_a_lease_taken_after_admission_parks_nothing_and_is_named_in_an_event(self):
        admitted, log = set(), []
        self.assertFalse(self.judge(admitted, log), "no lease at admission: the lane is admitted")
        self.assertIn(self.b.id, admitted)
        self.lease("f")  # a builder takes the lease while the gate runs
        with mock.patch.object(c, "log_event") as event:
            self.assertFalse(self.judge(admitted, log), "a lease taken after the lane was admitted parks no lane")
        self.assertEqual(log, [], "nothing is left out for it")
        names = [json.dumps(call.kwargs.get("data", {})) for call in event.call_args_list]
        self.assertTrue(any("a.py::f" in n for n in names), f"an event names the lease it landed over: {names}")

    def test_a_lease_held_at_admission_leaves_the_lane_out_before_any_gate(self):
        self.lease("f")
        admitted, log = set(), []
        self.assertTrue(self.judge(admitted, log), "a lane whose clash exists at admission is left out")
        self.assertEqual(log[0][0], self.b.id)
        self.assertIn("a.py::f", log[0][1], "and the lease is named")
        self.assertNotIn(self.b.id, admitted, "it is not admitted: no later build merges it")

    def test_a_lease_held_at_admission_refuses_the_merge_with_no_git_merge_run(self):
        self.lease("f")
        before = self.git("rev-parse", "HEAD")
        with mock.patch.object(train, "_git", wraps=train._git) as git:
            got = train._merge_in(self.repo, self.b, self.tip, [], p=self.p, admitted=set())
        self.assertIsNone(got, "the lane is refused")
        self.assertEqual(self.git("rev-parse", "HEAD"), before, "trunk's tree is not touched")
        self.assertFalse([call for call in git.call_args_list if "merge" in call.args], "no merge is made for a leased lane")

    def test_a_lane_admitted_before_a_lease_is_judged_clean_at_every_later_build(self):
        admitted = {self.b.id}  # the first build admitted it; the subset and kept builds run after the lease
        self.lease("f")
        with mock.patch.object(c, "log_event"):
            self.assertFalse(self.judge(admitted), "a subset or kept build never parks an admitted lane for a mid-gate lease")

    def test_failed_lease_reads_cannot_admit_a_lane_or_wake_a_park(self):
        self.lease()
        git = train._git
        tid = self.b.id
        for flag in ("--name-only", "-U0"):
            def timeout(*args, **kwargs):
                return subprocess.CompletedProcess(args, 124, "", "") if flag in args else git(*args, **kwargs)

            with self.subTest(flag=flag), mock.patch.object(train, "_git", side_effect=timeout):
                admitted, log = set(), []
                self.assertTrue(self.judge(admitted, log))
                self.assertNotIn(tid, admitted)
                self.assertIn("cannot", log[0][1])
                self.assertEqual(train._park_kind(log[0][1]), ("refused", "leased"))
                self.assertEqual(train._lease_back(self.p, [tid], {tid: self.b}, self.repo, lambda b: self.tip), [])
                self.assertFalse(self.judge({tid}), "prior admission still holds")
        self.assertTrue(self.judge(set()), "still leased after Git recovers")
        self.store.clear()
        self.assertFalse(self.judge(set()))

    def test_keep_wakes_for_the_same_lane_on_lease_release_without_another_arrival(self):
        from sampo import hitl, lanes
        tid = self.b.id
        cycles = []

        def ready(*args, **kw):
            return train._lease_back(self.p, [tid], {tid: self.b}, self.repo, lambda b: self.tip)

        def report(*args):
            self.assertFalse(self.store, "no repeated land while leased")
            cycles.append(tid)
            if len(cycles) == 1:
                self.lease()  # held by the time admission checks it

        self.p.dir = self.tmp

        def release(watches, timeout):
            self.assertIn((self.p.dir, None), watches)
            self.assertEqual(timeout, train.KEEP_PAUSE_POLL_S)
            self.assertTrue(self.store, "a freed lane must wake the next poll")
            self.store.clear()

        clock = mock.Mock(wraps=time)
        clock.sleep.side_effect = AssertionError("expected the state watch")
        clock.monotonic.side_effect = range(0, 3600, 60)
        with (mock.patch.dict(os.environ, FOREMAN_LAND_KEEP_POLL_S="30"),
              mock.patch.object(c, "wait_watch", side_effect=release) as wake,
              mock.patch.object(train, "time", clock), mock.patch.object(train, "first_ids", return_value=[]),
              mock.patch.object(c, "load_briefs", return_value=[self.b]), mock.patch.object(c, "panicked", return_value=False),
              mock.patch.object(lanes, "awaiting_merge", side_effect=ready), mock.patch.object(train, "_successor"),
              mock.patch.object(train, "_land_lock", return_value=contextlib.nullcontext()),
              mock.patch.object(train, "paused_stop", side_effect=lambda p: len(cycles) == 2),
              mock.patch.object(train, "_land_report", side_effect=report), mock.patch.object(hitl, "land_scope", return_value=set()),
              mock.patch.object(hitl, "extend_land_scope", return_value="held") as gate,
              contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())):
            train._land_keep_loop(self.p, types.SimpleNamespace(), self.repo, None)
        wake.assert_called_once()
        self.assertEqual(cycles, [tid, tid])
        self.assertEqual([call.args[1] for call in gate.call_args_list], [[tid], [tid]])

    def test_a_lane_parked_for_a_lease_rejoins_the_same_land_once_the_lease_ends(self):
        self.lease("f")
        waiting = ["T-1"]
        self.assertEqual(train._lease_back(self.p, waiting, {"T-1": self.b}, self.repo, lambda b: self.tip), [],
                         "still leased: it stays parked")
        self.store.clear()  # the lease ends while the land runs
        self.assertEqual(train._lease_back(self.p, waiting, {"T-1": self.b}, self.repo, lambda b: self.tip), ["T-1"],
                         "free now: it joins the next batch of this land")


class GreenSkipPerClass(unittest.TestCase):
    """T-3643: the probe's green-evidence skip decides per class (test file): a class whose own files and linked sources
    are unchanged since its green run is skipped, a class whose recorded file changed is run, whatever the others did."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="green-per-class-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = os.path.join(self.tmp, "repo")
        os.makedirs(self.root)
        self.git("init", "-q")
        self.git("config", "user.email", "t@t")
        self.git("config", "user.name", "t")
        self.write("test_a.py", "a\n")
        self.write("a_src.py", "a\n")
        self.write("test_b.py", "b\n")
        self.write("b_src.py", "b\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.tree = self.git("rev-parse", "HEAD^{tree}")  # the tree the green run was on

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True, check=True).stdout.strip()

    def write(self, name, text):
        with open(os.path.join(self.root, name), "w") as f:
            f.write(text)

    def test_only_the_class_whose_recorded_file_changed_is_run(self):
        self.write("b_src.py", "b2\n")  # class test_b's linked source changes; test_a's files do not
        self.git("commit", "-qam", "the base moves")
        p = mock.Mock(root=self.root)
        b = mock.Mock()
        b.evidence.return_value = [f"- (step 1) `python3 -m unittest test_a.py test_b.py` → exit 0 [ran] [tree {self.tree}]"]
        links = {"test_a.py": ["a_src.py"], "test_b.py": ["b_src.py"]}
        with mock.patch.object(smap, "load", return_value={"tests": links}):
            held = train._ran_green(p, b, ["test_a.py", "test_b.py", "test_c.py"], set())
        self.assertEqual(set(held), {"test_a.py"}, "test_a is skipped; test_b, whose source changed, runs; test_c, "
                                                   "no green run of its own, runs")

    def test_a_source_whose_name_git_quotes_still_counts_as_moved(self):  # adversary: git C-quotes a quote, tab or newline
        name = 'q"src.py'  # without -z, git lists it as "q\"src.py" and the cover misses it
        self.write(name, "q\n")
        self.git("add", ".")
        self.git("commit", "-qm", "add a quoted-name source")
        tree = self.git("rev-parse", "HEAD^{tree}")  # the green run's tree: test_a's own file is unchanged after it
        self.write(name, "q2\n")
        self.git("commit", "-qam", "the quoted source moves")
        p = mock.Mock(root=self.root)
        b = mock.Mock()
        b.evidence.return_value = [f"- (step 1) `python3 -m unittest test_a.py` → exit 0 [ran] [tree {tree}]"]
        links = {"test_a.py": [name]}
        with mock.patch.object(smap, "load", return_value={"tests": links}):
            held = train._ran_green(p, b, ["test_a.py"], set())
        self.assertEqual(held, {}, "the quoted source moved on the base: test_a must run, not be skipped")

    def test_a_linked_source_renamed_on_the_base_counts_as_moved(self):  # maintainer: --no-renames lists the old name too
        tree = self.git("rev-parse", "HEAD^{tree}")  # the green run's tree, before the rename
        self.git("mv", "a_src.py", "a_new.py")
        self.git("commit", "-qm", "rename the linked source")
        p = mock.Mock(root=self.root)
        b = mock.Mock()
        b.evidence.return_value = [f"- (step 1) `python3 -m unittest test_a.py` → exit 0 [ran] [tree {tree}]"]
        links = {"test_a.py": ["a_src.py"]}
        with mock.patch.object(smap, "load", return_value={"tests": links}):
            held = train._ran_green(p, b, ["test_a.py"], set())
        self.assertEqual(held, {}, "a rename away from the linked source ends test_a's reuse: it must run")


class Quarantine(ForemanTestCase):  # T-8171: a class red once and green on its rerun is quarantined by test id, filed once
    OUT = "FAIL: test_it (test_x.X.test_it)\n"

    def setUp(self):
        super().setUp()
        self.fm("init")

    def quarantine(self, out=OUT):
        p = c.find_project(self.repo)
        return train._quarantine(p, "sh suite.sh", "tree1", out, ["test_x.X"]), p

    def open_flake_tasks(self, p, test):
        """The open briefs whose raw request carries the quarantine key of `test` (its one fix task)."""
        key = f"flake:{test}"
        return [b.id for b in c.load_briefs(p) if b.status not in c.CLOSED and key in b.section("Raw request")]

    def test_Quarantine_a_red_then_green_class_is_recorded_by_test_id_in_flakes_json(self):
        (ids, note), p = self.quarantine()
        self.assertEqual(ids, ["test_x.X.test_it"])
        with open(os.path.join(p.dir, "flakes.json"), encoding="utf-8") as f:
            self.assertIn("test_x.X.test_it", json.load(f)["flaky"], "the record is keyed by the test id")

    def test_Quarantine_files_one_fix_task_under_the_test_key_and_a_repeat_finds_it_open(self):
        (ids, note), p = self.quarantine()
        tasks = self.open_flake_tasks(p, "test_x.X.test_it")
        self.assertEqual(len(tasks), 1, "one fix task per quarantined test")
        self.assertEqual(c.find_brief(p, tasks[0]).meta.get("source"), "discovered")
        self.assertIn(tasks[0], note, "the note names the task")
        (ids, note), p = self.quarantine()
        self.assertEqual(self.open_flake_tasks(p, "test_x.X.test_it"), tasks, "a repeat flake files no second task")
        self.assertIn("open", note, "and the note says the task was already open")

    def test_Quarantine_report_only(self):  # T-8171: nothing skips a quarantined test, so neither text may say so
        (ids, note), p = self.quarantine()
        self.assertIn("report only, the rerun decided", note)
        self.assertIn("test_x.X.test_it", note)
        said = c.find_brief(p, self.open_flake_tasks(p, "test_x.X.test_it")[0]).section("Raw request")
        self.assertIn("Report only", said)
        self.assertNotRegex(note + said, "skipped")

    def test_Quarantine_ledger(self):  # T-8171: one dated train_quarantine line naming the ids; output naming no test writes none
        (ids, note), p = self.quarantine()
        events = c.ledger_events(p, ["train_quarantine"])
        self.assertEqual(len(events), 1, "one ledger line per quarantine")
        self.assertEqual(events[0]["data"]["ids"], ["test_x.X.test_it"])
        self.assertTrue(events[0]["ts"], "the line is dated")
        (_, _), p = self.quarantine("timed out after 9s\n")
        self.assertEqual(len(c.ledger_events(p, ["train_quarantine"])), 1, "a failure that names no test writes no line")

    def test_a_busy_quarantine_ledger_waits_once_and_never_reports_a_filing(self):
        original, waits = c._flock_wait, []

        def busy(f, timeout, **kw):
            if kw.get("progress") == "ledger.jsonl":
                waits.append(timeout)
                return False
            return original(f, timeout, **kw)

        with mock.patch.object(c, "LOCK_WAIT", 300), mock.patch.object(c, "_flock_wait", side_effect=busy):
            (ids, note), p = self.quarantine()
        self.assertEqual(waits, [1.0], "a second wait while filing a FIX would also block the train")
        self.assertEqual(ids, ["test_x.X.test_it"])
        self.assertIn("ledger line not written", note)
        self.assertIn("fix task not filed", note)
        self.assertIn("report only, the rerun decided", note)
        self.assertFalse(c.ledger_events(p, ["train_quarantine"]))
        self.assertFalse(self.open_flake_tasks(p, ids[0]))
        self.quarantine()
        self.assertEqual(len(self.open_flake_tasks(p, ids[0])), 1)

    def test_Quarantine_a_failure_that_names_no_test_records_and_files_nothing(self):
        (ids, note), p = self.quarantine("timed out after 9s\n")
        self.assertEqual(ids, [])
        self.assertEqual(note, "")
        self.assertEqual(self.open_flake_tasks(p, "test_x.X.test_it"), [])

    def test_Quarantine_a_fix_task_that_cannot_be_filed_is_said_in_the_note(self):  # review: busy lock hid the task
        p = c.find_project(self.repo)
        with mock.patch("sampo.eco.capture_once", side_effect=OSError("lock busy")):
            ids, note = train._quarantine(p, "sh suite.sh", "tree1", self.OUT, ["test_x.X"])
        self.assertEqual(ids, ["test_x.X.test_it"])
        self.assertIn("report only, the rerun decided", note)
        self.assertIn("fix task not filed: OSError", note)

    def test_a_failed_flake_write_keeps_the_fix_but_never_claims_a_record(self):
        p = c.find_project(self.repo)
        write = c.write_atomic

        def busy(path, *args, **kwargs):
            if path == os.path.join(p.dir, "flakes.json"):
                raise OSError("no space")
            return write(path, *args, **kwargs)

        with mock.patch.object(c, "write_atomic", side_effect=busy):
            self.assertEqual(train._note_flaky(p, "sh suite.sh", "tree1", self.OUT, ["test_x.X"]), [])
            (ids, note), _ = self.quarantine()
        self.assertEqual(ids, [])
        self.assertNotIn("recorded in flakes.json", note)
        self.assertIn("unconfirmed", note)
        self.assertIn("report only, the rerun decided", note)
        task, = self.open_flake_tasks(p, "test_x.X.test_it")
        self.assertIn(task, note)

    def test_a_flake_pair_is_one_write_and_only_retained_ids_get_credit(self):
        p = c.find_project(self.repo)
        out = self.OUT + "FAIL: test_z (test_x.X.test_z)\n"
        with mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as write, mock.patch.object(c, "FLAKY_KEEP", 1):
            got = train._note_flaky(p, "sh suite.sh", "tree1", out, ["test_x.X"])
        with open(os.path.join(p.dir, "flakes.json")) as stream:
            ledger = json.load(stream)
        self.assertEqual(got, list(ledger["flaky"]))
        self.assertEqual(len(got), 1)
        self.assertEqual(ledger["pending"], {})
        self.assertEqual(write.call_count, 1)

    def test_an_unreadable_tree_does_not_claim_or_consume_an_earlier_failure(self):
        p = c.find_project(self.repo)
        c.note_flakes(p, [("sh suite.sh", 1, self.OUT)], "earlier")
        self.assertEqual(train._note_flaky(p, "sh suite.sh", "", self.OUT, ["test_x.X"]), [])
        with open(os.path.join(p.dir, "flakes.json")) as stream:
            self.assertEqual(json.load(stream)["pending"]["sh suite.sh"]["tree"], "earlier")

    def test_Quarantine_a_test_id_with_markup_is_neither_recorded_nor_filed(self):  # review: ids reach a brief raw
        out = "FAIL: test_it (test_x.X.test_it)\nFAIL: evil (test_x.X.evil`touch pwned`)\n"
        (ids, note), p = self.quarantine(out)
        self.assertEqual(ids, ["test_x.X.test_it"])
        self.assertEqual(len(self.open_flake_tasks(p, "test_x.X.evil")), 0)
        self.assertNotIn("`", note)

    def test_Quarantine_a_shell_metacharacter_id_from_a_FAIL_line_is_neither_recorded_nor_filed(self):  # review: $( ) ; pass \S+
        out = "--- FAIL: test_x.X.t[$(touch;id)]\n"
        (ids, note), p = self.quarantine(out)
        self.assertEqual(ids, [], "an id the filter cannot vouch for is refused, not recorded")
        self.assertEqual(note, "")
        self.assertEqual(self.open_flake_tasks(p, "test_x.X.t[$(touch;id)]"), [])

    def test_Quarantine_a_plain_parametrized_id_with_punctuation_is_still_recorded(self):
        (ids, note), p = self.quarantine("--- FAIL: test_x.X.t[a=1,b+2]\n")
        self.assertEqual(ids, ["test_x.X.t[a=1,b+2]"], "pytest's = , + in a parametrized id stay allowed")


class GateLog:  # T-3589: the gate logs its start, its verdict and its end per run; each lane's criterion logs its start
    """A gated land's fixture: a gate that takes 3 s, and per lane a criterion that appends "<n> <epoch>" to checks.log,
    so a test can tell which train's gate a lane's check ran in."""
    def setUp(self):
        super().setUp()
        self.fm("check", "rm", "1")
        self.log = os.path.join(self.tmp, "gate-log")  # per gate run, "S|T|E pid ...": start, verdict, end
        self.checks = os.path.join(self.tmp, "checks.log")  # "<lane n> <epoch>" per criterion run
        # T-3589: the gate outlasts a prefetched check on a loaded host (its child process), so the next train finds it done
        self.fm("check", "add", f"echo S $$ $(date +%s.%N) >> {self.log}; echo T $$ CLEAN >> {self.log}; sleep 10; "
                                f"echo E $$ $(date +%s.%N) >> {self.log}; test ! -e BREAK")

    def gate_spans(self):
        """[(start, end)] of every gate run that has ended, by epoch seconds, in start order."""
        rows = read(self.log).split("\n") if os.path.exists(self.log) else []
        spans, opened = [], {}
        for row in rows:
            parts = row.split()
            if len(parts) == 3 and parts[0] == "S":
                opened[parts[1]] = float(parts[2])
            elif len(parts) == 3 and parts[0] == "E" and parts[1] in opened:
                spans.append((opened.pop(parts[1]), float(parts[2])))
        return spans

    def criterion_times(self, n):
        """The epoch seconds at which lane n's criterion ran (one entry per run)."""
        rows = read(self.checks).split("\n") if os.path.exists(self.checks) else []
        return [float(r.split()[1]) for r in rows if r.split()[:1] == [str(n)]]

    def names_on_trunk(self):
        return self.git("ls-tree", "--name-only", "HEAD").split()

    def land_gated(self, *tids):
        """`sampo lane land --batch 1` over the lanes: one train per lane, in order. A finished lane is audited and
        returned by its builder (LandCase's helpers), as a land finds it."""
        for t in tids:
            self.audited(t)
            self.returned(t, f"Lane {t}")
        # T-3589: an idle fake host (FOREMAN_HOST), so a loaded test machine never blocks the prefetch
        return self.fm("lane", "land", "--batch", "1",
                       env={"SAMPO_HAND_CLOSE": "0", "FOREMAN_HOST": "load=1,cpus=16,mem_mb=8000"},
                       check=False, timeout=600)


class Prefetch(GateLog, test_lane_land.LandCase):  # T-3589: while a gated train gates, the next batch's lanes are checked on scratch trees
    def test_the_next_batch_is_checked_while_the_current_train_gates(self):
        ids = [self.lane(1, "a.txt", ac=f"echo 1 $(date +%s.%N) >> {self.checks}", when=test_lane_land.OLD),
               self.lane(2, "b.txt", ac=f"echo 2 $(date +%s.%N) >> {self.checks}", when=test_lane_land.OLD),
               self.lane(3, "c.txt", ac=f"echo 3 $(date +%s.%N) >> {self.checks}", when=test_lane_land.OLD)]
        r = self.land_gated(*ids)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        spans = self.gate_spans()
        self.assertEqual(len(spans), 3, f"one gate run per train: {spans}")
        s2, s3 = spans[1][0], spans[2][0]
        # the prefetch checks a lane before its own train's gate starts (the close's own criterion runs come after it)
        self.assertLess(min(self.criterion_times(2)), s2, "lane 2's check ran before train 2's gate: the prefetch")
        self.assertLess(min(self.criterion_times(3)), s3, "lane 3's check ran before train 3's gate: the prefetch")
        for n, start in ((2, s2), (3, s3)):
            self.assertEqual(len([t for t in self.criterion_times(n) if t < start]), 1, f"lane {n} was checked once, not twice")
        # trains 2 and 3 took the prefetched checks (train 1 had none ahead of it)
        p = c.find_project(self.repo)
        # More than a tail of unrelated events can follow the trains before this assertion runs.
        for _ in range(51):
            c.log_event(p, "fixture_after_land")
        # This disposable ledger covers just one land. Check the identity and count for every train.
        events = c.ledger_events(p, ("precheck_prefetch_failed", "land_train"))
        reuse = [(e["data"]["train"], e["data"]["precheck"]["reused"]) for e in events if e["event"] == "land_train"]
        self.assertEqual(reuse, [(1, 0), (2, 1), (3, 1)], f"trains 2 and 3 take the prefetch: {events}")
        for name in ("a.txt", "b.txt", "c.txt"):
            self.assertIn(name, self.names_on_trunk())


class PrecheckReuse(unittest.TestCase):  # T-3589: a cached check serves a lane only for its own tip and a base it can't see
    ENTRY = {"v": train.PRECHECK_V, "tip": "T1", "base_tree": "B1", "files": ["a.py", "tests/test_a.py"],
             "judged": False, "tests": True, "crit": "C1", "at": time.time()}

    def reuse(self, **over):
        args = dict(entry=self.ENTRY, tip="T1", base_tree="B1", moved=[], judged=False, tests=True, crit="C1")
        args.update(over)
        return train.precheck_reuse(**args)

    def test_the_same_tip_and_base_tree_reuse_the_check(self):
        self.assertEqual(self.reuse(), (True, ""))

    def test_an_entry_of_another_or_no_format_version_is_rechecked(self):  # T-13948: the stored "v" must match PRECHECK_V
        for entry in ({**self.ENTRY, "v": train.PRECHECK_V + 1}, {k: v for k, v in self.ENTRY.items() if k != "v"}):
            ok, why = self.reuse(entry=entry)
            self.assertFalse(ok)
            self.assertIn("format", why)

    def test_changed_acceptance_commands_or_gates_rerun(self):  # they live in the brief and the meta, not in either tree
        ok, why = self.reuse(crit="C2")
        self.assertFalse(ok)
        self.assertIn("acceptance", why)

    def test_an_old_check_reruns(self):  # the machine it ran on may have changed
        ok, why = self.reuse(entry=dict(self.ENTRY, at=time.time() - train.PRECHECK_MAX_AGE_S - 1))
        self.assertFalse(ok)
        self.assertIn("old", why)

    def test_an_unreadable_base_tree_is_never_equal(self):
        self.assertFalse(self.reuse(entry=dict(self.ENTRY, base_tree=""), base_tree="")[0])

    def test_a_missing_entry_reruns(self):
        ok, why = self.reuse(entry=None)
        self.assertFalse(ok)
        self.assertIn("no earlier check", why)

    def test_a_moved_lane_tip_reruns_and_says_so(self):
        ok, why = self.reuse(tip="T2")
        self.assertFalse(ok)
        self.assertIn("tip", why)

    def test_a_base_diff_that_touches_no_lane_file_reuses_the_check(self):
        self.assertEqual(self.reuse(base_tree="B2", moved=["docs/notes.md", "lib/other.py"]), (True, ""))

    def test_a_base_diff_touching_a_lane_file_reruns_and_names_the_file(self):
        ok, why = self.reuse(base_tree="B2", moved=["lib/other.py", "a.py"])
        self.assertFalse(ok)
        self.assertIn("a.py", why)

    def test_a_base_diff_touching_a_linked_test_reruns(self):
        ok, why = self.reuse(base_tree="B2", moved=["tests/test_a.py"])
        self.assertFalse(ok)
        self.assertIn("tests/test_a.py", why)

    def test_a_base_diff_touching_a_test_the_lane_does_not_name_reruns(self):  # the probe runs the map-linked tests too
        ok, why = self.reuse(base_tree="B2", moved=["lib/other.py", "tests/test_other.py"])
        self.assertFalse(ok)
        self.assertIn("tests/test_other.py", why)

    def test_a_base_diff_touching_a_test_reuses_the_check_when_it_ran_no_probe_tests(self):
        entry = dict(self.ENTRY, tests=False)
        self.assertEqual(self.reuse(entry=entry, tests=False, base_tree="B2", moved=["tests/test_other.py"]), (True, ""))

    def test_a_check_run_with_other_flags_reruns(self):
        ok, why = self.reuse(judged=True)
        self.assertFalse(ok)
        self.assertIn("judged", why)
        ok, why = self.reuse(tests=False)
        self.assertFalse(ok)
        self.assertIn("tests", why)

    def test_a_kept_base_that_git_would_read_as_an_option_is_never_diffed(self):  # T-12093
        out = os.path.join(tempfile.mkdtemp(), "out.txt")
        entry = dict(PrecheckReuse.ENTRY, base_tree="--output=" + out)
        with mock.patch.object(train, "precheck_cached", return_value=entry), \
                mock.patch.object(train, "_git") as git:
            got = train._precheck_lookup(mock.Mock(), "/main", "B2", types.SimpleNamespace(id="T-1"), "T1", False, True)
        self.assertEqual(got, (None, "the kept check names no base tree"))
        git.assert_not_called()
        self.assertFalse(os.path.exists(out))


class PrecheckKeepsOnlyACleanTip(unittest.TestCase):  # T-12084 review: a cached green is the lane's tree at its tip
    def keep(self, lane_tree, status="", rc=0):
        p, b = mock.Mock(), types.SimpleNamespace(id="T-1", meta={"lane": "/w", "lane_branch": "foreman/T-1"})

        def git(repo, *args):  # the tip's tree, and the lane worktree's porcelain status
            return types.SimpleNamespace(stdout=status, returncode=rc) if "status" in args else types.SimpleNamespace(
                stdout="tip-tree\n", returncode=0)
        with mock.patch.object(train, "precheck_store") as store, \
                mock.patch.object(train, "_lane_files", return_value=[]), \
                mock.patch.object(train, "_precheck_crit", return_value="crit"), \
                mock.patch.object(train, "_git", side_effect=git), \
                mock.patch("os.path.isdir", return_value=True), \
                mock.patch("sampo.lanes._lane_tree", return_value=lane_tree):
            train._precheck_keep(p, "/main", "main", "bt", b, "tip", False, False, "", [], {})
        return store.called

    def test_a_green_is_kept_when_the_lane_tree_is_its_tip(self):
        self.assertTrue(self.keep("tip-tree"))

    def test_a_green_is_not_kept_when_the_lane_worktree_is_not_its_tip(self):  # criteria ran on other edits
        self.assertFalse(self.keep("edited-tree"))
        self.assertFalse(self.keep(None), "a dirty or moved lane worktree (no clean tree) keeps nothing")

    def test_a_green_is_not_kept_when_the_lane_has_untracked_files(self):  # a criterion may pass only because of one
        self.assertFalse(self.keep("tip-tree", status="?? new_module.py\n"))

    def test_a_green_is_not_kept_when_git_could_not_read_the_lane(self):  # T-8253: no answer is no clean lane
        self.assertFalse(self.keep("tip-tree", rc=128))


class PrefetchOff(unittest.TestCase):  # T-3589: live mode, a paused project, a full disk and a strained host start no prefetch
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.p = types.SimpleNamespace(slug="s", root=self.dir, dir=self.dir, lane=self.dir)
        self.addCleanup(shutil.rmtree, self.dir, True)
        with open(os.path.join(self.dir, "meta.json"), "w") as f:
            f.write("{}")  # a project has its meta: the cache key reads its gate checks
        patches = {"live_mode": mock.patch.object(train, "live_mode", return_value=False),
                   "paused_stop": mock.patch.object(train, "paused_stop", return_value=""),
                   "machine_stop": mock.patch.object(train, "machine_stop", return_value=""),
                   "host_strain": mock.patch.object(train.c, "host_strain", return_value=None)}
        self.mocks = {}
        for k, pt in patches.items():
            self.mocks[k] = pt.start()
            self.addCleanup(pt.stop)

    def test_a_gated_project_on_an_idle_host_may_prefetch(self):
        self.assertEqual(train.prefetch_blocked(self.p), "")

    def test_live_mode_starts_no_prefetch(self):
        self.mocks["live_mode"].return_value = True
        self.assertTrue(train.prefetch_blocked(self.p))
        self.assertIsNone(train.start_prefetch(self.p, self.dir, "base", [(types.SimpleNamespace(id="T-1", meta={}), "tip")], False))

    def test_a_paused_project_starts_no_prefetch(self):
        self.mocks["paused_stop"].return_value = "paused: sampo pause is on"
        self.assertIn("paused", train.prefetch_blocked(self.p))

    def test_a_full_disk_starts_no_prefetch(self):
        self.mocks["machine_stop"].return_value = "the disk is full"
        self.assertIn("disk", train.prefetch_blocked(self.p))

    def test_a_strained_host_starts_no_prefetch(self):
        self.mocks["host_strain"].return_value = "load 40 on 16 CPUs"
        self.assertIn("load", train.prefetch_blocked(self.p))

    def test_the_env_switch_starts_no_prefetch(self):  # operator: every gated land prefetches, so there must be an off switch
        with mock.patch.dict(os.environ, {"SAMPO_NO_PREFETCH": "1"}):
            self.assertIn("SAMPO_NO_PREFETCH", train.prefetch_blocked(self.p))

    def test_the_foreman_env_switch_names_its_own_variable(self):  # T-12516: FOREMAN_NO_PREFETCH alone must not blame SAMPO_
        with mock.patch.dict(os.environ, {"FOREMAN_NO_PREFETCH": "1"}, clear=False):
            os.environ.pop("SAMPO_NO_PREFETCH", None)
            reason = train.prefetch_blocked(self.p)
        self.assertIn("FOREMAN_NO_PREFETCH", reason)
        self.assertNotIn("SAMPO_NO_PREFETCH", reason)

    def brief(self):
        return types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [])

    def prefetch(self, stdout, hold="", rc=0):
        """prefetch_run over one lane whose check process prints `stdout`; the argvs it ran."""
        done, ran = subprocess.CompletedProcess([], rc, stdout, ""), []

        def fan(argvs, cwd, jobs, timeout=7200, each=None, group=None):
            ran.extend(argvs)
            for i, _ in enumerate(argvs):
                each(i, done)
            return [done for _ in argvs]
        with mock.patch.object(train, "_fan", side_effect=fan), mock.patch("sampo.lanes.land_holds", return_value=hold), \
                mock.patch.object(train, "_lane_files", return_value=[]):
            train.prefetch_run(self.p, self.dir, "base", [(self.brief(), "tip")], False)
        return ran

    def test_a_red_check_is_never_cached(self):  # a missing tool or a loaded host reads as red: the next train judges afresh
        self.prefetch(train.MARK + json.dumps({"why": "criterion 1 red", "seen": [], "info": {}}) + "\n")
        self.assertIsNone(train.precheck_cached(self.p, "T-1"))

    def test_a_lane_the_train_would_hold_runs_none_of_its_commands(self):
        self.assertEqual(self.prefetch("", hold="the guard refuses x (core)"), [])

    def test_a_prefetched_check_ends_itself_if_its_land_is_killed(self):
        argv = self.prefetch("")[0]
        self.assertIn(str(train.PREFETCH_TIMEOUT_S), argv[:5])
        self.assertEqual(os.path.basename(argv[0]), "timeout")

    def test_a_cache_entry_that_is_no_object_reads_as_none(self):
        with open(os.path.join(self.dir, "precheck.json"), "w") as f:
            json.dump({"T-1": 5}, f)
        self.assertIsNone(train.precheck_cached(self.p, "T-1"))

    def test_the_land_stops_a_running_prefetch_and_its_processes(self):
        job = train._Prefetch(["T-1"])
        pidfile, got = os.path.join(self.dir, "pid"), []
        job.thread = threading.Thread(target=lambda: got.append(
            job.run(["sh", "-c", f"echo $$ > {pidfile}; sleep 60"], self.dir, dict(os.environ), 60)), daemon=True)
        train._PREFETCH[self.dir] = job
        self.addCleanup(train._PREFETCH.pop, self.dir, None)
        job.thread.start()
        for _ in range(200):
            if os.path.exists(pidfile) and os.path.getsize(pidfile):
                break
            time.sleep(0.05)
        t0 = time.monotonic()
        train.stop_prefetch(self.p)
        self.assertLess(time.monotonic() - t0, 30)
        self.assertFalse(job.thread.is_alive())
        self.assertNotEqual(got[0].returncode, 0)
        self.assertEqual(job.run(["true"], self.dir, dict(os.environ), 5).returncode, 124, "nothing starts after a stop")

    def test_a_pause_entered_after_the_prefetch_starts_launches_no_more_checks(self):  # adversary: queued rows ran on
        calls = []

        def paused_after_the_first(p):  # the pause lands once the first row's check has started
            calls.append(p)
            return "" if len(calls) == 1 else "paused: sampo pause is on"
        self.mocks["paused_stop"].side_effect = paused_after_the_first
        rows = [(types.SimpleNamespace(id=f"T-{i}", meta={}, verify_cmds=lambda: []), "tip") for i in range(1, 4)]
        marks = [os.path.join(self.dir, f"ran-{i}") for i in range(3)]
        argvs = [["sh", "-c", f"touch {m}"] for m in marks]
        with mock.patch.object(train, "_child_argv", side_effect=argvs), mock.patch.object(train, "PROBE_JOBS", 1), \
                mock.patch("sampo.lanes.land_holds", return_value=""), \
                mock.patch.object(train, "_lane_files", return_value=[]):
            train.prefetch_run(self.p, self.dir, "base", rows, False, train._Prefetch(r[0].id for r in rows))
        self.assertTrue(os.path.exists(marks[0]), "the check started before the pause ran")
        self.assertEqual([os.path.exists(m) for m in marks[1:]], [False, False],
                         "a pause entered after the prefetch starts launches no further check")

    def test_a_train_waits_for_the_prefetch_of_its_own_lanes_only(self):
        job, end = train._Prefetch(["T-1"]), threading.Event()
        job.thread = threading.Thread(target=end.wait, args=(30,), daemon=True)
        train._PREFETCH[self.dir] = job
        self.addCleanup(train._PREFETCH.pop, self.dir, None)
        self.addCleanup(end.set)
        job.thread.start()
        self.assertEqual(train.wait_prefetch(self.p, ["T-2"]), 0.0)
        self.assertIsNone(train.start_prefetch(self.p, self.dir, "base", [(self.brief(), "tip")], False),
                          "one prefetch at a time")
        threading.Timer(0.3, end.set).start()
        self.assertGreater(train.wait_prefetch(self.p, ["T-1"]), 0.2)
        self.assertFalse(job.thread.is_alive())

    def test_t12102_a_train_does_not_wait_for_a_prefetch_of_a_lane_whose_tip_moved(self):  # T-12102
        job, end = train._Prefetch(["T-1"]), threading.Event()
        job.tips = {"T-1": "old-tip"}
        job.thread = threading.Thread(target=end.wait, args=(30,), daemon=True)
        train._PREFETCH[self.dir] = job
        self.addCleanup(train._PREFETCH.pop, self.dir, None)
        self.addCleanup(end.set)
        job.thread.start()
        self.assertEqual(train.wait_prefetch(self.p, ["T-1"], {"T-1": "new-tip"}), 0.0, "a moved tip's check is no use")
        self.assertTrue(job.thread.is_alive())
        threading.Timer(0.3, end.set).start()
        self.assertGreater(train.wait_prefetch(self.p, ["T-1"], {"T-1": "old-tip"}), 0.2, "the same tip is waited for")

    def test_t12102_precheck_writes_take_a_flock_sidecar_and_keep_the_criteria_given(self):  # T-12102
        locked = []
        real = train.c.lock_hold
        with mock.patch.object(train.c, "lock_hold", side_effect=lambda path, *a, **k: locked.append(path) or real(path)):
            train.precheck_store(self.p, "T-1", {"at": time.time(), "tip": "x"})
            train.precheck_drop(self.p, ["T-1"])
        self.assertEqual(locked, [os.path.join(self.dir, "precheck.json.lock")] * 2)
        with mock.patch.object(train, "precheck_store") as store, mock.patch.object(train, "_precheck_crit", return_value="live"), \
                mock.patch.object(train, "_clean_at_tip", return_value=True), mock.patch.object(train, "_lane_files", return_value=[]):
            train._precheck_keep(self.p, self.dir, "base", "tree", self.brief(), "tip", False, False, "", (), {}, crit="given")
        self.assertEqual(store.call_args.args[2]["crit"], "given", "the digest taken before the child started is the one kept")

    def test_t12102_a_prefetch_halts_on_a_strained_host_as_on_a_pause(self):  # T-12102
        job = train._Prefetch(["T-1"])
        self.mocks["paused_stop"].return_value = ""
        with mock.patch.object(train.c, "host_strain", return_value="load 80 over 8 cpus"):
            train.prefetch_run(self.p, self.dir, "base", [], False, job)  # no rows: it only arms the job's halt
            self.assertEqual(job.halt(), "load 80 over 8 cpus")
        with mock.patch.object(train.c, "host_strain", return_value=None):
            self.assertEqual(job.halt(), "")

    def test_a_check_cut_without_a_result_is_never_cached(self):  # a timeout, OOM kill or crash is no check result
        cut = subprocess.CompletedProcess([], 124, "", "timed out after 7200s")
        row = [(self.brief(), "tip")]

        def fan(argvs, cwd, jobs, timeout=7200, each=None, group=None):
            for i, _ in enumerate(argvs):
                each(i, cut)
            return [cut for _ in argvs]
        with mock.patch.object(train, "_fan", side_effect=fan), mock.patch.object(train, "precheck_store") as store, \
                mock.patch("sampo.lanes.land_holds", return_value=""):
            train.prefetch_run(self.p, self.dir, "base", row, False)
        store.assert_not_called()

    def test_a_check_with_a_result_is_cached_as_it_finishes(self):
        done = subprocess.CompletedProcess([], 0, train.MARK + json.dumps({"why": "", "seen": [], "info": {}}) + "\n", "")
        row = [(self.brief(), "tip")]

        def fan(argvs, cwd, jobs, timeout=7200, each=None, group=None):
            each(0, done)
            return [done]
        with mock.patch.object(train, "_fan", side_effect=fan), mock.patch.object(train, "_lane_files", return_value=[]), \
                mock.patch.object(train, "precheck_store") as store, mock.patch("sampo.lanes.land_holds", return_value=""), \
                mock.patch.object(train, "_clean_at_tip", return_value=True):
            train.prefetch_run(self.p, self.dir, "base", row, False)
        store.assert_called_once()

    def test_a_corrupt_lane_ref_in_the_next_batch_starts_no_prefetch_and_raises_nothing(self):
        brief = types.SimpleNamespace(id="T-1", meta={})
        with mock.patch.object(train.c, "find_brief", return_value=brief), \
                mock.patch.object(train, "_ref_ok", side_effect=c.PolicyError("corrupt ref")):
            self.assertIsNone(train._prefetch_next(self.p, self.dir, "base", ["T-1"], False))

    def test_a_failed_prefetch_leaves_nothing_cached_and_raises_nothing(self):
        # the next train finds no entry, so it runs its own checks as before
        with mock.patch.object(train, "_fan", side_effect=RuntimeError("boom")), mock.patch("sampo.lanes.land_holds", return_value=""):
            train.prefetch_run(self.p, self.dir, "base", [(self.brief(), "tip")], False)  # the thread's target: never raises
        self.assertIsNone(train.precheck_cached(self.p, "T-1"))


class PrecheckFiles(unittest.TestCase):  # T-3589: what a lane's check reads: its changes, linked tests, criteria files
    def test_changed_linked_and_criteria_files_are_listed_whole(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)

        def git(*a):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=d, check=True,
                                  capture_output=True, text=True).stdout.strip()

        def put(name):
            os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
            with open(os.path.join(d, name), "w") as f:
                f.write(name)
        git("init", "-q")
        for name in ("lib/a.py", "lib/b.py", "tests/test_a.py", "tests/test_b.py", "tools/check.sh", "unread.py"):
            put(name)
        git("add", "-A")
        git("commit", "-qm", "base")
        base = git("rev-parse", "HEAD")
        put("my notes.md")
        with open(os.path.join(d, "lib/a.py"), "a") as f:
            f.write("changed")
        git("add", "-A")
        git("commit", "-qm", "lane")
        b = types.SimpleNamespace(meta={"scope": []}, verify_cmds=lambda: [
            (1, "./tools/check.sh"), (2, "python3 -m unittest test_b")])
        links = {"tests": {"tests/test_a.py": ["lib/a.py"], "tests/test_b.py": ["lib/b.py"]}}
        with mock.patch("sampo.map.load", return_value=links):
            got = train._lane_files(types.SimpleNamespace(root=d), d, git("rev-parse", "HEAD"), base, b)
        self.assertEqual(got, ["lib/a.py", "lib/b.py", "my notes.md", "tests/test_a.py", "tests/test_b.py",
                               "tools/check.sh"])


class PrecheckReport(GateLog, test_lane_land.LandCase):  # T-3589: the train result and the report line count the reused checks and their seconds
    def test_the_report_line_counts_the_reused_checks_and_the_seconds_saved(self):
        self.assertEqual(train.precheck_line({"reused": 2, "saved_s": 41.3}),
                         "precheck: 2 lane checks reused, 41 s of check phase saved")
        self.assertEqual(train.precheck_line({"reused": 0, "saved_s": 0.0}), "")  # no reuse: no report line at all

    def test_the_land_ledger_records_the_reused_checks_of_each_train(self):
        ids = [self.lane(1, "a.txt", ac=f"echo 1 $(date +%s.%N) >> {self.checks}", when=test_lane_land.OLD),
               self.lane(2, "b.txt", ac=f"sleep 1; echo 2 $(date +%s.%N) >> {self.checks}", when=test_lane_land.OLD)]
        self.land_gated(*ids)
        p = c.find_project(self.repo)
        trains = [e.get("data") or {} for e in c.ledger_tail(p, 50, ["land_train"])]
        reused = [d["precheck"] for d in trains if (d.get("precheck") or {}).get("reused")]
        self.assertTrue(reused, f"no train reused a prefetched check: {trains}")
        self.assertGreaterEqual(reused[0]["saved_s"], 1.0, "the 1 s criterion did not run twice")


class ReadyClashHung(ExpressBase):  # T-10281: the ready path's clash read (_refused_clash in the land's sort) is bounded and guarded
    """A git merge-tree on the ready path that hangs (TimeoutExpired) or cannot run (OSError) skips that one lane with one
    line and the land goes on: the lane is held, not parked, so the next land reads it again; the other lanes train."""

    def setUp(self):
        super().setUp()
        self.p = c.find_project(self.repo)

    def land_with_failing_read(self, exc):
        """In process: two ready lanes; the clash read of the first one raises `exc`. Returns (hung lane, other lane, stderr)."""
        import io
        ids = self.made(2)
        hung, other = ids
        hung_tip = self.git("rev-parse", "HEAD", cwd=self.brief(hung).meta["lane"])
        real = train._refused_clash

        attempts = []

        def read(repo, a, b, *args, **kw):
            if b == hung_tip:
                attempts.append(kw.get("timeout"))
                if exc is None:
                    return [], train._CLASH_UNREAD
                raise exc
            return real(repo, a, b, *args, **kw)

        err = io.StringIO()
        with self.in_project(), mock.patch.object(train, "_refused_clash", side_effect=read), \
                contextlib.redirect_stderr(err):
            train.land(self.p, self.repo, 2)  # must return: an escaping exception stops the whole land
        self.assertEqual(attempts, [60])
        return hung, other, err.getvalue()

    def test_a_merge_git_cannot_make_costs_its_lane_one_train_a_land_and_the_next_land_tries_again(self):
        import io
        lost, other = self.made(2)
        tip = self.git("rev-parse", "HEAD", cwd=self.brief(lost).meta["lane"])
        real, tries = train._lane_git, []

        def full(path, *args):
            if "merge" in args and args[-1] == tip:
                tries.append(path)
                if len(tries) < 9:  # then it works: a land that never let go of the lane ends here too, and fails below
                    return subprocess.CompletedProcess(["git", *args], 128, "", "fatal: unable to write new index file: No space left on device\n")
            return real(path, *args)

        err = io.StringIO()
        with self.in_project(), mock.patch.object(train, "_lane_git", side_effect=full), contextlib.redirect_stderr(err):
            train.land(self.p, self.repo, 2)
        said = err.getvalue()
        self.assertTrue(tries, said)
        self.assertEqual(len([ln for ln in said.splitlines() if re.match(rf"sampo lane land: train \d+: .*{lost}\b", ln)]), 1, said)
        self.assertIn(f"parked {lost}: git could not merge it (exit 128: fatal: unable to write new index file: No space left on device)", said)
        self.assertNotIn("the lease ended", said)
        self.assertEqual((self.brief(other).status, self.brief(lost).status == "done"), ("done", False), said)
        again = io.StringIO()
        with self.in_project(), contextlib.redirect_stderr(again):
            train.land(self.p, self.repo, 2)
        self.assertEqual(self.brief(lost).status, "done", again.getvalue())

    def test_ready_clash_hung_unreadable_commit_keeps_the_other_lane_moving(self):
        result = subprocess.CompletedProcess([], 128)
        with mock.patch.object(train.subprocess, "run", return_value=result):
            files, why = train._refused_clash(self.repo, "HEAD", "missing")
            self.assertEqual((files, why.startswith(train._CLASH_UNREAD)), ([], True), why)  # git's own words may follow
        hung, other, err = self.land_with_failing_read(None)
        self.assertEqual(self.brief(other).status, "done", err)
        self.assertNotEqual(self.brief(hung).status, "done", err)
        lines = [ln for ln in err.splitlines() if ln.startswith(f"sampo lane land: {hung}:")]  # the last line counts it again
        self.assertEqual(len(lines), 1, err)
        self.assertIn(train._CLASH_UNREAD, lines[0])

    def test_ready_clash_hung_timeout_skips_that_lane_with_one_line_and_the_land_goes_on(self):
        hung, other, err = self.land_with_failing_read(subprocess.TimeoutExpired(["git", "merge-tree"], 60))
        self.assertEqual(self.brief(other).status, "done", err)
        self.assertNotEqual(self.brief(hung).status, "done", err)
        lines = [ln for ln in err.splitlines() if ln.startswith(f"sampo lane land: {hung}:")]
        self.assertEqual(len(lines), 1, err)
        self.assertTrue(all("clash read" in ln for ln in lines), err)

    def test_ready_clash_unrunnable_git_skips_that_lane_with_one_line_and_the_land_goes_on(self):
        hung, other, err = self.land_with_failing_read(OSError("git: not found"))
        self.assertEqual(self.brief(other).status, "done", err)
        self.assertNotEqual(self.brief(hung).status, "done", err)
        lines = [ln for ln in err.splitlines() if ln.startswith(f"sampo lane land: {hung}:")]
        self.assertTrue(lines, err)
        self.assertTrue(all("clash read" in ln for ln in lines), err)


class MergeCommitAffected(AffectedBase):  # T-4355
    """A lane whose work is merge commits: its changed files are its diff against its base, both parents' changes
    included. A check that selects nothing on a non-empty diff must not read as a green lane check."""

    def test_a_lane_of_merge_commits_selects_the_files_its_merges_brought_in(self):
        self.fm("task", "new", "Lane work", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        path = json.loads(self.fm("lane", "new", "T-0001", "--json").stdout)["path"]
        self.fm("focus", "T-0001", cwd=path)  # the task the lane's check answers for is the active one
        git = lambda *a: subprocess.run(["git", "-C", path, *a], capture_output=True, text=True, check=True).stdout
        git("checkout", "-q", "-b", "side")
        with open(os.path.join(path, "side.py"), "w") as f:
            f.write("x = 1\n")
        git("add", "side.py")
        git("commit", "-qm", "side change")
        git("checkout", "-q", "foreman/T-0001")
        with open(os.path.join(path, "lane.py"), "w") as f:
            f.write("y = 2\n")
        git("add", "lane.py")
        git("commit", "-qm", "lane change")
        git("merge", "-q", "--no-ff", "--no-edit", "side")  # the lane's HEAD is now a merge commit
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--no-edit", "foreman/T-0001"], capture_output=True,
                       check=True)  # trunk holds the lane's HEAD: its merge is the newest one, and its second parent a branch
        with open(os.path.join(path, "later.py"), "w") as f:
            f.write("z = 3\n")  # uncommitted: the one change since the trunk took the lane in
        r = self.fm("check", "--affected", "--json", cwd=path, check=False)
        changed = json.loads(r.stdout)["changed"]
        self.assertEqual(sorted(changed), ["lane.py", "later.py", "side.py"], "the merge's own files were not counted")

    def test_a_docs_only_mirror_change_selects_no_test_and_is_not_missed(self):  # T-3566 with T-4355
        self.fm("task", "new", "Mirror docs", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        path = json.loads(self.fm("lane", "new", "T-0001", "--json").stdout)["path"]
        self.fm("focus", "T-0001", cwd=path)
        os.makedirs(os.path.join(path, ".sampo"), exist_ok=True)
        with open(os.path.join(path, ".sampo", "notes.md"), "w") as f:
            f.write("a note\n")  # the sync mirror's .md: no code, so no test is selected, and that is no miss
        subprocess.run(["git", "-C", path, "add", "-f", ".sampo/notes.md"], capture_output=True, check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", "note"], capture_output=True, check=True,
                       env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        r = self.fm("check", "--affected", "--json", cwd=path, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["exit"], 0)

    def test_a_code_change_with_no_linked_test_exits_one_not_green(self):  # T-4355: changed files, zero selected runs
        self.fm("task", "new", "Unlinked code", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")
        path = json.loads(self.fm("lane", "new", "T-0001", "--json").stdout)["path"]
        self.fm("focus", "T-0001", cwd=path)
        for rule in ("test_doctor.py", "test_rename_aliases.py"):  # the rule tests select for any change: drop them here
            os.remove(os.path.join(path, "plugin", "tests", rule))
        with open(os.path.join(path, "unlinked_module.py"), "w") as f:
            f.write("v = 4\n")  # a code file no test names: the diff is non-empty and selects nothing
        r = self.fm("check", "--affected", "--json", cwd=path, check=False)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("unlinked_module.py", json.loads(r.stdout)["changed"])
        self.assertEqual(json.loads(r.stdout)["exit"], 1)


class AcceptRestart(test_lane_land.LandCase):
    """T-4303: a lane queued first by `sampo lane accept` ('queued first in the running land') stays queued when the land
    restarts on new code after its first train: the restarted land trains it first, and nothing drops it from the queue."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)  # the close runs `sampo` from the cwd: the test's repo, not this checkout
        self.p = c.find_project(self.repo)

    def stamps(self, *seq):  # the code stamp as _land reads it: one per call, the last one repeated
        n = []
        return mock.patch("sampo.train._code_stamp", side_effect=lambda: seq[min(len(n.append(0) or n) - 1, len(seq) - 1)])

    def three_ready(self):
        ids = [self.lane(n, f"{n}.txt", when=test_lane_land.OLD) for n in (1, 2, 3)]
        self.audited(*ids)
        for n, tid in zip((1, 2, 3), ids):
            self.returned(tid, f"Lane {n}")
        return ids

    def test_a_lane_queued_first_that_is_not_yet_ready_is_kept_through_the_restart(self):  # restart
        # the accept queued it before its lane was ready (its review still running): the land's first read takes the
        # queue and the restart carries the ready lanes only, so the queued lane must be kept for the land that follows
        a, b, third = self.three_ready()
        d = self.lane(4, "4.txt", reviewed=False)  # not accepted at its commit: not awaiting a merge yet
        train.first_ids(self.p, [d, "T-9999", d])
        with self.stamps("old", "new"):
            got = train.land(self.p, self.repo, 1)
        self.assertTrue(got["restart"], got)
        self.assertIn(a, [x.id for x in c.load_briefs(self.p) if x.status == "done"])
        self.assertEqual(train.first_ids(self.p, peek=True), [d, b, third])
        self.audited(d)
        self.returned(d, "Lane 4")
        order, real = [], train.train

        def record(*args, **kw):
            order.append(list(args[2]))
            return real(*args, **kw)
        with self.stamps("old"), mock.patch("sampo.train.train", side_effect=record):
            train.land(self.p, self.repo, 1)
        self.assertEqual(order[0], [d], f"the restarted land trains the queued lane first: {order}")
        self.assertEqual(self.brief(d).status, "done")
        self.assertEqual(train.first_ids(self.p, peek=True), [])


class SecretGate(TrainCase):  # T-12190: the land gate refuses a secret on a line the lane adds; nothing else
    """A fake gitleaks on PATH stands in for the real one (not installed here). Verify: -k secret_gate."""
    def gitleaks(self, *hits):
        from test_secscan_engines import fake_engine, sarif
        bindir = os.path.join(self.tmp, "gl-bin")
        os.makedirs(bindir, exist_ok=True)
        fake_engine(bindir, "gitleaks", sarif(*hits, name="gitleaks"), os.path.join(self.tmp, "gitleaks.log"), version="8.21.2")
        patch = mock.patch.dict(os.environ, {"PATH": bindir + os.pathsep + os.environ.get("PATH", "")})
        patch.start()
        self.addCleanup(patch.stop)

    def test_optional_engine_absent_scans_both_tips_without_extra_checkouts(self):
        from sampo import secscan
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        good = self.lane(1, "clean.txt", "no sensitive data\n")
        planted = "generated" + "ForThisTestOnly"
        bad = self.lane(2, "app.ini", "enabled=true\npassword=" + planted + "\n")
        tip1, tip2 = (self.git("rev-parse", f"foreman/lane{i}") for i in (1, 2))
        with mock.patch.object(secscan.find, "_tool_env", return_value={"PATH": ""}), \
                mock.patch.object(train, "verify_scratch", side_effect=AssertionError("no checkout needed")), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(train._probe(p, self.repo, base, c.find_brief(p, good), tip1, [], tests=False), "")
            why = train._probe(p, self.repo, base, c.find_brief(p, bad), tip2, [], tests=False)
        self.assertIn("secret (", why)
        self.assertIn("app.ini:2", why)
        self.assertEqual(err.getvalue().count("gitleaks"), 1)
        events = [e["data"] for e in c.ledger_tail(p, kinds=("secret_scan",))]
        self.assertEqual([(x["engine"], x["ran"], x["hits"]) for x in events], [("sampo", True, 0), ("sampo", True, 1)])
        self.assertNotIn(planted, str(events) + why + err.getvalue())

    def test_required_engine_or_unknown_diff_cannot_be_called_clean(self):
        from sampo import secscan
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        tid = self.lane(1, "clean.txt")
        tip = self.git("rev-parse", "foreman/lane1")
        b = c.find_brief(p, tid)
        with mock.patch.object(secscan.find, "_tool_env", return_value={"PATH": ""}):
            with mock.patch.object(secscan, "_git", return_value=None):
                self.assertIn("did not run", train._secret_refusal(p, self.repo, b, base, tip))
            c.update_meta(p, require_gitleaks=True)
            self.assertIn("gitleaks", train._secret_refusal(p, self.repo, b, base, tip))
        self.assertFalse(any(e["data"]["ran"] for e in c.ledger_tail(p, kinds=("secret_scan",))))

    def test_broken_installed_engine_still_refuses(self):
        from sampo import secscan
        self.gitleaks()
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        b = c.find_brief(p, self.lane(1, "clean.txt"))
        with mock.patch.object(secscan, "run_engine", return_value={"available": True, "ok": False, "notes": []}):
            why = train._secret_refusal(p, self.repo, b, base, self.git("rev-parse", "foreman/lane1"))
        self.assertIn("did not run", why)

    def test_planted_secret_refused(self):
        self.gitleaks(("a.txt", 1))
        a = self.lane(1, "a.txt", text="key = AKIA0000000000000000\n")
        r = self.train(a, check=False)
        out = r.stdout + r.stderr
        self.assertIn(f"{a}: secret (", out, out)
        self.assertIn("a.txt:1", out, "the refusal names the file and line")
        self.assertNotIn("AKIA", out, "never the matched text")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "a.txt")), "nothing landed")

    def test_secret_gate_report_only(self):
        self.gitleaks(("notes.txt", 9))  # a finding on a line the lane does not add
        a = self.lane(1, "a.txt")
        self.train(a)
        self.assertTrue(self.meta(a)["lane_stop"].startswith("merged "))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "a.txt")))

    def test_noprefix_config_cannot_hide_a_planted_secret_from_gitleaks(self):  # T-12190 review: user git config
        self.gitleaks(("a.txt", 1))  # the fake engine reports line 1 of a.txt, which the lane adds
        self.git("config", "diff.noprefix", "true")
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        b = c.find_brief(p, self.lane(1, "a.txt", text="key = AKIA0000000000000000\n"))
        why = train._secret_refusal(p, self.repo, b, base, self.git("rev-parse", "foreman/lane1"))
        self.assertIn("secret (", why)
        self.assertIn("a.txt:1", why)

    def test_every_landing_path_holds_a_lane_with_a_secret(self):  # T-12190 review: the train's hold pass (live or gated)
        # and the quick land's holds (fastmerge._holds: the default land, lane merge --now) each refuse the planted secret
        from sampo import fastmerge, secscan
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        planted = "generated" + "ForThisTestOnly"
        tid = self.lane(1, "app.ini", "enabled=true\npassword=" + planted + "\n")
        b, tip = c.find_brief(p, tid), self.git("rev-parse", "foreman/lane1")
        with mock.patch.object(secscan.find, "_tool_env", return_value={"PATH": ""}), \
                contextlib.redirect_stderr(io.StringIO()):
            train_hold = train._held(p, b, self.repo, tip, base=base)
            quick_hold = fastmerge._holds(p, self.repo, [(b, tip)], base=base)[0]
        for hold in (train_hold, quick_hold):
            self.assertEqual(hold.kind, "private", str(hold))
            self.assertIn("app.ini:2", hold)
            self.assertNotIn(planted, str(hold))

    def test_a_clean_tip_is_scanned_once_per_trunk_and_base(self):  # preflight and the land read the same lane
        from sampo import secscan
        p, base = c.find_project(self.repo), self.git("rev-parse", "HEAD")
        b = c.find_brief(p, self.lane(1, "clean.txt", "no sensitive data\n"))
        tip = self.git("rev-parse", "foreman/lane1")
        with mock.patch.object(secscan.find, "_tool_env", return_value={"PATH": ""}), \
                mock.patch.object(secscan, "builtin_secret_scan", wraps=secscan.builtin_secret_scan) as scan, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(train._secret_refusal(p, self.repo, b, base, tip, record=False), "")
            self.assertEqual(train._secret_refusal(p, self.repo, b, base, tip), "")
        self.assertEqual(scan.call_count, 1)


class FollowUpOnce(ForemanTestCase):  # T-12609 review: a refusal repeated on each pass writes its follow-up line once
    def setUp(self):
        super().setUp()
        from test_close_step_times import CloseStepTimes
        CloseStepTimes.fixture(self)
        self.tid = CloseStepTimes.task(self)

    def write(self, rel, text):  # the file write the close-step fixture uses, over this test's repo
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def follow_ups(self):
        return [ln for ln in c.find_brief(self.p, self.tid).section("Log").splitlines() if "follow-up:" in ln]

    def test_passes_with_the_same_refusal_write_one_follow_up_line(self):
        train._merged_follow_up(self.p, self.tid, "no audit recorded")
        once = self.follow_ups()
        train._merged_follow_up(self.p, self.tid, "no audit recorded (waiting on the brief: refused and unchanged since 12:00)")
        train._merged_follow_up(self.p, self.tid, "no audit recorded (unchanged since the land that refused it: no retry)")
        self.assertEqual(len(once), 1, once)
        self.assertEqual(self.follow_ups(), once)

    def test_a_verifying_or_train_wait_answer_is_no_refusal(self):
        self.assertFalse(train._real_refusal("verifying: its lane is kept"))
        self.assertFalse(train._real_refusal(train.COMMIT_WAIT + ": the close's commit waits for it"))
        self.assertTrue(train._real_refusal("no audit recorded"))




class KnownRedUnknown(unittest.TestCase):  # T-12609 review: _known_red's None ("cannot tell") is no set of reds
    def test_a_refused_close_with_unknown_trunk_reds_waits_for_nothing(self):
        with mock.patch.object(train, "_failed_named", return_value={"test_x"}), \
                mock.patch.object(train, "_lane_own", return_value=set()), \
                mock.patch.object(train.c, "is_own_test", return_value=False), \
                mock.patch.object(train, "_known_red", return_value=None):
            self.assertEqual(train._red_retry(object(), "/trunk", "T-0001", "FAILED test_x"), set())


class AddedLines(unittest.TestCase):  # T-12190 review: the diff the gitleaks route keys on lists every added line or refuses
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="addedlines-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = os.path.join(self.tmp, "r")
        os.makedirs(self.root)
        self.git("init", "-q", "-b", "main")
        self.base = self.commit({"keep.txt": "kept\n"})

    def git(self, *args):
        r = subprocess.run(["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@localhost", *args],
                           capture_output=True, text=True, check=True)
        return r.stdout.strip()

    def commit(self, files):
        for name, text in files.items():
            path = os.path.join(self.root, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "change")
        return self.git("rev-parse", "HEAD")

    def added(self, tip):
        from sampo import secscan
        return secscan.added_lines(self.root, self.base, tip)

    def test_noprefix_config_still_lists_the_added_lines(self):
        self.git("config", "diff.noprefix", "true")
        tip = self.commit({"app.env": "A=1\nKEY=2\n"})
        self.assertEqual(self.added(tip), {"app.env": {1, 2}})

    def test_a_file_marked_binary_by_attribute_still_lists_its_lines(self):
        self.commit({".gitattributes": "*.dat -diff\n"})
        self.base = self.git("rev-parse", "HEAD")
        tip = self.commit({"x.dat": "a\nKEY=2\n"})
        self.assertEqual(self.added(tip), {"x.dat": {1, 2}})

    def test_a_file_name_with_a_space_keeps_its_name(self):
        tip = self.commit({"my file.env": "K=1\n"})
        self.assertEqual(self.added(tip), {"my file.env": {1}})

    def test_a_line_break_character_inside_an_added_line_does_not_move_the_count(self):
        # str.splitlines() cuts at \x0c, so a piece that starts with "-" was read as a removal and the next file's
        # lines were misread; split on newline only
        tip = self.commit({"f.txt": "a\x0c-b\nc\n", "g.txt": "SECRET=1\n"})
        self.assertEqual(self.added(tip), {"f.txt": {1, 2}, "g.txt": {1}})

    def test_a_header_that_cannot_be_read_is_none_not_an_empty_list(self):
        from sampo import secscan
        tip = self.commit({"f.txt": "a\n"})
        with mock.patch.object(secscan, "_diff_path", return_value=None):
            self.assertIsNone(self.added(tip))


class CriterionBrokenCheck(unittest.TestCase):
    def test_missing_module_check_is_named_broken(self):  # T-6671
        from sampo import train as strain
        env = dict(os.environ)
        broken = strain._criterion_status("echo \"ModuleNotFoundError: No module named 'zzmissing'\"; exit 1", ".", env)
        self.assertTrue(broken.startswith("its check is broken (it never ran a test): exit 1"), broken)
        red = strain._criterion_status("echo 'FAILED (failures=1)'; exit 1", ".", env)
        self.assertTrue(red.startswith("exit 1"), red)

class AnnounceOnlyChanges(ForemanTestCase):  # T-10411: a land pass prints a hold or hand-close line only when it changed
    def setUp(self):
        super().setUp()
        from test_close_step_times import CloseStepTimes
        CloseStepTimes.fixture(self)

    def write(self, rel, text):  # the file write the close-step fixture uses, over this test's repo
        with open(os.path.join(self.repo, rel), "w") as f:
            f.write(text)

    def land_pass(self, why):
        """One land pass's hand-close line for T-0001 (close_landed), its stderr only."""
        err = io.StringIO()
        with mock.patch.object(train, "_close", return_value=(why, "")), contextlib.redirect_stderr(err):
            train.close_landed(self.p, self.repo, ["T-0001"])
        return err.getvalue()

    def test_two_identical_passes_print_the_hand_close_line_once(self):
        first = self.land_pass("no audit recorded")
        second = self.land_pass("no audit recorded")
        self.assertEqual(first.count("left for a hand close T-0001:"), 1, first)
        self.assertEqual(second.count("left for a hand close T-0001:"), 0, second)

    def test_a_changed_reason_prints_again(self):
        self.land_pass("no audit recorded")
        again = self.land_pass("audits predate the lane tip")
        self.assertEqual(again.count("left for a hand close T-0001:"), 1, again)

    def test_a_changed_tip_or_brief_prints_again_and_a_count_that_moves_does_not(self):
        self.assertTrue(train._announce(self.p, "T-0001", "held: check running (12 min)", tip="a", mtime=1.0))
        self.assertFalse(train._announce(self.p, "T-0001", "held: check running (13 min)", tip="a", mtime=1.0))
        self.assertTrue(train._announce(self.p, "T-0001", "held: check running (13 min)", tip="b", mtime=1.0))
        self.assertTrue(train._announce(self.p, "T-0001", "held: check running (13 min)", tip="b", mtime=2.0))

    def test_the_key_that_triggers_a_prune_is_itself_kept(self):
        # T-10411: a key added on the same call that prunes the log must land in the rewritten file, not only in this
        # process's cache, or a fresh reader (another process, or this one after the cache is dropped) says it again
        reasons = ["alpha", "bravo", "charlie", "delta", "echo"]  # distinct words: _family only blanks digits, ids and shas
        with mock.patch.object(train, "ANNOUNCE_KEEP", 2):
            for r in reasons:  # the last call's key count (4) meets 2 * ANNOUNCE_KEEP: it is the one that prunes
                self.assertTrue(train._announce(self.p, "T-0001", r, tip="t", mtime=1.0))
            train._announced.clear()  # a fresh process: nothing cached, the file is the only truth
            self.assertFalse(train._announce(self.p, "T-0001", reasons[-1], tip="t", mtime=1.0),
                              "the key that just triggered the prune was not written to the log")

    def test_a_median_pass_prints_under_2_kb(self):
        held = {f"T-{i:04d}": f"held: no passing affected check at {i:07x} (run {i} of 40, cut off at {i * 3} s)"
                for i in range(1, 41)}
        cut = {f"T-{i:04d}": "no close fields on its brief (none came from a builder's report)" for i in range(41, 61)}
        out = []
        for _ in range(2):  # two identical passes: the second prints only the still-held summary
            n = sum(1 for t, w in held.items() if train._announce(self.p, t, w, tip="t", mtime=1.0))
            n += sum(1 for t, w in cut.items() if train._announce(self.p, t, w, tip="t", mtime=1.0))
            out.append((n, train._still_held_line(held, cut)))
        self.assertEqual(out[0][0], 60)
        self.assertEqual(out[1][0], 0)
        self.assertLess(len(out[1][1].encode()), 2048)
        self.assertIn("still held: 40", out[1][1])
        self.assertIn("left for a hand close", out[1][1])

    def test_land_list_reads_the_last_pass_backlog(self):  # T-10411 step 3: `sampo lane land --list` prints the full lists
        held = {"T-0001": "held: no passing affected check at abc (run 1 of 40)"}
        hand = {"T-0002": "audits predate the lane tip"}
        c.write_atomic(os.path.join(self.p.dir, train.BACKLOG_FILE),
                       json.dumps({"at": 1767225600, "held": held, "hand": hand}), durable=False)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            train._land_backlog(self.p, types.SimpleNamespace(json=False))
        text = buf.getvalue()
        self.assertIn("1 held, 1 left for a hand close", text)
        self.assertIn("  held T-0001: held: no passing affected check", text)
        self.assertIn("  hand close T-0002: audits predate the lane tip", text)

    def test_land_list_leaves_out_what_was_closed_since_that_pass(self):  # T-15413
        c.write_atomic(os.path.join(self.p.dir, train.BACKLOG_FILE), json.dumps(
            {"at": 1767225600, "held": {"T-0001": "held: a", "T-0002": "held: b"}, "hand": {"T-0003": "c"}}), durable=False)
        rows = [types.SimpleNamespace(id=t, status=s) for t, s in (("T-0001", "active"), ("T-0002", "done"), ("T-0003", "dropped"))]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), mock.patch.object(c, "load_briefs", return_value=rows):
            train._land_backlog(self.p, types.SimpleNamespace(json=False))
        self.assertIn("1 held, 0 left for a hand close\n  held T-0001: held: a", buf.getvalue())
        self.assertNotIn("T-0002", buf.getvalue())

    def test_land_list_on_a_non_dict_backlog_file_reads_as_empty(self):
        # a backlog file that is valid JSON but not an object (truncated write, a stray list) must not crash --list
        c.write_atomic(os.path.join(self.p.dir, train.BACKLOG_FILE), "[]", durable=False)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            train._land_backlog(self.p, types.SimpleNamespace(json=False))
        self.assertIn("none held, none left for a hand close", buf.getvalue())




class HandCloseChangelog(unittest.TestCase):  # T-11405: a merged lane with no CHANGELOG line gets one drafted by the land
    """The land's close drafts the missing CHANGELOG line from the merged diff, in its first close and in the commit a
    waiting close makes later (the commit-pending branch), so a lane is never closed with no line. Verify: -k hand_close."""

    class Brief:
        def __init__(self, log="", close=""):
            self.id, self.meta, self._sections = "T-1", {"base": "abc"}, {"Log": log, "Close fields": close}

        def section(self, name):
            return self._sections.get(name, "")

    def draft(self, f, path="/lane", log="", close="", line="Draft the CHANGELOG line from the merged diff.", refused=False):
        calls = []

        class FakeDrafter:
            def __init__(self, *a):
                calls.append(a)

            def __call__(self, kind):
                return line if kind == "changelog" else ""

        with mock.patch.object(train, "_Drafter", FakeDrafter):
            out, why = train._with_drafted_changelog(None, self.Brief(log, close), path, f)
        self.assertEqual(bool(why), refused, why)
        return out, calls

    def test_hand_close_a_lane_with_no_changelog_line_gets_the_drafted_one(self):
        out, calls = self.draft({"title": "t"})
        self.assertEqual(out["changelog"], "Draft the CHANGELOG line from the merged diff (T-1).", "the close-line rule adds the id")
        self.assertEqual(len(calls), 1, "the writer is asked once")

    def test_hand_close_a_line_already_there_is_kept_and_the_writer_is_not_asked(self):
        out, calls = self.draft({"changelog": "Keep this line."})
        self.assertEqual(out["changelog"], "Keep this line.")
        self.assertEqual(calls, [], "no writer call for a line the close already has")

    def test_hand_close_no_lane_path_means_nothing_is_drafted(self):
        out, calls = self.draft({}, path="")
        self.assertNotIn("changelog", out)
        self.assertEqual(calls, [])

    def test_hand_close_a_draft_the_close_line_rule_refuses_is_not_committed(self):
        out, _ = self.draft({"title": "t"}, line="Fix it, see https://example.com/change for the detail.", refused=True)
        self.assertNotIn("changelog", out)

    def test_hand_close_an_empty_draft_leaves_the_fields_as_they_were(self):
        out, _ = self.draft({"title": "t"}, line="")
        self.assertNotIn("changelog", out)


class CloseFieldsDerived(test_land_merged.MergedHelpers):  # T-12816: a merged lane's CHANGELOG line comes from its title, first
    """A merged lane whose builder never reported (no close fields, no trailers) closes with the line its title gives,
    with no model; a title with no usable sentence leaves the task for a hand close that names CHANGELOG as the one
    field missing. Verify: -k CloseFieldsDerived."""

    def retry_doc_close(self, lesson, *, land_answer=None):
        """Exercise the actual finish CLI inside a no-model retry or the land that may draft."""
        from sampo import concerns, moonscale
        tid = self.lane(1, "docs/options.md", when=OLD, tier="M", bare=True)
        p = c.find_project(self.repo)
        b = self.brief(tid)
        title = "Document the exporter options"
        b.preamble = re.sub(r"(?m)^# .*$", "# " + title, b.preamble, count=1)
        b.meta.update(scope=["docs/options.md"], ptier="normal")
        if lesson:
            b.set_section("Lessons", lesson)
        for lens in ("intent", "edge"):
            b.add_audit(lens, "read the lane diff", "no findings", tree=c.worktree_id(b.meta["lane"]))
        c.save_brief(p, b)
        self.assertFalse(b.section(slanes.CLOSE_FIELDS).strip())
        self.hand_merge(1)
        finish_args = []
        real = train._sampo

        def call(argv, *args, **kw):
            if "--defer-changelog" not in argv:
                return real(argv, *args, **kw)
            finish_args.append(list(argv))
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = cli.main(argv)
            return rc, out.getvalue(), err.getvalue()

        with (self.in_project(), mock.patch.object(train, "_sampo", side_effect=call),
              mock.patch.object(concerns, "_judge", return_value=None),
              mock.patch.object(moonscale, "_ask", return_value=(land_answer or "", "haiku")) as ask):
            why, _ = train._close(p, self.repo, tid, draft=land_answer is not None)
        if land_answer is None:
            ask.assert_not_called()
        else:
            self.assertEqual(ask.call_count, 1, "one writer request across the land and its finish calls")
            self.assertIn("docs/options.md", ask.call_args.args[2])
        self.assertTrue(finish_args, why)
        flags = finish_args[0]
        self.assertEqual({flags[n + 1].split(":")[0] for n, word in enumerate(flags) if word == "--lens"},
                         {"intent", "edge"})
        return tid, title, why

    def test_hand_close_empty_reply_is_not_requested_again_by_the_land(self):
        tid, _, why = self.retry_doc_close("", land_answer="")
        self.assertFalse(why)
        self.assertTrue(self.done(tid))
        self.assertIn("none: not given by the lane's builder", self.brief(tid).section("Lessons"))

    def test_hand_close_preserves_a_specific_none_reason_from_the_writer(self):
        answer = "none: options.md documents existing exporter flags without a new convention."
        tid, _, why = self.retry_doc_close("", land_answer=answer)
        self.assertFalse(why)
        self.assertTrue(self.done(tid))
        self.assertIn(answer, self.brief(tid).section("Lessons"))

    def test_retry_a_missing_lesson_refuses_without_consulting_the_nested_writer(self):
        tid, _, why = self.retry_doc_close("")
        self.assertIn("lesson missing", why)
        self.assertFalse(self.done(tid))
        self.assertTrue(self.folder(1))

    def test_retry_audits_title_and_touched_docs_need_no_writer_or_builder_report(self):
        tid, title, why = self.retry_doc_close("Document exporter options before adding another command.")
        self.assertFalse(why)
        self.assertTrue(self.done(tid))
        self.assertIn(f"{title} ({tid}).", self.log())
        self.assertIn("docs/options.md", self.brief(tid).section("Docs impact"))

    def test_a_merged_bare_lane_closes_with_a_changelog_line_from_its_title(self):
        ids = self.lanes_ready(1, bare=(1,))
        self.hand_merge(1)
        r = self.sweep()
        self.assertTrue(self.done(ids[0]), r.stdout + r.stderr)
        self.assertIn(f"Lane 1 ({ids[0]}).", self.log(), "the title is the line")

    def test_the_title_line_comes_before_the_writer_is_asked(self):
        ids = self.lanes_ready(1, bare=(1,))
        self.hand_merge(1)
        asked = []

        class Writer:
            def __init__(self, *a):
                asked.append(a)

            def __call__(self, kind):
                return "Written by the model instead."
        with mock.patch.object(train, "_Drafter", Writer):
            got, err = self.sweep_here()
        self.assertTrue(self.done(ids[0]), err)
        self.assertEqual(asked, [], "the writer is asked only when the title derives nothing")
        self.assertIn(f"Lane 1 ({ids[0]}).", self.log())

    def test_a_title_with_no_usable_sentence_leaves_the_close_for_a_hand_close_naming_changelog(self):
        ids = self.lanes_ready(1, bare=(1,))
        self.untitle(ids[0])
        self.hand_merge(1)
        r = self.sweep(check=False)
        self.assertFalse(self.done(ids[0]), r.stdout + r.stderr)
        self.assertTrue(self.folder(1), "its lane stays for the hand close")
        self.assertRegex(r.stdout, rf"(?m)^  left {ids[0]}: CHANGELOG is the one field missing: ", r.stdout + r.stderr)

    def test_hand_close_invalid_draft_names_the_rule_and_keeps_the_lane(self):
        tid, = self.lanes_ready(1, bare=(1,))
        self.untitle(tid)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        with self.in_project(), mock.patch.object(train, "_Drafter") as writer, mock.patch.object(train, "_sampo") as finish:
            writer.return_value.return_value = "Use https://example.invalid/unpublished to review this change."
            why, last = train._close(p, self.repo, tid)
            self.assertIn("URL or a link", why)
            self.assertNotIn("unpublished", why)
            self.assertFalse(last)
            self.assertEqual(writer.return_value.call_count, 1)
            finish.assert_not_called()
        self.assertTrue(self.folder(1))
        self.assertFalse(self.done(tid))
        event = c.ledger_events(p, ["gate_refused"])[-1]
        self.assertEqual(event["data"]["gate"], "close:changelog")
        self.assertNotIn("unpublished", str(event))

    def test_hand_close_pending_commit_limits_rejected_drafts_until_a_field_changes(self):
        tid, = self.lanes_ready(1, bare=(1,))
        self.untitle(tid)
        self.hand_merge(1)
        p = c.find_project(self.repo)
        b = self.brief(tid)
        b.meta["status"] = "done"
        b.append_mark(train.PENDING_COMMIT)
        c.save_brief(p, b)
        with self.in_project(), mock.patch.object(train, "_Drafter") as writer, \
                mock.patch.object(train, "_commit_close", return_value=("commit waits", "")) as commit:
            writer.return_value.return_value = "The other change went in first (T-9999)."
            for _ in range(train.AUDIT_PREP_AT):
                why, _ = train._close(p, self.repo, tid)
                self.assertIn("names another task", why)
            self.assertIn("waiting on the brief", train._close(p, self.repo, tid)[0])
            self.assertEqual(writer.return_value.call_count, train.AUDIT_PREP_AT)
            commit.assert_not_called()
            b = self.brief(tid)
            self.assertTrue(train._commit_pending(b))
            b.set_section("Close fields", "CHANGELOG: Use the reviewed change.")
            c.save_brief(p, b)
            self.assertEqual(train._close(p, self.repo, tid)[0], "commit waits")
            commit.assert_called_once()
            self.assertEqual(writer.return_value.call_count, train.AUDIT_PREP_AT)

    def test_the_derived_line_is_one_sentence_ending_with_its_task_id_and_at_most_200_characters(self):
        def line(title, tid="T-0001"):
            return train._title_changelog(types.SimpleNamespace(id=tid, title=title))
        self.assertEqual(line("Fix the close. Then the rest of it"), "Fix the close (T-0001).")
        self.assertEqual(line("Fix\nthe   close"), "Fix the close (T-0001).", "one line, spaces squeezed")
        long = line("word " * 80)
        self.assertTrue(long.endswith(" (T-0001)."), long)
        self.assertLessEqual(len(long), train.TITLE_CHANGELOG_CAP)
        for bad in ("", "...", "42", "untitled", "See https://example.com/x for it", "(T-0002)", "Fix (T-0002)"):
            self.assertEqual(line(bad), "", f"{bad!r} derives no line")
        # T-13114: another task's id in brackets left the line to a hand close; the line claims nothing for that task
        self.assertEqual(line("Fix the close (T-0002) of a merged lane"), "Fix the close of a merged lane (T-0001).")
        self.assertEqual(line("Read [the guide](docs/x.md) first (T-0002)"), "Read the guide first (T-0001).")


class LiveGateScans(unittest.TestCase):
    """T-9056: the repo-shape guard modules the live gate runs are derived from the tree, never hand-listed: killguard,
    context_tax, left_out and docs. Before, killguard and context_tax ran in no gate of a land at all."""

    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # plugin/

    def test_live_scans_include_every_guard_module_the_tree_has(self):
        guards = {f[:-3] for f in os.listdir(os.path.join(self.ROOT, "tests")) if re.fullmatch(r"test_(?:\w+_)?(killguard|context_tax|left_out|docs)\.py", f)}
        self.assertTrue({"test_killguard", "test_context_tax", "test_left_out", "test_docs"} <= guards, "the four named guards")
        self.assertTrue(guards <= set(train.live_scan_modules(self.ROOT)), "every guard module the tree has is a live scan")

    def test_live_scans_take_a_new_guard_module_without_a_list_edit(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "tests"))
            for n in ("test_context_tax.py", "test_new_guard_killguard.py", "test_helper.py"):
                open(os.path.join(d, "tests", n), "w").close()
            got = train.live_scan_modules(d)
        self.assertIn("test_context_tax", got)
        self.assertIn("test_new_guard_killguard", got)
        self.assertNotIn("test_helper", got)

    def test_live_scans_reach_the_extra_run_of_a_non_repo_shape_guard(self):
        got = train._live_extra_names(None, ["plugin/lib/sampo/x.py"])
        self.assertIn("test_killguard", got)
        self.assertIn("test_context_tax", got)


class LiveGateUnrun(unittest.TestCase):
    """T-9056: the extra modules a live gate's wall leaves unrun are carried to the next land and run there, before any
    merge; they are never dropped. Carried only when they were not run: a module the tree no longer has is not carried."""

    def lands(self, first_unrun, second_seen):
        meta = {}
        runs = []

        def extra_run(path, names, wall, sigs=None, tests=None):
            runs.append(list(names))
            return ([], list(first_unrun) if len(runs) == 1 else [], 1.0)
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_fresh"]), \
                mock.patch.object(train, "_extra_run", side_effect=extra_run), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train.c, "read_meta", side_effect=lambda p: dict(meta)), \
                mock.patch.object(train.c, "update_meta", side_effect=lambda p, **kw: meta.update(kw)), \
                mock.patch.object(train.c, "log_event"):
            for _ in range(2):
                train._live_shape("wt", mock.Mock(dir="/proj"), "main", "base", files=["plugin/lib/sampo/x.py"], own=[])
        return runs

    def test_live_unrun_extras_run_on_the_next_land_before_any_merge(self):
        runs = self.lands(["test_big_budget"], None)
        self.assertEqual(runs[0], ["test_fresh"])
        self.assertIn("test_big_budget", runs[1], "the next land runs the module the wall left")

    def test_live_unrun_carried_module_that_runs_is_dropped_from_the_carry(self):
        runs = self.lands(["test_big_budget"], None)
        self.assertEqual(runs[1].count("test_big_budget"), 1)
        self.assertEqual(len(runs), 2, "two lands, two runs: the carry is drained, not re-run forever")

    def test_live_unrun_extras_drain_on_a_narrowed_train_land_too(self):
        # a train lands with classes and no files (train.py's gate): the carry still runs before its merge
        meta = {"live_unrun": ["test_big_budget"]}
        runs = []

        def extra_run(path, names, wall, sigs=None, tests=None):
            runs.append(list(names))
            return ([], [], 1.0)
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_extra_run", side_effect=extra_run), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train.c, "read_meta", side_effect=lambda p: dict(meta)), \
                mock.patch.object(train.c, "update_meta", side_effect=lambda p, **kw: meta.update(kw)), \
                mock.patch.object(train.c, "log_event"):
            train._live_shape("wt", mock.Mock(dir="/proj"), "main", "base", classes=["test_x.X"], own=[])
        self.assertIn("test_big_budget", runs[0], "the narrowed land runs the module the last wall left, before its merge")


class LiveGateRepeatBound(unittest.TestCase):
    """T-12137: a land whose gate extras overrun the wall on the same base stops after one repeat. The pilot's land of
    2026-12-09 ran four rounds of the same overrun on one base and never reached a verdict. Now the overrun modules run
    at most twice on a base; a third land there names them unrun with the reason, drops them from the carry and goes on."""

    def setUp(self):
        # These synthetic worktrees all represent the same merge input.
        self.enterContext(mock.patch.object(train, "_live_retry_tree", return_value="a" * 40))

    def test_extras_overrunning_twice_on_the_same_base_are_not_run_a_third_time(self):
        meta = {}
        runs, verdicts = [], []

        def extra_run(path, names, wall, sigs=None, tests=None):
            runs.append(list(names))
            return ([], list(names), 900.0)  # the fake gate: every extra overruns the wall
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_fresh"]), \
                mock.patch.object(train, "_extra_run", side_effect=extra_run), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train.c, "read_meta", side_effect=lambda p: dict(meta)), \
                mock.patch.object(train.c, "update_meta", side_effect=lambda p, **kw: meta.update(kw)), \
                mock.patch.object(train.c, "log_event"):
            for _ in range(3):
                verdicts.append(train._live_shape("wt", mock.Mock(dir="/proj"), "main", "base",
                                                  files=["plugin/lib/sampo/x.py"], own=[]))
        self.assertEqual(sum(r.count("test_fresh") for r in runs), 2,
                         "the same base's overrun runs once more, then stops: never a third round")
        self.assertEqual([v.verdict for v in verdicts], ["green", "green", "green"],
                         "the land reaches a verdict: a repeated overrun is named unrun, never red or looped")
        self.assertEqual(meta.get(train.LIVE_UNRUN_KEY), [], "the stopped overrun is not carried into the next land")

    def test_overrun_on_a_new_base_is_run_again_not_stopped(self):
        meta = {}
        runs = []

        def extra_run(path, names, wall, sigs=None, tests=None):
            runs.append(list(names))
            return ([], list(names), 900.0)
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_fresh"]), \
                mock.patch.object(train, "_extra_run", side_effect=extra_run), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train.c, "read_meta", side_effect=lambda p: dict(meta)), \
                mock.patch.object(train.c, "update_meta", side_effect=lambda p, **kw: meta.update(kw)), \
                mock.patch.object(train.c, "log_event"):
            for base in ("base1", "base2"):
                train._live_shape("wt", mock.Mock(dir="/proj"), "main", base, files=["plugin/lib/sampo/x.py"], own=[])
        self.assertEqual(sum(r.count("test_fresh") for r in runs), 2, "a new base starts its own count: one run each")


class LiveGateRetryIdentity(ForemanTestCase):
    """T-12137: an exhausted retry belongs to the exact merged tree and base."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.module = os.path.join(self.repo, "plugin", "tests", "test_slow.py")
        os.makedirs(os.path.dirname(self.module))
        self.commit("first")
        self.runs = []
        self.extras = ["test_slow"]
        self.pending = {"test_slow"}

    def commit(self, text):
        with open(self.module, "w") as f:
            f.write("# " + text + "\n")
        subprocess.run(["git", "-C", self.repo, "add", self.module], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", text], check=True)

    def gate(self, base="base", shape="green", artifact=None):
        def overrun(path, names, wall, sigs=None, tests=None):
            self.runs.append(list(names))
            if artifact:
                with open(artifact, "w") as f:
                    f.write("incomplete")
            return [], [n for n in names if n in self.pending], 900.0

        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict(shape)), \
                mock.patch.object(train, "_live_extra_names", return_value=self.extras), \
                mock.patch.object(train, "_extra_run", side_effect=overrun), \
                mock.patch.object(train, "_live_lost_guards", return_value=[]):
            return train._live_shape(self.repo, self.p, self.repo, base, files=["plugin/tests/test_slow.py"])

    def test_fourth_and_later_rounds_do_not_restart_the_same_extra(self):
        self.gate()
        self.gate()
        self.gate()
        self.assertEqual(train._live_carried(self.p), [])
        self.p = c.find_project(self.repo)
        with mock.patch.object(train, "_live_unrun") as notice:
            self.gate()
            self.gate()
        self.assertEqual(self.runs, [["test_slow"]] * 2)
        self.assertEqual(notice.call_count, 2)
        self.assertIn("test_slow", notice.call_args.args[1])
        self.assertIn("wall", notice.call_args.args[3])

    def test_retry_budget_is_for_the_input_even_if_the_runner_dirties_the_tree(self):
        artifact = os.path.join(self.repo, "runner.partial")
        limit = train.LIVE_UNRUN_MAX_ROUNDS
        for attempt in range(1, limit + 3):
            self.gate(artifact=artifact)
            self.assertEqual(self.runs, [["test_slow"]] * min(attempt, limit))
            if os.path.exists(artifact):  # next train rebuilds this same clean candidate
                os.remove(artifact)

    def test_shape_artifacts_cannot_restart_the_same_extra_after_its_retry_limit(self):
        runner = os.path.join(self.repo, "plugin", "tests", "run.py")
        with open(runner, "w") as f:
            f.write("import sys\n"
                    "extra = 'test_slow' in sys.argv[1:]\n"
                    "with open('shape.partial', 'a') as f:\n"
                    "    f.write('extra' if extra else 'shape')\n"
                    "sys.exit(124 if extra else 0)\n")
        subprocess.run(["git", "-C", self.repo, "add", runner], check=True)
        self.commit("shape leaves an untracked file")
        artifact = os.path.join(self.repo, "shape.partial")
        limit = train.LIVE_UNRUN_MAX_ROUNDS
        with mock.patch.object(train, "_live_extra_names", return_value=self.extras):
            for turn in range(limit + 2):
                result = train._live_shape(self.repo, self.p, self.repo, "base", files=["plugin/tests/test_slow.py"])
                self.assertEqual(result.verdict, "green")
                self.assertEqual(read_text(artifact), "shapeextra" if turn < limit else "shape", turn)
                os.remove(artifact)

    def test_first_attempt_snapshots_once_and_no_extra_needs_no_scan(self):
        self.pending.clear()
        with mock.patch.object(train, "_live_retry_tree") as scan:
            self.gate()
            scan.assert_called_once_with(self.repo)
            scan.reset_mock()
            self.extras.clear()
            self.gate()
        scan.assert_not_called()
        self.assertEqual(self.runs, [["test_slow"]])

    def test_old_counts_without_input_identity_do_not_stop_a_retry(self):
        c.update_meta(self.p, **{train.LIVE_UNRUN_KEY: ["test_slow"],
                                train.LIVE_UNRUN_COUNT_KEY: {"base": "base", "n": {"test_slow": 2}}})
        self.gate()
        self.gate()
        self.gate()
        self.assertEqual(self.runs, [["test_slow"]] * 2)

    def test_changed_input_at_the_same_path_gets_its_own_two_attempts(self):
        self.gate()
        self.gate()
        self.commit("new input")
        self.gate()
        self.assertEqual(len(self.runs), 3)
        for _ in range(3):
            self.gate()
        self.assertEqual(len(self.runs), 4)

    def test_alternating_two_clean_candidates_cannot_renew_the_same_retry_budget(self):
        for turn in range(6):
            if turn:
                self.commit("second" if turn % 2 else "first")
                self.p = c.find_project(self.repo)  # a later landing reads the persisted counters
            self.gate()
        self.assertEqual(len(self.runs), 4, "two attempts per candidate even when the batch changes between lands")
        self.gate(base="other")
        self.assertEqual(len(self.runs), 5, "the new base must get its own judgment")

    def test_a_dirty_attempt_does_not_erase_the_clean_budget(self):
        self.gate()
        self.gate()
        with open(self.module, "a") as stream:
            stream.write("# local change\n")
        self.gate()
        self.assertEqual(len(self.runs), 3)
        with open(self.module, "w") as stream:
            stream.write("# first\n")
        self.gate()
        self.assertEqual(len(self.runs), 3)

    def test_only_recent_valid_trees_on_this_base_can_limit_retries(self):
        trees = [f"{i:040x}" for i in range(1, train.LIVE_RETRY_TREES + 3)]
        for tree in trees:
            train._live_carry(self.p, ["test_slow"], "base", tree)
        read = lambda t: train._live_unrun_counts(self.p, "base", t)
        self.assertEqual([read(t) for t in trees[:2]], [{}, {}])
        self.assertEqual([read(t) for t in trees[2:]], [{"test_slow": 1}] * train.LIVE_RETRY_TREES)
        train._live_carry(self.p, [], "base", trees[-1])
        self.assertEqual(read(trees[-1]), {})
        self.assertEqual(read(trees[-2]), {"test_slow": 1})
        state = {"base": "base", "earlier": [None, {"tree": trees[0], "n": {"x": True, "y": -1, "z": 99}}]}
        self.assertEqual(train._live_retry_rows(state, "base"), {})

    def test_new_base_retries_even_when_the_merged_tree_is_identical(self):
        self.gate()
        self.gate()
        self.gate(base="different")
        self.assertEqual(len(self.runs), 3)

    def test_a_cut_before_the_extra_is_neither_an_attempt_nor_a_reset(self):
        self.gate()
        self.assertEqual(self.gate(shape="cut").verdict, "cut")
        self.gate()
        self.gate()
        self.assertEqual(len(self.runs), 2)

    def test_dirty_inputs_do_not_borrow_the_committed_trees_limit(self):
        self.gate()
        self.gate()
        with open(self.module, "a") as f:
            f.write("# unstaged change\n")
        self.gate()
        self.assertEqual(len(self.runs), 3)

    def test_an_unknown_tree_cannot_suppress_a_run(self):
        self.gate()
        self.gate()
        with mock.patch.object(c, "_git", return_value=""):
            self.gate()
        self.assertEqual(len(self.runs), 3)


class LiveGateHubLinks(unittest.TestCase):
    """T-12137: a markdown hub (an agent card) pulls the tests that name that file, not every test that names its folder:
    plugin/agents/builder.md pulled 40 tests, 40 run under the 900 s wall. Code changes keep the folder links."""

    def extras(self, files, tests):
        with mock.patch("sampo.map.load", return_value={"tests": tests}), \
                mock.patch.object(train, "live_scan_modules", return_value=[]):
            return train._live_extra_names(mock.Mock(dir="/proj", root="/proj"), files)

    def test_a_doc_change_pulls_only_the_tests_that_name_the_file(self):
        tests = {"plugin/tests/test_claims.py": ["plugin/agents/builder.md"],
                 **{f"plugin/tests/test_folder_{i}.py": ["plugin/agents/"] for i in range(40)}}
        self.assertEqual(self.extras(["plugin/agents/builder.md"], tests), ["test_claims"])

    def test_a_data_file_keeps_the_folder_links_because_only_markdown_is_a_doc(self):
        tests = {"plugin/tests/test_ambient.py": ["plugin/data/"]}
        self.assertEqual(self.extras(["plugin/data/escape-gaps.json"], tests), ["test_ambient"])

    def test_a_code_change_still_pulls_the_tests_that_name_its_folder(self):
        tests = {"plugin/tests/test_x.py": ["plugin/lib/sampo/"], "plugin/tests/test_y.py": ["plugin/lib/other.py"]}
        self.assertEqual(self.extras(["plugin/lib/sampo/x.py"], tests), ["test_x"])


class LiveExtrasStaleMap(ForemanTestCase):
    def test_a_stale_map_gives_its_links_without_a_whole_rebuild(self):  # T-7694: the rebuild ran before any wall started
        repo = self.repo
        for rel, text in {"plugin/lib/sampo/x.py": "A = 1\n",
                          "plugin/tests/test_x.py": "from sampo import x\nSRC = 'plugin/lib/sampo/x.py'\n"}.items():
            os.makedirs(os.path.dirname(os.path.join(repo, rel)), exist_ok=True)
            with open(os.path.join(repo, rel), "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
        p = types.SimpleNamespace(root=repo, dir=os.path.join(repo, ".st"))  # no map kept: any rebuild is build()
        with mock.patch.object(smap, "build", side_effect=AssertionError("rebuilt the whole map")):
            got = train._live_extra_names(p, ["plugin/lib/sampo/x.py"], plugin=os.path.join(repo, "plugin"))
        self.assertIn("test_x", got)


class LiveGateNoBaseVerdict(unittest.TestCase):
    """T-12137 review: a base that gives no verdict at all (no tree, no run.py) forgives nothing: the merged red fails
    closed. Only a base time-out names its modules unrun. A meta count state of the wrong shape reads as empty."""

    def test_a_base_with_no_verdict_fails_closed(self):
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_a"]), \
                mock.patch.object(train, "_extra_run", return_value=(["test_a.K"], [], 1.0)), \
                mock.patch.object(train, "_base_extra_red", return_value=None), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train.c, "read_meta", return_value={}), \
                mock.patch.object(train.c, "update_meta"), \
                mock.patch.object(train.c, "log_event"), \
                mock.patch.object(train, "_trunk_red_capture"):
            got = train._live_shape("wt", object(), "main", "base", files=["plugin/lib/sampo/x.py"], own=[])
        self.assertEqual((got.verdict, got.names), ("red", "test_a.K"))

    def test_a_count_state_with_a_list_for_its_counts_reads_as_empty(self):
        meta = {train.LIVE_UNRUN_COUNT_KEY: {"base": "base", "tree": "a" * 40, "n": ["test_a"]}}
        with mock.patch.object(train.c, "read_meta", return_value=meta):
            self.assertEqual(train._live_unrun_counts(mock.Mock(dir="/proj"), "base", "a" * 40), {})


class LiveGateGuardDeleted(unittest.TestCase):
    """T-9056: a repo-shape guard module trunk has that the lane deletes turns the live gate red. Its run said "no test
    matches" and read green, so a lane that removed a guard passed the gate with nothing checking it."""

    def test_a_guard_module_the_lane_deletes_turns_the_live_gate_red(self):
        def isfile(f):  # trunk ("main") has every guard module; the merged tree ("wt") has none
            return "wt" not in f
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=[]), \
                mock.patch.object(train.os.path, "isfile", side_effect=isfile):
            got = train._live_shape("wt", object(), "main", "base", files=["plugin/lib/sampo/x.py"], own=[])
        self.assertEqual(got.verdict, "red")
        self.assertIn("test_budget", got.names, "the deleted guard is named red, not read green")

    def emptied(self, tree_body):  # T-7694: the guard module stays in the merged tree with the body given
        with tempfile.TemporaryDirectory() as d:
            main, wt = os.path.join(d, "main"), os.path.join(d, "wt")
            for root, body in ((main, "import unittest\n\nclass Budget(unittest.TestCase):\n    def test_cap(self):\n"
                                      "        pass\n"), (wt, tree_body)):
                os.makedirs(os.path.join(root, "plugin", "tests"))
                with open(os.path.join(root, "plugin", "tests", "test_budget.py"), "w") as f:
                    f.write(body)
            with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                    mock.patch.object(train, "_live_extra_names", return_value=[]), \
                    mock.patch.object(train, "live_scan_modules", return_value=("test_budget",)), \
                    mock.patch.object(train.c, "repo_shape_modules", return_value=()):
                return train._live_shape(wt, object(), main, "base", files=["plugin/lib/sampo/x.py"], own=[])

    def test_a_guard_module_the_lane_empties_turns_the_live_gate_red(self):  # T-7694: no test_ left, so nothing runs it
        got = self.emptied("import unittest\n\nclass Budget(unittest.TestCase):\n    def helper(self):\n        pass\n")
        self.assertEqual(got.verdict, "red")
        self.assertIn("test_budget", got.names)

    def test_an_untouched_guard_module_stays_green(self):  # T-7694
        got = self.emptied("import unittest\n\nclass Budget(unittest.TestCase):\n    def test_cap(self):\n        pass\n")
        self.assertEqual(got.verdict, "green")

    def test_a_guard_module_that_does_not_parse_is_left_to_the_test_run(self):  # T-7694: no verdict from the parse here
        self.assertEqual(self.emptied("def test_cap(:\n").verdict, "green")


class CullOwners(unittest.TestCase):  # T-7871: the cull note names the lanes still parked for a class
    def test_the_lanes_whose_park_names_the_class_are_named(self):
        parked = {"T-1": ("red", "test_docs.Cls, test_x.Y"), "T-2": ("red", "test_x.Y"), "T-3": ("red", "test_docs.Other")}
        self.assertEqual(train._cull_owners(parked, "test_docs.Cls"), ["T-1"])

    def test_no_parked_lane_names_it_gives_none(self):
        self.assertEqual(train._cull_owners({"T-2": ("red", "test_x.Y")}, "test_docs.Cls"), [])
        self.assertEqual(train._cull_owners({}, "test_docs.Cls"), [])


class TrainFailureIdentity(unittest.TestCase):
    cls = "test_x.Big"
    first = "AssertionError: list differs"

    def row(self, **kw):
        return {"class": self.cls, "test": "test_items", "first": self.first, **kw}

    def observe(self, *rows, tree="/t", **record):
        ids, sigs = [], {}
        with mock.patch.object(train.c, "run_command", return_value=(1, "FAILED\n")), \
                mock.patch.object(train.c, "run_record", return_value=dict(record, failed=list(rows))):
            self.assertEqual(train._shape_run(tree, 5, self.cls, tests=ids, sigs=sigs), ("red", self.cls))
        self.assertNotIn(self.first, str((ids, sigs)))
        return tuple(ids), sigs

    def compare(self, base, lane, match):
        k = self.cls
        self.assertEqual(train._base_covers(k, base, lane), match)
        v = train.ShapeVerdict("red", k, ids=lane)
        known = lambda names: {k: train._KnownRed.of("trunk red", base)}
        self.assertEqual(train._drop_known(v, known).verdict == "green", match)
        fresh, shown = train._fresh_shape(k, lane, [k], base, ())
        self.assertEqual(fresh, [] if match else [k])
        self.assertNotIn("#", str(shown))

    def test_changed_assertion_or_subcase_survives_a_second_excuse_check(self):
        old, proof = self.observe(self.row())
        self.compare(old, old, True)
        for change in [dict(first="AssertionError: larger"), dict(subtest="a"*64),
                       dict(text=self.first + "\n+ new item")]:
            lane, other = self.observe(self.row(**change))
            self.compare(old, lane, False)
            self.assertNotEqual(proof, other)
        self.compare(old, self.observe(self.row(), self.row())[0], False)
        self.compare((self.cls + ".test_items",), old, False)

    def test_class_budget_alongside_the_original_failure_stays_red(self):
        old, _ = self.observe(self.row())
        more, sigs = self.observe(self.row(), self.row(test="", first="CPU margin exceeded", own=True))
        self.compare(old, more, False)
        self.assertIn(self.cls + ".(class)", " ".join(more))
        self.assertFalse(sigs)
        k = self.cls
        self.assertFalse(train._excuses(train._KnownRed.of("trunk red", None, named=True), k, more))

    def test_only_the_runners_own_resource_record_survives_an_unnamed_failure(self):
        import run

        def recorded(cost, err=None):
            failed = [] if err is None else [(self.cls + ".test_items", 1, err, 0, 0)]
            rows = run.fail_entries(failed, lambda job: self.cls, cost)
            return self.observe(*run.safe_entries(rows, lambda text: text))[0]

        budget = recorded([(self.cls, 31.0, 10.0, "6x its usual")])
        worse = recorded([(self.cls, 73.0, 10.0, "6x its usual")])
        with self.subTest(row="cost"):
            self.compare(budget, budget, True)
            self.compare(budget, worse, False)
        with self.subTest(row="no exception block on a split job"):
            split = recorded([], "worker stopped")
            self.compare(split, split, False)

    def test_incomplete_comparisons_do_not_clear_even_against_themselves(self):
        for rows, kw in [([self.row()], dict(failed_truncated=True)), ([self.row(incomplete=True)], {}),
                         ([self.row(first="")], {}), ([self.row(more=True)], {})]:
            ids, _ = self.observe(*rows, **kw)
            self.compare(ids, ids, False)

    def test_two_empty_crashes_or_clipped_failures_are_never_proof_of_the_same_red(self):
        import run

        def fail(n):
            return run.failures(self.cls, "FAIL: test_items (test_x.Big.test_items)\n------\n"
                                "AssertionError: inventory\n" + "".join(f"item {i} differs in the list\n" for i in range(n)))[0]

        short, long = fail(90), fail(91)
        self.assertNotIn(short["first"], short["text"])
        base, _ = self.observe(short)
        self.compare(base, self.observe(fail(90))[0], True)
        self.compare(base, self.observe(long)[0], False)
        for row in (short, long):
            row.pop("assertion_sha256", None)  # a legacy recording with the original exception cut off
        self.assertTrue(run.failures(self.cls, "")[0].get("incomplete"))
        for a, b in [(run.failures(self.cls, "")[0], run.failures(self.cls, "")[0]), (short, long),
                     (run.failures(self.cls, "terminated")[0],) * 2,
                     (self.row(test="", first="no output"),) * 2, (self.row(text="cut tail"),) * 2]:
            with self.subTest(kind=a["first"]):
                left, sigs = self.observe(a)
                right, _ = self.observe(b)
                self.compare(left, right, False)
                self.assertFalse(sigs)

    def test_complete_exception_survives_both_display_limits_and_different_checkout_paths(self):
        import run
        self.assertIsNotNone(run.sampo_helper())

        def red(root, width, count=40):
            err = ("FAIL: test_items (test_x.Big.test_items)\n------\nAssertionError: "
                   + "x" * width + f" {root}/plugin/check.py counted {count} files")
            with mock.patch.object(run, "HERE", root + "/plugin/tests"):
                row = run.failures(self.cls, err)[0]
            return self.observe(row, tree=root)[0]

        for width in (400, 2200, 235, 1935):
            with self.subTest(width=width):
                base = red("/base", width)
                other = "/home/test/checkout-with-a-much-longer-name"
                self.compare(base, red(other, width), True)
                self.compare(base, red(other, width, count=41), False)

    def test_repeated_header_in_a_legacy_clipped_tail_proves_nothing(self):
        for width in (300, 2000):
            first = self.first.ljust(300, "a") if width == 300 else self.first
            ids, sigs = self.observe(self.row(first=first, text=first.ljust(width, "x")))
            self.compare(ids, ids, False)
            self.assertFalse(sigs)

    def test_identical_clipped_tails_do_not_hide_a_change_at_the_start_of_a_long_list(self):
        import run

        def fail(early):
            err = ("FAIL: test_items (test_x.Big.test_items)\n------\nAssertionError: same header\n"
                   + early + "\n" + "unchanged long line\n" * 130)
            return run.safe_entries(run.failures(self.cls, err), lambda s: s)[0]

        a, b = fail("foo"), fail("bar")
        self.assertEqual((a["first"], a["text"]), (b["first"], b["text"]))
        ids, _ = self.observe(a)
        self.compare(ids, self.observe(fail("foo"))[0], True)
        self.compare(ids, self.observe(b)[0], False)
        invalid, _ = self.observe(dict(a, assertion_sha256="not a digest"))
        self.compare(invalid, invalid, False)

    def test_the_same_chained_failure_in_two_scratch_trees_keeps_only_meaningful_differences(self):
        def red(root, slug, line, item="a.py", size=1250, purpose="probe"):
            first = f"ValueError: project {slug} missing {root}/plugin/{item}"
            cache = "~/.cache" if line == 104 else "/home/test/.cache"
            text = (first + "\nDuring handling of the above exception, another exception occurred:\n"
                    f'Traceback (most recent call last):\n  File "{root}/tests/case.py", line {line}, in test_case\n'
                    f"    self.fail()\nAssertionError: app cache {cache}/sampo-scratch-1000/{slug}/"
                    f"sampo-{purpose}-{slug[-6:]}ab/log.txt exceeded {size} bytes")
            return self.observe(self.row(first=first, text=text), tree=root)[0]
        base = red("/home/test/base tree", "app-9f59df", 104)
        args = ("/home/test/new tree", "app-a013ff", 171)
        self.compare(base, red(*args), True)
        self.compare(base, red(*args, item="b.py"), False)
        self.compare(base, red(*args, size=1280), False)
        self.compare(base, red(*args, purpose="train"), False)
        self.compare(base, red(args[0], "other-a013ff", 171), False)

    def test_ordinary_names_can_only_withhold_blame_when_the_entire_gate_stops(self):
        k = self.cls
        ids, _ = self.observe(self.row())
        name = f"{k}.test_items"
        why = train._KnownRed.of("red on the base", ids)
        self.assertFalse(train._excuses(why, k, {name}), "a plain name cannot justify a green verdict")
        self.assertEqual(train._unblamed([k], {k: why}, {k: {name}}), {k: why})
        for calls in (set(), {name + "_new"}, {name, k + ".(more)"}, {name, k + ".other"}):
            self.assertFalse(train._unblamed([k], {k: why}, {k: calls}))
        self.assertFalse(train._unblamed([k, "test_y.Bad"], {k: why}, {k: {name}}))
        partial = train._KnownRed.of("red on the base", (*ids, k + ".(more)"))
        self.assertFalse(train._unblamed([k], {k: partial}, {k: {name}}))

    def test_volatile_text_and_order_do_not_change_the_evidence(self):
        def row(pid):
            return self.row(first=f"AssertionError: pid {pid}, hit 50 ms")
        base, _ = self.observe(row(12), self.row())
        self.compare(base, self.observe(self.row(), row(23))[0], True)
        self.compare(base, self.observe(row(23))[0], True)


class LiveGateBaseRedGrows(unittest.TestCase):
    """T-9056: a base-red class forgiven by the live gate is forgiven only while its failure text is the same on the merged
    tree: ContextTax 1200 to 1506 bytes on the same class name is a new red, the lane's."""

    CLS = "test_context_tax.ContextTax"

    def test_a_capped_display_does_not_hide_later_classes_or_excuse_a_failure(self):
        jobs = [f"test_x.C{i}.test_bad" for i in range(75)]
        rec = {"failed": [{"class": f"test_x.C{i}", "test": "test_bad", "first": "AssertionError"} for i in range(60)],
               "failed_truncated": True, "failed_jobs": jobs, "classes_failed": 75, "n_failed": 75, "ok": False}
        sigs, seen = {}, []
        with mock.patch.object(train.c, "run_command", return_value=(1, "FAILED\n")), \
                mock.patch.object(train.c, "run_record", return_value=rec):
            status, names = train._shape_run("/t", 5, "test_x", failed=seen, sigs=sigs)
        self.assertEqual((status, len(seen), sigs), ("red", 75, {}))
        self.assertIn("test_x.C74", names.split(", "))
        self.assertNotIn("test_x.C74.test_bad", seen)
        for bad in (jobs[:-1], jobs[:74] + ["bad argument"], jobs[:74] + [jobs[0]], [None] * 75):
            self.assertEqual(len(c.record_failed_classes(dict(rec, failed_jobs=bad))), 60)

    def real_sigs(self, first, test):
        """the failure texts _shape_run gives for a red run of CLS whose failing test's first line is `first` (the real
        normalization, not a stub's)"""
        sigs = {}
        rec = {"failed": [{"class": self.CLS, "test": test, "first": first}]}
        with mock.patch.object(train.c, "run_command", return_value=(1, "FAILED\n")), \
                mock.patch.object(train.c, "run_record", return_value=rec):
            self.assertEqual(train._shape_run("/t", 5, self.CLS, sigs=sigs)[0], "red")
        return sigs

    def live(self, merged_text, base_text, merged_test="test_bytes", base_test="test_bytes"):
        def extra_run(path, names, wall, sigs=None, tests=None):
            if sigs is not None:
                sigs.update(self.real_sigs(merged_text, merged_test))
            return [self.CLS], [], 1.0

        def base_extra(main, base, modules, wall, sigs=None):
            if sigs is not None:
                sigs.update(self.real_sigs(base_text, base_test))
            return [self.CLS], []
        with mock.patch.object(train, "_repo_shape_verdict", return_value=train.ShapeVerdict("green")), \
                mock.patch.object(train, "_live_extra_names", return_value=["test_context_tax"]), \
                mock.patch.object(train, "_extra_run", side_effect=extra_run), \
                mock.patch.object(train, "_base_extra_red", side_effect=base_extra), \
                mock.patch.object(train.os.path, "isfile", return_value=True), \
                mock.patch.object(train, "_trunk_red_capture") as cap, \
                mock.patch.object(train.c, "read_meta", return_value={}), \
                mock.patch.object(train.c, "log_event"):
            got = train._live_shape("wt", object(), "main", "base", files=["plugin/lib/sampo/x.py"], own=[])
        return got, cap

    def test_another_method_in_a_red_class_cannot_inherit_the_same_assertion(self):
        got, cap = self.live("False is not true", "False is not true", merged_test="test_other")
        self.assertEqual((got.verdict, got.names), ("red", self.CLS))
        cap.assert_not_called()

    def test_missing_failure_details_cannot_prove_a_match(self):
        for detail, test in [("", "test_bytes"), ("  ", "test_bytes"), ("failure", "")]:
            with self.subTest(detail=detail, test=test):
                got, cap = self.live(detail, detail, test, test)
                self.assertEqual((got.verdict, got.names), ("red", self.CLS))
                cap.assert_not_called()

    def test_one_missing_detail_invalidates_the_class_even_with_another_complete_failure(self):
        rows = [{"class": self.CLS, "test": "test_bytes", "first": "too large"},
                {"class": self.CLS, "test": "test_other", "first": ""}]
        for failures in (rows, rows[::-1]):
            sigs = {}
            with mock.patch.object(train.c, "run_command", return_value=(1, "FAILED\n")), \
                    mock.patch.object(train.c, "run_record", return_value={"failed": failures}):
                self.assertEqual(train._shape_run("/t", 5, self.CLS, sigs=sigs), ("red", self.CLS))
            self.assertNotIn(self.CLS, sigs)

    def test_a_truncated_record_keeps_the_red_but_never_proves_equivalence(self):
        row = {"class": self.CLS, "test": "test_bytes", "first": "AssertionError: too large"}
        for rec in ({"failed": [dict(row, incomplete=True)]}, {"failed": [row], "failed_truncated": True}):
            sigs = {}
            with mock.patch.object(train.c, "run_command", return_value=(1, "FAILED\n")), \
                    mock.patch.object(train.c, "run_record", return_value=rec):
                self.assertEqual(train._shape_run("/t", 5, self.CLS, sigs=sigs), ("red", self.CLS))
            self.assertEqual(sigs, {})

    def test_base_red_grows_is_a_new_red_not_forgiven(self):
        got, cap = self.live("SessionStart injected 1506 bytes: budget 1200", "SessionStart injected 1200 bytes: budget 1200")
        self.assertEqual((got.verdict, got.names), ("red", self.CLS))
        cap.assert_not_called()

    def test_base_red_with_the_same_text_is_still_forgiven(self):
        got, cap = self.live("SessionStart injected 1200 bytes: budget 1200", "SessionStart injected 1200 bytes: budget 1200")
        self.assertEqual(got.verdict, "green")
        cap.assert_called_once()

    def test_base_red_whose_text_differs_only_by_a_temp_folder_is_still_forgiven(self):  # T-9056 review
        got, cap = self.live("AssertionError: '/run/user/1000/tmpfqp72q4v/repo' unexpectedly found",
                             "AssertionError: '/tmp/fmtest-812-q0ab/repo' unexpectedly found")
        self.assertEqual(got.verdict, "green")
        cap.assert_called_once()

    def test_base_red_whose_text_differs_by_a_pid_or_duration_is_still_forgiven(self):  # T-9056 review
        got, cap = self.live("worker pid=4121 took 3.2 s at 0x7f3a2c10", "worker pid=977 took 11 s at 0x55d0e1b8")
        self.assertEqual(got.verdict, "green")
        cap.assert_called_once()


class BaseCheckNormalize(unittest.TestCase):
    """T-3630: the base check wraps its command in `nice … bash -c` before c.run_command, which hid it from
    normalize_verify (T-3411 rewrites only commands that start python3 -m unittest): the base's affected-tests command is
    normalized first, as _probe does, and the nice wrapper goes round the normalized command."""

    def run_base(self, tpl, files):
        from sampo import train
        from sampo import core as c
        wt = tempfile.mkdtemp(prefix="fm-bcn-")
        self.addCleanup(shutil.rmtree, wt, True)
        os.makedirs(os.path.join(wt, "plugin", "tests"))
        for f in ("run.py", *files):
            open(os.path.join(wt, "plugin", "tests", f), "w").close()
        seen = []

        def run_command(cwd, cmd, *a, **k):
            self.assertTrue(k.get("niced"))
            self.assertTrue(k.get("run_id"))
            self.assertEqual(k.get("origin"), "probe")
            seen.append((cwd, cmd))
            return 0, ""
        sub = (tpl, tpl + " {names}", [f"plugin/tests/{f}" for f in files])
        with mock.patch.object(train, "_git", return_value=mock.Mock(returncode=0)), \
                mock.patch.object(train, "_lost_check"), \
                mock.patch.object(train, "_first_failures", return_value={}), \
                mock.patch.object(train, "verify_scratch", return_value=wt), \
                mock.patch.object(c, "scratch_release"), \
                mock.patch.object(c, "wait_for_load"), \
                mock.patch.object(c, "run_command", side_effect=run_command):
            train._base_red_once("/repo", "abc", sub)
        return wt, seen

    def test_a_unittest_form_runs_as_the_runner_inside_the_nice_wrapper(self):
        wt, seen = self.run_base("python3 -m unittest", ["test_x.py"])
        self.assertTrue(seen, "the base check ran nothing")
        cwd, cmd = seen[0]
        self.assertIn("plugin/tests/run.py test_x", cmd)
        self.assertNotIn("-m unittest", cmd)
        self.assertEqual(cwd, wt)

    def test_a_command_the_normalizer_leaves_alone_still_runs_unchanged(self):
        _, seen = self.run_base("python3 plugin/tests/run.py", ["test_x.py"])
        self.assertIn("plugin/tests/run.py test_x", seen[0][1])


class OperatorSwitches(unittest.TestCase):
    """T-3650. Verify an old lane which cannot clean up inherited settings by itself."""
    settings = dict(SAMPO_DISK_TIDY="example", FOREMAN_DISK_TIDY="example", FOREMAN_LOAD_GATE="0", SAMPO_LOAD_WAIT="99", SAMPO_FULL_GATE="0",
                    FOREMAN_QUIET="1", SAMPO_SKIP_TESTS="test_example", FOREMAN_SKIP_TESTS="test_hidden",
                    FOREMAN_NO_NET="1", SAMPO_NO_BACKGROUND="1", FOREMAN_NO_LOCAL_MODELS="1",
                    SAMPO_SLOT_PRIORITY="0", FOREMAN_MEM_FLOOR_MB="8000", SAMPO_PLAIN_NAME="kept")

    def check(self, env):
        for k, v in self.settings.items():
            if k in {"SAMPO_DISK_TIDY", "FOREMAN_DISK_TIDY", "FOREMAN_LOAD_GATE", "SAMPO_LOAD_WAIT", "SAMPO_FULL_GATE", "FOREMAN_QUIET",
                     "SAMPO_SKIP_TESTS", "FOREMAN_SKIP_TESTS"}:
                self.assertNotIn(k, env)
            else:
                self.assertEqual(env.get(k), v)

    def test_acceptance_does_not_inherit_the_operator_settings(self):
        from sampo import train
        b = types.SimpleNamespace(id="T-1", meta={}, verify_cmds=lambda: [(1, "echo ok")])
        with mock.patch.dict(os.environ, self.settings), mock.patch.object(train, "_criterion_status", return_value=None) as check:
            self.assertEqual(train._criteria_red(b, os.path.dirname(__file__)), [])
            self.check(check.call_args.args[2])
            self.assertEqual(os.environ["FOREMAN_LOAD_GATE"], "0")

    def test_old_runner_sees_the_same_environment_in_the_lane_and_the_probe(self):
        from sampo import core as c, lanes
        b = types.SimpleNamespace(id="T-1234", meta={}, verify_cmds=lambda: [(1, "echo ok")])
        with tempfile.TemporaryDirectory() as wt, mock.patch.dict(os.environ, self.settings), \
                mock.patch.object(c, "wait_for_load"), mock.patch.object(c, "_run_bash", return_value=(0, "")) as bash:
            lanes._verify(b, where=wt)
            self.check(bash.call_args.args[2])
            c.run_command(wt, "echo ok", origin="probe")
            self.check(bash.call_args.args[2])
            self.assertEqual(bash.call_args.args[2][c.ORIGIN_ENV], "probe")

    def test_explicit_probe_limits_survive_and_the_callers_environment_is_unchanged(self):
        from sampo import core as c
        env = dict(self.settings, SAMPO_CPU_GATE="1", SAMPO_CPU_BASE="baseline",
                   SAMPO_SLOT_LOW="1", FOREMAN_CONFINE="1", SAMPO_UNATTENDED="1")
        copy = dict(env)
        with tempfile.TemporaryDirectory() as wt, mock.patch.object(c, "_run_bash", return_value=(0, "")) as bash:
            c.run_command(wt, "echo ok", env=env, origin="probe")
            got = bash.call_args.args[2]
            self.check(got)
            for k in env.keys() - self.settings.keys():
                self.assertEqual(got[k], env[k])
        self.assertEqual(env, copy)


class BatchUnion(TrainCase):
    """T-8680: three real worktrees in the disposable train fixture. No review is written by the packet reader."""

    def batch(self, reviewed=True):
        from sampo import cli, core as c
        self.p = c.find_project(self.repo)
        files = [f"area{n}/change.txt" for n in range(1, 4)]
        host = c.Brief.new("T-9000", "Combined changes", "FEATURE", "M", scope=files)
        members = []
        for n, name in enumerate(files, 1):
            tid = self.lane(n, name, ac=f"grep -qx {n} {name}", step=f"write {name}", reviewed=reviewed or n != 2)
            b = c.find_brief(self.p, tid)
            b.meta.update(scope=[name], batched_in=host.id)
            c.save_brief(self.p, b)
            members.append(b)
        self.ids = [b.id for b in members]
        cli._fill_host(self.p, host, members, self.ids)
        c.save_brief(self.p, host)
        self.host = host.id
        self.args = (self.p, self.repo, self.host)

    def union_report(self, packet):
        text = f"Batch-Union {self.host} {packet['fingerprint']}\nMembers {' '.join(self.ids)}\n"
        text += "**Verdict** — approve\n\n"
        for lens in ("intent", "edge", "adversary"):
            text += f"## lens: {lens}\nWhat I tried: compared all three files and their checks\n\nNo findings.\n\n"
        return text

    def test_batch_union_cli_pins_one_review_and_submits_every_lane_through_one_gate(self):
        from sampo import core as c
        self.batch()
        args = ("lane", "train", self.host, "--batch-union")
        packet = self.fm_json(*args)
        self.assertEqual(packet["ids"], self.ids)
        self.assertEqual(self.gate_runs(), 0)
        report = os.path.join(self.tmp, "fixture-review.md")
        with open(report, "w") as f:
            f.write(self.union_report(packet))
        got = self.fm_json(*args, "--land-reviewed", report)
        self.assertCountEqual(got["merged"], self.ids)
        self.assertEqual((got["gate_runs"], self.gate_runs()), (1, 1))
        events = list(c.ledger_events(self.p, ("batch_union_review",)))
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["task"], self.host)
        self.assertEqual(events[0]["data"]["fingerprint"], packet["fingerprint"])
        self.assertNotIn(report, str(events))
        self.assertNotIn(c.find_brief(self.p, self.host).status, c.CLOSED)
        self.assertFalse(c.find_brief(self.p, self.host).audits())

    def test_batch_union_cli_cannot_use_ambiguous_stale_or_partial_reviews(self):
        from sampo import core as c, train
        self.batch()
        packet = train.batch_union_plan(*self.args)
        good = self.union_report(packet)
        report = os.path.join(self.tmp, "fixture-review.md")
        args = ("lane", "train", self.host, "--batch-union", "--land-reviewed", report)
        for text in [good.replace(packet["fingerprint"], "0" * 64), good.replace(self.ids[1], "other"),
                     good.replace("approve", "changes needed"), good.split("## lens: adversary")[0],
                     good + "\nVerdict: changes needed\n", good.replace("No findings.", "- HIGH — x:1 — split the train")]:
            with open(report, "w") as f:
                f.write(text)
            out = self.fm(*args, check=False)
            self.assertNotEqual(out.returncode, 0, text)
            self.assertIn("review", out.stderr)
        with open(report, "w") as f:
            f.write(good)
        for flag in ("--unverified", "--no-check", "--dry", "--skip-judge", "--all", "--bg"):
            extra = (flag, "no") if flag == "--unverified" else (flag,)
            self.assertNotEqual(self.fm(*args, *extra, check=False).returncode, 0)
        self.assertEqual(self.gate_runs(), 0)
        self.assertFalse(list(c.ledger_events(self.p, ("batch_union_review",))))
        self.assertEqual(self.git("rev-parse", "HEAD"), packet["base"])

    def test_batch_union_cli_report_cannot_replace_review_of_an_individual_tip(self):
        from sampo import core as c, train
        self.batch(reviewed=False)
        report = os.path.join(self.tmp, "fixture-review.md")
        packet = train.batch_union_plan(*self.args)
        with open(report, "w") as f:
            f.write(self.union_report(packet))
        out = self.fm("lane", "train", self.host, "--batch-union", "--land-reviewed", report, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(self.ids[1], out.stderr)
        self.assertFalse(c.find_brief(self.p, self.ids[1]).meta.get("accepted_tip"))
        self.assertEqual(self.gate_runs(), 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), packet["base"])

    def test_batch_union_cli_changed_report_during_gate_never_reaches_trunk(self):
        from sampo import core as c, train
        self.batch()
        report = os.path.join(self.tmp, "fixture-review.md")
        self.fm("check", "add", f"echo superseded >> {report}")
        packet = train.batch_union_plan(*self.args)
        with open(report, "w") as f:
            f.write(self.union_report(packet))
        out = self.fm("lane", "train", self.host, "--batch-union", "--land-reviewed", report, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("review", out.stderr)
        self.assertEqual(self.gate_runs(), 1)
        self.assertEqual(self.git("rev-parse", "HEAD"), packet["base"])
        for tid in self.ids:
            self.assertFalse(c.find_brief(self.p, tid).meta.get("lane_stop", "").startswith("merged"))

    def test_batch_union_rejects_a_red_check_arriving_after_the_last_gate(self):
        from sampo import core as c, lanes, livegate, train
        self.batch()
        packet = train.batch_union_plan(*self.args)
        path = os.path.join(self.tmp, "fixture-review.md")
        with open(path, "w") as f:
            f.write(self.union_report(packet))
        review = packet, path, train._batch_report(packet, path)
        publish = lanes.publication_check
        tid = self.ids[-1]

        def changed(*args, **kwargs):
            publish(*args, **kwargs)
            last = c.find_brief(self.p, tid)
            if not last.meta.get("lane_stop", "").startswith("merged "):
                return  # inject the red only inside the final publication check, after every mark
            self.assertTrue(all(c.find_brief(self.p, mid).meta["lane_stop"].startswith("merged ") for mid in self.ids))
            last.meta.update(check_state="red", check_tip=packet["tips"][tid])
            c.save_brief(self.p, last)

        with mock.patch.object(lanes, "publication_check", side_effect=changed), \
                self.assertRaisesRegex(c.PolicyError, "check red"):
            train.train(self.p, self.repo, self.ids, union=review, defer_verify=True)
        self.assertEqual(self.gate_runs(), 1)
        self.assertEqual(self.git("rev-parse", "HEAD"), packet["base"])
        for mid in self.ids:
            self.assertTrue(c.find_brief(self.p, mid).meta["lane_stop"].startswith("refused "))
        # A second train on unchanged inputs can reuse lane checks. The union still needs its own gate.
        last = c.find_brief(self.p, tid)
        last.meta["check_state"] = "green"
        c.save_brief(self.p, last)
        with mock.patch.object(livegate, "mode", return_value="live"):
            got = train.train(self.p, self.repo, self.ids, union=review, defer_verify=True)
        self.assertEqual(got["precheck"]["reused"], len(self.ids))
        self.assertEqual((got["gate_runs"], self.gate_runs()), (1, 2))
        self.assertCountEqual(got["merged"], self.ids)

    def test_batch_union_review_expires_when_a_member_requires_approval(self):
        from sampo import core as c, train
        self.batch()
        packet = train.batch_union_plan(*self.args)
        report = os.path.join(self.tmp, "fixture-review.md")
        with open(report, "w") as f:
            f.write(self.union_report(packet))
        blocked = c.find_brief(self.p, self.ids[1])
        blocked.meta["stage_land"] = "ask"
        c.save_brief(self.p, blocked)
        out = self.fm("lane", "train", self.host, "--batch-union", "--land-reviewed", report, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("asks", out.stderr)
        self.assertEqual(self.gate_runs(), 0)
        self.assertNotEqual(packet["fingerprint"], train.batch_union_plan(*self.args)["fingerprint"])

    def test_batch_union_complete_packet_reaches_one_real_train_without_crediting_the_host(self):
        from sampo import core as c, train
        self.batch()
        packet = train.batch_union_plan(*self.args)
        self.assertEqual(packet["ids"], self.ids)
        self.assertEqual(packet["host"], self.host)
        self.assertEqual(packet["base"], self.git("rev-parse", "HEAD"))
        self.assertEqual(packet["branch"], self.git("symbolic-ref", "--short", "HEAD"))
        self.assertRegex(packet["fingerprint"], r"^[0-9a-f]{64}$")
        for n, tid in enumerate(self.ids, 1):
            self.assertEqual(packet["branches"][tid], f"foreman/lane{n}")
            self.assertEqual(packet["tips"][tid], self.git("rev-parse", f"foreman/lane{n}"))
            self.assertEqual(packet["paths"][tid], [f"area{n}/change.txt"])
            self.assertEqual(packet["criteria"][self.host][n - 1], f"{tid}: " + packet["criteria"][tid][0])
        for expected in ("", packet["fingerprint"][:12], "0" * 64):
            with self.assertRaises(c.PolicyError):
                train.batch_union_ready(*self.args, expected)
        ready = train.batch_union_ready(*self.args, packet["fingerprint"])
        self.assertEqual(ready, packet)
        self.assertFalse(c.find_brief(self.p, self.host).audits())
        self.assertEqual(self.gate_runs(), 0)
        self.fm("lane", "train", ",".join(ready["ids"]))
        self.assertEqual(self.gate_runs(), 1)
        for tip in packet["tips"].values():
            self.assertEqual(self.git("merge-base", tip, "HEAD"), tip)
        self.assertNotIn(c.find_brief(self.p, self.host).status, c.CLOSED)
        with self.assertRaises(c.PolicyError):
            train.batch_union_ready(*self.args, packet["fingerprint"])

    def test_batch_union_rejects_omitted_members_edited_criteria_dropped_links_and_shared_scopes(self):
        from sampo import core as c, train
        self.batch()
        expected = train.batch_union_plan(*self.args)["fingerprint"]
        for tid, change in ((self.host, {"batch": self.ids[:2]}), (self.host, {"batch": self.ids[::-1]}),
                            (self.ids[1], {"batched_in": "T-9999"}), (self.ids[1], {"status": "blocked"}),
                            (self.ids[1], {"scope": ["area1/", "area2/"]}), (self.ids[1], {"scope": ["unrelated"]}),
                            (self.ids[1], {"depends_on": [self.ids[0]]}), (self.ids[1], {"lane_branch": "foreman/lane3"})):
            with self.subTest(tid=tid, change=change):
                original = c.find_brief(self.p, tid)
                modified = original.copy()
                modified.meta.update(change)
                c.save_brief(self.p, modified)
                with self.assertRaises(c.PolicyError):
                    train.batch_union_ready(*self.args, expected)
                c.save_brief(self.p, original)
        for tid in (self.host, self.ids[1]):
            original = c.find_brief(self.p, tid)
            modified = original.copy()
            modified.add_ac("another requirement", "test -f something")
            c.save_brief(self.p, modified)
            with self.assertRaises(c.PolicyError):
                train.batch_union_ready(*self.args, expected)
            c.save_brief(self.p, original)
        self.assertEqual(train.batch_union_plan(*self.args)["fingerprint"], expected)
        self.assertEqual(self.gate_runs(), 0)

    def test_batch_union_rejects_dirty_lanes_and_movements_during_and_after_admission(self):
        from sampo import core as c, train
        self.batch()
        plan = train.batch_union_plan(*self.args)
        lane = c.find_brief(self.p, self.ids[1]).meta["lane"]
        path = os.path.join(lane, plan["paths"][self.ids[1]][0])
        with open(path, "a") as f:
            f.write("changed\n")
        with self.assertRaises(c.PolicyError):
            train.batch_union_ready(*self.args, plan["fingerprint"])
        self.git("restore", "--", "area2/change.txt", cwd=lane)
        holds = train._holds

        def move(*args, **kwargs):
            result = holds(*args, **kwargs)
            self.git("commit", "--allow-empty", "-qm", "same tree, new tip", cwd=lane)
            return result

        with mock.patch.object(train, "_holds", side_effect=move) as checked, self.assertRaises(c.PolicyError):
            train.batch_union_ready(*self.args, plan["fingerprint"])
        checked.assert_called_once()
        self.assertNotEqual(self.git("rev-parse", "HEAD", cwd=lane), plan["tips"][self.ids[1]])
        self.git("commit", "--allow-empty", "-qm", "different base")
        self.assertNotEqual(self.git("rev-parse", "HEAD"), plan["base"])
        with self.assertRaises(c.PolicyError):
            train.batch_union_ready(*self.args, plan["fingerprint"])
        self.assertEqual(self.gate_runs(), 0)

    def test_batch_union_train_admits_a_batch_by_the_one_ready_rule_and_reads_the_holds_once(self):  # T-15026
        from sampo import core as c, train
        self.batch()
        packet = train.batch_union_plan(*self.args)
        report = os.path.join(self.tmp, "fixture-review.md")
        with open(report, "w") as f:
            f.write(self.union_report(packet))
        union = packet, report, train._batch_report(packet, report)
        with mock.patch.object(train, "_holds", return_value=["", "held for a reason", ""]) as holds, \
                self.assertRaisesRegex(c.PolicyError, self.ids[1] + ": held for a reason"):
            train.train(self.p, self.args[1], self.ids, union=union)
        holds.assert_called_once()
        with mock.patch.object(train, "batch_union_ready", side_effect=c.PolicyError("not ready")) as ready, \
                self.assertRaisesRegex(c.PolicyError, "not ready"):
            train.train(self.p, self.args[1], self.ids, union=union)
        ready.assert_called_once()
        with self.assertRaisesRegex(c.PolicyError, "incomplete lane checks"):
            train.batch_union_ready(*self.args, packet["fingerprint"], {self.ids[0]: "", self.ids[2]: ""})
        self.assertEqual((self.gate_runs(), self.git("rev-parse", "HEAD")), (0, packet["base"]))

    def test_batch_union_fingerprint_cannot_replace_a_missing_member_review(self):
        from sampo import core as c, train
        self.batch(reviewed=False)
        plan = train.batch_union_plan(*self.args)
        with self.assertRaisesRegex(c.PolicyError, self.ids[1] + ".*review"):
            train.batch_union_ready(*self.args, plan["fingerprint"])
        self.assertEqual(self.git("rev-parse", "HEAD"), plan["base"])
        self.assertFalse(c.find_brief(self.p, self.ids[1]).meta.get("accepted_tip"))
        self.assertEqual(self.gate_runs(), 0)

    def test_batch_union_rechecks_new_red_checks_and_the_current_main_commit(self):
        from sampo import core as c, train
        self.batch()
        plan = train.batch_union_plan(*self.args)
        original = c.find_brief(self.p, self.ids[0])
        holds = train._holds

        def red_after_admission(*args, **kwargs):
            result = holds(*args, **kwargs)
            changed = original.copy()
            changed.meta.update(check_state="red", check_tip=plan["tips"][original.id])
            c.save_brief(self.p, changed)
            return result

        with mock.patch.object(train, "_holds", side_effect=red_after_admission), self.assertRaisesRegex(
                c.PolicyError, original.id + ".*check red"):
            train.batch_union_ready(*self.args, plan["fingerprint"])
        c.save_brief(self.p, original)
        self.assertEqual(train.batch_union_plan(*self.args), plan)
        self.git("commit", "--allow-empty", "-qm", "trunk advanced independently")
        self.assertNotEqual(self.git("rev-parse", "HEAD"), plan["base"])
        with self.assertRaises(c.PolicyError):
            train.batch_union_ready(*self.args, plan["fingerprint"])
        self.assertEqual(self.gate_runs(), 0)


class HunkResolve(unittest.TestCase):
    """T-5859: a train merge whose conflicts are small diff3 hunks takes a local model's hunks when the result parses, keeps
    every name either side binds and the lane's own tests pass on the merged tree; anything else aborts and parks."""
    MOD = "plugin/lib/sampo/thing.py"
    TEST = "plugin/tests/test_thing.py"
    OTHER = "plugin/tests/test_other.py"
    BASE = "def land(parked):\n    for tid, why in parked:\n        print(tid, why)\n    return parked\n\n\ndef other():\n    return 1\n"
    TRUNK = BASE.replace("        print(tid, why)\n", "        print(tid, why)\n    pilot_parks(parked)\n")
    LANE = BASE.replace("print(tid, why)", "mark_park(tid, why)")
    GOOD = "        mark_park(tid, why)\n    pilot_parks(parked)\n"
    STUB = {"name": "stub-local", "kind": "openai", "base_url": "http://127.0.0.1:9/v1", "model": "coder"}

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="hunk-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.wt = os.path.join(self.tmp, "wt")
        os.makedirs(self.wt)
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ[hunkmerge.ENV] = "on"
        self.p = types.SimpleNamespace(slug="fixture", dir=self.tmp, lane=None)
        self.run = hunkmerge.Run(self.p)
        self.route = self.enterContext(mock.patch("sampo.models.pilot_profile", return_value=self.STUB))
        self.call = self.enterContext(mock.patch("sampo.models.planner_reply",
                                                 return_value={"text": f"<merged>\n{self.GOOD}</merged>"}))
        self.linked = ("native", [self.TEST], [])
        self.git("init", "-q", "-b", "main")
        self.put(self.MOD, self.BASE)
        self.put(self.TEST, "x = 1\n")
        self.put("plugin/tests/run.py", "from pathlib import Path\nimport sys\n"
                 "assert 'mark_park(tid, why)\\n    pilot_parks(parked)' in Path('plugin/lib/sampo/thing.py').read_text()\n"
                 "assert all(t.stem in sys.argv for t in Path('plugin/tests').glob('test_*.py'))\n"
                 "print('Ran 1 test in 0.1s\\nOK')\n")
        self.base = self.commit("base")
        self.run.base = self.base
        self.b = types.SimpleNamespace(id="T-1", title="Mark the parks")
        self.log, self.kept = [], {}
        self.head = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.wt, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def put(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.wt, rel)), exist_ok=True)
        with open(os.path.join(self.wt, rel), "w") as f:
            f.write(text)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-qm", msg)
        return self.git("rev-parse", "HEAD")

    def clash(self, trunk=None, lane=None, mod=None, extra=None):
        """Trunk and a lane branch off the base each change `mod`: the lane's tip, with trunk checked out."""
        mod = mod or self.MOD
        self.git("checkout", "-q", "-b", "lane")
        self.put(mod, self.LANE if lane is None else lane)
        for rel, text in (extra or {}).items():
            self.put(rel, text)
        tip = self.commit("lane")
        self.git("checkout", "-q", "main")
        self.put(mod, self.TRUNK if trunk is None else trunk)
        self.commit("trunk")
        self.head = self.git("rev-parse", "HEAD")
        return tip

    def merge(self, tip, *, prove=True, active=True):
        def select(project, **kw):
            native = getattr(self, "native", {f: [os.path.basename(f)[:-3]] for f in self.linked[1]})
            kw.get("builder_selectors", {}).update(native)
            return self.linked
        with mock.patch.object(train, "_lease_clashed", return_value=False), \
                mock.patch.object(cli, "affected", side_effect=select) as self.proof, \
                mock.patch.object(train, "cpu_env", return_value=os.environ.copy()), \
                mock.patch.object(c, "wait_for_load"):
            result = train._merge_in(self.wt, self.b, tip, self.log, self.kept, {}, self.p, prove=prove,
                                     hunks=self.run if active else None)
        if result is None:
            self.assertEqual(self.git("rev-parse", "HEAD"), self.head, self.log)
            self.assertEqual(self.git("status", "--porcelain"), "")
            self.assertEqual(self.kept, {})
        return result

    def test_hunk_resolve_takes_the_models_merged_lines_for_a_small_conflict(self):
        self.b.title = "Mark the parks " + "x" * hunkmerge.TITLE_MAX + "outside-title"
        tip = self.clash(extra={f"plugin/tests/test_more{i}.py": "other_file_only = 1\n" for i in range(6)})
        self.assertTrue(self.merge(tip), self.log)
        self.assertEqual(len(self.git("rev-list", "--parents", "-n1", "HEAD").split()), 3)
        self.assertIn(self.GOOD, self.git("show", f"HEAD:{self.MOD}"))
        self.assertEqual(self.kept, {"T-1" + train.MODEL_KEY: [self.MOD]})
        self.assertIn("local model", self.git("log", "-1", "--format=%B"))
        self.assertEqual(self.proof.call_args.kwargs["only"], [self.MOD])
        self.assertEqual(self.call.call_args.kwargs["tasks"], ["T-1"])
        self.assertEqual(self.call.call_args.kwargs["feature"], "fix")
        route, messages = self.call.call_args.args
        self.assertEqual(route, self.STUB)
        self.assertEqual(self.call.call_args.kwargs["role"], "fix")
        self.assertEqual([m["role"] for m in messages], ["system", "user"])
        self.assertEqual(messages[0]["content"], hunkmerge.SYSTEM)
        question = messages[1]["content"]
        for included in (self.MOD, "Mark the parks", "pilot_parks", "mark_park", "print(tid, why)"):
            self.assertIn(included, question)
        self.assertNotIn("outside-title", question)
        self.assertNotIn("other_file_only", question)

    def test_hunk_resolve_declines_incomplete_and_red_proof(self):
        tip = self.clash()
        for code, out in [(0, ""), (0, "Ran 0 tests in 0.0s\nOK"), (0, "Ran 1 test in 1s\nOK (skipped=1)"),
                          (0, "Ran 3 tests in 1s\nOK\npartial"), (1, "Ran 1 test in 0.1s\nFAILED")]:
            with self.subTest(out=out), mock.patch.object(c, "run_command", return_value=(code, out)):
                self.assertIsNone(self.merge(tip))
        self.assertEqual(self.call.call_count, 1, "the proposal, never its proof, is reused")
        self.assertTrue(self.merge(tip), self.log)

    def test_hunk_resolve_declines_a_changed_tree_and_missing_linked_tests(self):
        tip = self.clash()
        self.linked = (None, [], [])
        self.assertIsNone(self.merge(tip))
        self.linked = ("native", [self.TEST], [])
        def rewrite(*args, **kwargs):
            self.put(self.MOD, "replaced = 1")
            return 0, "Ran 1 test in 0.1s\nOK"
        with mock.patch.object(c, "run_command", side_effect=rewrite):
            self.assertIsNone(self.merge(tip))

    def test_hunk_resolve_switch_survives_core_startup_and_stays_opt_in(self):
        public, legacy = "SAMPO_HUNK_RESOLVER", "FOREMAN_HUNK_RESOLVER"
        self.assertEqual(hunkmerge.ENV, public)
        for env, on in (({public: "on"}, True), ({legacy: " ON "}, True), ({}, False),
                        ({legacy: "on", public: "off"}, False), ({legacy: "on", public: ""}, False),
                        ({legacy: "off", public: "on"}, True), ({legacy: "typo"}, False)):
            for startup in (False, True):
                with self.subTest(env=env, startup=startup), mock.patch.dict(os.environ):
                    os.environ.pop(public, None)
                    os.environ.pop(legacy, None)
                    os.environ.update(env)
                    if startup:
                        c.mirror_env(os.environ)
                        self.assertNotIn(public, os.environ)
                    self.route.reset_mock()
                    self.assertEqual(hunkmerge.profile(), self.STUB if on else None)
                    if on:
                        self.route.assert_called_once_with("fix")
                    else:
                        self.route.assert_not_called()
        self.call.assert_not_called()

    def test_hunk_resolve_off_no_profile_claude_force_and_non_train_never_dispatch(self):
        tip = self.clash()
        for switch in ("off", "", "typo"):
            with mock.patch.dict(os.environ, {hunkmerge.ENV: switch}):
                self.assertIsNone(self.merge(tip))
        self.assertIsNone(self.merge(tip, prove=False))
        self.assertIsNone(self.merge(tip, active=False))
        self.route.return_value = None
        self.assertIsNone(self.merge(tip))
        self.route.return_value = dict(self.STUB, model="router/anthropic.claude-test")
        self.assertIsNone(self.merge(tip))
        self.call.assert_not_called()

    def test_hunk_resolve_declines_an_unavailable_box_once_for_the_train(self):
        tip = self.clash()
        self.call.side_effect = TimeoutError("private contents")
        self.assertIsNone(self.merge(tip))
        self.assertIsNone(self.merge(tip))
        self.assertEqual(self.call.call_count, 1)
        self.assertNotIn("private contents", repr(self.log))

    def test_hunk_resolve_declines_marker_loss_indent_and_extra_lines(self):
        tip = self.clash()
        for text in ("<<<<<<< ours\n", self.GOOD.lstrip(), self.GOOD + "    unknown()\n",
                     "    pilot_parks(parked)\n", self.GOOD * 2):
            self.run = hunkmerge.Run(self.p)
            self.run.base = self.base
            self.call.return_value = {"text": f"<merged>\n{text}</merged>"}
            self.assertIsNone(self.merge(tip))
            self.proof.assert_not_called()

    def test_hunk_resolve_declines_duplicate_bindings(self):
        tip = self.clash("value = 1\n", "value = 2\n")
        self.call.return_value = {"text": "<merged>\nvalue = 1\nvalue = 2\n</merged>"}
        self.assertIsNone(self.merge(tip))
        self.assertEqual(self.call.call_count, 1)
        self.proof.assert_not_called()

    def test_hunk_resolve_declines_expired_and_oversize_requests_without_dispatch(self):
        tip = self.clash()
        self.run.left = 0
        self.assertIsNone(self.merge(tip))
        self.run = hunkmerge.Run(self.p)
        self.run.base = self.base
        with mock.patch.object(hunkmerge, "BLOB_MAX", 5):
            self.assertIsNone(self.merge(tip))
        self.call.assert_not_called()

    def test_hunk_resolve_declines_ambiguous_line_order_and_literal_change(self):
        seg = ("hunk", [b"a('x  y')\n", b"b()\n"], [], [b"c()\n"])
        for body in ("b()\na('x  y')\nc()", "a('x y')\nb()\nc()"):
            with self.assertRaises(ValueError):
                hunkmerge.replacement(seg, "<merged>\n" + body + "\n</merged>")

    def test_hunk_resolve_retains_lease_and_addition_holds(self):
        tip = self.clash()
        with mock.patch.object(train, "_addition_hold", return_value="lost"):
            self.assertIsNone(self.merge(tip))
        with mock.patch.object(train, "_lease_clashed", return_value=True):
            self.assertIsNone(train._merge_in(self.wt, self.b, tip, self.log, {}, p=self.p, hunks=self.run))
        self.assertEqual(self.call.call_count, 1)

    def test_hunk_resolve_declines_unreachable_return_and_parse_only_results(self):
        for data in (b"def f():\n    return 1\n    return 2\n", b"x = 1\nglobal x\n"):
            with self.assertRaises((SyntaxError, ValueError)):
                hunkmerge.bindings(data)

    def test_hunk_resolve_declines_a_deferred_or_missing_driver_test(self):
        tip = self.clash()
        self.linked = ("native", [self.TEST, self.OTHER], [])
        with mock.patch.object(train, "_driver_unions", return_value=["plugin/lib/sampo/other.py"]):
            self.assertIsNone(self.merge(tip))
            self.assertIn("plugin/lib/sampo/other.py", self.proof.call_args.kwargs["only"])

    def test_hunk_resolve_declines_a_red_module(self):
        tip = self.clash(extra={self.OTHER: "x = 1\n"})
        self.linked = ("native", [self.TEST, self.OTHER], [])
        with mock.patch.object(c, "run_command", return_value=(1, "Ran 1 test in 0.23s\nFAILED")) as check:
            self.assertIsNone(self.merge(tip))
            self.assertIn("test_other", check.call_args.args[1])

    def test_hunk_resolve_keeps_existing_side_first_for_a_shared_receiver(self):
        for mine, lane in (("log.append(1)", "log.append(2)"), ("registry.add(a)", "registry.add(b)"),
                           ("send(queue)", "drain(queue)")):
            left, right = (mine + "\n").encode(), (lane + "\n").encode()
            seg = ("hunk", [left], [], [right])
            with self.subTest(mine=mine):
                ordered = f"<merged>\n{mine}\n{lane}\n</merged>"
                self.assertEqual(hunkmerge.replacement(seg, ordered), left + right)
                with self.assertRaises(ValueError):
                    hunkmerge.replacement(seg, f"<merged>\n{lane}\n{mine}\n</merged>")

    def test_hunk_resolve_declines_dependencies_in_either_order(self):
        for left, right in [("x = 1", "y = x + 1"), ("x += 1", "x = 3"),
                            ("    x = 1", "    use(x)"), ("import os as lib", "p = lib.name"),
                            ("def f(): pass", "f()"), ("del x", "use(x)"),
                            ("item.value = 2", "read(item.value)"), ("x = (", "value)")]:
            first, second = left + "\n", right + "\n"
            for a, b in [(first, second), (second, first)]:
                seg = ("hunk", [a.encode()], [], [b.encode()])
                for text in (a + b, b + a):
                    with self.subTest(text=text), self.assertRaises(ValueError):
                        hunkmerge.replacement(seg, "<merged>\n" + text + "</merged>")

    def test_hunk_resolve_rejects_deletion_when_the_other_parent_kept_the_line(self):
        old, new = b"before()\n", b"added()\n"
        for ours, lane in [([old, new], []), ([], [old, new])]:
            with self.assertRaises(ValueError):
                hunkmerge.replacement(("hunk", ours, [old], lane), "<merged>\nadded()\n</merged>")

    def test_hunk_resolve_declines_interleaved_edits_even_if_each_parent_is_a_subsequence(self):
        ours = [b"init()\n", b"apply()\n"]
        lane = [b"begin()\n", b"end()\n"]
        seg = ("hunk", ours, [], lane)
        for block in (ours + lane, lane + ours):
            text = b"".join(block)
            self.assertEqual(hunkmerge.replacement(seg, "<merged>\n" + text.decode() + "</merged>"), text)
        for block in ([ours[0], *lane, ours[1]], [lane[0], ours[0], lane[1], ours[1]]):
            with self.assertRaises(ValueError):
                hunkmerge.replacement(seg, "<merged>\n" + b"".join(block).decode() + "</merged>")

    def test_hunk_resolve_test_only_conflict_requires_links_for_the_whole_lane(self):
        other = "plugin/lib/sampo/other.py"
        tip = self.clash(extra={other: "another = 1\n", self.TEST: "updated = 1\n"})
        with mock.patch.object(cli, "affected", return_value=(None, [], [])) as linked, \
                mock.patch.object(train, "cpu_env", return_value={}), mock.patch.object(c, "wait_for_load"), \
                mock.patch.object(c, "run_command", return_value=(0, "Ran 1 test in 1s\nOK")) as check:
            self.assertFalse(train._model_tests(self.p, self.wt, self.head, tip, [self.TEST], time.monotonic() + 30))
        self.assertEqual(linked.call_args.kwargs["only"], sorted([self.MOD, other]))
        check.assert_not_called()

    def test_hunk_resolve_rebuilds_prove_nonconflicting_library_edits_without_reasking(self):
        other = "plugin/lib/sampo/other.py"
        tip = self.clash(extra={other: "another = 1\n", self.OTHER: "updated = 1\n"})
        self.linked = ("native", [self.TEST, self.OTHER], [])
        for _ in range(2):
            self.assertTrue(self.merge(tip), self.log)
            self.assertEqual(self.proof.call_args.kwargs["only"], sorted([self.MOD, other]))
            self.git("reset", "-q", "--hard", self.head)
        self.assertEqual(self.call.call_count, 1)


    def test_hunk_resolve_preserves_native_sweep_classes_and_requires_a_real_link(self):
        tip = self.clash()
        self.native = {}
        for name in c.REPO_SWEEP:
            path = "plugin/tests/" + name.split(".")[0] + ".py"
            self.native.setdefault(path, []).append(name)
            if not os.path.exists(os.path.join(self.wt, path)):
                self.put(path, "value = 1\n")
        self.head = self.commit("sweep")
        self.linked = ("native", list(self.native), [])
        with mock.patch.object(c, "run_command", return_value=(0, "Ran 4 tests in 1s\nOK")) as run:
            self.assertIsNone(self.merge(tip))
            run.assert_not_called()
            self.linked[1].append(self.TEST)
            for broken in (None, [], ["test_thing;other"], ["test_else"]):
                self.native[self.TEST] = broken
                self.assertIsNone(self.merge(tip))
                run.assert_not_called()
            self.native[self.TEST] = ["test_thing::Proof"]
            self.assertTrue(self.merge(tip), self.log)
            selectors = run.call_args.args[1].split()
            for name in c.REPO_SWEEP:
                self.assertIn(name, selectors)
                self.assertNotIn(name.split(".")[0], selectors)
            self.assertIn("test_thing", selectors)

    def test_hunk_resolve_refuses_a_trunk_clash_with_or_without_a_clean_peer(self):
        tip = self.clash()
        self.run.base = self.head
        self.assertIsNone(self.merge(tip))
        self.put("peer.txt", "clean\n")
        self.head = self.commit("unrelated peer")
        self.assertIsNone(self.merge(tip))
        self.call.assert_not_called()

    def test_hunk_resolve_cannot_drop_a_table_entry(self):
        for text in ("d = {1: 'x', True: 'y'}", "d = {'a': 1, 'a': 2}", "v = ['a'\n'b']"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                hunkmerge.bindings(text.encode())

    def test_hunk_resolve_rechecks_review_on_publication(self):
        from sampo import lanes
        with mock.patch.object(lanes, "review_hold_now", return_value="changes requested") as fresh:
            train._model_reviews(self.p, [(self.b, self.head)], {"T-1": self.head}, {})
            fresh.assert_not_called()
            with self.assertRaisesRegex(c.PolicyError, "changes requested"):
                train._model_reviews(self.p, [(self.b, self.head)], {"T-1": self.head},
                                     {"T-1" + train.MODEL_KEY: [self.MOD]})
            fresh.assert_called_once_with(self.p, self.b, self.head)

    def test_hunk_resolve_a_later_lane_invalidates_proof_on_the_intermediate_tip(self):
        tip = self.clash()
        self.assertTrue(self.merge(tip), self.log)
        merged = self.git("rev-parse", "HEAD")
        self.put("plugin/lib/sampo/helper.py", "changed = True\n")
        later = self.commit("later dependency")
        with mock.patch.object(train, "_model_tests", return_value=False) as proof:
            train._model_final(self.run, self.wt, [(self.b, merged)], self.kept, merged)
            proof.assert_not_called()
            with self.assertRaises(c.PolicyError):
                train._model_final(self.run, self.wt, [(self.b, merged)], self.kept, later)
            self.assertEqual(proof.call_args.args[2:4], (self.base, later))


class BorrowedGreen(unittest.TestCase):  # F10 (T-4460): a lane above's green never stands for a lane below it
    def test_no_lane_takes_the_green_of_a_lane_above_it(self):
        from sampo import train
        for name in ("_take_stacked", "_stacked_scan", "_stacked_green"):
            self.assertFalse(hasattr(train, name), f"{name}: a green proves its own lane's tree, not a lane below it")


class CleanAtTip(unittest.TestCase):  # T-14240: _clean_at_tip unmocked, on a real lane worktree
    """A green speaks for a lane's tip only when its worktree is clean and sits at that tip (the criteria ran there)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="clean-at-tip-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.main = os.path.join(self.tmp, "main")
        os.makedirs(self.main)
        self.git(self.main, "init", "-q", "-b", "main")
        self.write(self.main, "a.txt", "one\n")
        self.git(self.main, "add", "a.txt")
        self.git(self.main, "commit", "-q", "-m", "base")
        self.wt = os.path.join(self.tmp, "lane")
        self.git(self.main, "worktree", "add", "-q", "-b", "foreman/T-14240", self.wt)
        self.write(self.wt, "a.txt", "two\n")
        self.git(self.wt, "commit", "-q", "-am", "T-14240 the change")
        self.tip = self.git(self.wt, "rev-parse", "HEAD").stdout.strip()
        self.b = types.SimpleNamespace(id="T-14240", meta={"lane": self.wt, "lane_branch": "foreman/T-14240"})

    @staticmethod
    def git(cwd, *args):
        return subprocess.run(["git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "-C", cwd, *args],
                              check=True, capture_output=True, text=True)

    @staticmethod
    def write(root, name, text):
        with open(os.path.join(root, name), "w", encoding="utf-8") as f:
            f.write(text)

    def clean(self):
        return train._clean_at_tip(self.main, self.b, self.tip)

    def test_a_clean_lane_at_its_tip_is_clean(self):
        self.assertTrue(self.clean())

    def test_a_modified_tracked_file_is_not_clean(self):
        self.write(self.wt, "a.txt", "three\n")
        self.assertFalse(self.clean())

    def test_an_untracked_file_is_not_clean(self):  # only the porcelain status sees it: the lane tree ignores untracked files
        self.write(self.wt, "new.txt", "x\n")
        self.assertFalse(self.clean())

    def test_a_moved_head_is_not_clean(self):
        self.write(self.wt, "a.txt", "four\n")
        self.git(self.wt, "commit", "-q", "-am", "T-14240 more")
        self.assertFalse(self.clean(), "the tip moved past the one that was green")

    def test_a_missing_worktree_is_not_clean(self):
        shutil.rmtree(self.wt)
        self.assertFalse(self.clean())

    def test_a_status_git_could_not_read_is_not_clean(self):  # T-8253: its output is empty too
        real = train._git
        with mock.patch.object(train, "_git", side_effect=lambda path, *a, **k: subprocess.CompletedProcess(a, 128, "", "fatal")
                               if a[0] == "status" else real(path, *a, **k)):
            self.assertFalse(self.clean())

    def test_a_tip_with_no_readable_tree_is_not_clean(self):  # an unknown tip over a broken worktree
        self.tip = "0" * 40
        os.remove(os.path.join(self.wt, ".git"))
        self.assertFalse(self.clean())

    def test_a_lane_whose_tip_holds_no_file_is_clean_until_one_appears(self):  # git's empty tree is a tree like any other
        self.git(self.wt, "rm", "-q", "a.txt")
        self.git(self.wt, "commit", "-q", "-m", "T-14240 remove all")
        self.tip = self.git(self.wt, "rev-parse", "HEAD").stdout.strip()
        os.makedirs(self.wt, exist_ok=True)  # git rm may drop the emptied folder
        self.assertTrue(self.clean())
        self.write(self.wt, "a.txt", "back\n")
        self.assertFalse(self.clean())


class SpeculativeShadow(unittest.TestCase):  # T-12194: the shadow gate's ghost ref and its abort on a red parent; it lands nothing
    def git(self, cwd, *args):
        return subprocess.run(["git", "-C", cwd, "-c", "user.email=t@t", "-c", "user.name=t", *args],
                              capture_output=True, text=True, check=True).stdout

    def repo(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        main = os.path.join(root, "main")
        os.makedirs(main)
        self.git(main, "init", "-q", "-b", "main")
        with open(os.path.join(main, "base.txt"), "w") as f:
            f.write("base\n")
        self.git(main, "add", "-A")
        self.git(main, "commit", "-qm", "base")
        self.git(main, "checkout", "-q", "-b", "foreman/T-5")
        with open(os.path.join(main, "T-5.txt"), "w") as f:
            f.write("lane\n")
        self.git(main, "add", "-A")
        self.git(main, "commit", "-qm", "T-5")
        self.git(main, "checkout", "-q", "main")
        tip = self.git(main, "rev-parse", "HEAD").strip()
        return types.SimpleNamespace(dir=os.path.join(root, "state")), main, tip

    def refs(self, main):
        return self.git(main, "for-each-ref", "--format=%(refname)").split()

    def test_ghost_ref_never_trunk(self):
        self.assertEqual(train.ghost_ref("T-5"), "refs/sampo-ghost/T-5")
        for bad in ("main", "refs/heads/main", "trunk", "", None, "T-5/../main"):
            with self.subTest(tid=bad), self.assertRaises(c.PolicyError):
                train.ghost_ref(bad)
        p, main, tip = self.repo()
        b = types.SimpleNamespace(id="T-5")
        with mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            rec = train.speculate(p, main, tip, True, b, "foreman/T-5", ["test -f T-5.txt"])
        self.assertEqual((rec["green"], rec["ref"], rec["aborted"]), (True, "refs/sampo-ghost/T-5", None))
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.kwargs.get("origin"), "probe")
        self.assertEqual(self.git(main, "rev-parse", "refs/heads/main").strip(), tip)  # trunk did not move
        self.assertEqual(self.refs(main), ["refs/heads/foreman/T-5", "refs/heads/main"])  # the ghost ref is gone
        self.assertFalse(os.path.exists(os.path.join(p.dir, "train", "spec", "T-5")))

    def test_speculative_abort_on_parent_red(self):
        p, main, tip = self.repo()
        b = types.SimpleNamespace(id="T-5")
        with mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            rec = train.speculate(p, main, tip, False, b, "foreman/T-5", ["true"])
            self.assertEqual((rec["aborted"], rec["green"]), ("parent red", None))
            self.assertEqual(run.call_count, 0)  # a red parent: no check of the child runs at all
            rec = train.speculate(p, main, tip, True, b, "foreman/T-5", ["true", "true"], poll=lambda: True)
            self.assertEqual((rec["aborted"], run.call_count), ("parent red", 0))  # red before the first check
        self.assertEqual(self.refs(main), ["refs/heads/foreman/T-5", "refs/heads/main"])
        self.assertEqual(self.git(main, "rev-parse", "refs/heads/main").strip(), tip)

    def test_a_merge_git_could_not_make_is_no_verdict_and_a_conflict_is_a_red(self):
        p, main, tip = self.repo()
        b = types.SimpleNamespace(id="T-5")
        rec = train.speculate(p, main, tip, True, b, "foreman/gone", ["true"])
        self.assertIsNone(rec["green"])
        self.assertRegex(rec["why"], r"^git could not merge it \(exit \d+: .*not something we can merge")
        with open(os.path.join(main, "T-5.txt"), "w") as f:
            f.write("trunk\n")
        self.git(main, "add", "-A")
        self.git(main, "commit", "-qm", "the same file")
        rec = train.speculate(p, main, self.git(main, "rev-parse", "HEAD").strip(), True, b, "foreman/T-5", ["true"])
        self.assertEqual((rec["green"], rec["why"]), (False, "merge conflict"))

    def test_a_shadow_verdict_is_paired_only_with_a_real_one_of_the_same_commit(self):
        _, main, base = self.repo()
        lane = self.git(main, "rev-parse", "foreman/T-5").strip()
        self.git(main, "merge", "-q", "--no-ff", "-m", "Merge T-5", "foreman/T-5")
        merge = self.git(main, "rev-parse", "HEAD").strip()
        shadow = lambda green, commit=lane: {"event": "spec_shadow", "data": {"tid": "T-5", "green": green, "lane": commit}}  # noqa: E731
        landed = {"event": "lane_landed", "task": "T-5", "data": {"base": base, "tip": merge, "tasks": ["T-5"]}}
        red = {"event": "lane_train_red", "task": "T-5", "data": {"merge": merge}}
        for rows, want in (([shadow(True), landed], [True, True]), ([shadow(True), red], [True, False]),
                           ([shadow(False), red], [False, False]),
                           ([shadow(True, base), landed], None),  # the lane got a new commit after its shadow
                           ([shadow(True), {**red, "data": {}}, landed], None),  # an unplaced red ends the wait
                           ([shadow(None), landed], None)):
            with self.subTest(rows=rows), mock.patch.object(c, "ledger_events", return_value=rows):
                got = train.spec_history(None, main)
                self.assertEqual([[r["shadow"], r["real"]] for r in got], [want] if want else [])

    def test_shadow_is_off_unless_the_flag_is_one(self):
        env = {k: v for k, v in os.environ.items() if k not in ("SAMPO_SPEC_GATES", "FOREMAN_SPEC_GATES")}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertFalse(train.spec_enabled())
            os.environ["SAMPO_SPEC_GATES"] = "0"
            self.assertFalse(train.spec_enabled())
            os.environ["SAMPO_SPEC_GATES"] = "1"
            self.assertTrue(train.spec_enabled())


class CodeStampLandWatch(unittest.TestCase):  # T-6968: the land's watch and core.code_changed read one stamp
    def test_the_land_stamp_is_core_s_stamp_of_the_modules(self):
        stamp = train._code_stamp()
        self.assertTrue(stamp)
        self.assertTrue(all(path.endswith(".py") for path, _ in stamp), "the folder's own key is left out")
        folder = os.path.join(c.PLUGIN_ROOT, "lib", "sampo")
        self.assertEqual(dict(stamp), {k: v for k, v in c.code_stamp(folder).items() if k.endswith(".py")})

    def test_a_loop_unit_boundary_restarts_on_new_code(self):
        watch = train.CodeWatch(stamp=(("gone.py", 1, 1, 1),))  # a stamp no longer on disk: the code changed
        calls = []
        env = {k: v for k, v in os.environ.items() if k not in ("SAMPO_NO_REEXEC", "FOREMAN_NO_REEXEC")}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertTrue(train.reexec_on_new_code(watch, execv=lambda exe, argv: calls.append((exe, argv))))
        self.assertEqual(calls[0][0], sys.executable)



class ShapeCutCause(unittest.TestCase):  # T-14833: a cut repo-shape run names its own cause, not the wall limit
    def run_cut(self, code, rec, out="", wall=7):
        with mock.patch.object(train.c, "run_command", return_value=(code, out)), \
                mock.patch.object(train.c, "run_record", return_value=rec), \
                mock.patch.object(train.c, "new_run_id", return_value="rid"), \
                mock.patch.object(train.c, "repo_shape_cmd", return_value="python3 plugin/tests/run.py test_x"):
            return train._shape_run("wt", wall, "test_x.X", priority=True)

    def test_a_wall_timeout_names_the_wall_limit(self):
        self.assertEqual(self.run_cut(124, None), ("cut", "the run hit its wall limit of 7 s"))

    def test_classes_left_not_run_name_their_count_not_the_wall(self):
        self.assertEqual(self.run_cut(1, {"not_run": ["test_x.A"], "n_not_run": 3}), ("cut", "3 classes were not run"))

    def test_a_run_that_named_no_failing_class_names_its_exit_code(self):
        got = self.run_cut(1, None, out="boom")
        self.assertEqual(got, ("cut", "exit 1 with no failing class in the record"))
        verdict = train.ShapeVerdict(*got)
        self.assertIn("exit 1 with no failing class", verdict.why)
        self.assertNotIn("wall limit", verdict.why)

if __name__ == "__main__":
    unittest.main()
