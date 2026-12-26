"""T-4892: a lane's check is selected wide (1,100-1,950 classes for a one-function edit to a hub), so under load its run
was cut at its deadline, started once more, then held as 'cut off twice' until someone reran it by hand, although
run.py caches green classes and each try runs only what is left. A try that ran classes goes on; a try that ran none,
or the wall budget over all tries, still holds it. Each try's deadline is sized from the selection's recorded class
seconds over the CPU slots, never under the fixed limit. The detached start is replaced as in test_accept_check."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/cli.py plugin/tests/run.py
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

from test_accept_check import AcceptCase, stub

from sampo import cli
from sampo import core as c
from sampo import train

import run as runpy


def cut(classes, not_run):
    """A check stopped at its deadline whose run record says how many classes it had and how many it never reached."""
    return stub(124, cut_off=True, progress={"classes": classes, "not_run": not_run})


class Progress(AcceptCase):
    def test_a_try_that_ran_classes_is_started_again(self):
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, cut(1100, 900))
        self.child(tid, 1, cut(900, 400), tries=2)  # past the old two tries: it still ran 500 classes
        self.assertEqual([s["tries"] for s in self.spawned], [1, 2, 3])
        self.assertEqual(self.meta_of(tid)["check_state"], "running")

    def test_a_try_that_ran_no_class_holds_the_lane_as_cut_off(self):
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, cut(1100, 900))
        self.child(tid, 1, cut(900, 900), tries=2)
        self.assertEqual(len(self.spawned), 2)
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")
        # held, not retried by the check itself; an explicit accept starts it again (T-4404, test_accept_restart)
        self.assertIn("cut off or ended without a result twice", train._check_hold(self.brief(tid), self.tip(1), self.repo))

    def test_later_tries_name_their_count(self):
        tid = self.a_lane(1)
        self.accept(tid)
        for n, (k, left) in enumerate(((1100, 900), (900, 500), (500, 500)), 1):
            self.child(tid, 1, cut(k, left), tries=n)
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")
        self.assertIn("cut off or ended without a result 3x", train._check_hold(self.brief(tid), self.tip(1), self.repo))

    def test_the_wall_budget_over_all_tries_still_holds_it(self):
        tid = self.a_lane(1)
        self.accept(tid)
        cli.mutate(self.p, tid, lambda b: b.meta.update(check_first=round(time.time() - train.CHECK_WALL_S - 60)),
                   "check", {})
        self.child(tid, 1, cut(1100, 900), tries=2)
        self.assertEqual(len(self.spawned), 1)
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")

    def test_a_cut_without_a_progress_record_keeps_todays_two_tries(self):
        tid = self.a_lane(1)
        self.accept(tid)
        self.child(tid, 1, stub(124, cut_off=True))
        self.child(tid, 1, stub(124, cut_off=True), tries=2)
        self.assertEqual(len(self.spawned), 2)
        self.assertEqual(self.meta_of(tid)["check_state"], "cut_off")

    def test_the_first_try_stamps_when_the_tries_began(self):
        tid = self.a_lane(1)
        before = time.time()
        self.accept(tid)
        first = float(self.meta_of(tid)["check_first"])
        self.child(tid, 1, cut(1100, 900))
        self.assertGreaterEqual(first, before - 1)
        self.assertEqual(float(self.meta_of(tid)["check_first"]), first, "a retry keeps the first try's start")


class SizedDeadline(unittest.TestCase):
    def test_run_py_estimates_a_selection_from_its_recorded_class_seconds(self):
        times = {"test_a.One": 30.0, "test_a.Two": 10.0, "test_b.Three": 60.0, "test_c.Four": 5.0}
        got = runpy.estimate(["test_a", "test_b"], times, slots=4)
        self.assertEqual(got["seconds"], 100.0)
        self.assertEqual(got["known"], 3)
        self.assertEqual(got["slots"], 4)
        self.assertEqual(runpy.estimate(["test_a.Two"], times, slots=4)["seconds"], 10.0)
        self.assertEqual(runpy.estimate(["test_zz"], times, slots=4)["known"], 0)

    def test_a_class_id_is_estimated_in_each_form_it_arrives_in(self):  # T-5588 review: parse gives "mod.Class."
        times = {"test_a.One": 30.0, "test_a.Two": 10.0, "test_a.Two.test_x": 4.0, "test_b.Three": 60.0}
        for name in ("test_a.Two.", "test_a::Two", "test_a.Two"):
            self.assertEqual(runpy.estimate([name], times, slots=4)["seconds"], 10.0, name)
        self.assertEqual(runpy.estimate(runpy.parse(["test_a::One", "test_b"]).names, times, slots=4),
                         {"seconds": 90.0, "known": 2, "slots": 4, "unknown": 0}, "the names as the command line parses them")
        self.assertEqual(runpy.estimate(["test_a.Tw."], times, slots=4)["known"], 0, "a prefix is no class")

    def test_run_py_answers_estimate_without_running_a_test(self):
        here = os.path.dirname(os.path.abspath(__file__))
        r = subprocess.run([sys.executable, os.path.join(here, "run.py"), "--estimate", "test_zz_no_such_module"],
                           capture_output=True, text=True, timeout=60, cwd=os.path.dirname(os.path.dirname(here)))
        self.assertEqual(r.returncode, 0, r.stderr[-400:])
        got = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual((got["seconds"], got["known"]), (0, 0))
        self.assertGreaterEqual(got["slots"], 1)

    def test_the_estimate_reads_each_plain_run_py_part_and_never_runs_one(self):
        """review: `cmd --estimate` under bash ran the first part of `A && B` for real; each plain part is asked alone"""
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "t"))
            ran = os.path.join(d, "ran")
            with open(os.path.join(d, "t", "run.py"), "w") as f:
                f.write("import json, sys\n"
                        "if sys.argv[1] != '--estimate':\n"
                        f"    open({ran!r}, 'a').write(' '.join(sys.argv[1:]) + '\\n'); sys.exit(0)\n"
                        "print(json.dumps({'seconds': 10.0 * len(sys.argv[2:]), 'known': len(sys.argv[2:]), 'slots': 4}))\n")
            py = sys.executable
            got = cli._estimate(d, f"{py} t/run.py test_a test_b && {py} t/run.py test_c.One", dict(os.environ))
            self.assertEqual(got, {"seconds": 30.0, "known": 3, "slots": 4})
            ids = cli._estimate(d, f"{py} t/run.py test_a::One test_b::Two test_c", dict(os.environ))
            self.assertEqual(ids, {"seconds": 30.0, "known": 3, "slots": 4}, "T-5588: the class ids --affected passes")
            for bad in ("test_a::", "test_a::One::x", "::One", "test_a:One", "test_a::One;x"):
                self.assertIsNone(cli._estimate(d, f"{py} t/run.py {bad}", dict(os.environ)), bad)
            self.assertIsNone(cli._estimate(d, f"{py} t/run.py -k x test_a", dict(os.environ)), "a flag: not asked")
            self.assertIsNone(cli._estimate(d, f"(cd sub && {py} t/run.py test_a)", dict(os.environ)))
            self.assertIsNone(cli._estimate(d, "pytest tests/", dict(os.environ)))
            self.assertFalse(os.path.exists(ran), "no part ran its tests")

    def test_progress_needs_both_class_counts(self):
        self.assertEqual(cli.progress_of({"classes": 9, "classes_not_run": 4}), {"classes": 9, "not_run": 4})
        self.assertIsNone(cli.progress_of({"classes": 9, "n_not_run": 4}), "a missing count is no progress")
        self.assertIsNone(cli.progress_of(None))

    def test_the_rerun_hint_doubles_the_deadline_it_really_had(self):
        self.assertIn("--timeout 6000", cli.deadline_line(600, 3000, None))
        self.assertIn("--timeout 1200", cli.deadline_line(600, 540, None))

    def test_deadline_detail_names_the_classes_still_running_and_the_slowest_finished(self):  # T-4253: a bare timeout named none
        rec = {"classes": 5, "classes_not_run": 2, "not_run": ["tests.test_b.B", "tests.test_c.C"],
               "failed": [{"class": "tests.test_a.A", "test": "", "first": "still running at the run's deadline (600s in): killed"}],
               "slow": [["test_d.D", 41.0], ["test_e.E", 12.0]]}
        line = cli.deadline_line(600, 600, rec)
        self.assertIn("still running: tests.test_a.A", line)
        self.assertIn("slowest finished: test_d.D 41s, test_e.E 12s", line)
        self.assertIn("not run: tests.test_b.B, tests.test_c.C", line)

    def test_the_limit_is_sized_from_the_estimate_never_under_the_fixed_one(self):
        need = {"seconds": 6000.0, "known": 1100, "slots": 8}  # a 1,100-class selection: 750 s of wall on 8 slots
        sized = cli.sized_limit(600.0, need)
        self.assertGreater(sized, 750.0, "a selection that needs more than the fixed limit gets more")
        self.assertEqual(cli.sized_limit(600.0, {"seconds": 40.0, "known": 4, "slots": 8}), 600.0)
        self.assertEqual(cli.sized_limit(600.0, None), 600.0)
        self.assertIsNone(cli.sized_limit(None, need), "no limit stays no limit")
        self.assertLessEqual(cli.sized_limit(600.0, {"seconds": 10 ** 7, "known": 9, "slots": 1}),
                             train.CHECK_WALL_S, "never past the wall the accept runner kills at")


class HoldProgress(unittest.TestCase):
    """T-4479: sampo check --hold wrote nothing until it exited; a builder waiting 25 minutes saw no line. Now one line
    per class as it finishes (run.py), and the command's output streams line by line to the caller as it arrives."""

    def test_hold_progress_one_line_per_finished_class(self):
        import concurrent.futures as cf
        import io
        done = []
        for _ in range(3):
            f = cf.Future()
            f.set_result(("x", 0, "passed", "", 2.0))
            done.append(f)
        pairs = [("test_a.One", done[0]), ("test_a.Two", done[1]), ("test_b.Three", done[2])]
        out = io.StringIO()
        runpy.progress_lines(pairs, lambda j: j.split(".")[0], out)
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), 2, lines)  # two classes: test_a (two jobs, one line) and test_b
        self.assertTrue(all(l.startswith("run.py: progress: ") for l in lines), lines)
        self.assertIn("2 of 2 classes finished", lines[-1])

    def test_a_long_split_reports_completed_jobs_without_claiming_a_class_or_a_verdict(self):
        import concurrent.futures as cf
        import io
        from unittest import mock
        pairs = []
        for i in range(6):
            job = f"test_page.Page.private_{i}"
            f = cf.Future()
            f.set_result((job, int(i == 1), "unpublished diagnostics", 1, 5.0))
            pairs.append((job, f))
        out = io.StringIO()
        with mock.patch.object(runpy.time, "monotonic", side_effect=[0, 5, 30, 31, 59, 61, 62]):
            runpy.progress_lines(pairs, lambda job: job.rsplit(".", 1)[0], out)
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), 3, lines)
        for line, completed in zip(lines[:-1], (2, 5)):
            self.assertTrue(line.startswith("run.py: progress: "))
            self.assertIn(f"{completed} of 6 jobs returned", line)
            self.assertNotIn("classes finished", line)
        self.assertIn("1 of 1 classes finished", lines[-1])
        self.assertIn("nonzero exit, verdict pending", lines[-1])
        for word in ("private_", "unpublished", "FAILED", "failed class:", "OK"):
            self.assertNotIn(word, out.getvalue())

    def _progress(self, results):
        import concurrent.futures as cf
        import io
        from unittest import mock
        pairs = []
        for result in results:
            future = cf.Future()
            future.set_result(result)
            pairs.append((result[0], future))
        out = io.StringIO()
        with mock.patch.object(cf, "as_completed", side_effect=iter), mock.patch.object(runpy, "ENDED", [15]):
            runpy.progress_lines(pairs, lambda job: ".".join(job.split(".")[:2]), out)
        self.assertEqual([f.result() for _, f in pairs], results)
        return out.getvalue().splitlines()

    def test_a_cancelled_queue_reports_one_stop_count_without_a_false_finish(self):
        results = [(f"test_queue.C{i}", 1, runpy.NOT_STARTED, 0, 0.0) for i in range(4472)]
        lines = self._progress(results)
        self.assertEqual(len(lines), 1)
        self.assertIn("0 of 4472 classes finished", lines[0])
        self.assertIn("4472 stopped", lines[0])
        self.assertNotIn("nonzero", lines[0])

    def test_split_stops_and_deferrals_stay_out_of_progress_in_either_order(self):
        results = [
            ("test_a.Ok", 0, "", 1, 0.1),
            ("test_a.Bad", 1, "private failure", 1, 1.0),
            ("test_a.Part.one", 0, "", 1, 0.1),
            ("test_a.Part.two", 1, runpy.ADMISSION_STOP, 0, 0.0),
            ("test_a.Part.three", 1, runpy.NOT_STARTED, 0, 0.0),
            ("test_a.Cut", -9, "run.py: test_a.Cut still running at the run's deadline (10s)\n", 0, 1.0),
            ("test_a.End", -9, "run.py: test_a.End still running when the run was ended from outside (SIGTERM)\n", 0, 1.0),
            ("test_a.Join.one", 0, runpy.DEFERRED, 0, 0.0),
            ("test_a.Join.two", 0, runpy.DEFERRED, 0, 0.0),
        ]
        for order in (results, results[::-1]):
            lines = self._progress(order)
            self.assertEqual(len(lines), 3)
            self.assertIn("2 of 6 classes finished", lines[-1])
            self.assertIn("3 stopped, 1 deferred", lines[-1])
            self.assertIn("nonzero exit, verdict pending", next(line for line in lines if "test_a.Bad" in line))
            self.assertNotIn("private", str(lines))

    def test_a_real_failure_in_a_stopped_split_remains_visible(self):
        lines = self._progress([("test_a.Part.one", 1, "private", 1, 1.0),
                                ("test_a.Part.two", 1, runpy.NOT_STARTED, 0, 0.0)])
        self.assertIn("test_a.Part", lines[0])
        self.assertIn("nonzero exit, verdict pending", lines[0])
        self.assertIn("0 of 1 classes finished", lines[-1])
        self.assertNotIn("private", str(lines))

    def test_hold_progress_echo_streams_each_line_and_keeps_the_output(self):
        from sampo import core
        got = []
        with tempfile.TemporaryDirectory() as d:
            code, out = core.run_command(d, "printf 'one\\n'; printf 'two\\n'", timeout=60, echo=got.append)
        self.assertEqual(code, 0)
        self.assertEqual(out, "one\ntwo\n")
        self.assertEqual(got, ["one\n", "two\n"])

    def test_slot_wait_spends_the_budget_but_the_message_names_the_full_deadline(self):
        from contextlib import nullcontext
        from unittest import mock

        for echoed in (False, True):
            with self.subTest(echoed=echoed), tempfile.TemporaryDirectory() as d:
                with mock.patch.object(c, "_command_slot", return_value=nullcontext((dict(os.environ), .15))):
                    code, out = c.run_command(d, "sleep 2", timeout=5, echo=(lambda line: None) if echoed else None)
                self.assertEqual(code, 124, out)
                self.assertIn("timed out after 5s", out)

    def test_streamed_timeouts_reap_the_child_and_close_the_output_pipe(self):
        from unittest import mock

        children = []
        spawn = subprocess.Popen

        def remember(*args, **kwargs):
            child = spawn(*args, **kwargs)
            children.append(child)
            return child

        with tempfile.TemporaryDirectory() as d, mock.patch.object(subprocess, "Popen", side_effect=remember):
            code, out = c._run_bash(d, "sleep 20", dict(os.environ), subprocess.DEVNULL,
                                    False, .2, None, 1, echo=lambda _: None)
        self.assertEqual(code, 124, out)
        self.assertIsNotNone(children[0].returncode, "the child still needs reaping")
        self.assertTrue(children[0].stdout.closed, "the reader owns the pipe until EOF")

    def test_hold_progress_echo_run_past_its_timeout_keeps_the_lines_read(self):
        from sampo import core
        got = []
        with tempfile.TemporaryDirectory() as d:
            code, out = core.run_command(d, "echo first; sleep 30", timeout=2, echo=got.append)
        self.assertEqual(code, 124)
        self.assertEqual(got, ["first\n"])
        self.assertIn("first", out)
        self.assertIn("timed out after 2s", out)

    def test_hold_progress_echo_run_whose_background_child_keeps_the_pipe_is_not_green(self):
        from sampo import core
        with tempfile.TemporaryDirectory() as d:
            code, out = core.run_command(d, "echo first; sleep 60 &", timeout=60, echo=lambda line: None)
        self.assertEqual(code, 124, "the output was cut short by a held pipe: never judged green")
        self.assertIn("first", out)
        self.assertIn("pipe stayed open", out)

    def test_hold_progress_passes_only_the_progress_lines_to_stderr(self):
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            cli._hold_progress("run.py: progress: 1 of 2 classes finished\n")
            cli._hold_progress("ordinary test output\n")
            cli._hold_progress("run.py: waiting for a CPU slot, 40 s so far\n")  # T-7828: what it waits on is said too
        self.assertEqual(err.getvalue(), "run.py: progress: 1 of 2 classes finished\n"
                                         "run.py: waiting for a CPU slot, 40 s so far\n")


