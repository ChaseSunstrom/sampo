"""T-3746: sampo bench swe runs SWE-bench Verified through Smith inside a per-instance docker container. Here the docker
CLI is a fake script whose "container" is a local folder, the model is scripted, and the dataset is two fixture rows."""
import inspect
import json
import os
import shutil
import socket
import stat
import subprocess
import tempfile
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo import bench_swe, core, dockershim, models as m
import bench_swe_grading as grading
from bench_swe_grading import ROWS, _Box

FAKE = r'''#!/usr/bin/env python3
import os, subprocess, sys
root, log, a = os.environ["FAKE_ROOT"], os.environ["FAKE_LOG"], sys.argv[1:]
with open(log, "a") as f:
    f.write(" ".join(a[:4]) + "\n")
if a[0] == "pull" and os.environ.get("FAKE_PULL_FAIL"):
    print("manifest unknown", file=sys.stderr); sys.exit(1)
if a[0] == "image" and a[1] == "inspect":
    sys.exit(0 if os.environ.get("FAKE_HAVE") else 1)
if a[0] == "run":
    subprocess.run("git reset -q --hard && git clean -fdq", shell=True, cwd=root)
    print("cid123"); sys.exit(0)
if a[0] == "exec":
    # The runner's external cache survives a fake container reset. A real exec has no such host prefix.
    os.environ.pop("PYTHONPYCACHEPREFIX", None)
    i = a.index("-w"); cmd = a[i + 3:]
    secs = None
    if cmd[0] == "timeout":  # GNU timeout is the container's: the host (macOS) may have none, so the fake keeps the limit
        secs, cmd = float(cmd[3]), cmd[4:]
    try:
        # real docker exec keeps the container's stderr on the client's stderr, apart from its stdout (T-6686)
        p = subprocess.run(cmd, cwd=root, stdin=sys.stdin, stdout=subprocess.PIPE, timeout=secs)
    except subprocess.TimeoutExpired:
        sys.exit(124)
    sys.stdout.buffer.write(p.stdout); sys.exit(p.returncode)
sys.exit(0)
'''
def reap_sees_this_process(root):
    """T-14846: reap runs its loop in a shell that docker exec starts. On a host that wraps child processes in their own
    PID namespace (bwrap here), that shell cannot see a stray this test starts, so the reap tests prove nothing there."""
    code, out = dockershim.Container("pidprobe", "img", workdir=root).exec_quiet("readlink /proc/self/ns/pid")
    return code == 0 and out.strip() == os.readlink("/proc/self/ns/pid")


def tc(name, **args):
    return {"id": f"c{name}{len(args)}", "name": name, "args": args}


def reply(*calls):
    # in: 0 is "the server didn't say" (check_truncated): a made-up 10 read as a server that truncated any prompt over ~8000
    # characters, so each line added to Smith's system prompt turned this module red
    return {"text": "", "tool_calls": list(calls), "stop": "tool_calls", "usage": {"in": 0, "out": 5}}


def unittest_cmd(inst, files):
    return "python3 -m unittest -v test_calc"


class FakeDocker(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="sweb-")
        self.addCleanup(shutil.rmtree, self.tmp, True)  # T-14198: a run leaves no sweb- folder behind
        self.root, self.log = os.path.join(self.tmp, "ctr"), os.path.join(self.tmp, "docker.log")
        os.makedirs(self.root)
        open(self.log, "w").close()
        g = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@x", *a], cwd=self.root,
                                      check=True, capture_output=True)
        with open(os.path.join(self.root, "calc.py"), "w") as f:
            f.write("def add(a, b):\n    return a - b\n")
        g("init", "-q"); g("add", "."); g("commit", "-qm", "base")
        self.docker = os.path.join(self.tmp, "docker")
        with open(self.docker, "w") as f:
            f.write(FAKE)
        os.chmod(self.docker, os.stat(self.docker).st_mode | stat.S_IEXEC)
        self.out = os.path.join(self.tmp, "out")
        env = {"SAMPO_DOCKER": self.docker, "FAKE_ROOT": self.root, "FAKE_LOG": self.log}
        p = mock.patch.dict(os.environ, env)
        p.start(); self.addCleanup(p.stop)
        # T-4541: the machine's real free disk is not this test's subject (36 GB free turned all of it red)
        d = mock.patch.object(dockershim, "free_gb", lambda path=None: 500.0)
        d.start(); self.addCleanup(d.stop)
        self.profile ={"name": "fake", "kind": "openai", "model": "m1", "tools": True, "context": 32000}
        p = mock.patch.object(bench_swe, "profile_for", lambda name: self.profile)
        p.start(); self.addCleanup(p.stop)

    def path(self, rel):
        return os.path.join(self.root, rel)

    def text(self, rel):
        with open(self.path(rel)) as f:
            return f.read()

    def logged(self):
        with open(self.log) as f:
            return f.read()

    def run_swe(self, script, rows=None, **kw):
        replies = iter(script)
        with mock.patch.object(m, "complete", lambda *a, **k: next(replies)):
            kw.setdefault("harnesses", ("sampo",))
            return bench_swe.run(model="fake", n=kw.pop("n", 2), rows=rows or ROWS, out_dir=self.out,
                                 runner=unittest_cmd, **kw)

    FIX = reply(tc("edit", file="calc.py", old="a - b", new="a + b"))
    DONE = reply(tc("done", summary="fixed"))


