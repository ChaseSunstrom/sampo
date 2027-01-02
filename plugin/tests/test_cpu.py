"""T-3592: this session's CPU, measured. The scope's cgroup cpu.stat is the exact total (short-lived processes
included); sampling /proc splits it by kind, the rest shown unsampled. The self-check reports how far a 10-minute
average is over the goal (10% of the machine by default) as information, and sampo cpu cap (optional, never set by
Sampo) puts a CPUQuota on the session's systemd scope. A fake cgroup folder, a fake /proc and a fake systemctl."""
import argparse
import contextlib
import io
import json
import os
import shutil
import sys
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import cpu
from sampo import selfcheck

T = cpu.TICK


def stat(pid, comm, ppid, secs, reaped=0, start=100):
    return f"{pid} ({comm}) S {ppid} 0 0 0 0 0 0 0 0 0 {round(secs * T)} 0 {round(reaped * T)} 0 20 0 1 0 {start} 0 0\n"


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.cg = os.path.join(self.tmp, "cg", "user.slice", "user-1000.slice", "user@1000.service", "kitty-1-0.scope")
        os.makedirs(self.cg)
        self.proc = os.path.join(self.tmp, "proc")
        self.usage(0)
        self.put(self.cg, "cpu.max", "max 100000\n")

    def put(self, d, name, text):
        with open(os.path.join(d, name), "w") as f:
            f.write(text)

    def usage(self, secs):
        self.put(self.cg, "cpu.stat", f"usage_usec {round(secs * 1e6)}\nuser_usec 0\nsystem_usec 0\n")

    def process(self, pid, comm, ppid, secs, argv, cwd="/home/alice/app", exe="/usr/bin/python3", reaped=0):
        d = os.path.join(self.proc, str(pid))
        os.makedirs(d, exist_ok=True)
        self.put(d, "stat", stat(pid, comm, ppid, secs, reaped))
        self.put(d, "cmdline", "\0".join(argv) + "\0")
        for name, target in (("cwd", cwd), ("exe", exe)):
            if not os.path.islink(os.path.join(d, name)):
                os.symlink(target, os.path.join(d, name))


class Meter(Base):
    def test_only_an_exclusively_sampled_state_skips_sync(self):
        for st in ({}, {"samples": {}}, {"goal": 10}, {"new-setting": False}):
            with self.subTest(st=st), mock.patch.object(cpu, "_state", return_value=("cpu.json", st.copy())), \
                    mock.patch.object(c, "write_atomic") as write:
                cpu.remember("scope", 1000, 5)
                self.assertIs(write.call_args.kwargs.get("durable", True), bool(st.keys() - {"samples"}))

    def test_the_cgroup_total_is_split_by_kind_and_the_rest_is_unsampled(self):
        lane = "/home/alice/foreman.lanes/T-0001"
        claude = (10, "claude", 1, ["claude"], "/home/alice/app", "/home/alice/.local/share/claude/versions/2.1.0")
        wrapper = (11, "bash", 10, ["/usr/bin/bash", "-c", "nice -n 10 python3 plugin/tests/run.py test_x"])
        git = (12, "git", 11, ["git", "status"], "/home/alice/app", "/usr/bin/git")
        builder = (13, "python3", 10, ["python3", "x.py"], lane)
        hook = (14, "python3", 10, ["python3", "/home/alice/foreman/plugin/hooks/hook", "Stop"])
        quick = (15, "git", 13, ["git", "commit"], lane, "/usr/bin/git")
        # (own CPU s, reaped children's CPU s) at each scan; None: not running
        cpu_s = {10: [(0, 0), (0.5, 0.3), (1.0, 0.6)],  # hooks and quick commands that lived between two scans
                 11: [(0, 0), (0, 0.2), (0, 0.4)],
                 12: [(3, 0), (4, 0), (5, 0)],
                 13: [(7, 0), (7.5, 0), (8, 1.3)],  # 15 reaped at 1.3 s: 0.1 s after the last scan saw it
                 14: [None, (0.2, 0), (0.4, 0)],  # started inside the window: all of it counts
                 15: [(1.0, 0), (1.2, 0), None]}
        clock = [0.0]

        def at(i):  # the fake /proc and cgroup at the i-th scan (one second apart)
            pids = []
            for spec in (claude, wrapper, git, builder, hook, quick):
                now = cpu_s[spec[0]][i]
                if now is not None:
                    self.process(spec[0], spec[1], spec[2], now[0], *spec[3:], reaped=now[1])
                    pids.append(str(spec[0]))
            self.put(self.cg, "cgroup.procs", "\n".join(pids) + "\n")
            self.usage(100 + i * 3.0)  # 3 cores in all: 0.15 of it from processes neither seen nor reaped here

        def sleep(s):
            clock[0] += s
            at(round(clock[0]))

        at(0)
        with mock.patch.object(cpu, "ncores", return_value=16):
            got = cpu.sample(self.cg, 2, proc=self.proc, every=1, sleep=sleep, clock=lambda: clock[0])
        self.assertAlmostEqual(got["cores"], 3.0)
        self.assertAlmostEqual(got["pct"], 3.0 / 16 * 100)
        kinds = {k: round(v, 3) for k, v in got["kinds"].items()}
        self.assertEqual(kinds, {"tests": 1.2, "builders' commands": 0.55, "Claude itself": 0.5,
                                 "short-lived under Claude": 0.3, "hooks": 0.2, "git": 0.1})
        self.assertEqual(list(kinds)[0], "tests", "most first")
        self.assertAlmostEqual(got["unsampled"], 0.15, places=3)
        self.assertEqual(cpu.top(got), ("tests", got["kinds"]["tests"]))

    def test_sampo_cpu_reads_the_scope_and_shows_its_cpu_max(self):
        self.fm("init")
        self.put(self.cg, "cpu.max", "200000 100000\n")
        self.put(self.cg, "cgroup.procs", f"{os.getpid()}\n")
        got = json.loads(self.fm("cpu", "--window", "0.1", "--json", env={"FOREMAN_CGROUP": self.cg}).stdout)
        self.assertEqual(got["scope"], self.cg)
        self.assertEqual(got["cpu_max"], "200000 100000")
        self.assertEqual(got["limit_cores"], 2.0)
        self.assertEqual(got["cores"], 0.0)
        self.assertEqual(got["goal_pct"], 10.0)
        self.assertIn("kinds", got)
        text = self.fm("cpu", "--window", "0.1", env={"FOREMAN_CGROUP": self.cg}).stdout
        self.assertIn("kitty-1-0.scope", text)
        self.assertIn("limit: 2 cores", text)
        missing = self.fm("cpu", "--window", "0", env={"FOREMAN_CGROUP": os.path.join(self.tmp, "none")}, check=False)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("cgroup", missing.stderr + missing.stdout)

    def test_sampo_cpu_shows_the_test_suites_cpu_by_day(self):  # T-3757
        self.fm("init")
        self.put(self.cg, "cgroup.procs", f"{os.getpid()}\n")
        pdir = c.find_project(self.repo, create=False).dir
        with open(os.path.join(pdir, "test-cpu.json"), "w") as f:
            json.dump({"classes": {}, "days": {"2026-11-05": 1500.4, "2026-11-06": 1650, "2026-11-07": 2900}}, f)
        text = self.fm("cpu", "--window", "0.1", env={"FOREMAN_CGROUP": self.cg}).stdout
        self.assertIn("test suite: about 2,900 CPU s a full run (11-05 1,500 · 11-06 1,650 · 11-07 2,900)", text)
        got = json.loads(self.fm("cpu", "--window", "0.1", "--json", env={"FOREMAN_CGROUP": self.cg}).stdout)
        self.assertEqual(got["tests_trend"][-1], {"day": "2026-11-07", "cpu_s": 2900.0})

    def test_the_self_check_reports_the_ten_minute_average_over_the_goal_only(self):
        self.fm("init")
        p = c.find_project(self.repo)
        top = {"cores": 2.0, "pct": 12.5, "kinds": {"tests": 1.6, "git": 0.1}, "unsampled": 0.3, "secs": 0.5}
        with mock.patch.dict(os.environ, {"FOREMAN_CGROUP": self.cg}), \
                mock.patch.object(cpu, "ncores", return_value=16), \
                mock.patch.object(cpu, "sample", return_value=top) as scan:
            self.usage(0)
            self.assertIsNone(cpu.goal_line(p, now=1000), "no history yet")
            self.usage(4 * 300)
            self.assertIsNone(cpu.goal_line(p, now=1300), "under 10 minutes of samples")
            self.usage(4 * 660)  # 4 cores since the first sample: 25% of 16
            line = cpu.goal_line(p, now=1660)
            self.assertIn("25%", line)
            self.assertIn("15 points over the 10% goal", line)
            self.assertIn("tests 1.6 cores", line)
            self.assertEqual(scan.call_count, 1)
            self.fm("cpu", "goal", "30")
            self.assertIsNone(cpu.goal_line(p, now=1700), "the project's goal is 30%")
            self.fm("cpu", "goal", "10")
            self.usage(4 * 660 + 0.5 * 700)  # half a core since the second sample, 11 min ago
            self.assertIsNone(cpu.goal_line(p, now=2360), "under the goal")
            self.assertEqual(scan.call_count, 1, "no process scan under the goal")
        self.assertIn(selfcheck.cpu_goal, selfcheck.CHECKS)
        refused = self.fm("cpu", "goal", "0", check=False)
        self.assertNotEqual(refused.returncode, 0)


