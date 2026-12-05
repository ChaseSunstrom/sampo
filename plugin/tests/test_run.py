"""T-0808: run.py takes test module names positionally, so fm check affected can hand it {names}."""
import atexit
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import run  # noqa: E402


_CACHE = tempfile.mkdtemp(prefix="run-test-cache-")  # T-4268: a run's record never lands in the real run-cache folder
atexit.register(shutil.rmtree, _CACHE, True)


def in_process(**env):
    """T-3572: env for run.main() called in this process: no fork server of its own (it would outlive the call until
    the class exits) and no FOREMAN_FORK_SERVER left behind for the class's later tests. T-4268: its own cache folder
    (run.main writes the run's record there)."""
    return mock.patch.dict(os.environ, {"FOREMAN_FORK_CLI": "0", "XDG_CACHE_HOME": _CACHE, **env})


def nested(args, seed=None, env=None):
    """T-3166: run.py as a child with its own times file (never the real one) and no test cache (T-3502: its runs
    differ by environment, not code); returns (result, the file's times after)."""
    import json
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.json")
        if seed is not None:
            with open(p, "w") as f:
                json.dump(seed, f)
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "run.py"), *args],
                           capture_output=True, text=True, timeout=300,
                           env=dict(os.environ, FM_TEST_TIMES=p, FOREMAN_NO_TEST_CACHE="1", XDG_CACHE_HOME=d,  # T-4268: its record too
                                    **(env or {})))
        return r, (json.load(open(p)) if os.path.exists(p) else None)


class NoCore(unittest.TestCase):
    def test_run_py_drops_core_dumps_for_itself_and_its_workers(self):  # T-3503
        import subprocess
        code = ("import sys, resource, run\nsys.argv = ['run.py', '-h']\n"
                "try:\n    run.main()\nexcept SystemExit:\n    pass\nprint(resource.getrlimit(resource.RLIMIT_CORE))")
        r = subprocess.run([sys.executable, "-c", code], cwd=os.path.dirname(__file__), capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=os.path.dirname(__file__)))
        self.assertEqual(r.stdout.strip().splitlines()[-1], "(0, 0)", r.stderr)


class Args(unittest.TestCase):
    def test_names_are_k_patterns(self):
        a = run.parse(["test_lanes", "-k", "Stop", "test_cli"])
        self.assertEqual((sorted(a.names), a.k), (["test_cli", "test_lanes"], ["Stop"]))
        self.assertEqual(run.parse([]).k, [])

    def test_paths_into_the_tests_dir_name_their_module(self):  # T-3428
        import io
        rel = os.path.relpath(run.HERE)
        for p in (f"{rel}/test_genesis.py", f"./{rel}/test_genesis.py", "test_genesis.py",
                  os.path.join(run.HERE, "test_genesis.py"), "test_genesis"):
            self.assertEqual(run.parse([p, "-k", "Memo"]).names, ["test_genesis"], p)
        for bad in ("/etc/passwd.py", "plugin/test_x.py", "../x/test_y.py", f"{rel}/other.py", f"{rel}/"):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()) as e:
                run.parse([bad])
            self.assertIn("not a test name", e.getvalue())

    def test_a_name_and_a_k_select_only_the_tests_matching_both(self):
        # T-1994: "run.py test_run -k shards" ran every test_run test (names and -k were unioned)
        hit = set()
        self.assertEqual(run.classes(["test_run.py"], ["shards"], hit, names=["test_run"]), ["test_run.Args"])
        self.assertEqual(hit, {"shards", "test_run"})
        self.assertEqual(run.classes(["test_run.py"], ["no_such_test"], set(), names=["test_run"]), [])
        self.assertGreater(len(run.classes(["test_run.py"], [], set(), names=["test_run"])), 1)  # a name alone: all

    def test_a_class_id_selects_only_that_class(self):  # T-5588: a module's every class ran for one class's change
        rel = os.path.relpath(run.HERE)
        for spec in ("test_run::Args", "test_run.py::Args", f"{rel}/test_run.py::Args"):
            names, hit = run.parse([spec]).names, set()
            self.assertEqual(run.classes(["test_run.py"], [], hit, names=names), ["test_run.Args"], spec)
            self.assertEqual(hit, set(names), "the name that matched is the one the 'no test matches' check reads")
        both = run.parse(["test_run::Args", "test_run::Load"]).names
        self.assertEqual(sorted(run.classes(["test_run.py"], [], set(), names=both)), ["test_run.Args", "test_run.Load"])
        mixed = run.parse(["test_run::Args", "test_genesis"]).names  # a bare module still selects all of its classes
        self.assertEqual({c for c in run.classes(["test_run.py", "test_genesis.py"], [], set(), names=mixed)
                          if c.startswith("test_run.")}, {"test_run.Args"})
        self.assertGreater(len({c for c in run.classes(["test_run.py", "test_genesis.py"], [], set(), names=mixed)
                                if c.startswith("test_genesis.")}), 0)
        for part in ("test_run::Arg", "test_run::rgs"):
            self.assertEqual(run.classes(["test_run.py"], [], set(), names=run.parse([part]).names), [], part)

    def test_a_class_id_with_a_method_selects_that_test_and_a_bad_id_is_refused(self):  # T-5588
        import io
        names = run.parse(["test_run::Args"]).names
        self.assertEqual(run.classes(["test_run.py"], ["test_names_are_k_patterns"], set(), names=names), ["test_run.Args"])
        for bad in ("test_run::", "::Args", "test_run::Args::x", "test_run::Ar gs", "/etc/passwd.py::Args",
                    "test_run::Args.test_names_are_k_patterns"):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                run.parse([bad])

    def test_a_class_name_is_what_python_calls_an_identifier(self):  # T-5588 review: not a hand-written regex
        import io
        self.assertEqual(run.parse(["test_run::Ärgs"]).names, ["test_run.Ärgs."], "a unicode letter names a class")
        for bad in ("test_run::A²", "test_run::1Args", "test_ü²::Args"):  # \w takes the superscript, Python does not
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                run.parse([bad])

    def test_a_missing_class_is_said_by_its_id_not_its_internal_form(self):  # T-5588
        import io
        from unittest import mock
        err, real = io.StringIO(), run.classes
        only = lambda patterns, *a, **k: real(["test_run.py"], *a, **k)  # noqa: E731  (not the whole folder)
        with mock.patch.object(sys, "argv", ["run.py", "test_run::NoSuchClass"]), in_process(), \
                mock.patch.object(run, "classes", only), contextlib.redirect_stderr(err):
            self.assertEqual(run.main(), 1)
        self.assertIn("no test matches test_run::NoSuchClass", err.getvalue())

    def test_only_a_linked_worktree_reads_as_a_lane_not_a_submodule_or_a_separate_git_dir(self):  # T-5588 review
        import subprocess

        def git(cwd, *a):
            subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "protocol.file.allow=always", *a],
                           cwd=cwd, check=True, capture_output=True, timeout=60)
        with tempfile.TemporaryDirectory() as d:
            main, lane, apart, gitdir = (os.path.join(d, n) for n in ("main", "lane", "apart", "apart.git"))
            os.makedirs(main)
            git(main, "init", "-q")
            git(main, "commit", "-q", "--allow-empty", "-m", "x")
            git(main, "worktree", "add", "-q", lane)
            git(d, "init", "-q", "--separate-git-dir", gitdir, apart)
            self.assertFalse(run.in_lane(main), "the main checkout")
            self.assertTrue(run.in_lane(lane), "a linked worktree")
            self.assertFalse(run.in_lane(apart), "a checkout whose git dir lives elsewhere is not a linked worktree")
            self.assertFalse(run.in_lane(d), "outside git")

    def test_the_sample_rate_is_off_in_a_lane_and_kept_for_the_full_gate(self):  # T-5588
        from unittest import mock
        with mock.patch.object(run, "in_lane", return_value=True):
            self.assertEqual(run.sample_rate(full=False), 0.0)
            self.assertEqual(run.sample_rate(full=True), run.SAMPLE)
        with mock.patch.object(run, "in_lane", return_value=False):
            self.assertEqual(run.sample_rate(full=False), run.SAMPLE)
            self.assertEqual(run.sample_rate(full=True), run.SAMPLE)

    def test_shards_split_the_classes_disjointly_and_cover_them_all(self):  # T-1842: one CI job ran out of time
        import contextlib
        import io
        from unittest import mock
        self.assertEqual(run.parse(["--shard", "2/3"]).shard, (2, 3))
        self.assertIsNone(run.parse([]).shard)
        for bad in ("0/2", "3/2", "2", "a/b", "1/0"):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                run.parse(["--shard", bad])
        ids = [f"test_m.C{i}" for i in range(7)]
        got = []
        for k in (1, 2):
            ran = []
            with mock.patch.object(run, "classes", return_value=list(ids)), \
                    mock.patch.object(run, "run_one", lambda c, *a: ran.append(c) or (c, 0, "", 1, 0.0)), \
                    mock.patch.object(sys, "argv", ["run.py", "--shard", f"{k}/2"]), in_process(), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(run.main(), 0)
            got.append(ran)
        self.assertEqual(sorted(got[0] + got[1]), sorted(ids))
        self.assertFalse(set(got[0]) & set(got[1]))
        self.assertLessEqual(abs(len(got[0]) - len(got[1])), 1)


