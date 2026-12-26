"""T-5789: one fm ui --json build costs CPU in lanes._newest (every file of every lane is stat'd) and the pane rebuilds it
on each poll. A build stats what a lane's newest change needs, and concurrent callers share one build."""
import json
import os
import subprocess
import sys
import threading
import time
from unittest import mock

from helpers import ForemanTestCase, git_repo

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
                                     "--step", "work in notes.md", "--interpretation", "Reading 1: a. Reading 2: b.",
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
        """One view build in this process: its os.stat calls and its CPU (this process and its git children). Under
        run.py the child runs runcover (T-3593), which stats every git spawn's program and each file it audits; those
        stats are the recorder's, not the build's, so a call made from inside runcover.py is not counted (T-8233)."""
        real_stat, n = os.stat, [0]

        def counted(path, *a, **k):
            f = sys._getframe(1)
            while f is not None:
                if f.f_code.co_filename.endswith("runcover.py"):
                    return real_stat(path, *a, **k)
                f = f.f_back
            n[0] += 1
            return real_stat(path, *a, **k)

        with mock.patch("os.stat", side_effect=counted):
            t0 = os.times()
            watch.view(self.p)
            t1 = os.times()
        cpu = sum((t1.user - t0.user, t1.system - t0.system, t1.children_user - t0.children_user,
                   t1.children_system - t0.children_system))
        return n[0], cpu

    def test_ui_cost_a_ten_lane_build_stats_at_most_2000_files_and_takes_under_0_8_s_cpu(self):
        # T-14694: the modules a build imports are compiled before it is timed. A real build finds them compiled, and alone
        # this test failed at 0.83 s, part of it the compiler's. Another project's view: this one's files stay cold
        other = git_repo(self.tmp, "other")
        self.fm("init", cwd=other)
        watch.view(c.find_project(other))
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

        def slow(p, *args, **kwargs):
            builds.append(1)
            time.sleep(0.5)  # the first build is still running when the second call comes
            return real(p, *args, **kwargs)

        out, errors = [], []

        def read():
            try:
                out.append(watch._cached_view(self.p))
            except Exception as exc:
                errors.append(exc)

        with mock.patch.dict(os.environ, {"FOREMAN_UI_CACHE_S": "60"}), mock.patch.object(watch, "view", slow):
            threads = [threading.Thread(target=read) for _ in range(2)]
            for t in threads:
                t.start()
            for t in threads:
                t.join(30)
                self.assertFalse(t.is_alive(), "the concurrent UI read timed out")
        if errors:
            raise errors[0]
        self.assertEqual(len(out), 2)
        self.assertEqual(len(builds), 1, "a second caller serves the running build's view or waits on it")
        for text in out:
            self.assertEqual(json.loads(text)["project"], self.p.slug)


class WebFactoryAddress(ForemanTestCase):
    """T-12236 step 5: sampo watch --web prints the Factory address when a hub is configured."""

    def run_web(self, env):
        import argparse
        import io
        args = argparse.Namespace(web=True, url=False, port=None, once=False, interval=2.0)
        out = io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), mock.patch("sampo.live.cmd_live", return_value=0), \
                mock.patch("sys.stdout", out):
            watch.cmd_watch(args)
        return out.getvalue()

    def test_watch_web_prints_the_factory_address_when_a_hub_is_configured(self):
        text = self.run_web({"FOREMAN_HOME": self.tmp, "SAMPO_FACTORY_HUB_URL": "http://127.0.0.1:8080"})
        self.assertIn("Factory: http://127.0.0.1:8080", text.splitlines())

    def test_watch_web_does_not_start_the_retired_live_page(self):
        # the Factory is the one surface: the live page server (serve(), blocking until Ctrl-C) is not started here
        import argparse
        import io
        args = argparse.Namespace(web=True, url=False, port=None, once=False, interval=2.0)
        with mock.patch.dict(os.environ, {"FOREMAN_HOME": self.tmp, "SAMPO_FACTORY_HUB_URL": "http://127.0.0.1:8080"},
                             clear=True), mock.patch("sampo.live.cmd_live") as live_cmd, mock.patch("sys.stdout", io.StringIO()):
            watch.cmd_watch(args)
        live_cmd.assert_not_called()

    def test_watch_web_prints_the_address_that_factory_install_recorded(self):
        # no export in the shell: the address install wrote to the state folder is what watch shows (T-12236)
        from sampo.factory import serve as fserve
        with mock.patch.dict(os.environ, {"FOREMAN_HOME": self.tmp}, clear=True):
            os.makedirs(c.state_dir(), exist_ok=True)
            with open(os.path.join(c.state_dir(), fserve.HUB_URL_FILE), "w") as f:
                f.write("http://127.0.0.1:9191\n")
        text = self.run_web({"FOREMAN_HOME": self.tmp})
        self.assertIn("Factory: http://127.0.0.1:9191", text.splitlines())

    def test_watch_web_refuses_an_env_address_that_is_not_a_hub_url(self):
        # T-12236 review: the env value is printed to the terminal, so a control character or a space is not shown
        text = self.run_web({"FOREMAN_HOME": self.tmp, "SAMPO_FACTORY_HUB_URL": "http://127.0.0.1:8080\x1b[2J evil"})
        self.assertNotIn("\x1b", text)
        self.assertNotIn("Factory:", text)

    def test_watch_web_prints_no_factory_line_without_a_hub(self):
        text = self.run_web({"FOREMAN_HOME": self.tmp})
        self.assertNotIn("Factory:", text)