class ShimGuards(unittest.TestCase):  # T-13929 and T-9157: docker failures, reap, and prune's own containers
    def box(self):
        return dockershim.Container("x", "img")  # no docker call until enter

    def test_exec_and_exec_quiet_map_a_docker_failure_and_a_timeout_the_same_way(self):
        box = self.box()
        with mock.patch.object(dockershim, "docker", side_effect=dockershim.DockerError("took over 630 s")):
            self.assertEqual(box.exec("ls"), (-1, "docker: took over 630 s"))
            self.assertEqual(box.exec_quiet("ls"), (-1, "docker: took over 630 s"))
        with mock.patch.object(dockershim, "docker", return_value=(124, "slow")):
            self.assertEqual(box.exec("ls"), (None, "slow"))
            self.assertEqual(box.exec_quiet("ls"), (None, "slow"))
        with mock.patch.object(dockershim, "docker", return_value=(0, "ok")):
            self.assertEqual(box.exec_quiet("ls"), (0, "ok"))

    def test_a_failing_exec_reports_its_stderr(self):
        with mock.patch.object(dockershim, "docker", return_value=(2, "bash: nope: command not found\n")):
            code, out = self.box().exec("nope")
        self.assertEqual(code, 2)
        self.assertIn("command not found", out)

    def test_a_failed_reap_raises_instead_of_passing(self):
        with mock.patch.object(dockershim, "docker", return_value=(1, "")):
            with self.assertRaises(dockershim.DockerError):
                self.box().reap()
        with mock.patch.object(dockershim, "docker", side_effect=dockershim.DockerError("no daemon")):
            with self.assertRaises(dockershim.DockerError):
                self.box().reap()

    def test_the_reap_is_bounded_inside_the_container(self):
        with mock.patch.object(dockershim, "docker", return_value=(0, "")) as call:
            self.box().reap()
        self.assertTrue(call.call_args.args[-1].startswith("timeout -k 5 60 bash -c "), call.call_args.args)

    def test_a_failed_reap_blocks_the_reset(self):
        box = mock.Mock()
        box.reap.side_effect = dockershim.DockerError("could not stop")
        seen, _, why, code = bench_swe._run_tests(box, {"test_patch": "", "base_commit": "abc"})
        self.assertEqual((seen, code), ({}, None))
        self.assertIn("not reset", why)
        box.exec_quiet.assert_not_called()

    def test_a_bounded_reap_in_a_real_container_kills_the_stray_and_not_its_own_time_limit(self):
        # the fake docker's reap tests skip where a shell has its own PID namespace; a container always shows its own /proc
        image = "python:3.12-slim"
        if dockershim.unavailable() or not dockershim.has_image(image):
            self.skipTest(f"needs docker and the image {image}")
        ps = "for p in /proc/[0-9]*; do tr '\\0' ' ' < $p/cmdline 2>/dev/null; echo; done | grep '^sleep 30' | sort"
        with dockershim.Container("reap", image, workdir="/tmp", prefix="", run_seconds=60) as box:
            box.exec("mkdir -p sub; (cd sub && nohup sleep 300 >/dev/null 2>&1 &); (cd / && nohup sleep 301 >/dev/null 2>&1 &)")
            self.assertEqual(box.exec(ps)[1].split("\n")[:2], ["sleep 300 ", "sleep 301 "])
            box.reap()  # raised before: the reap killed the `timeout` that bounds it
            self.assertEqual(box.exec(ps)[1].split("\n")[:1], ["sleep 301 "])

    def test_prune_removes_its_own_and_dead_owners_containers_and_spares_a_live_run(self):
        mine = f"sampo-bench-x-p{os.getpid()}-bbbbbb"
        dead = "sampo-bench-x-p999999999-cccccc"
        other = "sampo-bench-x-p1-aaaaaa"  # pid 1 is alive: another run's
        removed = []

        def fake(*args, **kw):
            if args[0] == "ps":
                return 0, f"{other}\n{mine}\n{dead}\n"
            removed.extend(args[2:])  # rm -f NAME…
            return 0, ""
        with mock.patch.object(dockershim, "docker", side_effect=fake):
            self.assertEqual(dockershim.prune(), 2)
        self.assertEqual(removed, [mine, dead])

    def test_container_names_carry_the_owner_pid(self):
        self.assertTrue(self.box().name.startswith(f"{dockershim.PREFIX}x-p{os.getpid()}-"), self.box().name)


class SweBenchReview(FakeDocker):
    """T-9005 review round: a root pytest.py is test code, a hidden index flag is cleared, a stray process in the
    workdir is killed, and solve() keeps a failed checkout and the trajectory before grading."""

    def test_a_root_pytest_module_is_reset_as_test_code(self):
        self.assertIsNotNone(bench_swe.TEST_CODE.search("pytest.py"))
        self.assertIsNotNone(bench_swe.TEST_CODE.search("pkg/pytest.py"))
        self.assertIsNone(bench_swe.TEST_CODE.search("calc.py"))

    def test_a_root_pytest_internal_or_config_is_reset_but_a_src_package_is_not(self):
        # review (adversary): a root _pytest/, pluggy/ or iniconfig/ shadows the real one; pytest.toml is a config pytest reads
        for f in ["_pytest/__init__.py", "pluggy/__init__.py", "iniconfig.py", "pytest.toml", ".pytest.toml"]:
            self.assertIsNotNone(bench_swe.TEST_CODE.search(f), f)
        self.assertIsNone(bench_swe.TEST_CODE.search("src/_pytest/python.py"))
        self.assertIsNone(bench_swe.TEST_CODE.search("pkg/pluggy_util.py"))

    def test_a_root_module_the_run_imports_is_reset_as_test_code(self):
        # T-9070 review (adversary MEDIUM): a root unittest.py or doctest.py shadows the stdlib module the test runner
        # imports, and a root test.py or a sitecustomize.py is loaded by the interpreter itself; all are test code
        for f in ["unittest.py", "doctest.py", "test.py", "test/__init__.py", "sitecustomize.py", "usercustomize.py"]:
            self.assertIsNotNone(bench_swe.TEST_CODE.search(f), f)
        for f in ["src/unittest.py", "pkg/test.py", "pkg/sitecustomize.py", "calc.py"]:
            self.assertIsNone(bench_swe.TEST_CODE.search(f), f)

    def test_a_root_pytest_package_is_reset_as_test_code(self):
        # review (adversary HIGH): python -m pytest imports a root pytest/ package first, so its files are test code too
        for f in ["pytest/__init__.py", "pytest/__main__.py", "src/pytest/__init__.py"]:
            self.assertIsNotNone(bench_swe.TEST_CODE.search(f), f)

    def test_a_hidden_index_flag_is_cleared_so_the_edit_is_seen(self):
        subprocess.run(["git", "update-index", "--assume-unchanged", "calc.py"], cwd=self.root, check=True)
        with dockershim.Container("hidden", "img") as box:
            self.assertEqual(bench_swe._clear_flags(box), (0, ""))
        listing = subprocess.run(["git", "ls-files", "-v", "calc.py"], cwd=self.root, capture_output=True,
                                 text=True, check=True).stdout
        self.assertTrue(listing.startswith("H "), listing)

    @unittest.skipUnless(os.path.isdir("/proc/self"), "reap reads /proc: Linux only")
    def test_reap_kills_a_stray_in_the_workdir_and_spares_other_processes(self):
        real = os.path.realpath(self.root)
        if not reap_sees_this_process(real):
            self.skipTest("the reap shell has its own PID namespace on this host, so it cannot see a stray (T-14846)")
        stray = subprocess.Popen(["sleep", "30"], cwd=real)
        other = subprocess.Popen(["sleep", "30"], cwd=self.tmp)
        try:
            with dockershim.Container("stray", "img", workdir=real) as box:
                box.reap()
            self.assertEqual(stray.wait(timeout=10), -9)
            self.assertIsNone(other.poll())
        finally:
            for p in (stray, other):
                p.kill()
                p.wait()

    @unittest.skipUnless(os.path.isdir("/proc/self"), "reap reads /proc: Linux only")
    def test_reap_kills_a_stray_started_from_a_folder_under_the_workdir(self):
        # review (edge): cd /testbed/tests && (loop) & leaves the loop's cwd below the workdir, not at it
        real = os.path.realpath(self.root)
        if not reap_sees_this_process(real):
            self.skipTest("the reap shell has its own PID namespace on this host, so it cannot see a stray (T-14846)")
        sub = os.path.join(real, "tests")
        os.makedirs(sub)
        stray = subprocess.Popen(["sleep", "30"], cwd=sub)
        try:
            with dockershim.Container("substray", "img", workdir=real) as box:
                box.reap()
            self.assertEqual(stray.wait(timeout=10), -9)
        finally:
            stray.kill()
            stray.wait()

    def test_a_failed_base_checkout_is_a_harness_error_not_a_graded_result(self):
        bad = dict(ROWS[0], base_commit="0" * 40)
        res = self.run_swe([self.DONE], rows=[bad], n=1)
        r = res["results"][0]
        self.assertFalse(r.get("resolved"))
        self.assertTrue(r["reason"].startswith("harness error: RuntimeError: base checkout failed"), r["reason"])

    def test_the_trajectory_is_kept_when_grading_raises(self):
        with mock.patch.object(bench_swe, "_graded_diff", side_effect=RuntimeError("boom")):
            res = self.run_swe([self.FIX, self.DONE], n=1)
        r = res["results"][0]
        self.assertTrue(r["reason"].startswith("harness error: RuntimeError: boom"), r["reason"])
        self.assertTrue(os.path.isfile(os.path.join(self.out, "trajectories", r["instance_id"] + ".sampo.jsonl")))