class WholeWorkload(unittest.TestCase):
    def test_the_observed_cold_suite_fits_at_two_workers_even_without_a_times_file(self):
        names = {f"test_mod.C{i}" for i in range(4807)}
        self.assertGreaterEqual(runpy.whole_deadline(names, {}, 2, 480), 9604 * 1.49)
        self.assertEqual(runpy.whole_deadline({"test_a.One"}, {}, 2, 480), runpy.SHORT_RUN_S)
        self.assertEqual(runpy.whole_deadline({"test_a.A", "test_a.B", "test_a.C"}, {}, 2, 480), 3840)

    def test_a_whole_run_prices_known_work_once_and_keeps_an_upper_bound(self):
        names = {"test_a.A", "test_a.B", "test_a.C"}
        times = {"test_a.A": 5000, "test_a.A.one": 2400, "test_a.A.two": 2100, "test_a.B": 1000}
        self.assertEqual(runpy.whole_deadline(names, times, 1, 480), 9006)
        times["test_a.B"] = 10**8
        self.assertEqual(runpy.whole_deadline(names, times, 1, 480), 86400)


class ShortRunDeadline(unittest.TestCase):
    def test_short_run_deadline_stops_a_run_of_two_classes_near_100_s(self):  # T-4262: the Bash tool kills at 120 s
        self.assertEqual(runpy.default_deadline(1, 75), 100)
        self.assertEqual(runpy.default_deadline(2, 75), 100)
        self.assertEqual(runpy.default_deadline(0, 75), 100)
        self.assertEqual(runpy.default_deadline(3, 75), 600, "a bigger run keeps the 8-timer default, at least 600 s")
        self.assertEqual(runpy.default_deadline(3, 200), 1600)
        self.assertLess(runpy.SHORT_RUN_S, 120)

    def test_short_run_deadline_says_how_to_rerun_it_longer(self):
        self.assertEqual(runpy.rerun_hint(100), "run.py: rerun with --deadline 200 to let the classes it stopped finish (T-4262)\n")


if __name__ == "__main__":
    unittest.main()
