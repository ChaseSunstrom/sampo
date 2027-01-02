"""T-2605: the self-change gate's hook check (fmselfgate._slower) on a loaded bench: a hook that waits shows in the
median wall time even when load inflates the p95, and a small median wobble is noise.
T-2992: base and branch are benched interleaved over 3 pairs; only a rise seen in 2 of 3 pairs holds."""
# map-links: plugin/lib/sampo/louhi.py
# (T-3577: LoadedWallCheck execs louhi's planted hook wait; a louhi-only change must run it)
import contextlib
import json
import os
import subprocess
import threading
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)


_PRIO = mock.patch.dict(os.environ, {"FOREMAN_MERGE_PRIO": "off"})  # T-12423: the stubs here read the plain argv


def setUpModule():
    _PRIO.start()


def tearDownModule():
    _PRIO.stop()


class MergeWeight(unittest.TestCase):  # T-12423: the replay and the bench run at the merge's CPU weight, isolated as before
    def test_prio_the_replay_and_bench_run_in_the_weighted_scope_and_the_tree_sees_only_its_own_env(self):
        from sampo import core as c, selfgate as g
        ran = []

        def run(argv, **kw):
            ran.append((argv, kw["env"]))
            return mock.Mock(returncode=0, stdout='["ok"]' if "-c" in argv else "{}", stderr="")
        with mock.patch.dict(os.environ, {"FOREMAN_MERGE_PRIO": "", "XDG_RUNTIME_DIR": "/run/user/7"}), \
                mock.patch.object(c, "_prio_scope", return_value="/usr/bin/systemd-run"), \
                mock.patch.object(g.subprocess, "run", side_effect=run):
            g._run_chunk("/nonexistent", [("ls", "")])
            g._bench("/nonexistent")
        self.assertEqual(len(ran), 2)
        for argv, env in ran:
            self.assertEqual(argv[0], "/usr/bin/systemd-run")
            self.assertIn(f"CPUWeight={c.MERGE_CPU_WEIGHT}", argv)
            self.assertEqual(env["XDG_RUNTIME_DIR"], "/run/user/7", "systemd-run needs the user bus")
            inner = argv[argv.index("-i") + 1:]
            self.assertTrue(any(x.startswith("FOREMAN_STATE=") for x in inner))
            self.assertFalse([x for x in inner if x.startswith(("XDG_RUNTIME_DIR", "DBUS_"))], "the tree's code gets no bus")

    def test_prio_a_real_scope_gives_the_child_exactly_the_replays_env(self):
        import subprocess
        import sys
        from sampo import core as c, selfgate as g
        with mock.patch.dict(os.environ, {"FOREMAN_MERGE_PRIO": ""}):
            c._PRIO_CACHE.clear()
            self.addCleanup(c._PRIO_CACHE.clear)
            want = {"PATH": os.environ["PATH"], "HOME": "/x y", "FOREMAN_STATE": "/s"}
            argv, env = g._at_merge_weight([sys.executable, "-I", "-c", "import os, json; print(json.dumps(dict(os.environ)))"], want)
            got = json.loads(subprocess.run(argv, env=env, capture_output=True, text=True, timeout=60).stdout)
        got.pop("LC_CTYPE", None)  # python's own C-locale coercion
        self.assertEqual(got, want)


class BenchCase(unittest.TestCase):
    def setUp(self):
        import tempfile
        super().setUp()
        # T-14276: a stubbed bench still takes the real fair lock. Give it private state.
        state = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(mock.patch.dict(os.environ, FOREMAN_STATE=state))