class SweBench(FakeDocker):
    def test_fresh_box_cannot_read_baseline_bytecode(self):
        # An equal-size fix applied in the same second matches the timestamp and size in the old bytecode.
        def fixed_time(inst, files):
            return "touch -t 202501011200 calc.py && " + unittest_cmd(inst, files)

        replies = iter([self.FIX, self.DONE])
        with mock.patch.dict(os.environ, {"PYTHONPYCACHEPREFIX": os.path.join(self.tmp, "runner-cache")}), \
                mock.patch.object(m, "complete", lambda *a, **kw: next(replies)):
            res = bench_swe.run(model="fake", n=1, rows=ROWS, out_dir=self.out,
                                runner=fixed_time, harnesses=("sampo",))
        self.assertEqual(res["resolved"], 1, res)

    def test_a_fixed_instance_is_resolved_and_a_do_nothing_one_is_not(self):
        res = self.run_swe([self.FIX, self.DONE, self.DONE, self.DONE, self.DONE], n=2)
        by = {r["instance_id"]: r for r in res["results"]}
        self.assertEqual(len(by), 2, res)
        fixed = [r for r in by.values() if r["resolved"]]
        self.assertEqual(len(fixed), 1, res)
        self.assertEqual((fixed[0]["f2p"], fixed[0]["p2p"]), ([1, 1], [1, 1]))
        self.assertEqual(res["resolved"], 1)
        bad = next(r for r in by.values() if not r["resolved"])
        self.assertEqual(bad["f2p"], [0, 1])  # the F2P test still fails: graded by the instance's own tests
        self.assertIn("+    return a + b", fixed[0]["patch"])

    def test_results_and_trajectories_are_kept(self):
        res = self.run_swe([self.FIX, self.DONE], n=1)
        self.assertTrue(os.path.isfile(os.path.join(self.out, "results.jsonl")))
        with open(os.path.join(self.out, "results.jsonl")) as f:
            self.assertEqual(json.loads(f.readline())["instance_id"], res["results"][0]["instance_id"])
        traj = os.path.join(self.out, "trajectories", res["results"][0]["instance_id"] + ".sampo.jsonl")
        with open(traj) as f:
            text = f.read()
        self.assertEqual(res["results"][0]["harness"], "sampo")
        self.assertIn('"role": "tool"', text)
        self.assertIn("edit", text)

    def test_pulls_an_image_it_lacks_and_removes_it_after_but_keeps_one_it_found(self):
        self.run_swe([self.DONE], n=1)
        log = self.logged()
        self.assertIn("pull swebench/sweb.eval.x86_64.fake_1776_calc-0:latest", log)
        self.assertIn("rmi", log)
        self.assertIn("rm -f sampo-bench-", log)
        open(self.log, "w").close()
        os.environ["FAKE_HAVE"] = "1"
        self.addCleanup(os.environ.pop, "FAKE_HAVE", None)
        self.run_swe([self.DONE], n=1)
        self.assertNotIn("pull", self.logged())
        self.assertNotIn("rmi", self.logged())  # the user's own image is not ours to remove

    def test_the_default_pick_spans_repos(self):
        picked = bench_swe.pick(ROWS, 2)
        self.assertEqual({r["repo"] for r in picked}, {"fake/calc", "other/lib"})
        self.assertEqual(picked, bench_swe.pick(ROWS, 2))  # deterministic
        self.assertEqual(len(bench_swe.pick(ROWS, 99)), 3)

    def test_no_docker_stops_and_says_why(self):
        with mock.patch.dict(os.environ, {"SAMPO_DOCKER": os.path.join(self.tmp, "nope")}):
            with self.assertRaises(bench_swe.Stop) as e:
                self.run_swe([], n=1)
        self.assertIn("docker", str(e.exception))

    def test_the_disk_budget_stops_before_a_pull(self):
        with mock.patch.object(dockershim, "free_gb", lambda path=None: 12.0):
            res = self.run_swe([self.DONE], n=2)
        self.assertEqual(res["results"], [])
        self.assertIn("disk", res["stopped"])
        self.assertNotIn("pull", self.logged())

    def test_a_failed_pull_is_an_unresolved_instance_not_a_crash(self):
        os.environ["FAKE_PULL_FAIL"] = "1"
        self.addCleanup(os.environ.pop, "FAKE_PULL_FAIL", None)
        res = self.run_swe([], n=1)
        self.assertFalse(res["results"][0]["resolved"])
        self.assertIn("pull", res["results"][0]["reason"])

    def test_the_shim_edit_wants_one_match_and_refuses_paths_outside(self):
        with dockershim.Container("sampo-bench-t", "img", workdir="/testbed") as c:
            self.assertTrue(c.edit("calc.py", "return", "return  ").startswith("edited"))
            self.assertTrue(c.edit("calc.py", "zzz", "y").startswith("refused"))
            self.assertTrue(c.read("../etc/passwd", 1, 5).startswith("refused"))
            self.assertTrue(c.write("/etc/x", "y").startswith("refused"))
            self.assertIn("return", c.read("calc.py", 1, 5))
            self.assertIn("calc.py", c.search("def add", None))
            self.assertTrue(c.run("exit 3").startswith("exit 3"))

    def test_the_log_parser_reads_pytest_unittest_and_sympy_lines(self):
        out = ("=== short test summary info ===\nPASSED t/a.py::test_a\nFAILED t/a.py::test_b - boom\n"
               "test_x (m.C.test_x) ... ok\ntest_y (m.C) ... FAIL\ntest_sym ok\ntest_sym2 F\n")
        got = bench_swe.parse_log(out)
        self.assertEqual(got["t/a.py::test_a"], "PASSED")
        self.assertEqual(got["t/a.py::test_b"], "FAILED")
        self.assertEqual(got["test_x (m.C)"], "PASSED")
        self.assertEqual(got["test_y (m.C)"], "FAILED")
        self.assertEqual((got["test_sym"], got["test_sym2"]), ("PASSED", "FAILED"))

    def test_a_failed_test_stays_failed_when_a_later_line_says_passed(self):
        # adversary review (HIGH): a test's own print of "PASSED <id>" after its real FAILED must not flip the result,
        # and neither may an ok line for the same unittest id
        out = ("=== short test summary info ===\nFAILED t/a.py::test_b - boom\nPASSED t/a.py::test_b\n"
               "test_y (m.C.test_y) ... FAIL\ntest_y (m.C) ... ok\n")
        got = bench_swe.parse_log(out)
        self.assertEqual(got["t/a.py::test_b"], "FAILED")
        self.assertEqual(got["test_y (m.C)"], "FAILED")

    def test_a_passed_line_a_test_body_prints_before_the_summary_is_not_a_result(self):
        # T-14103 (T-9154): the model's own test prints "PASSED <id>"; only pytest's short summary section counts
        out = ("test_x.py::test_mine PASSED t/a.py::test_b\nPASSED t/a.py::test_b\n"
               "=== short test summary info ===\nFAILED t/a.py::test_b - boom\n")
        self.assertEqual(bench_swe.parse_log(out), {"t/a.py::test_b": "FAILED"})
        self.assertEqual(bench_swe.parse_log("PASSED t/a.py::test_c\n"), {})

    def test_a_long_test_file_list_runs_as_several_commands_that_cover_every_file(self):
        # T-14103 (T-9143): one command per group, each group under the count and size limits, none of the names lost
        files = [f"tests/test_{i:03d}.py" for i in range(120)]
        self.assertEqual(sum(len(g) for g in bench_swe._test_groups(files)), 120)
        groups = list(bench_swe._test_groups(files))
        self.assertGreater(len(groups), 2)
        self.assertTrue(all(len(g) <= 50 for g in groups), [len(g) for g in groups])
        self.assertEqual([f for g in groups for f in g], files)
        self.assertEqual(list(bench_swe._test_groups([])), [[]])
        box = _Box({})
        inst = {"base_commit": "abc123", "repo": "x/y", "test_patch": "".join(f"+++ b/{f}\n" for f in files)}
        bench_swe._run_tests(box, inst, lambda i, fs: "run " + " ".join(fs))
        ran = [c for c in box.cmds if c.startswith("run ")]
        self.assertEqual(len(ran), len(groups), ran)
        self.assertEqual(sorted(sum((c.split()[1:] for c in ran), [])), sorted(files))

    def test_every_timeout_reason_is_the_timeout_class(self):
        for why in ("the tests timed out after 60 s", "the test files could not be reset (timed out)",
                    "the test patch apply timed out"):
            self.assertEqual(bench_swe.classify({"resolved": False, "error": "", "reason": why}), "timeout", why)

    def test_test_output_never_sets_the_failure_class(self):
        """The reason embeds the tail of the test output; words the test printed ('timed out', 'docker:', 'F2P') must not
        pick the class, only the grader's own reason does."""
        tail = " (no test result parsed; output ends: 'connect timed out, docker: no route, P2P, no patch')"
        for reason, want in (("F2P test(s) fail" + tail, "wrong_fix"), ("a P2P test broke" + tail, "p2p_broke"),
                             ("the test patch doesn't apply: x" + tail, "other")):
            got = bench_swe.classify({"resolved": False, "error": "", "reason": reason})
            self.assertEqual(got, want, reason)

    BARE_EDIT = reply(tc("edit", file="calc.py", old="a - b", new="a + b"))
    STOP = {"text": "fixed", "tool_calls": [], "stop": "stop", "usage": {"in": 0, "out": 5}}

    def test_both_harnesses_run_per_instance_on_one_pull_and_are_tagged(self):
        seen = []
        replies = iter([self.BARE_EDIT, self.STOP, self.FIX, self.DONE])

        def complete(profile, msgs, **k):
            seen.append((msgs, k.get("tools")))
            return next(replies)
        with mock.patch.object(m, "complete", complete):
            res = bench_swe.run(model="fake", n=1, rows=ROWS, out_dir=self.out, runner=unittest_cmd)
        by = {r["harness"]: r for r in res["results"]}
        self.assertEqual(set(by), {"bare", "sampo"})
        self.assertTrue(by["bare"]["resolved"] and by["sampo"]["resolved"], res)
        self.assertEqual(self.logged().count("pull "), 1)
        for h in by:
            self.assertTrue(os.path.isfile(os.path.join(self.out, "trajectories", f"fake__calc-0.{h}.jsonl")))
        bare_msgs, bare_tools = seen[0]  # the control: three tools and no Smith prompt
        self.assertEqual({t["name"] for t in bare_tools}, {"read", "edit", "run"})
        self.assertNotIn("one action at a time", json.dumps(bare_msgs))
        self.assertIn("subtracts instead of adding", json.dumps(bare_msgs))
        rows = bench_swe.compare(res["results"])
        self.assertEqual(rows["delta"]["resolved_pct"], 0)
        self.assertEqual(rows["bare"]["n"], 1)
        self.assertIn("steps", rows["sampo"])

    def test_a_reasoning_budget_failure_is_its_own_class(self):
        def complete(profile, msgs, **k):
            raise m.ModelError("fake: reasoning used the whole budget: no text in 8192 tokens (think: false)")
        with mock.patch.object(m, "complete", complete):
            res = bench_swe.run(model="fake", n=1, rows=ROWS, out_dir=self.out, runner=unittest_cmd)
        self.assertEqual({r["failure"] for r in res["results"]}, {"reasoning_budget"})

    def test_the_prompt_goes_through_smiths_own_phase(self):
        seen = []
        replies = iter([self.DONE])

        def complete(profile, msgs, **k):
            seen.append(msgs)
            return next(replies)
        with mock.patch.object(m, "complete", complete):
            bench_swe.run(model="fake", n=1, rows=ROWS, out_dir=self.out, runner=unittest_cmd, harnesses=("sampo",))
        self.assertIn("subtracts instead of adding", json.dumps(seen[0]))
        self.assertIn("one action at a time", seen[0][0]["content"])  # Smith's ACT_PROMPT