class Load(unittest.TestCase):
    """T-1730: --load N runs the tests beside N busy processes, the way a load flake reproduces on demand."""

    def test_load_parses_and_defaults_to_zero(self):
        self.assertEqual(run.parse(["--load", "3", "test_cli"]).load, 3)
        self.assertEqual(run.parse([]).load, 0)

    def test_burn_keeps_n_busy_children_and_kills_them_after(self):
        import time
        with run.burn(2) as procs:
            self.assertEqual(len(procs), 2)
            self.assertTrue(all(p.poll() is None for p in procs))
            if os.path.isdir("/proc"):  # T-1828: macOS has no /proc; the children running is checked above
                from helpers import read_text
                # T-3629: wait for each child's first CPU tick (up to 60 s) instead of a fixed 0.3 s window a loaded host starves
                deadline = time.monotonic() + 60
                while True:
                    cpu = [float(read_text(f"/proc/{p.pid}/stat").rsplit(")", 1)[1].split()[11]) for p in procs]
                    if all(t > 0 for t in cpu) or time.monotonic() > deadline:
                        break
                    time.sleep(0.1)
                self.assertTrue(all(t > 0 for t in cpu), "each child spins")
            self.assertTrue(all(p.poll() is None for p in procs))
        self.assertTrue(all(p.poll() is not None for p in procs), "none outlives the run")

    def test_hang_guards_stretch_with_the_load_and_stay_bounded(self):
        # T-1719: a hook call's 10 s guard tripped beside 24 busy processes; it scales with runnable tasks per core
        from unittest import mock
        import helpers
        from sampo import core
        cores = 16  # pinned: usable_cpus reads cgroup files, and mock_open would hand them this test's text (T-4531)
        cases = [("0.50 0.4 0.3 1/900 1\n", 1.0), (f"0.1 0.1 0.1 {3 * cores}/900 1\n", 3.0), ("garbage\n", None)]
        for text, want in cases:
            with mock.patch("builtins.open", mock.mock_open(read_data=text)), \
                    mock.patch.object(core, "usable_cpus", lambda: cores), \
                    mock.patch.object(core.os, "cpu_count", lambda: cores), \
                    mock.patch.dict(os.environ, {"FOREMAN_HOST": helpers.CALM_HOST}), \
                    mock.patch("os.getloadavg", return_value=(0.5, 0, 0)):
                got = helpers.busy_factor()
            self.assertGreaterEqual(got, 1.0, text)
            self.assertLessEqual(got, 8.0, text)
            if want is not None:
                self.assertAlmostEqual(got, want, msg=text)
        case = helpers.ForemanTestCase()
        case.home, case.repo = "/nonexistent-home", "/"
        case.tmp = tempfile.mkdtemp(prefix="fmtest-t3914-")  # T-3914: the case's own XDG_STATE_HOME is under it, never the real one
        self.addCleanup(shutil.rmtree, case.tmp, True)
        import forkcli  # T-3297: fm() runs through the fork server; T-3572: hooks too
        with mock.patch.object(helpers, "busy_factor", return_value=3.0), \
                mock.patch.object(helpers.subprocess, "run") as run_, mock.patch.object(forkcli, "run") as fork_:
            case.hook("Stop", {})
            case.fm("status", check=False)
        self.assertEqual([c.kwargs["timeout"] for c in run_.call_args_list + fork_.call_args_list], [30.0, 90.0])

    def test_frames_are_judged_by_animation_time_and_rest_not_by_wall_windows(self):
        # T-1728: a loaded machine's slow frames (a 2 s gap) count as one capped step, as the pages count them
        import helpers
        self.assertAlmostEqual(helpers.anim_time([0, 16, 32, 2032, 2048]), 0.016 + 0.016 + 0.1 + 0.016)
        self.assertAlmostEqual(helpers.anim_time([0, 100, 200, 300], since=200), 0.2)
        self.assertEqual(helpers.anim_time([]), 0)
        rest = {"raf": 5, "waiting": 0}
        self.assertTrue(helpers.at_rest([None, rest, rest, rest]))
        self.assertFalse(helpers.at_rest([rest, rest]), "too few polls")
        self.assertFalse(helpers.at_rest([None, rest, rest]), "a failed poll is no rest")
        self.assertFalse(helpers.at_rest([rest, dict(rest, waiting=1), rest]), "a frame was asked for")
        self.assertFalse(helpers.at_rest([rest, rest, dict(rest, raf=6)]), "a frame was drawn")
        self.assertFalse(helpers.at_rest([dict(rest, raf=0)] * 3), "no frames yet is not rest")

    def test_a_killed_run_leaves_no_spinner(self):
        import signal
        import subprocess
        import time
        code = ("import sys, time; sys.path.insert(0, sys.argv[1]); import run\n"
                "with run.burn(1) as p:\n    print(p[0].pid, flush=True); time.sleep(60)")
        parent = subprocess.Popen([sys.executable, "-c", code, os.path.dirname(os.path.abspath(__file__))],
                                  stdout=subprocess.PIPE, text=True)
        child = int(parent.stdout.readline())
        parent.send_signal(signal.SIGKILL)
        parent.wait()
        parent.stdout.close()
        def alive():  # a zombie waiting for its new parent to reap it spins no more
            try:
                with open(f"/proc/{child}/stat") as f:
                    return f.read().rsplit(")", 1)[1].split()[0] != "Z"
            except OSError:
                return False
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and alive():
            time.sleep(0.05)
        left = alive()
        if left:
            os.kill(child, signal.SIGKILL)
        self.assertFalse(left, "the spinner outlived its run")

    def test_burn_zero_starts_nothing(self):
        with run.burn(0) as procs:
            self.assertEqual(procs, [])

    def test_load_tops_the_host_up_to_twice_its_cpus_counting_running_spinners(self):
        # T-3441: three --load 32 runs on 16 CPUs held 96 busy loops (load 100) for 12 min and starved every merge
        self.assertEqual(run.load_room(32, cpus=16, load=1.0, spinners=0), 31)
        self.assertEqual(run.load_room(32, cpus=16, load=5.0, spinners=31), 1, "the 1-minute average lags its spinners")
        self.assertEqual(run.load_room(32, cpus=16, load=90.0, spinners=0), 0)
        self.assertEqual(run.load_room(4, cpus=16, load=1.0, spinners=0), 4)
        self.assertGreaterEqual(run.load_room(0), 0)


class UnknownNames(unittest.TestCase):
    """T-1287: a module name that matches no test was dropped silently while another name matched, so a criterion
    naming a test file that doesn't exist passed."""

    def run_py(self, *names):
        return nested(names)[0]

    def test_a_name_matching_no_test_fails_the_run_and_is_named(self):
        r = self.run_py("test_run.Args", "test_nosuch_module")  # not test_run itself: that would run this test
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("test_nosuch_module", r.stderr)

    def test_a_name_whose_tests_a_k_filters_out_names_the_k(self):
        # T-1999: "no test matches test_run.Args" read as if the module were missing
        r = self.run_py("test_run.Args", "-k", "no_such_test")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("no test matches test_run.Args with -k no_such_test", r.stderr)
        r = self.run_py("test_run.Args", "-k", "names_are_K_PATTERNS")  # T-2003: case and underscores aside, it exists
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("did you mean -k test_names_are_k_patterns?", r.stderr)
        self.assertNotIn("did you mean", self.run_py("test_run.Args", "-k", "no_such_test").stderr)

    def test_names_that_all_match_still_pass(self):
        self.assertEqual(self.run_py("test_run.Args").returncode, 0)

    def test_a_red_runs_last_line_names_the_failing_class(self):
        # T-2319: 'FAILED (1 classes)' alone sent a builder into a full re-run to learn which class failed
        r = nested(["test_run.AskedToFail"], env={"FM_RUN_ASKED_TO_FAIL": "1"})[0]
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(r.stderr.strip().splitlines()[-1], "FAILED (1 classes: test_run.AskedToFail)")


class AskedToFail(unittest.TestCase):
    """Fails only when test_a_red_runs_last_line_names_the_failing_class asks it to, through the environment."""

    def test_fails_when_asked(self):
        if os.environ.get("FM_RUN_ASKED_TO_FAIL") != "1":
            self.skipTest("fails only inside the summary test")
        self.fail("asked to fail")