class Cap(Base):
    """In-process: the cap reads only /proc/self/cgroup (own_scope, patched here), never FOREMAN_CGROUP."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.bin = os.path.join(self.tmp, "bin")
        os.makedirs(self.bin)
        self.log = os.path.join(self.tmp, "systemctl.log")
        path = os.path.join(self.bin, "systemctl")
        with open(path, "w") as f:
            f.write(f'#!/bin/sh\necho "$@" >> {self.log}\n')
        os.chmod(path, 0o755)
        self.env = {"FOREMAN_CGROUP": self.cg}
        for patch in (mock.patch.object(cpu, "_install_watch", return_value="unit"),  # the watcher is a unit of the real user manager
                      mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ["PATH"]}),
                      mock.patch.object(cpu, "own_scope", lambda: self.own)):
            patch.start()
            self.addCleanup(patch.stop)
        self.own = self.cg

    def cap(self, value):
        args = argparse.Namespace(action="cap", value=value, json=False, window=5.0)
        with contextlib.redirect_stdout(io.StringIO()):
            return cpu.cmd_cpu(args)

    def calls(self):
        try:
            with open(self.log) as f:
                return f.read().splitlines()
        except FileNotFoundError:
            return []

    def test_cap_sets_a_runtime_quota_on_the_session_scope_and_off_lifts_it(self):
        n = os.cpu_count()
        self.cap("25")
        self.assertEqual(self.calls(), [f"--user set-property --runtime kitty-1-0.scope CPUQuota={round(25 * n)}%"])
        got = json.loads(self.fm("cpu", "--window", "0", "--json", env=self.env).stdout)
        self.assertEqual(got["cap"]["pct"], 25)
        self.assertEqual(got["cap"]["unit"], "kitty-1-0.scope")
        self.cap("off")
        self.assertEqual(self.calls()[-1], "--user set-property --runtime kitty-1-0.scope CPUQuota=")
        self.assertIsNone(json.loads(self.fm("cpu", "--window", "0", "--json", env=self.env).stdout)["cap"])

    def test_cap_refuses_a_bad_percent_and_any_cgroup_but_a_session_scope(self):
        from sampo import cli
        for bad in ("0", "150", "x"):
            with self.subTest(bad=bad), self.assertRaises(cli.UsageError):
                self.cap(bad)
        manager = os.path.join(self.tmp, "cg", "user.slice", "user-1000.slice", "user@1000.service")
        for other in (os.path.join(self.tmp, "cg", "user.slice", "user-1000.slice", "session-3.scope"),  # not systemd user's
                      manager, os.path.join(manager, "app.slice"), None):  # every app under it; no cgroup v2
            self.own = other
            with self.subTest(other=other), self.assertRaises(c.PolicyError) as e:
                self.cap("25")
            self.assertIn("systemd user", str(e.exception))
        self.assertEqual(self.calls(), [], "nothing set")

    def test_cap_ignores_foreman_cgroup(self):
        self.own = None  # not a systemd session; FOREMAN_CGROUP names a scope that would pass
        with mock.patch.dict(os.environ, {"FOREMAN_CGROUP": self.cg}), self.assertRaises(c.PolicyError):
            self.cap("25")
        self.assertEqual(self.calls(), [])


class AppBase(Base):
    """A fake /proc, a fake cgroup tree and a fake systemctl; the watcher's unit goes to a scratch folder."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.root = os.path.join(self.tmp, "cg")
        self.rel = lambda d: d[len(self.root):]
        user = os.path.join(self.root, "user.slice", "user-1000.slice", "user@1000.service")
        self.game_cg = os.path.join(user, "app.slice", "steam-game.scope")
        self.other = os.path.join(user, "kitty-2-0.scope")
        self.slice = os.path.join(user, "app.slice")
        for d in (self.game_cg, self.other):
            os.makedirs(d)
        self.bin = os.path.join(self.tmp, "bin")
        os.makedirs(self.bin)
        self.log = os.path.join(self.tmp, "systemctl.log")
        for name in ("systemctl", "sampo"):
            path = os.path.join(self.bin, name)
            with open(path, "w") as f:
                f.write(f'#!/bin/sh\necho "{name} $@" >> {self.log}\n')
            os.chmod(path, 0o755)
        for patch in (mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ["PATH"],
                                                   "HOME": self.tmp}),
                      mock.patch.object(cpu, "own_scope", lambda: self.cg)):
            patch.start()
            self.addCleanup(patch.stop)
        self.put(self.cg, "cpu.idle", "0\n")
        self.entry(10, "claude", ["claude"], self.rel(self.cg))
        self.entry(11, "python3", ["python3", "-m", "sampo", "lane"], self.rel(self.cg))
        self.entry(12, "python3", ["python3", "/home/alice/foreman/plugin/hooks/hook", "Stop"], self.rel(self.other))

    def entry(self, pid, comm, argv, cg, exe=None):
        d = os.path.join(self.proc, str(pid))
        os.makedirs(d, exist_ok=True)
        self.put(d, "comm", comm + "\n")
        self.put(d, "cmdline", "\0".join(argv) + "\0")
        self.put(d, "cgroup", f"0::{cg}\n")
        if exe and not os.path.islink(os.path.join(d, "exe")):  # T-15522: the program the process runs (/proc/PID/exe)
            os.symlink(exe, os.path.join(d, "exe"))

    def game(self, running=True):
        if running:
            self.entry(50, "RocketLeague", ["/games/RocketLeague/RocketLeague.exe"], self.rel(self.game_cg))
        else:
            shutil.rmtree(os.path.join(self.proc, "50"), ignore_errors=True)

    def rule(self, name="Rocket League", pct="40"):
        with mock.patch.object(cpu, "_install_watch", return_value="unit"):
            return cpu.when(name, pct, lambda data, text: (data, text))

    def sets(self):
        try:
            with open(self.log) as f:
                return [ln for ln in f.read().splitlines() if "set-property" in ln]
        except FileNotFoundError:
            return []

    def lines(self):
        try:
            with open(self.log) as f:
                return f.read().splitlines()
        except FileNotFoundError:
            return []

    def scan(self):
        return cpu.app_scan(cpu._app_state()[2].get("rules") or [], self.proc, self.root)