class DjangoClobber(FakeDocker):
    """T-3775 / T-3860: the shim's edit and write must never put a notice or a half-read file into a package file."""

    def test_a_shell_notice_on_stderr_is_not_written_into_the_file(self):
        # the image's activation prefix prints to stderr; fetch read that notice as the file's text and edit wrote it back
        with dockershim.Container("sampo-bench-t", "img", workdir="/testbed", prefix="echo 'conda notice' >&2; ") as c:
            self.assertTrue(c.edit("calc.py", "return a - b", "return a + b").startswith("edited"))
        self.assertEqual(self.text("calc.py"), "def add(a, b):\n    return a + b\n")

    def test_stderr_from_any_container_shell_is_not_read_as_file_text(self):
        # T-6686 review: fetch's shell is a plain bash -c with no prefix; docker() joined its stderr into the read, and
        # edit wrote that back. BASH_ENV makes every container bash print a notice to stderr, as a locale warning would.
        notice = os.path.join(self.tmp, "notice.sh")
        with open(notice, "w") as f:
            f.write("echo 'container notice' >&2\n")
        with mock.patch.dict(os.environ, {"BASH_ENV": notice}):
            with dockershim.Container("sampo-bench-t", "img", workdir="/testbed") as c:
                self.assertTrue(c.edit("calc.py", "return a - b", "return a + b").startswith("edited"))
        self.assertEqual(self.text("calc.py"), "def add(a, b):\n    return a + b\n")

    def test_a_package_file_that_cannot_be_read_is_not_overwritten(self):
        with dockershim.Container("sampo-bench-t", "img", workdir="/testbed") as c:  # its start cleans the tree
            with open(self.path("pkg_init.py"), "w") as f:
                f.write("VERSION = (1, 0)\n\ndef f():\n    return VERSION\n")
            with mock.patch.object(dockershim.Container, "fetch", lambda self, rel: None):  # the read timed out
                out = c.write("pkg_init.py", "VERSION = (1, 0)\n")  # a truncated rewrite
        self.assertTrue(out.startswith("refused"), out)
        self.assertIn("def f", self.text("pkg_init.py"))

    def test_a_new_file_can_still_be_written_when_the_read_finds_nothing(self):
        with dockershim.Container("sampo-bench-t", "img", workdir="/testbed") as c:
            with mock.patch.object(dockershim.Container, "fetch", lambda self, rel: None):
                out = c.write("newmod.py", "X = 1\n")
        self.assertTrue(out.startswith("wrote"), out)
        self.assertEqual(self.text("newmod.py"), "X = 1\n")


