"""T-5789: one fm ui --json build costs CPU in lanes._newest (every file of every lane is stat'd) and the pane rebuilds it
on each poll. A build stats what a lane's newest change needs, and concurrent callers share one build."""
import json
import os
import subprocess
import threading
import time
from unittest import mock

from helpers import ForemanTestCase

from sampo import bus
from sampo import core as c
from sampo import watch

LANES, FILES = 10, 250  # the fixture: 10 live builder lanes, each with 250 tracked files


class UiCost(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def seed_lanes(self):
        for n in range(LANES):
            tid = json.loads(self.fm("task", "new", f"Lane {n}", "--type", "FEATURE", "--tier", "M", "--ac", "ok :: true",
                                     "--step", "s", "--interpretation", "Reading 1: a. Reading 2: b.",
                                     "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; "
                                     "fails if: z Choice 1 (80%): a", "--json").stdout)["id"]
            path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
            os.makedirs(os.path.join(path, "src"), exist_ok=True)
            for i in range(FILES):
                with open(os.path.join(path, "src", f"m{i}.py"), "w") as f:
                    f.write(f"x = {i}\n")
            subprocess.run(["git", "-C", path, "add", "-A"], check=True)
            subprocess.run(["git", "-C", path, "commit", "-qm", f"lane {n}"], check=True)
            with open(os.path.join(path, "src", "m0.py"), "a") as f:  # the builder's edit: the one dirty file
                f.write("y = 1\n")
            b = c.find_brief(self.p, tid)
            b.meta["builder"] = c.now()
            b.meta["builder_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"  # alive
            c.save_brief(self.p, b)

    def build(self):
        """One view build in this process: its os.stat calls and its CPU (this process and its git children)."""
        real_stat = os.stat
        with mock.patch("os.stat", wraps=real_stat) as stat:
            t0 = os.times()
            watch.view(self.p)
            t1 = os.times()
        cpu = sum((t1.user - t0.user, t1.system - t0.system, t1.children_user - t0.children_user,
                   t1.children_system - t0.children_system))
        return stat.call_count, cpu

    def test_ui_cost_a_ten_lane_build_stats_at_most_2000_files_and_takes_under_0_8_s_cpu(self):
        self.seed_lanes()
        calls, cpu = self.build()  # the cold build: no stalled.json kept yet
        self.assertLessEqual(calls, 2000, f"os.stat calls in one build: {calls}")
        self.assertLess(cpu, 0.8, f"CPU seconds in one build: {cpu:.2f}")


class UiStampede(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_ui_stampede_two_concurrent_calls_build_once(self):
        real, builds = watch.view, []

        def slow(p):
            builds.append(1)
            time.sleep(0.5)  # the first build is still running when the second call comes
            return real(p)
        out = []
        with mock.patch.dict(os.environ, {"FOREMAN_UI_CACHE_S": "60"}), mock.patch.object(watch, "view", slow):
            threads = [threading.Thread(target=lambda: out.append(watch._cached_view(self.p))) for _ in range(2)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(30)
        self.assertEqual(len(out), 2)
        self.assertEqual(len(builds), 1, "a second caller serves the running build's view or waits on it")
        for text in out:
            self.assertEqual(json.loads(text)["project"], self.p.slug)