class Tmp(unittest.TestCase):
    """T-2019: classes leaked 45k temp dirs, some with 68k files, until /tmp ran out of inodes and git failed."""

    def test_tmp_a_class_leaves_nothing_behind(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "made")
            with open(os.path.join(d, "test_leak.py"), "w") as f:
                f.write(f"import tempfile, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        f"        open({out!r}, 'w').write(tempfile.mkdtemp())\n")
            with mock.patch.object(run, "HERE", d):
                _, code, err, _, _ = run.run_one("test_leak.S", [])
            self.assertEqual(code, 0, err)
            made = open(out).read()
        self.assertNotEqual(os.path.dirname(made), tempfile.gettempdir())  # in the class's own dir
        self.assertFalse(os.path.exists(made))
        self.assertFalse(os.path.exists(os.path.dirname(made)))

    def test_tmp_a_class_whose_folder_cant_be_made_fails_alone(self):  # T-3236: ENOSPC (inodes) crashed the run
        import errno
        from unittest import mock
        full = OSError(errno.ENOSPC, "No space left on device")
        with mock.patch.object(run.tempfile, "mkdtemp", side_effect=full):
            cid, code, err, _, _ = run.run_one("test_x.C", [])
        self.assertEqual((cid, code), ("test_x.C", 1))
        self.assertIn("No space left on device", err)
        self.assertIn("temp folder", err)

    def test_tmp_a_dead_runs_dirs_are_swept_and_a_live_ones_kept(self):
        import subprocess
        import tempfile
        p = subprocess.Popen(["true"])
        p.wait()  # its pid is now a dead run's
        with tempfile.TemporaryDirectory() as base:
            dead = os.path.join(base, f"{run.TMP_PREFIX}{p.pid}-abc")
            live = os.path.join(base, f"{run.TMP_PREFIX}{os.getpid()}-def")
            other = os.path.join(base, "tmpkeepme1")
            fork_dead, fork_live = (os.path.join(base, f"fmfork-{n}-x") for n in (p.pid, os.getpid()))  # T-3572
            for x in (dead, live, other, fork_dead, fork_live):
                os.makedirs(os.path.join(x, "sub"))
            run.sweep(base)
            self.assertEqual(sorted(os.listdir(base)), sorted(os.path.basename(x) for x in (live, other, fork_live)))


class Hang(unittest.TestCase):
    def test_a_class_that_hangs_is_killed_and_named_with_its_stack(self):  # T-1808: CI's job cap hid where
        import tempfile
        import time
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_stuck.py"), "w") as f:
                f.write("import subprocess, time, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        "        subprocess.Popen(['sleep', '60'])  # a child holding the pipes\n"
                        "        time.sleep(60)\n")
            t0 = time.time()
            with mock.patch.object(run, "HERE", d):
                cid, code, err, _, _ = run.run_one("test_stuck.S", [], timeout=2)
        self.assertLess(time.time() - t0, 30)  # wall clock: the timeout=2 kill deadline
        self.assertNotEqual(code, 0)
        self.assertIn("still running after 2s", err)
        self.assertIn("test_s", err)  # where it hung

    @unittest.skipUnless(sys.platform.startswith("linux"), "PR_SET_PDEATHSIG is Linux's")
    def test_a_class_still_running_dies_with_an_orphaning_kill_of_the_run(self):  # T-2034: one spun a core for a day
        import contextlib
        import subprocess
        import tempfile
        import time

        def gone(pid):
            try:
                with open(f"/proc/{pid}/stat") as f:
                    return f.read().rsplit(")", 1)[1].split()[0] == "Z"  # dead, not yet reaped
            except (FileNotFoundError, ProcessLookupError):  # T-2115: /proc reads ESRCH while the task exits
                return True

        with tempfile.TemporaryDirectory() as d:
            pidf = os.path.join(d, "pid")
            with open(os.path.join(d, "test_orphan.py"), "w") as f:
                f.write(f"import os, time, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        f"        with open({pidf!r}, 'w') as f:\n            f.write(str(os.getpid()))\n"
                        "        time.sleep(60)\n")
            boss = subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import run; "
                                     "run.HERE = sys.argv[2]; run.run_one('test_orphan.S', [], timeout=60)",
                                     os.path.dirname(os.path.abspath(run.__file__)), d])
            pid = None
            try:
                for _ in range(400):
                    with contextlib.suppress(OSError, ValueError):
                        with open(pidf) as f:
                            pid = int(f.read())
                        break
                    time.sleep(0.05)
                self.assertIsNotNone(pid, "the class never started")
                boss.kill()  # a Bash timeout's SIGKILL: run.py gets no chance to clean up
                boss.wait()
                for _ in range(100):
                    if gone(pid):
                        break
                    time.sleep(0.05)
                self.assertTrue(gone(pid), "the class outlived the run that started it")
            finally:
                boss.kill()
                if pid and not gone(pid):
                    with contextlib.suppress(ProcessLookupError):  # it may exit between the check and the kill
                        os.kill(pid, 9)

    def test_the_run_deadline_kills_a_running_class_and_skips_unstarted_ones(self):
        # T-1809: macOS hit its 35 min job cap with no annotation at all; the run now ends itself first
        import tempfile
        import time
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_slow.py"), "w") as f:
                f.write("import time, unittest\nclass S(unittest.TestCase):\n    def test_s(self):\n"
                        "        time.sleep(60)\n")
            t0 = time.time()
            with mock.patch.object(run, "HERE", d):
                _, code, err, _, _ = run.run_one("test_slow.S", [], timeout=480, deadline=time.time() + 2)
                self.assertLess(time.time() - t0, 30)  # wall clock: a kill deadline of a child
                self.assertNotEqual(code, 0)
                self.assertRegex(err, r"still running at the run's deadline \([12]s in\)")  # review: not the 480 s cap
                self.assertIn("test_s", err)  # the stack
                for late in (time.time() - 1, time.time() + 0.4):  # review: under 1 s left is too late to start
                    _, code, err, ran, _ = run.run_one("test_slow.S", [], deadline=late)
                    self.assertEqual((code, ran, err), (1, 0, run.NOT_STARTED))
        self.assertEqual(run.parse(["--deadline", "60"]).deadline, 60)
        self.assertIsNone(run.parse([]).deadline)

    def test_main_names_unstarted_classes_and_ci_gets_the_notes(self):
        # review: main's exit code, the not-started line (outside CI too) and the CI-only notes had no test
        import contextlib
        import io
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_late.py"), "w") as f:
                f.write("import unittest\nclass L(unittest.TestCase):\n    def test_l(self):\n        pass\n")
            out, err = io.StringIO(), io.StringIO()
            clock = iter([100.0])  # the run starts at 100; every later reading is past its 60 s deadline
            with mock.patch.object(run, "HERE", d), mock.patch.object(run, "skipped", return_value=set()), \
                    mock.patch.object(run.time, "time", side_effect=lambda: next(clock, 200.0)), \
                    mock.patch.object(sys, "argv", ["run.py", "--deadline", "60", "-p", "test_late.py"]), \
                    in_process(GITHUB_ACTIONS="true"), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = run.main()
        self.assertEqual(code, 124)  # T-2944: stopped at its deadline, nothing really failed: a timeout
        self.assertTrue(err.getvalue().rstrip().endswith("run.py: stopped at its deadline"))
        self.assertIn("not started (the run's 60s deadline): test_late.L", err.getvalue())
        self.assertIn("::error title=run.py::1 classes never started", out.getvalue())
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            run.parse(["--deadline", "0"])  # review: 0 read as falsy turned the deadline off


class DeadlineIsNotFailure(unittest.TestCase):
    """T-3936: classes cut by the deadline read 'not run', and a load cap-kill gets one solo retry."""

    def main(self, results, load=0.0):
        import contextlib
        import io
        import tempfile
        calls = []

        def fake(cid, k, timeout=480, deadline=None, small=False, joins=None, narrow=False):  # T-4247, T-4267, T-4685: main passes small, joins and narrow too
            calls.append(cid)
            r = results[cid]
            return r.pop(0) if isinstance(r, list) else r
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as d:
            for m in ({c.split(".")[0] for c in results}):
                with open(os.path.join(d, m + ".py"), "w") as f:
                    f.write("import unittest\n" + "".join(f"class {c.split('.')[1]}(unittest.TestCase):\n"
                            "    def test_a(self):\n        pass\n" for c in results if c.startswith(m + ".")))
            with mock.patch.object(run, "HERE", d), mock.patch.object(run, "skipped", return_value=set()), \
                    mock.patch.object(run, "run_one", side_effect=fake), \
                    mock.patch.object(run, "load_per_cpu", return_value=load), \
                    mock.patch.object(sys, "argv", ["run.py", "-j", "1", "-p", *[m + ".py" for m in {c.split(".")[0] for c in results}]]), \
                    in_process(FOREMAN_NO_TEST_CACHE="1", FM_TEST_TIMES=os.path.join(d, "t.json")), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                code = run.main()
            for m in {c.split(".")[0] for c in results}:  # the next call's folder holds another file of that name
                sys.modules.pop(m, None)
        return code, err.getvalue(), calls

    def test_cut_classes_are_not_run_not_failed(self):
        bad = ("test_t1.A", 1, "boom\n", 1, 1.0)
        cut = lambda c: (c, 1, run.NOT_STARTED, 0, 0.0)  # noqa: E731
        code, err, _ = self.main({"test_t1.A": bad, "test_t1.B": cut("test_t1.B"), "test_t1.C": cut("test_t1.C")})
        self.assertEqual(code, 1)
        self.assertIn("FAILED (1 classes: test_t1.A)", err)
        self.assertIn("not run (deadline): 2\n  not run class: test_t1.B\n  not run class: test_t1.C\n", err)
        self.assertEqual(re.findall(r"^  failed class: (\S+)", err, re.M), ["test_t1.A"])  # core's failing classes
        code, err, _ = self.main({"test_t1.B": cut("test_t1.B"), "test_t1.C": cut("test_t1.C")})
        self.assertEqual(code, 124)
        self.assertIn("INCOMPLETE", err)
        self.assertTrue(err.rstrip().endswith("run.py: stopped at its deadline"))  # cli._timed_out reads it
        self.assertNotIn("FAILED", err)

    def test_a_cap_kill_under_load_is_retried_once_alone(self):
        kill = ("test_t2.A", -9, "x\nrun.py: test_t2.A still running after 480s: killed (T-1808)\n", 0, 480.0)
        ok = ("test_t2.A", 0, "Ran 1 test\n", 1, 3.0)
        code, err, calls = self.main({"test_t2.A": [kill, ok]}, load=2.0)
        self.assertEqual((code, calls), (0, ["test_t2.A"] * 2))
        self.assertIn("test_t2.A passed alone (load 2.0 per CPU", err)
        code, err, calls = self.main({"test_t2.A": [kill, ok]}, load=0.5)  # an idle host: a real hang, not retried
        self.assertEqual((code, calls), (1, ["test_t2.A"]))
        self.assertIn("FAILED", err)
        code, err, calls = self.main({"test_t2.A": [kill, kill]}, load=2.0)  # still killed alone: failed, one retry only
        self.assertEqual((code, calls), (1, ["test_t2.A"] * 2))

    def test_a_red_class_under_load_is_a_flake_when_green_alone(self):
        """T-4442: a loaded host fails classes the code did not: red past the load bar runs once more alone."""
        red = ("test_t3.A", 1, "FAIL: test_a\nboom\n", 1, 2.0)
        ok = ("test_t3.A", 0, "Ran 1 test\n", 1, 2.0)
        code, err, calls = self.main({"test_t3.A": [red, ok]}, load=2.0)
        self.assertEqual((code, calls), (0, ["test_t3.A"] * 2))
        self.assertIn("test_t3.A load flake: failed once, passed alone (load 2.0 per CPU)", err)
        self.assertNotIn("FAILED", err)
        code, err, calls = self.main({"test_t3.A": [red, ok]}, load=0.5)  # a quiet host: the first red stands
        self.assertEqual((code, calls), (1, ["test_t3.A"]))
        self.assertIn("FAILED", err)
        code, err, calls = self.main({"test_t3.A": [red, red]}, load=2.0)  # red twice stands, one rerun only
        self.assertEqual((code, calls), (1, ["test_t3.A"] * 2))
        late = ("test_t3.A", 1, run.NOT_STARTED, 0, 0.0)  # a deadline's cut is not a failure to rerun
        code, err, calls = self.main({"test_t3.A": [late, ok]}, load=2.0)
        self.assertEqual((code, calls), (124, ["test_t3.A"]))
        with mock.patch.dict(os.environ, {"FOREMAN_LOAD_RERUN": "0"}):  # the switch: a red class is never run twice
            code, err, calls = self.main({"test_t3.A": [red, ok]}, load=2.0)
        self.assertEqual((code, calls), (1, ["test_t3.A"]))


class HangsWhenAsked(unittest.TestCase):
    """T-3338: hangs only when test_a_killed_class_is_timed_and_split_next_run asks, through the environment."""

    def test_a(self):
        if os.environ.get("FM_RUN_HANG"):
            import time
            time.sleep(120)

    def test_b(self):
        pass


class SplitMe(unittest.TestCase):
    """T-3166: no class-level setup, so run.py runs each of these as its own job."""

    def test_a(self):
        pass

    def test_b(self):
        self.assertFalse(os.environ.get("FM_RUN_SPLIT_FAIL"))

    def test_c(self):
        pass