class TrackedDiffOnly(FakeDocker):
    """T-3861: a model's scratch files are not part of its patch; only the tracked source changes are graded."""

    def test_an_untracked_scratch_file_stays_out_of_the_patch(self):
        script = [reply(tc("edit", file="calc.py", old="a - b", new="a + b"),
                        tc("write", file="scratch_notes.txt", content="my notes\n")), self.DONE]
        res = self.run_swe(script, n=1)
        patch = res["results"][0]["patch"]
        self.assertIn("+    return a + b", patch)
        self.assertNotIn("scratch_notes.txt", patch)


def patch_new(path, lines):
    """A git diff that creates path with these lines (the shape of an instance's test patch)."""
    return (f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n"
            f"@@ -0,0 +1,{len(lines)} @@\n" + "".join(f"+{x}\n" for x in lines))


BROKEN_P2P = ["import unittest", "import calc", "", "", "class T(unittest.TestCase):",
              "    def test_add(self):", "        self.assertEqual(calc.add(2, 3), 5)",
              "    def test_zero(self):", "        self.assertEqual(calc.add(0, 0), 0)",
              "    def test_broken(self):", "        self.assertEqual(1, 2)"]  # fails on the base image, before any edit


class BaselineExclusion(FakeDocker):
    """T-7604: a P2P test that already fails on the base image before any edit (matplotlib P2P 736/764) is not the
    model's to keep passing: it leaves the P2P count. A P2P test the model's edit breaks still counts."""

    def row(self):
        r = dict(ROWS[0])
        r["test_patch"] = patch_new("test_calc.py", BROKEN_P2P)
        r["PASS_TO_PASS"] = json.dumps(["test_zero (test_calc.T)", "test_broken (test_calc.T)"])
        return r

    def duplicate_row(self):
        row = self.row()
        row["PASS_TO_PASS"] = json.dumps(json.loads(row["PASS_TO_PASS"]) * 2)
        return row

    def test_duplicate_p2p_ids_are_counted_once_on_a_graded_patch(self):
        result = self.run_swe([self.FIX, self.DONE], rows=[self.duplicate_row()], n=1)["results"][0]
        self.assertTrue(result["resolved"], result)
        self.assertEqual(result["p2p"], [1, 1])
        self.assertEqual(result["excluded"], ["test_broken (test_calc.T)"])

    def test_duplicate_p2p_ids_are_counted_once_without_a_patch(self):
        result = self.run_swe([self.DONE], rows=[self.duplicate_row()], n=1)["results"][0]
        self.assertFalse(result["resolved"], result)
        self.assertEqual(result["p2p"], [0, 1])
        self.assertEqual(result["excluded"], ["test_broken (test_calc.T)"])

    def test_baseline_exclude_drops_a_p2p_test_that_fails_before_any_edit(self):
        res = self.run_swe([self.FIX, self.DONE], rows=[self.row()], n=1)
        r = res["results"][0]
        self.assertTrue(r["resolved"], r)
        self.assertEqual(r["p2p"], [1, 1])  # test_broken failed before the edit: left out of the count
        self.assertEqual(r["excluded"], ["test_broken (test_calc.T)"])

    def test_baseline_exclude_keeps_a_p2p_test_the_edit_breaks(self):
        broke = tc("edit", file="calc.py", old="a - b", new="a + b + 1")  # add(0, 0) is now 1: test_zero breaks
        res = self.run_swe([reply(broke), self.DONE], rows=[self.row()], n=1)
        r = res["results"][0]
        self.assertFalse(r["resolved"], r)
        self.assertEqual(r["p2p"], [0, 1])
        self.assertEqual(r["excluded"], ["test_broken (test_calc.T)"])

    def test_a_no_patch_run_counts_p2p_without_the_excluded_test(self):
        r = self.run_swe([self.DONE], rows=[self.row()], n=1)["results"][0]
        self.assertEqual(r["excluded"], ["test_broken (test_calc.T)"])
        self.assertEqual(r["p2p"], [0, 1])
        self.assertTrue(r["reason"].startswith("no patch"), r)


class NewSourceFiles(FakeDocker):
    """T-7605: git add -u dropped a model's new source file from the graded patch. A new source file is graded; scratch
    (notes, caches, a scratch folder) stays out."""

    def test_new_source_files_are_in_the_patch_and_scratch_is_not(self):
        script = [reply(tc("edit", file="calc.py", old="a - b", new="a + b"),
                        tc("write", file="helper.py", content="def helper():\n    return 1\n"),
                        tc("write", file="web/app.tsx", content="export const x = 1;\n"),
                        tc("write", file="pkg/build/gen.py", content="GEN = 1\n"),
                        tc("write", file="scratch/probe.py", content="print(1)\n"),
                        tc("write", file="scratch_notes.txt", content="my notes\n")), self.DONE]
        res = self.run_swe(script, n=1)
        patch = res["results"][0]["patch"]
        self.assertIn("+++ b/helper.py", patch)
        self.assertIn("+def helper():", patch)
        self.assertIn("+++ b/calc.py", patch)
        self.assertIn("+++ b/web/app.tsx", patch)  # T-7605 review: an extension outside a short list is still source
        self.assertIn("+++ b/pkg/build/gen.py", patch)  # a package's own build/ folder is source, not scratch
        self.assertNotIn("scratch_notes.txt", patch)
        self.assertNotIn("scratch/probe.py", patch)

    def test_a_pipe_or_socket_the_model_left_is_removed_and_its_other_work_is_graded(self):  # T-13929
        # git add -u refuses a tracked path that became a pipe ("can only add regular files"), and no clean lists one
        with dockershim.Container("pipes", "img", workdir=self.root) as box:
            base = box.exec_quiet("git rev-parse HEAD")[1].strip()
            for name in ("helper.py", "calc.py"):
                with open(os.path.join(self.root, name), "w") as f:
                    f.write("X = 1\n")
            os.makedirs(os.path.join(self.root, "sub"))
            os.remove(os.path.join(self.root, "calc.py"))
            for fifo in ("calc.py", "conftest.py", "sub/p"):
                os.mkfifo(os.path.join(self.root, fifo))
            here = os.getcwd()
            os.chdir(self.root)  # a socket's path has a length limit; a relative one always fits
            try:
                with socket.socket(socket.AF_UNIX) as s:
                    s.bind("sub/s")
            finally:
                os.chdir(here)
            patch = bench_swe._graded_diff(box, base)
        self.assertIn("+++ b/helper.py", patch)
        self.assertIn("deleted file mode 100644", patch)
        self.assertEqual(os.listdir(os.path.join(self.root, "sub")), [])
        self.assertFalse(os.path.exists(os.path.join(self.root, "conftest.py")))

    def test_a_new_file_alone_is_a_graded_patch_not_no_patch(self):
        script = [reply(tc("write", file="helper.py", content="def helper():\n    return 1\n")), self.DONE]
        r = self.run_swe(script, n=1)["results"][0]
        self.assertIn("+++ b/helper.py", r["patch"])
        self.assertNotEqual(r["reason"], "no patch", r)