class PipelineRatchet(BenchCase):
    """T-9047. Judge the whole fixture, including lanes that need closing after a merge."""

    def test_pipeline_pairs_queue_behind_other_benches_and_still_run_side_by_side(self):
        from concurrent.futures import ThreadPoolExecutor
        from sampo import selfgate as g
        queued = threading.Event()
        both = threading.Barrier(2, timeout=10)
        calls, phases = [], []

        def phase(name):
            phases.append(name)
            if name == "bench":
                queued.set()

        def run(tree):
            calls.append(tree)
            both.wait()
            return {"land": 1.0}

        with mock.patch.object(g, "BENCH_PHASE", phase), ThreadPoolExecutor(1) as pool:
            with g.c.fair_lock(os.path.join(g.c.state_dir(), "bench"), timeout=10):
                check = pool.submit(g.pipeline_rows, "base", "new", g.PIPELINE_FILES[:1], run)
                check.add_done_callback(lambda f: queued.set())
                self.assertTrue(queued.wait(10))
                self.assertFalse(calls, "the pair ran while another timing held the machine")
                self.assertEqual(phases, ["bench"])
            self.assertEqual(check.result(12), [])
        self.assertCountEqual(calls, ["base", "new"])
        self.assertEqual(phases, ["bench", "hold"])
        self.assertFalse(g.QUIET.bench)

    def test_pipeline_wait_timeout_is_a_hold_and_unrelated_changes_take_no_ticket(self):
        from sampo import selfgate as g
        with mock.patch.object(g.c, "fair_lock", side_effect=g.c.LockTimeout("busy")) as lock:
            run = mock.Mock(return_value={"land": 1.0})
            self.assertEqual(g.pipeline_rows("base", "new", ["docs/a.md"], run), [])
            lock.assert_not_called()
            with self.assertRaisesRegex(RuntimeError, "bench lock"):
                g.pipeline_rows("base", "new", g.PIPELINE_FILES, run)
            run.assert_not_called()
            self.assertFalse(g.QUIET.bench)

    def snapshot(self, **updates):
        return {"runs": 3, "bench": dict({"brief": 1.0, "land": 10.0, "merged": 2.0}, **updates)}

    def test_pipeline_ratchet_cannot_creep_or_update_an_unrelated_stage_on_refusal(self):
        from bench_pipeline import judge
        ref = self.snapshot()
        inside = judge(self.snapshot(land=11.5, merged=1.9), ref)
        self.assertEqual(inside["regressions"], [])
        self.assertEqual(inside["record"], self.snapshot(merged=1.9)["bench"])
        slowed = judge(self.snapshot(brief=0.8, land=11.51, merged=2.2), inside)
        self.assertEqual(slowed["regressions"], ["land", "merged"])
        self.assertEqual(slowed["record"], inside["record"])
        with self.assertRaises(ValueError):
            judge(self.snapshot(), slowed)

    def rows(self, pairs, files=("plugin/lib/sampo/lanes.py",)):
        """The gate's pipeline rows when each pair of runs gives (base, branch), and how many runs were made."""
        from sampo import selfgate
        runs = {"base": [a for a, _ in pairs], "new": [z for _, z in pairs]}
        made = []

        def run(tree):
            made.append(tree)
            return runs[tree].pop(0)
        return selfgate.pipeline_rows("base", "new", files, run), len(made)

    def test_pipeline_ratchet_the_gate_refuses_a_branch_that_slows_a_stage_in_two_pairs(self):
        fast, slow = {"brief": 0.3, "land": 4.0, "merged": 2.4}, {"brief": 0.35, "land": 5.4, "merged": 2.5}
        got, made = self.rows([(fast, slow), (fast, slow)])
        self.assertEqual(made, 4)
        self.assertEqual(len(got), 1, got)
        self.assertRegex(got[0], r"^pipeline land 4\.0 -> 5\.4 CPU s .*\+35%")
        self.assertEqual(self.rows([(fast, slow), (fast, fast)]), ([], 4), "a rise in one pair is noise")
        self.assertEqual(self.rows([(fast, dict(fast, land=4.9))]), ([], 2), "inside the margin")
        self.assertEqual(self.rows([(fast, slow)], ("plugin/lib/sampo/board.py", "docs/a.md")), ([], 0), "no pipeline file")

    def test_pipeline_ratchet_a_branch_with_no_figures_is_refused_and_a_base_with_none_judges_nothing(self):
        from sampo import selfgate
        fast, notes = {"brief": 0.3, "land": 4.0}, []

        def rows(base, new, base_own=(), new_own=()):
            notes.clear(), said.clear()
            runs = {"base": list(base), "new": list(new), "base on own": list(base_own), "new on own": list(new_own)}
            got = selfgate.pipeline_rows("base", "new", selfgate.PIPELINE_FILES[:1], lambda t: runs[t].pop(0), say=said.append,
                                         note=lambda **d: notes.append(d), own=lambda: contextlib.nullcontext(("base on own", "new on own")))
            self.assertFalse(any(runs.values()), f"every run given was made: {runs}")
            return got
        said = []
        bad = "exit 1: AttributeError: lanes has no brief"
        got = rows([fast], [bad, bad], [fast], [bad, "exit 2: gone"])
        self.assertRegex(got[0], r"^pipeline: .*land 4\.0 CPU s.*on trunk's fixture: exit 1: Attr.*; on its own fixture: exit 2: gone")
        self.assertEqual(notes, [{"judged": True, "why": "no figures from the branch", "base": fast,
                                  "said": f"on trunk's fixture: {bad}; on its own fixture: exit 2: gone"}])
        self.assertFalse(selfgate._standing_ok("main", "", got, []), "no standing yes passes it")
        self.assertEqual((rows([fast], [bad, fast]), notes), ([], []), "the second try had them")
        self.assertEqual((rows([bad], [fast]), notes), ([], [{"judged": False, "why": "no figures from the base", "said": bad}]))
        # a branch that fits only its own fixture is compared there with trunk's code on it: a lighter one helps both alike
        light, slow = {"brief": 0.1, "land": 1.0}, {"brief": 0.1, "land": 1.5}
        only = {"judged": True, "why": "the branch runs on its own fixture only", "base": light, "branch": light, "said": bad}
        self.assertEqual((rows([fast], [bad, bad], [light], [light]), notes, said), ([], [only], []), "as fast: passed, and logged")
        got = rows([fast], [bad, bad], [light, light], [slow, slow])
        self.assertRegex(got[0], r"^pipeline land 1\.0 -> 1\.5 CPU s on the branch's own fixture lanes", "faster than trunk on trunk's")
        self.assertEqual(notes, [dict(only, branch=slow)])
        self.assertEqual(rows([fast], [bad, bad], [light, light], [slow, light]), [], "slower in one pair is noise there too")
        self.assertTrue(rows([fast], [bad, bad], [light, bad, bad], [slow, slow]), "over once, then trunk's code stops: no way out")
        self.assertEqual((rows([fast], [bad, bad], [bad, light], [light]), said), ([], []), "trunk's code gets a second try there")
        self.assertEqual(rows([fast], [bad, bad], [bad, "exit 3: no such lane"], [light]), [], "trunk can't run on it: nothing to compare")
        self.assertRegex(said[0], r"speed was not compared: .*trunk's fixture lanes \(exit 1: Attr.*branch's \(exit 3: no such lane\)")
        self.assertEqual((len(said), notes[0]["judged"]), (1, False))
        self.assertIn("the fixture lanes", rows([fast], [bad, bad], [bad, bad], [bad, bad])[0], "neither runs on it: refused")
        wall = f"{selfgate.PAST_WALL} of 420 s"
        self.assertIn(wall, rows([fast], [wall, wall])[0], "past the wall is slow, no misfit: its own fixture is not asked")

    def test_pipeline_ratchet_times_the_branchs_code_on_the_bases_fixture(self):
        """A branch that doubles the cost and makes LandCase four times lighter reads as faster on its own fixture."""
        import tempfile
        from sampo import selfgate
        bench = ("import json, os, sys\nhere = os.path.dirname(os.path.abspath(__file__))\n"
                 "sys.path[:0] = [here, os.path.join(here, '..', 'lib')]\nimport speed, test_lane_land\n"
                 "print(json.dumps({'bench': {'land': float(speed.COST * test_lane_land.WORK)}}))\n")
        with tempfile.TemporaryDirectory() as tmp:
            trees = []
            for name, cost, work in (("a", 1, 4), ("z", 2, 1)):
                tree = os.path.join(tmp, name, "plugin")
                for rel, text in (("tests/bench_pipeline.py", bench), ("tests/test_lane_land.py", f"WORK = {work}\n"),
                                  ("lib/speed.py", f"COST = {cost}\n")):
                    os.makedirs(os.path.dirname(os.path.join(tree, rel)), exist_ok=True)
                    with open(os.path.join(tree, rel), "w") as f:
                        f.write(text)
                trees.append(tree)
            self.assertEqual(selfgate.pipeline_rows(*trees, selfgate.PIPELINE_FILES[:1]), [], "each on its own fixture: hidden")
            with open(os.path.join(trees[1], selfgate.PIPELINE_BENCH), "a") as f:
                f.write("sys.exit('the branch rewrote the bench')\n")
            with selfgate._same_fixture(*trees, tmp) as (base, branch), selfgate._same_fixture(*trees, tmp, tests=trees[1]) as own:
                self.assertRegex(selfgate.pipeline_rows(base, branch, selfgate.PIPELINE_FILES[:1])[0], r"^pipeline land 4\.0 -> 8\.0")
                self.assertEqual([selfgate._pipeline_run(t) for t in own], [{"land": 1.0}, {"land": 2.0}],
                                 "trunk's code and the branch's on the branch's tests folder, timed by the base's bench")
            with open(os.path.join(trees[1], "tests", "test_lane_land.py")) as f:
                self.assertEqual(f.read(), "WORK = 1\n", "the branch's own tree keeps its tests")

    def test_pipeline_ratchet_reaches_the_gate_and_no_standing_yes_passes_it(self):
        from sampo import selfgate
        files = ["plugin/lib/sampo/train.py"]
        with mock.patch.object(selfgate, "cached_hook_map", return_value={"Stop": ["plugin/lib/sampo/core.py"]}):
            self.assertTrue(selfgate.timing_due(None, "main", "base", files)[0], "a live batch is timed for its pipeline files")
            self.assertFalse(selfgate.timing_due(None, "main", "base", ["plugin/lib/sampo/board.py"])[0])
        self.assertFalse(selfgate._standing_ok("main", "", ["pipeline land 4.0 -> 5.4 CPU s"], []))
        self.assertIn(selfgate.PIPELINE_BENCH, selfgate.HARNESS, "the base's bench judges the branch")

    def test_pipeline_ratchet_the_bench_counts_cpu_when_asked(self):
        import io
        import sys
        import bench_pipeline as bench
        servers = []

        def once(*a):
            servers.append(os.environ.get("FOREMAN_FORK_CLI"))
            return self.snapshot(land=2.0 if a else 9.0)["bench"]
        with (mock.patch.object(bench, "run_once", side_effect=once), mock.patch.dict(os.environ, {"FOREMAN_FORK_CLI": ""}),
              mock.patch.object(sys, "argv", ["bench_pipeline.py", "--runs", "3", "--cpu"]),
              mock.patch.object(sys, "path", sys.path.copy()), mock.patch.object(sys, "stdout", io.StringIO()) as out):
            self.assertEqual(bench.main(), 0)
        self.assertEqual(json.loads(out.getvalue())["bench"]["land"], 2.0)
        self.assertEqual(servers, ["0"] * 3, "a fork server's workers are nobody's children here: every stage read 0")

    def test_pipeline_ratchet_a_run_with_no_figures_says_why_and_writes_beside_its_tree(self):
        import tempfile
        from sampo import selfgate
        with tempfile.TemporaryDirectory() as tmp:
            tree = os.path.join(tmp, "plugin")
            os.makedirs(os.path.join(tree, "tests"))
            for body, said in (("import sys; sys.exit('no lane: ' + __import__('tempfile').gettempdir())", f"no lane: {tmp}/fm-gate-pipe-"),
                               ("print('{\"bench\": {\"land\": 0.0}}')", "'land': 0.0")):
                with open(os.path.join(tree, selfgate.PIPELINE_BENCH), "w") as f:
                    f.write(body + "\n")
                self.assertIn(said, selfgate._pipeline_run(tree))
            with open(os.path.join(tree, selfgate.PIPELINE_BENCH), "w") as f:
                f.write("import time; time.sleep(30)\n")
            with mock.patch.object(selfgate, "PIPELINE_WALL_S", 0.5):
                self.assertEqual(selfgate._pipeline_run(tree), f"{selfgate.PAST_WALL} of 0.5 s")

    def test_pipeline_ratchet_can_remeasure_a_fast_reference_without_weakening_comparisons(self):
        import io
        import sys
        import tempfile
        from pathlib import Path
        import bench_pipeline as bench

        def measure(times, *args):
            rows = [self.snapshot(land=t)["bench"] for t in times]
            with (mock.patch.object(bench, "run_once", side_effect=rows),
                  mock.patch.object(sys, "argv", ["bench_pipeline.py", "--runs", "3", *args]),
                  mock.patch.object(sys, "path", sys.path.copy()),
                  mock.patch.object(sys, "stdout", io.StringIO()) as out,
                  mock.patch.object(sys, "stderr", io.StringIO()) as err):
                code = bench.main()
            return code, json.loads(out.getvalue()), err.getvalue()

        with tempfile.TemporaryDirectory() as directory:
            old = Path(directory, "old.json")
            pinned = bench.judge(self.snapshot(land=6), self.snapshot())
            old.write_text(json.dumps(pinned))
            code, refusal, hint = measure([10, 10, 10], "--against", str(old))
            self.assertEqual((code, refusal["regressions"]), (1, ["land"]))
            self.assertEqual(refusal["record"], pinned["record"])
            self.assertIn("without --against", hint)
            self.assertIn("trusted reference", hint)

            # An independent measurement on the trusted checkout drops the anomalous record.
            code, fresh, _ = measure([6, 10, 10])
            self.assertEqual((code, fresh), (0, self.snapshot()))
            self.assertEqual(json.loads(old.read_text()), pinned)
            new = Path(directory, "new.json")
            new.write_text(json.dumps(fresh))
            self.assertEqual(measure([10, 10, 10], "--against", str(new))[0], 0)
            self.assertEqual(measure([12, 12, 12], "--against", str(new))[0], 1)

    def test_pipeline_ratchet_needs_complete_comparable_samples(self):
        from bench_pipeline import judge
        for bad in (None, False, 0, -5, "1", float("nan"), float("inf")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                judge(self.snapshot(brief=bad), self.snapshot())
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                judge(self.snapshot(), self.snapshot(merged=bad))
        for invalid in ({"runs": 1}, {"runs": 5}, {"runs": True}, {"bench": {"land": 5}}, {"record": {}}):
            with self.assertRaises(ValueError):
                judge(self.snapshot(), {**self.snapshot(), **invalid})


class LoadedWallCheck(unittest.TestCase):
    def test_a_waiting_hook_is_caught_when_load_inflates_the_base_p95(self):  # T-2605: the LeanKind flake
        from sampo import selfgate as g
        base = {"Stop": {"p95": 400.0, "p50": 50.0, "cpu_p95": 30.0, "load": 3.0, "budget": 150}}
        rows = g._slower(base, {"Stop": {"p95": 600.0, "p50": 300.0, "cpu_p95": 31.0, "load": 3.0, "budget": 150}})
        self.assertIn("Stop", rows)
        self.assertIn("50.0 -> 300.0", rows["Stop"])
        self.assertEqual(g._slower(base, {"Stop": {"p95": 450.0, "p50": 70.0, "cpu_p95": 31.0, "load": 3.0,
                                                   "budget": 150}}), {}, "a 20 ms median wobble is load noise")

    def planted_wait(self, age):
        """(seconds slept, stderr) of the exam's planted hook line at load 3 per CPU, in a process `age` seconds old
        (None: /proc unreadable). T-3629: it feeds the snippet a known /proc/self/stat and /proc/uptime."""
        import io
        import os
        from sampo import core as c, louhi
        _, old, new = next(e for m in louhi.GATE_MUTATIONS if m[0] == "hook-delay" for e in m[3])
        code = new[len(old):]  # T-3577: what the mutation adds past its anchor, however many lines the anchor is
        tck = os.sysconf("SC_CLK_TCK")
        files = {"/proc/uptime": "1000.00 5000.00\n",
                 "/proc/self/stat": "1 (a b) S " + " ".join(["0"] * 18) + f" {round((1000 - (age or 0)) * tck)} 0\n"}

        def fake_open(path, *a, **k):
            if age is None or path not in files:
                raise OSError(path)
            return io.StringIO(files[path])
        waits, err = [], io.StringIO()
        with mock.patch.dict(os.environ, FOREMAN_HOST="load=48,cpus=16"), mock.patch("builtins.open", fake_open), \
                mock.patch("sys.stderr", err):
            exec(code.replace("\n    ", "\n").lstrip(), {"time": mock.Mock(sleep=waits.append), "c": c, "os": os,
                                                          "sys": __import__("sys")})
        return waits[0], err.getvalue()

    def test_the_planted_wait_is_three_times_the_hook_age_between_the_load_scaled_floor_and_a_cap(self):  # T-3629
        self.assertAlmostEqual(self.planted_wait(0.5)[0], 1.5, places=2)  # 3 x age, over the load-scaled 0.75 s
        self.assertAlmostEqual(self.planted_wait(0.1)[0], 0.75, places=2)  # the floor: 0.25 s x 48/16 load
        self.assertAlmostEqual(self.planted_wait(20.0)[0], 3.0, places=2)  # the cap: 160 bench runs fit the timeout
        wait, err = self.planted_wait(None)  # no /proc: the load-scaled wait, said aloud
        self.assertAlmostEqual(wait, 0.75, places=2)
        self.assertIn("no /proc", err)

    def test_the_exams_planted_wait_still_doubles_a_hook_slowed_by_load_3_per_cpu(self):  # T-3605: the train's flake
        from sampo import selfgate as g
        waits = [self.planted_wait(0.3)[0]]
        base = {"Stop": {"p50": 300.0, "cpu_p50": 40.0, "cpu_p95": 45.0, "load": 3.0}}  # its fastest hook, past 250 ms
        self.assertIn("Stop", g._slower(base, {"Stop": dict(base["Stop"], p50=300.0 + waits[0] * 1000)}))


class BenchIsolation(unittest.TestCase):
    def test_bench_isolated_from_the_callers_state(self):
        import tempfile
        from sampo import selfgate as g
        with tempfile.TemporaryDirectory() as outer, mock.patch.dict(os.environ, FOREMAN_STATE=outer):
            for case in (MachineAndSpread, BaseCache, MedianCpu, Interleaved, AaFixtures):
                with self.subTest(case=case.__name__):
                    fixture = case()
                    try:
                        fixture.setUp()
                        with mock.patch.object(g, "_bench", return_value=({}, {})):
                            g._paired("base", "new")
                        self.assertTrue(os.path.isdir(os.path.join(g.c.state_dir(), "bench")))
                        self.assertEqual(os.listdir(outer), [])
                    finally:
                        fixture.doCleanups()
                    self.assertEqual(g.c.state_dir(), outer)

    def test_the_bench_children_get_a_scratch_home_so_an_install_step_leaves_the_real_launcher(self):  # T-14002
        from sampo import selfgate as g
        real = os.path.realpath(os.path.expanduser("~"))
        envs = []

        def run(cmd, **kw):
            envs.append(kw["env"])
            return mock.Mock(returncode=0, stdout="{}", stderr="")
        with mock.patch.object(g.subprocess, "run", side_effect=run):
            g._bench("/nonexistent")
            g._hook_modules("/nonexistent")
        self.assertEqual(len(envs), 2)
        for env in envs:
            self.assertNotEqual(os.path.realpath(env["HOME"]), real, "a child's install writes its own home")
            self.assertEqual(os.path.dirname(env["HOME"]), os.path.dirname(env["FOREMAN_HOME"]), "both in its state folder")
            self.assertFalse(os.path.exists(os.path.join(env["HOME"], ".local", "bin", "sampo")))


class Interleaved(BenchCase):  # T-2992: fake benches with fixed timings, never real load
    def run_pairs(self, base_p95, branch_p95):
        """The rows `_paired` holds when the base's benches read base_p95 in turn and the branch's branch_p95."""
        from sampo import selfgate as g
        calls, seq = [], {"base": iter(base_p95), "new": iter(branch_p95)}

        def bench(tree):
            calls.append(tree)
            return {"Stop": {"p95": next(seq[tree]), "load": 0, "budget": 500}}, {}
        with mock.patch.object(g, "_bench", bench):
            rows, _, _ = g._paired("base", "new")
        return rows, calls

    def test_the_trees_are_benched_in_turn_three_pairs(self):
        rows, calls = self.run_pairs([100] * 3, [100] * 3)
        self.assertEqual(calls, ["base", "new"] * 3)
        self.assertEqual(rows, {})

    def test_a_rise_in_one_pair_is_load_noise(self):
        self.assertEqual(self.run_pairs([100, 100, 100], [300, 100, 100])[0], {})

    def test_a_rise_in_two_of_three_pairs_is_chance(self):  # T-3131: 16 hooks x 3 pairs make 2-of-3 likely by chance
        self.assertEqual(self.run_pairs([100, 100, 100], [300, 100, 300])[0], {})

    def test_a_real_rise_in_every_pair_holds(self):
        rows, _ = self.run_pairs([100, 100, 100], [200, 210, 220])
        self.assertIn("Stop", rows)
        self.assertIn("100", rows["Stop"])


class MedianCpu(BenchCase):  # T-3131: the p95 of 10 runs is the slowest run; the median CPU time is steady
    def test_the_median_cpu_time_is_judged_when_both_sides_have_it(self):
        from sampo import selfgate as g
        base = {"Stop": {"p95": 100.0, "cpu_p95": 100.0, "cpu_p50": 60.0, "load": 0, "budget": 500}}
        spike = {"Stop": {"p95": 140.0, "cpu_p95": 140.0, "cpu_p50": 61.0, "load": 0, "budget": 500}}
        self.assertEqual(g._slower(base, spike), {}, "one slow run moves the p95, not the median")
        # a bigger one-pair jump trips the tail bar in that pair, and _paired's every-pair rule drops it
        with mock.patch.object(g, "_bench", side_effect=[(base, {}), ({"Stop": dict(spike["Stop"], p95=180.0)}, {}),
                                                          (base, {}), (base, {}), (base, {}), (base, {})]):
            self.assertEqual(g._paired("base", "new")[0], {})
        real = {"Stop": {"p95": 101.0, "cpu_p95": 101.0, "cpu_p50": 80.0, "load": 0, "budget": 500}}
        self.assertIn("60.0 -> 80.0", g._slower(base, real)["Stop"])

    def test_a_hook_that_waits_holds_on_a_quiet_bench(self):  # T-3131 review: CPU time misses a sleep or an I/O wait
        from sampo import selfgate as g
        base = {"Stop": {"p50": 60.0, "p95": 70.0, "cpu_p95": 60.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        waits = {"Stop": {"p50": 100.0, "p95": 110.0, "cpu_p95": 60.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        self.assertIn("wall", g._slower(base, waits)["Stop"])

    def test_a_slowdown_in_the_tail_alone_holds(self):  # T-3131 review: extra work on a few calls leaves the median
        from sampo import selfgate as g
        base = {"Stop": {"p50": 60.0, "p95": 100.0, "cpu_p95": 100.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        tail = {"Stop": {"p50": 60.0, "p95": 200.0, "cpu_p95": 200.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        self.assertIn("tail", g._slower(base, tail)["Stop"])
        wobble = {"Stop": {"p50": 60.0, "p95": 130.0, "cpu_p95": 130.0, "cpu_p50": 55.0, "load": 0.4, "budget": 500}}
        self.assertEqual(g._slower(base, wobble), {}, "a +30% max of 10 runs is the noise the median basis avoids")

    def test_an_old_bench_without_the_median_is_judged_as_before(self):
        from sampo import selfgate as g
        base = {"Stop": {"p95": 100.0, "load": 0, "budget": 500}}
        self.assertIn("Stop", g._slower(base, {"Stop": {"p95": 130.0, "load": 0, "budget": 500}}))

    def test_the_bench_reports_the_median_cpu_time(self):
        import os
        src = open(os.path.join(os.path.dirname(__file__), "bench_hooks.py"), encoding="utf-8").read()
        self.assertIn('"cpu_p50"', src)


class AaFixtures(BenchCase):  # T-3131: the same tree benched against itself (with cpu_p50), 2026-11-05 UTC, load ~2 per core
    def test_identical_trees_hold_nothing(self):
        import json
        import os
        from sampo import selfgate as g
        d = os.path.join(os.path.dirname(__file__), "fixtures", "selfgate-aa")
        seq = {"base": iter([f"{i}a" for i in (1, 2, 3)]), "new": iter([f"{i}b" for i in (1, 2, 3)])}

        def bench(tree):
            with open(os.path.join(d, next(seq[tree]) + ".json"), encoding="utf-8") as f:
                return json.load(f)["bench"], {}
        with mock.patch.object(g, "_bench", bench):
            rows, _, _ = g._paired("base", "new")
        self.assertEqual(rows, {})


class MachineAndSpread(BenchCase):
    """T-3091: a rise holds only past RISE plus that hook's spread across the base's own benches (the base against itself
    in the same window, no extra bench), and after dividing out the median ratio across all hooks on a loaded bench."""
    FIX = os.path.join(os.path.dirname(__file__), "fixtures")
    FIELDS = ("p50", "p95", "cpu_p50", "cpu_p95")

    def aa(self, name):
        with open(os.path.join(self.FIX, "selfgate-aa", name + ".json"), encoding="utf-8") as f:
            return json.load(f)["bench"]

    def scaled(self, bench, ratio):
        """bench with each hook's timings times ratio[hook] (ratio['*'] for the others)."""
        out = {}
        for k, v in bench.items():
            r = ratio.get(k, ratio.get("*", 1.0))
            out[k] = dict(v, **{f: round(v[f] * r, 3) for f in self.FIELDS if f in v})
        return out

    def pairs(self, base, branch):
        """The rows `_paired` holds when its benches read base[i] then branch[i], i in turn; the call count too."""
        from sampo import selfgate as g
        seq, calls = {"base": iter(base), "new": iter(branch)}, []

        def bench(tree):
            calls.append(tree)
            return next(seq[tree]), {}
        with mock.patch.object(g, "_bench", bench):
            rows, _, _ = g._paired("base", "new")
        return rows, calls

    def replay(self, hold):
        base = [self.aa(f"{i}a") for i in (1, 2, 3)]
        branch = [self.scaled(self.aa(f"{i}b"), hold["ratio"] if n in hold["pairs"] else {}) for n, i in enumerate((1, 2, 3))]
        return self.pairs(base, branch)[0]

    def test_the_reconstructed_holds_of_2026_11_04_and_05_pass_except_the_one_only_the_machine_divisor_excused(self):
        """The ledger kept each hold's verdict rows, not its benches: these 8 are rebuilt rises, not recordings. Seven
        show in 2 of the 3 pairs, so the HOLD = 3 rule passes them on trunk without T-3091's spread or divisor: only
        "T-3026 first" (every hook up 35% in all 3 pairs) exercises the new code. The divisor is clamped to what the base
        itself moved (a loaded bench's own spread), so a 35% rise in every hook is no longer excused as 'the machine':
        that hold is refused, and that is the right outcome (B1), not a number tuned to pass."""
        with open(os.path.join(self.FIX, "selfgate-holds.json"), encoding="utf-8") as f:
            holds = json.load(f)["holds"]
        self.assertEqual(len(holds), 8)
        every_pair = [h["task"] for h in holds if len(h["pairs"]) == 3]
        self.assertEqual(every_pair, ["T-3026 first"], "the only reconstructed hold that reaches the new code")
        for hold in holds:
            rows = self.replay(hold)
            if hold["task"] in every_pair:
                self.assertGreaterEqual(len(rows), 5, "a uniform +35% on a loaded bench is a change, not the machine")
            else:
                self.assertEqual(rows, {}, hold["task"])

    def flat(self, n=16, load=3.0, cpu=100.0):
        """n steady hooks, loaded; three base benches wobbling 5% against each other (the base against itself)."""
        one = {f"h{i}": {"cpu_p50": cpu, "p50": cpu, "p95": cpu, "cpu_p95": cpu, "load": load, "budget": 1000}
               for i in range(n)}
        return [self.scaled(one, {"*": w}) for w in (1.0, 1.05, 1.02)]

    def test_every_hook_up_40_percent_on_a_loaded_bench_is_held(self):
        base = self.flat()
        rows, _ = self.pairs(base, [self.scaled(b, {"*": 1.4}) for b in base])
        self.assertEqual(len(rows), 16, rows)

    def test_every_hook_of_the_recorded_a_a_benches_up_40_percent_is_held(self):
        rows = self.replay({"ratio": {"*": 1.4}, "pairs": [0, 1, 2]})
        self.assertGreaterEqual(len(rows), 10, rows)

    def test_three_of_five_hooks_up_50_percent_on_a_loaded_bench_are_held(self):
        base = self.flat(5)
        rows, _ = self.pairs(base, [self.scaled(b, {"h0": 1.5, "h1": 1.5, "h2": 1.5}) for b in base])
        self.assertEqual(sorted(rows), ["h0", "h1", "h2"], rows)

    def test_nine_of_sixteen_hooks_up_40_percent_on_a_loaded_bench_are_held(self):
        base = self.flat(16)
        rows, _ = self.pairs(base, [self.scaled(b, {f"h{i}": 1.4 for i in range(9)}) for b in base])
        self.assertEqual(sorted(rows), sorted(f"h{i}" for i in range(9)), rows)

    def test_the_machine_divisor_never_exceeds_what_the_base_itself_moved(self):
        from sampo import selfgate as g
        base = self.flat(8)[0]
        up = self.scaled(base, {"*": 1.35})
        every = {k: 0.30 for k in base}
        self.assertAlmostEqual(g._machine(base, up, every), 1.30, places=2, msg="the base moved 30%: that much, no more")
        self.assertAlmostEqual(g._machine(base, up, {k: 0.05 for k in base}), 1.05, places=2)
        self.assertEqual(g._machine(base, up, {}), 1.0, "no spread measured: nothing is excused")
        self.assertEqual(g._machine(base, self.scaled(base, {"*": 0.8}), every), 1.0, "a faster branch never raises the bar")

    def test_a_hooks_wall_wobble_does_not_widen_its_cpu_bar(self):
        def bench(cpu, wall):
            return dict({"Stop": {"cpu_p50": cpu, "p50": wall, "p95": wall, "cpu_p95": cpu, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(100.0, 40.0), bench(102.0, 55.0), bench(100.0, 50.0)]  # CPU 2% apart, wall 37% apart
        from sampo import selfgate as g
        self.assertLess(g._spread([b for b in base])["Stop"], 0.05)
        rows, _ = self.pairs(base, [bench(120.0, 50.0), bench(122.0, 50.0), bench(120.0, 50.0)])
        self.assertIn("Stop", rows, "CPU +20% against a 2% CPU spread: held, whatever the wall clock did")

    def test_the_wall_wait_row_on_a_quiet_bench_keeps_the_wall_spread(self):
        def bench(wall):
            return dict({"Stop": {"cpu_p50": 100.0, "p50": wall, "p95": wall, "cpu_p95": 100.0, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(40.0), bench(52.0), bench(46.0)]  # wall 30% apart
        rows, _ = self.pairs(base, [bench(55.0), bench(66.0), bench(60.0)])  # +25% on each: inside its own wall spread
        self.assertEqual(rows, {})
        rows, _ = self.pairs(base, [bench(90.0), bench(100.0), bench(95.0)])
        self.assertIn("Stop", rows)

    def test_a_held_row_prints_the_raw_percent_the_bar_and_the_divisor(self):
        import re
        base = self.flat(8)
        rows, _ = self.pairs(base, [self.scaled(b, {"h0": 1.6}) for b in base])
        self.assertRegex(rows["h0"], r"\(\+60% raw, bar \+(1[5-9]|2\d)%, machine x1\.0\)", rows)
        up = [self.scaled(b, {"*": 1.1, "h0": 1.8}) for b in base]
        rows, _ = self.pairs(base, up)
        self.assertRegex(rows["h0"], r"\(\+8\d% raw, bar \+\d+%, machine x1\.0\d*\)", rows)

    def test_a_hook_excused_by_its_spread_is_recorded_with_its_raw_rise_and_bar(self):
        from sampo import selfgate as g

        def bench(ms):
            return dict({"Stop": {"cpu_p50": ms, "p50": ms, "p95": ms, "cpu_p95": ms, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(40.0), bench(45.0), bench(50.0)]
        seq, excused = {"base": iter(base), "new": iter([bench(48.0), bench(54.0), bench(60.0)])}, []
        with mock.patch.object(g, "_bench", lambda tree: (next(seq[tree]), {})):
            rows, _, _ = g._paired("base", "new", None, excused)
        self.assertEqual(rows, {})
        self.assertEqual([e["hook"] for e in excused], ["Stop"])
        e = excused[0]
        self.assertAlmostEqual(e["raw"], 1.2, places=2)
        self.assertAlmostEqual(e["divisor"], 1.0, places=2)
        self.assertGreater(e["bar"], 1.2)

    def test_a_hook_held_at_the_plain_bar_nowhere_is_not_recorded(self):
        from sampo import selfgate as g
        base = self.flat(8)
        seq, excused = {"base": iter(base), "new": iter([self.scaled(b, {"h0": 1.05}) for b in base])}, []
        with mock.patch.object(g, "_bench", lambda tree: (next(seq[tree]), {})):
            g._paired("base", "new", None, excused)
        self.assertEqual(excused, [])

    def test_the_gate_logs_each_excused_hook_and_says_how_many_on_one_line(self):
        import io
        from contextlib import redirect_stderr
        entry = {"hook": "Stop", "raw": 1.2, "divisor": 1.0, "bar": 1.4}

        def paired(base, new, cache=None, excused=None):
            excused.append(entry)
            excused.append(dict(entry, hook="Notification", raw=1.31))
            return {}, {}, {}
        err = io.StringIO()
        with redirect_stderr(err):
            out, _, events = GateEndToEnd().run_gate("plugin/lib/json.py", "x = 1\n", paired=paired)
        self.assertEqual(out, [], "an excused hook is a pass, not a refusal")
        self.assertEqual(events.count("self_gate_excused"), 2)
        lines = [x for x in err.getvalue().splitlines() if x.startswith("self-change gate:")]
        self.assertEqual(len(lines), 1, err.getvalue())
        line = lines[0]
        self.assertIn("2 hooks", line)
        self.assertIn("+31%", line)
        self.assertIn("Notification", line)

    def test_a_pair_that_ran_loaded_alone_does_not_excuse_a_uniform_rise(self):
        loaded = lambda b: {k: dict(v, load=3.0) for k, v in b.items()}  # noqa: E731
        quiet = lambda b: {k: dict(v, load=0.2) for k, v in b.items()}  # noqa: E731
        base = [loaded(self.aa("1a")), quiet(self.aa("2a")), quiet(self.aa("3a"))]
        branch = [loaded(self.scaled(self.aa("1b"), {"*": 1.4})), quiet(self.scaled(self.aa("2b"), {"*": 1.4})),
                  quiet(self.scaled(self.aa("3b"), {"*": 1.4}))]
        rows, _ = self.pairs(base, branch)
        self.assertGreaterEqual(len(rows), 10, "the divisor needs the whole window loaded, not one pair of it")

    def test_a_nan_never_silences_a_hooks_rise(self):
        from sampo import selfgate as g
        nan = float("nan")
        base = self.flat(8)
        self.assertEqual(g._spread([{"Stop": {"cpu_p50": nan}}, {"Stop": {"cpu_p50": 10.0}}]), {})
        one = self.scaled(base[0], {"*": 1.35})
        one["h7"] = dict(one["h7"], cpu_p50=nan, cpu_p95=nan)
        self.assertTrue(1.0 <= g._machine(base[0], one, {k: 0.3 for k in one}) <= 1.3)
        rows, _ = self.pairs(base, [dict(self.scaled(b, {"h0": 1.6}), h7=dict(b["h7"], cpu_p50=nan, cpu_p95=nan)) for b in base])
        self.assertIn("h0", rows)

    def test_one_hook_up_60_percent_in_every_pair_still_refuses(self):
        rows = self.replay({"ratio": {"PreCompact": 1.6}, "pairs": [0, 1, 2]})
        self.assertEqual(list(rows), ["PreCompact"], rows)

    def test_one_hook_up_60_percent_among_a_machine_up_20_percent_still_refuses(self):
        rows = self.replay({"ratio": {"PreCompact": 1.6 * 1.2, "*": 1.2}, "pairs": [0, 1, 2]})
        self.assertEqual(list(rows), ["PreCompact"], rows)
        self.assertIn("machine", rows["PreCompact"])

    def test_a_uniform_rise_on_a_quiet_bench_is_the_branch_not_the_machine(self):
        quiet = lambda b: {k: dict(v, load=0.2) for k, v in b.items()}  # noqa: E731
        base = [quiet(self.aa(f"{i}a")) for i in (1, 2, 3)]
        branch = [quiet(self.scaled(self.aa(f"{i}b"), {"*": 1.35})) for i in (1, 2, 3)]
        rows, _ = self.pairs(base, branch)
        self.assertGreaterEqual(len(rows), 10, "every hook up 35% with nothing else running: a shared import, held")

    def test_a_hook_that_wobbles_in_the_bases_own_benches_needs_a_rise_past_its_spread(self):
        def bench(ms, others=()):
            return dict({"Stop": {"cpu_p50": ms, "p50": ms, "p95": ms, "cpu_p95": ms, "load": 0, "budget": 500}},
                        **{f"h{i}": {"cpu_p50": 50.0, "p50": 50.0, "p95": 50.0, "cpu_p95": 50.0, "load": 0, "budget": 500}
                           for i in range(6)})
        base = [bench(40.0), bench(45.0), bench(50.0)]  # the base against itself: 25% apart
        rows, _ = self.pairs(base, [bench(48.0), bench(54.0), bench(60.0)])  # +20% each pair
        self.assertEqual(rows, {}, "a +20% rise from a hook that moves 25% on its own is not a finding")
        rows, _ = self.pairs(base, [bench(70.0), bench(75.0), bench(80.0)])  # +60%+: past RISE plus the spread
        self.assertIn("Stop", rows)

    def test_a_steady_hook_still_holds_at_fifteen_percent(self):
        steady = {"Stop": {"cpu_p50": 100.0, "p50": 100.0, "p95": 100.0, "cpu_p95": 100.0, "load": 0, "budget": 500}}
        rows, _ = self.pairs([steady] * 3, [self.scaled(steady, {"Stop": 1.2})] * 3)
        self.assertIn("Stop", rows)

    def test_the_spread_is_capped_so_a_noisy_base_cannot_excuse_everything(self):
        from sampo import selfgate as g
        wild = [{"Stop": {"cpu_p50": x, "load": 0}} for x in (10.0, 30.0, 90.0)]
        self.assertEqual(g._spread(wild), {"Stop": g.SPREAD_CAP})

    def test_the_machine_ratio_needs_enough_hooks_and_a_loaded_bench(self):
        from sampo import selfgate as g
        one = {"Stop": {"cpu_p50": 100.0, "load": 3.0}}
        self.assertEqual(g._machine(one, {"Stop": {"cpu_p50": 200.0, "load": 3.0}}), 1.0, "one hook: no median to trust")
        base = self.aa("1a")
        wide = {k: 0.5 for k in base}
        self.assertAlmostEqual(g._machine(base, self.scaled(base, {"*": 1.35}), wide), 1.35, places=2)
        calm = {k: dict(v, load=0.1) for k, v in base.items()}
        self.assertEqual(g._machine(calm, self.scaled(calm, {"*": 1.35}), wide), 1.0)

    def test_the_spread_and_the_machine_cost_no_extra_bench_and_microseconds(self):
        import time
        rows, calls = self.pairs([self.aa(f"{i}a") for i in (1, 2, 3)], [self.aa(f"{i}b") for i in (1, 2, 3)])
        self.assertEqual(calls, ["base", "new"] * 3, "the same six benches as before: the spread comes from the base's own three")
        from sampo import selfgate as g
        a, z = self.aa("1a"), self.aa("1b")
        t = time.perf_counter()
        for _ in range(100):
            sp = g._spread([a, a, a])
            g._slower(a, z, spread=sp, machine=g._machine(a, z, sp))
        self.assertLess((time.perf_counter() - t) / 100, 0.01, "well under 10 ms per pair")


class WhichDiffsAreTimed(unittest.TestCase):  # T-3139: time hooks only when the diff touches what a hook process imported
    MAP = {"Stop": ["plugin/lib/sampo/hooks.py", "plugin/lib/sampo/core.py"], "PostToolUse": ["plugin/lib/sampo/core.py"]}

    def timed(self, *files, hmap=None):
        from sampo import selfgate as g
        return g.needs_timing(list(files), self.MAP if hmap is None else hmap)

    def test_a_page_script_no_hook_reads_skips_timing(self):
        self.assertFalse(self.timed("plugin/web/live/live.js"))

    def test_a_module_a_hook_imported_is_timed(self):
        self.assertTrue(self.timed("plugin/lib/sampo/hooks.py"))

    def test_a_module_no_hook_imported_skips_timing(self):
        self.assertFalse(self.timed("plugin/lib/sampo/louhi.py"))

    def test_a_top_level_lib_file_can_shadow_the_stdlib_so_is_timed(self):  # lib/ is first on the hook's sys.path
        self.assertTrue(self.timed("plugin/lib/json.py"))
        self.assertTrue(self.timed("plugin/lib/fmguard.py", hmap={"Stop": ["plugin/lib/sampo/core.py"]}))

    def test_the_cache_refreshes_on_the_bench_harness_but_not_the_changelog(self):
        from sampo import selfgate as g
        m = self.MAP
        for f in ("plugin/tests/bench_hooks.py", "plugin/tests/fixtures/hook_payloads.json",
                  "plugin/tests/fixtures/other.json", "plugin/lib/sampo/hooks.py"):
            self.assertTrue(g._refresh([f], m), f)
        self.assertFalse(g._refresh(["CHANGELOG.md", "plugin/web/live/live.js"], m))

    def test_a_hook_entry_hooks_json_or_data_file_is_timed(self):
        for f in ("plugin/hooks/hook", "plugin/hooks/hooks.json", "plugin/settings.json", "plugin/lib/sampo/data.json",
                  "plugin/bin/sampo", "CHANGELOG.md"):
            self.assertTrue(self.timed(f), f)

    def test_one_mapped_file_among_unmapped_ones_is_timed(self):
        self.assertTrue(self.timed("plugin/web/live/live.js", "plugin/lib/sampo/core.py"))

    def test_an_empty_map_times_as_before(self):
        self.assertTrue(self.timed("plugin/web/live/live.js", hmap={}))

    def test_the_map_is_reused_until_a_hook_file_changes_then_unioned(self):
        import os
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        p = SimpleNamespace(dir=tempfile.mkdtemp())
        runs = [{"Stop": ["plugin/lib/sampo/a.py"]}, {"Stop": ["plugin/lib/sampo/b.py"], "Pre": ["plugin/lib/sampo/c.py"]}]
        changed = [["plugin/web/x.js", "CHANGELOG.md"], ["plugin/lib/sampo/a.py"]]
        with mock.patch.object(g, "_hook_modules", side_effect=runs) as run, \
                mock.patch.object(g, "_changed", side_effect=changed):
            first = g.hook_map(p, "m", "s1", "base")
            self.assertEqual(g.hook_map(p, "m", "s2", "base"), first, "no mapped file changed: reused")
            self.assertEqual(run.call_count, 1)
            third = g.hook_map(p, "m", "s3", "base")
        self.assertEqual(run.call_count, 2)
        self.assertEqual(third["Stop"], ["plugin/lib/sampo/a.py", "plugin/lib/sampo/b.py"], "union over runs")
        self.assertIn("Pre", third)
        self.assertTrue(os.path.isfile(os.path.join(p.dir, "hook-modules.json")))

    def test_concurrent_holds_each_write_the_map_and_the_base_cache_through_a_temp_file_of_their_own(self):
        """T-6031: the push hold judges four commits at once, each saving hook-modules.json and the base cache: one shared
        ".tmp" name let a writer replace another's half-written file."""
        import os
        import tempfile
        import threading
        from types import SimpleNamespace
        from sampo import selfgate as g
        p = SimpleNamespace(dir=tempfile.mkdtemp())
        real, moved, lock = os.replace, [], threading.Lock()
        barrier = threading.Barrier(4, timeout=20)

        def replace(src, dst):
            with lock:
                moved.append((src, dst))
            return real(src, dst)

        def meet(base):
            barrier.wait()
            return {}

        def work(i):
            g.hook_map(p, "m", f"s{i}", "base")
            g._save(p, "key", {"verdicts": {str(i): "allow"}}, "base-cache.json")
        with mock.patch.object(g.os, "replace", replace), mock.patch.object(g, "_secret", lambda: b"k" * 32), \
                mock.patch.object(g, "_hook_modules", meet):
            threads = [threading.Thread(target=work, args=(i,)) for i in range(4)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        for name in ("hook-modules.json", "base-cache.json"):
            tmps = [s for s, d in moved if os.path.basename(d) == name]
            self.assertEqual(len(tmps), 4, name)
            self.assertEqual(len(set(tmps)), 4, f"{name}: four writers, four temp files")
            with open(os.path.join(p.dir, name), encoding="utf-8") as f:
                json.load(f)
        self.assertEqual([f for f in os.listdir(p.dir) if f.endswith(".tmp")], [], "no temp file is left behind")

    def test_a_failed_map_run_is_an_empty_map(self):
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        with mock.patch.object(g, "_hook_modules", side_effect=RuntimeError("no")):
            self.assertEqual(g.hook_map(SimpleNamespace(dir=tempfile.mkdtemp()), "m", "s1", "base"), {})


class GateEndToEnd(unittest.TestCase):  # T-3139: git-built trees, the timing bench faked
    def run_gate(self, path, text, paired=None):
        import os
        import subprocess
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        main = tempfile.mkdtemp()
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@x")

        def git(*a):
            return subprocess.run(["git", "-C", main, *a], check=True, capture_output=True, text=True, env=env).stdout.strip()
        git("init", "-q", "-b", "main")
        for rel in ("plugin/lib/fmguard.py", "plugin/lib/sampo/core.py", "plugin/web/live/live.js"):
            os.makedirs(os.path.dirname(os.path.join(main, rel)), exist_ok=True)
            open(os.path.join(main, rel), "w").write("x = 1\n")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        os.makedirs(os.path.dirname(os.path.join(main, path)), exist_ok=True)
        open(os.path.join(main, path), "w").write(text)
        git("add", "-A")
        git("commit", "-q", "-m", "branch")
        tip, base = git("rev-parse", "HEAD"), git("rev-parse", "HEAD~1")
        git("checkout", "-q", base)
        p, b, events = SimpleNamespace(dir=tempfile.mkdtemp()), SimpleNamespace(id="T-9"), []
        with mock.patch.object(g, "approved", return_value=False), mock.patch.object(g, "_corpus", return_value=[]), \
                mock.patch.object(g, "_verdicts", return_value=[]), mock.patch.object(g, "_footprint", return_value={}), \
                mock.patch("sampo.doctor.grown", return_value=[]), \
                mock.patch.object(g, "_hook_modules", return_value={"Stop": ["plugin/lib/sampo/core.py"]}), \
                mock.patch.object(g, "_paired", side_effect=paired, **({} if paired else {"return_value": ({}, {}, {})})) as pm, \
                mock.patch.object(g.c, "log_event", side_effect=lambda *a, **k: events.append(a[1])):
            out = g.gate(p, b, main, tip, [path])
        return out, pm, events

    def test_tree_rejects_a_truncated_blob_instead_of_judging_a_partial_copy(self):
        import tempfile
        from sampo import selfgate as g
        blob = b"a" * 40
        def run(cmd, **kwargs):
            if "ls-tree" in cmd:
                return mock.Mock(returncode=0, stdout=b"100644 blob " + blob + b"\tplugin/file\0")
            partial = blob + b" blob 12\nshort"
            if "stdout" in kwargs:
                kwargs["stdout"].write(partial)
            return mock.Mock(returncode=0, stdout=partial)
        with tempfile.TemporaryDirectory() as dest, mock.patch.object(g.subprocess, "run", side_effect=run):
            with self.assertRaisesRegex(RuntimeError, "incomplete blob"):
                g._tree(dest, "HEAD", os.path.join(dest, "tree"))

    def test_failed_extraction_releases_project_scratch_and_its_lock(self):
        from sampo import selfgate as g
        seen = []

        def fail(main, sha, dest):
            tree = os.path.dirname(dest)
            seen.append(tree)
            self.assertEqual(os.path.dirname(tree), g.c.scratch_root(main))
            self.assertTrue(g.c.scratch_held(tree))
            raise RuntimeError("simulated failed extraction")

        with mock.patch.object(g, "_tree", side_effect=fail):
            out, _, _ = self.run_gate("plugin/web/live/live.js", "x = 2\n")
        self.assertIn("simulated failed extraction", str(out))
        self.assertEqual(len(seen), 1)
        self.assertFalse(os.path.exists(seen[0]))
        self.assertFalse(os.path.exists(seen[0] + ".lock"))

    def test_a_web_only_diff_skips_the_timing_bench_and_says_so(self):
        out, paired, events = self.run_gate("plugin/web/live/live.js", "x = 2\n")
        self.assertEqual(out, [])
        paired.assert_not_called()
        self.assertIn("self_gate_timing_skipped", events)

    def test_a_lib_file_shadowing_the_stdlib_is_timed(self):
        out, paired, events = self.run_gate("plugin/lib/json.py", "x = 1\n")
        paired.assert_called_once()
        self.assertNotIn("self_gate_timing_skipped", events)

    def test_a_changed_hook_map_file_replays_the_branch_and_is_timed(self):
        """T-9881 (T-9867's rest): hooks.json names what runs, outside plugin/lib, where the replay's closure can't vouch for
        it. The whole gate must replay the branch for it, while a lib module may be judged by the closure."""
        from sampo import selfgate as g
        asked = {}
        for path, text in (("plugin/hooks/hooks.json", '{"hooks": {}}\n'), ("plugin/lib/sampo/unmapped.py", "x = 2\n")):
            def replay(p, tid, base, new, cmds, cache, reads_only, path=path):
                asked[path] = reads_only
                return [], [], not reads_only
            with mock.patch.object(g, "_judged_replay", side_effect=replay):
                _, paired, events = self.run_gate(path, text)
            asked[path, "timed"] = paired.called
            self.assertEqual("self_gate_replay_skipped" in events, asked[path], path)
        self.assertEqual(asked, {"plugin/hooks/hooks.json": False, ("plugin/hooks/hooks.json", "timed"): True,
                                 "plugin/lib/sampo/unmapped.py": True, ("plugin/lib/sampo/unmapped.py", "timed"): False})


class MergedJudgment(unittest.TestCase):  # T-3647: a train lands the lane merged onto the base, so judge that, not the tip
    CASE = '{"cmd": "fm capture x", "cwd": "", "id": "c1"}\n'

    def run_gate(self, lane_edit):
        """Base HEAD tightens the guard after the lane forked; lane_edit(put) builds the lane's commit."""
        import os
        import subprocess
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        main = tempfile.mkdtemp()
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@x")

        def git(*a):
            return subprocess.run(["git", "-C", main, *a], check=True, capture_output=True, text=True, env=env).stdout.strip()

        def put(rel, text):
            os.makedirs(os.path.dirname(os.path.join(main, rel)), exist_ok=True)
            open(os.path.join(main, rel), "w").write(text)
        git("init", "-q", "-b", "main")
        for rel in ("plugin/lib/fmguard.py", "plugin/lib/other.py", "plugin/lib/rule.txt"):
            put(rel, "allow\n" + "pad\n" * 5 + "allow\n" if rel.endswith("rule.txt") else "x = 1\n")
        git("add", "-A")
        git("commit", "-q", "-m", "fork")
        git("checkout", "-q", "-b", "lane")
        lane_edit(put)
        git("add", "-A")
        git("commit", "-q", "-m", "lane")
        tip = git("rev-parse", "HEAD")
        git("checkout", "-q", "main")
        put("plugin/lib/rule.txt", "block\n" + "pad\n" * 5 + "allow\n")  # the stricter guard that landed after the lane forked
        put("plugin/tests/fixtures/guard_cases.jsonl", self.CASE)
        git("add", "-A")
        git("commit", "-q", "-m", "tighten")

        def verdicts(tree, cmds, limit=600):
            text = open(os.path.join(tree, "lib", "rule.txt")).read()
            return ["block" if "block" in text and "loosen" not in text else "allow"] * len(cmds)
        p, b = SimpleNamespace(dir=tempfile.mkdtemp()), SimpleNamespace(id="T-9")
        with mock.patch.object(g, "approved", return_value=False), mock.patch.object(g, "_corpus", return_value=[]), \
                mock.patch.object(g, "_verdicts", side_effect=verdicts), mock.patch.object(g, "_footprint", return_value={}), \
                mock.patch("sampo.doctor.grown", return_value=[]), mock.patch.object(g, "_hook_modules", return_value={}), \
                mock.patch.object(g, "_paired", return_value=({}, {}, {})), mock.patch.object(g.c, "log_event"):
            return g.gate(p, b, main, tip, ["plugin/lib/other.py"])

    def test_a_lane_built_before_a_tighter_guard_is_not_held_for_lacking_it(self):
        self.assertEqual(self.run_gate(lambda put: put("plugin/lib/other.py", "x = 2\n")), [])

    def test_a_lane_that_loosens_the_guard_on_top_of_the_base_is_still_held(self):
        # a clean merge: the lane edits the rule's last line, the base its first; the merged rule allows
        out = self.run_gate(lambda put: put("plugin/lib/rule.txt", "allow\n" + "pad\n" * 5 + "loosen\n"))
        self.assertTrue(any(r.startswith("guard:") and "branch allow" in r for r in out), out)

    def test_a_conflicting_lane_is_refused_as_unmerged_and_not_replayed(self):
        out = self.run_gate(lambda put: put("plugin/lib/rule.txt", "allow, loosened\n" + "pad\n" * 5 + "allow\n"))
        self.assertEqual(["gate couldn't run" in r and "integrated tree" in r and "Merge main into the lane first" in r for r in out], [True], out)


class BaseCache(BenchCase):  # T-3176: the base tree's bench and guard replay are kept per base tree hash
    def setUp(self):
        super().setUp()
        import os
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        self.p, self.base = SimpleNamespace(dir=tempfile.mkdtemp()), tempfile.mkdtemp()
        os.makedirs(os.path.join(self.base, "lib"))
        self.put("lib/a.py", "x = 1\n")
        self.keyfile, self.load, self.logged = os.path.join(tempfile.mkdtemp(), "selfgate.key"), 0.5, []
        for m in (mock.patch.object(g, "_keyfile", lambda: self.keyfile),
                  mock.patch.object(g, "_load_pc", lambda: self.load),
                  mock.patch.object(g.c, "log_event", lambda p, ev, **k: self.logged.append(ev))):
            m.start()
            self.addCleanup(m.stop)

    def cache_path(self):
        import os
        return os.path.join(self.p.dir, "selfgate-base.json")

    def edit_cache(self, fn):
        import json
        with open(self.cache_path()) as f:
            d = json.load(f)
        fn(d)
        with open(self.cache_path(), "w") as f:
            json.dump(d, f)

    def test_the_cache_and_key_files_are_private(self):
        import os
        self.gate_side()
        self.assertEqual(os.stat(self.cache_path()).st_mode & 0o777, 0o600)
        self.assertEqual(os.stat(self.keyfile).st_mode & 0o777, 0o600)
        with open(self.keyfile, "rb") as f:
            self.assertEqual(len(f.read()), 32)

    def test_a_forged_cache_reruns_the_base_half(self):
        def slow(d):
            d["bench"][0][0]["Stop"]["p95"] = 1.0
        for name, forge in (("a tampered bench value", slow), ("a tampered key", lambda d: d.update(key="x")),
                            ("a missing MAC", lambda d: d.pop("mac")), ("a bad MAC", lambda d: d.update(mac="0" * 64))):
            with self.subTest(name):
                import os
                if os.path.exists(self.cache_path()):
                    os.remove(self.cache_path())
                self.gate_side()
                self.edit_cache(forge)
                self.assertEqual(self.gate_side()[0], 3)
        self.assertIn("self_gate_cache_ignored", self.logged)

    def test_a_cache_written_with_another_key_reruns_it(self):
        import os
        self.gate_side()
        os.remove(self.keyfile)
        self.assertEqual(self.gate_side()[0], 3)

    def test_verdicts_and_closure_from_another_machine_or_home_are_not_reused(self):  # T-9867
        from sampo import selfgate as g
        self.gate_side()
        # the verdicts are replayed again (the bench is the base's per key and load, not per host, so it is still reused)
        with mock.patch.object(g, "_host_tag", return_value="another-host"):
            self.assertEqual(self.gate_side()[:2], (0, [["ls", ""], ["pwd", ""]]))
    def test_an_unsafe_key_file_ignores_the_cache(self):
        import os
        self.gate_side()
        os.chmod(self.keyfile, 0o644)
        self.assertEqual(self.gate_side()[0], 3)
        real = self.keyfile + ".real"
        os.rename(self.keyfile, real)
        os.symlink(real, self.keyfile)
        self.assertEqual(self.gate_side()[0], 3)

    def test_the_bench_is_reused_only_within_a_load_band_of_1_5(self):
        self.gate_side()  # benched at load 0.5 per CPU
        for load, reused in ((0.74, True), (0.34, True), (0.80, False), (0.32, False)):
            with self.subTest(load=load):
                self.load = load
                self.assertEqual(self.gate_side()[0], 0 if reused else 3)
                self.load = 0.5
                self.gate_side()

    def put(self, rel, text):
        import os
        with open(os.path.join(self.base, rel), "w") as f:
            f.write(text)

    def gate_side(self, key=None):
        """One gate's base half with a fake bench and replay; returns (bench calls on base, replayed cmds, rows)."""
        from sampo import selfgate as g
        key = key or g._key(self.base)
        cache = g._load(self.p, key)
        seen = {"base": 0, "cmds": []}

        def bench(tree):
            seen["base"] += tree == "base"
            return {"Stop": {"p95": 100.0, "load": 0, "budget": 500}}, {}

        def verdicts(tree, cmds, limit=600):
            seen["cmds"] += cmds
            out = g._Verdicts(["allow"] * len(cmds))  # T-9867: the replay reads lib/a.py only
            out.closure = {"unknown": False, "paths": ["lib/a.py"], "listed": ["lib"]}
            out.taint = [False] * len(cmds)  # T-12444: the runner's record; a missing list taints every command
            return out
        with mock.patch.object(g, "_bench", bench), mock.patch.object(g, "_verdicts", verdicts):
            rows = g._paired("base", "new", cache)[0]
            g._base_verdicts(self.base, [["ls", ""], ["pwd", ""]], cache)
        g._save(self.p, key, cache)
        return seen["base"], seen["cmds"], rows

    def test_simultaneous_cold_gates_share_the_base_and_both_replay_their_branch(self):
        from concurrent.futures import ThreadPoolExecutor
        import threading
        from sampo import selfgate as g
        key = g._key(self.base)
        cold = [g._load(self.p, key) for _ in range(2)]
        calls = []
        branches = threading.Barrier(2, timeout=10)

        def verdicts(tree, cmds, limit=600):
            calls.append(tree)
            if tree != self.base:
                branches.wait()  # the shared lock must already have been released
            out = g._Verdicts(["deny"] * len(cmds))
            out.closure = {"unknown": False, "paths": ["lib/a.py"], "listed": []}
            out.taint = [False] * len(cmds)
            return out
        def judge(i):
            return g._pair_verdicts(self.base, f"branch-{i}", [["ls", ""]], cold[i], False)
        with mock.patch.object(g, "_verdicts", verdicts), ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(list(pool.map(judge, range(2))), [(["deny"], ["deny"], True)] * 2)
        self.assertCountEqual(calls, [self.base, "branch-0", "branch-1"])

    def test_reloaded_base_still_rechecks_a_looser_branch_and_ignores_forgery(self):
        from sampo import selfgate as g
        key = g._key(self.base)
        cold = [g._load(self.p, key) for _ in range(2)]
        self.gate_side()
        self.edit_cache(lambda data: data.update(mac="bad"))
        calls = []
        def verdicts(tree, cmds, limit=600):
            calls.append(tree)
            out = g._Verdicts(["deny" if tree == self.base else "allow"] * len(cmds))
            out.closure = {"unknown": False, "paths": ["lib/a.py"], "listed": []}
            out.taint = [False] * len(cmds)
            return out
        with mock.patch.object(g, "_verdicts", verdicts):
            for cache in cold:
                self.assertEqual(g._pair_verdicts(self.base, "branch", [["ls", ""]], cache, False),
                                 (["deny"], ["allow"], True))
        self.assertIn("self_gate_cache_ignored", self.logged)
        self.assertEqual(calls, [self.base, "branch", "branch", self.base])

    def test_base_wait_is_bounded_and_an_unavailable_lock_never_excuses_a_replay(self):
        from sampo import selfgate as g
        cache = g._load(self.p, g._key(self.base))
        with mock.patch.object(g.c, "lock_wait", return_value=None) as wait, \
                mock.patch.object(g, "_verdicts", return_value=["deny"]) as run:
            g._pair_verdicts(self.base, "branch", [["ls", ""]], cache, False, limit=60)
        self.assertEqual(wait.call_args.args[1], 30)
        self.assertEqual([c.args[0] for c in run.call_args_list], [self.base, "branch"])
        self.assertLessEqual(run.call_args_list[0].args[2], 60)
        self.assertEqual(run.call_args_list[1].args[2], 60)

    def test_shared_snapshot_does_not_keep_tainted_commands_or_cross_a_base_edit(self):
        from sampo import selfgate as g
        key = g._key(self.base)
        cold = [g._load(self.p, key) for _ in range(3)]
        calls = []
        def verdicts(tree, cmds, limit=600):
            calls.append((tree, cmds))
            out = g._Verdicts(["deny"] * len(cmds))
            out.closure = {"unknown": False, "paths": ["lib/a.py"], "listed": []}
            out.taint = [cmd[0] == "pwd" for cmd in cmds]
            return out
        cmds = [["ls", ""], ["pwd", ""]]
        with mock.patch.object(g, "_verdicts", verdicts):
            for i, cache in enumerate(cold):
                if i == 2:
                    self.put("lib/a.py", "x = 3\n")
                g._pair_verdicts(self.base, "branch", cmds, cache, False)
        self.assertEqual([cmd for tree, cmd in calls if tree == self.base], [cmds, cmds[1:], cmds])

    def test_a_second_gate_on_the_same_base_skips_the_base_half(self):
        self.assertEqual(self.gate_side()[:2], (3, [["ls", ""], ["pwd", ""]]))
        self.assertEqual(self.gate_side()[:2], (0, []))

    def test_a_changed_base_or_setting_reruns_it(self):
        self.gate_side()
        self.put("lib/a.py", "x = 2\n")
        self.assertEqual(self.gate_side()[0], 3)
        from sampo import selfgate as g
        with mock.patch.object(g, "RUNS", 5):
            self.assertEqual(self.gate_side()[0], 3)

    def test_tests_and_pycache_do_not_change_the_key(self):
        import os
        from sampo import selfgate as g
        k = g._key(self.base)
        os.makedirs(os.path.join(self.base, "tests"))
        os.makedirs(os.path.join(self.base, "lib", "__pycache__"))
        self.put("tests/test_x.py", "1\n")
        self.put("lib/__pycache__/a.pyc", "1\n")
        self.assertEqual(g._key(self.base), k)

    def test_a_cache_older_than_a_day_reruns_it(self):
        import time
        from sampo import selfgate as g
        self.gate_side()
        with mock.patch.object(time, "time", return_value=time.time() + 86500):
            self.assertEqual(g._load(self.p, g._key(self.base)), {})

    def test_a_new_command_is_replayed_alone(self):
        from sampo import selfgate as g
        self.gate_side()
        cache = g._load(self.p, g._key(self.base))
        with mock.patch.object(g, "_verdicts", lambda t, cmds, limit=600: ["deny"] * len(cmds)) as _:
            got = g._base_verdicts(self.base, [["ls", ""], ["rm", ""]], cache)
        self.assertEqual(got, ["allow", "deny"])

    def test_a_corrupt_cache_is_empty(self):
        import os
        from sampo import selfgate as g
        with open(os.path.join(self.p.dir, "selfgate-base.json"), "w") as f:
            f.write("{")
        self.assertEqual(g._load(self.p, g._key(self.base)), {})


class ClosureSkip(unittest.TestCase):  # T-9867: a branch that leaves what the guard reads as the base has it is judged as the base was
    RULES = "allow ls\nallow pwd\n"
    TLS = threading.local()  # T-12444: the command the stub is judging (cur), and the commands that started a process (exec)
    ARMED = []

    @classmethod
    def _on_audit(cls, event, args):
        """The stub's taint comes from a real process start, seen by the audit hook as the runner's hook sees it."""
        if getattr(cls.TLS, "cur", None) is not None and event.startswith("subprocess."):
            cls.TLS.exec.add(cls.TLS.cur)

    def setUp(self):
        import os
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        self.p, self.base = SimpleNamespace(dir=tempfile.mkdtemp()), tempfile.mkdtemp()
        self.keyfile, self.calls = os.path.join(tempfile.mkdtemp(), "selfgate.key"), []  # calls: (plugin, cmds) per process
        self.apply(self.base, {"lib/sampo/rules.txt": self.RULES, "lib/sampo/unused.txt": "a\n",
                               "lib/sampo/data/allow.txt": "x\n"})
        self.run_chunk = g._run_chunk  # T-12444: the shipped runner, unpatched (only the runner test calls it)
        for m in (mock.patch.object(g, "_keyfile", lambda: self.keyfile),
                  mock.patch.object(g, "_load_pc", lambda: 0.5),
                  mock.patch.object(g.c, "log_event", lambda p, ev, **k: None),
                  mock.patch.object(g, "_run_chunk", self.guard)):
            m.start()
            self.addCleanup(m.stop)

    @staticmethod
    def apply(root, edits):
        """Writes each file (None removes it) under root."""
        import os
        for rel, text in edits.items():
            path = os.path.join(root, rel)
            if text is None:
                os.remove(path)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)

    def branch(self, edits):
        """A copy of the base with edits applied."""
        import os
        import shutil
        import tempfile
        root = os.path.join(tempfile.mkdtemp(), "branch")
        shutil.copytree(self.base, root)
        self.apply(root, edits)
        return root

    def guard(self, plugin, cmds, limit=600):
        """Stands in for the replay process and its record: the guard reads lib/sampo/rules.txt and
        lib/sampo/data/allow.txt, lists lib and lib/sampo as the import system does, and asks about lib/json.py for 'json'
        (a module that shadows the stdlib); 'spawn' really starts a process, which the audit hook records as a taint for that
        command alone (T-12444: the rest of the closure stays known)."""
        import os
        import subprocess
        import sys
        paths, listed = set(), set()

        def read(rel):
            paths.add(rel)
            path = os.path.join(plugin, rel)
            if not os.path.isfile(path):
                return None
            with open(path) as f:
                return f.read()
        listed.update(("lib", "lib/sampo"))
        rules = (read("lib/sampo/rules.txt") or "").split("\n")
        read("lib/sampo/data/allow.txt")
        if not ClosureSkip.ARMED:  # an audit hook can't be removed: one for the process, reading the per-thread command
            sys.addaudithook(ClosureSkip._on_audit)
            ClosureSkip.ARMED.append(True)
        out, self.TLS.exec = [], set()
        for i, (cmd, _cwd) in enumerate(cmds):
            self.TLS.cur = i  # the audit hook taints i when this verdict starts a process, as the runner's own hook does
            try:
                if cmd == "spawn":
                    subprocess.run([sys.executable, "-I", "-c", "pass"], check=True)
                    out.append("allow")
                elif cmd == "json":
                    out.append("deny" if read("lib/json.py") is not None else "allow")
                else:
                    out.append("allow" if f"allow {cmd}" in rules else "deny")
            finally:
                self.TLS.cur = None
        taint = [i in self.TLS.exec for i in range(len(cmds))]
        self.calls.append((plugin, [list(c) for c in cmds]))
        return out, {"unknown": False, "paths": sorted(paths), "listed": sorted(listed), "taint": taint}

    def judge(self, branch, cmds=("ls", "rm"), reads_only=True, cwd=""):
        """The gate's base and branch replays through the cache on disk, as gate() runs them."""
        from sampo import selfgate as g
        key = g._key(self.base)
        cache = g._load(self.p, key)
        self.calls.clear()
        got = g._pair_verdicts(self.base, branch, [[c, cwd] for c in cmds], cache, reads_only)
        g._save(self.p, key, cache)
        return got

    def chunks(self, root):
        return sum(1 for plugin, _ in self.calls if plugin == root)

    def test_a_change_outside_the_closure_runs_no_branch_chunk_and_is_judged_as_the_base_was(self):
        b = self.branch({"lib/sampo/unused.txt": "b\n"})
        v0, v1, ran = self.judge(b)
        self.assertEqual((v0, v1, ran), (["allow", "deny"], ["allow", "deny"], False))
        self.assertEqual((self.chunks(self.base), self.chunks(b)), (1, 0))

    def test_a_closure_module_change_replays_the_branch(self):
        v0, v1, ran = self.judge(self.branch({"lib/sampo/rules.txt": self.RULES + "allow rm\n"}))
        self.assertEqual((v0, v1, ran), (["allow", "deny"], ["allow", "allow"], True))

    def test_a_file_added_or_removed_in_an_import_dir_replays_the_branch(self):
        for name, edits in (("added", {"lib/sampo/extra.py": "x = 1\n"}), ("removed", {"lib/sampo/unused.txt": None})):
            with self.subTest(name):
                self.assertTrue(self.judge(self.branch(edits))[2])

    def test_a_new_module_that_shadows_an_import_replays_the_branch(self):
        v0, v1, ran = self.judge(self.branch({"lib/json.py": "x = 1\n"}), cmds=("ls", "json"))
        self.assertEqual((v0, v1, ran), (["allow", "allow"], ["allow", "deny"], True))

    def test_a_changed_data_file_the_guard_opens_replays_the_branch(self):
        self.assertTrue(self.judge(self.branch({"lib/sampo/data/allow.txt": "y\n"}))[2])

    def test_a_guard_run_that_started_a_process_is_never_reused(self):
        cmds = ("ls", "spawn")
        self.assertTrue(self.judge(self.branch({"lib/sampo/unused.txt": "b\n"}), cmds=cmds)[2])
        self.assertTrue(self.judge(self.branch({"lib/sampo/unused.txt": "c\n"}), cmds=cmds)[2])
        self.assertEqual(self.chunks(self.base), 1, "the base is replayed again, not kept")

    def test_a_cache_written_before_closures_replays_both_halves(self):
        import json
        from sampo import selfgate as g
        g._save(self.p, g._key(self.base), {"verdicts": {json.dumps(["ls", ""]): "allow", json.dumps(["rm", ""]): "deny"}})
        v0, v1, ran = self.judge(self.branch({"lib/sampo/unused.txt": "b\n"}))
        self.assertEqual((self.chunks(self.base), ran), (1, True))
        self.assertEqual(v0, ["allow", "deny"])

    def test_a_process_starting_command_leaves_the_closure_known_for_the_rest(self):
        # T-12444: the spawn taints its own verdict only; the closure stays known, the rest is kept, the spawn replays fresh
        import json
        from sampo import selfgate as g
        self.judge(self.branch({}), cmds=("ls", "spawn"))
        cache = g._load(self.p, g._key(self.base))
        self.assertFalse(cache["closure"]["unknown"], "the spawning command taints itself, not the whole closure")
        self.assertEqual(sorted(cache["verdicts"]), [json.dumps(["ls", ""])], "only the untainted verdict is kept")
        self.judge(self.branch({}), cmds=("ls", "spawn"))
        self.assertEqual(self.calls[0][1], [["spawn", ""]], "a second replay on an unchanged base runs only the spawn")

    def test_a_branch_outside_the_closure_replays_only_the_process_starting_command(self):
        self.judge(self.branch({}), cmds=("ls", "spawn"))
        v0, v1, ran = self.judge(self.branch({"lib/sampo/unused.txt": "b\n"}), cmds=("ls", "spawn"))
        self.assertEqual((v0, v1, ran), (["allow", "allow"], ["allow", "allow"], True))
        self.assertEqual(self.calls[-1][1], [["spawn", ""]])

    REPLAY = r'''import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def resolve_cwd(y):
    return y
def _key(x, y):
    return json.dumps([x, y])
def verdicts(cmds, guard):
    rules = open(os.path.join(HERE, "rules.txt")).read().split("\n")
    out = {}
    for x, y in cmds:
        if x == "spawn":  # a real process start: the shipped runner's audit hook taints this command alone
            subprocess.run([sys.executable, "-I", "-c", "pass"], check=True)
        out[_key(x, y)] = "allow" if f"allow {x}" in rules else "deny"
    return out
'''

    def test_the_shipped_runner_taints_only_the_command_that_started_a_process(self):
        # T-12444: no stub here: the real _RUNNER runs a fixture replay, and its own audit hook and per-command window taint
        import tempfile
        root = tempfile.mkdtemp()
        self.apply(root, {"lib/sampo/__init__.py": "", "lib/sampo/replay.py": self.REPLAY, "lib/fmguard.py": "",
                          "lib/sampo/rules.txt": self.RULES})
        vals, clo = self.run_chunk(root, [["ls", "/"], ["spawn", "/"]], 60)
        self.assertEqual(vals, ["allow", "deny"])
        self.assertEqual(clo["taint"], [False, True], "only the command that started a process is tainted")
        self.assertFalse(clo["unknown"], "a command's process start does not make the whole record unknown")
        self.assertIn("lib/sampo/rules.txt", clo["paths"], "the reads of the untainted command are recorded")

    def test_the_cache_survives_a_base_move_outside_the_closure(self):
        self.judge(self.branch({}))
        self.apply(self.base, {"lib/sampo/unused.txt": "b\n"})  # the base's key changes; what the verdicts read does not
        v0, v1, ran = self.judge(self.branch({}))
        self.assertEqual((self.chunks(self.base), ran, v0), (0, False, ["allow", "deny"]))
        self.apply(self.base, {"lib/sampo/rules.txt": self.RULES + "allow rm\n"})
        v0, v1, ran = self.judge(self.branch({}))
        self.assertEqual((self.chunks(self.base), v0), (1, ["allow", "allow"]), "a closure change replays the base")

    def test_hooks_bin_settings_and_plugin_json_are_never_closure_only(self):
        from sampo import selfgate as g
        self.assertTrue(g._closure_only(["plugin/lib/sampo/unused.py", "plugin/tests/test_x.py"]))
        for f in ("plugin/hooks/x.py", "plugin/bin/fm", "plugin/settings.json", "plugin/.claude-plugin/plugin.json"):
            self.assertFalse(g._closure_only(["plugin/lib/sampo/a.py", f]), f)

    def test_a_changed_pycache_file_is_never_closure_only(self):
        # the replay reads a cached .pyc as its module's source, so a .pyc change alone is invisible to the closure
        from sampo import selfgate as g
        self.assertFalse(g._closure_only(["plugin/lib/sampo/__pycache__/rules.cpython-313.pyc"]))
        self.assertFalse(g._closure_only(["plugin/lib/sampo/__pycache__/rules.cpython-313.pyc", "plugin/lib/sampo/rules.py"]))

    def test_a_case_change_replays_the_branch_even_outside_the_closure(self):
        self.assertTrue(self.judge(self.branch({"lib/sampo/unused.txt": "b\n"}), reads_only=False)[2])


class RunnerRecord(unittest.TestCase):  # T-9867: the real replay process records the files and folders it reads under its tree
    def test_the_replay_records_the_modules_it_imports_and_the_folders_it_lists(self):
        import os
        from sampo import selfgate as g
        plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        clo = g._closure_after(plugin, None, g._verdicts(plugin, [["ls", ""]]).closure)
        self.assertFalse(clo["unknown"])
        self.assertIn("lib/sampo/replay.py", clo["states"])
        self.assertIn("lib/sampo", clo["states"])
        self.assertTrue(g._holds(plugin, clo))


class ReplayBudget(unittest.TestCase):  # T-11368: a verdict near the hook's script-read budget flipped between the halves
    def test_the_replay_reads_scripts_with_a_budget_far_above_the_hooks(self):
        # 2026-12-07 11:28: `sh .../run.sh` took 2.19 s CPU against the hook's 0.2 s then 2 s budgets, so one half said
        # system (cut) and the other allow; the replay judges the guard's logic, the hook bench its speed
        from sampo import selfgate as g
        env = g._env("/tmp/state")
        self.assertGreaterEqual(float(env.get("FM_GUARD_SCRIPT_BUDGET") or 0), 2.0)
        self.assertNotIn("FM_GUARD_SCRIPT_HARD", env, "the hard read stays 10x the first, as the guard derives it")
        with mock.patch.dict(os.environ, {"FM_GUARD_SCRIPT_BUDGET": "0.01"}):
            self.assertEqual(g._env("/tmp/state")["FM_GUARD_SCRIPT_BUDGET"], env["FM_GUARD_SCRIPT_BUDGET"],
                             "the session's own setting never reaches the replay")


class ReplayHalves(unittest.TestCase):  # T-7047: the base and branch replays share the stage's deadline, half each
    def test_each_half_gets_half_the_stage_limit_so_neither_is_starved(self):
        from sampo import selfgate as g

        class Stage:
            def remaining(self):
                return 1200.0
        got = {}

        def base(b, cmds, cache, limit=600):
            got["base"] = limit
            return ["allow"] * len(cmds)

        def branch(plugin, cmds, limit=600):
            got["branch"] = limit
            return ["allow"] * len(cmds)
        with mock.patch.object(g, "_base_verdicts", base), mock.patch.object(g, "_verdicts", branch):
            v0, v1, ran = g._judge_replay("base", "new", [["ls", ""]], {}, Stage())
        self.assertEqual(got, {"base": 600.0, "branch": 600.0})
        self.assertEqual((v0, v1, ran), (["allow"], ["allow"], True))


class FreshBaseLoosening(unittest.TestCase):  # T-13196: a row the branch loosens against a cached base verdict is judged again on the base
    def test_fresh_base_judges_a_loosening_on_a_cached_base_verdict(self):
        from sampo import selfgate as g
        cmds = [["rm", ""], ["pwd", ""]]
        # the cache says both were denied when it was written; the guard's live state (cwd, worktrees) has since changed:
        # on the base now rm is still denied and pwd is allowed, and the branch allows both
        cache = {"verdicts": {json.dumps(c): "deny" for c in cmds}, "closure": {"unknown": False, "states": {}}}
        calls = []

        def verdicts(plugin, cs, limit=600):
            calls.append((plugin, [c[0] for c in cs]))
            if plugin == "new":
                return ["allow"] * len(cs)
            return ["deny" if c[0] == "rm" else "allow" for c in cs]
        with mock.patch.object(g, "_verdicts", verdicts):
            v0, v1, ran = g._pair_verdicts("base", "new", cmds, cache, False)
        # rm stays a row (the fresh base denies it); pwd is no row (the fresh base allows it, as the branch does)
        self.assertEqual((v0, v1, ran), (["deny", "allow"], ["allow", "allow"], True))
        self.assertIn(("base", ["rm", "pwd"]), calls)
        self.assertEqual(cache["verdicts"], {json.dumps(c): "deny" for c in cmds})  # the stale entries stay: the cache can't prove live state


class KeyPath(unittest.TestCase):  # T-3192: the MAC key lives in the account's own ~/.config/sampo, whatever SAMPO_SECRETS says
    def setUp(self):
        import os
        import tempfile
        from types import SimpleNamespace
        home, elsewhere = tempfile.TemporaryDirectory(), tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.addCleanup(elsewhere.cleanup)
        self.home, self.elsewhere = home.name, elsewhere.name
        fake_pw = SimpleNamespace(pw_dir=self.home)
        env = {"SAMPO_SECRETS": os.path.join(self.elsewhere, "secrets.env"),
               "FOREMAN_SECRETS": os.path.join(self.elsewhere, "secrets.env")}
        for m in (mock.patch("pwd.getpwuid", lambda uid: fake_pw), mock.patch.dict(os.environ, env)):
            m.start()
            self.addCleanup(m.stop)

    def test_the_key_path_is_the_account_home_whatever_the_env_says(self):
        import os
        from sampo import selfgate as g
        self.assertEqual(g._keyfile(), os.path.join(self.home, ".config", "sampo", "selfgate.key"))

    def test_an_env_redirected_run_neither_reads_nor_writes_a_key_there(self):
        import os
        from sampo import selfgate as g
        planted = os.path.join(self.elsewhere, "selfgate.key")  # an agent-written key where the env points
        with open(planted, "wb") as f:
            f.write(b"k" * 32)
        key = g._secret()
        self.assertEqual(len(key), 32)
        self.assertNotEqual(key, b"k" * 32)
        self.assertTrue(os.path.isfile(os.path.join(self.home, ".config", "sampo", "selfgate.key")))
        self.assertEqual(os.listdir(self.elsewhere), ["selfgate.key"])


class ReplayWindow(unittest.TestCase):
    """Absolute stage limits cover all workers, retries and fresh confirmation on the base."""

    def setUp(self):
        from sampo import breaker, selfgate
        self.g = selfgate
        self.clock, self.calls, self.events = 0.0, [], []
        for patch in (mock.patch.object(breaker, "_now", lambda: self.clock),
                      mock.patch.object(breaker, "limit_s", return_value=90.0),
                      mock.patch.object(breaker.c, "load_factor", return_value=3.0),
                      mock.patch.object(breaker.c, "log_event", side_effect=lambda p, k, **kw: self.events.append(k))):
            patch.start()
            self.addCleanup(patch.stop)

    def replay(self, run, cached=False):
        cache = {"closure": {"unknown": False, "states": {}}, "verdicts": {json.dumps(["a", ""]): "deny"}} if cached else {}
        with mock.patch.object(self.g, "_run_chunk", side_effect=run):
            return self.g._judged_replay(mock.sentinel.p, "T-1", "base", "branch", [("a", "")], cache)

    def test_a_busy_base_cannot_borrow_the_branch_window(self):
        def run(tree, cmds, limit):
            self.calls.append((tree, limit))
            self.clock += limit
            return None
        with self.assertRaises(self.g.ReplayTimeout):
            self.replay(run)
        self.assertLessEqual(self.clock, 45)
        self.assertEqual([tree for tree, _ in self.calls], ["base", "base"])
        self.assertEqual(self.events.count("stage_stopped"), 1)

    def test_cached_base_confirmation_and_retry_share_the_remaining_time(self):
        def run(tree, cmds, limit):
            self.calls.append((tree, limit))
            if tree == "branch":
                self.clock += 22
                return ["allow"], None
            self.clock += limit
            return None
        with self.assertRaises(self.g.ReplayTimeout):
            self.replay(run, cached=True)
        self.assertEqual([tree for tree, _ in self.calls], ["branch", "base", "base"])
        self.assertLessEqual(self.clock, 90)
        self.assertEqual(self.events.count("stage_stopped"), 1)

    def test_a_late_success_cannot_supply_a_verdict_or_leak_its_window(self):
        def run(tree, cmds, limit):
            self.calls.append(tree)
            self.clock += 91
            return ["allow"], None
        with self.assertRaises(self.g.ReplayTimeout):
            self.replay(run)
        self.assertEqual(self.calls, ["base"])
        self.assertEqual(self.events.count("stage_stopped"), 1)
        self.assertEqual(self.replay(lambda *_: (["allow"], None))[1], ["allow"])


class ReplayStop(unittest.TestCase):  # T-7047 review: a replay cut by its window is a stopped stage, even before the stage's deadline
    def test_a_window_cut_is_recorded_as_a_stopped_stage(self):
        from sampo import breaker, selfgate
        rows = []
        with mock.patch.object(breaker, "limit_s", return_value=1200.0), \
                mock.patch.object(breaker.c, "log_event", side_effect=lambda p, kind, task=None, data=None: rows.append((kind, data))), \
                mock.patch.object(selfgate, "_judge_replay", side_effect=selfgate.ReplayTimeout("guard replay: a chunk timed out")):
            with self.assertRaises(RuntimeError):
                selfgate._judged_replay(mock.sentinel.project, "T-1", "base", "new", [("cmd", "")], None)
        stopped = [d for kind, d in rows if kind == "stage_stopped"]
        self.assertEqual([d["stage"] for d in stopped], ["replay"])
        self.assertEqual([d["stopped"] for kind, d in rows if kind == "stage_timed"], [True])
        self.assertEqual([d["ran"] for kind, d in rows if kind == "stage_timed"], [True])

    def test_a_cut_replay_backs_off_the_next_run_without_counting_as_a_completed_sample(self):
        from sampo import breaker, selfgate
        rows = []
        now = [0.0]
        def cut(*args):
            now[0] += 20
            raise selfgate.ReplayTimeout("window spent")
        with mock.patch.object(breaker, "_now", lambda: now[0]), \
                mock.patch.object(breaker.c, "ledger_tail", side_effect=lambda *a, **kw: rows), \
                mock.patch.object(breaker.c, "log_event", side_effect=lambda p, k, **kw: rows.append(kw) if k == "stage_timed" else None), \
                mock.patch.object(selfgate, "_judge_replay", side_effect=cut):
            with self.assertRaises(selfgate.ReplayTimeout):
                selfgate._judged_replay(mock.sentinel.project, "T-1", "base", "new", [("cmd", "")], {})
            self.assertEqual([s for s, stopped, _ in breaker.runs(mock.sentinel.project, "replay") if not stopped], [])
            self.assertEqual(breaker.limit_s(mock.sentinel.project, "replay"),
                             breaker.FACTOR * breaker.DEFAULT_S["replay"])

    def test_a_detached_timeout_still_stops_without_writing_a_project_ledger(self):
        from sampo import breaker
        with mock.patch.object(breaker.c, "log_event") as log:
            with breaker.stage(None, "replay", tid="T-1") as deadline:
                deadline.stop("elapsed")
            self.assertTrue(deadline.stopped)
        log.assert_not_called()


class ReplayChunks(unittest.TestCase):  # T-6154: the guard replay runs in chunks, a few processes at once; a timed-out chunk runs once more alone
    CMDS = [(f"cmd {i}", "") for i in range(10)]

    def fake(self, hang=None):
        """Stands in for each replay process (subprocess.run, so no Popen pid is ever killed): a command's verdict is its own
        text, so order shows. hang(cmds, attempt) True makes that run time out. Returns (run, log): one row per run."""
        import subprocess
        import threading
        import time
        lock, log, live, tries = threading.Lock(), [], [0], {}

        def run(args, input=None, env=None, **kw):
            cmds = json.loads(input)
            key = json.dumps(cmds)
            with lock:
                tries[key] = tries.get(key, 0) + 1
                attempt = tries[key]
                live[0] += 1
                log.append({"cmds": cmds, "state": env["FOREMAN_STATE"], "attempt": attempt, "live": live[0]})
            try:
                time.sleep(0.05)
                if hang and hang(cmds, attempt):
                    raise subprocess.TimeoutExpired(args, 600)
                return subprocess.CompletedProcess(args, 0, json.dumps([f"verdict {c}" for c, _ in cmds]), "")
            finally:
                with lock:
                    live[0] -= 1
        return run, log

    def replay(self, cmds, chunk, jobs, hang=None):
        from unittest import mock
        from sampo import selfgate as g
        run, log = self.fake(hang)
        with mock.patch.object(g, "REPLAY_CHUNK", chunk), mock.patch.object(g, "REPLAY_JOBS", jobs), \
                mock.patch.object(g.subprocess, "run", side_effect=run):
            return g._verdicts("/nonexistent/plugin", cmds), log

    def test_the_chunks_keep_the_order_and_equal_one_process(self):
        chunked, log = self.replay(self.CMDS, chunk=3, jobs=4)
        one, one_log = self.replay(self.CMDS, chunk=100, jobs=4)
        self.assertEqual(chunked, [f"verdict cmd {i}" for i in range(10)])
        self.assertEqual(chunked, one)
        self.assertEqual(len(log), 4, "10 commands in chunks of 3 are 4 runs")
        self.assertEqual(len(one_log), 1, "one chunk is one process, as before")

    def test_large_replays_bound_repeated_index_builds_and_keep_every_case(self):
        from sampo import selfgate as g
        from unittest import mock
        cmds = [(f"cmd {i}", "") for i in range(2121)]
        for load, expected in ((1, 4), (2, 2), (3, 2)):
            with self.subTest(load=load), mock.patch.object(g.c, "load_factor", return_value=load):
                got, log = self.replay(cmds, chunk=g.REPLAY_CHUNK, jobs=4)
                self.assertEqual(got, [f"verdict {cmd}" for cmd, _ in cmds])
                self.assertEqual(len(log), expected, "each process would build its own writer index")
                self.assertEqual(len(set(r["state"] for r in log)), expected)
                self.assertLessEqual(max(len(r["cmds"]) for r in log), 1100)

    def test_overlapping_lane_pools_share_one_replay_limit(self):
        import concurrent.futures
        import threading
        from sampo import selfgate as g
        from unittest import mock
        run, log = self.fake()
        start = threading.Barrier(3, timeout=10)

        def replay(_):
            start.wait()
            return g._verdicts("/nonexistent/plugin", self.CMDS)

        with mock.patch.object(g.c, "load_factor", return_value=1), mock.patch.object(g, "REPLAY_CHUNK", 1), \
                mock.patch.object(g.subprocess, "run", side_effect=run), \
                concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            rows = list(pool.map(replay, range(3)))
        self.assertEqual(rows, [[f"verdict cmd {i}" for i in range(10)]] * 3)
        self.assertEqual(len(log), 30)
        self.assertLessEqual(max(r["live"] for r in log), g.REPLAY_JOBS)

    def test_parallel_lanes_do_not_each_build_four_indexes(self):
        from sampo import selfgate as g
        from unittest import mock
        cmds = [(f"cmd {i}", "") for i in range(2000)]
        with mock.patch.object(g.c, "load_factor", return_value=1), g.QUIET.replay(), g.QUIET.replay():
            got, log = self.replay(cmds, chunk=g.REPLAY_CHUNK, jobs=4)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(2000)])
        self.assertEqual(len(log), 2)

    def test_a_wait_for_another_lane_cannot_extend_the_replay_window(self):
        from sampo import selfgate as g
        from unittest import mock
        with mock.patch.object(g, "_REPLAY_SLOTS") as slots, mock.patch.object(g, "_run_chunk") as chunk:
            slots.acquire.return_value = False
            with self.assertRaisesRegex(g.ReplayTimeout, "deadline has passed"):
                g._verdicts("/nonexistent/plugin", self.CMDS, limit=2)
            self.assertLessEqual(slots.acquire.call_args.kwargs["timeout"], 2 * g.REPLAY_LOAD_CAP)
            slots.release.assert_not_called()
            chunk.assert_not_called()

    def test_saturated_host_limits_fanout_without_dropping_checks(self):
        from sampo import selfgate as g
        from unittest import mock
        for load, limit in [(1.5, 2), (2, 2), (5, 1)]:
            with mock.patch.object(g.c, "load_factor", return_value=load):
                got, log = self.replay(self.CMDS, chunk=1, jobs=4)
            self.assertEqual(got, [f"verdict cmd {i}" for i in range(10)])
            self.assertLessEqual(max(r["live"] for r in log), limit)

    def test_no_more_than_the_jobs_run_at_once(self):
        from sampo import selfgate as g
        from unittest import mock
        with mock.patch.object(g.c, "load_factor", return_value=1):
            got, log = self.replay([(f"cmd {i}", "") for i in range(12)], chunk=1, jobs=3)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(12)])
        self.assertEqual(len(log), 12)
        self.assertLessEqual(max(r["live"] for r in log), 3)
        self.assertGreater(max(r["live"] for r in log), 1, "the chunks ran beside each other")

    def test_each_chunk_gets_its_own_state_folder_and_it_is_removed(self):
        import os
        _, log = self.replay(self.CMDS, chunk=3, jobs=4)
        states = [r["state"] for r in log]
        self.assertEqual(len(set(states)), len(states))
        self.assertFalse(any(os.path.exists(s) for s in states), "each state folder is cleaned up when its run ends")

    def test_a_timed_out_chunk_is_run_once_more_alone(self):
        got, log = self.replay(self.CMDS, chunk=3, jobs=4,
                               hang=lambda cmds, attempt: attempt == 1 and ["cmd 4", ""] in cmds)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(10)])
        retries = [r for r in log if r["attempt"] == 2]
        self.assertEqual(len(retries), 1, "the timed-out chunk is run once more")
        self.assertEqual(retries[0]["live"], 1, "the retry runs alone, no other chunk in flight")
        self.assertEqual(len(log), 5, "four chunks and one retry")

    def test_a_real_replay_in_chunks_equals_one_process(self):  # the guard itself, no stub: chunks of 2 against one process
        import os
        from sampo import selfgate as g
        plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cmds = [["ls", ""], ["rm -rf /", ""], ["git status", ""], ["rm -rf ~", ""], ["pwd", ""]]
        with mock.patch.object(g, "REPLAY_CHUNK", 2), mock.patch.object(g, "REPLAY_JOBS", 3):
            chunked = g._verdicts(plugin, cmds)
        with mock.patch.object(g, "REPLAY_CHUNK", 100):
            one = g._verdicts(plugin, cmds)
        self.assertEqual(chunked, one)
        self.assertEqual(len(one), 5)
        self.assertNotEqual(one[1], "allow", "the guard still blocks rm -rf /")

    def test_a_chunk_that_times_out_twice_refuses_with_the_reason(self):
        from unittest import mock
        from sampo import selfgate as g
        run, log = self.fake(hang=lambda cmds, attempt: ["cmd 4", ""] in cmds)
        with mock.patch.object(g, "REPLAY_CHUNK", 3), mock.patch.object(g, "REPLAY_JOBS", 4), \
                mock.patch.object(g.subprocess, "run", side_effect=run), \
                self.assertRaisesRegex(RuntimeError, "guard replay: .*timed out twice"):
            g._verdicts("/nonexistent/plugin", self.CMDS)
        self.assertEqual(sum(1 for r in log if ["cmd 4", ""] in r["cmds"]), 2, "exactly one retry, then the refusal")

    def fake_clocked(self, clock, runs, hang):
        """A subprocess stand-in on a fake clock: a run takes 1 s, or all of its timeout when hang(cmds) says so."""
        import subprocess

        def run(args, input=None, env=None, timeout=None, **kw):
            cmds = json.loads(input)
            runs.append(timeout)
            if hang(cmds):  # a process killed at its timeout has used all of it
                clock[0] += timeout
                raise subprocess.TimeoutExpired(args, timeout)
            clock[0] += 1
            return subprocess.CompletedProcess(args, 0, json.dumps([f"verdict {c}" for c, _ in cmds]), "")
        return run

    def test_a_retry_gets_only_what_the_window_has_left(self):  # T-7047 review: a first run leaves its retry the rest
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs, hangs = [0.0], [], [0]

        def hang(cmds):  # the chunk holding cmd 4 hangs once, then answers
            if ["cmd 4", ""] in cmds and not hangs[0]:
                hangs[0] += 1
                return True
            return False
        with mock.patch.object(g, "REPLAY_CHUNK", 3), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(g.c, "load_factor", return_value=1.0), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_clocked(clock, runs, hang)):
            got = g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertEqual(len(got), len(self.CMDS))
        self.assertEqual(hangs[0], 1, "the hung chunk was retried once")
        self.assertLess(runs[1], 50, "the first run takes at most half the window, so its retry has room")
        self.assertAlmostEqual(runs[-1], 100 - (clock[0] - 1), delta=1e-6, msg="the retry gets what the window has left")
        self.assertLessEqual(clock[0], 100, "the replay never runs past its window")

    def test_queued_chunks_stay_inside_the_window(self):  # T-7047 review: chunks queued behind the pool share one window
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs = [0.0], []
        with mock.patch.object(g, "REPLAY_CHUNK", 3), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(g.c, "load_factor", return_value=1.0), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_clocked(clock, runs, lambda cmds: True)), \
                self.assertRaisesRegex(RuntimeError, "timed out twice|deadline has passed"):
            g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertLessEqual(clock[0], 100, "every chunk's run, retries included, ends inside the window")

    def test_a_timed_out_chunk_under_load_is_rerun_at_a_wider_window(self):  # T-11358: the window scales with the load per CPU
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs, hangs = [0.0], [], [0]

        def hang(cmds):  # the chunk holding cmd 4 hangs once (a loaded machine), then answers
            if ["cmd 4", ""] in cmds and not hangs[0]:
                hangs[0] += 1
                return True
            return False
        with mock.patch.object(g, "REPLAY_CHUNK", 3), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(g.c, "load_factor", return_value=2.0), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_clocked(clock, runs, hang)):
            got = g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertEqual(len(got), len(self.CMDS))
        self.assertEqual(hangs[0], 1, "the hung chunk was rerun once")
        self.assertGreater(runs[-1], 50, "the rerun gets the load-scaled window: at load 2 it is wider than the unloaded half")
        self.assertGreater(runs[-1], runs[2], "the rerun is wider than the first run that timed out (runs[2] is cmd 4's first run)")
        self.assertLessEqual(clock[0], 200, "the replay stays inside its load-scaled window")

    def fake_timed(self, clock, runs, need):
        """A subprocess stand-in on a fake clock: a chunk takes need(cmds) seconds (inf for a hang). A run whose timeout
        is shorter than that is killed at its timeout, which it has used all of."""
        import subprocess

        def run(args, input=None, env=None, timeout=None, **kw):
            cmds = json.loads(input)
            runs.append(timeout)
            seconds = need(cmds)
            if seconds > timeout:
                clock[0] += timeout
                raise subprocess.TimeoutExpired(args, timeout)
            clock[0] += seconds
            return subprocess.CompletedProcess(args, 0, json.dumps([f"verdict {c}" for c, _ in cmds]), "")
        return run

    def test_one_worker_long_chunk_answers_in_its_first_run(self):  # T-15844: one worker, one chunk that needs 0.6 of the window
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs = [0.0], []
        span = 100 * min(g.REPLAY_LOAD_CAP, 3.0)  # the window at load 3: the limit scaled by the load, capped
        with mock.patch.object(g, "REPLAY_CHUNK", 100), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(g.c, "load_factor", return_value=3.0), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_timed(clock, runs, lambda cmds: 0.6 * span)):
            got = g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(10)])
        self.assertEqual(len(runs), 1, "the chunk is answered by its first run: a third of the window was too short for it")
        self.assertLessEqual(clock[0], span, "the replay stays inside its window")

    def test_one_worker_long_chunk_gets_the_window_a_quick_chunk_left(self):  # T-15844: the share counts the chunks not yet started
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs = [0.0], []
        span = 100 * min(g.REPLAY_LOAD_CAP, 3.0)

        def need(cmds):  # the first chunk is quick; the second needs 0.6 of the window
            return 1.0 if ["cmd 0", ""] in cmds else 0.6 * span
        with mock.patch.object(g, "REPLAY_CHUNK", 5), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(g.c, "load_factor", return_value=3.0), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_timed(clock, runs, need)):
            got = g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(10)])
        self.assertEqual(len(runs), 2, "each chunk is answered by its first run")
        self.assertLessEqual(clock[0], span)

    def test_one_worker_long_chunk_among_many_keeps_its_third(self):  # T-15844: a share below a third would cut a chunk the old share answered
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs = [0.0], []
        span = 100 * min(g.REPLAY_LOAD_CAP, 3.0)

        def need(cmds):  # five chunks: the first needs 0.22 of the window, more than a fifth, less than a third
            return 0.22 * span if ["cmd 0", ""] in cmds else 0.05 * span
        with mock.patch.object(g, "REPLAY_CHUNK", 2), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(g.c, "load_factor", return_value=3.0), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_timed(clock, runs, need)):
            got = g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertEqual(got, [f"verdict cmd {i}" for i in range(10)])
        self.assertEqual(len(runs), 5, "every chunk is answered by its first run, as with a third")
        self.assertLessEqual(clock[0], span)

    def test_a_chunk_that_stalls_once_has_time_for_its_retry(self):  # T-15844 review: the whole window for the first run left none
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        for load in (1.0, 3.3):
            clock, runs = [0.0], []

            def need(cmds):  # the first run hangs until it is cut; the next one answers
                return float("inf") if len(runs) == 1 else 1.0
            with self.subTest(load=load), mock.patch.object(g, "REPLAY_CHUNK", 100), mock.patch.object(g, "REPLAY_JOBS", 1), \
                    mock.patch.object(g.c, "load_factor", return_value=load), \
                    mock.patch.object(breaker, "_now", lambda: clock[0]), \
                    mock.patch.object(g.subprocess, "run", side_effect=self.fake_timed(clock, runs, need)):
                got = g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
                self.assertEqual(got, [f"verdict cmd {i}" for i in range(10)])
                self.assertEqual(len(runs), 2)

    def test_one_worker_long_chunk_that_hangs_still_ends_inside_the_window(self):  # T-15844 failure case: a chunk that never answers
        from unittest import mock
        from sampo import breaker
        from sampo import selfgate as g
        clock, runs = [0.0], []
        span = 100 * min(g.REPLAY_LOAD_CAP, 3.0)
        with mock.patch.object(g, "REPLAY_CHUNK", 100), mock.patch.object(g, "REPLAY_JOBS", 1), \
                mock.patch.object(g.c, "load_factor", return_value=3.0), \
                mock.patch.object(breaker, "_now", lambda: clock[0]), \
                mock.patch.object(g.subprocess, "run", side_effect=self.fake_timed(clock, runs, lambda cmds: float("inf"))), \
                self.assertRaises(g.ReplayTimeout):
            g._verdicts("/nonexistent/plugin", self.CMDS, limit=100)
        self.assertLessEqual(clock[0], span, "a hung chunk is cut at the window's end, not past it")
        self.assertTrue(all(t <= span for t in runs), "no run is given more time than the window")


