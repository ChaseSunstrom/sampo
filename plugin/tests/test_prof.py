"""T-13806: the built-in sampling profiler: off costs nothing, on writes folded stacks per process, report ranks and draws."""
import collections
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import prof

LIB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "lib"))


class _Home(unittest.TestCase):
    """A temporary HOME for the profiler's folders, and a child process to profile (no tests of its own)."""

    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.addCleanup(lambda: subprocess.run(["rm", "-r", self.home], check=False))

    def env(self):
        return dict(os.environ, HOME=self.home, XDG_CACHE_HOME="")

    def run_child(self, body):
        code = f"import sys; sys.path.insert(0, {LIB!r}); sys.argv = ['sampo', 'task', 'finish', 'T-1']\n" + body
        return subprocess.run([sys.executable, "-c", code], env=self.env(), capture_output=True, text=True, timeout=60)

    def folded(self):
        runs = os.path.join(self.home, ".cache", "sampo", "profile", "runs")
        if not os.path.isdir(runs):
            return []
        return [os.path.join(runs, h, n) for h in os.listdir(runs) for n in os.listdir(os.path.join(runs, h))
                if n.endswith(".folded")]


class Profile(_Home):
    def test_private_cache_scopes_both_the_switch_and_samples(self):
        cache = os.path.join(self.home, "isolated")
        root = os.path.join(cache, "sampo", "profile")
        os.makedirs(root)
        with open(os.path.join(root, "until"), "w") as f:
            f.write(str(time.time() + 60))
        with mock.patch.object(self, "env", return_value=dict(self.env(), XDG_CACHE_HOME=cache)):
            r = self.run_child("from sampo import py\nimport time\ntime.sleep(0.1)\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.home, ".cache")))
        self.assertTrue(any(n.endswith(".folded") for _, _, files in os.walk(root) for n in files))

    def test_off_a_process_writes_nothing(self):
        r = self.run_child("from sampo import py\nimport time\ntime.sleep(0.05)\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.folded(), [])

    def test_on_a_process_writes_its_stacks_under_its_entry(self):
        until = os.path.join(self.home, ".cache", "sampo", "profile", "until")
        os.makedirs(os.path.dirname(until))
        with open(until, "w") as f:
            f.write(f"{time.time() + 600:.0f}\n")
        r = self.run_child("from sampo import py\nimport time\ndef busy_wait_here():\n    end = time.time() + 0.3\n"
                           "    while time.time() < end: pass\nbusy_wait_here()\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        files = self.folded()
        self.assertEqual(len(files), 1, files)
        meta, stacks = prof._read(files[0])
        self.assertEqual(meta["entry"], "sampo task finish")
        self.assertTrue(any("busy_wait_here" in s for s in stacks), list(stacks)[:3])

    def test_a_past_window_is_off(self):
        with mock.patch.object(prof, "UNTIL", os.path.join(self.home, "until")):
            with open(prof.UNTIL, "w") as f:
                f.write(f"{time.time() - 5:.0f}\n")
            self.assertEqual(prof.expiry(), 0.0)

    def test_entry_names(self):
        self.assertEqual(prof.entry(["/x/hooks/hook", "PostToolUse"]), "hook PostToolUse")
        self.assertEqual(prof.entry(["/x/bin/sampo", "lane", "land", "--merged"]), "sampo lane land")
        self.assertEqual(prof.entry(["/x/bin/fm", "task", "finish", "T-12", "--audit", "x"]), "sampo task finish")
        self.assertEqual(prof.entry(["plugin/tests/run.py", "test_core"]), "test run")

    def test_report_ranks_entries_and_draws_a_flame_graph_per_entry(self):
        runs = os.path.join(self.home, "runs", "20261213-23")
        os.makedirs(runs)
        with open(os.path.join(runs, "a.1.folded"), "w") as f:
            f.write("# entry=hook PostToolUse\tpid=1\twall=1.5\n"
                    "hook:<module>;hooks.py:_post_tool_use;secfind.py:sweep 30\nhook:<module>;hooks.py:x 10\n")
        with open(os.path.join(runs, "b.2.folded"), "w") as f:
            f.write("# entry=sampo task finish\tpid=2\twall=0.5\nsampo:<module>;cli.py:task_finish 5\n")
        out = os.path.join(self.home, "report")
        with mock.patch.object(prof, "RUNS", os.path.join(self.home, "runs")):
            text = prof.report(0, out)
        self.assertLess(text.index("hook PostToolUse"), text.index("sampo task finish"))
        self.assertIn("secfind.py:sweep", text)
        self.assertTrue(os.path.exists(os.path.join(out, "all.svg")))
        with open(os.path.join(out, "hook-PostToolUse.svg")) as f:
            svg = f.read()
        self.assertIn("<svg", svg)
        self.assertIn("secfind.py:sweep (30 samples, 75.0%)", svg)

    def test_each_recorded_period_weights_the_report_graph_and_task_breakdown(self):
        runs = os.path.join(self.home, "runs")
        hour = os.path.join(runs, "20261222-00")
        os.makedirs(hour)
        for mode, period, frame in (("always", "0.02", "core.py:lock"), ("window", "0.005", "foo.py:work")):
            with open(os.path.join(hour, f"hook.T-7.{mode}.folded"), "w") as f:
                f.write(f"# entry=hook PostToolUse\ttask=T-7\tmode={mode}\tinterval={period}\twall=3\n{frame} 100\n")
        out = os.path.join(self.home, "report")
        with mock.patch.object(prof, "RUNS", runs), mock.patch.dict(os.environ, FOREMAN_PROFILE_INTERVAL="0.1"):
            raw = prof.collect()["hook PostToolUse"]
            self.assertEqual((raw["samples"], raw["stacks"]["core.py:lock"]), (200, 100))
            text = prof.report(0, out)
            self.assertRegex(text, r"80\.0% +2\.000 s +core.py:lock")
            self.assertRegex(text, r"20\.0% +0\.500 s +foo.py:work")
            self.assertIn("waits: lock 80%, python 20%", prof.stage_lines("T-7")[0])
        for graph in ("all.svg", "hook-PostToolUse.svg"):
            with open(os.path.join(out, graph)) as f:
                self.assertIn("core.py:lock (2.000 s sampled, 80.0%)", f.read())

    def test_a_missing_or_invalid_interval_uses_the_recording_modes_default(self):
        for value in (None, "", "-1", "0", "nan", "inf", "bad"):
            with self.subTest(value=value):
                self.assertEqual(prof._period_us(dict(interval=value, mode="always")), 20000)
                self.assertEqual(prof._period_us(dict(interval=value)), 5000)
        self.assertEqual(prof._period_us(dict(interval="0.0075", mode="always")), 7500)

    def test_hot_counts_a_recursive_function_once_per_stack(self):
        got = prof.hot(collections.Counter({"a;b;a": 4}))
        self.assertIn(("a", 4, 4), got)


def _write_run(folder, name, entry, task, wall, stacks):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), "w") as f:
        f.write(f"# entry={entry}\tpid=1\twall={wall}" + (f"\ttask={task}" if task else "") + "\n")
        f.write("".join(f"{s} {n}\n" for s, n in stacks.items()))


class Stage(_Home):
    """T-13815: samples carry the task and the stage (the entry point), so a task's wall time splits per stage, each
    with its top functions and what it waited on."""

    def test_a_process_names_its_task_in_its_header_and_its_file(self):
        until = os.path.join(self.home, ".cache", "sampo", "profile", "until")
        os.makedirs(os.path.dirname(until))
        with open(until, "w") as f:
            f.write(f"{time.time() + 600:.0f}\n")
        r = self.run_child("from sampo import py\nimport time\ntime.sleep(0.1)\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        files = self.folded()
        self.assertEqual(len(files), 1, files)
        self.assertIn(".T-1.", os.path.basename(files[0]))
        meta, _ = prof._read(files[0])
        self.assertEqual((meta["task"], meta["mode"]), ("T-1", "window"))

    def test_task_of_reads_the_words_then_the_lane_folder(self):
        self.assertEqual(prof.task_of(["sampo", "lane", "pilot", "T-12076", "--json"], cwd="/x"), "T-12076")
        self.assertEqual(prof.task_of(["sampo", "check"], cwd="/h/foreman.lanes/T-99/plugin"), "T-99")
        self.assertEqual(prof.task_of(["sampo", "check"], cwd="/h/T-99x"), "")
        self.assertEqual(prof.task_of(["sampo", "note", "XT-5"], cwd="/h"), "")

    def test_a_task_splits_by_stage_with_its_top_functions_and_waits(self):
        d = os.path.join(self.home, "runs", "20261214-01")
        _write_run(d, "sampo-task-finish.T-5.1.1.folded", "sampo task finish", "T-5", 2.0,
                   {"sampo:<module>;cli.py:task_finish;core.py:_git;selectors.py:_PollLikeSelector.select": 30,
                    "sampo:<module>;cli.py:task_finish;core.py:lock": 10})
        _write_run(d, "sampo-lane-land.T-5.2.1.folded", "sampo lane land", "T-5", 5.0,
                   {"sampo:<module>;train.py:land_merged;train.py:_close": 20})
        _write_run(d, "sampo-lane-land.T-6.3.1.folded", "sampo lane land", "T-6", 99.0, {"sampo:<module>;x.py:y": 9})
        got = prof.stage_lines("T-5", folder=os.path.join(self.home, "runs"))
        self.assertEqual(len(got), 2, got)
        self.assertTrue(got[0].startswith("sampo lane land: 1 process(es), 5.0 s"), got)
        self.assertIn("core.py:_git 75%", got[1])
        self.assertIn("waits: child process 75%, lock 25%", got[1])
        self.assertEqual(prof.stage_lines("T-7", folder=os.path.join(self.home, "runs")), [])

    def test_wait_kinds(self):
        self.assertEqual(prof.wait_kind("selectors.py:_PollLikeSelector.select"), "child process")
        self.assertEqual(prof.wait_kind("core.py:lock"), "lock")
        self.assertEqual(prof.wait_kind("threading.py:Event.wait"), "thread wait")
        self.assertEqual(prof.wait_kind("lanes.py:awaiting_merge"), "python")

    def test_the_always_mode_samples_without_a_window_and_off_ends_it(self):
        root = os.path.join(self.home, ".cache", "sampo", "profile")
        os.makedirs(root)
        with open(os.path.join(root, "always"), "w") as f:
            f.write("1\n")  # 1 in 1: this process samples
        r = self.run_child("from sampo import py\nimport time\ntime.sleep(0.1)\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        files = self.folded()
        self.assertEqual(len(files), 1, files)
        self.assertEqual(prof._read(files[0])[0]["mode"], "always")
        with mock.patch.object(prof, "ALWAYS", os.path.join(root, "always")), \
                mock.patch.object(prof, "UNTIL", os.path.join(root, "until")):
            prof.cmd(mock.Mock(action="off"))
            self.assertEqual(prof.always_rate(), 0)

    def test_prune_removes_the_hours_past_the_keep(self):
        runs = os.path.join(self.home, "runs")
        old, new = time.strftime("%Y%m%d-%H", time.localtime(time.time() - 72 * 3600)), time.strftime("%Y%m%d-%H")
        for h in (old, new):
            _write_run(os.path.join(runs, h), "a.1.1.folded", "x", "", 1.0, {"a": 1})
        with mock.patch.object(prof, "RUNS", runs):
            self.assertEqual(prof.prune(keep_hours=48), 1)
        self.assertEqual(sorted(os.listdir(runs)), [new])


class Slow(_Home):
    """T-13815: sampo slow ID names where a slow task's processes spent their time: each stage's top functions and waits."""

    def test_slow_adds_the_sampled_stages_to_its_answer(self):
        from sampo import cli, slow
        runs = os.path.join(self.home, "runs")
        _write_run(os.path.join(runs, "20261214-01"), "sampo-lane-pilot.T-8.1.1.folded", "sampo lane pilot", "T-8", 120.0,
                   {"sampo:<module>;lanepilot.py:review;selectors.py:_PollLikeSelector.select": 40})
        row = {k: None for k in slow.KEYS}
        row.update(id="T-8", title="x", status="active", stage="review", since="2026-12-14T00:00:00Z", age_s=60)
        args = mock.Mock(id="T-8", days=None, json=False)
        with mock.patch.object(prof, "RUNS", runs), mock.patch.object(cli, "resolve", return_value=None), \
                mock.patch.object(slow, "read", return_value=({}, {})), \
                mock.patch.object(slow, "report", return_value=[row]), \
                mock.patch.object(slow, "lines", return_value=["T-8 review"]), \
                mock.patch.object(cli, "out", side_effect=lambda a, data, text: print(text)), \
                mock.patch("sys.stdout", new_callable=__import__("io").StringIO) as out:
            self.assertEqual(slow.cmd_slow(args), 0)
        said = out.getvalue()
        self.assertIn("Where its processes spent the time", said)
        self.assertIn("sampo lane pilot: 1 process(es), 120.0 s", said)
        self.assertIn("waits: child process 100%", said)


if __name__ == "__main__":
    unittest.main()