class GradedDiff(unittest.TestCase):
    """T-8312 review: a new file that cannot be staged is an error, not a silent drop; the listing reads no stderr;
    a model's root-level scratch file is not graded as source."""

    def test_a_new_file_that_cannot_be_staged_fails_loudly(self):
        box = _Box({"literal-pathspecs add --": (None, ""), "ls-files": (0, "helper.py\0")})
        with self.assertRaises(RuntimeError):
            bench_swe._graded_diff(box, "basesha1")

    def test_a_timed_out_git_add_is_not_graded_as_a_partial_patch(self):
        box = _Box({"git add -u": (None, "")})
        with self.assertRaises(RuntimeError):
            bench_swe._graded_diff(box, "basesha1")
        self.assertFalse(any("git diff" in c for c in box.quiet + box.cmds), box.cmds)

    def test_the_index_flags_are_cleared_before_the_patch_is_read(self):
        # review (maintainer): a file marked assume-unchanged that the model edited is left out of git add -u and the diff
        # unless _graded_diff clears the flags first; deleting that call must fail here
        box = _Box({"ls-files -z": (0, "calc.py\0")})
        bench_swe._graded_diff(box, "basesha1")
        flags = next(i for i, c in enumerate(box.cmds) if "--no-assume-unchanged" in c)
        self.assertIn("--no-skip-worktree", box.cmds[flags], box.cmds)
        self.assertLess(flags, next(i for i, c in enumerate(box.cmds) if c.startswith("git add -u")), box.cmds)

    def test_a_file_name_that_starts_with_a_dash_reaches_update_index_after_a_separator(self):
        # review (edge, adversary): xargs without -- read a tracked '-n' as an option; the flags step takes it as a path
        box = _Box({"ls-files -z": (0, "-n\0calc.py\0")})
        bench_swe._clear_flags(box)
        self.assertIn("-- -n calc.py", box.cmds[0], box.cmds)

    def test_the_listing_goes_through_exec_quiet_and_reads_no_stderr(self):
        box = _Box({"ls-files": (0, "")})
        bench_swe._graded_diff(box, "basesha1")
        self.assertTrue(any("ls-files" in c for c in box.quiet), box.quiet)
        self.assertFalse(any("ls-files" in c for c in box.cmds), box.cmds)
        self.assertFalse(any("2>" in c for c in box.quiet + box.cmds), box.cmds)

    def test_the_patch_is_read_through_exec_quiet_against_the_base_commit(self):
        box = _Box({"git diff --cached": (0, "diff --git a/x b/x\n")})
        self.assertEqual(bench_swe._graded_diff(box, "basesha1"), "diff --git a/x b/x\n")
        self.assertTrue(any("git diff --cached --binary --no-ext-diff --no-textconv basesha1" in c for c in box.quiet),
                        box.quiet)
        self.assertFalse(any("HEAD" in c for c in box.quiet), box.quiet)

    def test_root_scratch_files_are_not_source_but_package_files_are(self):
        for p in ("reproduce_issue.py", "debug_fix.py", "scratch.py", "tmp_probe.py", "notes.json", "todo.txt"):
            self.assertFalse(bench_swe.is_source(p), p)
        for p in ("pkg/reproduce.py", "helper.py", "tryton.py", "pkg/notes.json"):
            self.assertTrue(bench_swe.is_source(p), p)

    def test_module_names_that_only_start_like_a_probe_are_source(self):
        for p in ("debugger.py", "tmpl.py", "reproducer.py", "pkg/debugger.py"):
            self.assertTrue(bench_swe.is_source(p), p)

    def test_build_text_is_source_and_a_note_is_not(self):
        for p in ("CMakeLists.txt", "requirements-dev.txt", "pkg/requirements.txt", "MANIFEST.in", "constraints.txt"):
            self.assertTrue(bench_swe.is_source(p), p)
        for p in ("notes.txt", "README.md", "docs/guide.rst", "pkg/__pycache__/x.pyc", "module.pyc"):
            self.assertFalse(bench_swe.is_source(p), p)

    def test_chunks_split_by_count_and_by_size_and_keep_every_path(self):
        paths = [f"f{i}.py" for i in range(5)]
        self.assertEqual([len(c) for c in bench_swe._chunks(paths, count=2)], [2, 2, 1])
        groups = list(bench_swe._chunks(["a" * 10 + ".py"] * 4, size=30))
        self.assertTrue(all(sum(len(q) + 1 for q in g) <= 30 for g in groups), groups)
        self.assertEqual(sum(len(g) for g in groups), 4)
        self.assertEqual(list(bench_swe._chunks([])), [])

    def test_must_raises_unless_the_step_exited_zero(self):
        self.assertEqual(bench_swe._must((0, "out\n"), "step"), "out\n")
        for bad in ((None, "timed out"), (1, "boom")):
            with self.assertRaises(RuntimeError):
                bench_swe._must(bad, "step")

    def test_a_timed_out_step_says_timed_out_not_failed_none(self):
        with self.assertRaises(RuntimeError) as ctx:
            bench_swe._must((None, "partial"), "git add -u")
        self.assertIn("git add -u timed out", str(ctx.exception))
        self.assertNotIn("(None)", str(ctx.exception))

    def test_new_source_files_are_added_as_literal_paths_and_the_patch_keeps_binaries(self):
        # review (edge): a[1].py is a glob and :x.py a magic pathspec unless the add is literal; a binary change needs
        # --binary or git apply rejects the patch as "Binary files differ"
        box = _Box({"ls-files --others --exclude-standard": (0, "a[1].py\0:odd.py\0")})
        bench_swe._graded_diff(box, "basesha1")
        adds = [c for c in box.cmds if c.startswith("git --literal-pathspecs add --")]
        self.assertEqual(len(adds), 1, box.cmds)
        self.assertIn("'a[1].py'", adds[0])
        self.assertIn(" :odd.py", adds[0])  # shlex leaves a bare ':' path unquoted; --literal-pathspecs makes it literal
        self.assertTrue(any("git diff --cached --binary --no-ext-diff --no-textconv basesha1" in c for c in box.quiet),
                        box.quiet)


class FreshGradingBox(FakeDocker):
    """T-9070 review (adversary HIGH, edge): the model's patch is graded in a fresh container of the image, so a git
    replace ref or config, a background process, or a gitignored file the model left in its own box never reaches the
    run. The model's box is removed before the grading box starts."""

    def test_the_patch_is_graded_in_a_second_container_started_after_the_models_box_is_removed(self):
        r = self.run_swe([self.FIX, self.DONE], n=1)["results"][0]
        self.assertTrue(r["resolved"], r)
        log = self.logged().splitlines()
        runs = [i for i, line in enumerate(log) if line.startswith("run -d --name") and "-base-" not in line]  # not the baseline's
        self.assertEqual(len(runs), 2, log)
        model_box, grade_box = (log[i].split()[3] for i in runs)
        self.assertIn("-grade-", grade_box)
        self.assertLess(log.index(f"rm -f {model_box}"), runs[1], log)
        self.assertIn(f"rm -f {grade_box}", log)

    def test_a_patch_that_does_not_apply_on_the_fresh_base_is_a_harness_error(self):
        with mock.patch.object(bench_swe, "_graded_diff", lambda box, base, *a: "diff --git a/nope.py b/nope.py\n"):
            r = self.run_swe([self.FIX, self.DONE], n=1)["results"][0]
        self.assertFalse(r["resolved"], r)
        self.assertIn("the model's patch apply on a fresh base failed", r["reason"])