class WithSetUpClass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = 1

    def test_a(self):
        self.assertEqual(self.shared, 1)

    def test_b(self):
        pass


class OptedOut(unittest.TestCase):
    run_whole = True  # T-3166: the marker for a class whose tests lean on each other

    def test_a(self):
        pass

    def test_b(self):
        pass


class PerTestJobs(unittest.TestCase):
    """T-3166: a class's tests are separate jobs in the pool, longest first, so no one class holds the run."""

    def walk(self):
        parts, whole = {}, set()
        run.classes(["test_run.py"], [], set(), names=["test_run"], parts=parts, whole=whole)
        return parts, whole

    def test_classes_with_setup_or_the_marker_stay_whole(self):
        parts, whole = self.walk()
        self.assertEqual(sorted(parts["test_run.SplitMe"]), [f"test_run.SplitMe.test_{x}" for x in "abc"])
        self.assertEqual(whole, {"test_run.WithSetUpClass", "test_run.OptedOut"})
        self.assertEqual(len(parts["test_run.OptedOut"]), 2)  # still counted, for the order

    def test_a_module_with_setUpModule_stays_whole(self):
        from unittest import mock
        with mock.patch.object(sys.modules[__name__], "setUpModule", lambda: None, create=True):
            self.assertIn("test_run.SplitMe", self.walk()[1])

    def test_plan_splits_known_slow_classes_and_orders_longest_first(self):
        parts = {"m.Slow": ["m.Slow.t1", "m.Slow.t2"], "m.Fast": ["m.Fast.t1", "m.Fast.t2"], "m.Held": ["m.Held.t1"]}
        times = {"m.Slow": 100.0, "m.Slow.t1": 30.0, "m.Slow.t2": 70.0, "m.Fast": 1.0, "m.Held": 500.0}
        got = run.plan(["m.Fast", "m.Slow", "m.Held"], parts, {"m.Held"}, times)
        self.assertEqual(got, ["m.Held", "m.Slow.t2", "m.Slow.t1", "m.Fast"])

    def test_plan_without_times_splits_only_the_seeded_slow_classes(self):
        # review: a shard (or a first run) must not start an interpreter per test of every class
        parts = {"m.LeanKind": ["m.LeanKind.t1", "m.LeanKind.t2"], "m.Big": [f"m.Big.t{i}" for i in range(50)]}
        got = run.plan(["m.Big", "m.LeanKind"], parts, set(), {})
        self.assertEqual(sorted(got), sorted(["m.Big", *parts["m.LeanKind"]]))
        self.assertEqual(run.plan(["m.Big"], parts, set(), {"m.Big": 0.5}), ["m.Big"])

    def test_work_time_leaves_out_each_jobs_start_up_so_a_class_is_not_ratcheted_split(self):
        self.assertEqual(run.work_time([run.START_S + 0.1] * 10), round(0.1 * 10, 2))
        self.assertLess(run.work_time([run.START_S] * 100), run.SPLIT_S)  # 100 trivial tests: back to one job
        self.assertEqual(run.work_time([]), 0.0)

    def test_a_k_run_keeps_a_whole_class_time_and_a_full_run_records_it(self):
        r, got = nested(["test_run.WithSetUpClass", "-k", "test_a"], seed={"test_run.WithSetUpClass": 99.0})
        self.assertEqual(got["test_run.WithSetUpClass"], 99.0, r.stderr)  # review: -k's partial time overwrote it
        r, got = nested(["test_run.WithSetUpClass"], seed={"test_run.WithSetUpClass": 99.0})
        self.assertLess(got["test_run.WithSetUpClass"], 50, r.stderr)

    def test_a_testcase_imported_into_a_second_module_is_planned_once(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "test_dedup_a.py"), "w") as f:
                f.write("import unittest\nclass Lake(unittest.TestCase):\n    def test_1(self): pass\n"
                        "    def test_2(self): pass\n")
            with open(os.path.join(d, "test_dedup_b.py"), "w") as f:
                f.write("from test_dedup_a import Lake  # noqa\n")
            parts = {}
            with mock.patch.object(run, "HERE", d), mock.patch.object(sys, "path", list(sys.path)):
                run.classes(["test_dedup_*.py"], [], set(), parts=parts)
            for m in ("test_dedup_a", "test_dedup_b"):
                sys.modules.pop(m, None)
        self.assertEqual(parts, {"test_dedup_a.Lake": ["test_dedup_a.Lake.test_1", "test_dedup_a.Lake.test_2"]})

    def test_a_non_classmethod_setUpClass_keeps_the_class_whole_not_a_crash(self):
        class Odd(unittest.TestCase):
            setUpClass = None

            def test_x(self):
                pass
        self.assertTrue(run.keeps_whole(Odd("test_x")))
        self.assertFalse(run.keeps_whole(SplitMe("test_a")))

    def test_an_unreadable_times_file_is_empty_and_a_planted_symlink_is_not_followed(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            p, victim = os.path.join(d, "t.json"), os.path.join(d, "victim")
            with mock.patch.dict(os.environ, {"FM_TEST_TIMES": p}):
                with open(p, "w") as f:
                    f.write('{"a": 1' + "0" * 400 + "}")  # float() of it is an OverflowError
                self.assertEqual(run.load_times(), {})
                os.remove(p)
                with open(victim, "w") as f:
                    f.write("mine")
                os.symlink(victim, f"{p}.{os.getpid()}")
                run.save_times({"a.B": 1.0})
                with open(victim) as f:
                    self.assertEqual(f.read(), "mine")
                self.assertEqual(run.load_times(), {"a.B": 1.0})
        if run._common():  # T-4268: the repo's file, shared by its worktrees (no git: the legacy temp file)
            self.assertTrue(run.times_path().endswith(".times.json"), run.times_path())
        self.assertIn(str(getattr(os, "getuid", lambda: 0)()), os.path.basename(run.legacy_times_path()))

    def test_times_round_trip_and_a_corrupt_file_is_empty(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            with mock.patch.dict(os.environ, {"FM_TEST_TIMES": p}):
                self.assertEqual(run.load_times(), {})
                run.save_times({"a.B": 2.5})
                run.save_times({"a.C": 1.0})
                self.assertEqual(run.load_times(), {"a.B": 2.5, "a.C": 1.0})
                with open(p, "w") as f:
                    f.write("{not json")
                self.assertEqual(run.load_times(), {})

    def test_a_split_class_runs_as_one_job_per_test_and_a_failure_names_the_test(self):
        # SplitMe is not a seeded name: the seeded time is what splits it
        seed = {"test_run.SplitMe": 99}
        r, got = nested(["test_run.SplitMe"], seed)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Ran 3 tests", r.stderr)
        self.assertIn("(3 jobs", r.stderr)
        self.assertIn("test_run.SplitMe.test_a", got)  # the run left its times for the next
        r, _ = nested(["test_run.SplitMe"], seed, {"FM_RUN_SPLIT_FAIL": "1"})
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(r.stderr.strip().splitlines()[-1], "FAILED (1 classes: test_run.SplitMe.test_b)")
        self.assertIn("FAIL: test_b", r.stderr)

    def test_a_killed_class_is_timed_and_split_next_run(self):  # T-3338: Lanes and Proof were killed at 480 s on every rerun
        r, got = nested(["test_run.HangsWhenAsked", "--timeout", "1"], env={"FM_RUN_HANG": "1"})
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("still running after", r.stderr)
        self.assertGreaterEqual(got.get("test_run.HangsWhenAsked", 0), run.SPLIT_S)
        r, _ = nested(["test_run.HangsWhenAsked", "--timeout", "1"], got, {"FM_RUN_HANG": "1"})
        self.assertIn("(2 jobs", r.stderr)
        self.assertEqual(r.stderr.strip().splitlines()[-1], "FAILED (1 classes: test_run.HangsWhenAsked.test_a)")

    def test_a_deadline_kill_is_not_recorded_as_slow_and_the_env_sets_the_deadline(self):  # T-3338 review
        r, got = nested(["test_run.HangsWhenAsked"], env={"FM_RUN_HANG": "1", "FM_RUN_DEADLINE": "3"})
        self.assertEqual(r.returncode, 124, r.stderr)  # T-2944: only the deadline stopped it: a timeout
        self.assertIn("deadline", r.stderr)  # killed at it, or still waiting for a CPU slot under load
        self.assertNotIn("test_run.HangsWhenAsked", got or {})

    def test_a_class_with_setup_runs_whole(self):
        r, _ = nested(["test_run.WithSetUpClass"], {"test_run.WithSetUpClass": 99})
        self.assertIn("(1 jobs", r.stderr)
        self.assertIn("Ran 2 tests", r.stderr)


class SuiteSlot(unittest.TestCase):
    """T-3541: three full suites at once (two builders' and the ship's: 38 workers, load 30 on 16 CPUs) each took 3x as
    long and slowed the whole machine; a full run now holds one machine-wide slot, and a second one waits for it."""

    def setUp(self):
        import shutil
        import tempfile
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)
        shutil.copy(run.__file__, self.d)  # its own copy: a full run of it discovers only the fake test below
        self.log, self.go = os.path.join(self.d, "log"), os.path.join(self.d, "go")
        with open(os.path.join(self.d, "test_fake.py"), "w") as f:  # holds its run until the test says go
            f.write(f"import os, time, unittest\nclass F(unittest.TestCase):\n    def test_f(self):\n"
                    f"        t = time.time()\n        while not os.path.exists({self.go!r}) and time.time() < t + 60:\n"
                    f"            time.sleep(0.05)\n        open({self.log!r}, 'a').write(f'{{t}} {{time.time()}}\\n')\n")
        self.lock = os.path.join(self.d, "cache", "sampo", "suite.lock")
        self.env = {k: v for k, v in os.environ.items() if not k.endswith("_SLOT")}  # not nested, slot not skipped
        self.env.update(XDG_CACHE_HOME=os.path.join(self.d, "cache"), SAMPO_SLOTS="0", FM_RUN_DEADLINE="16",
                        FM_TEST_TIMES=os.path.join(self.d, "t.json"))

    def start(self, *args, **env):
        import subprocess
        return subprocess.Popen([sys.executable, os.path.join(self.d, "run.py"), *args], cwd=self.d, text=True,
                                env=dict(self.env, **env), stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def held(self):
        """The slot taken here, as a full suite started 3 minutes ago in /elsewhere would hold it."""
        import fcntl
        import json
        import time
        os.makedirs(os.path.dirname(self.lock))
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.write(fd, json.dumps({"pid": 4242, "cwd": "/elsewhere", "at": time.time() - 185}).encode())
        open(self.go, "w").close()

    def test_two_full_runs_take_turns_and_the_second_says_for_whom(self):
        import time
        first = self.start("--deadline", "120")
        end = time.time() + 60
        while time.time() < end and f'"pid": {first.pid}' not in (open(self.lock).read() if os.path.exists(self.lock) else ""):
            time.sleep(0.05)
        second = self.start("--deadline", "120")
        said = ""
        for line in second.stderr:  # its first lines, before its run can start
            said += line
            if "waiting for" in line:
                break
        open(self.go, "w").close()
        outs = [p.communicate(timeout=120) for p in (first, second)]
        self.assertEqual([p.returncode for p in (first, second)], [0, 0], outs)
        self.assertIn(f"run.py: waiting for the full suite running in {os.path.realpath(self.d)} (pid {first.pid}, 0 min)",
                      said)
        self.assertNotIn("waiting for", outs[0][1])
        (s1, e1), (s2, e2) = sorted(tuple(map(float, ln.split())) for ln in open(self.log))
        self.assertLessEqual(e1, s2, "the two full runs overlapped")

    def test_a_targeted_run_never_waits(self):
        self.held()
        r = self.start("test_fake")
        _, err = r.communicate(timeout=120)
        self.assertEqual(r.returncode, 0, err)
        self.assertNotIn("waiting for", err)

    def test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder(self):
        self.held()
        r = self.start(FOREMAN_NO_SUITE_SLOT="1")
        _, err = r.communicate(timeout=120)
        self.assertEqual(r.returncode, 0, err)
        self.assertNotIn("waiting for", err)
        r = self.start()  # FM_RUN_DEADLINE 16: it waits half of it, then runs beside the holder
        _, err = r.communicate(timeout=120)
        self.assertEqual(r.returncode, 0, err)
        self.assertIn("run.py: waiting for the full suite running in /elsewhere (pid 4242, 3 min)", err)
        self.assertIn("going ahead beside it", err)


class SuitePreempt(SuiteSlot):
    """T-6032: a ship's full suite waited hours behind a niced verify suite that held the machine's suite slot (11-20, 211
    min). A waiting ship-priority run now asks a low-priority holder (origin verify) to end: it ends itself the way an
    outside kill does (T-4399: classes not run, never red), and the ship takes the slot. Equal or higher is never asked."""

    test_two_full_runs_take_turns_and_the_second_says_for_whom = None  # the parent's tests run in SuiteSlot, not again
    test_a_targeted_run_never_waits = None
    test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder = None

    def setUp(self):
        super().setUp()
        self.env = {k: v for k, v in self.env.items() if "_SLOT_" not in k and "RUN_ORIGIN" not in k and "_PRIORITY" not in k}
        self.run_dir = os.path.join(self.d, "run")
        self.env.update(XDG_RUNTIME_DIR=self.run_dir)  # the slot folder is this test's own
        self.ask = os.path.dirname(self.lock)  # the end requests live beside the lock, where the holder and a waiter meet

    def asks(self):
        return [x for x in os.listdir(self.ask) if x.startswith("suite-end-")] if os.path.isdir(self.ask) else []

    def lock_has(self, p):
        if not os.path.exists(self.lock):
            return False
        with open(self.lock) as f:
            return f'"pid": {p.pid}' in f.read()

    def holder(self, origin):
        p = self.start("--deadline", "120", SAMPO_RUN_ORIGIN=origin)
        end = time.time() + 60
        while time.time() < end and not self.lock_has(p):
            time.sleep(0.05)
        self.assertTrue(self.lock_has(p), "the holder took the slot")
        return p

    def reap(self, *ps):
        for p in ps:
            if p.poll() is None:
                p.terminate()
            p.communicate(timeout=60)

    def test_a_ship_waiting_on_a_verify_run_ends_it_between_classes_and_takes_the_slot(self):
        low = self.holder("verify")
        self.addCleanup(self.reap, low)
        ship = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="ship")
        self.addCleanup(self.reap, ship)
        _, lerr = low.communicate(timeout=60)  # ended on its own: nobody signalled it
        self.assertEqual(low.returncode, 143, lerr)
        self.assertIn("ended from outside", lerr)
        self.assertNotIn("FAILED", lerr, "an ended run is never red")
        self.assertFalse(os.path.exists(self.log), "its class was not run to the end")
        open(self.go, "w").close()
        _, serr = ship.communicate(timeout=120)
        self.assertEqual(ship.returncode, 0, serr)
        self.assertIn("asking the full suite running in", serr)
        self.assertIn("to end", serr)
        self.assertEqual(len(open(self.log).read().split("\n")) - 1, 1, "only the ship's class ran")

    def test_a_holder_of_equal_priority_is_never_asked_to_end(self):
        for origin in ("ship", "builder"):
            with self.subTest(origin=origin):
                if os.path.exists(self.go):
                    os.unlink(self.go)
                first = self.holder(origin)
                self.addCleanup(self.reap, first)
                second = self.start("--deadline", "120", SAMPO_RUN_ORIGIN=origin)
                self.addCleanup(self.reap, second)
                time.sleep(3)  # long past the holder's end-request poll
                self.assertIsNone(first.poll(), "the holder is still running")
                self.assertFalse(self.asks())
                open(self.go, "w").close()
                outs = [p.communicate(timeout=120) for p in (first, second)]
                self.assertEqual([p.returncode for p in (first, second)], [0, 0], outs)
                self.assertNotIn("ended from outside", outs[0][1] + outs[1][1])
                os.unlink(self.log)

    def test_a_lower_waiter_never_asks_a_higher_holder(self):
        first = self.holder("ship")
        self.addCleanup(self.reap, first)
        second = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="verify")
        self.addCleanup(self.reap, second)
        time.sleep(3)
        self.assertIsNone(first.poll())
        self.assertFalse(self.asks())

    def test_a_priority_gate_is_not_the_ship_and_never_asks_a_low_holder_to_end(self):
        """SAMPO_SLOT_PRIORITY=1 is the train's gate and probes, a sampo check outside a lane: only origin ship asks."""
        low = self.holder("verify")
        self.addCleanup(self.reap, low)
        gate = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="probe", SAMPO_SLOT_PRIORITY="1")
        self.addCleanup(self.reap, gate)
        time.sleep(3)
        self.assertIsNone(low.poll(), "the low holder is still running")
        self.assertFalse(self.asks())

    def test_a_land_runs_lock_names_its_rank_and_a_land_waiter_never_asks_a_low_holder_to_end(self):
        """T-10676: the train gate's and the fast merge's runs (origin land) hold the suite lock at their own rank, between a
        builder's and the ship's; only a ship asks a low holder to end."""
        land = self.holder("land")
        self.addCleanup(self.reap, land)
        with open(self.lock) as f:
            self.assertIn('"rank": "land"', f.read())
        self.reap(land)
        low =self.holder("verify")
        self.addCleanup(self.reap, low)
        waiter = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="land", SAMPO_SLOT_PRIORITY="0")
        self.addCleanup(self.reap, waiter)
        time.sleep(3)
        self.assertIsNone(low.poll(), "the low holder is still running")
        self.assertFalse(self.asks())

    def test_the_ask_reaches_a_holder_whose_runtime_folder_is_not_the_waiters(self):
        """The marker sits beside the lock (the one path both share), not in a per-process runtime folder: a verify
        started under another XDG_RUNTIME_DIR than the ship's is still asked."""
        low = self.holder("verify")
        self.addCleanup(self.reap, low)
        ship = self.start("--deadline", "120", SAMPO_RUN_ORIGIN="ship", XDG_RUNTIME_DIR=os.path.join(self.d, "run-other"))
        self.addCleanup(self.reap, ship)
        _, lerr = low.communicate(timeout=60)
        self.assertEqual(low.returncode, 143, lerr)
        self.assertIn("ended from outside", lerr)
        open(self.go, "w").close()
        _, serr = ship.communicate(timeout=120)
        self.assertEqual(ship.returncode, 0, serr)
        self.assertEqual(self.asks(), [], "the request is gone once the holder ended")

    def test_the_ask_is_a_marker_for_the_holders_pid_and_no_signal_is_sent(self):
        """A lock file holder (here this process, as pid 4242 says nothing) of low rank is asked by a marker file; the
        waiter never signals a pid it read from a file."""
        import json
        self.held()
        with open(self.lock, "w") as f:  # rewritten in place: still the flock holder's file
            json.dump({"pid": 4242, "cwd": "/elsewhere", "at": time.time() - 185, "rank": "low"}, f)
        ship = self.start(SAMPO_RUN_ORIGIN="ship")  # FM_RUN_DEADLINE 16: waits 8 s, then goes ahead beside the holder
        self.addCleanup(self.reap, ship)
        end = time.time() + 6
        mark = os.path.join(self.ask, "suite-end-4242")
        while time.time() < end and not os.path.exists(mark):
            time.sleep(0.05)
        self.assertTrue(os.path.exists(mark), "the end request names the holder's pid")
        _, err = ship.communicate(timeout=120)
        self.assertIn("going ahead beside it", err)
        self.assertEqual(ship.returncode, 0, err)

    def test_a_holder_with_no_rank_in_its_lock_file_is_not_asked(self):  # a run of an older run.py holds it
        self.held()
        ship = self.start(SAMPO_RUN_ORIGIN="ship")
        self.addCleanup(self.reap, ship)
        _, err = ship.communicate(timeout=120)
        self.assertIn("going ahead beside it", err)
        self.assertFalse(self.asks())


