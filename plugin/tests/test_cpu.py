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
        for patch in (mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ["PATH"]}),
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

    def entry(self, pid, comm, argv, cg):
        d = os.path.join(self.proc, str(pid))
        os.makedirs(d, exist_ok=True)
        self.put(d, "comm", comm + "\n")
        self.put(d, "cmdline", "\0".join(argv) + "\0")
        self.put(d, "cgroup", f"0::{cg}\n")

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
        with mock.patch.object(cpu.shutil, "which", which):
            cpu.when("Rocket League", "40", lambda data, text: (data, text))
        with open(os.path.join(self.tmp, ".config", "systemd", "user", cpu.APP_UNIT)) as f:
            self.assertIn(f"ExecStart={os.path.join(self.bin, 'sampo')} cpu watch", f.read())
        self.assertIn("systemctl --user daemon-reload", self.lines())
        self.assertIn(f"systemctl --user enable --now {cpu.APP_UNIT}", self.lines())

    def test_the_watcher_gives_back_what_it_capped_when_it_stops(self):
        self.rule()
        self.game()
        with mock.patch("signal.signal"):
            cpu.watch(self.proc, self.root, ticks=1, sleep=lambda s: None, clock=lambda: 0)
        self.assertEqual(len(self.sets()), 4)  # two caps, then the stop's two lifts
        self.assertEqual(cpu._app_state()[2].get("applied"), {})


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