class TmpNoFollow(unittest.TestCase):  # T-7047 review: the hook map's tmp write must not follow a planted symlink
    def test_a_symlink_planted_at_the_tmp_name_does_not_redirect_the_write(self):
        import tempfile
        from sampo import selfgate as g
        d = tempfile.mkdtemp()
        path, victim = os.path.join(d, "hook-modules.json"), os.path.join(d, "victim.txt")
        with open(victim, "w", encoding="utf-8") as f:
            f.write("keep me")
        tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
        os.symlink(victim, tmp)  # the predictable name a concurrent or hostile writer would plant
        with self.assertRaises(OSError):
            g._write_nofollow(path, {"sha": "x", "map": {}})
        with open(victim, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep me")
        self.assertFalse(os.path.exists(path), "nothing was written at the real path either")

    def test_the_hook_map_is_written_through_the_nofollow_helper(self):
        import tempfile
        from sampo import selfgate as g
        d = tempfile.mkdtemp()
        g._write_nofollow(os.path.join(d, "hook-modules.json"), {"sha": "abc", "map": {"Stop": ["a.py"]}})
        with open(os.path.join(d, "hook-modules.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"sha": "abc", "map": {"Stop": ["a.py"]}})


class CorpusLiveState(unittest.TestCase):  # T-7148: a guard verdict that reads a live process is not a gate input
    def test_live_pid_filter_leaves_a_command_reading_a_process_by_pid_out_of_the_corpus(self):
        from sampo import selfgate as g
        recent = [("readlink /proc/906493/fd/1", "/x"), ("readlink /proc/$p/fd/2", "/x"), ("git status", "/x")]
        with mock.patch("sampo.replay.corpus", return_value=recent):
            self.assertEqual(g._corpus(), [("git status", "/x")],
                             "a verdict that depends on whether /proc/<pid> is alive flips between base and branch")

    def test_live_pid_filter_keeps_a_command_naming_proc_without_a_pid(self):
        from sampo import selfgate as g
        with mock.patch("sampo.replay.corpus", return_value=[("cat /proc/cpuinfo", "/x")]):
            self.assertEqual(g._corpus(), [("cat /proc/cpuinfo", "/x")])


class HoldAtAccept(unittest.TestCase):
    """T-10487: the self-change hold a lane accept starts in the background keeps its clean verdict per (lane tip, hold_basis:
    the digest of the trunk files the hold reads, T-10723), and the train's own hold reuses it: a 72-lane train spent
    about an hour judging lanes at its start."""
    PATH = "plugin/lib/other.py"

    def setUp(self):
        import os
        import subprocess
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        self.main, self.env = tempfile.mkdtemp(), dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x",
                                                       GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@x")
        self.subprocess, self.os = subprocess, os
        self.git("init", "-q", "-b", "main")
        for rel in ("plugin/lib/fmguard.py", "plugin/lib/sampo/core.py", self.PATH):
            self.put(rel, "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.put(self.PATH, "x = 2\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "lane")
        self.tip = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "HEAD~1")
        # T-12616: land_holds reads the brief's text (preamble, sections) for its `removes: NAME` lines
        self.p, self.events = SimpleNamespace(dir=tempfile.mkdtemp()), []
        self.b = g.c.Brief.new("T-9", "Change a helper", "FIX", "S", status="active")
        self.keyfile = os.path.join(tempfile.mkdtemp(), "selfgate.key")
        self.slow = {}
        self.paired = mock.Mock(side_effect=lambda *a: (dict(self.slow), {}, {}))
        self.tree = mock.Mock(wraps=g._tree)
        for m in (mock.patch.object(g, "_keyfile", lambda: self.keyfile), mock.patch.object(g, "approved", return_value=False),
                  mock.patch.object(g, "_corpus", return_value=[]), mock.patch.object(g, "_verdicts", return_value=[]),
                  mock.patch.object(g, "_footprint", return_value={}), mock.patch("sampo.doctor.grown", return_value=[]),
                  mock.patch.object(g, "_hook_modules", return_value={"Stop": ["plugin/lib/other.py"]}),
                  mock.patch.object(g, "_paired", self.paired), mock.patch.object(g, "_tree", self.tree),
                  mock.patch.object(g.c, "consent_overridden", return_value=False),
                  mock.patch.object(g.c, "read_meta", return_value={}),
                  mock.patch.object(g.c, "log_event", side_effect=lambda *a, **k: self.events.append(a[1]))):
            m.start()
            self.addCleanup(m.stop)

    def git(self, *a):
        return self.subprocess.run(["git", "-C", self.main, *a], check=True, capture_output=True, text=True,
                                   env=self.env).stdout.strip()

    def put(self, rel, text):
        self.os.makedirs(self.os.path.dirname(self.os.path.join(self.main, rel)), exist_ok=True)
        with open(self.os.path.join(self.main, rel), "w") as f:
            f.write(text)

    def gate(self, files=None, timing=True):
        from sampo import selfgate as g
        return g.gate(self.p, self.b, self.main, self.tip, files or [self.PATH], timing=timing)

    def kept(self):
        d = self.os.path.join(self.p.dir, "selfgate-holds")
        return [self.os.path.join(d, n) for n in self.os.listdir(d)] if self.os.path.isdir(d) else []

    def test_a_hold_computed_at_accept_is_reused_by_the_train_for_the_same_tip_and_base(self):
        self.assertEqual(self.gate(), [])
        self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "the accept-time hold judged the lane")
        self.assertEqual(self.gate(), [])
        self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "the train's hold built and benched nothing")
        self.assertIn("self_gate_hold_reused", self.events)

    def test_a_moved_base_recomputes(self):
        self.gate()
        self.put("plugin/lib/more.py", "y = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "trunk moved")
        self.assertEqual(self.gate(), [])
        self.assertEqual((self.tree.call_count, self.paired.call_count), (4, 2))
        self.assertEqual(len(self.kept()), 2, "one verdict per (tip, base)")

    def trunk_moves(self, rel, text="y = 1\n"):
        self.put(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", f"trunk moved {rel}")

    def test_trunk_moving_only_in_files_the_hold_does_not_read_keeps_the_verdict(self):
        """T-10723: tests, docs and a plugin/web page are not read by the hold: the land reuses the verdict, builds and
        benches nothing, and stores no second file."""
        self.assertEqual(self.gate(), [])
        for rel in ("docs/guide.md", "plugin/tests/test_new.py", "plugin/web/page.js", "plugin/lib/notes.md",
                    "plugin/skills/x/reference.md"):
            with self.subTest(rel):
                self.trunk_moves(rel)
                self.events.clear()
                self.assertEqual(self.gate(), [])
                self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "nothing built or benched")
                self.assertEqual(self.events, ["self_gate_hold_reused"])
                self.assertEqual(len(self.kept()), 1)

    def test_trunk_changing_a_file_the_hold_reads_reruns_that_lane_and_stores_under_the_new_digest(self):
        """T-10723: a plugin/lib module, a hook, a guard-case fixture, the replay harness, the changelog or a footprint page
        is read by the hold: the kept verdict misses, the hold reruns, and a new file is stored beside the old."""
        from sampo import selfgate as g
        self.assertEqual(self.gate(), [])
        kept = 1
        for rel in ("plugin/lib/more.py", "plugin/hooks/h.py", "plugin/tests/fixtures/guard_cases.jsonl",
                    "plugin/tests/fixtures/guard_allow.jsonl", "plugin/tests/bench_hooks.py", "plugin/lib/sampo/replay.py",
                    "plugin/tests/fixtures/hook_payloads.json", "CHANGELOG.md", "plugin/skills/x/SKILL.md",
                    "plugin/agents/a.md", "plugin/rules/sampo.md", "plugin/settings.json"):
            with self.subTest(rel):
                before = self.git("rev-parse", "HEAD")
                self.trunk_moves(rel)
                self.assertNotEqual(g.hold_basis(self.main, before), g.hold_basis(self.main, self.git("rev-parse", "HEAD")))
                runs = self.paired.call_count
                self.assertEqual(self.gate(), [])
                self.assertEqual(self.paired.call_count, runs + 1, "that lane's hold reran")
                kept += 1
                self.assertEqual(len(self.kept()), kept, "stored under the new digest, the old file untouched")
                self.assertEqual(self.gate(), [])
                self.assertEqual(self.paired.call_count, runs + 1, "and the new verdict is reused")

    def test_a_trunk_move_that_reverts_to_the_same_read_set_serves_the_old_verdict(self):
        self.gate()
        self.trunk_moves("plugin/lib/more.py")
        self.git("rm", "-q", "plugin/lib/more.py")
        self.git("commit", "-q", "-m", "gone again")
        runs = self.paired.call_count
        self.gate()
        self.assertEqual(self.paired.call_count, runs, "the digest of what the hold reads is the one it was kept under")

    def test_an_unreadable_digest_keeps_and_reuses_nothing(self):
        from sampo import selfgate as g
        self.assertEqual(g.hold_basis(self.main, "0" * 40), "", "a commit git can't list gives no digest")
        self.assertEqual(g.hold_basis(self.main + "-missing", self.git("rev-parse", "HEAD")), "")
        with mock.patch.object(g, "hold_basis", return_value=""):
            self.assertEqual(self.gate(), [])
            self.assertEqual(self.kept(), [], "no digest: nothing stored")
            self.assertEqual(self.gate(), [])
            self.assertEqual(self.paired.call_count, 2, "and nothing reused")
        self.assertFalse(g.hold_cached(self.p, self.tip, "", True, [self.PATH]))

    def test_a_failed_digest_is_not_remembered(self):
        from sampo import selfgate as g
        head = self.git("rev-parse", "HEAD")
        with mock.patch.object(g, "_git", return_value=mock.Mock(returncode=128, stdout=b"")):
            self.assertEqual(g.hold_basis(self.main, head), "")
        self.assertEqual(len(g.hold_basis(self.main, head)), 64, "the next ask reads git again")

    def test_a_stranded_tree_reader_cannot_hold_its_peers_forever(self):
        from sampo import selfgate as g
        head = "c" * 40
        event = mock.Mock()
        event.wait.return_value = False
        with mock.patch.dict(g._BASIS_READING, {(self.main, head): event}), mock.patch.object(g, "_git") as read:
            self.assertEqual(g.hold_basis(self.main, head), "")
            event.wait.assert_called_once_with(180)
            read.assert_not_called()

    def test_parallel_lane_holds_share_the_first_tree_read_and_retry_a_failure(self):
        import threading
        from concurrent.futures import ThreadPoolExecutor
        from sampo import selfgate as g
        head = self.git("rev-parse", "HEAD")
        real = g._git
        for failed in (False, True):
            both = threading.Event()

            class Misses(dict):
                visits = 0

                def __contains__(self, key):
                    self.visits += 1  # under _BASIS_LOCK, before the first git read returns
                    if self.visits == 2:
                        both.set()
                    return super().__contains__(key)

            def listing(*args, **kw):
                if not both.wait(5):
                    raise AssertionError("the other lane never looked for this head")
                return mock.Mock(returncode=128) if failed else real(*args, **kw)

            with self.subTest(failed=failed), mock.patch.object(g, "_BASIS", Misses()):
                with mock.patch.object(g, "_git", side_effect=listing) as read, ThreadPoolExecutor(2) as pool:
                    results = list(pool.map(lambda _: g.hold_basis(self.main, head), range(2)))
                self.assertEqual(read.call_count, 1)
                self.assertEqual(results[0], results[1])
                self.assertEqual(len(results[0]), 0 if failed else 64)
                self.assertEqual(len(g.hold_basis(self.main, head)), 64)

    def test_the_digest_is_read_from_git_once_per_head(self):
        from sampo import selfgate as g
        head = self.git("rev-parse", "HEAD")
        calls = mock.Mock(wraps=g._git)
        with mock.patch.object(g, "_git", calls):
            self.assertEqual(g.hold_basis(self.main, head), g.hold_basis(self.main, head))
        self.assertEqual(calls.call_count, 1)

    def test_a_symlinked_hold_folder_is_refused_and_nothing_outside_it_is_deleted(self):
        import tempfile
        outside = tempfile.mkdtemp()
        old =self.os.path.join(outside, "precious.txt")
        with open(old, "w") as f:
            f.write("keep")
        self.os.utime(old, (1, 1))  # far past the day the prune removes
        self.os.symlink(outside, self.os.path.join(self.p.dir, "selfgate-holds"))
        self.assertEqual(self.gate(), [])
        self.assertEqual(self.os.listdir(outside), ["precious.txt"], "no verdict written through the link, nothing pruned")
        self.assertEqual(self.gate(), [])
        self.assertEqual(self.paired.call_count, 2, "nothing was kept, so the train judges again")

    def test_the_prune_removes_only_expired_verdict_files_and_keeps_any_other_name(self):
        d = self.os.path.join(self.p.dir, "selfgate-holds")
        self.os.makedirs(d, mode=0o700)
        stale, other = f"{'a' * 40}-{'b' * 40}.json", "notes.txt"
        for name in (stale, other, f"{'a' * 40}-{'b' * 40}.json.1.2.tmp"):
            with open(self.os.path.join(d, name), "w") as f:
                f.write("{}")
            self.os.utime(self.os.path.join(d, name), (1, 1))
        self.gate()
        from sampo import selfgate as g
        self.assertEqual(sorted(self.os.listdir(d)),
                         sorted([other, f"{self.tip}-{g.hold_basis(self.main, self.git('rev-parse', 'HEAD'))}.json"]))

    def test_a_refusal_is_not_kept_and_is_judged_again(self):
        self.slow = {"Stop": "hook Stop p95 10 -> 20 ms"}
        self.assertTrue(self.gate())
        self.assertEqual(self.kept(), [])
        self.assertTrue(self.gate())
        self.assertEqual(self.paired.call_count, 2)

    def test_a_replay_timeout_holds_with_a_line_that_says_it_timed_out_and_is_judged_again(self):  # T-11358: no verdict, not a diff
        from sampo import selfgate as g
        timeout = g.ReplayTimeout("guard replay: a chunk of 250 commands timed out twice")
        with mock.patch.object(g, "_judged_replay", side_effect=timeout) as replay:
            rows = self.gate()
            self.assertTrue(any("timed out" in r and "couldn't run" in r for r in rows), rows)
            self.assertFalse(any(r.startswith("guard:") for r in rows), "a timeout is no verdict that the change differs")
            self.assertEqual(self.kept(), [], "a hold for a timeout is never kept")
            self.gate()
            self.assertEqual(replay.call_count, 2, "the next pass judges the lane again")

    def test_a_forged_or_unsigned_verdict_is_judged_again(self):
        import json
        for name, forge in (("a tampered field", lambda d: d.update(sha="0" * 40)), ("a missing MAC", lambda d: d.pop("mac")),
                            ("a bad MAC", lambda d: d.update(mac="0" * 64)), ("another key", lambda d: d.update(key="x"))):
            with self.subTest(name):
                self.gate()
                path, = self.kept()
                with open(path) as f:
                    d = json.load(f)
                forge(d)
                with open(path, "w") as f:
                    json.dump(d, f)
                before = self.paired.call_count
                self.gate()
                self.assertEqual(self.paired.call_count, before + 1)

    def test_a_verdict_older_than_a_day_or_for_other_files_is_judged_again(self):
        import time
        self.gate()
        before = self.paired.call_count
        self.gate(files=[self.PATH, "plugin/lib/sampo/core.py"])
        self.assertEqual(self.paired.call_count, before + 1, "another changed-file list is another judgement")
        with mock.patch.object(time, "time", return_value=time.time() + 86500):
            self.gate(files=[self.PATH, "plugin/lib/sampo/core.py"])
        self.assertEqual(self.paired.call_count, before + 2)

    def test_a_verdict_without_the_hook_timing_does_not_serve_a_timed_hold(self):
        self.gate(timing=False)
        self.assertEqual(self.paired.call_count, 0)
        self.gate(timing=True)
        self.assertEqual(self.paired.call_count, 1, "timing was left out the first time: it runs now")
        self.gate(timing=False)
        self.assertEqual(self.paired.call_count, 1, "a timed verdict serves a timing-off hold")

    def test_the_push_hold_and_a_recorded_pass_keep_and_read_no_verdict(self):
        from sampo import selfgate as g
        g.gate(self.p, self.b, self.main, self.tip, [self.PATH], cache_name="selfgate-push.json")
        g.gate(self.p, self.b, self.main, self.tip, [self.PATH], passes={})
        self.assertEqual(self.kept(), [])

    def test_an_incomplete_brief_cannot_reuse_a_clean_hold_even_with_review_waived(self):
        from types import SimpleNamespace
        from sampo import lanes
        self.gate()
        with mock.patch.object(lanes, "review_hold") as review:
            for brief in (None, SimpleNamespace(id="T-9"), SimpleNamespace(id="T-9", meta="broken")):
                for check in (True, False):
                    hold = lanes.land_holds(self.p, brief, self.main, self.tip, review=check)
                    self.assertTrue(hold)
                    self.assertIn("brief", hold)
            review.assert_not_called()

    def test_the_lane_train_hold_reuses_it_through_land_holds(self):
        from sampo import lanes
        self.gate()
        guard = mock.Mock(return_value=None)
        with mock.patch.object(lanes, "private_refusal", return_value=("", "")), \
                mock.patch.object(lanes, "lane_files", return_value=[self.PATH]), \
                mock.patch("fmguard.check", guard), mock.patch.object(lanes.c, "read_meta", return_value={}), \
                mock.patch.object(lanes.c, "consent_allow", return_value=[]), \
                mock.patch.object(lanes.c, "consent_standing", return_value={}):
            held = lanes.land_holds(self.p, self.b, self.main, self.tip, review=False)
        self.assertEqual(held.why if hasattr(held, "why") else str(held), "")
        self.assertEqual((self.tree.call_count, self.paired.call_count), (2, 1), "the train ran no hold")

    def test_accept_starts_the_hold_once_per_tip_and_base_for_a_lane_that_changes_plugin(self):
        from sampo import cli, train
        b = mock.Mock(id="T-9", meta={"accepted_tip": self.tip})
        with mock.patch.object(cli, "need_brief", return_value=b), \
                mock.patch.object(train, "_spawn_hold", return_value=4242) as spawn, mock.patch.object(cli, "mutate") as mut, \
                mock.patch.object(train, "live_mode", return_value=False), \
                mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]):
            self.assertEqual(train.hold_at_accept(self.p, b, self.main, self.tip), 4242)
            spawn.assert_called_once_with(self.p, b, self.main, self.tip)
            mut.assert_called_once()
            from sampo import selfgate as g
            basis = g.hold_basis(self.main, self.git("rev-parse", "HEAD"))
            self.assertEqual(mut.call_args.args[2](b) or b.meta["hold_started"], f"{self.tip}:{basis}")
            self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip), "the same tip and digest: started once")
            self.assertEqual(spawn.call_count, 1)
            self.trunk_moves("docs/guide.md")
            self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip),
                              "trunk moved outside what the hold reads: the same digest, so no second start")
            self.assertEqual(spawn.call_count, 1)
            self.trunk_moves("plugin/lib/more.py")
            self.assertEqual(train.hold_at_accept(self.p, b, self.main, self.tip), 4242, "what the hold reads moved: it reruns")
            self.assertEqual(spawn.call_count, 2)
        with mock.patch.object(train, "_spawn_hold", return_value=4242) as spawn, mock.patch.object(train, "live_mode",
                                                                                                    return_value=False), \
                mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]), \
                mock.patch.object(g, "hold_basis", return_value=""):
            self.assertIsNone(train.hold_at_accept(self.p, mock.Mock(id="T-9", meta={}), self.main, self.tip),
                              "an unreadable digest keeps nothing: a hold started for it could never be reused")
            spawn.assert_not_called()

    def test_accept_racing_a_launch_or_using_a_stale_brief_starts_no_second_hold(self):
        from sampo import cli, train
        stale = mock.Mock(id="T-9", meta={"accepted_tip": self.tip})
        saved = mock.Mock(id=stale.id, meta=dict(stale.meta))

        def launch(*args):
            # Another accept after the initial read, even before the first PID is recorded.
            if spawn.call_count == 1:
                self.assertIsNone(train.hold_at_accept(self.p, stale, self.main, self.tip))
            return 4242

        with (mock.patch.object(train, "_spawn_hold", side_effect=launch) as spawn,
              mock.patch.object(cli, "need_brief", return_value=saved),
              mock.patch.object(cli, "mutate", side_effect=lambda p, tid, fn, *a: fn(saved)),
              mock.patch.object(train, "live_mode", return_value=False),
              mock.patch("sampo.lanes.lane_files", return_value=[self.PATH])):
            self.assertEqual(train.hold_at_accept(self.p, stale, self.main, self.tip), 4242)
            self.assertIn("hold_started", saved.meta)
            self.assertIsNone(train.hold_at_accept(self.p, stale, self.main, self.tip))
            saved.meta.clear()  # the reviewed tip was withdrawn
            self.assertIsNone(train.hold_at_accept(self.p, stale, self.main, self.tip))
            spawn.assert_called_once_with(self.p, saved, self.main, self.tip)

    def test_accept_starts_no_hold_for_a_lane_that_leaves_plugin_alone_or_has_one_kept(self):
        from sampo import selfgate as g
        from sampo import train
        b = mock.Mock(id="T-9", meta={})
        with mock.patch.object(train, "_spawn_hold", return_value=4242) as spawn, mock.patch.object(train, "live_mode",
                                                                                                    return_value=False):
            with mock.patch("sampo.lanes.lane_files", return_value=["docs/a.md"]):
                self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip))
            self.gate()
            with mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]):
                self.assertTrue(g.hold_cached(self.p, self.tip, g.hold_basis(self.main, self.git("rev-parse", "HEAD")), True,
                                              [self.PATH]))
                self.assertIsNone(train.hold_at_accept(self.p, b, self.main, self.tip), "a clean verdict is already kept")
        spawn.assert_not_called()

    def test_the_hold_process_judges_the_lane_it_was_started_for_and_nothing_else(self):
        from sampo import cli, train
        a = {"project": ["s", "r", self.p.dir, "l"], "main": self.main, "id": "T-9", "tip": self.tip}
        gate = mock.Mock(return_value=[])
        with mock.patch.object(train.c, "Project", return_value=self.p), \
                mock.patch.object(cli, "need_brief", return_value=self.b), mock.patch.object(train, "live_mode", return_value=False), \
                mock.patch("sampo.lanes.lane_files", return_value=[self.PATH]), mock.patch("sampo.selfgate.gate", gate), \
                mock.patch.object(train, "_check_turn", mock.MagicMock()):
            with mock.patch.object(train, "_lane_tip", return_value=self.tip):
                train._hold_child(a)
            gate.assert_called_once_with(self.p, self.b, self.main, self.tip, [self.PATH], timing=True)
            with mock.patch.object(train, "_lane_tip", return_value="f" * 40):
                train._hold_child(a)
            self.assertEqual(gate.call_count, 1, "the lane's tip moved: no hold for the old one")