class LeftNote(unittest.TestCase):
    """T-4789: the closing line says how long this run left a free slot to others, for each reason."""

    def test_each_reason_over_a_second_is_named_longest_first_against_the_wall(self):
        left = {run.LEFT_SHARE: [(0.0, 4.0), (10.0, 12.0)], run.LEFT_PRIO: [(1.0, 9.0)], run.LEFT_LOW: [(5.0, 5.5)]}
        note = run.left_note(left, 30.0)
        self.assertEqual(note, "; left free slots to others: a priority run 8 s, fair share 6 s of 30 s wall")

    def test_overlapping_spans_of_one_reason_count_once(self):
        left = {run.LEFT_SHARE: [(0.0, 5.0), (2.0, 6.0), (4.0, 8.0)]}
        self.assertEqual(run.merged_spans(left[run.LEFT_SHARE]), [(0.0, 8.0)])
        self.assertEqual(run.left_note(left, 20.0), "; left free slots to others: fair share 8 s of 20 s wall")

    def test_a_run_that_left_nothing_adds_nothing(self):
        self.assertEqual(run.left_note({}, 50.0), "")
        self.assertEqual(run.left_note({run.LEFT_SHARE: [(0.0, 0.9)]}, 50.0), "")

    def test_the_wall_is_never_under_the_longest_reason(self):  # a run_s of 0 (an unknown wall) still reads sensibly
        self.assertIn("of 8 s wall", run.left_note({run.LEFT_SHARE: [(0.0, 8.0)]}, 0.0))

    def test_the_closing_lines_slot_notes_say_the_wait_then_what_was_left(self):
        left = {run.LEFT_SHARE: [(0.0, 8.0)]}
        waits, spans = {"a": 40.0}, [(0.0, 20.0)]
        note = run.slot_notes(waits, spans, left, 50.0)
        self.assertEqual(note, run.waited_note(waits, spans, 50.0) + "; left free slots to others: fair share 8 s of 50 s wall")
        self.assertTrue(note.startswith("; waited 20 s of 50 s wall"), note)
        self.assertEqual(run.slot_notes({}, [], {}, 50.0), "", "a run that waited and left nothing says nothing")

    def test_a_pass_that_left_a_slot_for_a_moment_is_one_span_with_the_next(self):
        with mock.patch.object(run, "_LEFT", {}):
            for start, end in ((0.0, 1.0), (1.05, 2.0), (5.0, 6.0), (4.95, 5.0), (2.5, 3.0)):
                run._left_add("why", start, end)
            self.assertEqual(sorted(run._LEFT["why"]), [(0.0, 2.0), (2.5, 3.0), (4.95, 6.0)], "gaps under LEFT_GAP join, others stay")
            self.assertEqual(run.left_note(run.left_now(), 10.0), "; left free slots to others: why 4 s of 10 s wall")

    def test_a_long_wait_keeps_few_spans_and_the_union_is_the_same(self):
        with mock.patch.object(run, "_LEFT", {}), mock.patch.object(run, "LEFT_KEEP", 5):
            run._left_add("why", 0.0, 100.0)
            for i in range(10):  # a disjoint span, then one inside the first: neither joins the last, the inner ones compact away
                run._left_add("why", 200.0 + i * 10, 201.0 + i * 10)
                run._left_add("why", float(i), i + 1.0)
            self.assertLess(len(run._LEFT["why"]), 21, "compacted past LEFT_KEEP")
            self.assertAlmostEqual(run.wall_wait(run._LEFT["why"]), 110.0)

        with mock.patch.object(run, "_LEFT", {}):
            for i in range(10000):  # back to back passes: one span
                run._left_add("why", i * 0.06, i * 0.06 + 0.06)
            self.assertEqual(len(run._LEFT["why"]), 1)