class App(AppBase):
    """T-8475: sampo cpu when APP PCT caps the units holding Sampo while APP runs, and gives them back GRACE after it
    exits."""

    def _pin_rule(self, value):
        from sampo import cli
        args = cli.build_parser().parse_args(["cpu", "when", "Rocket League", "25", "--pin", value])
        with mock.patch.object(cpu, "_install_watch", return_value="unit"), mock.patch.object(cli, "out"):
            cpu.cmd_cpu(args)

    def _topology(self):
        root = os.path.join(self.tmp, "cpu")
        os.makedirs(root)
        self.put(root, "online", "0-7")
        for i in range(8):
            d = os.path.join(root, f"cpu{i}", "topology")
            os.makedirs(d)
            self.put(d, "thread_siblings_list", f"{i % 4},{i % 4 + 4}")
        for d, prior, effective in ((self.cg, "", "0-7"), (self.other, "0-2,4-6", "0-2,4-6")):
            self.put(d, "cpuset.cpus", prior)
            self.put(d, "cpuset.cpus.effective", effective)
        return root

    def standing(self, pct):
        with mock.patch.object(cpu, "_install_watch", return_value="unit") as watch, mock.patch.object(cpu, "ncores", return_value=8):
            return cpu.cap(pct), watch.called

    def test_a_standing_cap_holds_every_sampo_unit_and_its_own_command_lifts_it(self):  # T-7437
        builder = os.path.join(os.path.dirname(self.other), "sampo-run-t1.scope")
        os.makedirs(builder)
        self.entry(13, "claude", ["claude", "-p"], self.rel(builder))
        self.assertEqual(cpu.app_tick(0, self.proc, self.root, cores=8), {}, "off by default")
        self.assertTrue(self.standing(25)[1], "the watcher is installed")
        self.put(self.cg, "cpu.max", "200000 100000\n")  # as systemd leaves this session's scope after the cap
        for t in (1, 5):  # a unit that starts later is held at the next pass, with no app's grace before it
            got = cpu.app_tick(t, self.proc, self.root, cores=8)
        self.assertEqual({os.path.basename(d): q for d, q in got.items()},
                         {"kitty-1-0.scope": "67%", "kitty-2-0.scope": "67%", "sampo-run-t1.scope": "67%"}, "2 cores shared by three")
        self.assertNotIn("CPUWeight=idle", " ".join(self.sets()), "a standing cap changes no priority")
        self.assertEqual(self.rule("off", None)[0], {"override": "unlimited"})
        cpu.app_tick(9, self.proc, self.root, cores=8)
        self.assertEqual(len(cpu._app_state()[2]["applied"]), 3, "the app rules' switch does not lift it")
        self.standing(None)
        self.assertEqual(cpu._app_state()[2]["applied"], {})
        self.assertIn("kitty-1-0.scope CPUQuota= CPUWeight=", self.sets()[-3], "what the scope had before the cap, not the cap itself")
        self.assertEqual(cpu.app_tick(13, self.proc, self.root, cores=8), {})

    def test_a_game_goes_before_a_standing_cap_and_the_cap_comes_back_after_it(self):  # T-7437, T-10225's rule unchanged
        self.rule("Rocket League", "40")
        self.game()
        alone = cpu.app_tick(0, self.proc, self.root, cores=8)
        self.standing(75)
        self.assertEqual(cpu.app_tick(4, self.proc, self.root, cores=8), alone, "beside the game its own rule alone decides")
        self.game(running=False)
        self.assertEqual(cpu.app_tick(8, self.proc, self.root, cores=8), alone, "the grace after the game")
        after = cpu.app_tick(8 + cpu.APP_GRACE_S, self.proc, self.root, cores=8)
        self.assertEqual(sorted(after.values()), ["100%", "100%"])
        self.assertTrue(self.sets()[-1].endswith("CPUWeight="), self.sets()[-1])

    def test_pin_keeps_siblings_and_restores_inherited_and_restricted_masks(self):
        self.game()
        self._pin_rule("auto")
        self.rule("Rocket League", "20")  # a quota edit keeps the pin choice
        with mock.patch.object(cpu, "CPU_TOPOLOGY", self._topology()):
            cpu.app_tick(0, self.proc, self.root, cores=8)
            cpu.app_tick(4, self.proc, self.root, cores=8)
            self.assertEqual(len(self.sets()), 2)
            self.assertTrue(self.sets()[0].endswith("AllowedCPUs=2,3,6,7"), self.sets())
            self.assertTrue(self.sets()[1].endswith("AllowedCPUs=2,6"), self.sets())
            self.rule("off", None)
            self.assertTrue(self.sets()[2].endswith("AllowedCPUs="), self.sets())
            self.assertTrue(self.sets()[3].endswith("AllowedCPUs=0-2,4-6"), self.sets())

    def test_pin_switches_off_during_play_and_does_not_guess_missing_topology(self):
        self.game()
        self._pin_rule("auto")
        with mock.patch.object(cpu, "CPU_TOPOLOGY", self._topology()) as root:
            cpu.app_tick(0, self.proc, self.root, cores=8)
            self._pin_rule("off")
            cpu.app_tick(4, self.proc, self.root, cores=8)
            self.assertTrue(self.sets()[2].endswith("AllowedCPUs="), self.sets())
            self.assertTrue(self.sets()[3].endswith("AllowedCPUs=0-2,4-6"), self.sets())
            self.rule("off", None)
            self.assertNotIn("AllowedCPUs", self.sets()[-1])
            self.rule("on", None)
            self._pin_rule("auto")
            self.put(root, "online", "broken")
            cpu.app_tick(8, self.proc, self.root, cores=8)
            self.assertNotIn("AllowedCPUs", self.sets()[-1])
            self.assertEqual(cpu._app_state()[2]["now"]["unpinned"], 2)

    def test_rule_selects_only_the_sampo_model_unit_and_restarts_only_what_it_stopped(self):
        def configure(unit):
            from sampo import cli
            args = cli.build_parser().parse_args(["cpu", "when", "Rocket League", "25", "--pause-unit", unit])
            with mock.patch.object(cpu, "_install_watch", return_value="unit"), mock.patch.object(cli, "out"):
                cpu.cmd_cpu(args)

        self.game()
        with mock.patch.object(cpu, "_unit_cmd", return_value=True) as unit:
            configure("none")
            cpu.app_tick(1, self.proc, self.root)
            unit.assert_not_called()
            configure("sampo-jeff.service")
            for t in (5, 9):
                cpu.app_tick(t, self.proc, self.root)
            configure("none")
            cpu.app_tick(13, self.proc, self.root)
            self.assertEqual(unit.call_args_list, [mock.call(verb, "sampo-jeff.service")
                                                   for verb in ("is-active", "stop", "start")])
            with self.assertRaises(c.PolicyError):
                configure("unrelated.service")
            self.assertEqual(self.rule(None, None)[0]["rules"][0]["pause_units"], [])

    def test_invalid_saved_units_cannot_expand_service_control(self):
        with mock.patch.object(cpu, "_unit_cmd") as unit:
            cpu._start_held({"stopped": ["unrelated.service", "--all"]})
            unit.assert_not_called()

    def test_four_second_sightings_keep_grace_without_writing_settings(self):
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        with mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as write:
            for t in range(4, 65, 4):
                cpu.app_tick(t, self.proc, self.root, cores=10)
            self.game(running=False)
            self.assertTrue(cpu.app_tick(78, self.proc, self.root, cores=10))
            self.assertEqual(write.call_count, 0)
            self.assertFalse(cpu.app_tick(79, self.proc, self.root, cores=10))
            self.assertEqual(write.call_count, 1)
        self.assertEqual(len(self.sets()), 4)

    def test_unlimited_has_no_periodic_write_and_no_process_scan(self):
        self.rule("off", None)
        with mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as write, mock.patch.object(cpu, "app_scan") as scan:
            for t in range(0, 60, 4):
                self.assertFalse(cpu.app_tick(t, self.proc, self.root))
            scan.assert_not_called()
            self.assertEqual(write.call_count, 0)

    def test_a_restarted_watcher_keeps_the_restoration_record_for_one_grace_period(self):
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.game(running=False)
        with mock.patch.object(cpu, "_last_sighting", None):
            self.assertTrue(cpu.app_tick(100, self.proc, self.root, cores=10))
            self.assertTrue(cpu.app_tick(114, self.proc, self.root, cores=10))
            self.assertFalse(cpu.app_tick(115, self.proc, self.root, cores=10))
        self.assertEqual(len(self.sets()), 4)

    def test_rule_replaced_while_scanning_wins_before_any_cap(self):
        self.rule()
        self.game()
        scan = cpu.app_scan

        def edited(*a):
            old = scan(*a)
            self.rule("Rocket League", "15")
            return old

        with mock.patch.object(cpu, "app_scan", side_effect=edited):
            cpu.app_tick(1, self.proc, self.root, cores=10)
        self.assertEqual(cpu._app_state()[2]["rules"][0]["pct"], 15)
        self.assertEqual(self.sets(), [])
        cpu.app_tick(5, self.proc, self.root, cores=10)
        self.assertEqual(cpu._app_state()[2]["now"]["pct"], 15)

    def test_a_slow_cap_preserves_another_rule_and_a_cpu_sample(self):
        self.rule()
        self.game()
        set_props = cpu._set_props

        def edited(unit, quota, weight):
            self.rule("Other app", "20")
            cpu.remember("scope", 1000, 5)
            return set_props(unit, quota, weight)

        with mock.patch.object(cpu, "_set_props", side_effect=edited):
            cpu.app_tick(1, self.proc, self.root, cores=10)
        _, st, app = cpu._app_state()
        self.assertEqual([r["pct"] for r in app["rules"]], [40, 20])
        self.assertEqual(st["samples"]["scope"], [[1000, 5]])
        self.assertEqual(len(app["applied"]), 2)

    def test_an_unreadable_state_is_not_replaced_by_a_partial_update(self):
        self.rule()
        path = cpu._state_path()
        with open(path, "w") as stream:
            stream.write('{"app":')
        cpu.remember("scope", 1000, 5)
        with self.assertRaises(c.PolicyError):
            self.rule("Other app", "20")
        with open(path) as stream:
            self.assertEqual(stream.read(), '{"app":')

    def test_scan_finds_the_sampo_units_and_the_app_and_leaves_out_slices(self):
        self.assertIsNone(self.scan()[0])  # no rule yet
        self.rule()
        pct, units, names = self.scan()
        self.assertIsNone(pct)  # the app isn't running
        self.assertEqual(units, {self.cg: {"n": 2, "game": False}, self.other: {"n": 1, "game": False}})
        self.put(os.path.join(self.proc, "11"), "cgroup", f"0::{self.rel(self.slice)}\n")
        self.assertNotIn(self.slice, self.scan()[1])  # a slice would reach every app the user runs
        self.game()
        pct, units, names = self.scan()
        self.assertEqual((pct, names), (40.0, ["Rocket League"]))
        self.assertNotIn(self.game_cg, units)

    def _agent_unit(self, name, pid, comm, argv, exe="/usr/lib/codex/codex"):
        """A user scope holding one process (pid, comm, argv, exe), with the files a cap and a pin read."""
        d = os.path.join(os.path.dirname(self.cg), name)
        os.makedirs(d, exist_ok=True)
        self.put(d, "cpu.max", "max 100000\n")
        self.put(d, "cpu.idle", "0\n")
        self.entry(pid, comm, argv, self.rel(d), exe)
        return d

    def test_codex_unit_is_held_like_claude(self):  # T-15522: codex runs beside the game as claude does
        codex = self._agent_unit("codex-3-0.scope", 30, "codex", ["/usr/lib/codex/codex", "exec"])
        self.rule()
        self.assertEqual(self.scan()[1][codex], {"n": 1, "game": False})
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.assertIn(f"systemctl --user set-property --runtime {os.path.basename(codex)} CPUQuota=25% CPUWeight=idle",
                      self.sets())

    def test_claude_known_only_by_its_program_is_held(self):  # T-15522: a child claude is named by its version
        version = "/home/alice/.local/share/claude/versions/2.1.0"
        child = self._agent_unit("run-7-0.scope", 36, "2.1.0", ["2.1.0"], exe=version)
        self.rule()
        self.assertIn(child, self.scan()[1])

    def test_codex_updated_while_it_runs_stays_held(self):  # T-15522: Linux reads a replaced program "… (deleted)"
        codex = self._agent_unit("codex-5-0.scope", 35, "codex", ["codex"], exe="/usr/lib/codex/codex (deleted)")
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.assertTrue([ln for ln in self.sets() if os.path.basename(codex) in ln], self.sets())

    def test_codex_unit_is_pinned_to_the_same_cpus_as_claude(self):  # T-15522
        codex = self._agent_unit("codex-3-0.scope", 30, "codex", ["/usr/lib/codex/codex", "exec"])
        self.put(codex, "cpuset.cpus", "")
        self.put(codex, "cpuset.cpus.effective", "0-7")
        self.game()
        self._pin_rule("auto")
        with mock.patch.object(cpu, "CPU_TOPOLOGY", self._topology()):
            cpu.app_tick(0, self.proc, self.root, cores=8)

        def mask(unit):
            return [ln.split("AllowedCPUs=")[1] for ln in self.sets() if f"{os.path.basename(unit)} " in ln
                    and "AllowedCPUs=" in ln]
        self.assertTrue(mask(self.cg), self.sets())  # the claude unit is pinned
        self.assertEqual(mask(codex), mask(self.cg))

    def test_codex_outside_a_session_unit_is_not_capped(self):  # T-15522: a slice would reach every app
        self.entry(31, "codex", ["/usr/lib/codex/codex"], self.rel(self.slice), "/usr/lib/codex/codex")
        self.rule()
        self.game()
        self.assertNotIn(self.slice, self.scan()[1])
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.assertFalse([ln for ln in self.sets() if "app.slice" in ln], self.sets())

    def test_shell_unit_is_not_capped(self):  # T-15522: the user's own shell is no agent, its unit keeps its CPU
        shell = self._agent_unit("kitty-9-0.scope", 40, "bash", ["-bash"], exe="/usr/bin/bash")
        self.rule()
        self.game()
        self.assertNotIn(shell, self.scan()[1])
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.assertFalse([ln for ln in self.sets() if os.path.basename(shell) in ln], self.sets())

    def test_a_wrapper_named_codex_is_not_an_agent(self):  # T-15522: the program that runs decides, not the name
        wrapper = self._agent_unit("kitty-8-0.scope", 33, "codex", ["/home/alice/bin/codex"], exe="/usr/bin/bash")
        self.rule()
        self.game()
        self.assertNotIn(wrapper, self.scan()[1])
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.assertFalse([ln for ln in self.sets() if os.path.basename(wrapper) in ln], self.sets())

    def test_a_codex_name_without_a_readable_program_is_not_an_agent(self):  # T-15522: no program, no hold
        unknown = self._agent_unit("codex-4-0.scope", 34, "codex", ["codex"], exe=None)
        self.rule()
        self.game()
        self.assertNotIn(unknown, self.scan()[1])

    def test_a_process_whose_name_is_no_clean_text_is_scanned_like_any_other(self):  # T-16048: it raised, and ended a check of three hours
        self.rule()
        before = self.scan()
        self.entry(13, "x", ["x"], self.rel(self.other))
        for name, raw in (("comm", b"t\xc3\n"), ("cmdline", b"t\xff\xfe\0--\x80\0")):  # the kernel cuts a name in the middle of a letter
            with self.subTest(file=name):
                with open(os.path.join(self.proc, "13", name), "wb") as f:
                    f.write(raw)
                self.assertEqual(self.scan(), before)
        self.game()
        self.assertEqual(self.scan()[0], 40.0, "the app is still seen beside it")

    def test_a_full_gate_waits_before_the_first_watcher_record_without_setting_a_cap(self):
        from sampo import cli
        self.rule(pct="15")
        self.put(self.cg, "cpu.max", "max 100000\n")
        before = cpu._app_state()
        self.assertIsNone(cpu.app_quota(self.proc, self.root, cores=16))
        self.game()
        estimate = cpu.app_quota(self.proc, self.root, cores=16)
        self.assertEqual(estimate, 2.15)
        with mock.patch.object(cpu, "app_quota", return_value=estimate):
            with self.assertRaisesRegex(c.PolicyError, r"projected app CPU cap 2\.15.*Full suite held") as held:
                cli._admit_suite(None, ["python3 plugin/tests/run.py -j 1 --timeout 520 --deadline 1650"])
            self.assertTrue(held.exception.wait)
        self.assertEqual(cpu._app_state(), before)
        self.assertEqual(self.lines(), [])
        self.game(False)
        self.assertIsNone(cpu.app_quota(self.proc, self.root, cores=16))

    def test_pending_cap_excludes_the_app_scope_and_ignores_disabled_or_unrelated_limits(self):
        self.rule(pct="15")
        self.put(self.cg, "cpu.max", "25000 100000\n")
        self.entry(50, "RocketLeague", ["RocketLeague"], self.rel(self.cg))
        self.assertIsNone(cpu.app_quota(self.proc, self.root))
        self.game()
        app = cpu._app_state()[2]
        with mock.patch.object(cpu, "app_scan", side_effect=AssertionError("unexpected scan")):
            for settings in (dict(app, override="unlimited"), {"rules": [None, {}]}, {}):
                with mock.patch.object(cpu, "_app_state", return_value=(None, {}, settings)):
                    self.assertIsNone(cpu.app_quota(self.proc, self.root))
            app["applied"] = {self.cg: {"quota": "25%"}}
            with mock.patch.object(cpu, "_app_state", return_value=(None, {}, app)):
                self.assertIs(type(cpu.app_quota(self.proc, self.root)), float)
        self.assertEqual(self.lines(), [])

    def test_full_runner_options_share_the_big_unit_budget_but_selections_do_not(self):
        root = os.path.join(self.tmp, "checkout")
        tests = os.path.join(root, "plugin", "tests")
        os.makedirs(tests)
        for name in ("run.py", "_run_sampo.py"):
            self.put(tests, name, "")
        cmd = ["python3", "plugin/tests/run.py", "-j", "1", "--timeout", "520", "--deadline", "1650"]
        self.entry(13, "python3", cmd, self.rel(self.cg))
        os.symlink(root, os.path.join(self.proc, "13", "cwd"))
        for tail, expected in (([], 2.15), (["--whole"], 2.15), (["test_cpu"], 0.25), (["--estimate"], 0.25),
                               (["--shard", "1/2"], 0.25), (["-k", "suite"], 0.25)):
            with self.subTest(tail=tail):
                self.entry(13, "python3", cmd + tail, self.rel(self.cg))
                self.assertAlmostEqual(cpu.split(15, self.scan()[1], cores=16)[self.cg], expected)
        os.unlink(os.path.join(tests, "_run_sampo.py"))
        self.entry(13, "python3", cmd, self.rel(self.cg))
        self.assertEqual(self.scan()[1][self.cg]["n"], 2)

    def test_full_sampo_gate_gets_the_remaining_budget_during_a_game(self):
        self.rule(pct="15")
        self.game()
        root = os.path.join(self.tmp, "checkout")
        tests = os.path.join(root, "plugin", "tests")
        os.makedirs(tests)
        for name in ("run.py", "_run_sampo.py"):
            self.put(tests, name, "")
        rel = "plugin/tests/run.py"
        runner = ["python3", rel]
        self.entry(13, "python3", runner, self.rel(self.cg))
        os.symlink(root, os.path.join(self.proc, "13", "cwd"))
        pct, units, _ = self.scan()
        self.assertEqual(units[self.cg]["n"], 3)
        share = cpu.split(pct, units, cores=16)
        self.assertAlmostEqual(share[self.cg], 2.15)
        self.assertEqual(share[self.other], 0.25)
        self.assertAlmostEqual(sum(share.values()), 2.4)
        cpu.app_tick(1, self.proc, self.root, cores=16)
        self.assertEqual(cpu._app_state()[2]["applied"][self.cg]["quota"], "215%")
        # An absolute selection is Sampo too. It stays in the small pool.
        self.entry(13, "python3", ["python3", os.path.join(root, rel), "test_cpu"], self.rel(self.cg))
        pct, units, _ = self.scan()
        self.assertEqual(units[self.cg]["n"], 3)
        self.assertEqual(cpu.split(pct, units, cores=16)[self.cg], 0.25)
        self.entry(13, "python3", ["python3", "-c", rel], self.rel(self.cg))
        self.assertEqual(self.scan()[1][self.cg]["n"], 2)
        self.entry(13, "python3", runner, self.rel(self.cg))
        os.unlink(os.path.join(tests, "_run_sampo.py"))
        self.assertEqual(self.scan()[1][self.cg]["n"], 2)
        cpu.app_tick(5, self.proc, self.root, cores=16)
        self.assertEqual(cpu._app_state()[2]["applied"][self.cg]["quota"], "25%")
        self.game(running=False)
        cpu.app_tick(23, self.proc, self.root, cores=16)
        self.assertFalse(cpu._app_state()[2]["applied"])

    def test_split_gives_small_units_a_quarter_core_and_the_rest_to_the_big_ones(self):
        got = cpu.split(40, {"big": {"n": 9}, "small": {"n": 1}}, cores=10)  # 40% of 10 cores = 4 cores
        self.assertAlmostEqual(got["small"], 0.25)
        self.assertAlmostEqual(got["big"], 3.75)
        self.assertEqual(cpu.split(40, {}, cores=10), {})

    def test_caps_while_the_app_runs_and_gives_back_the_prior_state_after_the_grace(self):
        self.put(self.cg, "cpu.idle", "1\n")  # the user's own idle priority is what the lift puts back
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        kitty, other = os.path.basename(self.cg), os.path.basename(self.other)
        self.assertEqual(self.sets(), [f"systemctl --user set-property --runtime {kitty} CPUQuota=25% CPUWeight=idle",
                                       f"systemctl --user set-property --runtime {other} CPUQuota=25% CPUWeight=idle"])
        cpu.app_tick(10, self.proc, self.root, cores=10)  # still running: nothing new
        self.assertEqual(len(self.sets()), 2)
        self.game(running=False)
        cpu.app_tick(10, self.proc, self.root, cores=10)  # gone, inside the grace: still capped
        self.assertEqual(len(self.sets()), 2)
        cpu.app_tick(16, self.proc, self.root, cores=10)  # 6 s after the last sighting at 10 s: still inside the grace
        self.assertEqual(len(self.sets()), 2)
        cpu.app_tick(26, self.proc, self.root, cores=10)  # 16 s after the last sighting: past the 15 s grace, each unit back to its prior state
        self.assertEqual(self.sets()[2:], [f"systemctl --user set-property --runtime {kitty} CPUQuota= CPUWeight=idle",
                                           f"systemctl --user set-property --runtime {other} CPUQuota= CPUWeight="])
        self.assertEqual(cpu._app_state()[2].get("applied"), {})

    def test_sampo_run_by_python_and_its_companions_are_capped_and_the_gpu_holder_stopped_then_started(self):
        # T-13226: `python3 …/plugin/bin/sampo factory agent`, jeff-serve and kith-remote ran at max beside the game,
        # and jeff held 2.2 GB of GPU memory
        svc = os.path.join(os.path.dirname(self.slice), "app.slice", "sampo-factory-agent.service")
        jeff = os.path.join(os.path.dirname(self.slice), "app.slice", "sampo-jeff.service")
        for d in (svc, jeff):
            os.makedirs(d)
        self.entry(20, "python3", ["/usr/bin/python3", "/home/alice/foreman/plugin/bin/sampo", "factory", "agent"],
                   self.rel(svc))
        self.entry(21, "python", ["/home/alice/.venv/bin/python", "/home/alice/.venv/bin/jeff-serve"], self.rel(jeff))
        self.entry(22, "vim", ["vim", "/home/alice/foreman/notes.md"], self.rel(svc))  # not Sampo
        self.rule()
        units = self.scan()[1]
        self.assertEqual((units[svc]["n"], units[jeff]["n"]), (1, 1))
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.assertIn("systemctl --user stop sampo-jeff.service", self.lines())
        self.assertTrue(any("sampo-factory-agent.service CPUQuota=" in ln for ln in self.sets()))
        cpu.app_tick(5, self.proc, self.root, cores=10)
        self.assertEqual(self.lines().count("systemctl --user stop sampo-jeff.service"), 1, "stopped once a session")
        self.game(running=False)
        cpu.app_tick(30, self.proc, self.root, cores=10)  # past the grace
        self.assertIn("systemctl --user start sampo-jeff.service", self.lines())
        self.assertEqual(cpu._app_state()[2].get("stopped"), [])

    def test_a_blank_app_name_is_refused_not_saved(self):
        with self.assertRaises(c.PolicyError):
            self.rule("  ", "40")  # an empty match would be inside every process name: nothing would be capped
        self.assertEqual(cpu._app_state()[2].get("rules") or [], [])

    def test_with_no_rules_the_watcher_does_not_scan_or_write(self):
        with mock.patch.object(cpu, "app_scan", side_effect=AssertionError("scanned with no rules")):
            self.assertEqual(cpu.app_tick(0, self.proc, self.root, cores=10), {})
        self.assertFalse(os.path.exists(cpu._app_state()[0]))  # nothing written every tick either

    def test_when_off_during_a_tick_is_not_undone_by_that_tick(self):
        self.rule()
        self.game()
        real = cpu._set_props
        first = []

        def off_mid_tick(unit, quota, weight):  # the user's `sampo cpu when off` lands while the tick is setting caps
            if not first:
                first.append(unit)
                self.rule("off", None)
            return real(unit, quota, weight)
        with mock.patch.object(cpu, "_set_props", side_effect=off_mid_tick):
            cpu.app_tick(0, self.proc, self.root, cores=10)
        app = cpu._app_state()[2]
        self.assertEqual(app.get("override"), "unlimited")  # the tick did not put the rules back over it
        self.assertEqual(app.get("applied"), {})
        self.assertEqual(len(self.sets()), 4)  # two caps, then both lifted at once

    def test_the_watcher_unit_keeps_the_state_folder_it_was_installed_with(self):
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": os.path.join(self.tmp, "state")}):
            path = cpu._install_watch()
        with open(path) as f:
            self.assertIn(f'Environment="FOREMAN_STATE={os.path.join(self.tmp, "state")}"', f.read())

    def test_watch_executable_with_spaces_and_percent(self):
        exe = "/opt/Sampo 100%/sampo"
        with mock.patch.object(cpu.shutil, "which", lambda n: exe if n == "sampo" else os.path.join(self.bin, n)):
            path = cpu._install_watch()
        with open(path) as stream:
            unit = stream.read()
        self.assertIn('ExecStart="/opt/Sampo 100%%/sampo" cpu watch', unit)
        self.assertIn('Environment="PATH=/opt/Sampo 100%%:', unit)

    def test_the_watcher_unit_is_written_where_systemd_user_loads_it_from(self):
        xdg = os.path.join(self.tmp, "xdg")
        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": xdg}):
            path = cpu._install_watch()
        self.assertEqual(path, os.path.join(xdg, "systemd", "user", cpu.APP_UNIT))
        self.assertTrue(os.path.exists(path))

    def test_a_newline_in_the_state_folder_is_refused_and_a_quote_or_percent_is_escaped(self):
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": 'a"b\nExecStart=/bin/evil'}):
            with self.assertRaises(c.PolicyError):
                cpu._install_watch()
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": 'a"b%c'}):
            path = cpu._install_watch()
        with open(path) as f:
            self.assertIn('Environment="FOREMAN_STATE=a\\"b%%c"', f.read())

    def test_a_process_with_a_sampo_word_in_a_file_path_is_not_sampo(self):
        self.entry(13, "vim", ["vim", "/home/alice/foreman/notes.md"], self.rel(self.cg))
        self.rule()
        self.assertEqual(self.scan()[1][self.cg]["n"], 2)  # vim is not a Sampo process: the two sampo ones only

    def test_departed_scopes_do_not_retry_a_restore_every_four_seconds(self):
        self.rule()
        self.game()
        cpu.app_tick(1, self.proc, self.root, cores=16)
        self.put(os.path.dirname(self.other), "cgroup.controllers", "cpu memory\n")
        shutil.rmtree(os.path.join(self.proc, "12"))
        shutil.rmtree(self.other)
        with mock.patch.object(cpu, "_set_props", return_value=False) as refused:
            for t in (5, 9, 13):
                cpu.app_tick(t, self.proc, self.root, cores=16)
            self.assertNotIn(self.other, cpu._app_state()[2]["applied"])
            refused.assert_not_called()
            # A service can restart. A missing parent might simply be an unreadable mount.
            pending = {self.other + ".service": {}, os.path.join(self.other, "child.scope"): {}, self.cg: {}}
            self.assertEqual(cpu._lift_all(pending), pending)
            self.assertEqual(refused.call_count, len(pending))

    def test_a_lift_systemd_refuses_is_retried_on_the_next_tick(self):
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.game(running=False)
        real = cpu._set_props
        with mock.patch.object(cpu, "_set_props", side_effect=lambda unit, quota, weight:
                               False if quota == "" else real(unit, quota, weight)):
            cpu.app_tick(26, self.proc, self.root, cores=10)  # past the grace: systemd refuses the lift
        self.assertEqual(len(cpu._app_state()[2].get("applied")), 2)  # kept, not forgotten at 25% for good
        cpu.app_tick(27, self.proc, self.root, cores=10)  # systemd takes it now
        self.assertEqual(cpu._app_state()[2].get("applied"), {})

    def test_quota_refusal_never_claims_a_cap_and_stops_after_three_attempts(self):
        self.rule()
        self.game()
        with mock.patch.object(cpu, "_set_props", return_value=False) as change:
            for t, calls in ((0, 2), (1, 2), (4, 4), (8, 4), (12, 6), (64, 6)):
                self.assertFalse(cpu.app_tick(t, self.proc, self.root, cores=10))
                self.assertEqual(change.call_count, calls)
        self.assertFalse(cpu._app_state()[2]["applied"])
        data, text = self.rule(None, None)
        self.assertIn("failed", text)
        self.assertEqual(len(data["failed"]), 2)
        self.rule("off", None)
        self.rule("on", None)
        self.assertEqual(len(cpu.app_tick(65, self.proc, self.root, cores=10)), 2)
        self.assertFalse(self.rule(None, None)[0].get("failed"))

    def test_unlimited_lifts_at_once_and_stays_lifted_until_on(self):
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.assertEqual(len(self.sets()), 2)
        self.rule("off", None)  # sampo cpu when off: lifted now, not at the next tick
        self.assertEqual(len(self.sets()), 4)
        cpu.app_tick(1, self.proc, self.root, cores=10)  # the app still runs: unlimited holds
        self.assertEqual(len(self.sets()), 4)
        self.rule("on", None)  # sampo cpu when on
        cpu.app_tick(2, self.proc, self.root, cores=10)
        self.assertEqual(len(self.sets()), 6)

    def test_when_stores_the_rule_by_name_and_refuses_a_bad_percent(self):
        self.rule()
        self.rule("Rocket League", "55")  # the same name replaces the rule
        data, text = self.rule(None, None)
        self.assertEqual(data["rules"], [{"name": "Rocket League", "match": "RocketLeague", "pct": 55.0}])
        self.assertEqual(text, "Rocket League 55%")
        for bad in ("0", "150", "lots"):
            with self.assertRaises(c.PolicyError):
                self.rule("Rocket League", bad)

    def test_the_watcher_unit_runs_sampo_cpu_watch_and_is_started(self):
        def which(name):
            path = os.path.join(self.bin, name)
            return path if os.path.exists(path) else None
        with mock.patch.object(cpu.shutil, "which", which), mock.patch.dict(os.environ, XDG_CONFIG_HOME=""):
            cpu.when("Rocket League", "40", lambda data, text: (data, text))
        with open(os.path.join(self.tmp, ".config", "systemd", "user", cpu.APP_UNIT)) as f:
            self.assertIn(f'ExecStart="{os.path.join(self.bin, "sampo")}" cpu watch', f.read())
        self.assertIn("systemctl --user daemon-reload", self.lines())
        self.assertIn(f"systemctl --user enable --now {cpu.APP_UNIT}", self.lines())

    def test_the_watcher_gives_back_what_it_capped_when_it_stops(self):
        self.rule()
        self.game()
        with mock.patch("signal.signal"):
            cpu.watch(self.proc, self.root, ticks=1, sleep=lambda s: None, clock=lambda: 0)
        self.assertEqual(len(self.sets()), 4)  # two caps, then the stop's two lifts
        self.assertEqual(cpu._app_state()[2].get("applied"), {})

    def test_sigterm_mid_tick_restores_caps_and_services_before_exit(self):
        self.rule()
        self.game()
        real = cpu._set_props
        nap = mock.Mock()

        def apply(*args):
            ok = real(*args)
            if args[1]:
                install.call_args.args[1](None, None)  # stop after the external change, before the saved record
            return ok

        with mock.patch("signal.signal") as install, mock.patch.object(cpu, "_set_props", side_effect=apply), \
                mock.patch.object(cpu, "_unit_cmd", return_value=True) as units:
            try:
                cpu.watch(self.proc, self.root, ticks=3, sleep=nap, clock=lambda: 0)
            except SystemExit:
                pass
        nap.assert_not_called()
        self.assertEqual(len(self.sets()), 4)
        units.assert_any_call("start", "sampo-jeff.service")
        self.assertFalse(cpu._app_state()[2].get("applied"))