class StaleRefresh(ForemanTestCase):  # T-13928: a refresh past its bound is ended by the pid and start ticks its mark recorded
    def child(self):
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        return proc

    def test_a_stale_refresh_is_ended_by_its_recorded_pid_and_ticks(self):
        import signal
        from sampo import watch
        proc = self.child()
        mark = os.path.join(self.tmp, "ui-heavy.json.building")
        watch._record_refresh(mark, proc.pid)
        watch._end_stale_refresh(mark)
        self.assertEqual(proc.wait(timeout=10), -signal.SIGKILL)

    def test_a_reused_pid_is_never_signalled(self):
        from unittest import mock
        from sampo import killsafe, watch
        proc = self.child()
        mark = os.path.join(self.tmp, "ui-heavy.json.building")
        with open(mark, "w", encoding="utf-8") as f:
            f.write(f"{proc.pid} 1\n")  # another process's start ticks: the pid was reused
        with mock.patch.object(killsafe, "killpg_other") as killpg:
            watch._end_stale_refresh(mark)
        killpg.assert_not_called()
        self.assertIsNone(proc.poll())

    def test_a_mark_with_no_record_ends_nothing(self):
        from unittest import mock
        from sampo import killsafe, watch
        mark = os.path.join(self.tmp, "ui-heavy.json.building")
        open(mark, "w", encoding="utf-8").close()
        with mock.patch.object(killsafe, "killpg_other") as killpg:
            watch._end_stale_refresh(mark)
        killpg.assert_not_called()


class AllInToday(ForemanTestCase):  # T-14206: today's all-in figure is walked once per TTL, then read from the project's state
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_the_figure_is_cached_for_the_ttl_and_then_walked_again(self):
        from sampo import allin
        today = c.clock().strftime("%Y-%m-%d")
        with mock.patch.dict(os.environ, {"FOREMAN_UI_HEAVY_REFRESH": "1"}), \
                mock.patch.object(allin, "rollup", return_value={"per_day": [{"day": today, "usd": 1.25}]}) as roll:
            self.assertEqual(watch._all_in_today(self.p), 1.25)
            self.assertEqual(watch._all_in_today(self.p), 1.25)
            self.assertEqual(roll.call_count, 1, "a second refresh reads the cached figure, not the transcripts")
            later = time.time() + watch.ALL_IN_TTL_S + 1
            with mock.patch.object(watch.time, "time", return_value=later):
                self.assertEqual(watch._all_in_today(self.p), 1.25)
            self.assertEqual(roll.call_count, 2, "past the TTL the refresh walks it again")

    def test_a_normal_poll_never_walks_the_transcripts_and_reads_what_the_refresh_stored(self):  # T-14206
        from sampo import allin
        today = c.clock().strftime("%Y-%m-%d")
        with mock.patch.dict(os.environ), mock.patch.object(allin, "rollup", side_effect=AssertionError("a poll walked")) as roll:
            os.environ.pop("FOREMAN_UI_HEAVY_REFRESH", None)
            self.assertIsNone(watch._all_in_today(self.p), "nothing stored yet: the poll says so, it doesn't walk")
            roll.assert_not_called()
        with mock.patch.dict(os.environ, {"FOREMAN_UI_HEAVY_REFRESH": "1"}), \
                mock.patch.object(allin, "rollup", return_value={"per_day": [{"day": today, "usd": 2.5}]}):
            self.assertEqual(watch._all_in_today(self.p), 2.5)
        later = time.time() + watch.ALL_IN_TTL_S + 1
        with mock.patch.dict(os.environ), mock.patch.object(watch.time, "time", return_value=later), \
                mock.patch.object(allin, "rollup", side_effect=AssertionError("a poll walked")):
            os.environ.pop("FOREMAN_UI_HEAVY_REFRESH", None)
            self.assertEqual(watch._all_in_today(self.p), 2.5, "past the TTL a poll still reads the stored figure")

    def test_a_failing_walk_is_logged_and_stamped_so_the_next_refresh_does_not_repeat_it(self):  # T-14206
        from sampo import allin
        with mock.patch.dict(os.environ, {"FOREMAN_UI_HEAVY_REFRESH": "1"}), \
                mock.patch.object(allin, "rollup", side_effect=RuntimeError("boom")) as roll:
            self.assertIsNone(watch._all_in_today(self.p))
            self.assertIsNone(watch._all_in_today(self.p))
        self.assertEqual(roll.call_count, 1, "the stamp holds the failure for the TTL")