# T-3625: FOREMAN_/SAMPO_ names (prefix cut) that reach a test class on purpose: paths, identity and the harness's
# own isolation or test knobs. Any other name Sampo reads must be an operator switch (run.OPERATOR_SWITCHES).
HARNESS_ENV = set("""ABLATE AMBIENT_SYNC BENCH BENCH_SESSIONS CALLCARDS CALLS CARDS CGROUP CHECK_LOG CHROME CLAIMS_REMOTE CODE_ATTENDED
DISK_FREE DOCKER DOCTOR_BENCH DOCTOR_BUILD FAULT_LANE GUARD_CASES HARNESS HOME HOOK_MODULES HOOK_ORIGIN HOOK_SLACK HOOK_STAGES HOST IDEAS_WARM JEFF_HOME LANE_CHILD LEAD_SID MARATHON
MCP_TIMEOUT NO_CARDS NO_LOCAL_MODELS NO_RIVAL NO_SESSION_LANES NOW ONEOFF PG_DIRS PILOT PILOT_ PILOT_CLAUDE PILOT_HEADLESS PILOT_LANE PILOT_VERB PLAYBOOKS PLAYWRIGHT PROJECT PY_CHILD
RECORD_OUT RECORD_ROOT RELEASE_FM RIVAL_MARK SCOUT_CHANGELOG SCOUT_INSTALLED SCOUT_LATEST SCOUT_QUICK_ONLY SCRATCH_ROOT SECRETS SESSION_ID SKILLS
CRATES_URL NATIVE_BIN NPM_URL PYPI_URL SKIP_TESTS SLOW_CLOSE_S SPEND_AS SPEND_TOWER STACK_AFTER STATE STATE_FALLBACK THREE TODAY TOWER_READONLY_EXAM WORKER_OF WORKER_SESSIONS""".split())


class EnvClassified(unittest.TestCase):
    def test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name(self):  # T-3625
        import re
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        pat = re.compile(r"""["'](?:FOREMAN|SAMPO)_([A-Z0-9_]+)["']""")  # any literal: environ, env.get, _env(...)
        found = set()
        for sub in ("lib", "hooks", "bin"):
            for d, _, files in os.walk(os.path.join(root, sub)):
                for f in files:
                    try:
                        with open(os.path.join(d, f), encoding="utf-8") as fh:
                            found |= set(pat.findall(fh.read()))
                    except (OSError, UnicodeDecodeError):
                        pass
        new = sorted(found - run.OPERATOR_SWITCHES - HARNESS_ENV)
        self.assertEqual(new, [], "".join(
            f"\n  {n}: add {n!r} to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) "
            "or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)" for n in new))
        self.assertTrue(found, "the scan found nothing: its pattern is stale")


class ChildEnv(unittest.TestCase):
    def test_operator_switches_never_reach_a_test_class(self):  # T-3625: a runner's FOREMAN_LOAD_GATE=0 failed LoadGates
        keep = {"FOREMAN_LOAD_GATE": "0", "FOREMAN_FULL_GATE": "1", "SAMPO_SLOT_PRIORITY": "9", "SAMPO_LOAD_GATE": "0",
                "FOREMAN_SENTINEL": "1", "FOREMAN_NO_BACKGROUND": "1", "SAMPO_SLOT": "3", "FOREMAN_HOME": "/x/alice"}
        keep["PIP_QUIET"] = "1"  # another tool's variable of the same tail is not Sampo's switch
        saved = {k: os.environ.get(k) for k in keep}
        os.environ.update(keep)
        try:
            env = run.child_env("/tmp/x")
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        self.assertEqual({k for k in keep if k in env}, {"FOREMAN_HOME", "PIP_QUIET"})

    def test_a_class_scratch_root_is_its_own_temp_folder_never_the_real_cache(self):  # T-9185 review: no test pinned this
        saved = os.environ.get("FOREMAN_SCRATCH_ROOT")
        os.environ["FOREMAN_SCRATCH_ROOT"] = "/home/someone/.cache/sampo-scratch-1000"  # a shell's real root must not leak in
        try:
            env = run.child_env("/tmp/x")
        finally:
            if saved is None:
                os.environ.pop("FOREMAN_SCRATCH_ROOT", None)
            else:
                os.environ["FOREMAN_SCRATCH_ROOT"] = saved
        self.assertEqual(env["FOREMAN_SCRATCH_ROOT"], os.path.join("/tmp/x", "scratch"))
        self.assertEqual(env["TMPDIR"], "/tmp/x")


ORIGIN_USE = "import os, sys, unittest\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))\n"
ORIGIN_ONE = ORIGIN_USE + "import mod_a\nclass One(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue(mod_a.A)\n"
ORIGIN_TWO = ORIGIN_USE + "import mod_b\nclass Two(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue(mod_b.B)\n"
ORIGIN_THREE = ORIGIN_USE + "class Three(unittest.TestCase):\n    def test_a(self):\n        self.assertFalse(os.path.exists({flag!r}))\n"
REUSED = re.compile(r"run\.py: reused from a green run at the same code \((\w+)\): ([\w.]+(?:, [\w.]+)*)(?:, \+(\d+) more)?")