class Lifted(AppBase):
    """T-8495: sampo cpu lifted exits 0 when nothing caps the session's CPU and 1 naming each cap in force with the command
    that lifts it. Idle priority is a note: it is a priority, not a cap."""

    def run_lifted(self, as_json=False):
        real = cpu.lifted
        buf = io.StringIO()
        args = argparse.Namespace(action="lifted", value=None, json=as_json, window=5.0)
        with mock.patch.object(cpu, "lifted", lambda: real(self.proc, self.root)), contextlib.redirect_stdout(buf):
            return cpu.cmd_cpu(args), buf.getvalue()

    def test_no_caps_exits_0(self):
        code, text = self.run_lifted()
        self.assertEqual(code, 0, text)
        self.assertIn("no CPU cap", text)

    def test_idle_priority_alone_is_a_note_not_a_failure(self):
        self.put(self.cg, "cpu.idle", "1\n")
        code, text = self.run_lifted()
        self.assertEqual(code, 0, text)
        self.assertIn("idle", text)

    def test_a_cpu_max_on_the_session_scope_exits_1_and_names_the_lift(self):
        self.put(self.cg, "cpu.max", "400000 100000\n")
        code, text = self.run_lifted()
        self.assertEqual(code, 1)
        self.assertIn("kitty-1-0.scope", text)
        self.assertIn("4 cores", text)
        self.assertIn("sampo cpu cap off", text)

    def test_a_cpu_max_on_another_sampo_unit_names_its_own_lift(self):
        self.put(self.other, "cpu.max", "25000 100000\n")
        code, text = self.run_lifted()
        self.assertEqual(code, 1)
        self.assertIn("kitty-2-0.scope", text)
        self.assertIn("systemctl --user set-property --runtime kitty-2-0.scope CPUQuota=", text)

    def test_a_cpu_max_on_a_unit_that_holds_no_sampo_is_not_ours(self):
        self.put(self.game_cg, "cpu.max", "25000 100000\n")
        self.assertEqual(self.run_lifted()[0], 0)

    def test_an_applied_app_cap_exits_1_and_names_when_off(self):
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)  # the fake systemctl caps nothing in the tree: the record is the cap
        code, text = self.run_lifted()
        self.assertEqual(code, 1)
        self.assertIn("Rocket League", text)
        self.assertIn("sampo cpu when off", text)

    def test_when_off_clears_it(self):
        self.rule()
        self.game()
        cpu.app_tick(0, self.proc, self.root, cores=10)
        self.rule("off", None)
        self.assertEqual(self.run_lifted()[0], 0)

    def test_a_rule_that_is_not_applied_is_a_note(self):
        self.rule()
        code, text = self.run_lifted()
        self.assertEqual(code, 0, text)
        self.assertIn("Rocket League", text)

    def test_a_recorded_cap_whose_scope_still_exists_exits_1(self):
        path, st = cpu._state()
        st["cap"] = {"pct": 25, "unit": "kitty-1-0.scope", "scope": self.cg, "quota": "400%", "at": "t"}
        c.write_atomic(path, json.dumps(st))
        code, text = self.run_lifted()
        self.assertEqual(code, 1)
        self.assertIn("sampo cpu cap off", text)

    def test_a_recorded_cap_whose_scope_is_gone_is_ignored(self):
        path, st = cpu._state()
        st["cap"] = {"pct": 25, "unit": "gone.scope", "scope": os.path.join(self.tmp, "cg", "gone.scope"), "quota": "400%",
                     "at": "t"}
        c.write_atomic(path, json.dumps(st))
        code, text = self.run_lifted()
        self.assertEqual(code, 0, text)

    def test_json_lists_the_caps(self):
        self.put(self.cg, "cpu.max", "400000 100000\n")
        code, text = self.run_lifted(as_json=True)
        self.assertEqual(code, 1)
        got = json.loads(text)
        self.assertFalse(got["lifted"])
        self.assertEqual(got["caps"][0]["lift"], "sampo cpu cap off")

    def test_the_verb_is_listed(self):
        self.assertIn("lifted", self.fm("cpu", "--help").stdout)