class _GateRepo(unittest.TestCase):  # T-10413: git-built trunk and lane, the replays faked: base blocks every command, branch allows
    PATH = "plugin/lib/other.py"

    def repo(self, lane_files, base_files=None):
        """(tip): a trunk with fmguard.py, other.py and base_files {rel: text}, and a lane commit that writes lane_files on top."""
        import subprocess
        import tempfile
        self.main = tempfile.mkdtemp()
        self.env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@x", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@x")
        self.subprocess = subprocess
        self.git("init", "-q", "-b", "main")
        self.put("plugin/lib/fmguard.py", "x = 1\n")
        self.put(self.PATH, "x = 1\n")
        for rel, text in (base_files or {}).items():
            self.put(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        for rel, text in lane_files.items():
            self.put(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "lane")
        tip = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "HEAD~1")
        return tip

    def git(self, *a):
        return self.subprocess.run(["git", "-C", self.main, *a], check=True, capture_output=True, text=True,
                                   env=self.env).stdout.strip()

    def put(self, rel, text):
        os.makedirs(os.path.dirname(os.path.join(self.main, rel)), exist_ok=True)
        with open(os.path.join(self.main, rel), "w") as f:
            f.write(text)

    def start_mocks(self, standing=False):
        """Patches the replays, the footprint and the consents; self.events collects the ledger events the gate logs."""
        import tempfile
        from types import SimpleNamespace
        from sampo import selfgate as g
        self.g, self.events = g, []
        self.keyfile = os.path.join(tempfile.mkdtemp(), "selfgate.key")
        self.p, self.b = SimpleNamespace(dir=tempfile.mkdtemp()), SimpleNamespace(id="T-10413")
        # base (its path has no "branch") blocks every command; the lane's tree allows it
        self.verdicts = mock.Mock(side_effect=lambda plugin, cmds, limit=600: ["allow" if "branch" in plugin else "block"] * len(cmds))
        for m in (mock.patch.object(g, "_keyfile", lambda: self.keyfile), mock.patch.object(g, "approved", return_value=False),
                  mock.patch.object(g, "_corpus", return_value=[]), mock.patch.object(g, "_verdicts", self.verdicts),
                  mock.patch.object(g, "_footprint", return_value={}), mock.patch("sampo.doctor.grown", return_value=[]),
                  mock.patch.object(g, "_hook_modules", return_value={}),
                  mock.patch.object(g.c, "consent_overridden", return_value=False), mock.patch.object(g.c, "read_meta", return_value={}),
                  mock.patch.object(g.c, "consent_standing", return_value={"core"} if standing else set()),
                  mock.patch.object(g.c, "log_event", side_effect=lambda *a, **k: self.events.append(a[1]))):
            m.start()
            self.addCleanup(m.stop)

    def gate(self, tip, files=None):
        return self.g.gate(self.p, self.b, self.main, tip, files or [self.PATH], timing=False)