class BaselineNote(unittest.TestCase):
    """T-8312 review: a baseline that cannot be read says why, and its note reaches the result; it is never silently
    an empty exclusion."""

    def inst(self):
        return dict(ROWS[0], PASS_TO_PASS=json.dumps(["test_zero (test_calc.T)", "test_other (test_calc.T)"]))

    def runner(self, inst, files):
        return "TESTCMD"

    def test_a_baseline_that_times_out_is_recorded_not_silent(self):
        box = _Box({"TESTCMD": (None, "")})
        excluded, note = bench_swe.baseline_failures(box, self.inst(), self.runner, seconds=5)
        self.assertEqual(excluded, set())
        self.assertEqual(note, "baseline not read: the tests timed out after 5 s")

    def test_a_baseline_that_prints_no_result_is_recorded(self):
        box = _Box({"TESTCMD": (0, "nothing useful\n")})
        excluded, note = bench_swe.baseline_failures(box, self.inst(), self.runner)
        self.assertEqual(excluded, set())
        self.assertEqual(note, "baseline not read: the run printed no test result")

    def test_a_p2p_test_the_baseline_never_names_is_kept_and_counted(self):
        box = _Box({"TESTCMD": (0, "test_zero (test_calc.T) ... ok\ntest_other (test_calc.T) ... FAIL\n")})
        inst = self.inst()
        inst["PASS_TO_PASS"] = json.dumps(["test_zero (test_calc.T)", "test_other (test_calc.T)",
                                           "test_never_run (test_calc.T)"])
        excluded, note = bench_swe.baseline_failures(box, inst, self.runner)
        self.assertEqual(excluded, {"test_other (test_calc.T)"})  # the explicit FAIL is excluded
        self.assertEqual(note, "1 of 3 P2P tests not named by the baseline, kept in the count")

    def test_an_explicit_baseline_failure_is_excluded_and_no_note_is_written(self):
        box = _Box({"TESTCMD": (0, "test_zero (test_calc.T) ... ok\ntest_other (test_calc.T) ... FAIL\n")})
        self.assertEqual(bench_swe.baseline_failures(box, self.inst(), self.runner),
                         ({"test_other (test_calc.T)"}, ""))

    def test_a_reset_that_times_out_or_fails_is_recorded_and_no_baseline_test_runs(self):
        # a null (timed-out) git code and a failed one both stop the baseline before its tests: no run on stale files
        for answer, word in (((None, ""), " (timed out)"), ((1, "boom"), "")):
            box = _Box({"git ls-tree": (0, "test_calc.py\0"), "git --literal-pathspecs checkout -q": answer})
            excluded, note = bench_swe.baseline_failures(box, self.inst(), self.runner)
            self.assertEqual(excluded, set())
            self.assertEqual(note, "baseline not read: the test files could not be reset" + word)
            self.assertFalse(any("TESTCMD" in c for c in box.cmds), box.cmds)


class ResetToBase(grading.ResetToBase, unittest.TestCase):
    pass


class ModelTestCode(grading.ModelTestCode, unittest.TestCase):
    pass


class ExecQuiet(grading.ExecQuiet, unittest.TestCase):
    pass


class BaselineRun(FakeDocker):
    """T-7604/T-8312: the baseline run is capped at BASELINE_SECONDS, runs once per instance, and its note reaches every
    harness's result (the 'baseline:' line of the report)."""

    def row(self):
        r = dict(ROWS[0])
        r["test_patch"] = patch_new("test_calc.py", BROKEN_P2P)
        r["PASS_TO_PASS"] = json.dumps(["test_zero (test_calc.T)", "test_broken (test_calc.T)", "test_never (test_calc.T)"])
        return r

    def test_the_baseline_is_capped_runs_once_and_its_note_reaches_every_result(self):
        real = bench_swe.baseline_failures
        with mock.patch.object(bench_swe, "baseline_failures", wraps=real) as base:
            res = self.run_swe([self.FIX, reply(), self.FIX, self.DONE], rows=[self.row()], n=1,
                               harnesses=("bare", "sampo"))
        self.assertEqual(base.call_count, 1, base.call_args_list)
        self.assertEqual(base.call_args.kwargs["seconds"], 1500)  # T-14215: the instance's limit, not a separate cap
        by = {r["harness"]: r for r in res["results"]}
        self.assertEqual(set(by), {"bare", "sampo"}, res)
        for h in ("bare", "sampo"):
            self.assertEqual(by[h]["baseline"], "1 of 3 P2P tests not named by the baseline, kept in the count", by[h])
            self.assertEqual(by[h]["excluded"], ["test_broken (test_calc.T)"], by[h])

    def test_a_failed_first_agent_keeps_the_baseline_for_the_next_harness(self):
        with mock.patch.object(bench_swe, "baseline_failures", return_value=(set(), "read once")) as base, \
                mock.patch.object(bench_swe, "agent_bare", side_effect=ValueError("no reply")):
            res = self.run_swe([self.FIX, self.DONE], rows=[self.row()], n=1, harnesses=("bare", "sampo"))
        self.assertEqual(base.call_count, 1)
        first, second = res["results"]
        self.assertIn("ValueError: no reply", first["reason"])
        self.assertEqual(second["baseline"], "read once")
        self.assertTrue(second["patch"])

    def test_a_git_step_that_fails_under_the_baseline_is_named_in_the_result_of_the_whole_solve(self):  # T-9099
        real, failed = dockershim.Container.exec_quiet, []

        def one_failed_read(box, cmd, *a, **kw):
            if not failed and cmd.startswith("git ls-tree"):
                failed.append(cmd)
                return 1, "fatal: index.lock exists"
            return real(box, cmd, *a, **kw)
        with mock.patch.object(dockershim.Container, "exec_quiet", one_failed_read):
            res = self.run_swe([self.FIX, self.DONE], rows=[self.row()], n=1)
        got = res["results"][0]
        self.assertEqual(len(failed), 1, "the git step failed once, under the baseline")
        self.assertEqual(got["baseline"], "baseline not read: the test files could not be reset", got)
        self.assertFalse(got.get("excluded"), "nothing is excused by a baseline that was not read")
        self.assertFalse(got["resolved"], "so the image's own broken test counts against the run")
        self.assertTrue(got["patch"], "the model still worked and was graded")

    def test_an_unread_baseline_reaches_every_result_and_excludes_nothing(self):
        note = "baseline not read: the tests timed out after 300 s"
        with mock.patch.object(bench_swe, "baseline_failures", return_value=(set(), note)):
            res = self.run_swe([self.FIX, reply(), self.FIX, self.DONE], rows=[self.row()], n=1,
                               harnesses=("bare", "sampo"))
        by = {r["harness"]: r for r in res["results"]}
        self.assertEqual(set(by), {"bare", "sampo"}, res)
        for h in ("bare", "sampo"):
            self.assertEqual(by[h]["baseline"], note, by[h])
            self.assertEqual(by[h]["excluded"], [], by[h])
            self.assertIn("P2P test broke", by[h]["reason"], by[h])

    def test_the_report_line_prints_the_baseline_note(self):
        r = bench_swe._blank(ROWS[0], {"name": "fake"}, "img", "sampo")
        r["baseline"] = "1 of 3 P2P tests not named by the baseline, kept in the count"
        self.assertIn("\n        baseline: 1 of 3 P2P tests not named by the baseline", bench_swe.line(r))
        r["baseline"] = ""
        self.assertNotIn("baseline:", bench_swe.line(r))