class MergePriority(ForemanTestCase):
    """T-12423: a merge's own stages run in a user scope at MERGE_CPU_WEIGHT when this host has one; argv as it is
    otherwise (the switch off, no systemd-run, or a probe that fails)."""

    def setUp(self):
        super().setUp()
        c._PRIO_CACHE.clear()
        self.addCleanup(c._PRIO_CACHE.clear)
        env = mock.patch.dict(os.environ, {}, clear=False)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(c.MERGE_PRIO_ENV, None)

    def test_the_switch_off_keeps_argv(self):
        os.environ[c.MERGE_PRIO_ENV] = "off"
        self.assertEqual(c.prio_argv(["a", "b"]), ["a", "b"])

    def test_no_systemd_run_keeps_argv(self):
        with mock.patch.object(c.shutil, "which", return_value=None):
            self.assertEqual(c.prio_argv(["a", "b"]), ["a", "b"])

    def test_a_working_user_scope_wraps_argv_at_the_merge_weight(self):
        ok = mock.Mock(returncode=0)
        with mock.patch.object(c.shutil, "which", return_value="/usr/bin/systemd-run"), \
                mock.patch.object(c.subprocess, "run", return_value=ok):
            got = c.prio_argv(["a", "b"])
        self.assertEqual(got[0], "/usr/bin/systemd-run")
        self.assertIn(f"CPUWeight={c.MERGE_CPU_WEIGHT}", got)
        self.assertEqual(got[-2:], ["a", "b"])
        self.assertGreater(c.MERGE_CPU_WEIGHT, 100, "systemd's default weight is 100")

    def test_a_failing_probe_fails_closed_to_argv(self):
        with mock.patch.object(c.shutil, "which", return_value="/usr/bin/systemd-run"), \
                mock.patch.object(c.subprocess, "run", return_value=mock.Mock(returncode=1)):
            self.assertEqual(c.prio_argv(["a", "b"]), ["a", "b"])

    def test_a_detached_job_gets_a_weightless_scope_and_fails_closed(self):  # T-7766: land, pilot, run, check
        c._DETACH_CACHE.clear()
        self.addCleanup(c._DETACH_CACHE.clear)
        with mock.patch.object(c.shutil, "which", return_value="/usr/bin/systemd-run"), \
                mock.patch.object(c.subprocess, "run", return_value=mock.Mock(returncode=0)) as run:
            self.assertEqual(c.detached_argv(["a", "b"]), ["/usr/bin/systemd-run", "--user", "--scope", "--quiet",
                                                           "--expand-environment=no", "a", "b"])
            self.assertFalse(any("CPUWeight" in x for x in run.call_args[0][0]))  # no weight: merges keep prio_argv's
            self.assertEqual(c.detached_argv(["c"])[-1], "c")
            self.assertEqual(run.call_count, 1)  # the probe runs once per process
        c._DETACH_CACHE.clear()
        with mock.patch.object(c.shutil, "which", return_value=None):
            self.assertEqual(c.detached_argv(["a", "b"]), ["a", "b"])
        c._DETACH_CACHE.clear()
        with mock.patch.object(c.shutil, "which", return_value="/usr/bin/systemd-run"), \
                mock.patch.object(c.subprocess, "run", return_value=mock.Mock(returncode=1)):
            self.assertEqual(c.detached_argv(["a", "b"]), ["a", "b"])

    WORDS = ["$$", "${HOME}", "$HOME", "a ${NOPE}b $$", "a $HOME b", "%n"]

    def _systemd_run(self, name, takes, rewrites):
        """A stand-in systemd-run: `takes` the option --expand-environment=no or refuses it, and `rewrites` a scope's words
        as systemd 262 does when the option is not there."""
        path = os.path.join(self.tmp, name)
        with open(path, "w") as f:
            f.write(f"#!{sys.executable} -I\n"
                    "import os, re, sys\n"
                    "words, keep = sys.argv[1:], '--expand-environment=no' in sys.argv\n"
                    f"if keep and not {takes}:\n    sys.exit(1)\n"
                    "while words[0].startswith('-'):\n    del words[:2 if words[0] == '-p' else 1]\n"
                    f"if {rewrites} and not keep:\n"
                    "    env = lambda m: '$' if m[0] == '$$' else os.environ.get(m[1], '')\n"
                    "    words = [os.environ.get(w[1:], '') if re.fullmatch(r'\\$[A-Za-z_]\\w*', w) else\n"
                    "             re.sub(r'\\$\\$|\\$\\{(\\w+)\\}', env, w) for w in words]\n"
                    "os.execvp(words[0], words)\n")
        os.chmod(path, 0o755)
        return path

    def _each_wrap(self, path):
        c._DETACH_CACHE.clear()
        c._PRIO_CACHE.clear()
        self.addCleanup(c._DETACH_CACHE.clear)
        with mock.patch.dict(os.environ, SAMPO_WORKER_SCOPE="on"), mock.patch.object(c.shutil, "which", return_value=path):
            for wrap in (c.detached_argv, c.worker_scope_argv, c.prio_argv):
                yield wrap.__name__, wrap

    def _same_words(self, wrap):
        r = c.subprocess.run(wrap(["printf", "%s\\n", *self.WORDS]), capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.splitlines(), self.WORDS)
        # the sentinel's own line (cli._sentinel): the pid the shell writes is the one its starter holds
        proc = c.subprocess.Popen(wrap(["sh", "-c", 'echo $$; echo "$1"', "me", "$$"]), stdout=c.subprocess.PIPE, text=True)
        self.assertEqual(proc.communicate(timeout=60)[0].split(), [str(proc.pid), "$$"])

    def test_a_scope_leaves_the_words_of_its_command_as_they_are(self):  # systemd 262 made $$ a $ and ${HOME} the home
        new, old = self._systemd_run("new", True, True), self._systemd_run("old", False, False)
        for path in (new, old, shutil.which("systemd-run")):  # the last: this host's own, where it has one
            for name, wrap in self._each_wrap(path):
                with self.subTest(systemd_run=path, wrap=name):
                    self._same_words(wrap)
                    if path in (new, old):
                        self.assertEqual(wrap(["x"])[0], path, "it is a scope still")

    def test_a_scope_that_would_rewrite_the_words_is_no_scope(self):
        """The option refused once (a busy bus) on a systemd that rewrites: the plain start, never a changed command."""
        for name, wrap in self._each_wrap(self._systemd_run("odd", False, True)):
            with self.subTest(wrap=name):
                self.assertEqual(wrap(["a", "$$"]), ["a", "$$"])