class ClosureReuse(unittest.TestCase):
    """T-6006: a class run on the builder's tree is reused by the land gate, the behind verify and the ship while its
    import closure (what it read) is unchanged: the second run is skipped and named on stderr, tagged with its origin.
    A class whose closure changed always runs, and every site that runs the suite names its origin or is listed."""

    def repo(self, sample=0.0, three=False):
        """A scratch repo (run.py, runcover.py, two classes with a library module each; `three` adds a class that fails
        while a flag file outside the repo exists); go(*names, origin=, cwd=, **env) runs run.py there: (exit code,
        stderr). The cache is the scratch's own, shared by its worktrees. Its run.py has the resample set to `sample`
        (0: a reuse is never drawn for a rerun, so a test is deterministic)."""
        import subprocess
        from test_run_cache import scratch, outer
        top = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, top, True)
        d = os.path.join(top, "repo")
        tests = os.path.join(d, "plugin", "tests")
        os.makedirs(tests)
        shutil.copy(os.path.join(run.HERE, "runcover.py"), os.path.join(tests, "runcover.py"))
        with open(os.path.join(run.HERE, "run.py"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("\nSAMPLE = 0.1 ", text)
        with open(os.path.join(tests, "run.py"), "w", encoding="utf-8") as f:
            f.write(text.replace("\nSAMPLE = 0.1 ", f"\nSAMPLE = {sample} ", 1))
        self.flag = os.path.join(top, "flag")
        files = {"plugin/lib/mod_a.py": "A = 1\n", "plugin/lib/mod_b.py": "B = 1\n", "README.md": "hi\n",
                 "plugin/tests/test_one.py": ORIGIN_ONE, "plugin/tests/test_two.py": ORIGIN_TWO}
        if three:
            files["plugin/tests/test_three.py"] = ORIGIN_THREE.format(flag=self.flag)
        scratch(d, files)
        self.cache = os.path.join(top, "cache")
        base = outer(XDG_CACHE_HOME=self.cache, FOREMAN_SLOTS="0", FM_TEST_TIMES=os.path.join(top, "t.json"))
        for k in ("SAMPO_RUN_ORIGIN", "FOREMAN_RUN_ORIGIN"):
            base.pop(k, None)

        def go(*names, origin=None, cwd=None, **env):
            e = dict(base, **env)
            if origin:
                e["SAMPO_RUN_ORIGIN"] = origin
            r = subprocess.run([sys.executable, os.path.join(cwd or d, "plugin", "tests", "run.py"), *names],
                               capture_output=True, text=True, timeout=300, env=e, cwd=cwd or d)
            return r.returncode, r.stderr
        return top, d, go

    def commit(self, d, path, text, mode="a"):
        import subprocess
        with open(os.path.join(d, path), mode) as f:
            f.write(text)
        subprocess.run(["git", "-C", d, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qam", "edit"],
                       check=True, capture_output=True)

    def worktree(self, top, d, name="land"):
        import subprocess
        wt = os.path.join(top, name)
        subprocess.run(["git", "-C", d, "worktree", "add", "-q", "-b", name, wt], check=True, capture_output=True)
        return wt

    def reused(self, go, **kw):
        """(origin, classes named, stderr) of a run that reused a class (the scratch's resample is 0: always the first)."""
        code, err = go(**kw)
        self.assertEqual(code, 0, err)
        m = REUSED.search(err)
        self.assertTrue(m, "no class was reused:\n" + err)
        return m[1], set(m[2].split(", ")), err

    def test_a_class_green_on_the_builders_tree_is_reused_and_named_by_land_and_verify(self):
        top, d, go = self.repo()
        self.assertEqual(go("test_one", "test_two")[0], 0)  # the builder's run: the classes' closures are recorded
        wt = self.worktree(top, d)  # the land's scratch tree: another folder of the same repo
        self.commit(wt, "README.md", "more\n")  # main moved on by a file no class reads
        for origin, env in (("land", {}), ("verify", {"SAMPO_CACHE_FULL": "1"})):
            with self.subTest(origin=origin):
                got, names, err = self.reused(go, origin=origin, cwd=wt, **env)
                self.assertEqual(got, origin)
                self.assertTrue(names and all(n.endswith((".One", ".Two")) for n in names), names)
                self.assertRegex(err, rf"skipped {len(names)} classes green at the same code")

    def test_a_class_whose_closure_changed_runs_and_is_never_reused(self):
        top, d, go = self.repo()
        go("test_one", "test_two")
        wt = self.worktree(top, d)
        self.commit(wt, "plugin/lib/mod_b.py", "B = 1\nedited = 1\n", mode="w")  # only test_two's closure moved
        code, err = go(origin="land", cwd=wt)
        self.assertEqual(code, 0, err)
        m = REUSED.search(err)
        self.assertFalse(m and any(n.endswith(".Two") for n in m[2].split(", ")), "the changed class ran:\n" + err)
        self.assertNotRegex(err, r"skipped 2 classes", err)

    def test_a_class_a_change_turned_red_fails_the_land_and_the_ship_whatever_the_cache_holds(self):
        top, d, go = self.repo()
        go("test_one", "test_two")
        wt = self.worktree(top, d)
        self.commit(wt, "plugin/lib/mod_b.py", "B = 0\n", mode="w")  # test_two asserts mod_b.B
        for origin, env in (("land", {}), ("verify", {"SAMPO_CACHE_FULL": "1"}), ("ship", {})):
            for _ in range(2):  # the second run finds a red record, not a green one
                code, err = go(origin=origin, cwd=wt, **env)
                self.assertNotEqual(code, 0, origin + "\n" + err)
                m = REUSED.search(err)
                self.assertFalse(m and any(n.endswith(".Two") for n in m[2].split(", ")), err)

    def test_a_class_red_at_these_inputs_after_its_green_runs_and_is_never_reused(self):
        """T-6006 review: green at a digest, then red at the same digest (an input outside the closure moved: a flag file
        the class checks): the cache still holds the green, the run records hold the red. Neither the land nor the
        verify's full gate may take the old green."""
        top, d, go = self.repo(three=True)
        self.assertEqual(go("test_three")[0], 0)  # green, cached at its digest
        self.assertEqual(go("test_three", origin="land")[0], 0)  # and the land reuses it
        open(self.flag, "w").close()
        code, err = go()  # a plain full run runs every class: red at the same digest; the green record stays
        self.assertNotEqual(code, 0, err)
        for origin, env in (("land", {}), ("verify", {"SAMPO_CACHE_FULL": "1"})):
            with self.subTest(origin=origin):
                code, err = go(origin=origin, **env)
                self.assertNotEqual(code, 0, "the class was taken from its green record:\n" + err)
                m = REUSED.search(err)
                self.assertFalse(m and any(n.endswith(".Three") for n in m[2].split(", ")), err)

    def test_the_resample_of_a_reuse_is_the_runs_own_not_the_origins(self):
        """The land in a lane tree keeps the lane's 0% resample (T-5588); the verify's full gate keeps its 10%: here set to
        1, so it reruns every class it would reuse."""
        top, d, go = self.repo(sample=1.0)
        go("test_one", "test_two")
        wt = self.worktree(top, d)
        self.reused(go, origin="land", cwd=wt)
        _, err = go(origin="verify", cwd=wt, SAMPO_CACHE_FULL="1")
        self.assertNotIn("reused from a green run", err)

    def test_only_the_land_skips_on_a_full_run_the_ship_and_the_verify_without_its_switch_run_every_class(self):
        top, d, go = self.repo()
        go("test_one", "test_two")
        for kw in ({}, {"origin": "builder"}, {"origin": "verify"}, {"origin": "ship"}, {"origin": "probe"}, {"origin": "martian"}):
            with self.subTest(**kw):
                for _ in range(2):
                    code, err = go(**kw)
                    self.assertEqual(code, 0, err)
                    self.assertNotIn("reused from a green run", err, "a plain full run, a probe or an uncached verify runs every class")
        _, err = go(origin="land", SAMPO_NO_TEST_CACHE="1")
        self.assertNotIn("reused from a green run", err, "the cache's off switch still wins")
        _, err = go("test_one", "-k", "test_a", origin="land")
        self.assertNotIn("reused from a green run", err, "part of a class never skips")

    def test_each_run_records_its_origin_its_cpu_and_the_classes_it_reused_in_the_log_and_the_record(self):
        import json
        import subprocess
        top, d, go = self.repo()
        go("test_one", "test_two")
        self.reused(go, origin="land")
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": self.cache}):
            rows = run.read_cpu_log(os.path.realpath(os.path.join(d, ".git")))
        self.assertEqual([r["origin"] for r in rows][:2], ["builder", "land"])
        last = [r for r in rows if r["origin"] == "land"][-1]
        self.assertGreater(last["cpu_s"], 0)
        self.assertGreaterEqual(last["reused"], 1)
        self.assertIn("saved_cpu_s", last)
        r = subprocess.run([sys.executable, os.path.join(d, "plugin", "tests", "run.py"), "--last", "--json"], cwd=d,
                           capture_output=True, text=True, env=dict(os.environ, XDG_CACHE_HOME=self.cache))
        rec = json.loads(r.stdout)
        self.assertEqual(rec["origin"], "land")
        self.assertGreater(rec["cpu_s"], 0)
        self.assertTrue(rec["reused"] and set(rec["reused"]) <= {"test_one.One", "test_two.Two"}, rec)

    def test_the_log_keeps_its_newest_half_when_it_grows_past_its_cap_and_skips_a_torn_line(self):
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        common = os.path.join(home, ".git")
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": home}), mock.patch.object(run, "CPU_LOG_MAX", 2000):
            for i in range(60):
                run.log_cpu(common, {"t": i, "origin": "land", "cpu_s": 1.0})
            rows = run.read_cpu_log(common)
            self.assertLess(len(rows), 60)
            self.assertEqual(rows[-1]["t"], 59, "the newest row is the one kept")
            self.assertEqual([r["t"] for r in rows], sorted(r["t"] for r in rows))
            with open(run.cpu_log_path(common), "a") as f:
                f.write('{"t": 7, "orig\n')
            self.assertEqual(len(run.read_cpu_log(common)), len(rows))

    def test_the_cache_prune_takes_a_stale_repos_cpu_log_and_lock_and_keeps_the_fresh_and_held_ones(self):
        """T-6006: the CPU log and its lock sit in the run-cache folder under the repo's key; a save prunes them by age
        like the rest, and a lock a holder just touched (the log's trim) is not pruned from under it."""
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        old = time.time() - run.PRUNE_S - 3600
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": home}):
            mine, other = os.path.join(home, "a" * 16 + ".git"), os.path.join(home, "b" * 16 + ".git")
            stale = run.cpu_log_path(other)
            run.log_cpu(other, {"t": 1, "origin": "land", "cpu_s": 1.0})
            fresh = run.cpu_log_path(mine)
            run.log_cpu(mine, {"t": 2, "origin": "land", "cpu_s": 1.0})
            self.assertTrue(os.path.exists(stale + ".lock") and os.path.exists(fresh + ".lock"))
            for q in (stale, stale + ".lock"):
                os.utime(q, (old, old))
            os.utime(fresh + ".lock", (old, old))  # a lock a holder touches on taking it is fresh again
            with run._cache_lock(fresh):
                target = os.path.join(os.path.dirname(fresh), "c" * 16 + ".json")
                run.save_cache(target, {}, run.load_cache(target)[0])
            self.assertFalse(os.path.exists(stale), "a repo's CPU log unused as long as its cache goes with it")
            self.assertFalse(os.path.exists(stale + ".lock"))
            self.assertTrue(os.path.exists(fresh) and os.path.exists(fresh + ".lock"))

    def test_a_log_that_cannot_be_written_says_so_in_its_own_words_and_never_fails_the_run(self):
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, True)
        blocker = os.path.join(home, "file")
        open(blocker, "w").close()  # a cache folder under a file: nothing can be made there
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": blocker}), mock.patch("sys.stderr", buf):
            run.log_cpu(os.path.join(home, ".git"), {"t": 1, "origin": "land", "cpu_s": 1.0})
        self.assertIn("the CPU log was not written", buf.getvalue())
        self.assertNotIn("run record", buf.getvalue())

    def test_every_site_that_runs_the_suite_names_its_origin_or_is_listed_with_its_reason(self):
        """The class sweep: each function of the library that calls run_command is an origin site (every call names the
        origin, and run.py consults the closure-hash reuse for it) or sits in a list that says why it need not."""
        import ast
        import glob
        lib = os.path.join(os.path.dirname(run.HERE), "lib", "sampo")
        sites = {("train.py", "_run"): "land", ("train.py", "_shape_run"): "land",  # _run holds the gate's nested run1
                 ("train.py", "_base_red_once"): "probe", ("train.py", "_union_proof"): "probe", ("train.py", "_probe_once"): "probe",
                 ("train.py", "_fresh_run"): "probe",  # T-10727: a waiting lane's own tests on the merged tree: a probe, run fresh
                 ("fastmerge.py", "_run"): "land",  # T-10590: the quick land's side-by-side runs reuse as the gate does
                 ("fastmerge.py", "_run_trunk"): "probe",  # but trunk's own side runs fresh: it finds what is red there
                 ("lanes.py", "pm_verify"): "verify", ("lanes.py", "_pm_green_at"): "verify",
                 ("lanes.py", "_pm_cmd_green_at"): "verify", ("lanes.py", "_pm_judge"): "verify",
                 ("lanes.py", "_pm_failed_at"): "verify",  # T-9594: a first parent's red classes alone, named
                 ("release.py", "_rerun_red"): "ship", ("release.py", "_affected_first"): "ship",
                 ("release.py", "_red_first"): "ship"}  # T-7502: a red trunk's last red classes run alone before the suite
        found, bad = {}, []
        for path in sorted(glob.glob(os.path.join(lib, "*.py"))):
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            fns = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            fns += [m for n in tree.body if isinstance(n, ast.ClassDef) for m in n.body
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
            for fn in fns:
                calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)
                         and getattr(n.func, "attr", getattr(n.func, "id", "")) == "run_command"]
                if not calls:
                    continue
                key = (os.path.basename(path), fn.name)
                found[key] = calls
                for n in calls if key in sites else ():
                    got = next((k.value.value for k in n.keywords if k.arg == "origin" and isinstance(k.value, ast.Constant)), None)
                    if got != sites[key]:
                        bad.append(f"{key[0]}:{n.lineno} {key[1]}: run_command must pass origin={sites[key]!r}")
        own = ("the builder's or the accept check's own run in the lane's tree (check, prove, close, resume): the default origin, "
               "the run that records the classes the others reuse")
        given = "runs a command a person, a task or a probe gave it (evidence, bench, smoke, docs, repro), not the suite for a lane's land, verify or ship"
        verify = "the verify's side runs (a failing class on base, a cross check): they name classes and run with a name list, which reuses on its own"
        listed = {
            own: {("cli.py", f) for f in ("_close_affected", "_cmd_check", "_check_affected", "_task_finish_body", "task_prove",
                                           "task_prove_hunks", "task_prove_same", "_run_at", "_repeat_runs", "cmd_resume",
                                           "_check_lock", "cmd_sentinel", "cmd_quiet", "_changelog_reads_clean")},
            verify: {("lanes.py", f) for f in ("_fails_on_base", "_failing", "_cross", "_verify")},
            given: {("cli.py", f) for f in ("task_hypo", "task_assume", "task_packet", "_bench")}
            | {(f, g) for f, g in LISTED_GIVEN},
        }
        flat = set().union(*listed.values())
        self.assertFalse(flat & set(sites), "a site is an origin site or listed, not both")
        for key in sorted(set(found) - set(sites) - flat):
            bad.append(f"{key[0]} {key[1]} calls run_command and is neither an origin site nor listed: pass origin=, or list it "
                       "in ClosureReuse with the reason it never runs a lane's suite")
        for key in sorted((set(sites) | flat) - set(found)):
            bad.append(f"{key[0]} {key[1]} is listed here but no longer calls run_command: drop it")
        self.assertEqual(bad, [], "\n".join(bad))
        with open(os.path.join(lib, "release.py"), encoding="utf-8") as f:  # the ship's own streamed run is a Popen
            body = next(n for n in ast.walk(ast.parse(f.read())) if isinstance(n, ast.FunctionDef) and n.name == "_run_test")
        self.assertTrue(any(isinstance(n, ast.Attribute) and n.attr == "ORIGIN_ENV" for n in ast.walk(body)),
                        "release._run_test starts `sampo check` for the ship: its environment names the origin")
        self.assertEqual(set(sites.values()) | {"builder"}, set(run.ORIGINS))
        self.assertEqual(set(run.REUSING), {"land"}, "the ship's run stays full (lanes.pm_cmd): it never takes a reuse")


LISTED_GIVEN = (
    ("ambient.py", "run"), ("bench.py", "_grade"), ("bench.py", "stranger"), ("big.py", "_in_scratch"), ("change.py", "cmd_spec"),
    ("eco.py", "adopt"), ("hooks.py", "_onwrite"), ("incident.py", "_open"), ("lake.py", "collect"), ("long.py", "_passed"),
    ("mandate.py", "drift"), ("pr.py", "_retest"), ("rune.py", "export"), ("smoke.py", "_other_checks"), ("stack.py", "_red"),
    ("debug.py", "cmd_whyred"), ("debug.py", "cmd_record"), ("foresight.py", "github_repo"), ("foresight.py", "default_branch"),
    ("prove.py", "_pick"), ("prove.py", "_untested"), ("prove.py", "_parses"), ("prove.py", "_flaky"), ("prove.py", "_recheck"),
    ("prove.py", "_written"), ("prove.py", "docs_proof"),
    ("lanes.py", "verify_at_head"))  # T-6063: a task's own criteria, run on a clean HEAD checkout when a brief is written


class KillPathErrors(unittest.TestCase):
    """T-4897: a class's process group is killed by kill_group: ESRCH and EPERM mean nothing is left to kill and say
    nothing; any other errno is said on stderr with the pgid and never raised or swallowed."""

    def kill(self, err):
        from unittest import mock
        with mock.patch.object(run.os, "killpg", side_effect=err) as kp, contextlib.redirect_stderr(io.StringIO()) as e:
            run.kill_group(4242)
        self.assertEqual(kp.call_args.args, (4242, run.signal.SIGKILL))
        return e.getvalue()

    def test_a_group_already_gone_or_not_ours_says_nothing(self):
        import errno
        self.assertEqual(self.kill(OSError(errno.ESRCH, "No such process")), "")
        self.assertEqual(self.kill(PermissionError(errno.EPERM, "Operation not permitted")), "")

    def test_any_other_errno_is_said_with_its_pgid_and_not_raised(self):
        import errno
        for code in (errno.EINVAL, errno.EACCES, errno.EIO):
            said = self.kill(OSError(code, os.strerror(code)))
            self.assertIn("killpg(4242, SIGKILL) failed: errno %d" % code, said)

    def test_a_killed_class_group_takes_the_same_rule(self):
        import errno
        from unittest import mock
        with mock.patch.object(run.os, "killpg", side_effect=OSError(errno.EIO, "io")), \
                contextlib.redirect_stderr(io.StringIO()) as e:
            run.kill_group(7)
        self.assertIn("errno %d" % errno.EIO, e.getvalue())


class FallbackMarkerLeak(unittest.TestCase):
    """T-4941: a run that creates, removes or changes a real-home state-fallback marker fails and names it; a run that
    leaves them alone is judged by its own result."""

    def setUp(self):
        from unittest import mock
        self.tmp = tempfile.mkdtemp(prefix="fmtest-t4941-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        env = mock.patch.dict(os.environ, {"XDG_STATE_HOME": os.path.join(self.tmp, "xdg")})
        env.start()
        self.addCleanup(env.stop)
        self.marker = os.path.join(self.tmp, "xdg", "foreman", ".foreman-state.json")

    def run_with(self, body, code=0):
        from unittest import mock
        with mock.patch.object(run, "_run_main", side_effect=lambda: (body(), code)[1]), \
                contextlib.redirect_stderr(io.StringIO()) as e:
            got = run.main()
        return got, e.getvalue()

    def write(self):
        os.makedirs(os.path.dirname(self.marker), exist_ok=True)
        with open(self.marker, "w") as f:
            f.write('{"default": "/nonexistent-home/state"}')

    def test_a_run_that_creates_the_marker_fails_and_names_it(self):
        got, err = self.run_with(self.write)
        self.assertEqual(got, 1)
        self.assertIn(self.marker, err)
        self.assertIn("created by this run (T-4941)", err)

    def test_a_run_that_changes_an_existing_marker_fails(self):
        self.write()
        def touch():
            with open(self.marker, "w") as f:
                f.write('{"default": "/other/state"}')
        got, err = self.run_with(touch)
        self.assertEqual(got, 1)
        self.assertIn("changed by this run", err)

    def test_a_run_that_leaves_the_markers_alone_keeps_its_own_result(self):
        self.write()
        self.assertEqual(self.run_with(lambda: None, code=0)[0], 0)
        self.assertEqual(self.run_with(lambda: None, code=1)[0], 1)
        got, err = self.run_with(lambda: None, code=2)
        self.assertEqual((got, err), (2, ""))


class OverrideList(unittest.TestCase):
    def test_test_overrides_unparsed_is_loud(self):  # T-4364: a reformatted tuple used to scrub nothing, silently
        import io
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "tests"))
            os.makedirs(os.path.join(d, "lib", "sampo"))
            with open(os.path.join(d, "lib", "sampo", "core.py"), "w", encoding="utf-8") as f:
                f.write('TEST_OVERRIDES = (\n    "FM_STALL",\n)  # reformatted: no longer one line\n')
            err = io.StringIO()
            with mock.patch.object(run, "HERE", os.path.join(d, "tests")), mock.patch.object(run, "_OVERRIDES", None), \
                    contextlib.redirect_stderr(err):
                self.assertEqual(run.override_prefixes(), ())
            self.assertIn("TEST_OVERRIDES", err.getvalue(), "an unparsed list is said on stderr, not dropped silently")

    def test_test_overrides_parsed_is_quiet(self):  # T-4364: the real list still reads without a word
        import io
        err = io.StringIO()
        with mock.patch.object(run, "_OVERRIDES", None), contextlib.redirect_stderr(err):
            self.assertIn("FM_STALL", run.override_prefixes())
        self.assertEqual(err.getvalue(), "")