class VersionImport(FakeDocker):
    """T-3860: after the agent's edit a package file still imports its VERSION."""

    def test_an_edit_to_a_package_init_keeps_it_importable(self):
        with dockershim.Container("sampo-bench-t", "img", workdir="/testbed", prefix="echo 'notice' >&2; ") as c:
            os.makedirs(self.path("pkg"))  # after the start: the fake's start cleans untracked files
            with open(self.path("pkg/__init__.py"), "w") as f:
                f.write("VERSION = (1, 0)\nNAME = 'pkg'\n")
            self.assertTrue(c.edit("pkg/__init__.py", "NAME = 'pkg'", "NAME = 'pkg2'").startswith("edited"))
        r = subprocess.run(["python3", "-c", "from pkg import VERSION; print(VERSION)"], cwd=self.root,
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "(1, 0)"), r.stderr)


class GradedRoundThree(FakeDocker):
    """T-14103, T-14152, T-14180 and T-9051: the graded patch keeps a non-UTF-8 name, an ignored new source file and a
    probe-named file a graded file imports; a skipped baseline says so; a run with other scoring rules is not compared."""

    def head(self):
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.root, capture_output=True, text=True).stdout.strip()

    def test_a_graded_patch_keeps_non_utf8_names_ignored_source_and_imported_probes(self):
        base = self.head()
        with dockershim.Container("t-graded", "img") as box:  # the fake's start cleans untracked files: write after it
            with open(self.path(".gitignore"), "w") as f:
                f.write("local_*.py\n*.log\n")
            with open(self.path("local_image.py"), "w") as f:  # shipped by the image: the grade's fresh image has it too
                f.write("I = 0\n")
            image_ignored = bench_swe._ignored_files(box)
            with open(self.path("local_fix.py"), "w") as f:
                f.write("X = 1\n")
            with open(os.fsencode(self.path("")) + b"caf\xe9.py", "w") as f:
                f.write("Y = 2\n")
            with open(self.path("notes.txt"), "w") as f:
                f.write("a note\n")
            with open(self.path("debug_utils.py"), "w") as f:
                f.write("V = 3\n")
            with open(self.path("debug_fix.py"), "w") as f:
                f.write("W = 4\n")
            with open(self.path("calc.py"), "w") as f:
                f.write("import debug_utils\n\ndef add(a, b):\n    return a + b\n")
            dropped = []
            diff = bench_swe._graded_diff(box, base, dropped, image_ignored)
        self.assertIn("+X = 1", diff)
        self.assertNotIn("local_image.py", diff)  # the image's own ignored file is not the model's work
        self.assertIn("debug_utils.py", diff)
        self.assertNotIn("debug_fix.py", diff)
        self.assertNotIn("notes.txt", diff)
        self.assertEqual(dropped, ["notes.txt"])
        raw = diff.encode("utf-8", "surrogateescape")  # git writes the name octal-escaped in the header (caf\351.py)
        self.assertIn(b"+Y = 2", raw)
        fresh = tempfile.mkdtemp(prefix="sweb-fresh-")
        self.addCleanup(shutil.rmtree, fresh, True)
        subprocess.run(["git", "clone", "-q", self.root, fresh], check=True, capture_output=True)
        r = subprocess.run(["git", "apply", "--binary", "-"], input=raw, cwd=fresh, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(os.fsencode(fresh), b"caf\xe9.py")))
        self.assertTrue(os.path.isfile(os.path.join(fresh, "local_fix.py")))

    def test_a_skipped_baseline_is_recorded_and_no_baseline_test_runs(self):
        with mock.patch.object(bench_swe, "baseline_failures") as base:
            res = self.run_swe([self.FIX, self.DONE], rows=[ROWS[0]], n=1, no_baseline=True)
        self.assertEqual(base.call_count, 0)
        r = res["results"][0]
        self.assertEqual((r["baseline"], r["excluded"]), (bench_swe.NO_BASELINE, []), r)
        self.assertTrue(res["no_baseline"])

    def test_the_baseline_time_is_charged_to_each_harness_clock(self):
        # T-14215: one baseline, timed once; each harness's recorded seconds include it, so running first costs nothing
        def slow(box, inst, runner=None, seconds=1800):
            time.sleep(0.3)
            return set(), ""

        with mock.patch.object(bench_swe, "baseline_failures", slow):
            res = self.run_swe([self.FIX, reply(), self.FIX, self.DONE], rows=[ROWS[0]], n=1,
                               harnesses=("bare", "sampo"))
        self.assertEqual({r["harness"] for r in res["results"]}, {"bare", "sampo"})
        for r in res["results"]:
            self.assertGreaterEqual(r["seconds"], 0.3, r)

    def test_a_saved_run_with_other_scoring_rules_is_refused_not_compared(self):
        d = tempfile.mkdtemp(prefix="sweb-runs-")
        self.addCleanup(shutil.rmtree, d, True)
        for name, ver in (("old", None), ("new", bench_swe.SCORING)):
            os.makedirs(os.path.join(d, "bench-swe", name))
            with open(os.path.join(d, "bench-swe", name, "summary.json"), "w") as f:
                json.dump({"model": "m", "scoring": ver, "results": []}, f)
        with mock.patch.object(core, "state_dir", lambda: d):
            got = {row["run"]: row for row, _ in bench_swe.saved_runs()}
        self.assertIn("refused", got["old"])
        self.assertIn("compare", got["new"])

    def test_sphinx_testing_helpers_are_source_and_other_repos_testing_folders_are_reset(self):
        base = {"sphinx/testing/util.py"}
        self.assertFalse(bench_swe._reset_test_code("sphinx/testing/util.py", "sphinx-doc/sphinx", base))
        self.assertTrue(bench_swe._reset_test_code("sphinx/testing/util.py", "sphinx-doc/other", base))


class RunOverrides(unittest.TestCase):
    def test_the_container_run_takes_every_argument_smith_passes(self):
        from sampo import smith
        for name, mine in vars(bench_swe.DockerRun).items():
            base = vars(smith.Run).get(name)
            if name.startswith("__") or not callable(base):
                continue
            want, have = (list(inspect.signature(f).parameters) for f in (base, mine))
            self.assertEqual([x for x in want if x not in have], [], name)

    def test_a_patchs_new_file_is_not_written_over_one_that_is_there(self):
        box = mock.Mock(**{"rel.return_value": "a.py", "exists.return_value": True})
        run = object.__new__(bench_swe.DockerRun)
        run.box = box
        self.assertIn("refused", run.write("a.py", "x = 1\n", fresh=True))
        box.write.assert_not_called()
        run.write("a.py", "x = 1\n")
        box.write.assert_called_once_with("a.py", "x = 1\n")


class FixtureFolders(unittest.TestCase):
    def test_the_fake_docker_folder_is_removed_when_its_test_ends(self):  # T-14198: sweb- folders piled up in /tmp
        made = []

        class One(FakeDocker):
            def test_it(self):
                made.append(self.tmp)
        res = unittest.TestResult()
        One("test_it").run(res)
        self.assertEqual((res.errors, res.failures), ([], []), res.errors + res.failures)
        self.assertEqual(len(made), 1)
        self.assertFalse(os.path.exists(made[0]), "the fixture's sweb- folder is gone after its test")


if __name__ == "__main__":
    unittest.main()