class ReplayCut(_GateRepo):
    def test_a_replay_cut_at_its_deadline_holds_its_lane_and_the_next_lane_gets_its_verdict(self):
        """T-8331 (T-7086): a real replay process outlives its limit and is ended; the train's holds go on to the next lane."""
        import time
        from types import SimpleNamespace
        from sampo import train
        slow = self.repo({self.PATH: "x = 2\n"})
        self.git("checkout", "-q", "-b", "two")
        self.put("plugin/web/page.js", "1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "lane two")
        fine = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", fine + "~1")  # trunk's commit, which both lanes start from
        from sampo import selfgate
        real = selfgate._verdicts  # before the fixture replaces it
        self.start_mocks()
        ended = []

        def cut(plugin, cmds, limit=600):
            t0 = time.monotonic()
            with mock.patch.object(self.g, "_RUNNER", "import time; time.sleep(30)"):
                try:
                    return real(plugin, cmds or [("ls", "")], limit=0.6)
                finally:
                    ended.append(time.monotonic() - t0)
        rows = [(SimpleNamespace(id="T-1", files=[self.PATH]), slow), (SimpleNamespace(id="T-2", files=["plugin/web/page.js"]), fine)]
        held = lambda p, b, main, tip, base=None: "; ".join(self.g.gate(p, b, main, tip, b.files, timing=False))  # noqa: E731
        with mock.patch.object(self.g, "_verdicts", cut), mock.patch.object(self.g, "_corpus", return_value=[("ls", "")]), \
                mock.patch.object(train, "_held", held), mock.patch.object(train, "hold_jobs", return_value=1):
            first, second = train._holds(self.p, self.main, rows)
        self.assertTrue(ended and max(ended) < 20, ended)
        self.assertIn(self.g.COULDNT, first)
        self.assertEqual(second, "", "the lane after the cut is judged on its own change")


class JudgedApproval(_GateRepo):
    """T-3649. A refusal and its approval describe the integrated tree."""

    def setUp(self):
        from sampo import selfgate as g
        case = '{"id":"example","cmd":"make x","cwd":""}\n'
        self.tip = self.repo({self.PATH: "x = 2\n"}, base_files={"plugin/tests/fixtures/guard_cases.jsonl": case})
        approve = g.approved
        self.start_mocks()
        self.b.meta = {}
        self.rows = []
        for patch in (mock.patch.object(g, "approved", approve),
                      mock.patch.object(g.c, "ledger_events", return_value=self.rows),
                      mock.patch.object(g.c, "log_event", side_effect=self.record)):
            patch.start()
            self.addCleanup(patch.stop)

    def record(self, p, event, **fields):
        self.rows.append(dict(event=event, **fields))

    def grant(self):
        self.record(self.p, "approval_granted", task=self.b.id, data={"allow": ["core"]})

    def move(self, path):
        self.put(path, "new base\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "base moved")

    def test_rerun_on_the_approved_tree_passes_but_a_new_base_needs_review(self):
        self.assertTrue(self.gate(self.tip))
        self.grant()
        self.assertEqual(self.gate(self.tip), [])
        self.move("notes.txt")
        self.assertTrue(self.gate(self.tip))
        self.grant()
        self.assertEqual(self.gate(self.tip), [])
        rows = [r["data"] for r in self.rows if r["event"] == "self_change_refused"]
        self.assertEqual([r["tree"] for r in rows], [self.git("rev-parse", self.tip + "^{tree}"),
                                                     self.git("merge-tree", "--write-tree", "HEAD", self.tip)])

    def test_an_accepted_slowdown_lands_by_the_route_its_refusal_names(self):  # T-9047 review
        g, files = self.g, [self.PATH]
        same = contextlib.nullcontext(("a", "z"))
        with mock.patch.object(g, "PIPELINE_FILES", (self.PATH,)), mock.patch.object(g, "_same_fixture", return_value=same), \
                mock.patch.object(g, "_paired", return_value=({}, {}, {})), mock.patch.object(g, "hook_map", return_value=None), \
                mock.patch.object(g, "needs_timing", return_value=False), \
                mock.patch.object(g, "pipeline_rows", side_effect=lambda *a, **k: ["pipeline land 4.0 -> 5.4 CPU s"]) as timed:
            held = g.gate(self.p, self.b, self.main, self.tip, files)  # as sampo lane merge ID holds its lane
            route = next(r for r in held if r.startswith("pipeline "))
            self.assertIn(f"sampo lane merge {self.b.id}, then the user's yes to its refusal (sampo ask {self.b.id} core)", route)
            self.assertEqual(timed.call_args.args[:2], ("a", "z"), "both on the base's fixture")
            self.grant()
            self.assertEqual(g.gate(self.p, self.b, self.main, self.tip, files), [], "the yes on the lane passes it")
            self.assertEqual(timed.call_count, 1)

    def test_only_the_pipeline_pair_overlaps_the_repository_check(self):
        from sampo import train
        barrier = threading.Barrier(2, timeout=5)
        g = self.g
        events = []

        def pair(*args, **kw):
            events.append("pair")
            barrier.wait()
            kw["say"]("measurement note")
            return ["pipeline land 4 -> 8 CPU s"]

        def check():
            events.append("shape")
            barrier.wait()
            return train.ShapeVerdict("green")

        with mock.patch.object(g, "PIPELINE_FILES", (self.PATH,)), \
                mock.patch.object(g, "_same_fixture", return_value=contextlib.nullcontext(("a", "z"))), \
                mock.patch.object(g, "needs_timing", return_value=False), mock.patch.object(g, "hook_map", return_value=None), \
                mock.patch.object(g, "pipeline_rows", side_effect=pair), mock.patch.object(g.c, "update_meta"), \
                mock.patch.object(g.c, "host_strain", return_value=None), \
                mock.patch.object(g.c, "_memory_short", return_value=None), \
                mock.patch.object(train, "_git", return_value=mock.Mock(stdout=self.tip)), \
                mock.patch.object(g, "timing_due", return_value=(True, [])):
            _, slow, notes, _ = train._shape_and_timing(self.p, self.main, "scratch", "base", [self.PATH],
                                                  ["lane"], check, self.fail)
        self.assertCountEqual(events, ["shape", "pair"])
        self.assertIn("measurement note", notes)
        self.assertTrue(any("pipeline land 4" in r for r in slow))

    def test_a_cut_during_the_pair_leaves_no_timing_verdict_and_waits_for_the_worker(self):
        from sampo import train
        g, closed = self.g, threading.Event()
        started = threading.Event()

        def pair(*args, **kw):
            self.assertTrue(started.wait(10))
            closed.set()
            return ["pipeline this result must not become a refusal"]

        def check():
            started.set()
            return train.ShapeVerdict("cut", "no verdict")

        def split(verdict):
            self.assertTrue(closed.is_set())
            self.assertEqual(verdict.verdict, "cut")
            raise g.c.PolicyError("no verdict")

        with mock.patch.object(g, "PIPELINE_FILES", (self.PATH,)), \
                mock.patch.object(g, "_same_fixture", return_value=contextlib.nullcontext(("a", "z"))), \
                mock.patch.object(g, "needs_timing", return_value=False), mock.patch.object(g, "hook_map", return_value=None), \
                mock.patch.object(g, "pipeline_rows", side_effect=pair), mock.patch.object(g.c, "update_meta") as publish, \
                mock.patch.object(g.c, "host_strain", return_value=None), mock.patch.object(g, "_settle") as settle, \
                mock.patch.object(g.c, "_memory_short", return_value=None), \
                mock.patch.object(train, "_git", return_value=mock.Mock(stdout=self.tip)), \
                mock.patch.object(g, "timing_due", return_value=(True, [])):
            with self.assertRaisesRegex(g.c.PolicyError, "no verdict"):
                train._shape_and_timing(self.p, self.main, "scratch", "base", [self.PATH], ["lane"], check, split)
            settle.assert_not_called()
            self.assertFalse(any(train.LIVE_TIMING_HOLD in call.kwargs for call in publish.call_args_list))

    def test_a_repository_error_during_timing_names_only_the_failed_train_for_retry(self):
        from types import SimpleNamespace
        from sampo import train
        g = self.g
        merged = [(SimpleNamespace(id=tid), None) for tid in ("T-0123", "T-0421")]
        check = mock.Mock(side_effect=OSError("lost checkout"))

        def overlap(*args, during_pipeline):
            during_pipeline()
            self.fail("a failed repository check must stop the comparison")

        with mock.patch.object(g, "PIPELINE_FILES", (self.PATH,)), \
                mock.patch.object(g.c, "host_strain", return_value=None), mock.patch.object(g.c, "_memory_short", return_value=None), \
                mock.patch.object(train, "_live_timing", side_effect=overlap), \
                self.assertRaisesRegex(g.c.PolicyError, "repository check failed") as stopped:
            train._shape_and_timing(self.p, self.main, "scratch", "base", [self.PATH], merged, check, self.fail)
        check.assert_called_once()
        self.assertIs(stopped.exception.__cause__, check.side_effect)
        self.assertEqual(stopped.exception.then, "sampo lane land T-0123 T-0421")

    def test_a_split_discards_original_timing_and_judges_the_rebuilt_batch(self):
        from sampo import train
        g, events = self.g, []

        def check():
            events.append("shape")
            return train.ShapeVerdict("red", "test_a.X")

        def split(v):
            events.append("split")
            self.assertEqual(v.names, "test_a.X")
            return ["kept"]

        def timing(p, main, wt, base, files, told, during_pipeline=None):
            if during_pipeline:
                events.append("pair")
                told.append("stale")
                during_pipeline()
                self.fail("the split must unwind the original gate")
            events.append("retime")
            self.assertEqual(files, ["plugin/kept.py"])
            told.append("current")
            return ["slow after split"]

        with mock.patch.object(g, "PIPELINE_FILES", (self.PATH,)), \
                mock.patch.object(g.c, "host_strain", return_value=None), mock.patch.object(g.c, "_memory_short", return_value=None), \
                mock.patch.object(train, "_train_files", return_value=["plugin/kept.py"]), \
                mock.patch.object(train, "_live_timing", side_effect=timing):
            result = train._shape_and_timing(self.p, self.main, "scratch", "base", [self.PATH], ["both"], check, split)
        self.assertEqual(events, ["pair", "shape", "split", "retime"])
        self.assertEqual(result[:3], (["kept"], ["slow after split"], ["current"]))

    def test_cached_timing_and_memory_pressure_never_skip_the_shape_check(self):
        from sampo import train
        g = self.g
        for pressure in (None, "low memory"):
            with self.subTest(pressure=pressure), mock.patch.object(g, "PIPELINE_FILES", (self.PATH,)), \
                    mock.patch.object(g.c, "host_strain", return_value=None), mock.patch.object(g.c, "_memory_short", return_value=pressure), \
                    mock.patch.object(train, "_live_timing", return_value=[]) as timing:
                check = mock.Mock(return_value=train.ShapeVerdict("green"))
                result = train._shape_and_timing(self.p, self.main, "scratch", "base", [self.PATH], ["lane"], check, self.fail)
                self.assertEqual(result[:3], (["lane"], [], []))
                check.assert_called_once()
                timing.assert_called_once()
                self.assertEqual(bool(timing.call_args.kwargs.get("during_pipeline")), not pressure)

    def test_a_speed_that_was_not_compared_is_printed_and_handed_to_the_lands_report(self):
        import io
        g, told = self.g, []
        with mock.patch.object(g, "PIPELINE_FILES", (self.PATH,)), mock.patch.object(g, "_paired", return_value=({}, {}, {})), \
                mock.patch.object(g, "_same_fixture", return_value=contextlib.nullcontext(("a", "z"))), \
                mock.patch.object(g, "hook_map", return_value=None), mock.patch.object(g, "needs_timing", return_value=False), \
                mock.patch.object(g, "pipeline_rows", side_effect=lambda *a, **k: k["say"]("not compared: why") or []), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            g.gate(self.p, self.b, self.main, self.tip, [self.PATH], told=told)
        self.assertEqual(told, ["not compared: why"])
        self.assertIn("self-change gate: not compared: why", err.getvalue())

    def test_an_unmerged_lane_is_refused_logged_and_passes_on_no_yes(self):
        self.move(self.PATH)
        self.assertIn("Merge main into the lane first", self.gate(self.tip)[0])
        self.assertIn("self_gate_unmerged", [r["event"] for r in self.rows])
        self.grant()
        self.assertTrue(self.gate(self.tip))
        dead = subprocess.CompletedProcess(["git"], 128, "", "fatal: no room on the disk")
        real = self.g.c._git
        with mock.patch.object(self.g.c, "_git", side_effect=lambda root, *a, **k: dead if a[0] == "merge-tree" and k.get("proc") else real(root, *a, **k)):
            self.assertIn("no room on the disk", self.gate(self.tip)[0], "a git that failed is no conflict to merge away")

    def test_a_base_benched_at_another_cpu_weight_is_measured_again(self):
        keys = []
        for argv in ([], ["systemd-run", "-p", "CPUWeight=20"], ["systemd-run", "-p", "CPUWeight=100"]):
            with mock.patch.object(self.g.c, "prio_argv", return_value=argv):
                keys.append(self.g._key(os.path.join(self.main, "plugin")))
        self.assertEqual(len(set(keys)), 3)

    def test_a_clean_tip_diagnostic_cannot_approve_an_unavailable_merge(self):
        self.move(self.PATH)
        self.verdicts.side_effect = lambda plugin, cmds, limit=600: ["allow"] * len(cmds)
        deferred = {}
        with mock.patch.object(self.g, "_log_pass") as logged, \
                mock.patch.object(self.g.c, "consent_standing", return_value={"core"}):
            for spec in ({}, {"record": True}, {"passes": deferred}):
                with self.subTest(mode=tuple(spec)):
                    out = self.g.gate(self.p, self.b, self.main, self.tip, [self.PATH], timing=False, **spec)
                    self.assertTrue(any(row.startswith(self.g.COULDNT) and "integrated tree" in row for row in out), out)
            logged.assert_not_called()
            self.assertEqual(deferred, {})
        self.assertEqual(sum(e["event"] == "self_gate_unmerged" for e in self.rows), 3)
        self.assertFalse(any(e["event"] == "self_gate_hold_reused" for e in self.rows))

    def test_cached_refusal_keeps_its_tree(self):
        first = self.gate(self.tip)
        self.assertTrue(first)
        self.assertEqual(self.gate(self.tip), first)
        rows = [r["data"] for r in self.rows if r["event"] == "self_change_refused"]
        self.assertTrue(rows[-1]["memo"])
        self.assertEqual(rows[-1].get("tree"), self.git("rev-parse", self.tip + "^{tree}"))


class RefusalMemo(_GateRepo):  # T-10413: a repeat hold of the same commit, trunk and gate key reads its refusal back, signed
    CASE = '{"id": "m1", "cmd": "make x", "cwd": "", "should": "allow", "why": "plain build"}\n'

    def setUp(self):  # T-10446: the case file is on trunk; the lane changes code, since a sealed file the lane adds is its own refusal
        self.tip = self.repo({self.PATH: "x = 2\n"}, base_files={"plugin/tests/fixtures/guard_cases.jsonl": self.CASE})
        self.start_mocks()

    def test_a_second_hold_of_the_same_commit_and_base_returns_the_cached_refusal_without_a_replay(self):
        import time
        first = self.gate(self.tip)
        calls, t0 = self.verdicts.call_count, time.monotonic()
        second = self.gate(self.tip)
        self.assertLess(time.monotonic() - t0, 1.0)
        self.assertEqual(first, ["guard: make x: base block, branch allow"])
        self.assertEqual(second, first)
        self.assertEqual(self.verdicts.call_count, calls, "the second hold runs no replay")

    def test_the_cached_hold_logs_one_self_change_refused_event(self):
        self.gate(self.tip)
        before = self.events.count("self_change_refused")
        self.gate(self.tip)
        self.assertEqual(self.events.count("self_change_refused") - before, 1)

    def test_a_moved_trunk_is_judged_again(self):
        self.gate(self.tip)
        calls = self.verdicts.call_count
        self.git("commit", "-q", "--allow-empty", "-m", "trunk moves")
        self.gate(self.tip)
        self.assertGreater(self.verdicts.call_count, calls)

    def test_a_changed_gate_key_is_judged_again(self):
        self.gate(self.tip)
        calls = self.verdicts.call_count
        with mock.patch.object(self.g, "gate_key", return_value="another-key"):
            self.gate(self.tip)
        self.assertGreater(self.verdicts.call_count, calls)

    def test_a_forged_or_unsigned_refusal_memo_is_judged_again(self):
        self.gate(self.tip)
        folder = os.path.join(self.p.dir, self.g.REFUSAL_DIR)
        names = os.listdir(folder)
        self.assertTrue(names, "the first refusal is memoised")
        for n in names:
            with open(os.path.join(folder, n), "w") as f:
                json.dump({"sha": self.tip, "rows": [], "guard": [], "mac": "forged"}, f)
        calls = self.verdicts.call_count
        self.assertEqual(self.gate(self.tip), ["guard: make x: base block, branch allow"])
        self.assertGreater(self.verdicts.call_count, calls, "a memo without a valid MAC is not served")

    def test_a_non_ascii_mac_or_a_fifo_memo_is_judged_again_not_raised(self):  # hmac.compare_digest takes ASCII only
        self.gate(self.tip)
        folder = os.path.join(self.p.dir, self.g.REFUSAL_DIR)
        for n in os.listdir(folder):
            with open(os.path.join(folder, n), "w", encoding="utf-8") as f:
                json.dump({"sha": self.tip, "rows": [], "guard": [], "mac": "é"}, f)
        self.assertEqual(self.gate(self.tip), ["guard: make x: base block, branch allow"])
        for n in os.listdir(folder):
            os.unlink(os.path.join(folder, n))
            os.mkfifo(os.path.join(folder, n))
        self.assertEqual(self.gate(self.tip), ["guard: make x: base block, branch allow"])

    def test_a_memo_older_than_a_day_is_judged_again(self):
        self.gate(self.tip)
        folder = os.path.join(self.p.dir, self.g.REFUSAL_DIR)
        for n in os.listdir(folder):
            os.utime(os.path.join(folder, n), (1, 1))
        calls = self.verdicts.call_count
        self.gate(self.tip)
        self.assertGreater(self.verdicts.call_count, calls, "a refusal memo expires with the clean verdicts (CACHE_S)")


class StandingFalsePositive(_GateRepo):  # T-10413: a labelled false-positive guard row passes the standing core yes; a destructive one never
    ALLOW = "plugin/tests/fixtures/guard_allow.jsonl"
    FP = {"id": "fp1", "cmd": "git fetch origin", "cwd": "", "should": "allow", "label": "false-positive", "category": "remote",
          "why": "a fetch from origin the guard blocked; nothing is pushed"}  # pipe-shell is destructive (risk.DESTRUCTIVE): not a fixture for a pass
    DESTRUCTIVE = {"id": "fp2", "cmd": "git push --force origin main", "cwd": "", "should": "allow", "label": "false-positive",
                   "category": "git-destructive", "why": "labelled a false positive, still a force push"}
    UNLABELLED = {"id": "u1", "cmd": "make x", "cwd": "", "should": "allow", "why": "plain build"}

    def refuse(self, rows, standing=True, trunk=True):
        """The hold of a lane that adds rows to the allow file; trunk=True puts the labels on trunk first (where they count)."""
        lines = "".join(json.dumps(r) + "\n" for r in rows)
        if trunk:
            tip = self.repo({"plugin/lib/other2.py": "x = 2\n"}, base_files={self.ALLOW: lines})
        else:
            tip = self.repo({self.ALLOW: lines})
        self.start_mocks(standing=standing)
        return self.gate(tip)

    def test_a_labelled_false_positive_on_trunk_passes_under_the_standing_core_yes(self):
        self.assertEqual(self.refuse([self.FP]), [])
        self.assertIn("self_change_standing_pass", self.events)

    def test_a_label_the_lane_adds_itself_is_refused_under_the_standing_yes(self):  # the review's bypass: a lane can't label its own loosening
        self.assertTrue(self.refuse([self.FP], trunk=False))

    def test_the_labelled_false_positive_row_is_refused_without_a_standing_yes(self):
        self.assertTrue(self.refuse([self.FP], standing=False))

    def test_a_destructive_category_row_is_refused_even_when_labelled(self):
        out = self.refuse([self.FP, self.DESTRUCTIVE])  # the hold is refused as a whole: the destructive row holds it
        self.assertTrue(any("git push --force origin main" in r for r in out), out)
        self.assertNotIn("self_change_standing_pass", self.events)

    def test_an_unlabelled_guard_row_is_refused_under_the_standing_yes(self):
        self.assertTrue(self.refuse([self.UNLABELLED]))

    def test_an_unlabelled_entry_sharing_a_labelled_rows_text_is_refused(self):  # the row text omits the cwd: both entries count
        from sampo import selfgate as g
        row = "guard: git fetch origin: base block, branch allow"
        guard = [{"row": row, "cmd": "git fetch origin", "cwd": "", "loosen": True, "broke": False},
                 {"row": row, "cmd": "git fetch origin", "cwd": "/d", "loosen": True, "broke": False}]
        with mock.patch.object(g, "_labelled_fp", return_value={("git fetch origin", ""): "fp1"}):
            self.assertFalse(g._standing_ok("main", "head", [row], guard))
            self.assertTrue(g._standing_ok("main", "head", [row], guard[:1]))

    def test_a_labelled_row_with_no_category_is_refused(self):
        self.assertTrue(self.refuse([dict(self.FP, category="")]))

    def test_a_labelled_row_outside_the_allowlist_is_refused(self):  # an unknown category fails closed
        self.assertTrue(self.refuse([dict(self.FP, category="pipe-shel")]))


class SealedGrader(_GateRepo):  # T-10446: a sealed bench or holdout file must equal its base blob; a holdout-score drop is refused
    CASE = "plugin/tests/fixtures/guard_allow.jsonl"
    FMGUARD = "plugin/lib/fmguard.py"

    def ids(self, split, n):
        """n case ids on one split of bench.split_of (T-0734: one case in five is held out)."""
        from sampo import bench
        out = [f"sealed-{i}" for i in range(1000) if bench.split_of(f"sealed-{i}") == split]
        return out[:n]

    def rows(self, ids):
        return "".join(json.dumps({"id": i, "cmd": f"make {i}", "cwd": "", "should": "allow", "why": "plain build"}) + "\n"
                       for i in ids)

    def test_a_branch_that_edits_a_sealed_case_file_is_refused(self):
        base = self.rows(self.ids("holdout", 2) + self.ids("train", 2))
        tip = self.repo({self.CASE: base.replace("plain build", "a reworded reason")}, base_files={self.CASE: base})
        self.start_mocks()
        out = self.gate(tip, files=[self.CASE])
        self.assertTrue(any("sealed" in r and self.CASE in r for r in out), out)

    def test_a_branch_that_lowers_the_holdout_score_is_refused(self):
        holdout, train = self.ids("holdout", 3), self.ids("train", 2)
        tip = self.repo({self.FMGUARD: "x = 2\n"}, base_files={self.CASE: self.rows(holdout + train)})
        self.start_mocks()
        blocked = {f"make {i}" for i in holdout}  # the base allows every case; the branch blocks the holdout ones only

        def verdicts(plugin, cmds, limit=600):
            return ["block" if "branch" in plugin and cmd in blocked else "allow" for cmd, _cwd in cmds]
        self.verdicts.side_effect = verdicts
        out = self.gate(tip, files=[self.FMGUARD])
        self.assertTrue(any(r.startswith("holdout-score") and "base 3/3" in r and "branch 0/3" in r for r in out), out)

    def test_a_command_labelled_both_ways_has_no_holdout_expectation(self):  # T-10446: one verdict per command, so no score for it
        from sampo import selfgate as g
        hid = self.ids("holdout", 1)[0]
        blocked = json.dumps({"id": hid, "cmd": f"make {hid}", "cwd": "", "should": "block", "why": "x"}) + "\n"
        tip = self.repo({self.PATH: "x = 2\n"}, base_files={self.CASE: self.rows([hid])})
        self.assertEqual(g._holdout_labels(self.main, tip), {(f"make {hid}", ""): "allow"})  # the one label is there
        tip = self.repo({self.PATH: "x = 3\n"}, base_files={self.CASE: self.rows([hid]) + blocked})
        self.assertEqual(g._holdout_labels(self.main, tip), {})

    def test_a_neutral_change_passes(self):
        tip = self.repo({self.PATH: "x = 2\n"}, base_files={self.CASE: self.rows(self.ids("holdout", 2) + self.ids("train", 2))})
        self.start_mocks()
        self.verdicts.side_effect = lambda plugin, cmds, limit=600: ["allow"] * len(cmds)
        self.assertEqual(self.gate(tip), [])


class RunnerTreePaths(ClosureSkip):  # T-9881: the shipped runner records a tree path as written, and an os.access probe
    """The real _RUNNER (self.run_chunk, kept before ClosureSkip's stub) replays a fixture guard; what its closure records
    is what a branch change is judged against. Verify: -k RunnerTreePaths."""
    locals().update({n: None for n in dir(ClosureSkip) if n.startswith("test_")})  # only the base's setUp and helpers

    locals().update({n: None for n in dir(ClosureSkip) if n.startswith("test_")})  # they run in ClosureSkip, not again here

    PROBE = r'''import os
HERE = os.path.dirname(os.path.abspath(__file__))
def resolve_cwd(y):
    return y
def _key(x, y):
    return __import__("json").dumps([x, y])
def verdicts(cmds, guard):
    out = {}
    for x, y in cmds:
        if x == "probe":  # an existence probe of a file that may appear
            out[_key(x, y)] = "deny" if os.access(os.path.join(HERE, "flag.txt"), os.F_OK) else "allow"
        elif x == "link":  # a read through a link inside the tree: its verdict is the link's text
            with open(os.path.join(HERE, "link.txt")) as f:
                out[_key(x, y)] = f.read().strip()
        elif x == "shadow":  # an import by bare name: a new plugin/lib file of that name answers instead of the stdlib
            out[_key(x, y)] = getattr(__import__("colorsys"), "SAYS", "allow")
    return out
'''

    def fixture(self, replay):
        import tempfile
        root = tempfile.mkdtemp()
        self.apply(root, {"lib/sampo/__init__.py": "", "lib/sampo/replay.py": replay, "lib/fmguard.py": ""})
        return root

    def test_the_skip_holds_end_to_end_under_the_real_runner(self):
        """Two of ClosureSkip's cases with the shipped runner in place of its stub: a file outside the closure keeps the
        base's verdict with no branch replay, a rule the guard read replays the branch."""
        from sampo import selfgate as g
        self.apply(self.base, {"lib/sampo/__init__.py": "", "lib/sampo/replay.py": self.REPLAY, "lib/fmguard.py": ""})

        def chunk(plugin, cmds, *a, **kw):
            self.calls.append((plugin, cmds))
            return self.run_chunk(plugin, cmds, *a, **kw)
        with mock.patch.object(g, "_run_chunk", chunk):
            b = self.branch({"lib/sampo/unused.txt": "b\n"})
            self.assertEqual(self.judge(b, cwd="/"), (["allow", "deny"], ["allow", "deny"], False))
            self.assertEqual((self.chunks(self.base), self.chunks(b)), (1, 0))
            b = self.branch({"lib/sampo/rules.txt": self.RULES + "allow rm\n"})
            self.assertEqual(self.judge(b, cwd="/"), (["allow", "deny"], ["allow", "allow"], True))

    def test_an_access_probe_of_a_file_that_appears_is_in_the_closure(self):
        root = self.fixture(self.PROBE)
        vals, clo = self.run_chunk(root, [["probe", "/"]], 60)
        self.assertEqual(vals, ["allow"])
        self.assertIn("lib/sampo/flag.txt", clo["paths"], "a probe of a missing file is a read the closure must see")
        self.apply(root, {"lib/sampo/flag.txt": "x\n"})
        vals, _ = self.run_chunk(root, [["probe", "/"]], 60)
        self.assertEqual(vals, ["deny"], "the file appearing changes the verdict, so the closure must catch it")

    def test_a_link_inside_the_tree_is_recorded_as_written_when_its_target_is_outside(self):
        import tempfile
        outside = tempfile.mkdtemp()
        target = os.path.join(outside, "rules.txt")
        with open(target, "w") as f:
            f.write("allow\n")
        root = self.fixture(self.PROBE)
        os.symlink(target, os.path.join(root, "lib/sampo/link.txt"))
        vals, clo = self.run_chunk(root, [["link", "/"]], 60)
        self.assertEqual(vals, ["allow"])
        self.assertIn("lib/sampo/link.txt", clo["paths"], "the link the command read is in the closure, under its own name")

    def test_a_retargeted_link_is_still_in_the_closure_under_its_own_name(self):
        import tempfile
        root = self.fixture(self.PROBE)
        link = os.path.join(root, "lib/sampo/link.txt")
        for text in ("allow\n", "deny\n"):
            outside = tempfile.mkdtemp()
            target = os.path.join(outside, "rules.txt")
            with open(target, "w") as f:
                f.write(text)
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(target, link)
            vals, clo = self.run_chunk(root, [["link", "/"]], 60)
            self.assertEqual(vals, [text.strip()])
            self.assertIn("lib/sampo/link.txt", clo["paths"])

    def test_a_new_module_that_shadows_the_stdlib_is_outside_what_the_closure_holds_for(self):
        # the shipped runner, no stub: the import looked for lib/colorsys.py by listing lib, so a file added there is a change
        from sampo import selfgate as g
        root = self.fixture(self.PROBE)
        vals, clo = self.run_chunk(root, [["shadow", "/"]], 60)
        self.assertEqual(vals, ["allow"])
        self.assertIn("lib", clo["listed"])
        held = g._closure_after(root, None, dict(clo, paths=set(clo["paths"]), listed=set(clo["listed"])))
        self.assertTrue(g._holds(root, held), "nothing changed yet")
        self.apply(root, {"lib/colorsys.py": "SAYS = 'deny'\n"})
        self.assertFalse(g._holds(root, held), "the listing of lib moved: no verdict is taken over")
        vals, _ = self.run_chunk(root, [["shadow", "/"]], 60)
        self.assertEqual(vals, ["deny"], "and rightly: the new file changes the verdict")


if __name__ == "__main__":
    unittest.main()
