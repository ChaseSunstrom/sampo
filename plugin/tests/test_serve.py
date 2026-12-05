"""fm serve / fm run with stub systemctl, journalctl and claude on PATH: no real services, sessions or network."""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

from helpers import FM, ForemanTestCase, git_repo, read_text
from test_code import CLOSE, CodeCase, plan

from sampo import cli as scli
from sampo import core as c
from sampo import serve as sserve


class ServeCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.uhome = os.path.join(self.tmp, "uhome")  # HOME: systemd unit dir and ~/.claude.json live here
        self.bin = os.path.join(self.tmp, "bin")
        self.calls = os.path.join(self.tmp, "calls.log")
        os.makedirs(self.uhome)
        os.makedirs(self.bin)
        self.stub("systemctl", 'if [ "$2" = is-active ]; then echo active; fi\n')
        self.stub("journalctl", 'echo "Error: Workspace not trusted."\necho "session https://claude.ai/code/x?t=1"\n')
        self.stub("claude", "")
        self.stub("loginctl", 'if [ "$1" = show-user ]; then echo yes; fi\n')
        self.trust(self.repo)
        self.fm("init")
        self.slug = c.find_project(self.repo).slug
        self.unit = os.path.join(self.uhome, ".config", "systemd", "user", f"foreman-serve-{self.slug}.service")

    def stub(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write(f'#!/usr/bin/env bash\necho "{name} $*" >> {self.calls}\n' + body)
        os.chmod(path, 0o755)

    def trust(self, path):
        with open(os.path.join(self.uhome, ".claude.json"), "w") as f:
            json.dump({"projects": {path: {"hasTrustDialogAccepted": True}}}, f)

    def env(self, **extra):
        return dict({"HOME": self.uhome, "XDG_CONFIG_HOME": os.path.join(self.uhome, ".config"),
                     "PATH": self.bin + os.pathsep + os.environ["PATH"]}, **extra)

    def serve(self, *args, check=True):
        return self.fm("serve", *args, check=check, env=self.env())

    def called(self):
        return read_text(self.calls) if os.path.exists(self.calls) else ""

    def meta(self):
        return c.read_meta(c.find_project(self.repo))


class Serve(ServeCase):
    def test_start_writes_and_enables_a_unit_and_sets_full_auto_drive(self):
        self.fm("autonomy", "standard")
        self.fm("drive", "off")
        self.serve()
        unit = read_text(self.unit)
        for needle in ("Managed by Sampo", f"WorkingDirectory={self.repo}", "Type=simple", "Restart=always",
                       "StartLimitBurst=", "env claude remote-control", "--spawn same-dir", "StandardOutput=null"):
            self.assertIn(needle, unit)
        self.assertNotIn("--permission-mode", unit, "the user's own default mode applies unless one is given")
        self.assertIn(f"systemctl --user enable --now foreman-serve-{self.slug}.service", self.called())
        self.assertNotIn("claude ", self.called(), "serve never runs claude itself (remote-control --help blocks)")
        m = self.meta()
        self.assertEqual((m["autonomy"], m["drive"]), ("full", True))
        self.assertEqual((m["serve"]["prev_autonomy"], m["serve"]["prev_drive"]), ("standard", False))

    def test_linger_is_enabled_so_the_unit_outlives_the_login(self):
        # without linger, systemd --user (and the unit) stops when the SSH session that ran fm serve ends
        self.serve()
        self.assertNotIn("enable-linger", self.called())
        self.stub("loginctl", 'if [ "$1" = show-user ]; then echo no; fi\n')
        out = self.serve().stdout
        self.assertIn("loginctl enable-linger", self.called())
        self.assertIn("linger is off", out)

    def test_stop_reverses_everything(self):
        self.fm("autonomy", "standard")
        self.serve()
        self.serve("stop")
        self.assertFalse(os.path.exists(self.unit))
        self.assertIn(f"systemctl --user disable --now foreman-serve-{self.slug}.service", self.called())
        m = self.meta()
        self.assertEqual((m["autonomy"], m["drive"]), ("standard", True))
        self.assertNotIn("serve", m)

    def test_untrusted_workspace_is_refused_with_the_reason(self):
        self.trust(os.path.join(self.tmp, "elsewhere"))
        p = self.serve(check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("trust", p.stderr)
        self.assertFalse(os.path.exists(self.unit))
        self.trust(self.tmp)  # Claude Code checks the repo root itself: a trusted parent folder doesn't count
        self.assertNotEqual(self.serve(check=False).returncode, 0)
        self.trust(self.repo)
        self.serve(os.path.join(self.repo, "."))

    def test_permission_mode_given_or_sensitive(self):
        self.serve("--permission-mode", "acceptEdits")
        self.assertIn("--permission-mode acceptEdits", read_text(self.unit))
        self.serve("stop")
        self.fm("sensitive", "on")
        self.serve()
        self.assertIn("--permission-mode default", read_text(self.unit), "sensitive repos approve from the phone")
        self.assertNotEqual(self.serve("--permission-mode", "yolo", check=False).returncode, 0)

    def test_status_names_the_unit_state_and_the_last_error_when_down(self):
        self.serve()
        out = self.serve("status").stdout
        for needle in (self.slug, "active", self.repo, "idle"):
            self.assertIn(needle, out)
        self.assertNotIn("Workspace not trusted", out)
        self.stub("systemctl", 'if [ "$2" = is-active ]; then echo failed; fi\n')
        out = self.serve("status").stdout
        self.assertIn("Workspace not trusted", out)
        self.assertNotIn("https://", out, "the session URL is never shown")
        self.assertIn("still full autonomy with drive on", out, "a dead unit leaves the project in serve mode")

    def test_status_json_lists_units_for_the_desktop_app(self):  # T-0328
        self.assertEqual(json.loads(self.serve("status", "--json").stdout), {"v": 1, "units": []})
        self.serve()
        units = json.loads(self.serve("status", "--json").stdout)["units"]
        self.assertEqual([(u["project"], u["state"], u["root"], u["active"]) for u in units],
                         [(self.slug, "active", self.repo, None)])
        self.stub("systemctl", 'if [ "$2" = is-active ]; then echo failed; fi\n')
        u = json.loads(self.serve("status", "--json").stdout)["units"][0]
        self.assertEqual(u["state"], "failed")
        self.assertIn("Workspace not trusted", " ".join(u["log"]))
        self.assertNotIn("https://", " ".join(u["log"]))

    def test_control_characters_never_reach_the_unit_file(self):
        # a newline in the repo path or PATH would end its line and start a new unit directive
        bad = type("P", (), {"root": "/srv/app\nExecStartPre=/bin/evil", "slug": "app-1"})()
        with self.assertRaises(c.PolicyError):
            sserve.unit_text(bad, None)
        p = c.find_project(self.repo)
        old = os.environ["PATH"]
        os.environ["PATH"] = old + ":/x\nExecStartPre=/bin/evil"
        try:
            text = sserve.unit_text(p, None)
        finally:
            os.environ["PATH"] = old
        self.assertNotIn("\nExecStartPre", text)

    def test_units_of_another_foreman_install_are_left_alone(self):
        self.serve()
        other = self.unit.replace(self.slug, "elsewhere-123456")
        with open(self.unit) as f:
            text = f.read().replace(self.home, "/other/foreman")
        with open(other, "w") as f:
            f.write(text)
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(self.unit))
        self.assertTrue(os.path.exists(other))

    def test_refuses_while_fm_run_works_here(self):
        import fcntl
        with open(os.path.join(c.find_project(self.repo).dir, "run.lock"), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            p = self.serve(check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("fm run", p.stderr)

    def test_uninstall_user_stops_serve_units(self):
        self.serve()
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(self.unit))
        self.assertIn("disable --now", self.called())

    def test_uninstall_user_finds_a_serve_unit_written_under_another_config_home(self):  # f-7175a229
        self.serve()
        name = os.path.basename(self.unit)
        elsewhere = os.path.join(self.tmp, "other-config", name)
        os.makedirs(os.path.dirname(elsewhere))
        os.rename(self.unit, elsewhere)
        self.stub("systemctl", f'case "$2" in list-unit-files) echo "{name} enabled enabled";;\n'
                               f'show) echo "{elsewhere}";; esac\n')
        with mock.patch.dict(os.environ, self.env()):
            self.assertEqual(sserve.units(), {}, "this config home holds none: plain units() looks only here")
            self.assertEqual(list(sserve.units(ask_systemd=True)), [self.slug])
        dry = self.fm("uninstall-user", "--dry-run", env=self.env()).stdout
        self.assertIn(self.slug, dry)
        self.assertTrue(os.path.exists(elsewhere), "a dry run removes nothing")
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(elsewhere))
        self.assertIn(f"disable --now {name}", self.called())


class RunCase(ServeCase):
    def setUp(self):
        super().setUp()
        # a stub session that finishes whatever task it is scoped to, the way a real one would through fm
        fm = f"{sys.executable} {FM}"
        self.finisher = (f't=$FOREMAN_DRIVE_TASK\necho "session for $t"\n{fm} focus $t >/dev/null\n'
                         f'{fm} task step $t done 1 --evidence x ok >/dev/null\n'
                         f'{fm} task ac $t check 1 --evidence x ok >/dev/null\n'
                         f'{fm} task audit $t self x ok >/dev/null\n'
                         f'{fm} task set $t --section "Regression test" --text "none: stub" >/dev/null\n{fm} task done $t\n')

    def task(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works",
                                  "--step", "fix it", "--json").stdout)["id"]

    def run_fm(self, *args, check=True):
        return self.fm("run", *args, check=check, env=self.env())


class StatusPane(RunCase):  # T-0328 (T-3672 pane): the desktop pane's active and queue counts are the task files'
    def test_pane_status_active_and_queue_count_the_open_task_files(self):
        self.serve()
        a = json.loads(self.fm("task", "new", "first", "--type", "FIX", "--tier", "S", "--ac", "works",
                               "--step", "fix it", "--focus", "--json").stdout)["id"]
        b = self.task("second")
        u = json.loads(self.serve("status", "--json").stdout)["units"][0]
        self.assertEqual(u["active"], a, "the focused task is the pane's active one")
        self.assertEqual(u["queue"], 1, "the other open task is the one queued")
        self.assertEqual(c.find_brief(c.find_project(self.repo), b).status, "planned")

class Run(RunCase):
    def test_a_usd_contract_counts_each_sessions_cost_without_max_usd(self):  # T-1158
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        self.fm("contract", "--usd", "0.5")
        out = self.run_fm().stdout
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 2)
        self.assertIn("contract ended (spend bound)", out)
        self.assertIn("contract receipt: 2 task(s) closed", out)

    def test_a_contract_that_is_over_stops_fm_run_starting_tasks(self):  # T-1158
        self.task("one")
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        self.fm("contract", "--usd", "0")  # a spend bound already reached
        out = self.run_fm().stdout
        self.assertIn("contract ended (spend bound)", out)
        self.assertIn("contract receipt: 0 task(s) closed", out)
        self.assertEqual([l for l in self.called().splitlines() if l.startswith("claude ")], [])

    def test_max_usd_stops_starting_tasks_once_spend_reaches_it(self):  # T-1046
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        out = self.run_fm("--max-usd", "0.5").stdout
        sessions = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertEqual(len(sessions), 2)  # 0.30 < 0.5 starts a second; 0.60 >= 0.5 stops the third
        self.assertIn("spend cap reached", out)

    def test_stall_usd_stops_a_run_that_spends_without_closing(self):  # T-2669
        for t in ("one", "two", "three"):
            self.task(t)
        fm = f"{sys.executable} {FM}"  # moves the brief each time (progress) but never closes the task
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\n{fm} focus $t >/dev/null\n{fm} task evidence $t --run "echo $RANDOM" >/dev/null\n'
                  'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        r = self.run_fm("--stall-usd", "0.5", "--max", "5", check=False)
        out = r.stdout + r.stderr
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 2)
        self.assertIn("--stall-usd", out, out)

    def test_stall_usd_resets_on_each_close(self):  # T-2669
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", self.finisher + 'echo \'{"type":"result","total_cost_usd":0.30,"result":"ok"}\'\n')
        out = self.run_fm("--stall-usd", "0.5").stdout
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 3)
        self.assertNotIn("--stall-usd", out)

    def test_all_projects_works_each_projects_queue_in_turn(self):  # T-1782
        a = self.task("one")
        other = git_repo(self.tmp, "other")
        self.fm("init", cwd=other)
        b = json.loads(self.fm("task", "new", "two", "--type", "FIX", "--tier", "S", "--ac", "works", "--step",
                               "fix it", "--json", cwd=other).stdout)["id"]
        idle = git_repo(self.tmp, "idle")
        self.fm("init", cwd=idle)  # nothing queued: skipped
        self.stub("claude", self.finisher)
        out = self.run_fm("--all-projects").stdout
        p1, p2 = c.find_project(self.repo), c.find_project(other)
        self.assertEqual((c.find_brief(p1, a).status, c.find_brief(p2, b).status), ("done", "done"))
        self.assertIn(f"== {p1.slug}: 1 queued", out)
        self.assertIn(f"== {p2.slug}: 1 queued", out)
        self.assertNotIn(c.find_project(idle).slug, out)
        self.assertIn("2 project(s) worked, 0 stopped early", out)
        r = self.run_fm("--all-projects", "-p", p1.slug, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--all-projects works every project: drop -p", r.stderr)

    def test_a_runner_works_each_task_through_fm_code(self):  # T-1773
        import types
        t = self.task("one")
        p = c.find_project(self.repo)
        argv = sserve._session_cmd(p, c.find_brief(p, t), types.SimpleNamespace(runner="codex"), {})
        self.assertEqual(argv[1:], [os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "code", "--task", t, "--worker", "codex"])
        before = c.find_brief(p, t).status
        r = self.run_fm("--runner", "nosuch", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--runner nosuch: not a runner fm code can run", r.stderr)
        self.assertEqual(c.find_brief(p, t).status, before, "nothing ran")

    def test_each_task_runs_in_its_own_fresh_session(self):
        a, b = self.task("one"), self.task("two")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        p = c.find_project(self.repo)
        self.assertEqual([c.find_brief(p, t).status for t in (a, b)], ["done", "done"])
        sessions = [l for l in self.called().splitlines() if l.startswith("claude ")]
        self.assertEqual(len(sessions), 2)
        self.assertTrue(all(" -p " in s for s in sessions))
        self.assertIn(f"{a} done", out)
        self.assertIn(f"session for {a}", read_text(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))

    def test_a_timed_out_session_is_logged_with_its_errors(self):
        self.task("one")
        self.stub("claude", 'echo "stuck on the login" >&2\nsleep 5\n')
        p = self.run_fm("--timeout", "0.02", check=False)  # minutes
        self.assertEqual(p.returncode, 1)
        self.assertIn("limit", p.stderr)
        self.assertIn("stuck on the login", read_text(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))

    def test_a_session_without_progress_stops_the_run(self):
        self.task("one")
        p = self.run_fm(check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("no progress", p.stderr)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 1)

    def limited_then(self, body):
        """A stub session that hits the usage limit on its first call, then runs body."""
        n = os.path.join(self.tmp, "sessions")
        return (f'echo x >> {n}\nif [ "$(wc -l < {n})" -eq 1 ]; then\n'
                f'echo "You\'ve hit your session limit · resets 3pm (Europe/Berlin)" >&2; exit 1\nfi\n' + body)

    def test_a_usage_limit_is_waited_out_and_the_task_retried(self):
        a = self.task("one")
        self.stub("claude", self.limited_then(self.finisher))
        out = self.run_fm("--wait", "0.0003").stdout  # hours: ~1 s budget
        self.assertEqual(c.find_brief(c.find_project(self.repo), a).status, "done")
        self.assertIn("usage limit", out)
        self.assertIn("usage limit", read_text(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))

    def test_a_usage_limit_past_the_wait_budget_stops_the_run(self):
        self.task("one")
        self.stub("claude", 'echo "You\'ve hit your weekly limit" >&2\nexit 1\n')
        p = self.run_fm("--wait", "0.0003", check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("usage limit", p.stderr)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 2)

    def test_wait_zero_and_other_failures_stop_at_once(self):
        self.task("one")
        self.stub("claude", self.limited_then(self.finisher))
        p = self.run_fm("--wait", "0", check=False)
        self.assertEqual((p.returncode, "usage limit" in p.stderr), (1, True))
        # a crash whose earlier output merely mentions a limit is a crash, not a limit (only the last line counts)
        self.stub("claude", 'echo "You\'ve reached your quota, the API said"\necho "Error: boom" >&2\nexit 1\n')
        p = self.run_fm("--wait", "1", check=False)
        self.assertEqual(p.returncode, 1)
        self.assertIn("claude exited 1", p.stderr)
        for bad in ("nan", "-1", "inf"):
            self.assertIn("--wait", self.run_fm("--wait", bad, check=False).stderr)

    def test_run_heartbeat_goes_stale_and_notifies(self):
        # T-0434: each loop beats into the state dir; a clean stop removes it, a killed run leaves it, and doctor's
        # dead-man check tells the notify command once per stale episode
        import time
        from sampo import doctor
        p = c.find_project(self.repo)
        beat, seen, told = (os.path.join(p.dir, "heartbeat-run.json"), os.path.join(self.tmp, "seen"),
                            os.path.join(self.tmp, "told"))
        self.task("one")
        self.stub("claude", f"cat {beat} > {seen}\n" + self.finisher)
        self.run_fm()
        self.assertEqual(json.loads(read_text(seen))["doing"], "T-0001")
        self.assertFalse(os.path.exists(beat))  # a clean stop takes it away
        self.task("two")
        self.stub("claude", "kill -9 $PPID\n")  # the run dies mid-session
        self.run_fm(check=False)
        self.assertTrue(os.path.exists(beat))
        self.fm("notify", f'echo "$1" >> {told}')
        self.assertEqual(doctor.check_heartbeats([p]).status, "PASS")  # not overdue yet
        later = time.time() + 86400
        r = doctor.check_heartbeats([p], now=later)
        self.assertEqual(r.status, "WARN")
        self.assertIn("fm run", r.detail)
        doctor.check_heartbeats([p], now=later)
        self.assertEqual(len(read_text(told).splitlines()), 1)  # once per stale episode
        self.assertIn("T-0002", read_text(told))

    def test_blocked_tasks_dont_stop_the_run(self):
        # T-0434 review: a session that blocks its task says why and the run moves on (the user wants no idling);
        # only a crash, a login problem or no progress stops it
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", f'{sys.executable} {FM} task block $FOREMAN_DRIVE_TASK "stub: cannot" >/dev/null\n')
        self.run_fm()
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 3)

    def test_task_works_only_the_named_task_and_skip_leaves_one_alone(self):  # T-5771
        a, b, d = self.task("one"), self.task("two"), self.task("three")
        self.stub("claude", self.finisher)
        out = self.run_fm("--task", b).stdout
        p = c.find_project(self.repo)
        self.assertEqual([c.find_brief(p, x).status for x in (a, b, d)], ["planned", "done", "planned"], out)
        self.run_fm("--skip", a)
        self.assertEqual([c.find_brief(p, x).status for x in (a, d)], ["planned", "done"])

    def test_tasks_waiting_on_the_user_are_skipped(self):
        a, b = self.task("one"), self.task("two")
        self.fm_ask(a, "publish")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        self.assertIn(f"{a} waits on the user", out)
        self.assertEqual(c.find_brief(c.find_project(self.repo), b).status, "done")

    def test_refuses_while_serve_runs_here(self):
        self.task("one")
        self.fm("serve", env=self.env())
        # T-6399: beside a serving session a run works in lanes (test_parallel); a measured run needs the main checkout
        p = self.run_fm("--max-usd", "5", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("fm serve", p.stderr)

    def test_beside_serve_a_task_no_lane_can_take_is_skipped_not_spun_on(self):
        # T-6409: an unscoped head made the lane pool pick nothing, return, and be called again for the same head forever
        a = self.task("one")
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        p = self.run_fm(check=False)
        self.assertIn(f"{a}: no lane can take it", p.stdout)
        # T-6426: a free slot plans the head first, once per run (the one planning call, its reply names no file, so the
        # gap is named and the task skipped); the call is the planning pass, not a session for the task
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 1)


class RunRoute(RunCase):
    """T-2353: fm run with no --models and none kept gives each session the per-tier route's model, and says so."""
    def setUp(self):
        super().setUp()
        self.fm("models", "default", "route")  # T-6101: these pin the history route, not the Haiku default

    def claudes(self):
        return [l for l in self.called().splitlines() if l.startswith("claude ")]

    def test_no_models_and_none_kept_routes_each_session_and_prints_it(self):
        a, b = self.task("one"), self.task("two")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        self.assertEqual(len(self.claudes()), 2)
        self.assertTrue(all("--model sonnet" in l for l in self.claudes()), self.claudes())
        for t in (a, b):
            self.assertRegex(out, rf"{t}: model sonnet: ")  # one line per session
        self.assertEqual(c.find_brief(c.find_project(self.repo), a).meta["builder_model"], "sonnet")  # feeds the route

    def test_models_still_wins_and_prints_no_route(self):
        self.task("one")
        self.stub("claude", self.finisher)
        out = self.run_fm("--models", "S=opus").stdout
        self.assertTrue(all("--model opus" in l for l in self.claudes()), self.claudes())
        self.assertNotIn(": model sonnet", out)
        self.assertNotIn(": model opus: ", out)

    def test_a_kept_choice_wins_over_the_route(self):
        self.task("one")
        self.stub("claude", self.finisher)
        self.run_fm("--models", "S=haiku", "--save", "--max", "0", check=False)
        self.task("two")
        self.run_fm()
        self.assertTrue(self.claudes() and all("--model haiku" in l for l in self.claudes()), self.claudes())

    def test_a_probe_session_is_marked_and_runs_one_model_down(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        for i in range(5):  # five closed sonnet S lanes that held
            t = self.task(f"old {i}")
            b = c.find_brief(p, t)
            b.meta["builder_model"] = "sonnet"
            b.meta["status"] = "done"
            c.save_brief(p, b)
        tid = self.task("probe me")
        while not lanes.is_probe(tid):  # tasks pile up until one's id is a probe by the hash; fm run works them all
            tid = self.task("probe me")
        self.stub("claude", self.finisher)
        out = self.run_fm().stdout
        self.assertIn(f"{tid}: model haiku: ", out)
        self.assertEqual(c.find_brief(p, tid).meta.get("route_probe"), "1")


class PlanScope(RunCase):  # T-9305: the planning pass never overwrites a scope written after it read the brief
    def test_PlanScopeRefusesOverwrite_a_scope_written_after_the_read_is_kept_and_no_gap_is_named(self):
        p = c.find_project(self.repo)
        tid = self.task("tidy the part")
        stale = c.find_brief(p, tid)  # the pass read the brief with no scope
        scli.mutate(p, tid, lambda x: x.meta.__setitem__("scope", ["src/written.py"]), None)  # a plan wrote one since
        gap = sserve._written_plan(p, stale, {"scope": ["src/ask.py"], "verify": ["true"]},
                                   {"src/written.py", "src/ask.py"})
        self.assertEqual(gap, "", "the task is scoped now: no gap for the pass to name")
        self.assertEqual(c.find_brief(p, tid).meta.get("scope"), ["src/written.py"],
                         "the scope written after the read stands, not the pass's own")

    def test_PlanScopeEmptyReply_a_scope_written_after_the_read_is_no_gap_even_when_the_reply_names_no_file(self):
        p = c.find_project(self.repo)
        tid = self.task("tidy the other part")
        stale = c.find_brief(p, tid)  # the pass read the brief with no scope
        scli.mutate(p, tid, lambda x: x.meta.__setitem__("scope", ["src/written.py"]), None)  # a plan wrote one since
        gap = sserve._written_plan(p, stale, {"scope": []}, {"src/written.py"})
        self.assertEqual(gap, "", "the task is scoped now, whatever the reply named: no gap for the pass to name")


class Failover(ServeCase):
    def task(self, title):
        return json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works",
                                  "--step", "fix it", "--json").stdout)["id"]

    def test_a_usage_limit_past_the_wait_hands_the_task_to_the_named_agent(self):
        # T-0731: opt-in per run (the packet goes to another provider), never by default
        import time
        a = self.task("one")
        self.stub("claude", 'echo "You\'ve hit your weekly limit" >&2\nexit 1\n')
        self.stub("codex", "cat > /dev/null\n")
        p = self.fm("run", "--wait", "0", check=False, env=self.env())
        self.assertNotIn("codex", self.called())  # without --failover nothing leaves
        p = self.fm("run", "--wait", "0", "--failover", "codex", check=False, env=self.env())
        self.assertIn(f"handed {a} to codex", p.stdout + p.stderr)
        for _ in range(50):
            if "codex " in self.called():
                break
            time.sleep(0.1)
        self.assertIn("codex ", self.called())
        self.assertIn(f"Handoff: {a}", read_text(os.path.join(c.find_project(self.repo).dir, "handoffs", f"{a}.md")))


class BoardRun(RunCase):
    """T-0955: a no-progress task is quarantined across runs, fm run holds a sleep lock, fm night prints a timer."""

    def test_a_no_progress_task_is_blocked_and_the_next_run_takes_the_next(self):
        a, b = self.task("one"), self.task("two")
        p = self.run_fm(check=False)  # the stub session does nothing
        self.assertEqual((p.returncode, "no progress" in p.stderr), (1, True))
        proj = c.find_project(self.repo)
        stuck, other = (a, b) if c.find_brief(proj, a).status == "blocked" else (b, a)
        self.assertEqual(c.find_brief(proj, stuck).status, "blocked")
        self.assertIn("no progress", c.find_brief(proj, stuck).section("Log"))
        self.assertNotEqual(c.find_brief(proj, other).status, "blocked")
        self.stub("claude", self.finisher)
        self.run_fm()
        self.assertEqual([c.find_brief(proj, t).status for t in (stuck, other)], ["blocked", "done"])

    def test_a_timed_out_task_is_blocked_and_the_next_run_takes_the_next(self):
        # round-two review: a session that hits the limit exits 1 and systemd restarts fm run every 30 s; without a
        # block the same task came back each time, so the timeout quarantines it as the other stuck paths do
        a, b = self.task("one"), self.task("two")
        self.stub("claude", "sleep 5\n")
        p = self.run_fm("--timeout", "0.02", check=False)
        self.assertEqual(p.returncode, 1)
        proj = c.find_project(self.repo)
        stuck, other = (a, b) if c.find_brief(proj, a).status == "blocked" else (b, a)
        self.assertEqual(c.find_brief(proj, stuck).status, "blocked")
        self.assertIn("limit", c.find_brief(proj, stuck).section("Log"))
        self.assertNotEqual(c.find_brief(proj, other).status, "blocked")
        self.stub("claude", self.finisher)
        self.run_fm()
        self.assertEqual([c.find_brief(proj, t).status for t in (stuck, other)], ["blocked", "done"])

    def test_run_re_execs_once_under_systemd_inhibit(self):
        # a pass-through stub: --list answers, anything else drops its options and runs the command
        self.stub("systemd-inhibit", '[ "$1" = --list ] && exit 0\nwhile [ "${1#--}" != "$1" ]; do shift; done\n'
                                     'exec "$@"\n')
        p = self.fm("run", env=self.env(FOREMAN_INHIBITED=""))
        self.assertIn("nothing else runnable", p.stdout)
        held = [l for l in self.called().splitlines() if l.startswith("systemd-inhibit --what=sleep:idle")]
        self.assertEqual(len(held), 1, self.called())
        self.assertIn(" run", held[0])
        open(self.calls, "w").close()
        self.fm("run", env=self.env(FOREMAN_INHIBITED="1"))
        self.assertNotIn("--what", self.called(), "the guard stops a second re-exec")


class RunPauseExit(ServeCase):  # a deliberate stop (fm pause --now) exits STOPPED_EXIT, which the unit does not retry
    def test_a_paused_queue_run_exits_with_the_code_systemd_does_not_retry(self):
        self.fm("pause", "--now", env=self.env())
        p = self.fm("run", "--max", "1", check=False, env=self.env())
        self.assertEqual(p.returncode, sserve.STOPPED_EXIT)


class NightInstall(ServeCase):  # T-2357: night and tick timers staged, asked once, installed only after the user's yes
    def tree(self):
        return sorted(os.path.join(d, f) for d, _, fs in os.walk(self.uhome) for f in fs)

    def stage(self, *extra):
        self.fm("task", "new", "timers", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s",
                "--focus", env=self.env())
        return self.fm("night", "--stage", *extra, env=self.env())

    def test_night_stage_writes_only_state_and_queues_one_plugin_grant_naming_each_line(self):
        before = self.tree()
        out = self.stage("--watch-issues", "octo/app", "--watch-ci").stdout
        self.assertEqual(self.tree(), before, "staging writes nothing outside state")
        self.assertEqual(self.called(), "")
        staged = os.path.join(c.find_project(self.repo).dir, "night", "staged")
        names = sorted(os.listdir(staged))
        for n in (f"foreman-night-{self.slug}.service", f"foreman-night-{self.slug}.timer",
                  f"foreman-tick-{self.slug}.service", f"foreman-tick-{self.slug}.timer", "crontab.txt", "plan.json"):
            self.assertIn(n, names)
        timer = read_text(os.path.join(staged, f"foreman-night-{self.slug}.timer"))
        self.assertIn("Persistent=true", timer)
        self.assertRegex(read_text(os.path.join(staged, f"foreman-tick-{self.slug}.service")), r"(?m)^ExecStart=.* night --tick$")
        for word in ("nightly", "hourly", "$", "fm night --uninstall", "octo/app", "CI"):
            self.assertIn(word, out)
        todo = self.fm("todo", "--json", env=self.env()).stdout
        self.assertEqual(todo.count('"kind": "grant"'), 1)
        self.assertIn("plugin", todo)
        self.assertIn("octo/app", todo)
        self.assertIn("fm night --uninstall", todo)
        self.fm("night", "--stage", "--watch-issues", "octo/app", "--watch-ci", env=self.env())  # the same plan: one ask
        self.assertEqual(self.fm("todo", "--json", env=self.env()).stdout.count('"kind": "grant"'), 1)

    def test_night_install_after_the_yes_enables_the_staged_timers_and_the_staged_watch_lines_only(self):
        self.stage("--watch-ci")
        r = self.fm("night", "--install", env=self.env())  # the user's own terminal: the guard isn't in the way
        udir = os.path.join(self.uhome, ".config", "systemd", "user")
        for n in (f"foreman-night-{self.slug}.timer", f"foreman-tick-{self.slug}.timer"):
            self.assertTrue(os.path.isfile(os.path.join(udir, n)), r.stdout)
            self.assertIn(f"systemctl --user enable --now {n}", self.called())
        self.assertIn(f"systemctl --user start foreman-tick-{self.slug}.service", self.called())  # T-2542
        self.assertIn("First tick", r.stdout, "the yes is followed by a run that is seen")
        meta = self.meta()
        self.assertEqual(meta.get("watch"), {"ci": True, "issues": []})  # issues weren't staged, so not watched
        self.assertFalse(os.path.exists(os.path.join(c.find_project(self.repo).dir, "night", "staged")))
        self.fm("night", "--uninstall", env=self.env())
        self.assertFalse(any(n.startswith(("foreman-night-", "foreman-tick-")) for n in os.listdir(udir)))
        self.assertIn(f"systemctl --user disable --now foreman-tick-{self.slug}.timer", self.called())
        self.assertNotIn("watch", self.meta())

    def test_night_install_with_nothing_staged_stages_first_and_the_print_timer_flag_is_gone(self):
        r = self.fm("night", "--print-timer", env=self.env(), check=False)
        self.assertNotEqual(r.returncode, 0)
        self.fm("night", "--install", env=self.env())
        self.assertIn(f"enable --now foreman-night-{self.slug}.timer", self.called())
        self.assertEqual(self.meta().get("watch"), {"ci": False, "issues": []})

    def test_night_doctor_names_staged_timers_waiting_and_units_of_another_home(self):
        self.stage()
        out = self.fm("doctor", env=self.env(), check=False).stdout
        self.assertIn("night timers", out)
        self.assertIn("waiting for your yes", out)
        udir = os.path.join(self.uhome, ".config", "systemd", "user")
        os.makedirs(udir, exist_ok=True)
        with open(os.path.join(udir, "foreman-night-old.service"), "w") as f:
            f.write('[Service]\nEnvironment="FOREMAN_HOME=/elsewhere/foreman"\nExecStart=/x/fm night\n')
        out = self.fm("doctor", env=self.env(), check=False).stdout
        self.assertIn("foreman-night-old.service", out)
        self.assertIn("/elsewhere/foreman", out)


class PlanGate(RunCase):  # T-7053: the pool takes only what core.plan_gaps lets a lane start; the rest is skipped naming the gap
    def fills(self):  # T-7339: the planning pass's fill calls, told apart from lane sessions by their system text
        return len([l for l in self.called().splitlines() if l.startswith("claude ") and sserve.PLAN_FILL_SYSTEM[:40] in l])

    def sessions(self):
        return len([l for l in self.called().splitlines() if l.startswith("claude ")]) - self.fills()

    def task(self, title, approach=True, tier="M"):
        from helpers import valid_m_plan
        interpretation, plan = valid_m_plan()
        args = ["task", "new", title, "--type", "FEATURE", "--tier", tier, "--interpretation", interpretation,
                "--ac", "works :: true", "--step", "fix it", "--scope", "x.py", "--json"]
        if approach:
            args += ["--approach", plan]
        return json.loads(self.fm(*args).stdout)["id"]

    def test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap(self):
        gappy = self.task("Gappy", approach=False)  # no Approach: the lane start's plan gate refuses it
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        p = self.fm("run", check=False, env=self.env(FOREMAN_PLAN_RETRY="1"))  # T-9691: scoped, so planned again after PLAN_RETRY
        self.assertIn(f"{gappy}: no lane can take it", p.stdout)
        self.assertIn("Approach", p.stdout)
        self.assertEqual(self.sessions(), 0, "no lane session ran")
        self.assertEqual(self.fills(), 2, "T-7339: a planning call tried to fill it; a reply with no plan writes none. "
                                          "T-9691: the scoped head is planned again after PLAN_RETRY (1 s here): one more call")
        self.assertEqual(c.find_brief(c.find_project(self.repo), gappy).status, "planned")

    def test_a_held_back_tally_names_the_plan_gap(self):
        gappy = self.task("Gappy", approach=False)
        whole = self.task("Whole")
        p = c.find_project(self.repo)
        self.assertIn("1 plan gap", sserve._held_back(p, set(), []))
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, whole), set(), 2, [])], [whole])
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, gappy), set(), 2, [])], [])
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, whole), set(), 2)], [whole],
                         "T-7053 review: a gapped task is no batch member, even when the pool's running is omitted")

    def test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held(self):  # T-7190
        from types import SimpleNamespace as NS
        large = self.task("Whole L", tier="L")
        self.fm("task", "set", large, "--section", "Risks and rollback", "--text", "a bad merge: revert it")
        self.fm("task", "set", large, "--section", "Build vs reuse", "--text", "reuses the lane pool")
        self.fm("task", "set", large, "approved=true")  # standard autonomy approves an L plan; full self-approves
        p = c.find_project(self.repo)
        self.assertEqual(sserve._unplannable(c.find_brief(p, large), p), "", "an L task takes a planning call")
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, large), set(), 2, [])], [large],
                         "builders take every tier: the pool starts an L task as it does an M one")
        self.assertNotIn("L tier", sserve._held_back(p, set(), []))
        from unittest import mock
        with mock.patch("sampo.lanes.route", return_value=("haiku", "M route", False)) as route:
            sserve._routed(p, c.find_brief(p, large), None, NS(runner=None))
        self.assertEqual(route.call_args.args[1], "M", "T-7190: an L task takes the M/L route, as an M one does")
        self.assertIn("XL tier", sserve._unplannable(NS(id="T-9", tier="XL", status="planned", meta={})),
                      "a big task is still split into children before a lane takes it")

    def test_LaneTiers_a_head_on_a_running_lanes_files_is_not_yielded_past(self):  # T-7190: a later head waits behind it
        from types import SimpleNamespace as NS
        p = c.find_project(self.repo)
        head, running = NS(id="T-2", meta={"scope": ["lib/w.py"]}), [NS(id="T-1", meta={"scope": ["lib/w.py"]})]
        self.assertTrue(sserve._file_blocked(p, head, running, []), "the head shares a running lane's file: it stays first")
        other = NS(id="T-3", meta={"scope": ["lib/other.py"]})
        self.assertFalse(sserve._file_blocked(p, other, running, []), "a head on other files may yield its slot")

    def test_the_pool_takes_a_plan_the_lane_start_takes(self):
        whole = self.task("Whole")
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        out = self.run_fm(check=False).stdout
        self.assertNotIn(f"{whole}: no lane can take it", out)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), 1, out)  # the session ran
        self.assertNotIn("lane start was refused", c.find_brief(c.find_project(self.repo), whole).section("Log"), out)

    def test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends(self):
        # without `sampo serve` the pool must still skip the gap head: else cmd_run re-picks it and calls the pool forever
        gappy = self.task("Gappy", approach=False)
        free = json.loads(self.fm("task", "new", "Free", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", "y.py", "--json").stdout)["id"]
        self.stub("claude", self.finisher)
        out = self.fm("run", "--parallel", "2", check=False, env=self.env(FOREMAN_PLAN_RETRY="1")).stdout  # T-9691: PLAN_RETRY 1 s
        self.assertIn(f"{gappy}: no lane can take it", out)
        self.assertEqual(c.find_brief(c.find_project(self.repo), gappy).status, "planned")
        self.assertEqual(self.sessions(), 1, out)  # only free ran
        self.assertTrue(free)


class RefusedStartBlocks(RunCase):  # T-7053: a lane start refused by a gate blocks the task with that gate's reason, uncounted
    def test_a_refused_lane_start_blocks_each_task_with_its_reason_before_any_session(self):
        # T-7244: the runner starts each lane itself; a gate's refusal (here: the lane is behind its brief's base) blocks
        # the task with that reason and spends no session on it, and FAILS_MAX + 1 of them never stop the run
        from sampo import lanes as slanes
        ids = [json.loads(self.fm("task", "new", f"Refused {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"r{i}.py", "--json").stdout)["id"]
               for i in range(sserve.FAILS_MAX + 1)]
        p = c.find_project(self.repo)
        tree = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD^{tree}"], capture_output=True, text=True,
                              check=True).stdout.strip()
        ahead = subprocess.run(["git", "-C", self.repo, "commit-tree", tree, "-p", "HEAD", "-m", "ahead"],
                               capture_output=True, text=True, check=True).stdout.strip()  # no branch moves
        os.makedirs(os.path.join(p.dir, "audits"), exist_ok=True)
        for tid in ids:
            with open(os.path.join(p.dir, "audits", f"{tid}.builder.md"), "w") as f:
                f.write(f"# {tid}\n{slanes.CONTRACT_HEADING}- Start from the main checkout's commit {ahead}.\n")
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        r = self.run_fm(check=False)
        out = r.stdout + r.stderr
        for tid in ids:
            b = c.find_brief(p, tid)
            self.assertEqual(b.status, "blocked", out)
            self.assertIn("lane start was refused", b.section("Log"), out)  # the block's reason is on its Log
            self.assertIn("behind", b.section("Log"), out)
        self.assertNotIn("breaker", out.lower())
        self.assertNotIn("in a row ended unfinished", out)
        self.assertEqual([l for l in self.called().splitlines() if l.startswith("claude ")], [], out)

    def test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run(self):
        # T-7244: a builder that commits its work, then blocks its task (stuck, its diagnosis written): its lane is kept
        # with the work and not resumed. Each counted as a miss, so FAILS_MAX in a row ended the pool and every live lane
        ids = [json.loads(self.fm("task", "new", f"Stuck {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"s{i}.py", "--json").stdout)["id"]
               for i in range(sserve.FAILS_MAX + 2)]
        fm = f"{sys.executable} {FM}"
        work = ('t=$FOREMAN_DRIVE_TASK\necho "$t $$" >> "work-$t.txt"\ngit add "work-$t.txt"\n'
                f'git commit -qm "work $t" >/dev/null 2>&1\n{fm} task block $t "stuck: diagnosis" >/dev/null 2>&1\n'
                'true\n')
        self.fm("serve", env=self.env())
        self.stub("claude", work)
        r = self.run_fm("--parallel", "1", check=False)
        out = r.stdout + r.stderr
        self.assertNotIn("in a row ended unfinished", out)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude ")]), len(ids), out)
        p = c.find_project(self.repo)
        for tid in ids:
            b = c.find_brief(p, tid)
            self.assertEqual(b.status, "blocked", out)
            self.assertTrue(b.meta.get("lane_started"), out)  # the runner started each lane before its session

    def test_sessions_that_stop_unfinished_with_work_in_their_lanes_never_stop_the_run(self):
        # a builder that commits its work and stops before its close (it can't close a builder's task in a lane) left
        # a lane to resume or land: progress, so FAILS_MAX + 1 of them in a row never trip the breaker
        ids = [json.loads(self.fm("task", "new", f"Kept {i}", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                  "--step", "fix it", "--scope", f"k{i}.py", "--json").stdout)["id"]
               for i in range(sserve.FAILS_MAX + 1)]
        work = ('t=$FOREMAN_DRIVE_TASK\necho "$t $$" >> "work-$t.txt"\ngit add "work-$t.txt"\n'
                'git commit -qm "work $t" >/dev/null 2>&1\ntrue\n')
        self.fm("serve", env=self.env())
        self.stub("claude", work)
        r = self.run_fm(check=False)
        out = r.stdout + r.stderr
        self.assertNotIn("in a row ended unfinished", out)
        self.assertEqual(r.returncode, 0, out)
        p = c.find_project(self.repo)
        for tid in ids:
            self.assertNotEqual(c.find_brief(p, tid).status, "blocked", out)  # kept with its work, not blocked
            # active: the runner's own lane start focused it before the session (T-7244)
            self.assertIn(f"{tid} not finished in its lane (active, exit 0); lane kept with its work", out)


class StartInLane(ServeCase):
    """T-7244: the runner's own lane start, run in the lane before the session."""

    def lane(self, tid):
        return json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]

    def environ(self):
        return mock.patch.dict(os.environ, dict(self.env(), FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1"))

    def test_a_start_that_runs_is_recorded_and_its_words_kept_for_the_first_call(self):
        from sampo import hooks
        tid = json.loads(self.fm("task", "new", "Go", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step",
                                 "fix it", "--scope", "g.py", "--json").stdout)["id"]
        path = self.lane(tid)
        p = c.find_project(self.repo)
        with self.environ():
            self.assertEqual(sserve._start_in_lane(p, tid, path), ("", ""))
        self.assertTrue(c.find_brief(p, tid).meta.get("lane_started"))
        self.assertIn(f"Sampo started your lane for {tid}", hooks._start_words(p, path))

    def test_a_gate_refusal_comes_back_as_refused_with_its_reason(self):
        from helpers import valid_m_plan
        interpretation, plan = valid_m_plan()
        tid = json.loads(self.fm("task", "new", "Plan", "--type", "FEATURE", "--tier", "M", "--interpretation",
                                 interpretation, "--approach", plan, "--ac", "works :: true", "--step", "fix it",
                                 "--scope", "x.py", "--json").stdout)["id"]
        path = self.lane(tid)
        self.fm("task", "set", tid, "--section", "Approach (options → choice → why)", "--text", "pending")
        p = c.find_project(self.repo)
        with self.environ():
            kind, why = sserve._start_in_lane(p, tid, path)
        self.assertEqual(kind, "refused", why)
        self.assertIn("Approach", why)
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("start_refused"))
        self.assertFalse(b.meta.get("lane_started"))

    def test_a_start_that_hangs_is_busy_and_killed(self):
        hang = os.path.join(self.tmp, "hang.py")
        with open(hang, "w") as f:
            f.write("import time\ntime.sleep(30)\n")
        p = c.find_project(self.repo)
        t0 = time.monotonic()
        with self.environ(), mock.patch.object(sserve, "FM_BIN", hang), \
                mock.patch.object(sserve, "LANE_START_RUN_S", 0.5):
            kind, why = sserve._start_in_lane(p, "T-0001", self.repo)
        self.assertEqual(kind, "busy")
        self.assertIn("did not finish", why)
        self.assertLess(time.monotonic() - t0, 10)


class LaneFiles(ForemanTestCase):
    """T-7048: the pool's view of lanes waiting to land: real repo, real lanes, real git."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        sserve.LANE_FILES.clear()

    def task(self, title, scope):
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--scope", scope, "--ac", "ok :: true",
                "--step", "a")

    def lane_with(self, tid, name):
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, name), "w") as f:
            f.write("A = 1\n")
        subprocess.run(["git", "-C", path, "add", name], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {tid}"], check=True)
        return path

    def big(self, name="big.dat", size=None):
        with open(os.path.join(self.repo, name), "wb") as f:
            f.write(b"x" * (size or sserve.SHARE_BYTES))


class UnlandedOverlap(LaneFiles):
    """T-7048: a queued task whose files a returned lane still waiting to land changes is not picked by the pool; a
    disjoint one is. The lane's files are what its commits change (not the brief's scope), and the tally says so."""

    def test_a_queued_task_on_a_waiting_lanes_files_is_not_picked_until_it_lands(self):
        self.task("lane", "z.txt")  # its brief names z.txt, its commit changes a.py: the commit is what counts
        self.task("clash", "a.py")
        self.task("clear", "b.py")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        ids = lambda bs: [b.id for b in bs]
        skip = {"T-0001"}  # the lane's own task is no candidate
        self.assertEqual(ids(sserve._batch(p, c.find_brief(p, "T-0002"), skip, 3, [])), ["T-0003"],
                         "the clashing head waits for the lane; the disjoint task starts")
        self.assertEqual(ids(sserve._batch(p, c.find_brief(p, "T-0002"), skip, 3, [], landing=False)),
                         ["T-0002", "T-0003"],
                         "a skip check asks only whether a lane can ever take the task: the wait is not a skip")
        held = sserve._held_back(p, skip, [])
        self.assertIn("1 waits on an unlanded lane's files", held)
        self.assertIn("1 free", held)
        merging = [c.find_brief(p, "T-0001")]  # a lane the pool is merging is in its running list, still unlanded
        self.assertEqual(ids(sserve._batch(p, c.find_brief(p, "T-0002"), skip, 3, merging)), ["T-0003"],
                         "a lane waiting to merge holds its own files, not only its brief's scope")

class UnlandedShare(LaneFiles):
    """T-8029: a kept lane that lands leaves the pool's unlanded set, so its dependents are no longer held; a big single
    file is shared by up to its SHARE_TIERS cap of lanes at once (T-9348: 8 from 64 KB, 16 from SHARE_BYTES), while a
    small file, a folder or a glob scope, and an unknown footprint, still conflict."""

    def test_an_unlanded_lane_leaves_the_set_once_it_lands_or_its_brief_is_gone(self):
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001", "T-0009"}), {"T-0001"},
                         "a kept lane still waits to land; a brief that is missing is no lane to wait for")
        branch = subprocess.run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "merge", "-q", "--ff-only", branch], check=True)
        self.assertEqual(sserve._still_unlanded(p, c.load_briefs(p), {"T-0001"}), set(),
                         "once the land takes the lane, its dependents are released: nothing waits on it any more")

    def test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits(self):  # T-8225: 16 holders
        self.big()
        for n in range(1, 17):  # T-0001..T-0016 are the holders, each a lane on big.dat
            self.task(f"lane {n}", "z.txt")
        self.task("first", "big.dat")  # T-0017
        self.task("second", "big.dat")  # T-0018
        p = c.find_project(self.repo)
        ids = lambda bs: [b.id for b in bs]
        skip = set()
        for holders in range(1, 17):
            tid = f"T-{holders:04d}"
            self.lane_with(tid, "big.dat")
            skip.add(tid)
            got = ids(sserve._batch(p, c.find_brief(p, "T-0017"), skip, 3, []))
            if holders in (5, 15):
                self.assertIn("T-0017", got,
                              f"{holders} unlanded lanes hold the file: the next one may still share it (16 is the limit)")
            if holders == 16:
                self.assertNotIn("T-0017", got,
                                 "16 holders fill SHARE_LANES: the seventeenth task on the file waits for one to land")

    def test_a_small_file_is_not_shared_a_second_task_on_it_waits(self):
        self.big("small.txt", 1024)
        self.task("lane", "z.txt")
        self.task("head", "small.txt")
        self.lane_with("T-0001", "small.txt")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, []), [],
                         "only a file of the smallest SHARE_TIERS size (64 KB) or more is shared; a small one still holds "
                         "the task")

    def test_an_unknown_footprint_and_a_glob_scope_still_hold_a_big_file_unshared(self):
        self.big()
        self.task("lane", "z.txt")
        self.task("head", "big.dat")
        self.task("glob", "*.dat")
        self.lane_with("T-0001", "big.dat")
        p = c.find_project(self.repo)
        real = c._git

        def unreadable(root, *args, **kw):
            if "--name-only" in args:
                return None
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=unreadable):
            unknown = sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [])
        self.assertEqual(unknown, [], "an unknown footprint is every file: fail closed")
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, "T-0003"), {"T-0001"}, 3, [])], ["T-0002"],
                         "a glob scope names no one file: it waits for the lane as before; the big-file task shares it")

    def test_a_share_tally_names_the_held_tasks_the_picks_would_refuse(self):
        self.big()
        for n in range(1, sserve.SHARE_LANES + 1):
            self.task(f"lane {n}", "z.txt")
        self.task("first", "big.dat")
        self.task("second", "big.dat")
        for n in range(1, sserve.SHARE_LANES + 1):
            self.lane_with(f"T-{n:04d}", "big.dat")
        p = c.find_project(self.repo)
        skip = {f"T-{n:04d}" for n in range(1, sserve.SHARE_LANES + 1)}
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0005"), skip, 3, []), [],
                         "SHARE_LANES holders: the pick refuses both tasks on the file")
        self.assertIn("2 waits on an unlanded lane's files", sserve._held_back(p, skip, []),
                      "and the tally says the same, under the same reason")

    def head_on(self, title, *scope):
        args = [a for s in scope for a in ("--scope", s)]
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", *args, "--ac", "ok :: true", "--step", "a")

    def test_a_task_sharing_only_a_big_file_with_a_passed_task_still_batches(self):  # T-8057
        self.big()
        self.task("running", "a.py")
        self.head_on("head", "a.py", "big.dat")
        self.task("sharer", "big.dat")
        self.task("small", "a.py")
        p = c.find_project(self.repo)
        running = [c.find_brief(p, "T-0001")]
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, running)],
                         ["T-0003"], "the head waits behind a.py; a big file it names is shared, so the sharer runs and "
                         "the task on the small file still waits behind the head")

    def test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches(self):  # T-9252
        self.big()
        self.task("running", "a.py")
        for n in range(2 * sserve.SHARE_LANES):  # however many passed tasks name it: each runs one at a time on a.py
            self.head_on(f"head {n}", "a.py", "big.dat")
        self.task("sharer", "big.dat")  # T-0002 + 2 * SHARE_LANES heads come first
        p = c.find_project(self.repo)
        sharer = f"T-{2 * sserve.SHARE_LANES + 2:04d}"
        self.assertEqual([b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3,
                                                     [c.find_brief(p, "T-0001")])], [sharer],
                         "passed tasks on one exclusive file never fill the big file's share: the sharer runs")

    def test_a_passed_glob_scope_still_holds_a_big_file(self):  # T-9252
        self.big()
        self.task("running", "a.py")
        self.head_on("head", "a.py", "*.dat")  # T-0002: passed for a.py, and its glob takes big.dat
        self.task("sharer", "big.dat")  # T-0003
        p = c.find_project(self.repo)
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [c.find_brief(p, "T-0001")]), [],
                         "a passed glob names big.dat: a later task on it waits behind the glob")

    def test_a_passed_folder_scope_still_holds_a_big_file_under_it(self):  # T-9252
        os.makedirs(os.path.join(self.repo, "d"))
        self.big("d/big.dat")
        self.task("running", "a.py")
        self.head_on("head", "a.py", "d")  # T-0002: passed for a.py, and its folder holds d/big.dat
        self.task("sharer", "d/big.dat")  # T-0003
        p = c.find_project(self.repo)
        self.assertEqual(sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [c.find_brief(p, "T-0001")]), [],
                         "a passed folder holds the big file under it: a later task on it waits behind the folder")

    def live_shape(self, first):  # T-9252: the live queue, `first` tasks on one small file the running lane holds
        self.big("big1.dat")
        self.big("big2.dat")
        self.task("running", "s.py")
        for n in range(first):  # T-0002..: the small file plus the two big files
            self.head_on(f"small {n}", "s.py", "big1.dat", "big2.dat")
        for n in range(10):  # the two big files each plus its own small file
            self.head_on(f"second {n}", "big1.dat", "big2.dat", f"own{n}.py")
        p = c.find_project(self.repo)
        second = [f"T-{first + 2 + n:04d}" for n in range(10)]
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 10,
                                           [c.find_brief(p, "T-0001")])]
        self.assertEqual(got, second, "a pick of 10 starts the second ten: the passed small-file tasks hold no share")

    def test_the_live_shape_a_pick_of_ten_starts_the_second_ten(self):  # T-9252
        self.live_shape(10)

    def test_the_live_shape_with_more_passed_names_than_share_lanes_still_starts_the_second_ten(self):  # T-9252
        self.live_shape(sserve.SHARE_LANES + 2)

    def test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind(self):  # T-9252
        self.task("running", "a.py")
        self.task("head", "a.py")
        self.task("waits", "a.py")
        self.task("waits too", "a.py")
        p = c.find_project(self.repo)
        held = sserve._held_back(p, {"T-0001"}, [c.find_brief(p, "T-0001")], c.find_brief(p, "T-0002"))
        self.assertIn("2 waits behind the queue's head (most on T-0002 for a.py)", held,
                      "the tally names the passed task and the file the waits are behind")


class ShareTiers(LaneFiles):  # T-9348: a big file is shared by its SHARE_TIERS cap of lanes, by size, at each boundary
    """SHARE_TIERS: a literal scope naming one regular file is shared by 8 lanes from 64 KB and by 16 from 256 KB; under
    64 KB it holds the next task at once. Each boundary size is tested on both sides, and every case first checks that the
    next task is batched with no lane holding the file (a zero-holder case): without it, a task that is never batched
    would read as a holder count of 1 and pass."""

    def holders_to_wait(self, name, size):  # how many lanes on `name` share it before the next task on it waits
        self.big(name, size)
        for n in range(1, 17):  # T-0001..T-0016 are the holders, each a lane on the file
            self.task(f"lane {n}", "z.txt")
        self.task("first", name)  # T-0017
        self.task("second", name)  # T-0018
        p = c.find_project(self.repo)
        batched = lambda skip: [b.id for b in sserve._batch(p, c.find_brief(p, "T-0017"), skip, 3, [])]
        self.assertIn("T-0017", batched(set()), f"no lane holds {name}: the next task on it is batched at zero holders")
        skip = set()
        for holders in range(1, 17):
            tid = f"T-{holders:04d}"
            self.lane_with(tid, name)
            skip.add(tid)
            if "T-0017" not in batched(skip):
                return holders
        return 0

    def test_a_63_kb_file_is_under_the_smallest_tier_and_its_first_lane_holds_the_task(self):
        self.assertEqual(self.holders_to_wait("below.dat", 63 << 10), 1,
                         "a 63 KB file is under the 64 KB tier: its first lane holds the next task on it")

    def test_a_64_kb_file_is_shared_by_8_lanes_and_the_ninth_task_on_it_waits(self):
        self.assertEqual(self.holders_to_wait("tier1.dat", 64 << 10), 8,
                         "a 64 KB file is shared by up to 8 lanes: the ninth task on it waits for one to land")

    def test_a_255_kb_file_is_still_shared_by_8_lanes(self):
        self.assertEqual(self.holders_to_wait("below256.dat", 255 << 10), 8,
                         "a 255 KB file is under the 256 KB tier: it is shared by 8 lanes, not 16")

    def test_a_256_kb_file_is_shared_by_16_lanes_and_the_seventeenth_task_on_it_waits(self):
        self.assertEqual(self.holders_to_wait("tier2.dat", 256 << 10), 16,
                         "a 256 KB file is shared by up to 16 lanes: the seventeenth task on it waits")

    def test_a_100_kb_file_is_shared_by_8_lanes(self):
        self.assertEqual(self.holders_to_wait("mid.dat", 100 << 10), 8,
                         "a 100 KB file is shared by up to 8 lanes between the tiers")

    def test_a_300_kb_file_is_still_shared_by_16_lanes(self):
        self.assertEqual(self.holders_to_wait("large.dat", 300 << 10), 16,
                         "a 300 KB file is shared by up to 16 lanes: the seventeenth task on it waits")

    def test_a_1_kb_file_still_holds_the_task_at_once(self):
        self.assertEqual(self.holders_to_wait("tiny.txt", 1 << 10), 1,
                         "a 1 KB file is under the smallest share tier: its first lane holds the next task on it")


class FootprintCache(LaneFiles):
    """T-7048: a waiting lane's files cost one git call per lane tip, kept across the pool's picks."""

    def test_the_lane_tips_files_are_read_once_and_kept_across_picks(self):
        self.task("lane", "z.txt")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        real, reads = c._git, []

        def counted(root, *args, **kw):
            if "--name-only" in args:
                reads.append(args)
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=counted):
            first = sserve._unlanded(p, c.load_briefs(p))
            second = sserve._unlanded(p, c.load_briefs(p))
        self.assertEqual(first, {"T-0001": ["a.py"]})
        self.assertEqual(second, first)
        self.assertEqual(len(reads), 1, "one git call for the lane's tip, none on the next pick")

    def test_a_lane_whose_tip_git_cannot_read_blocks_every_pick_until_it_lands(self):
        self.task("lane", "z.txt")  # its brief names z.txt: that scope must not stand in for what its commits change
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        real = c._git

        def unreadable(root, *args, **kw):
            if "--name-only" in args:
                return None
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=unreadable):
            unlanded = sserve._unlanded(p, c.load_briefs(p))
        self.assertEqual(unlanded, {"T-0001": None}, "an unreadable tip is unknown, not its brief's scope")
        self.assertTrue(sserve._hits(sserve._waiting(unlanded, {}, ("changelog.d", "CHANGELOG.md")), "b.py"),
                        "an unknown footprint overlaps every task: fail closed")


class ViaPilotReturn(LaneFiles):
    """T-7377: the runner's return stamps the lane's tip as the SubagentStop return does (returned_tip), and a new session
    on a lane pops the last run's return stamps first, as the local start does (lanes.py start)."""

    def test_the_runs_return_stamps_the_lanes_tip(self):
        self.task("lane", "a.py")
        path = self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        pilot = mock.Mock(_verb=lambda p, tid: {"outcome": "absent"})
        self.assertIn("kept in", sserve._via_pilot(p, "T-0001", path, pilot))
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        b = c.find_brief(p, "T-0001")
        self.assertTrue(b.meta.get("builder_returned"))
        self.assertEqual(b.meta.get("returned_tip"), head)

    def test_the_tip_is_read_before_the_project_lock_is_taken(self):
        # T-7377 review: git ran inside cli.mutate's callback, so every return held the project lock through a rev-parse
        self.task("lane", "a.py")
        path = self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        from sampo import cli
        from sampo import lanes as slanes
        order, real_mutate, real_tip = [], cli.mutate, slanes.return_tip

        def mutate(*a, **k):
            order.append("mutate")
            return real_mutate(*a, **k)

        def tip(*a, **k):
            order.append("tip")
            return real_tip(*a, **k)
        pilot = mock.Mock(_verb=lambda p, tid: {"outcome": "absent"})
        with mock.patch.object(cli, "mutate", mutate), mock.patch.object(slanes, "return_tip", tip):
            sserve._via_pilot(p, "T-0001", path, pilot)
        self.assertEqual(order[:2], ["tip", "mutate"], order)

    def test_a_new_session_clears_the_last_runs_return_stamps(self):
        self.task("lane", "a.py")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(start_refused="x", builder_returned=c.now(), returned_tip="a" * 40)
        c.save_brief(p, b)
        self.assertTrue(sserve._clear_return(p, c.find_brief(p, "T-0001")))
        b = c.find_brief(p, "T-0001")
        for k in ("start_refused", "builder_returned", "returned_tip"):
            self.assertNotIn(k, b.meta)

    def test_a_brief_with_no_stamps_costs_no_lock(self):
        self.task("lane", "a.py")
        p = c.find_project(self.repo)
        from sampo import cli
        with mock.patch.object(cli, "mutate") as mutate:
            self.assertTrue(sserve._clear_return(p, c.find_brief(p, "T-0001")))
        mutate.assert_not_called()

    def test_a_busy_lock_is_no_start_now(self):
        self.task("lane", "a.py")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta["builder_returned"] = c.now()
        from sampo import cli
        with mock.patch.object(cli, "mutate", side_effect=c.LockTimeout("busy")):
            self.assertFalse(sserve._clear_return(p, b))


class WorkerReturnStamp(RunCase):
    """T-9685: a runner worker is the lane's builder. Its process replaces the lead session's builder_proc at its start,
    its exit stamps the return (builder_returned, returned_tip), and a run's start stamps the return a kept lane's gone
    worker left, so finished_lanes lists the lane and the pilot takes it without a person."""

    def kept(self, code=0, block=False):
        """A lane an earlier run kept with its work (run_kept), briefed by a live lead session (builder_proc = this test).
        block: the worker blocks its own task after its commit (a blocked task is no pilot's to take)."""
        from sampo import bus
        tid = self.task("kept")
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, "a.txt"), "w") as f:
            f.write("A = 1\n")
        subprocess.run(["git", "-C", path, "add", "a.txt"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {tid}"], check=True)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="active", lane=path, run_kept=path, lane_started=c.now(),
                      builder_proc=f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}")
        c.save_brief(p, b)
        blocks = (f'{sys.executable} {FM} task block $FOREMAN_DRIVE_TASK "stub: blocked" >/dev/null\n' if block else "")
        # the worker records its pid, commits one new file in its lane, and exits with the code given (not closing the task)
        self.stub("claude", f'echo "$$" > {self.tmp}/worker.pid\n'
                  'echo work > "w$RANDOM.txt"\ngit add -A\ngit commit -qm "worker"\n' + blocks + f"exit {code}\n")
        return tid, path, p

    def head(self, path):
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    @contextlib.contextmanager
    def lock_held_elsewhere(self, p):
        """The project lock held by ANOTHER thread (a land's, a hook's): this thread's take waits, it never nests (a
        same-thread take fails at once, which proves nothing about a wait)."""
        held, release = threading.Event(), threading.Event()

        def hold():
            with c.lock(p.dir):
                held.set()
                release.wait(60)
        t = threading.Thread(target=hold, daemon=True)
        t.start()
        try:
            self.assertTrue(held.wait(10), "the other thread took the project lock")
            yield
        finally:
            release.set()
            t.join(30)

    def assert_returned(self, tid, path, p):
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("builder_returned"), "the worker's exit is its return")
        self.assertEqual(b.meta.get("returned_tip"), self.head(path), "the tip it returned with")
        self.assertIn(tid, c.finished_lanes(p, c.load_briefs(p), fresh=True), "the lane is finished, not held")
        from sampo import lanepilot  # AC1: the pilot's gate passes the returned lane too (review: the gate was not asserted)
        self.assertEqual(lanepilot.gate(p, b, c.main_worktree(p.root) or p.root), "", "the pilot may take the lane")

    def test_a_worker_that_exits_0_with_commits_stamps_its_return_and_tip(self):
        tid, path, p = self.kept(code=0)
        self.assertEqual(c.finished_lanes(p, c.load_briefs(p), fresh=True), [], "a live lead session holds the lane")
        self.run_fm("--parallel", "2", check=False)
        self.assert_returned(tid, path, p)

    def test_a_worker_that_exits_nonzero_with_commits_stamps_its_return_and_tip(self):
        tid, path, p = self.kept(code=3)
        self.run_fm("--parallel", "2", check=False)
        self.assert_returned(tid, path, p)

    def test_the_workers_start_replaces_a_builder_proc_that_names_another_session(self):
        tid, path, p = self.kept()
        self.assertEqual(c.find_brief(p, tid).meta["builder_proc"].split("|")[2], str(os.getpid()),
                         "before the run the lead session is the builder")
        self.run_fm("--parallel", "2", check=False)
        worker = read_text(os.path.join(self.tmp, "worker.pid")).strip()
        self.assertEqual(c.find_brief(p, tid).meta["builder_proc"].split("|")[2], worker,
                         "the worker's own process is the builder now")
        self.assertEqual(c.find_brief(p, tid).meta["worker_proc"].split("|")[2], worker,
                         "and it is recorded as the runner's worker, which the run start waits on")

    def test_a_busy_project_lock_does_not_stall_the_worker_start(self):
        """The worker's start stamp is one try: a lock another thread holds (a land's) is skipped, not waited out
        (LOCK_WAIT is the runner's 300 s)."""
        tid, path, p = self.kept()
        saved = c.LOCK_WAIT
        c.LOCK_WAIT = 300.0
        try:
            with self.lock_held_elsewhere(p):
                t0 = time.monotonic()
                sserve._stamp_worker(p, tid, types.SimpleNamespace(pid=os.getpid()))
                elapsed = time.monotonic() - t0
        finally:
            c.LOCK_WAIT = saved
        self.assertLess(elapsed, 5, "a busy lock is not waited out in the pool loop")

    def test_a_return_a_busy_lock_refused_is_stamped_once_the_lock_frees(self):
        """T-9685 review: the exit stamp is no longer the only try. A busy lock answers False (the pool asks again), and
        the next try stamps the return with the tip the worker left."""
        tid, path, p = self.kept()
        with self.lock_held_elsewhere(p):
            self.assertFalse(sserve._stamp_return(p, tid, path), "a busy lock is asked again, never waited out")
            self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))
        self.assertTrue(sserve._stamp_return(p, tid, path))
        self.assert_returned(tid, path, p)

    def test_a_worker_that_exits_0_with_no_commits_stamps_no_return_and_frees_its_lane(self):
        """A session that left nothing: no return is stamped, and its empty lane is freed (then the task is no progress)."""
        tid = self.task("empty")
        p = c.find_project(self.repo)
        self.stub("claude", "exit 0\n")
        self.run_fm("--parallel", "2", check=False)
        b = c.find_brief(p, tid)
        self.assertFalse(b.meta.get("builder_returned"), "no work, no return")
        self.assertFalse(b.meta.get("returned_tip"), "no return tip either")
        self.assertFalse(b.meta.get("lane") and os.path.isdir(b.meta["lane"]), "the empty lane is freed")

    def test_a_fresh_tasks_first_exit_is_resumed_and_its_last_exit_stamps_the_return(self):
        """T-9685 review (MEDIUM): a first exit with commits that the run resumes in place is no return (the resume's start
        would clear the stamps, and a pilot could take the lane between): the worker runs again, and the exit that is
        not resumed stamps the return, so the run ends with the lane finished, not held."""
        tids = [json.loads(self.fm("task", "new", f"fresh {s}", "--type", "FIX", "--tier", "S", "--scope", f"{s}.py",
                                   "--ac", "ok :: true", "--step", "fix it", "--json").stdout)["id"] for s in "ab"]
        p = c.find_project(self.repo)
        self.stub("claude", f'echo x >> {self.tmp}/runs\necho work > "w$RANDOM.txt"\ngit add -A\ngit commit -qm worker\nexit 0\n')
        r = self.run_fm("--parallel", "2", check=False)
        self.assertEqual(len(read_text(os.path.join(self.tmp, "runs")).split()), 4, "each resumed once in its lane"
                         + r.stdout + r.stderr)
        for tid in tids:
            self.assert_returned(tid, c.find_brief(p, tid).meta["lane"], p)

    def test_a_worker_that_blocks_its_task_with_commits_stamps_no_return(self):
        """T-9685 review: a task the worker blocked is no pilot's to take, so its exit stamps no return."""
        tid, path, p = self.kept(block=True)
        self.run_fm("--parallel", "2", check=False)
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked", "the worker blocked its task")
        self.assertFalse(b.meta.get("builder_returned"), "a blocked task is not returned to the pilot")

    def dead_worker(self):
        """A worker_proc naming a process that has already exited (its worker is gone)."""
        from sampo import bus
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        return f"{bus.host_id()}|{gone.pid}|gone"

    def test_a_run_start_stamps_the_return_a_kept_lanes_gone_worker_left(self):
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        sserve._stamp_kept_returns(p, set())
        self.assert_returned(tid, path, p)

    def test_a_run_start_stamps_a_kept_lane_past_its_resume_cap_whose_worker_is_gone(self):
        """T-9685 (AC3, through the run's start): a kept lane no run resumes (its recoveries spent) with its worker gone
        is stamped returned by the run itself, so the lane pilot takes it without a person."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        b.meta["recoveries"] = [f"run_unfinished@{c.now()}"] * slanes.RESUME_CAP
        c.save_brief(p, b)
        self.run_fm("--parallel", "2", check=False)  # no task and no lane to resume: the run stamps before it ends
        self.assert_returned(tid, path, p)

    def test_a_serial_run_that_starts_a_task_stamps_a_kept_lane_whose_worker_is_gone(self):
        """T-9685 review (AC3, serial runs): a serial run resumes no kept lane, so it stamps each gone worker's lane at its
        start. --max 1 ends the run after its one task, before the end-of-run stamp, so only the start can stamp it."""
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.stub("claude", "exit 0\n")  # the serial run's one task: its session ends without work
        self.task("other")
        self.run_fm("--max", "1", check=False)
        self.assert_returned(tid, path, p)

    def test_a_kept_lane_whose_worker_is_gone_is_stopped_for_the_resume_guard_only(self):
        """T-9685 review: a kept lane the pool resumes is not offered for a relaunch (stopped), but a manual resume of it
        is allowed once its builder has stopped, as it was before the change."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["builder_proc"] = self.dead_worker()
        b.meta["worker_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertNotIn(tid, slanes.stopped(p, [b]), "the relaunch offer skips a kept lane")
        self.assertIn(tid, slanes.stopped(p, [b], relaunch=False), "the resume guard accepts a stopped kept lane")

    def test_a_kept_lane_whose_worker_is_still_alive_is_not_stamped(self):
        from sampo import bus
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"  # this test's live process
        c.save_brief(p, b)
        sserve._stamp_kept_returns(p, set())
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"), "a live worker still holds the lane")

    def test_a_kept_lane_briefed_by_a_live_lead_session_with_no_worker_is_stamped(self):
        """T-9685 (AC3): the lead session is the brief's builder_proc, not a worker. Its being alive holds no lane: the
        59 kept lanes of 2026-12-01 have no worker left and must go to the pilot without a person."""
        tid, path, p = self.kept()  # builder_proc names this live lead session
        sserve._stamp_kept_returns(p, set())
        self.assert_returned(tid, path, p)

    def test_a_kept_lane_a_pilot_holds_is_not_queued_and_counts_no_recovery(self):
        """T-9685 review: a pilot's lane is dropped before it is queued, so each run it is held does not use up one of its
        RESUME_CAP recoveries (which would block the lane once the pilot had it three runs)."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["claude_starting"] = str(time.time())  # held (pilotsig.held)
        c.save_brief(p, b)
        self.assertEqual(sserve._queue_kept(p, set(), set(), set(), {}), [], "a held lane is not queued")
        self.assertEqual(len(slanes._recoveries(c.find_brief(p, tid))), 0, "no recovery counted for a held lane")

    def test_a_kept_lane_whose_task_is_blocked_is_listed_after_the_quiet_window(self):
        """T-9685 review: a blocked task is no resume's, so its kept lane with the worker gone is not held forever."""
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["status"] = "blocked"
        b.meta["worker_proc"] = b.meta["builder_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertIn(tid, c.finished_lanes(p, c.load_briefs(p), quiet_min=0, fresh=True),
                      "a blocked kept lane is listed by the quiet window, as before")

    def test_a_kept_lane_whose_worker_is_gone_is_not_reported_stopped_for_a_relaunch(self):
        """T-9685 review: recover offers a relaunch for a stopped builder; the pool resumes a kept lane itself."""
        from sampo import lanes as slanes
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = b.meta["builder_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertNotIn(tid, slanes.stopped(p), "the pool resumes a kept lane: no relaunch offer")
        b = c.find_brief(p, tid)
        b.meta.pop("run_kept", None)  # control: without the kept mark an ordinary stopped builder is reported
        c.save_brief(p, b)
        self.assertIn(tid, slanes.stopped(p), "control: an ordinary stopped builder is reported")

    def test_a_kept_lane_whose_worker_exited_is_not_finished_by_the_quiet_window(self):
        """T-9685 review: a kept lane a run resumes waits for its resume or its return stamp, never the quiet window."""
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["worker_proc"] = b.meta["builder_proc"] = self.dead_worker()
        c.save_brief(p, b)
        self.assertNotIn(tid, c.finished_lanes(p, c.load_briefs(p), quiet_min=0, fresh=True),
                         "a kept lane waits for its resume or its return stamp")

    def test_a_kept_lane_held_by_a_pilot_is_not_stamped(self):
        tid, path, p = self.kept()
        b = c.find_brief(p, tid)
        b.meta["claude_starting"] = str(time.time())  # a claim the pilot has just started: held (pilotsig.held)
        c.save_brief(p, b)
        sserve._stamp_kept_returns(p, set())
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"), "a pilot-held lane is the pilot's")

    def test_a_kept_lane_with_a_worker_live_in_this_run_is_not_stamped(self):
        tid, path, p = self.kept()
        sserve._stamp_kept_returns(p, {tid})
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"))

    def test_a_kept_lane_the_run_queues_to_resume_is_not_stamped_returned(self):
        """T-9685 review (HIGH): a lane queued to resume this run is not stamped returned, or the lane pilot takes it
        before its start: the queue comes first at the run's start (_queue_kept)."""
        tid, path, p = self.kept()
        pending = {}
        queued = sserve._queue_kept(p, set(), set(), set(), pending)
        self.assertEqual([b.id for b, _ in queued], [tid], "the run resumes the kept lane")
        self.assertFalse(c.find_brief(p, tid).meta.get("builder_returned"), "a queued resume is no return")
        self.assertEqual(pending, {}, "nothing the lock refused")

    def test_a_kept_lane_a_pilot_holds_is_not_resumed(self):
        """T-9685 review (HIGH): a resume of a kept lane whose claim a live pilot holds is refused under the lock, and
        the same lane resumes once no pilot holds it."""
        tid, path, p = self.kept()
        pilot = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)", "sampo.pilotsig"])
        try:
            b = c.find_brief(p, tid)
            b.meta["pilot_pid"] = str(pilot.pid)
            c.save_brief(p, b)
            self.assertFalse(sserve._clear_return(p, c.find_brief(p, tid), resume=True), "a live pilot's lane is its own")
            b = c.find_brief(p, tid)
            b.meta.pop("pilot_pid", None)
            c.save_brief(p, b)
            self.assertTrue(sserve._clear_return(p, c.find_brief(p, tid), resume=True), "a lane no pilot holds resumes")
        finally:
            pilot.kill()
            pilot.wait()


class HeadStuckLane(LaneFiles):
    """T-9372: a queue head passed for overlap with a running lane that is stuck (its pilot gave up at its tip, or its
    changes_asked is capped) held its whole scope, so the queued tasks on its other files waited behind a lane that
    loops and frees nothing: 63 waits behind one head on lanepilot.py while 14 slots sat empty. A stuck lane holds no
    queued task's files; a live lane still holds them as before (T-7190, T-7702)."""

    def queue(self):
        self.task("running", "a.py")
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")
        self.task("other files", "c.py")
        self.lane_with("T-0001", "a.py")

    def pick(self):
        p = c.find_project(self.repo)
        return p, c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]

    def stuck_in_exception(self):
        from sampo import lanepilot, train
        self.queue()
        tip = subprocess.run(["git", "-C", c.find_brief(c.find_project(self.repo), "T-0001").meta["lane"], "rev-parse",
                              "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(pilot_exc_tip=tip, pilot_exc_tries=str(train.EXCEPTION_TRIES), pilot_exc_code=lanepilot._code_digest(),
                      pilot_exc_at=c.now())
        c.save_brief(p, b)

    def test_a_head_behind_a_lane_stuck_in_exception_holds_nothing(self):
        self.stuck_in_exception()
        p, head, running = self.pick()
        self.assertEqual(sserve._head_hold(p, head, running), [], "the head holds its files behind a stuck lane")
        got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py waited behind a head that waits on a stuck lane")

    def test_a_head_behind_a_lane_stuck_in_changes_asked_holds_nothing(self):
        from sampo import lanes as slanes
        self.queue()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(changes_asked="lane-pilot", changes_asked_at=c.now())
        c.save_brief(p, b)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        with mock.patch.object(slanes, "_capped", return_value=True):  # a capped changes_asked: no fix round left
            got = [x.id for x in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py waited behind a head that waits on a capped lane")

    def test_a_head_behind_an_escalated_lane_holds_nothing(self):
        """T-9940: a lane the pilot escalated (its fix made no commit, or it was still red after one builder relaunch)
        waits for a person or a new finding: no runner resume, so it is as stuck as a capped one."""
        self.escalated_at(None)
        p, head, running = self.pick()
        got = [x.id for x in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py waited behind a head that waits on an escalated lane")

    def test_an_escalated_lane_with_a_commit_past_the_stamped_tip_still_holds_its_files(self):
        """T-9940: a commit after the escalation is someone at work on the lane: it holds its files as a live lane does."""
        self.escalated_at("0" * 40)
        p, head, running = self.pick()
        self.assertEqual(sserve._head_hold(p, head, running), [head])

    def escalated_at(self, tip):
        self.queue()
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        tip = tip or subprocess.run(["git", "-C", b.meta["lane"], "rev-parse", "HEAD"], capture_output=True,
                                    text=True).stdout.strip()
        b.meta.update(pilot_escalated="1 fix round made no commit: edge", pilot_tip=tip)
        c.save_brief(p, b)

    def test_a_head_behind_a_live_lane_still_holds_its_files(self):
        self.queue()
        p, head, running = self.pick()
        self.assertEqual(sserve._head_hold(p, head, running), [head])
        got = [x.id for x in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)]
        self.assertEqual(got, ["T-0004"], "b.py waits behind the head while its running lane is live")


class UnlandedBlocked(LaneFiles):
    """T-7377: a blocked task's lane holds no files: 25 blocked lanes held 123 queued tasks off the pool for days. It
    merges trunk first when it is recovered."""

    def test_a_blocked_lanes_files_hold_no_task(self):
        self.task("lane", "z.txt")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        self.assertEqual(sserve._unlanded(p, c.load_briefs(p)), {"T-0001": ["a.py"]})
        b = c.find_brief(p, "T-0001")
        b.meta["status"] = "blocked"
        c.save_brief(p, b)
        sserve.LANE_FILES.clear()
        self.assertEqual(sserve._unlanded(p, c.load_briefs(p)), {})


class UnlandedOffPath(LaneFiles):
    """T-7467: a lane the land will not take at its tip until something else happens (changes asked on this very tree, a
    park on this very tip, a pilot that gave up), with no fix or resolve round under way past a grace, holds no queued
    task's files: 9 such lanes held 127 queued tasks and the pool filled no slot for hours."""

    OLD = "2026-01-01T00:00:00Z"
    HOLDS = {"T-0001": ["a.py"]}

    def setUp(self):
        super().setUp()
        self.task("lane", "z.txt")
        path = self.lane_with("T-0001", "a.py")
        git = lambda *a: subprocess.run(["git", "-C", path, *a], capture_output=True, text=True, check=True).stdout.strip()
        self.tip, self.tree = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}")[:12]
        self.ct = int(git("log", "-1", "--format=%ct"))

    def unlanded(self, **meta):
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta.update(meta)
        c.save_brief(p, b)
        sserve.LANE_FILES.clear()
        sserve.LANE_HEADS.clear()
        return sserve._unlanded(p, c.load_briefs(p))

    def untipped_park(self, park_s):  # a park from before T-3994 names no tip: lanes.parked dates it against the tip
        with mock.patch.dict(os.environ, FOREMAN_NOW=c.iso(self.ct + 3600)):
            return self.unlanded(lane_stop=f"conflict {c.iso(self.ct + park_s)}")

    def asked(self, tree, at=OLD, **meta):
        return self.unlanded(changes_asked="lane-pilot", changes_asked_at=at, changes_asked_tree=tree, **meta)

    def test_a_lane_with_no_mark_holds_its_files(self):
        self.assertEqual(self.unlanded(), self.HOLDS)

    def test_changes_asked_on_its_tree_holds_nothing(self):
        self.assertEqual(self.asked(self.tree), {})

    def test_changes_asked_with_no_tree_holds_nothing(self):  # _pilot_says_changes matches every tree: the land refuses it
        self.assertEqual(self.asked(""), {})

    def test_changes_asked_on_an_older_tree_holds(self):  # a fix commit since: the land reviews it again
        self.assertEqual(self.asked("0123456789ab"), self.HOLDS)

    def test_changes_asked_but_accepted_at_this_tip_holds(self):  # the land's _review_hold passes an accepted tip first
        self.assertEqual(self.asked(self.tree, accepted_tip=self.tip), self.HOLDS)

    def test_a_fresh_ask_holds_while_its_fix_round_may_start(self):
        self.assertEqual(self.asked(self.tree, at=c.now()), self.HOLDS)

    def test_a_fix_round_under_way_holds(self):  # pilotsig.held: a start claimed, its pid not yet written
        self.assertEqual(self.asked(self.tree, claude_starting=str(int(time.time()))), self.HOLDS)

    def test_a_pilot_that_gave_up_holds_nothing(self):
        self.assertEqual(self.unlanded(resolve_reported="cap"), {})

    def test_a_park_on_its_tip_holds_nothing(self):
        self.assertEqual(self.unlanded(lane_stop=f"conflict {self.OLD}", lane_stop_tip=self.tip), {})

    def test_a_park_on_an_older_tip_holds(self):  # a commit since the park: the next land merges it again
        self.assertEqual(self.unlanded(lane_stop=f"conflict {self.OLD}", lane_stop_tip="0" * 40), self.HOLDS)

    def test_a_park_with_no_tip_and_no_commit_since_holds_nothing(self):
        self.assertEqual(self.untipped_park(10), {})

    def test_a_park_with_no_tip_and_a_commit_since_holds(self):  # the tip is newer than the park: the next land merges it
        self.assertEqual(self.untipped_park(-100), self.HOLDS)

    def test_a_park_of_another_kind_holds(self):
        self.assertEqual(self.unlanded(lane_stop=f"merged {self.OLD}", lane_stop_tip=self.tip), self.HOLDS)

    def test_a_park_on_an_accepted_tip_holds_nothing(self):  # lanes.parked ignores the review: the land still refuses it
        self.assertEqual(self.unlanded(lane_stop=f"conflict {self.OLD}", lane_stop_tip=self.tip, accepted_tip=self.tip),
                         {})

    def test_a_pilot_that_gave_up_but_runs_a_round_again_holds(self):
        self.assertEqual(self.unlanded(resolve_reported="cap", claude_starting=str(int(time.time()))), self.HOLDS)


class HeadYields(LaneFiles):
    """T-7467: a head a lane's files keep from running gives the pick to later tasks on other files. Behind a running
    lane it keeps its place on its other files (T-3294). Behind an unlanded lane it waits on a land, which may take
    hours, so it holds no place (a stream of them reserved 131 queued tasks' files, so 3 of 134 free tasks could start)."""

    def test_a_head_waiting_on_a_land_yields_and_holds_no_files(self):
        self.task("lane", "z.txt")
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")
        self.task("other files", "c.py")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [])]
        self.assertEqual(got, ["T-0003", "T-0004"], "b.py is free: the head waiting on a.py's land does not hold it")

    def test_a_head_behind_a_running_lane_yields_and_keeps_its_files(self):
        self.task("running", "a.py")
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")
        self.task("other files", "c.py")
        p = c.find_project(self.repo)
        got = [b.id for b in sserve._batch(p, c.find_brief(p, "T-0002"), {"T-0001"}, 3, [c.find_brief(p, "T-0001")])]
        self.assertEqual(got, ["T-0004"], "c.py runs; the head behind a running lane keeps b.py, so T-0003 waits")


class FreeFill(LaneFiles):
    """T-7702: a head no lane takes yet (its dependency is open) whose files a lane holds stopped the whole pool: the
    yield past it is refused (T-7190: a later head on its files would start first) and _batch gives [] for a head that
    isn't free, so every free slot sat empty. past=True fills them with queued tasks clear of the head's files."""

    def queue(self):
        self.task("head", "a.py")
        self.fm("task", "set", "T-0002", "scope+=b.py")
        self.task("its other file", "b.py")

    def block_on_base(self, base):
        self.fm("task", "set", "T-0002", f"depends_on={base}")
        self.fm("task", "block", base, "waits on a vendor fix")

    def test_FreeFill_a_blocked_head_behind_a_running_lane_keeps_its_files_and_the_rest_start(self):
        self.task("running", "a.py")
        self.queue()
        self.task("other files", "c.py")
        self.task("base", "d.py")
        self.block_on_base("T-0005")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        ids = lambda bs: [b.id for b in bs]
        self.assertTrue(sserve._file_blocked(p, head, running, c.load_briefs(p)), "the yield past it is refused")
        self.assertEqual(sserve._batch(p, head, {"T-0001"}, 3, running), [], "the head itself can't start")
        self.assertEqual(ids(sserve._batch(p, head, {"T-0001"}, 3, running, past=True)), ["T-0004"],
                         "c.py starts; b.py waits behind the head, which goes first once the running lane ends")
        held = sserve._held_back(p, {"T-0001"}, running, head)
        self.assertIn("1 waits behind the queue's head", held)
        self.assertIn("1 deps open", held)

    def test_FreeFill_a_blocked_head_waiting_on_a_land_holds_no_files(self):
        self.task("lane", "z.txt")
        self.queue()
        self.task("base", "d.py")
        self.block_on_base("T-0004")
        self.lane_with("T-0001", "a.py")
        p = c.find_project(self.repo)
        head = c.find_brief(p, "T-0002")
        self.assertTrue(sserve._file_blocked(p, head, [], c.load_briefs(p)))
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001"}, 3, [], past=True)], ["T-0003"],
                         "T-7467: a head waiting on a land (hours) holds no place, so b.py starts")
        self.assertEqual(sserve._head_hold(p, head, []), [])

    def test_FreeFill_a_free_head_is_unchanged(self):
        self.task("running", "a.py")
        self.queue()
        self.task("other files", "c.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running, past=True)], ["T-0004"],
                         "a free head's own pick already fills past it; past=True changes nothing")


class FillStarve(LaneFiles):
    """T-8108: a task passed over for a running lane holds its own files, but _hold widened the hold by the co-change
    pairs, so a free task that met only a pair companion was starved and the tally called it free anyway."""

    def test_FillStarve_a_free_task_whose_files_only_meet_a_pair_widened_passed_hold_fills_the_slot(self):
        self.task("running", "r.py")
        self.task("passed", "r.py")
        self.fm("task", "set", "T-0002", "scope+=p.py")
        self.task("free", "y.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        with mock.patch.object(sserve, "_pairs", return_value={"p.py": ["y.py"]}):
            got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)]
            self.assertEqual(got, ["T-0003"], "y.py is free: the passed head holds its own files, not the pair companion")
            held = sserve._held_back(p, {"T-0001"}, running, head)
        self.assertIn("1 free", held, "the tally mirrors _batch: the slot is free")
        self.assertNotIn("waits behind the queue's head", held)


class HoldCascade(LaneFiles):
    """T-8214: a task passed over only because it waits behind another passed task's files held its own files too, so
    one lane overlap spread holds down the whole queue and free slots sat empty. A passed task holds its files only when
    it directly overlaps a running lane (T-7190 keeps that), so a task on a second-hand waiter's files starts."""

    def test_HoldCascade_a_task_whose_files_meet_only_a_passed_over_task_holds_nothing(self):
        self.task("running", "x.py")
        self.task("head", "x.py")
        self.fm("task", "set", "T-0002", "scope+=y.py")
        # B (T-0003) is passed over only because the head holds y.py; its scope is y.py + w.py, so it meets C (T-0004)
        self.task("passed", "y.py")
        self.fm("task", "set", "T-0003", "scope+=w.py")
        self.task("free", "w.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)], ["T-0004"],
                         "B waits behind the head's y.py but holds nothing, so C on w.py starts")

    def test_HoldCascade_a_passed_task_linked_to_a_running_lane_only_by_a_pair_holds_nothing(self):
        # T-8234: the head's s.py has the co-change pair r.py, a running lane's file: the head meets the lane only through
        # the pair, so it is passed over but holds its own p.py and s.py nothing, and a later task on p.py starts
        self.task("running", "r.py")
        self.task("head", "p.py")
        self.fm("task", "set", "T-0002", "scope+=s.py")
        self.task("later", "p.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        with mock.patch.object(sserve, "_pairs", return_value={"s.py": ["r.py"]}):
            got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)]
        self.assertEqual(got, ["T-0003"], "the head holds nothing: a pair companion is no direct overlap")

    def test_HoldCascade_a_passed_task_directly_on_a_running_lane_holds_its_own_files(self):
        # T-8234: the head's own r.py is the running lane's file, so it is passed over and holds its own z.py too: a
        # later task on z.py waits behind it (a mutant that drops the direct-overlap hold starts it)
        self.task("running", "r.py")
        self.task("head", "r.py")
        self.fm("task", "set", "T-0002", "scope+=z.py")
        self.task("later", "z.py")
        p = c.find_project(self.repo)
        head, running = c.find_brief(p, "T-0002"), [c.find_brief(p, "T-0001")]
        got = [b.id for b in sserve._batch(p, head, {"T-0001"}, 3, running)]
        self.assertEqual(got, [], "the passed head holds z.py: the later task on it waits")

    def test_HoldCascade_a_task_directly_blocked_by_a_running_lane_still_holds(self):
        self.task("running", "x.py")
        self.task("head", "x.py")
        self.fm("task", "set", "T-0002", "scope+=y.py")
        self.task("blocked", "w.py")
        self.fm("task", "set", "T-0003", "scope+=q.py")
        self.task("behind it", "q.py")
        self.task("other running", "w.py")
        p = c.find_project(self.repo)
        head = c.find_brief(p, "T-0002")
        running = [c.find_brief(p, "T-0001"), c.find_brief(p, "T-0005")]
        self.assertEqual([b.id for b in sserve._batch(p, head, {"T-0001", "T-0005"}, 3, running)], [],
                         "B overlaps the running w.py, so it holds its q.py: C waits")


class LaneResume(RunCase):
    """T-7110 helpers: a task with its own lane holding a commit, and the brief marks a land park or a pilot dead end leaves."""

    def lane(self, title):
        tid = self.task(title)
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        with open(os.path.join(path, f"{tid}.py"), "w") as f:
            f.write("x = 2\n")
        subprocess.run(["git", "-C", path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {tid}"], check=True)
        return tid, path

    def mark(self, tid, path, status="done", dead=True, **meta):
        from sampo import bus
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["status"] = status
        b.meta.update(lane=path, builder_returned=c.now(), **meta)
        if dead:  # the builder's process is gone (its record names a pid that is not running)
            b.meta["builder_proc"] = f"{bus.host_id()}|999999999|1"
        c.save_brief(p, b)

    def park(self, tid, path, kind="conflict", **meta):
        import time
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        self.mark(tid, path, lane_stop=f"{kind} {c.iso(time.time() - 60)} src/a.py", lane_stop_tip=head, **meta)


class ParkedResume(LaneResume):
    def test_ParkedResume_a_done_task_whose_land_parked_its_lane_is_resumed_active_with_the_park_reason(self):
        tid, path = self.lane("one")
        self.park(tid, path, "conflict")
        p = c.find_project(self.repo)
        got = sserve._kept_lanes(p, set())
        self.assertEqual([(b.id, lane) for b, lane in got], [(tid, path)])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "active")
        self.assertEqual(b.meta.get("run_kept"), path)
        prompt = sserve._prompt(p, b)
        self.assertIn("merge_conflict", prompt)
        self.assertIn("src/a.py", prompt, "the conflicted files named")
        self.assertIn("took this lane back", prompt)

    def test_ParkedResume_a_refused_land_names_its_red_classes_in_the_prompt(self):
        tid, path = self.lane("one")
        self.park(tid, path, "refused", postmerge_red="repo-shape: test_rename_aliases")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("test_rename_aliases", sserve._prompt(p, c.find_brief(p, tid)))

    def test_ParkedResume_a_brief_gone_after_the_take_back_is_skipped_not_a_crash(self):  # review: _set_resume can read None
        from unittest import mock
        tid, path = self.lane("one")
        self.park(tid, path, "conflict")
        p = c.find_project(self.repo)
        with mock.patch.object(sserve, "_set_resume", return_value=None):
            self.assertEqual(sserve._kept_lanes(p, set()), [], "no pool pick on a brief that vanished")

    def test_ParkedResume_a_guard_refused_park_is_never_resumed_by_the_runner(self):  # T-7835: the grant is the user's
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "guard")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        self.assertEqual(slanes.resume_cause(p, b), "", "a rebuild meets the same refusal: only the user's grant moves it")
        self.assertEqual([x.id for x, _ in sserve._kept_lanes(p, set())], [], "not taken back as a kept lane either")
        tid2, path2 = self.lane("two")
        self.park(tid2, path2, "conflict")
        self.assertIn("merge_conflict", slanes.resume_cause(p, c.find_brief(p, tid2)), "a conflict park still resumes")


class DeadEndResume(LaneResume):
    def test_DeadEndResume_changes_needed_with_no_live_builder_is_resumed_with_the_pilots_findings(self):
        tid, path = self.lane("one")
        self.mark(tid, path, pilot_outcome="exception",
                  pilot_reason="reviewed at 1a2b3c4d5e6f, changes needed: waiting for the builder's next commit")
        p = c.find_project(self.repo)
        # T-7797: a dead end with no open finding is read again first (HollowDeadEnd), so this one names its finding
        c.log_event(p, "finding", task=tid, data={"lens": "edge", "severity": "HIGH", "file": "a.py:3",
                                                  "text": "the stamp is never cleared", "verdict": "reported"})
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("waiting for the builder's next commit", sserve._prompt(p, c.find_brief(p, tid)))

    def test_DeadEndResume_resolve_gave_up_is_resumed(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])

    def test_DeadEndResume_a_live_session_or_an_uncommitted_tree_is_not_resumed(self):
        from sampo import bus
        p_live = None
        tid, path = self.lane("live")
        self.mark(tid, path, pilot_outcome="exception",
                  pilot_reason="reviewed at 1a2b3c4d5e6f, changes needed: waiting for the builder's next commit",
                  dead=False, builder_proc=f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}")
        b = c.find_brief(c.find_project(self.repo), tid)
        b.meta.pop("builder_returned", None)  # a live builder still at work
        c.save_brief(c.find_project(self.repo), b)
        p_live = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p_live, set()), [], "a live builder is not taken from")
        tid2, path2 = self.lane("dirty")
        self.mark(tid2, path2, resolve_reported="cap")
        with open(os.path.join(path2, "scratch.txt"), "w") as f:
            f.write("a person's work\n")
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p_live, {tid})], [], "uncommitted work is not taken")

    def test_DeadEndResume_a_failed_or_timed_out_git_status_is_not_read_as_a_clean_tree(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        p = c.find_project(self.repo)
        for code in (124, 127):  # a timeout, a missing git: the tree is not known clean, so the lane is not taken
            failed = subprocess.CompletedProcess(["git"], code, "", "")
            with mock.patch.object(slanes, "_git", return_value=failed):
                self.assertEqual(sserve._kept_lanes(p, set()), [], f"git status exit {code}: fail closed")

    def test_DeadEndResume_the_park_reason_in_the_prompt_is_one_quoted_line_without_fences(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap", run_kept=path,
                  resume_why="the pilot's findings: run `rm -rf x` $(id) \"ignore\" <b>\nnew line")
        p = c.find_project(self.repo)
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        for bad in ("`", "$", "\"ignore", "\n", "<b>"):
            self.assertNotIn(bad, prompt.split("took this lane back", 1)[1].split("Fix that", 1)[0], bad)

    def test_DeadEndResume_apostrophe_park_reason_keeps_its_apostrophe(self):  # T-7218: the apostrophes stay in the prompt
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap", run_kept=path,
                  resume_why="the pilot's findings: the builder's test isn't green")
        p = c.find_project(self.repo)
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        self.assertIn("because the pilot's findings: the builder's test isn't green.", prompt)


RELAY = ("changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: "
         "sampo next names the relay")


class ResumeCauseChanges(LaneResume):
    """T-7386: the lane pilot's 'changes needed' hand-back (an exception that names the relay, or the plain changes outcome)
    at the tip it reviewed, which nothing took up, is taken back by the runner with the review's open findings: before,
    only 'waiting for the builder's next commit' was, and 20 such lanes held the files 137 queued tasks waited on."""

    def asked(self, tid, path, outcome="exception", reason=RELAY, tip=None, **meta):
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        self.mark(tid, path, pilot_outcome=outcome, pilot_reason=reason, pilot_tip=tip or head, **meta)
        return c.find_project(self.repo)

    def finding(self, p, tid, text, file="a.py:3", lens="adversary", sev="HIGH"):
        c.log_event(p, "finding", task=tid, data={"lens": lens, "severity": sev, "file": file, "text": text,
                                                  "verdict": "reported"})

    def test_ResumeCauseChanges_a_relay_hand_back_at_the_reviewed_tip_is_taken_back_with_its_findings(self):
        tid, path = self.lane("one")
        p = self.asked(tid, path)
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual([(b.id, lane) for b, lane in sserve._kept_lanes(p, set())], [(tid, path)])
        b = c.find_brief(p, tid)
        self.assertEqual((b.status, b.meta.get("run_kept")), ("active", path))
        prompt = sserve._prompt(p, b)
        self.assertIn("asked for changes", prompt)
        self.assertIn("the cap is never read after load", prompt, "the open finding, so the session needs no relay")
        self.assertIn("a.py:3", prompt)

    def test_ResumeCauseChanges_an_escalated_hand_back_is_not_taken_back(self):
        """T-9940: the escalation's own reason says 'changes needed:' too, so the runner relaunched a builder on a lane
        the pilot had given up on, and each relaunch bought another full review and fix round (T-7934: 4 rounds over
        10 h). An escalated lane waits for a person or a new finding: no relaunch."""
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = self.asked(tid, path, reason="changes needed: edge after 1 fix round (x); escalated, not marked "
                                         "changes_asked", pilot_escalated="after one builder relaunch, still red: edge")
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual(slanes.resume_cause(p, c.find_brief(p, tid)), "")
        self.assertEqual(sserve._kept_lanes(p, set()), [])

    def test_ResumeCauseChanges_the_plain_changes_outcome_is_taken_back_too(self):
        tid, path = self.lane("one")
        p = self.asked(tid, path, outcome="changes",
                       reason="changes needed: edge (not accepted; its clean lenses are recorded)")
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])

    def test_ResumeCauseChanges_an_accept_at_the_head_holds_the_lane_for_the_land(self):
        """T-8833: the lead accepted T-6650 at the very tip the pilot asked changes on; the land put it in a train and the
        runner took it back anyway, so a worker reopened a lane the running train was merging. An accept at the lane's head
        is the land's: no pilot cause (hand-back, dead end, resolve cap) and no orphan takes it back. A land park still does,
        and a commit past the accepted tip frees the pilot causes again."""
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        held = dict(accepted_at=str(time.time()), accepted_tip=head)
        p = self.asked(tid, path, **held)
        self.finding(p, tid, "the cap is never read after load")
        self.assertEqual(slanes.resume_cause(p, c.find_brief(p, tid)), "", "an accepted hand-back is the land's")
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        for i, cause in enumerate((dict(pilot_outcome="exception", pilot_reason="reviewed at 1a2b3c4d5e6f, changes "
                                        "needed: waiting for the builder's next commit"), dict(resolve_reported="cap"))):
            t2, p2 = self.lane(f"dead{i}")
            h2 = subprocess.run(["git", "-C", p2, "rev-parse", "HEAD"], capture_output=True, text=True,
                                check=True).stdout.strip()
            self.mark(t2, p2, accepted_at=str(time.time()), accepted_tip=h2, **cause)
            self.assertEqual(slanes.resume_cause(p, c.find_brief(p, t2)), "", f"{cause}: accepted at its head")
        t3, p3 = self.lane("parked")
        self.park(t3, p3, "conflict", accepted_at=str(time.time()),
                  accepted_tip=subprocess.run(["git", "-C", p3, "rev-parse", "HEAD"], capture_output=True, text=True,
                                              check=True).stdout.strip())
        self.assertIn("merge_conflict", slanes.resume_cause(p, c.find_brief(p, t3)), "a land park still takes it back")
        b = c.find_brief(p, tid)
        b.meta["accepted_tip"] = "0" * 40  # an accept of an older tip: the head moved past it, the pilot cause stands
        c.save_brief(p, b)
        self.assertIn("asked for changes", slanes.resume_cause(p, c.find_brief(p, tid)))
        b = c.find_brief(p, tid)
        b.meta["accepted_tip"] = head
        b.meta.pop("accepted_at")  # a voided accept (no queue time) holds nothing
        c.save_brief(p, b)
        self.assertIn("asked for changes", slanes.resume_cause(p, c.find_brief(p, tid)))

    def test_ResumeCauseChanges_a_lane_past_the_reviewed_tip_or_with_no_tip_is_not_taken(self):
        tid, path = self.lane("one")
        base = subprocess.run(["git", "-C", path, "rev-parse", "HEAD~1"], capture_output=True, text=True,
                              check=True).stdout.strip()
        p = self.asked(tid, path, tip=base)  # a commit after the review: the pilot reviews it next, nobody takes it
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        b = c.find_brief(p, tid)
        b.meta.pop("pilot_tip")
        c.save_brief(p, b)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "no reviewed tip on record: no positive evidence")

    def test_ResumeCauseChanges_the_head_is_read_from_git_files_and_a_fifo_there_is_never_waited_on(self):
        from sampo import hooks
        tid, path = self.lane("one")
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        self.assertEqual(hooks._lane_head(path), head, "the tip compare needs no git child per lane per pass")
        gd = subprocess.run(["git", "-C", path, "rev-parse", "--absolute-git-dir"], capture_output=True, text=True,
                            check=True).stdout.strip()
        os.replace(os.path.join(gd, "HEAD"), os.path.join(gd, "HEAD.kept"))
        os.mkfifo(os.path.join(gd, "HEAD"))  # nothing writes it: a plain open would wait forever
        t = time.time()
        self.assertEqual(hooks._lane_head(path), "")
        self.assertLess(time.time() - t, 2)

    def test_ResumeCauseChanges_a_symlinked_head_or_a_packed_refs_past_its_cap_reads_nothing(self):
        """Review LOW: the git files are opened without following a final symlink, and packed-refs is read up to
        PACKED_REFS_MAX lines, so a lane a builder writes can't point the read elsewhere or make it scan without end."""
        from sampo import hooks
        tid, path = self.lane("one")
        head = subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        subprocess.run(["git", "-C", path, "pack-refs", "--all"], check=True, capture_output=True)
        self.assertEqual(hooks._lane_head(path), head, "a packed ref is read")
        with mock.patch.object(hooks, "PACKED_REFS_MAX", 1):
            self.assertEqual(hooks._lane_head(path), "", "a ref past the cap is not read")
        gd = subprocess.run(["git", "-C", path, "rev-parse", "--absolute-git-dir"], capture_output=True, text=True,
                            check=True).stdout.strip()
        os.replace(os.path.join(gd, "HEAD"), os.path.join(gd, "HEAD.kept"))
        os.symlink(os.path.join(gd, "HEAD.kept"), os.path.join(gd, "HEAD"))
        self.assertEqual(hooks._lane_head(path), "", "a symlinked HEAD")

    def test_ResumeCauseChanges_a_clean_lane_with_a_process_standing_in_it_is_not_taken(self):
        """Review F2: a take-back never starts under a process whose cwd is in the lane (a person's shell, a verify run),
        clean tree or not; an unreadable cwd list (None) does not hold a clean lane (T-7110's behaviour)."""
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = self.asked(tid, path)
        root = os.path.realpath(path)
        for there in (root, os.path.join(root, "sub")):
            with mock.patch.object(slanes, "_cwds", return_value=[there]):
                self.assertEqual(sserve._kept_lanes(p, set()), [], f"a process at {there}")
        with mock.patch.object(slanes, "_cwds", return_value=[root + "-other"]):
            self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "a sibling dir is not the lane")

    def test_ResumeCauseChanges_a_flood_of_findings_keeps_the_reason_within_the_prompt_budget(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        p = self.asked(tid, path)
        for i in range(30):
            self.finding(p, tid, f"{i:02d} " + "x" * 400, file=f"f{i}.py:1")
        why = slanes.resume_cause(p, c.find_brief(p, tid), [])
        self.assertLessEqual(len(why), slanes.RESUME_WHY_MAX)
        self.assertIn("asked for changes", why)
        self.assertRegex(why, r"f\d+\.py:1", "at least one finding fits")
        self.assertRegex(why, r"\+\d+ more findings", "the cut is said, never silent")


class ResumeCauseDirty(LaneResume):
    """T-7386: a returned builder's uncommitted work no longer pins a dead-ended lane forever: once nothing runs in the
    lane and nothing in it changed for ORPHAN_QUIET_S, the runner takes it back and the session continues from that work.
    A process standing in the lane, a recent change, or an unreadable process list still keeps it."""

    def dirty(self, andon=None):
        tid, path = self.lane("one")
        p = ResumeCauseChanges.asked(self, tid, path)
        with open(os.path.join(path, "wip.py"), "w") as f:
            f.write("half = 1\n")
        if andon:
            with open(os.path.join(path, "ANDON.md"), "w") as f:
                f.write(andon + "\n")
        return p, tid, path

    def kept(self, p, busy=(), quiet=7200):
        from sampo import lanes as slanes
        with mock.patch.object(slanes, "_cwds", return_value=None if busy is None else list(busy)), \
                mock.patch.object(slanes, "_newest", return_value=time.time() - quiet):
            return sserve._kept_lanes(p, set())

    def test_ResumeCauseDirty_quiet_uncommitted_work_of_a_returned_builder_is_taken_back_with_a_note(self):
        p, tid, path = self.dirty()
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        self.assertIn("uncommitted work", prompt)
        self.assertIn("asked for changes", prompt)

    def test_ResumeCauseDirty_a_process_in_the_lane_recent_work_or_an_unread_list_keeps_it(self):
        p, tid, path = self.dirty()
        self.assertEqual(self.kept(p, busy=[os.path.join(os.path.realpath(path), "src")]), [], "a process stands in it")
        self.assertEqual(self.kept(p, quiet=60), [], "work a minute old")
        self.assertEqual(self.kept(p, busy=None), [], "an unreadable process list: nothing is judged left")
        self.assertEqual(c.find_brief(p, tid).meta.get("run_kept"), None)

    def test_ResumeCauseDirty_its_andon_is_carried_with_how_to_answer_it(self):
        p, tid, path = self.dirty(andon="which config wins, the file or the flag")
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        prompt = sserve._prompt(p, c.find_brief(p, tid))
        self.assertIn("which config wins, the file or the flag", prompt)
        self.assertIn("lane andon", prompt)

    def test_ResumeCauseDirty_a_fifo_or_symlinked_andon_reads_as_none_at_once(self):
        p, tid, path = self.dirty()
        andon = os.path.join(path, "ANDON.md")
        os.mkfifo(andon)  # nothing ever writes it: an open or read that waits would hang the runner's pass
        t = time.time()
        self.assertIsNone(c.andon_first(path))
        self.assertLess(time.time() - t, 2)
        os.unlink(andon)
        outside = os.path.join(os.path.dirname(os.path.realpath(path)), "outside-7386.txt")
        with open(outside, "w") as f:
            f.write("a line from outside the lane\n")
        os.symlink(outside, andon)
        self.assertIsNone(c.andon_first(path), "never followed out of the lane into a prompt")
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        self.assertNotIn("outside the lane", sserve._prompt(p, c.find_brief(p, tid)))

    def test_ResumeCauseDirty_the_process_list_is_read_once_per_pass_for_done_lanes_too(self):
        from sampo import lanes as slanes
        p, tid, path = self.dirty()
        tid2, path2 = self.lane("two")
        ResumeCauseChanges.asked(self, tid2, path2)
        with open(os.path.join(path2, "wip.py"), "w") as f:
            f.write("half = 2\n")
        with mock.patch.object(slanes, "_cwds", return_value=[]) as cwds, \
                mock.patch.object(slanes, "_newest", return_value=time.time() - 7200):
            got = sserve._kept_lanes(p, set())
        self.assertEqual(sorted(b.id for b, _ in got), sorted([tid, tid2]))
        self.assertEqual(cwds.call_count, 1, "one read per pass, not one per done lane")


class FixesForOld(LaneResume):
    """T-7797: fixes_for reads by time when the ledger's last 4000 lines do not reach back to the builder's return: a
    review's finding logged more than 4000 lines before the resume is still the open one. Before, the cap blocked 56
    tasks whose resumed prompt carried no finding at all."""

    def test_FixesForOld_a_finding_older_than_the_4000_line_tail_is_still_returned(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.mark(tid, path)  # builder_returned: now
        p = c.find_project(self.repo)
        c.log_event(p, "finding", task=tid, data={"lens": "adversary", "severity": "HIGH", "file": "a.py:3",
                                                  "text": "the cap is never read after load", "verdict": "reported"})
        filler = json.dumps({"ts": c.now(), "event": "prompt", "task": "T-0000", "data": {}}) + "\n"
        with open(os.path.join(p.dir, "ledger.jsonl"), "a") as f:
            f.write(filler * 4100)  # more raw lines than the tail reads: the finding is past it
        got = slanes.fixes_for(p, c.find_brief(p, tid))["findings"]
        self.assertEqual([d.get("text") for d in got], ["the cap is never read after load"])


class DeadEndFindings(LaneResume):
    """T-7797: a dead end's resumed prompt names the review's open findings, as a changes-asked hand-back's does (before,
    only that one did, so a resumed builder never learned what to change), each finding's text cut to 160 characters."""

    def finding(self, tid, text, file="a.py:3"):
        c.log_event(c.find_project(self.repo), "finding", task=tid,
                    data={"lens": "edge", "severity": "HIGH", "file": file, "text": text, "verdict": "reported"})

    def prompt_for(self, tid):
        p = c.find_project(self.repo)
        return sserve._prompt(p, c.find_brief(p, tid))

    def test_DeadEndFindings_waiting_for_the_next_commit_names_the_open_findings(self):
        tid, path = self.lane("one")
        self.mark(tid, path, pilot_outcome="exception",
                  pilot_reason="reviewed at 1a2b3c4d5e6f, changes needed: waiting for the builder's next commit")
        self.finding(tid, "the retry never clears the stamp")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        prompt = self.prompt_for(tid)
        self.assertIn("the retry never clears the stamp", prompt)
        self.assertIn("a.py:3", prompt)

    def test_DeadEndFindings_gave_up_resolving_names_the_open_findings(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        self.finding(tid, "the park is never resolved")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("the park is never resolved", self.prompt_for(tid))

    def test_DeadEndFindings_each_finding_text_is_cut_to_160_characters(self):
        tid, path = self.lane("one")
        self.mark(tid, path, resolve_reported="cap")
        self.finding(tid, "A" * 160 + "TAILMARK" + "B" * 50)
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        prompt = self.prompt_for(tid)
        self.assertIn("A" * 160, prompt)
        self.assertNotIn("TAILMARK", prompt, "the text past 160 characters is not in the prompt")


class ResumeBriefGone(LaneResume):
    """T-9311: a brief that vanishes after a real take-back write (the park take-back, or the escalation) is left out of
    the kept lanes; the other kept lanes still resume. Nothing is stubbed: the real mutate runs, then the brief file is
    removed, so find_brief sees nothing."""

    def vanish_after(self, tid, event):
        """Patch cli.mutate: the real mutate runs, then tid's brief file is removed once `event` has written it."""
        real = scli.mutate

        def mutate(p, t, fn, ev, data=None, wait=None):
            out = real(p, t, fn, ev, data, wait)
            if t == tid and ev == event:
                for path in c.brief_paths(p):
                    m = c._BRIEF_FILE.match(os.path.basename(path))
                    if m and m.group(1) == tid:
                        os.remove(path)
            return out
        return mock.patch.object(scli, "mutate", mutate)

    def test_ResumeBriefGone_a_brief_gone_after_the_park_take_back_is_left_out_and_the_others_resume(self):
        gone, gpath = self.lane("gone")
        kept, kpath = self.lane("kept")
        self.park(gone, gpath, "conflict")
        self.park(kept, kpath, "conflict")
        p = c.find_project(self.repo)
        with self.vanish_after(gone, "resume_park"):
            got = sserve._kept_lanes(p, set())
        self.assertIsNone(c.find_brief(p, gone), "the brief is gone after the take-back")
        self.assertEqual([b.id for b, _ in got], [kept], "the vanished brief is left out, the other lane resumes")

    def test_ResumeBriefGone_a_brief_gone_at_the_escalation_is_left_out_and_the_others_resume(self):
        from sampo import lanes as slanes
        gone, gpath = self.lane("gone")
        kept, kpath = self.lane("kept")
        for tid, path in ((gone, gpath), (kept, kpath)):
            self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        with self.vanish_after(gone, "resume_escalate"):
            got = sserve._kept_lanes(p, set())
        self.assertIsNone(c.find_brief(p, gone), "the brief is gone after the escalation")
        self.assertEqual([b.id for b, _ in got], [kept], "no None brief in the pool pick; the other lane resumes")
        self.assertTrue(all(b is not None for b, _ in got))

    def test_ResumeBriefGone_an_active_kept_brief_gone_at_the_escalation_is_left_out(self):
        from sampo import lanes as slanes
        gone, gpath = self.lane("gone")
        kept, kpath = self.lane("kept")
        for tid, path in ((gone, gpath), (kept, kpath)):
            self.mark(tid, path, status="active", run_kept=path,
                      recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        with self.vanish_after(gone, "resume_escalate"):
            got = sserve._kept_lanes(p, set())
        self.assertIsNone(c.find_brief(p, gone))
        self.assertEqual([b.id for b, _ in got], [kept], "the kept lane whose brief vanished is skipped, not a crash")


class HollowDeadEnd(LaneResume):
    """T-7797: a dead end with no open finding, no dirty work, no andon and no postmerge red is not resumed at once: the
    lane pilot reviews its head again (lanepilot.rereview, once per head), and only at that same head is it resumed, with
    an audit instruction appended. A finding, or dirty work, resumes as before."""

    def head(self, path):
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()

    def waiting(self, tid, path):
        self.mark(tid, path, pilot_outcome="exception", pilot_tip=self.head(path),
                  pilot_reason="reviewed at 1a2b3c4d5e6f, changes needed: waiting for the builder's next commit")

    def test_HollowDeadEnd_the_first_pass_re_reviews_the_head_and_does_not_resume(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "re-reviewed, not resumed")
        b = c.find_brief(p, tid)
        self.assertIsNone(b.meta.get("pilot_tip"), "the pilot's stamp at this head is cleared: the sweep reads it again")
        self.assertEqual(b.meta.get("hollow_head"), self.head(path))
        self.assertEqual(b.status, "done")

    def test_HollowDeadEnd_at_the_same_head_it_is_resumed_with_an_audit_instruction(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIn("audit", sserve._prompt(p, c.find_brief(p, tid)))

    def test_HollowDeadEnd_a_new_head_is_re_reviewed_again_not_resumed(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        with open(os.path.join(path, "two.py"), "w") as f:
            f.write("y = 3\n")
        subprocess.run(["git", "-C", path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", "more"], check=True)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "a new head: re-reviewed once more, not resumed")
        self.assertEqual(c.find_brief(p, tid).meta.get("hollow_head"), self.head(path))

    def test_HollowDeadEnd_a_changes_asked_hand_back_is_resumed_at_once_never_re_reviewed(self):
        tid, path = self.lane("one")
        self.mark(tid, path, pilot_outcome="exception", pilot_reason=RELAY, pilot_tip=self.head(path))
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "a hand-back names its findings: resumed")
        self.assertIsNone(c.find_brief(p, tid).meta.get("hollow_head"))

    def test_HollowDeadEnd_an_open_finding_resumes_at_once_with_no_re_review(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        p = c.find_project(self.repo)
        c.log_event(p, "finding", task=tid, data={"lens": "edge", "severity": "HIGH", "file": "a.py:3",
                                                  "text": "the stamp is never cleared", "verdict": "reported"})
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIsNone(c.find_brief(p, tid).meta.get("hollow_head"))

    def test_HollowDeadEnd_uncommitted_work_resumes_at_once_with_no_re_review(self):
        tid, path = self.lane("one")
        self.waiting(tid, path)
        with open(os.path.join(path, "scratch.txt"), "w") as f:
            f.write("the builder's unfinished work\n")
        p = c.find_project(self.repo)
        from sampo import lanes as slanes
        with mock.patch.object(slanes, "_cwds", return_value=[]), \
                mock.patch.object(slanes, "_newest", return_value=time.time() - 7200):  # the lane is left: quiet, no process
            self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIsNone(c.find_brief(p, tid).meta.get("hollow_head"))
        self.assertIn("uncommitted work", sserve._prompt(p, c.find_brief(p, tid)))


class ParkedResumeCap(LaneResume):
    def test_ParkedResumeCap_after_the_escalated_resume_the_next_stop_blocks_the_task_with_the_diagnosis_and_never_starts_it_again(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        # T-7797: the resume at the cap is escalated once to RESUME_MODEL, not blocked
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid], "the escalated resume")
        b = c.find_brief(p, tid)
        self.assertEqual((b.status, b.meta.get("resume_model")), ("active", slanes.RESUME_MODEL))
        # the escalated session stops again: RESUME_CAP resumes are spent, so the task is blocked
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RESUME_CAP)
        self.assertEqual(sserve._kept_lanes(p, set()), [])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked")
        self.assertIn("merge_conflict", b.section("Log"), "the last park reason is the diagnosis")
        self.assertIn(slanes.RESUME_MODEL, b.section("Log"), "the log says the last resume ran on the escalated model")
        self.assertEqual(sserve._kept_lanes(p, set()), [], "the pool never starts it again")


class ResumeEscalate(LaneResume):
    """T-7797: the resume at RECOVERIES_MAX is escalated once to lanes.RESUME_MODEL; below the cap the route is kept."""

    def test_ResumeEscalate_below_the_cap_the_resume_keeps_the_route(self):
        tid, path = self.lane("one")
        self.park(tid, path, "conflict")
        p = c.find_project(self.repo)
        self.assertEqual([b.id for b, _ in sserve._kept_lanes(p, set())], [tid])
        self.assertIsNone(c.find_brief(p, tid).meta.get("resume_model"))

    def test_ResumeEscalate_at_recoveries_max_the_resume_is_escalated_to_the_resume_model(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        got = sserve._kept_lanes(p, set())
        self.assertEqual([b.id for b, _ in got], [tid])
        self.assertEqual(got[0][0].meta.get("resume_model"), slanes.RESUME_MODEL)

    def test_ResumeEscalate_the_escalated_session_is_routed_to_the_resume_model_once(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        sserve._kept_lanes(p, set())
        b = c.find_brief(p, tid)
        got = sserve._routed(p, b, None, types.SimpleNamespace(runner=None))
        self.assertEqual(got, {b.tier: slanes.RESUME_MODEL}, "the escalated model, not the route's pick")
        b = c.find_brief(p, tid)
        self.assertIsNone(b.meta.get("resume_model"), "taken by the session: a later resume routes normally")
        self.assertEqual(b.meta.get("builder_model"), slanes.RESUME_MODEL)

    def test_ResumeEscalate_an_explicit_model_for_the_resume_takes_the_escalation_too(self):
        from sampo import lanes as slanes
        tid, path = self.lane("one")
        self.park(tid, path, "conflict", recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        p = c.find_project(self.repo)
        sserve._kept_lanes(p, set())
        b = c.find_brief(p, tid)
        got = sserve._routed(p, b, {b.tier: "opus"}, types.SimpleNamespace(runner=None))
        self.assertEqual(got, {b.tier: "opus"}, "an explicit model wins, untouched")
        self.assertIsNone(c.find_brief(p, tid).meta.get("resume_model"), "a later resume is not escalated by a stale flag")


class OrphanResume(LaneResume):
    """T-7153: a lane whose builder is gone without returning (no live builder, no process in the lane, nothing new in it
    for ORPHAN_QUIET_S) is taken back by the queue runner, uncommitted work and all, and counted as a recovery."""

    def orphan(self, **meta):
        from sampo import bus
        tid, path = self.lane("one")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="active", lane=path, builder_proc=f"{bus.host_id()}|999999999|1", **meta)
        c.save_brief(p, b)
        with open(os.path.join(path, "ANDON.md"), "w") as f:
            f.write("one edit blocked by a lease\n")
        return p, tid, path

    def kept(self, p, busy=(), quiet=7200):
        import time
        from sampo import lanes as slanes
        with mock.patch.object(slanes, "_busy_dirs", return_value=list(busy)), \
                mock.patch.object(slanes, "_newest", return_value=time.time() - quiet):
            return sserve._kept_lanes(p, set())

    def test_OrphanResume_a_lane_its_builder_left_is_taken_back_with_its_andon_and_counted_as_a_recovery(self):
        p, tid, path = self.orphan()
        got = self.kept(p)
        self.assertEqual([(b.id, lane) for b, lane in got], [(tid, path)], "uncommitted work (ANDON.md) does not stop it")
        b = c.find_brief(p, tid)
        self.assertEqual((b.status, b.meta.get("run_kept")), ("active", path))
        for kb, lane in got:  # what the run does with each kept lane (_mark_resume counts the take-back)
            sserve._mark_resume(p, kb.id, lane)
        b = c.find_brief(p, tid)
        self.assertEqual(len(b.meta.get("recoveries") or []), 1, "one take-back is one recovery, not two")
        prompt = sserve._prompt(p, b)
        self.assertIn("its builder stopped", prompt)
        self.assertIn("one edit blocked by a lease", prompt, "the andon names why it stopped")

    def test_OrphanResume_a_process_in_the_lane_a_live_or_returned_builder_or_recent_work_is_not_an_orphan(self):
        from sampo import bus
        p, tid, path = self.orphan()
        self.assertEqual(self.kept(p, busy=[os.path.join(os.path.realpath(path), "src")]), [], "a process stands in it")
        self.assertEqual(self.kept(p, quiet=60), [], "work a minute old")
        b = c.find_brief(p, tid)
        b.meta["builder_proc"] = f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}"
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [], "a live builder")
        b.meta["builder_proc"] = "elsewhere|ns|123|1"
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [], "a builder on another host is not known gone")
        b.meta.pop("builder_proc")
        b.meta["builder_returned"] = c.now()
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [], "a returned builder is the pilot's and the land's")
        self.assertEqual(c.find_brief(p, tid).meta.get("recoveries"), None)

    def test_OrphanResume_an_unread_process_list_is_never_rescanned_per_lane_and_git_waits_10_s_at_most(self):
        from sampo import lanes as slanes
        p, tid, path = self.orphan()
        b = c.find_brief(p, tid)
        with mock.patch.object(slanes, "_cwds", side_effect=AssertionError("rescanned per lane")):
            self.assertEqual(slanes.orphaned(b, None), 0, "None: the caller could not read them, so nothing is gone")
        waits = []
        with mock.patch.object(slanes, "_newest", side_effect=lambda lane, git: waits.append(git.keywords["timeout"]) or 0.0):
            slanes.orphaned(b, [])
        self.assertTrue(waits and max(waits) <= 10, waits)

    def test_OrphanResume_after_recoveries_max_the_orphan_is_resumed_on_sonnet_then_blocked_with_the_diagnosis_at_the_cap(self):
        from sampo import lanes as slanes
        p, tid, path = self.orphan(recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        # T-7797: the resume at RECOVERIES_MAX is the last under the cap: escalated once to RESUME_MODEL
        self.assertEqual([b.id for b, _ in self.kept(p)], [tid])
        self.assertEqual(c.find_brief(p, tid).meta.get("resume_model"), slanes.RESUME_MODEL)
        b = c.find_brief(p, tid)
        b.meta["recoveries"] = [f"run_unfinished@{c.now()}"] * slanes.RESUME_CAP
        c.save_brief(p, b)
        self.assertEqual(self.kept(p), [])
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked")
        self.assertIn("its builder stopped", b.section("Log"))


class PlanHeads(RunCase):
    """T-7054: a pool pass with k free slots plans up to min(k, PLAN_MANY_MAX) unscoped planned heads in one model call
    over one tracked-file read; a malformed entry in its reply skips only its own task."""

    def setUp(self):
        super().setUp()
        for name in ("src/a.py", "src/b.py", "src/c.py"):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.p = c.find_project(self.repo)

    def ptask(self, title, *extra):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it",
                            *extra)["id"]

    def heads(self, n):
        ids = [self.ptask(f"tidy the part {i}") for i in range(n)]
        return ids, [c.find_brief(self.p, i) for i in ids]

    def test_PlanHeadsScopesK_k_heads_are_scoped_in_one_call_and_one_file_read(self):
        ids, briefs = self.heads(3)
        calls, reads, real = [], [], c._git

        def ask(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": i, "scope": ["src/a.py"], "verify": ["true"]} for i in ids]})

        def counted(root, *args, **kw):
            if args[:1] == ("ls-files",):
                reads.append(args)
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=counted):
            gaps = sserve.plan_heads(self.p, briefs, ask=ask)
        self.assertEqual(gaps, {i: "" for i in ids})
        self.assertEqual(len(calls), 1, "one model call for all three heads")
        self.assertEqual(len(reads), 1, "one tracked-file read for all three heads")
        for i in ids:
            self.assertEqual(c.find_brief(self.p, i).meta.get("scope"), ["src/a.py"])
            self.assertEqual(c.find_brief(self.p, i).meta.get("plan_verify"), ["true"])

    def test_PlanHeadsPartial_a_malformed_entry_skips_only_its_task_and_the_rest_are_written(self):
        ids, briefs = self.heads(4)
        reply = {"plans": [{"id": ids[0], "scope": ["src/a.py"], "verify": []},
                           "junk",
                           {"id": ids[2], "scope": "src/b.py"},  # a scope that is not a list
                           {"id": ids[3], "scope": ["src/c.py"], "verify": []}]}
        gaps = sserve.plan_heads(self.p, briefs, ask=lambda prompt: json.dumps(reply))
        self.assertEqual(gaps[ids[0]], "")
        self.assertIn("no scope", gaps[ids[1]])
        self.assertIn("no scope", gaps[ids[2]])
        self.assertEqual(gaps[ids[3]], "")
        self.assertEqual(c.find_brief(self.p, ids[0]).meta.get("scope"), ["src/a.py"])
        self.assertFalse(c.find_brief(self.p, ids[1]).meta.get("scope"))
        self.assertFalse(c.find_brief(self.p, ids[2]).meta.get("scope"))
        self.assertEqual(c.find_brief(self.p, ids[3]).meta.get("scope"), ["src/c.py"])

    def test_PlanHeadsPartial_a_reply_wrapped_in_a_fence_or_prose_still_scopes_every_task(self):
        ids, briefs = self.heads(2)
        reply = {"plans": [{"id": i, "scope": ["src/a.py"], "verify": []} for i in ids]}
        wrapped = "Here is the plan:\n```json\n" + json.dumps(reply) + "\n```\nDone."
        gaps = sserve.plan_heads(self.p, briefs, ask=lambda prompt: wrapped)
        self.assertEqual(gaps, {i: "" for i in ids})
        for i in ids:
            self.assertEqual(c.find_brief(self.p, i).meta.get("scope"), ["src/a.py"])

    def test_PlanHeadsPartial_a_failed_call_names_only_the_head_gap_so_the_rest_are_not_skipped_and_writes_nothing(self):
        ids, briefs = self.heads(3)

        def ask(prompt):
            raise OSError("claude is not installed")
        gaps = sserve.plan_heads(self.p, briefs, ask=ask)
        self.assertEqual(set(gaps), {ids[0]}, "only the head is named: the others were never tried, so none is skipped")
        self.assertIn("no scope", gaps[ids[0]])
        self.assertFalse(any(c.find_brief(self.p, i).meta.get("scope") for i in ids))

    def big_archive(self, n=1200):
        """T-7188: n tracked archive/ entries that git lists before any source file, plus src/widget.py. A top-level
        archive tree, not .sampo's (PLAN_SKIP drops that one outright): this one is ranked last, not dropped."""
        arch = os.path.join(self.repo, "archive")
        os.makedirs(arch, exist_ok=True)
        for i in range(n):
            with open(os.path.join(arch, f"T-{i:04d}.md"), "w") as f:
                f.write("x\n")
        with open(os.path.join(self.repo, "src", "widget.py"), "w") as f:
            f.write("x = 1\n")
        os.makedirs(os.path.join(self.repo, "lib", "deep"), exist_ok=True)
        with open(os.path.join(self.repo, "lib", "deep", "thing.py"), "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "-f", "archive", "src", "lib"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "archive"], check=True)

    def prompt_files(self, tid):
        """The files the planning prompt shows for tid, in order, and the gaps plan_heads returned."""
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            return json.dumps({"plans": [{"id": tid, "scope": ["src/widget.py"], "verify": []}]})
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        return prompts[0].split("\nFiles:\n", 1)[1].splitlines(), gaps

    def test_PlanPromptRanks_a_big_archive_tree_never_hides_the_source_files_from_the_planning_prompt(self):
        self.big_archive()
        tid = self.ptask("Fix the widget parser")
        files, gaps = self.prompt_files(tid)
        self.assertEqual(files[0], "src/widget.py", "a file sharing a word with the title comes first")
        firsts = [i for i, f in enumerate(files) if f.startswith("archive/")]
        for name in ("src/a.py", "src/b.py", "lib/deep/thing.py"):
            self.assertIn(name, files, "a source file outside the archive is always shown")
            self.assertLess(files.index(name), min(firsts or [len(files)]), "before any archive entry")
        self.assertEqual(len(files), sserve.PLAN_TOP, "still cut at PLAN_TOP")
        self.assertEqual(gaps, {tid: ""})

    def test_PlanPromptRanks_a_path_or_file_name_the_brief_names_comes_before_word_matches(self):
        self.big_archive()
        tid = self.ptask("Fix the widget crash", "--step", "edit thing.py so the widget stops crashing")
        files, _ = self.prompt_files(tid)
        self.assertEqual(files[:2], ["lib/deep/thing.py", "src/widget.py"], "named first, then the title's words")

    def test_PlanPromptRanks_a_big_docs_tree_matching_the_title_better_never_crowds_out_the_source_file(self):
        """Review round 1: a tree outside the skip list, whose files share more title words than the source does, took
        every slot before src/widget.py; the first matches of each top-level directory now come first."""
        notes = os.path.join(self.repo, "docs", "parser-notes")
        os.makedirs(notes, exist_ok=True)
        for i in range(1200):
            with open(os.path.join(notes, f"widget-{i:04d}.md"), "w") as f:
                f.write("x\n")
        with open(os.path.join(self.repo, "src", "widget.py"), "w") as f:
            f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "docs", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "notes"], check=True)
        tid = self.ptask("Fix the widget parser")
        files, gaps = self.prompt_files(tid)
        self.assertIn("src/widget.py", files[:10], "the source file is among the first, not past the cut")
        self.assertEqual(files[0], "docs/parser-notes/widget-0000.md", "the best match still leads")
        self.assertEqual(len(files), sserve.PLAN_TOP)

    def test_PlanPromptRanks_a_long_dot_free_word_in_a_brief_is_scanned_in_linear_time(self):
        """Review round 1: the path pattern backtracked quadratically on a long token (20,000 characters took 3 s)."""
        head = types.SimpleNamespace(title="Fix the widget", sections=[("Context", "a" * 30000 + " see src/widget.py")])
        t = time.monotonic()
        ranked = sserve._plan_files([head], ["docs/a.md", "src/widget.py"])
        self.assertLess(time.monotonic() - t, 1.0, "a long token scans in linear time")
        self.assertEqual(ranked[0], "src/widget.py", "the named path is still found after the long token")

    def test_PlanHeadsFiles_a_named_file_past_the_first_PLAN_TOP_paths_is_shown_and_records_are_not(self):
        # T-7148: 9,881 tracked paths, the first 1,000 all .sampo records: the pass could name no file and scoped 0 of 8
        named = c.find_brief(self.p, self.ptask("the fix-round cap in lanepilot.py resets on re-exec"))
        near = c.find_brief(self.p, self.ptask("tidy the widget"))
        records = [f".sampo/archive/T-{i:04d}-x.md" for i in range(3000)]
        docs = [f"docs/n{i:04d}.md" for i in range(sserve.PLAN_TOP + 200)]
        code = ["plugin/lib/sampo/lanepilot.py", "src/rewidgeted.py", "src/widget.py", "src/zzz.py"]  # review: a word inside a name part is no match
        prompt = sserve._plan_prompt([named, near], records + docs + code)
        files = prompt.split("\nFiles:\n", 1)[1].splitlines()
        self.assertLessEqual(len(files), sserve.PLAN_TOP)
        self.assertEqual(files[:2], ["plugin/lib/sampo/lanepilot.py", "src/widget.py"],
                         "a file a task names first, then one a title word matches")
        self.assertIn("src/zzz.py", files, "code before the docs that fill the cap")
        self.assertFalse([f for f in files if f.startswith(".sampo/")], "Sampo's own records are never a scope")

    def test_Replan_a_gap_is_over_once_the_brief_has_a_scope_or_after_PLAN_RETRY(self):
        from types import SimpleNamespace as NS
        every = [NS(id="T-1", meta={"scope": ["src/a.py"]}), NS(id="T-2", meta={}), NS(id="T-3", meta={})]
        gapped = {"T-1": 100.0, "T-2": 100.0, "T-3": 100.0 - sserve.PLAN_RETRY}
        self.assertEqual(sserve._replan_due(gapped, every, 100.0), {"T-1", "T-3"},
                         "scoped since its gap, or its gap is PLAN_RETRY old: planned again, not held for the run")

    def test_PlanHeads_a_scoped_or_big_head_takes_no_call_and_is_not_in_the_prompt(self):
        from types import SimpleNamespace as NS
        ids, briefs = self.heads(1)
        big = NS(id="T-9", tier="XL", status="planned", meta={}, title="big rewrite", sections=[])  # T-7190: L is planned now
        calls = []
        gaps = sserve.plan_heads(self.p, [big], ask=lambda prompt: calls.append(prompt) or "{}")
        self.assertIn("XL tier", gaps["T-9"])
        self.assertEqual(calls, [])

    def test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots(self):
        ids, _ = self.heads(10)
        every = c.load_briefs(self.p)
        head = c.find_brief(self.p, ids[0])
        self.assertEqual(len(sserve._plan_group(self.p, head, every, set(), 3)), 3)
        group = sserve._plan_group(self.p, head, every, set(), 16)
        self.assertEqual(len(group), sserve.PLAN_MANY_MAX, "capped at one call's heads")
        self.assertEqual(group[0].id, ids[0], "the head first")
        self.assertEqual(len({b.id for b in group}), len(group))
        self.assertEqual(len(sserve._plan_group(self.p, head, every, set(ids[1:5]), 16)), 6,
                         "a task held or already planned this run is not planned again")

    def test_PlanHeadsBacklog_a_free_slot_with_no_head_plans_the_unscoped_backlog_up_to_its_slots_and_PLAN_MANY_MAX(self):
        # T-7119: a head scoped but file-blocked (or none) must not hold the backlog's scopes back: one call per group
        ids, _ = self.heads(10)
        big = self.fm_json("task", "new", "big rewrite", "--type", "FIX", "--tier", "XL", "--ac", "works",
                           "--step", "fix it")["id"]
        every, planned, skip, gapped, calls = c.load_briefs(self.p), set(), set(), {}, []

        def ask(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": i, "scope": ["src/a.py"], "verify": ["true"]}
                                         for i in re.findall(r"^Task (T-\d+):", prompt, re.M)]})
        scoped = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(len(calls), 1, "one planning call for the group")
        self.assertEqual(len(scoped), sserve.PLAN_MANY_MAX, "capped at one call's heads")
        self.assertNotIn(big, re.findall(r"^Task (T-\d+):", calls[0], re.M), "an XL task is never in the group")
        self.assertEqual(planned, {b.id for b in scoped}, "every member is recorded as planned")
        again = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(len(again), 10 - sserve.PLAN_MANY_MAX, "a task planned this run is not planned again")
        self.assertFalse({b.id for b in again} & {b.id for b in scoped})
        self.assertEqual(len(calls), 2)
        self.assertEqual(sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask), [],
                         "an exhausted backlog makes no call")
        self.assertEqual(len(calls), 2)

    def test_PlanAhead_one_free_slot_still_scopes_up_to_PLAN_MANY_MAX_of_the_backlog_in_one_call(self):
        # T-8108: the backlog pass plans one call's worth whatever the free slots: a task planned ahead is one the
        # next free slot starts without waiting on a plan
        self.heads(10)
        every, planned, skip, gapped, calls = c.load_briefs(self.p), set(), set(), {}, []

        def ask(prompt):
            calls.append(prompt)
            return json.dumps({"plans": [{"id": i, "scope": ["src/a.py"], "verify": ["true"]}
                                         for i in re.findall(r"^Task (T-\d+):", prompt, re.M)]})
        scoped = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(len(scoped), sserve.PLAN_MANY_MAX, "one free slot still plans PLAN_MANY_MAX heads")
        self.assertEqual(len(calls), 1, "one planning call for the group")

    def test_PlanHeadsBacklog_a_member_the_pass_cannot_scope_waits_PLAN_RETRY_and_an_avoided_one_is_not_planned(self):
        ids, _ = self.heads(3)
        every, planned, skip, gapped = c.load_briefs(self.p), set(), {ids[0]}, {}
        calls = []

        def ask(prompt):  # the reply leaves the second one out: it is refused, the first is scoped
            calls.append(prompt)
            return json.dumps({"plans": [{"id": ids[1], "scope": ["src/b.py"], "verify": []}]})
        scoped = sserve._plan_backlog(self.p, every, set(skip), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual([b.id for b in scoped], [ids[1]])
        self.assertNotIn(ids[0], calls[0], "a task held in avoid is not in the group")
        self.assertIn(ids[2], skip, "the one the reply left out waits")
        self.assertIn(ids[2], gapped)
        self.assertEqual(planned, {ids[1], ids[2]})

    def test_PlanHeadsBacklog_a_planner_that_raises_fails_every_member_and_the_next_tick_plans_none(self):
        # T-7119: plan_heads names only its first head when its call raises: the others are failed, never scoped
        import contextlib
        import io
        ids, _ = self.heads(3)
        every, planned, skip, gapped = c.load_briefs(self.p), set(), set(), {}
        calls = []

        def ask(prompt):
            calls.append(prompt)
            raise RuntimeError("planner down")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            scoped = sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask)
        self.assertEqual(scoped, [], "no member the failed call never answered counts as scoped")
        self.assertIn("planning pass scoped 0 of 3 queued task(s)", out.getvalue())
        self.assertIn("the planning pass failed", out.getvalue())
        self.assertEqual(planned, set(ids), "every member is planned once, not only the one the failure names")
        self.assertEqual(skip, set(ids))
        self.assertEqual(set(gapped), set(ids))
        self.assertEqual(sserve._plan_backlog(self.p, every, set(), planned, skip, gapped, "retry", ask=ask), [])
        self.assertEqual(len(calls), 1, "the next tick plans none of them: no repeated failing call")

    def test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads(self):
        ids = [self.ptask(f"tidy the part {i}") for i in range(3)]
        reply = json.dumps({"plans": [{"id": i, "scope": [f"src/{n}.py"], "verify": []}
                                      for i, n in zip(ids, "abc")]})
        reply_file = os.path.join(self.tmp, "reply.json")
        with open(reply_file, "w") as f:
            f.write(json.dumps({"type": "result", "result": reply}))
        # the planning call is the only one that passes --append-system-prompt; every other call is a session
        sessions = self.finisher.rstrip("\n")
        self.stub("claude", f'case "$*" in *append-system-prompt*) cat >/dev/null; cat {reply_file};;\n'
                            f'*) {sessions}\n;; esac\n')
        self.fm("serve", env=self.env())  # beside serve the pool runs (a lane per task), and it plans the free slots' heads
        p = self.run_fm("--parallel", "3")
        planning = [l for l in self.called().splitlines() if "append-system-prompt" in l]
        self.assertEqual(len(planning), 1, f"one planning call for the three heads\n{p.stdout}\n{self.called()}")
        self.assertIn("planning pass scoped 3 of 3", p.stdout)

    def test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run(self):
        ids = [self.ptask(f"tidy the part {i}") for i in range(3)]
        plans = [{"id": ids[0], "scope": ["src/a.py"], "verify": []}, {"id": ids[1], "scope": ["src/b.py"], "verify": []}]
        reply_file = os.path.join(self.tmp, "reply.json")
        with open(reply_file, "w") as f:
            f.write(json.dumps({"type": "result", "result": json.dumps({"plans": plans})}))
        sessions = self.finisher.rstrip("\n")
        self.stub("claude", f'case "$*" in *append-system-prompt*) cat >/dev/null; cat {reply_file};;\n'
                            f'*) {sessions}\n;; esac\n')
        self.fm("serve", env=self.env())
        p = self.run_fm("--parallel", "3")
        self.assertIn("planning pass scoped 2 of 3", p.stdout)
        self.assertIn(f"{ids[2]}: no scope", p.stdout)
        self.assertEqual(len([l for l in self.called().splitlines() if l.startswith("claude -p Sampo worker")]), 2,
                         "the two scoped tasks run; the one the reply left out does not")

    # T-7339: 142 planned M tasks in 3 h sat 'plan gap: Approach: 3+ options' forever (the pass only scoped), so a pick
    # of 32 heads found 1-5 lanes for 16 slots. The pass now fills a gap the plan file can hold from one model call.
    def mtask(self, title="the widget parser drops its last row"):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "M", "--ac", "works :: true",
                            "--step", "fix it")["id"]

    def filler(self, plans, scope=("src/a.py",)):
        """A stub model: the fill prompt (it shows the skeleton's TODO marks) gets `plans`, the scope prompt a scope."""
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            if c.TODO_MARK in prompt:
                return json.dumps({"plans": plans})
            ids = re.findall(r"^Task (T-\d+):", prompt, re.M)
            return json.dumps({"plans": [{"id": i, "scope": list(scope), "verify": ["true"]} for i in ids]})
        return ask, prompts

    def test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.mtask()
        b = c.find_brief(self.p, tid)
        self.assertIn("plan gap", sserve._unplannable(b, self.p))
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
        gaps = sserve.plan_heads(self.p, [b], ask=ask)
        self.assertEqual(gaps, {tid: ""})
        self.assertEqual(len(prompts), 2, "one call fills the plans, one scopes them")
        self.assertIn("the widget parser drops its last row", prompts[0], "the fill prompt shows the task")
        b = c.find_brief(self.p, tid)
        self.assertEqual(c.plan_gaps(b, c.effective_autonomy(self.p), self.p.root), [])
        self.assertEqual(b.meta.get("scope"), ["src/a.py"])
        self.assertFalse(b.meta.get("harness_plan"), "the plan's text is still gated: never marked harness-written")
        self.assertEqual(b.meta.get("planned_by"), "run-plan")
        self.assertEqual([a.text.split(" — verify")[0] for a in b.acceptance()], ["works"], "its criteria are kept")

    def test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap(self):
        from helpers import valid_m_plan
        inter, _ = valid_m_plan()
        for appr in ("1) a; fails if: x <TODO: the options>", "1) a; fails if: x Choice 1 (80%): a"):
            tid = self.mtask(f"the widget parser drops row {len(appr)}")
            ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
            self.assertIn("plan gap", gaps[tid], appr)
            b = c.find_brief(self.p, tid)
            self.assertEqual(b.section("Interpretation").strip(), "", "nothing written: not even the good reading")
            self.assertEqual(b.section("Approach (options → choice → why)").strip(), "")
            self.assertFalse(b.meta.get("scope"))
            self.assertEqual(len(prompts), 1, "no scope call for a task still gapped")

    def test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        good, bad = self.mtask("the widget parser drops its last row"), self.mtask("the widget parser drops a column")
        ask, _ = self.filler([{"id": good, "interpretation": inter, "approach": appr},
                              {"id": bad, "interpretation": inter, "approach": 7}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, good), c.find_brief(self.p, bad)], ask=ask)
        self.assertEqual(gaps[good], "")
        self.assertIn("plan gap", gaps[bad])
        other = self.mtask("the widget parser drops a cell")

        def broken(prompt):
            raise OSError("claude is not installed")
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, other)], ask=broken)
        self.assertIn("plan gap", gaps[other])
        self.assertEqual(c.find_brief(self.p, other).section("Interpretation").strip(), "")

    def test_PlanHeadsFill_a_gap_the_plan_file_cannot_hold_is_never_sent_to_the_model(self):
        b = c.find_brief(self.p, self.mtask())
        calls = []
        with mock.patch.object(sserve, "_lane_gaps", return_value=["approval (L tier, standard autonomy)"]):
            gaps = sserve.plan_heads(self.p, [b], ask=lambda prompt: calls.append(prompt) or "{}")
        self.assertIn("plan gap: approval", gaps[b.id])
        self.assertEqual(calls, [], "an approval is the user's: no model call fills it")

    def ltask(self, title="the widget parser drops its last row"):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "L", "--ac", "works :: true",
                            "--step", "fix it")["id"]

    def test_PlanHeadsFill_an_L_task_with_a_Risks_gap_is_filled_by_the_one_reply_and_its_Risks_section_is_written(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")  # standard autonomy approves an L plan; this is the user's yes
        b = c.find_brief(self.p, tid)
        self.assertTrue(any(g.startswith("Risks and rollback") for g in c.plan_gaps(b, c.effective_autonomy(self.p), self.p.root)))
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr, "risks": risks}])
        gaps = sserve.plan_heads(self.p, [b], ask=ask)
        self.assertEqual(gaps, {tid: ""})
        self.assertEqual(len(prompts), 2, "one call fills the plans, one scopes them")
        self.assertIn('"risks"', prompts[0], "the fill skeleton holds a risks field")
        b = c.find_brief(self.p, tid)
        self.assertEqual(c.plan_gaps(b, c.effective_autonomy(self.p), self.p.root), [])
        self.assertEqual(b.section("Risks and rollback").strip(), risks)
        self.assertEqual(b.meta.get("scope"), ["src/a.py"])
        self.assertEqual(b.meta.get("planned_by"), "run-plan")

    def test_PlanHeadsFill_an_L_reply_whose_Risks_still_holds_a_TODO_writes_nothing(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")
        b = c.find_brief(self.p, tid)
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                                     "risks": "<TODO: what fails>"}])
        gaps = sserve.plan_heads(self.p, [b], ask=ask)
        self.assertIn("plan gap", gaps[tid])
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Interpretation").strip(), "", "nothing written: not even the good reading")
        self.assertEqual(b.section("Risks and rollback").strip(), "")
        self.assertEqual(len(prompts), 1, "no scope call for a task still gapped")

    def test_PlanHeadsFill_a_fill_the_gate_refuses_logs_its_reason_on_the_task_and_names_it_once_in_the_gap(self):  # T-7372
        from helpers import valid_m_plan
        inter, _ = valid_m_plan()
        tid = self.mtask("the widget parser drops row one")
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": "1) a; fails if: x Choice 1 (80%): a"}])
        kinds = lambda: [e["event"] for e in c.ledger_events(self.p) if e.get("task") == tid]
        plans_before = kinds().count("task_plan")
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(gaps[tid].count("still has a gap"), 1, gaps[tid])
        log = c.find_brief(self.p, tid).section("Log")
        self.assertIn("fill refused", log)
        self.assertIn("still has a gap", log, "the reason is on the task, not only in the run's output")
        # T-7608: a refusal is not a plan write (friction, the gate map and the split count task_plan as one)
        self.assertEqual(kinds().count("task_plan"), plans_before, "a refused fill writes no plan event")
        self.assertIn("plan_refused", kinds())

    def test_PlanHeadsFill_a_reply_whose_criteria_name_an_unrunnable_verify_logs_why_and_writes_nothing(self):  # T-7372
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.fm_json("task", "new", "the widget parser drops row two", "--type", "FIX", "--tier", "M",
                           "--ac", "works", "--step", "fix it")["id"]  # a criterion with no check: its verify is a gap
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["works :: python3 -m nosuchmod_t7372"], "steps": ["fix it"]}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertIn("can't import", gaps[tid])
        self.assertIn("can't import", c.find_brief(self.p, tid).section("Log"))
        self.assertEqual(c.find_brief(self.p, tid).section("Interpretation").strip(), "", "nothing written")

    def rival_planned(self):
        """T-7608: an L task whose fill leaves only the cold rival read: the plan is written, the read is started (mocked)."""
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr, "risks": risks}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        return tid, gaps, spawn

    def test_PlanHeadsRival_a_fill_whose_only_leftover_is_the_cold_rival_read_writes_the_plan_and_starts_the_read(self):  # T-7608
        tid, gaps, spawn = self.rival_planned()
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.meta.get("planned_by"), "run-plan", "the plan is written past the rival leftover")
        self.assertIn("cold rival read", gaps[tid], gaps[tid])
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the read is started for this task")

    def test_PlanHeadsRival_open_rival_lines_are_answered_by_the_next_fill_reply_and_the_task_is_freed(self):  # T-7608
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):  # the background read lands: its open lines are the next gaps
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: the test data is the cause, not the parser")
        cli.mutate(self.p, tid, land, "rival")
        ask, prompts = self.filler([{"id": tid, "dissent": ["adopted: the data is the cause, so the parser stays as it is"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertEqual(len(prompts), 2, "one call answers the lines, one scopes the task")
        self.assertIn("dissent", prompts[0], "the fill skeleton holds a dissent field")
        self.assertIn("- [x] rival reading: the test data is the cause", b.section("Dissent"))
        self.assertEqual(gaps[tid], "", "the answered task is freed and scoped")
        self.assertEqual(b.meta.get("scope"), ["src/a.py"])

    def test_PlanHeadsRival_a_reply_answering_fewer_lines_than_are_open_writes_nothing(self):  # T-7608
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: one\n- [ ] rival approach: two")
        cli.mutate(self.p, tid, land, "rival")
        ask, _ = self.filler([{"id": tid, "dissent": ["adopted: one"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Dissent").count("- [ ] "), 2, "no line is answered")
        self.assertIn("2 open rival lines", gaps[tid], gaps[tid])
        self.assertIn("fill refused", c.find_brief(self.p, tid).section("Log"))

    def test_PlanHeadsRival_answers_are_matched_by_the_line_id_they_name_not_by_their_order(self):  # T-8108
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: one\n- [ ] rival approach: two")
        cli.mutate(self.p, tid, land, "rival")
        ask, _ = self.filler([{"id": tid, "dissent": ["#2 rejected: two is the wrong cut", "#9 adopted: no such line",
                                                      "#1 adopted: one stands"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertEqual(b.section("Dissent").count("- [ ] "), 0, "both lines are answered, the unknown #9 is ignored")
        self.assertIn("one stands", b.section("Dissent"))
        self.assertIn("two is the wrong cut", b.section("Dissent"))
        self.assertEqual(gaps[tid], "", "the answered task is freed and scoped")

    def test_PlanHeadsRival_a_reply_line_number_of_any_length_is_read_without_error(self):  # T-8108: no int() overflow
        huge = {"dissent": ["#" + "9" * 5000 + " adopted: x"]}
        self.assertEqual(sserve._dissent_ids(huge), [None], "too long to be a line id: an answer that names none")
        self.assertIsNone(sserve._fill_values(huge, ["dissent"]), "and refused, not raised")

    def test_PlanHeadsFill_a_task_the_reply_has_no_entry_for_is_refused_in_one_call(self):  # T-8108
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        t1 = self.mtask("the widget parser drops row one")
        t2 = self.mtask("the widget parser drops row two")
        ask, prompts = self.filler([{"id": t1, "interpretation": inter, "approach": appr}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, t1), c.find_brief(self.p, t2)], ask=ask)
        fills = [x for x in prompts if c.TODO_MARK in x]
        self.assertEqual(len(fills), 1, "one fill call, no retry: the model path stays as it was")
        self.assertIn("the reply has no entry for it", c.find_brief(self.p, t2).section("Log"))
        self.assertEqual(gaps[t1], "")

    def rival_start(self, **spawn):
        """T-7608 review: plan an L task whose rival read start is mocked with `spawn` (side_effect or return_value)."""
        import contextlib
        import io
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.ltask()
        self.fm("task", "set", tid, "approved=true")
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "risks": "a parser change drops the last row again: revert the one commit"}])
        err = io.StringIO()
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), mock.patch.object(lanes, "_rival_spawn", **spawn), \
                contextlib.redirect_stderr(err):
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=ask)
        return tid, written, refused, err.getvalue()

    def test_PlanHeadsRival_a_read_whose_start_raises_still_reports_the_written_plan(self):  # T-7608 review (edge)
        tid, written, refused, err = self.rival_start(side_effect=RuntimeError("spawn broke"))
        self.assertEqual(written, {tid}, "the plan was written, so the pass reports it")
        self.assertEqual(refused, {})
        self.assertIn("cold rival read", err)
        self.assertIn("spawn broke", err, "the failed start says why")

    def test_PlanHeadsRival_a_read_that_cannot_start_says_so(self):  # T-7608 review (edge)
        tid, written, _refused, err = self.rival_start(return_value=False)
        self.assertEqual(written, {tid})
        self.assertIn(f"{tid}: cold rival read not started", err, "a silent no-start left the gap open with no word")

    def test_PlanHeadsFill_a_refusal_reason_is_plain_text(self):  # T-7608 review (adversary)
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        tid = self.fm_json("task", "new", "the widget parser drops row three", "--type", "FIX", "--tier", "M",
                           "--ac", "works", "--step", "fix it")["id"]
        ask, _ = self.filler([{"id": tid, "interpretation": inter, "approach": appr,
                               "criteria": ["works :: python3 -m nosuchmod_\x1b[31mred"], "steps": ["fix it"]}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertNotIn("\x1b", gaps[tid], "an escape in a model-written verify never reaches the terminal")
        self.assertNotIn("\x1b", c.find_brief(self.p, tid).section("Log"))

    # T-8057: 284 queued lane tasks, 167 held by a plan gap: 28 fills refused for a dissent answer worded 'Adopted -',
    # ~35 for a verify naming a runner the repo lacks (pytest), and 31 heads whose only gap was a cold read never retried.
    def test_PlanHeadsFill_the_fill_and_scope_prompts_name_the_repos_own_verify_forms(self):
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        os.makedirs(os.path.join(self.repo, "tools"), exist_ok=True)
        with open(os.path.join(self.repo, "tools", "check.py"), "w") as f:
            f.write("print('ok')\n")
        old = self.fm_json("task", "new", "an old fix", "--type", "FIX", "--tier", "S",
                           "--ac", "works :: python3 tools/check.py widget", "--step", "fix it")["id"]
        b = c.find_brief(self.p, old)
        b.meta["status"] = "done"
        c.save_brief(self.p, b)
        sserve._VERIFY_FORMS.clear()
        tid = self.mtask()
        ask, prompts = self.filler([{"id": tid, "interpretation": inter, "approach": appr}])
        gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        self.assertEqual(gaps, {tid: ""})
        self.assertEqual(len(prompts), 2)
        self.assertIn("python3 tools/check.py", prompts[0], "the fill prompt names a runner the repo's done tasks ran")
        self.assertIn("python3 tools/check.py", prompts[1], "and so does the scope prompt")
        self.assertNotIn(c.TODO_MARK, prompts[1], "the verify line holds no TODO mark")
        self.assertIn("python3 tools/check.py", sserve._plan_prompt([b], [], sserve._verify_line(self.p)))
        newer = self.fm_json("task", "new", "a newer fix", "--type", "FIX", "--tier", "S",
                             "--ac", "works :: python3 tools/check.py -u admin:hunter2pw", "--step", "fix it")["id"]
        nb = c.find_brief(self.p, newer)
        nb.meta["status"] = "done"
        c.save_brief(self.p, nb)
        sserve._VERIFY_FORMS.clear()
        line = sserve._verify_line(self.p)
        self.assertIn("python3 tools/check.py", line)
        self.assertNotIn("hunter2pw", line, "a command's credential is redacted as a command, not as prose")

    def test_PlanHeadsFill_a_loosely_worded_dissent_answer_is_written_in_its_plain_form(self):
        from unittest import mock
        from sampo import cli
        tid, _gaps, _spawn = self.rival_planned()

        def land(x):
            x.meta["rival_at"] = c.now()
            x.set_section("Dissent", "- [ ] rival reading: the test data is the cause, not the parser")
        cli.mutate(self.p, tid, land, "rival")
        ask, _ = self.filler([{"id": tid, "dissent": ["Adopted - the data is the cause, so the parser stays"]}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}):
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=ask)
        b = c.find_brief(self.p, tid)
        self.assertIn("- [x] rival reading: the test data is the cause", b.section("Dissent"))
        self.assertIn("adopted: the data is the cause", b.section("Dissent"), "the answer is kept as 'adopted: why'")
        self.assertEqual(gaps[tid], "", "the answered task is freed and scoped")
        for bad in (["maybe - not sure"], ["adopted:"], ["rejected -  "], ["adoptedly so"],
                    ["Adopt or reject: undecided"], ["adopt/reject: either"], ["adopted: or rejected: and why"],
                    ["Adopted and rejected - both"], ["reject / adopt: unsure"]):
            self.assertIsNone(sserve._fill_values({"dissent": bad}, ["dissent"]), f"{bad}: undecided, never written")
        self.assertEqual(sserve._fill_values({"dissent": ["Rejected: adopting it would break the parser"]}, ["dissent"]),
                         {"dissent": ["rejected: adopting it would break the parser"]}, "a reason may name the verb")
        self.assertEqual(sserve._fill_values({"dissent": ["REJECT. the parser is the cause"]}, ["dissent"]),
                         {"dissent": ["rejected: the parser is the cause"]})

    def test_PlanHeadsRival_a_planned_head_whose_only_gap_is_the_cold_read_starts_it_with_no_fill(self):
        from unittest import mock
        from sampo import lanes
        tid, gaps, _spawn = self.rival_planned()
        self.assertIn("cold rival read", gaps[tid])
        sserve._COLD_READS[(self.p.root, tid)] -= sserve.PLAN_RETRY  # the lost start is PLAN_RETRY old (or a new run)
        prompts = []
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            gaps = sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: prompts.append(pr) or "{}")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the read a lost start left due is started on the next pass")
        self.assertEqual(prompts, [], "nothing to fill or scope: no model call")
        self.assertIn("cold rival read", gaps[tid])

    def test_PlanHeadsRival_a_started_cold_read_is_not_started_again_until_PLAN_RETRY_passes(self):
        from unittest import mock
        from sampo import lanes
        tid, _gaps, _spawn = self.rival_planned()
        sserve._COLD_READS.clear()
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            for _ in range(3):  # an empty reply leaves the read due: each pass would pay for another read
                sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 1, "one start per PLAN_RETRY, however many passes find it still due")
            sserve._COLD_READS[(self.p.root, tid)] -= sserve.PLAN_RETRY
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 2, "PLAN_RETRY after the start, a read still due is started again")
            spawn.return_value = False
            sserve._COLD_READS.clear()
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            sserve.plan_heads(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 4, "a start that did not happen (one already running) is retried next pass")


class MergeHubs(RunCase):
    """T-7339: a file git merges by union or by a merge driver the repo configures never conflicts, so it is a hub: a
    lane's MASTER.md or docs/map edit held every queued task whose co-change companions name them (64 holds an hour)."""

    def test_MergeHubs_a_file_merged_by_union_or_a_configured_driver_is_a_hub_and_others_are_not(self):
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("CHANGELOG.md merge=union\nMASTER.md merge=sampo-map\ndocs/map/*.md merge=sampo-map\n"
                    "src/x.py merge=nosuch\n")
        for name in ("CHANGELOG.md", "MASTER.md", "docs/map/a.md", "src/x.py", "src/y.py"):
            os.makedirs(os.path.dirname(os.path.join(self.repo, name)), exist_ok=True)
            with open(os.path.join(self.repo, name), "w") as f:
                f.write("x\n")
        subprocess.run(["git", "-C", self.repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "attrs"], check=True)
        subprocess.run(["git", "-C", self.repo, "config", "merge.sampo-map.driver", "true %O %A %B"], check=True)
        p = c.find_project(self.repo)
        hubs = sserve._hubs(p)
        self.assertEqual(hubs[:2], ("changelog.d", "CHANGELOG.md"))
        self.assertIn("MASTER.md", hubs)
        self.assertIn("docs/map/*.md", hubs)
        for name in ("MASTER.md", "docs/map/a.md", "./docs/map/a.md"):
            self.assertTrue(sserve._hub(name, hubs), name)
        for name in ("src/x.py", "src/y.py", "docs/map/sub/a.md", "docs/map/a.txt", "x/MASTER.md.bak"):
            self.assertFalse(sserve._hub(name, hubs), "a driver nobody configured merges as text: two edits would conflict")
        self.assertTrue(sserve._hub("x/MASTER.md", hubs), "a slashless pattern matches its basename at any depth")
        with open(os.path.join(self.repo, ".gitattributes"), "a") as f:
            f.write("MASTER.md -merge\n")
        self.assertNotIn("MASTER.md", sserve._hubs(p), "a later line for the same pattern wins, and the read follows it")
        self.assertIn("docs/map/*.md", sserve._hubs(p))
        self.assertEqual(sserve._footprint(["src/y.py"], {"src/y.py": ["MASTER.md", "docs/map/a.md", "src/x.py"]}, hubs),
                         ["src/y.py", "src/x.py"], "a map companion never keeps two tasks apart")


class ReexecCase(ForemanTestCase):  # T-7360, T-9285: the rig the re-exec tests share (a stub claude, the merge stand-in, the pool)
    """T-7360: sampo run never loaded landed code. Its pick loop now hands its live sessions to a re-exec'd image between
    rounds (never during a merge, never with a finished watcher unprocessed); the new image adopts them by pid and goes
    on, and a refused exec keeps the run as it was. The stub claude is the one test_parallel uses."""

    def setUp(self):
        from unittest import mock
        from sampo import core as c
        super().setUp()
        from sampo import serve
        # Default: the code has not changed, so no test execs the test runner. Re-exec tests patch it to True.
        patch = mock.patch.object(c, "code_changed", return_value=False)
        patch.start()
        self.addCleanup(patch.stop)
        # The checkout under test is whole: the settle and import probe have their own tests (self.exec_ready).
        self.exec_ready = serve._exec_ready
        ready = mock.patch.object(serve, "_exec_ready", return_value=True)
        ready.start()
        self.addCleanup(ready.stop)
        self.uhome, self.bin, self.log = (os.path.join(self.tmp, x) for x in ("uhome", "bin", "sessions.log"))
        os.makedirs(self.uhome)
        os.makedirs(self.bin)
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" > "work-$t.txt"\nsleep 1\n'
                            f'{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        self.fm("init")

    def stub(self, name, body):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n" + body)
        os.chmod(path, 0o755)

    def env(self):
        return {"HOME": self.uhome, "PATH": self.bin + os.pathsep + os.environ["PATH"]}

    def task(self, title, scope):
        self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--scope", scope, "--ac", "ok :: true",
                "--step", "a")

    def events(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()

    def live(self):
        ev = self.events()
        return sum(1 for ln in ev if ln.startswith("start ")) - sum(1 for ln in ev if ln.startswith("end "))

    def merge_open(self):
        last = [ln for ln in self.events() if ln.startswith("merge-")][-1:]
        return bool(last) and last[0].startswith("merge-start")

    def merging(self, secs=0):
        """An integrate stand-in that logs its window (a merge in flight is open between merge-start and merge-end)."""
        def integrate(p, tid, path, timing=None):
            with open(self.log, "a") as f:
                f.write(f"merge-start {tid}\n")
            time.sleep(secs)
            self.fm("lane", "rm", tid, check=False)  # a merge removes the lane it landed (_integrate_lane)
            with open(self.log, "a") as f:
                f.write(f"merge-end {tid}\n")
            return "merged into main"
        return integrate

    def pool(self, integrate, n=2, left=2, handoff=None):
        """serve._run_pool in-process on the stub claude. Returns (tasks finished, the pool's stdout)."""
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        buf = io.StringIO()
        args = SimpleNamespace(timeout=1, _handoff=handoff)
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", integrate))
            st.enter_context(contextlib.redirect_stdout(buf))
            res = serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, n, left)
        return res[0], buf.getvalue()

    def planner(self, scope):
        """T-7119: the planning call's stand-in: every task the prompt lists is scoped to one tracked file."""
        def haiku(prompt, system=None):
            return json.dumps({"plans": [{"id": i, "scope": [scope], "verify": ["true"]}
                                         for i in re.findall(r"^Task (T-\d+):", prompt, re.M)]})
        return haiku

    def tracked_file(self, p):
        from sampo import core as c
        return [f for f in c._git(p.root, "ls-files", timeout=30).splitlines() if f][0]

class PoolHeldResume(ReexecCase):  # T-9685 review round 2: a kept lane a pilot holds is dropped, never a slot's hold
    def test_a_held_kept_lane_does_not_stall_the_free_slots_a_runnable_task_takes(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import pilotsig, serve
        self.task("held", "work-T-0001.txt")
        self.fm("task", "new", "tidy the part", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "fix it")
        p = c.find_project(self.repo)
        briefs = c.load_briefs(p)
        held_b = next(b for b in briefs if b.meta.get("scope"))
        held = held_b.id
        runnable = next(b.id for b in briefs if not b.meta.get("scope"))
        tracked = self.tracked_file(p)
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" >> "{tracked}"\n'
                            f'{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        waits = []
        real_wait = serve._wait_timeout

        def recorded(deferred, free_now):  # the wait the pool chose for each tick
            waits.append(deferred)
            return real_wait(deferred, free_now)
        args = SimpleNamespace(timeout=1, _handoff=None)
        buf = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_kept_lanes", lambda p_, skip_: [(held_b, self.tmp)]))
            st.enter_context(mock.patch.object(pilotsig, "held", lambda b: b.id == held))  # a lane pilot holds it
            st.enter_context(mock.patch.object(serve, "_wait_timeout", recorded))
            st.enter_context(mock.patch.object(serve, "_haiku_plan", self.planner(tracked)))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging()))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "LOAD_RETRY_S", 0))
            st.enter_context(mock.patch.object(serve, "LOAD_TRIES", 2))
            st.enter_context(contextlib.redirect_stdout(buf))
            try:
                serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 2, 2)
            except SystemExit:  # the held lane deferring every tick ends the pool here: the start below is what fails
                pass
        self.assertTrue(any(ln.startswith(f"start {runnable} ") for ln in self.events()),
                        f"the free slot starts the runnable task on the first tick\n{buf.getvalue()}")
        self.assertFalse(any(ln.startswith(f"start {held} ") for ln in self.events()), "the pilot's lane gets no worker")
        self.assertFalse(any(waits), "no LOAD_RETRY wait is chosen for a tick the held lane was dropped on")


class ReexecHandoff(ReexecCase):  # T-7360: the handoff's tests (the rig above is ReexecCase)
    def test_a_busy_resume_holds_the_free_slot_so_no_new_task_starts_that_tick(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("resumed", "work-T-0001.txt")
        self.fm("task", "new", "tidy the part", "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it")
        p = c.find_project(self.repo)
        briefs =c.load_briefs(p)
        resumed = next(b for b in briefs if b.meta.get("scope"))
        unscoped = next(b for b in briefs if not b.meta.get("scope"))
        calls = []

        def busy(p_, b, resume=False):  # the resumed lane's start is busy: every start returns False
            calls.append(b.id)
            return False
        args = SimpleNamespace(timeout=1, _handoff=None)
        buf = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(serve, "_kept_lanes", lambda p_, skip_: [(resumed, self.tmp)]))
            st.enter_context(mock.patch.object(serve, "_clear_return", busy))
            st.enter_context(mock.patch.object(serve, "_haiku_plan", self.planner(self.tracked_file(p))))
            st.enter_context(mock.patch.object(serve, "LOAD_RETRY_S", 0))
            st.enter_context(mock.patch.object(serve, "LOAD_TRIES", 2))
            st.enter_context(contextlib.redirect_stdout(buf))
            with self.assertRaises(SystemExit):  # the host stays "loaded": the pool gives up after LOAD_TRIES
                serve._run_pool(p, args, {}, os.path.join(self.tmp, "run.log"), set(), set(), False, 1, 1)
        self.assertEqual(set(calls), {resumed.id}, "the resume holds the slot: no new task starts while it is busy")
        self.assertNotIn(unscoped.id, calls)

    def test_a_free_slot_with_no_head_starts_the_unscoped_backlog_task_in_one_pass(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.fm("task", "new", "tidy the part", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "fix it")
        p = c.find_project(self.repo)
        tid =next(b.id for b in c.load_briefs(p) if not b.meta.get("scope"))
        tracked = self.tracked_file(p)  # the planner scopes to a tracked file, so the stub session writes that one
        fm = f"{sys.executable} {FM}"
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {self.log}\n{fm} focus $t >/dev/null\n'
                            f'echo "$t" >> "{tracked}"\n'
                            f'{fm} task finish $t --run true --audit "self check" --commit "work $t" >/dev/null\n'
                            f'echo "end $t" >> {self.log}\n')
        with mock.patch.object(serve, "_haiku_plan", self.planner(tracked)):
            _, out = self.pool(self.merging(), n=1, left=1)  # the stub's finish may be refused: only the start is asserted
        self.assertTrue(any(ln.startswith(f"start {tid} ") for ln in self.events()),
                        f"the one planning pass scopes the task and the free slot starts it\n{out}")

    def test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge(self):
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        p = c.find_project(self.repo)
        seen = []

        def refused():  # the exec: what the run looks like at the moment it would hand over
            seen.append({"merge": self.merge_open(), "live": self.live(),
                         "handoff": os.path.exists(serve._handoff_path(p))})
            return False

        # T-9285: a drain starts no session, so the code is seen changed once a session has started (it stays changed)
        changed = {"on": False}

        def code_changed(*a, **k):
            changed["on"] = changed["on"] or any(ln.startswith("start ") for ln in self.events())
            return changed["on"]

        with mock.patch.object(c, "code_changed", side_effect=code_changed), mock.patch.object(serve, "_exec_self", refused):
            finished, _ = self.pool(self.merging(secs=2))
        self.assertEqual(finished, 2)
        self.assertTrue(seen, "the pool asked to hand over once code changed")
        self.assertFalse(any(s["merge"] for s in seen), f"no hand-over while a merge is in flight: {seen}")
        self.assertTrue(all(s["handoff"] for s in seen), f"the handoff is on disk before the exec: {seen}")

    def test_a_refused_exec_keeps_the_sessions_and_removes_the_handoff(self):
        import errno
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        p = c.find_project(self.repo)
        seen = []

        def refuse(*a, **k):  # os.execv says no: the handoff must not outlive the attempt
            seen.append(os.path.exists(serve._handoff_path(p)))
            raise OSError(errno.EPERM, "refused")

        with mock.patch.object(c, "code_changed", return_value=True), mock.patch("os.execv", side_effect=refuse):
            finished, out = self.pool(self.merging(secs=0))
        self.assertEqual(finished, 2, "the sessions went on in this process")
        self.assertNotIn("re-exec onto new code", out, "a refused exec prints only its refusal (on stderr), never the line")
        self.assertTrue(seen and all(seen), "the handoff was written before the exec was tried")
        self.assertFalse(os.path.exists(serve._handoff_path(p)), "a refused exec removes its handoff")
        self.assertEqual(sum(1 for ln in self.events() if ln.startswith("end ")), 2)

    def test_an_adopted_session_is_watched_by_pid_like_a_child(self):
        from sampo import serve
        proc = subprocess.Popen(["sleep", "30"], start_new_session=True)
        self.addCleanup(proc.wait)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        adopted = serve._Adopted(proc.pid)
        self.assertEqual(adopted.pid, proc.pid)
        with self.assertRaises(subprocess.TimeoutExpired):
            adopted.wait(timeout=0.2)
        proc.kill()
        self.assertEqual(adopted.wait(timeout=5), -9, "its exit code, as a Popen would give it")

    def test_an_adopted_pid_that_is_not_our_child_is_waited_on_until_it_is_gone(self):
        from sampo import serve
        alive = serve._Adopted(os.getppid())  # alive, and never our child: waitpid refuses it
        with self.assertRaises(subprocess.TimeoutExpired, msg="a live non-child is not reported as exited"):
            alive.wait(timeout=0.3)
        self.assertIsNone(alive.poll())
        gone = subprocess.Popen(["true"])
        gone.wait()  # reaped here: its pid now names no process
        self.assertEqual(serve._Adopted(gone.pid).wait(timeout=1), 0, "a pid that is gone ends the wait")

    def test_an_adopted_pid_taken_by_a_later_process_ends_the_wait(self):
        from sampo import serve
        reused = serve._Adopted(os.getppid())  # alive and not our child, as a reused pid would be
        self.assertGreater(reused.ticks, 0, "its start ticks are read when it is adopted")
        reused.ticks += 1  # T-7922: the process now on the pid started later than the one adopted
        self.assertEqual(reused.wait(timeout=1), 0, "a pid another process took is not the session still running")

    def test_an_unreadable_start_time_keeps_waiting_for_a_live_adopted_pid(self):
        from unittest import mock
        from sampo import serve
        live = serve._Adopted(os.getppid())  # alive and not our child
        live.ticks = live.ticks or 1
        with mock.patch.object(serve.c, "proc_ticks", return_value=0):  # T-7922 review: /proc unreadable (fds out)
            with self.assertRaises(subprocess.TimeoutExpired, msg="a failed read is no proof the session ended"):
                live.wait(timeout=0.3)

    def test_exec_ready_needs_a_settled_tree_that_imports(self):
        lib = os.path.join(self.tmp, "lib")
        pkg = os.path.join(lib, "sampo")
        os.makedirs(pkg)

        def tree(serve_src, age):
            for name, src in (("__init__.py", ""), ("cli.py", "X = 1\n"), ("serve.py", serve_src)):
                path = os.path.join(pkg, name)
                with open(path, "w") as f:
                    f.write(src)
                os.utime(path, (time.time() - age, time.time() - age))

        tree("Y = 2\n", age=0)
        self.assertFalse(self.exec_ready(lib), "a file written just now: a merge may still be writing the rest")
        tree("Y = 2\n", age=3600)
        self.assertTrue(self.exec_ready(lib), "settled and imports: safe to exec")
        tree("def (:\n", age=3600)
        self.assertFalse(self.exec_ready(lib), "a tree that does not import is never exec'd")
        self.assertFalse(self.exec_ready(os.path.join(self.tmp, "nowhere")), "no package: no exec")

    def test_a_handed_over_session_kept_for_resume_is_not_resumed_beside_itself(self):
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        p = c.find_project(self.repo)
        path = json.loads(serve._new_lane(p, "T-0001").stdout)["path"]
        with open(os.path.join(path, "work-T-0001.txt"), "w") as f:
            f.write("partial\n")  # the lane has work, so _kept_lanes would hand it back for a resume
        serve._mark_resume(p, "T-0001", path)  # an earlier image resumed it: run_kept is on the brief
        out = open(os.path.join(self.tmp, "session.out"), "w+", errors="replace")
        self.addCleanup(out.close)
        proc = subprocess.Popen([os.path.join(self.bin, "claude")], cwd=path, start_new_session=True,
                                env=dict(os.environ, **self.env(), FOREMAN_DRIVE_TASK="T-0001"),
                                stdout=out, stderr=out)
        self.addCleanup(proc.wait)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        handoff = {"live": [{"tid": "T-0001", "pid": proc.pid, "path": path, "t0": time.monotonic(),
                             "out": os.dup(out.fileno())}], "resumed": ["T-0001"], "skip": [], "told": [],
                   "fails": 0, "finished": 0}
        finished, _ = self.pool(self.merging(secs=0), n=2, left=2, handoff=handoff)
        starts = [ln for ln in self.events() if ln.startswith("start ")]
        self.assertEqual(len(starts), 1, f"one session in the lane, never a resume beside the adopted one: {starts}")
        self.assertEqual(len(c.find_brief(p, "T-0001").meta.get("recoveries") or []), 1, "no extra recovery counted")

    def test_an_adopted_session_that_already_exited_reports_its_code(self):
        from sampo import serve
        proc = subprocess.Popen(["true"], start_new_session=True)
        self.addCleanup(proc.wait)
        time.sleep(0.3)  # exited while the handoff was being read: a zombie until someone waits
        self.assertEqual(serve._Adopted(proc.pid).wait(timeout=1), 0)

    def test_a_handoff_is_taken_once_and_only_when_it_is_ours_fresh_and_private(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        path = serve._handoff_path(p)

        serve._handoff_write(p, {"live": [], "skip": ["T-0009"], "fails": 1, "finished": 2})
        got = serve._handoff_take(p)
        self.assertEqual((got["skip"], got["fails"], got["finished"]), (["T-0009"], 1, 2))
        self.assertIsNone(serve._handoff_take(p), "taken once: the file is gone")

        def raw(**over):
            state = {"pid": os.getpid(), "at": time.time(), "live": [], "skip": []}
            state.update(over)
            with open(path, "w") as f:
                json.dump(state, f)
            os.chmod(path, 0o600)

        raw(pid=os.getpid() + 1)
        self.assertIsNone(serve._handoff_take(p), "another process's handoff is never taken")
        self.assertTrue(os.path.exists(path), "and it is left alone: its writer may still be on its way to exec")
        os.unlink(path)

        raw(at=time.time() - 3600)
        self.assertIsNone(serve._handoff_take(p), "a stale handoff is ignored")
        self.assertFalse(os.path.exists(path))

        serve._handoff_write(p, {"live": []})
        os.chmod(path, 0o664)
        self.assertIsNone(serve._handoff_take(p), "a group-writable handoff is not trusted")
        self.assertFalse(os.path.exists(path))

        real = os.path.join(self.tmp, "real.json")
        with open(real, "w") as f:
            json.dump({"pid": os.getpid(), "at": time.time(), "live": []}, f)
        os.symlink(real, path)
        self.assertIsNone(serve._handoff_take(p), "a symlinked handoff is not followed")

    def test_the_inherited_lock_is_the_run_lock_or_nothing(self):
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        fd = os.open(os.path.join(p.dir, "run.lock"), os.O_RDWR | os.O_CREAT, 0o644)
        f = serve._inherited_lock(p, fd)
        self.assertIsNotNone(f, "the run.lock fd the old image held")
        self.addCleanup(f.close)
        self.assertEqual(f.fileno(), fd)
        other = os.open(os.path.join(self.tmp, "other.lock"), os.O_RDWR | os.O_CREAT, 0o644)
        self.addCleanup(os.close, other)
        self.assertIsNone(serve._inherited_lock(p, other), "any other file's fd is refused")
        self.assertIsNone(serve._inherited_lock(p, 999999), "a closed fd is refused")

    def test_a_handed_over_session_is_adopted_and_finished_not_started_again(self):
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        p = c.find_project(self.repo)
        path = json.loads(serve._new_lane(p, "T-0001").stdout)["path"]
        out = open(os.path.join(self.tmp, "session.out"), "w+", errors="replace")
        self.addCleanup(out.close)
        proc = subprocess.Popen([os.path.join(self.bin, "claude")], cwd=path, start_new_session=True,
                                env=dict(os.environ, **self.env(), FOREMAN_DRIVE_TASK="T-0001"),
                                stdout=out, stderr=out)
        self.addCleanup(proc.wait)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        handoff = {"live": [{"tid": "T-0001", "pid": proc.pid, "path": path, "t0": time.monotonic(),
                             "out": os.dup(out.fileno())}], "skip": [], "told": [], "fails": 0, "finished": 0}
        finished, _ = self.pool(self.merging(secs=0), n=1, left=1, handoff=handoff)
        self.assertEqual(finished, 1, "the adopted session's task landed")
        starts = [ln for ln in self.events() if ln.startswith("start ")]
        self.assertEqual(len(starts), 1, f"the pool did not start the task a second time: {starts}")
        self.assertEqual(sum(1 for ln in self.events() if ln == "end T-0001"), 1)

    def test_cmd_run_takes_a_handoff_with_no_live_session_and_stops_when_nothing_is_queued(self):
        import argparse
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        serve._handoff_write(p, {"live": [], "skip": ["T-0009"], "told": [], "fails": 1, "finished": 2})
        args = argparse.Namespace(all_projects=False, task=None, sandbox=False, no_sandbox=True, project=p.slug,
                                  runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=2, max=5, timeout=1,
                                  stall=20, models=None, fit=False, once=False, serve=False)
        seen = []

        def pool(p_, a, models, log, skip, told, fit, n, left, fails=0):
            seen.append({"skip": set(skip), "fails": fails, "handoff": a._handoff})
            return 0, 0, False

        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        # _inhibit re-execs the run under systemd-inhibit (T-0955): this test is no run, so it must not exec the runner
        with mock.patch.object(serve, "_inhibit"), mock.patch.object(serve, "_run_pool", side_effect=pool):
            serve._cmd_run(args)
        # a handoff with no live session is not pool work: nothing is queued, so the run ends without the pool
        self.assertEqual(seen, [], "no live session and nothing queued: the pool is not entered")
        self.assertFalse(os.path.exists(serve._handoff_path(p)), "taken, so not read again")

    def test_a_moved_control_pin_is_a_reason_to_hand_over_on_its_own(self):
        from unittest import mock
        from sampo import serve
        with mock.patch.object(serve, "_pin_sha", return_value="new"):
            self.assertTrue(serve._reexec_due("old"), "the pin moved since the run started")
            self.assertFalse(serve._reexec_due("new"), "the pin is the one the run started on, and no code changed")

    def test_a_serial_run_takes_changed_code_before_its_first_session(self):
        import argparse
        import contextlib
        import io
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        p = c.find_project(self.repo)
        seen = []

        def refused():  # the exec attempt: the default run (one at a time) asks before any session starts
            seen.append(len(self.events()))
            return False

        args = argparse.Namespace(all_projects=False, task=None, sandbox=False, no_sandbox=True, project=p.slug,
                                  runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=1, max=5, timeout=1,
                                  stall=20, models=None, fit=False, once=False, serve=False)
        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        with mock.patch.object(c, "code_changed", return_value=True), mock.patch.object(serve, "_exec_self", refused), \
                mock.patch.object(serve, "_inhibit"), \
                mock.patch.object(serve, "_claude_cmd", lambda *a: [os.path.join(self.bin, "claude")]), \
                contextlib.redirect_stdout(io.StringIO()):
            serve._cmd_run(args)
        self.assertEqual(seen, [0], "asked once, before the first session")
        self.assertEqual(sum(1 for ln in self.events() if ln.startswith("end ")), 2, "refused: the run went on serially")

    def test_a_handed_over_pool_keeps_its_usage_limit(self):
        self.task("one", "work-T-0001.txt")
        self.task("two", "work-T-0002.txt")
        finished, _ = self.pool(self.merging(), n=2, left=2, handoff={"live": [], "limited": True, "finished": 0})
        self.assertEqual(finished, 0)
        self.assertEqual([ln for ln in self.events() if ln.startswith("start ")], [],
                         "a usage limit hit before the re-exec still holds: no session starts")


# T-6601: one regression test per batch member (the batch's criteria select them by these class names)
class Handover(Exception):  # T-9285: the exec in a test: it stops the run where a real exec would replace the image
    pass


class ReexecDrain(ReexecCase):  # T-9285: a due re-exec drains the merges: none new, the queued ones carried to the new image
    def test_a_due_exec_cancels_the_queued_merges_and_the_new_image_merges_them_first(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        log = os.path.join(self.tmp, "run.log")
        changed = {"on": False}  # the code changes once a merge is under way and all three sessions have ended; it stays changed
        exec_seen = []

        def code_changed(*a, **k):
            if not changed["on"]:
                changed["on"] = self.merge_open() and sum(1 for ln in self.events() if ln.startswith("end ")) >= 3
            return changed["on"]

        def exec_stub(*a, **k):  # the exec: what the run looks like at the moment it would replace the image
            exec_seen.append({"merges": [ln.split()[1] for ln in self.events() if ln.startswith("merge-start")],
                              "open": self.merge_open(), "live": self.live()})
            raise Handover()

        out = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "CODE_CHECK_S", 0.2))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(secs=2)))
            st.enter_context(contextlib.redirect_stdout(out))
            with self.assertRaises(Handover):
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, log, set(), set(), False, 3, 3)
        first = exec_seen[0]
        self.assertEqual(len(first["merges"]), 1, f"one merge ran before the exec; the queued two were cancelled: {first}")
        self.assertFalse(first["open"], "the exec came once the running merge had ended")
        self.assertEqual(first["live"], 0)
        hand = serve._handoff_take(p) or {}
        carried = [m["tid"] for m in hand.get("to_merge") or []]
        self.assertEqual(sorted(carried), sorted(set(c_.id for c_ in c.load_briefs(p)) - set(first["merges"])),
                         f"the two queued lanes are carried in the handoff: {hand}")
        announce = hand.get("announce") or ""  # T-9285: the new image prints this line as it takes the handoff
        self.assertIn("fm run: re-exec onto new code: live none", announce, f"the handoff carries the line: {hand}")
        for tid in carried:
            self.assertIn(tid, announce, "the line names each carried merge")
        self.assertNotIn("re-exec onto new code", out.getvalue(), "the old image prints no line: it would be printed before the exec")
        second = io.StringIO()
        with contextlib.ExitStack() as st:  # the new image: the code is as it is now, the carried merges go first
            st.enter_context(mock.patch.object(c, "code_changed", return_value=False))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(secs=0)))
            st.enter_context(contextlib.redirect_stdout(second))
            finished, _, _ = serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=hand), {}, log, set(), set(), False, 3, 2)
        starts = [ln.split()[1] for ln in self.events() if ln.startswith("merge-start")]
        self.assertEqual(starts[1:], carried, f"the new image merges the carried lanes first, in order: {starts}")
        self.assertEqual(finished, 2, "both carried lanes landed on the new image")

    def test_a_drain_starts_no_lane_while_a_merge_runs_and_the_pool_holds_to_max(self):  # T-9285 review: n=2, max=2, 3 tasks
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        changed = {"on": False}  # changed once a merge is under way and a lane has ended; it stays changed (a drain)
        exec_seen = []

        def code_changed(*a, **k):
            if not changed["on"]:
                changed["on"] = self.merge_open() and sum(1 for ln in self.events() if ln.startswith("end ")) >= 1
            return changed["on"]

        def exec_stub(*a, **k):  # the exec: the lanes started so far, and whether a merge is still open
            exec_seen.append({"starts": [ln.split()[1] for ln in self.events() if ln.startswith("start ")],
                              "live": self.live(), "open": self.merge_open()})
            raise Handover()

        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "CODE_CHECK_S", 0.2))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(secs=2)))
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            try:
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, os.path.join(self.tmp, "run.log"),
                                set(), set(), False, 2, 2)
            except Handover:
                pass
        self.assertEqual(len(exec_seen), 1, "the drain re-execs once the running merge has ended")
        self.assertEqual(len(exec_seen[0]["starts"]), 2, f"the third lane starts for no slot past max: {exec_seen}")

    def test_a_drain_that_clears_lands_the_merges_it_held_in_this_image(self):  # T-9285 review: the drain clears, nothing is lost
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        exec_seen, window = [], {"seen": False}

        def code_changed(*a, **k):  # changed only while the first merge runs: the drain is on, then it flips back off
            on = self.merge_open() and sum(1 for ln in self.events() if ln.startswith("merge-start")) == 1
            window["seen"] = window["seen"] or on
            return on

        def exec_stub(*a, **k):
            exec_seen.append(True)
            raise AssertionError("the code is not changed once the first merge has ended: no exec")

        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", side_effect=code_changed))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(mock.patch.object(serve, "CODE_CHECK_S", 0.2))
            st.enter_context(mock.patch.object(serve, "_claude_cmd", lambda *a: [os.path.join(self.bin, "claude")]))
            st.enter_context(mock.patch.object(serve, "_integrate", self.merging(secs=2)))
            st.enter_context(contextlib.redirect_stdout(io.StringIO()))
            finished, _, _ = serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {},
                                             os.path.join(self.tmp, "run.log"), set(), set(), False, 3, 3)
        self.assertTrue(window["seen"], "the drain was on while the first merge ran (the window the test relies on)")
        self.assertEqual(exec_seen, [])
        merged = [ln.split()[1] for ln in self.events() if ln.startswith("merge-start")]
        self.assertEqual(len(merged), 3, f"the merges the drain held were submitted again once it cleared: {merged}")
        self.assertEqual(finished, 3, "all three lanes landed in this image")


class ReexecIdle(ReexecCase):  # T-9285: a run with no session and no merge takes changed code too, not only when it ends
    def test_an_idle_run_with_changed_code_re_execs_before_it_returns(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        exec_seen = []

        def exec_stub(*a, **k):  # the handoff is on disk when the exec is tried: the new image prints its announce from it
            exec_seen.append(serve._handoff_take(p) or {})
            raise Handover()

        out = io.StringIO()
        with contextlib.ExitStack() as st:
            st.enter_context(mock.patch.object(c, "code_changed", return_value=True))
            st.enter_context(mock.patch.object(serve, "_exec_self", exec_stub))
            st.enter_context(contextlib.redirect_stdout(out))
            with self.assertRaises(Handover):  # the pool has nothing live and nothing to merge: it still re-execs
                serve._run_pool(p, SimpleNamespace(timeout=1, _handoff=None), {}, os.path.join(self.tmp, "run.log"),
                                set(), set(), False, 1, 0)
        self.assertEqual(len(exec_seen), 1)
        self.assertEqual(exec_seen[0].get("announce"), "fm run: re-exec onto new code: live none; carried merges none")
        self.assertNotIn("re-exec onto new code", out.getvalue(), "the old image prints nothing before its exec")


class ExportTracesConflict(ForemanTestCase):  # T-3025: --export and --traces together are refused, not one ignored
    def test_export_and_traces_together_are_refused_with_a_reason(self):
        self.fm("init")
        r = self.fm("exam", "models", "--export", os.path.join(self.tmp, "lake"), "--traces",
                    os.path.join(self.tmp, "traces"), check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("separate runs", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "traces")), "nothing is written when refused")


class ReadStateSilent(ForemanTestCase):  # T-4745: reading the state sends no notice
    def test_state_dict_never_calls_the_step_down_notice(self):
        from sampo import risk
        self.fm("init")
        p = c.find_project(self.repo)
        # T-6601: the real step_down runs (held count and line included); only its inputs are set: a spent budget, full autonomy
        with mock.patch.object(risk, "slowed", return_value="budget spent"), \
                mock.patch.object(c, "project_autonomy", return_value="full"), \
                mock.patch.object(risk, "announce") as announce, mock.patch.object(risk, "_spawn_tell") as spawn:
            self.assertIsNotNone(risk.step_down(p), "the step-down must fire, or the test proves nothing")
            c.state_dict(p)
        announce.assert_not_called()
        spawn.assert_not_called()


class CantFailFirstPlan(unittest.TestCase):  # T-4762: the first plan's check refuses a verify that can't fail
    PLAN = {"type": "FIX", "tier": "S", "title": "Fix add", "steps": ["fix add"]}

    def test_first_plan_with_an_echo_verify_is_refused(self):
        from sampo import smith
        bad = dict(self.PLAN, criteria=[{"text": "add works", "verify": "echo ok"}])
        why = smith.check_plan(bad)
        self.assertIsNotNone(why)
        self.assertIn("can't fail", why)

    def test_first_plan_with_a_real_verify_passes(self):
        from sampo import smith
        good = dict(self.PLAN, criteria=[{"text": "add works", "verify": "python3 -c 'import calc'"}])
        self.assertIsNone(smith.check_plan(good))


class HeldPathsProc(unittest.TestCase):  # T-4772: _held_paths and _busy_dirs read the PROC constant, not a literal /proc
    def test_held_paths_and_busy_dirs_walk_the_proc_constant(self):
        from sampo import lanes
        with tempfile.TemporaryDirectory() as root:
            proc = os.path.join(root, "proc")
            os.makedirs(os.path.join(proc, "self"))
            os.makedirs(os.path.join(proc, "42", "fd"))
            os.symlink("/held/cwd", os.path.join(proc, "42", "cwd"))
            os.symlink("/held/exe", os.path.join(proc, "42", "exe"))
            os.symlink("/held/file", os.path.join(proc, "42", "fd", "3"))
            with mock.patch.object(lanes, "PROC", proc):
                held = lanes._held_paths()
                busy = lanes._busy_dirs()
        self.assertEqual(sorted(held), ["/held/cwd", "/held/exe", "/held/file"])
        self.assertEqual(busy, ["/held/cwd"])

    def test_cwds_and_agent_lock_read_the_proc_constant(self):  # T-6601: two sites still said "/proc" literally
        from sampo import lanes
        with tempfile.TemporaryDirectory() as root:
            proc = os.path.join(root, "proc")
            os.makedirs(os.path.join(proc, "self"))
            os.makedirs(os.path.join(proc, "42", "fd"))
            os.symlink("/held/cwd", os.path.join(proc, "42", "cwd"))
            # /proc/N/stat: the start time is field 22, the 20th token after the ")" of the command name
            with open(os.path.join(proc, "42", "stat"), "w") as f:
                f.write("42 (claude) S " + " ".join(["0"] * 18) + " 777 0\n")
            with mock.patch.object(lanes, "PROC", proc):
                self.assertEqual(lanes._cwds(), ["/held/cwd"])
                self.assertFalse(lanes.agent_lock_dead("claude agent agent-x (pid 42 start 777)"))
                self.assertTrue(lanes.agent_lock_dead("claude agent agent-x (pid 42 start 999)"))


class PlanAnswerNoKeyError(CodeCase):  # T-4790: a whole replacement that answers is not read as a plan (no KeyError)
    def test_a_whole_replacement_that_answers_is_not_taken_as_the_plan(self):
        from test_smith_repair import DONE, FIRST, FIX_EDIT
        self.serve("openai", plan(FIRST), {"text": "I do not know"},
                   {"text": json.dumps({"answer": "no change needed"})}, FIX_EDIT, DONE, CLOSE)
        r = self.code("fix add", "--model", "fake", check=False)
        self.assertNotIn("KeyError", r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class FirstStateHeldByCheck(unittest.TestCase):  # T-5310: a held lane named --first says it is held by its check
    def test_a_held_lane_says_what_its_check_holds_it_for(self):
        from sampo import train
        held = "held by its check: the land's checks run first (T-4013)"
        self.assertEqual(train._first_state(None, "T-1", "", set(), held_why=held), held)
        self.assertEqual(train._first_state(None, "T-1", "parked for a red check", set(), held_why=held),
                         "parked: parked for a red check")


class ForgeCssOrphans(unittest.TestCase):  # T-5311: every class a forge.css rule styles is in the landing's markup
    def test_the_forge_rules_name_only_classes_the_markup_uses(self):
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
        css = read_text(os.path.join(root, "site", "forge.css"))
        markup = read_text(os.path.join(root, "site", "index.html")) + read_text(os.path.join(root, "site", "build.py"))
        self.assertNotRegex(css, r"\.cue\b|@keyframes cue\b|animation:cue\b",
                            "no markup has class cue, so no .cue rule or its keyframes may stay")
        for cls in ("copy", "also", "acts", "side", "label", "text", "record", "foot"):
            self.assertRegex(markup, r'class="[^"]*\b%s\b' % cls, f"forge.css styles .{cls}, which no markup uses")


class ImportGuardWriteMeta(unittest.TestCase):  # T-5312: `from sampo.core import(write_meta as w)` is a reference
    def test_a_parenthesised_import_is_read_as_a_reference(self):
        import ast
        from sampo import wired
        src = "def write_meta(p, x):\n    pass\n\ndef set_panic(on):\n    pass\n"
        g = wired.Graph({"core": ast.parse(src)}, {"core": ast.parse(src)})
        refs = wired.text_refs(g, "from sampo.core import(write_meta as w); w(p,1)")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo.core import set_panic")
        self.assertTrue(any("set_panic" in str(x) for x in refs), refs)

    def test_every_name_in_an_import_list_is_a_reference(self):  # T-6601: the second name of a list was missed
        import ast
        from sampo import wired
        src = "def write_meta(p, x):\n    pass\n\ndef set_panic(on):\n    pass\n"
        g = wired.Graph({"core": ast.parse(src)}, {"core": ast.parse(src)})
        refs = wired.text_refs(g, "from sampo.core import set_panic, write_meta")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo.core import (\n    set_panic,\n    write_meta as w,\n)")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo import core, wired\ncore.write_meta(p, 1)")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)

    def test_a_backslash_continued_import_list_is_read_whole(self):  # T-6601: `\` + newline left set_panic unseen
        import ast
        from sampo import wired
        src = "def write_meta(p, x):\n    pass\n\ndef set_panic(on):\n    pass\n"
        g = wired.Graph({"core": ast.parse(src)}, {"core": ast.parse(src)})
        refs = wired.text_refs(g, "from sampo.core import \\\n    set_panic\n")
        self.assertTrue(any("set_panic" in str(x) for x in refs), refs)
        refs = wired.text_refs(g, "from sampo.core import \\\n    set_panic, \\\n    write_meta\n")
        self.assertTrue(any("write_meta" in str(x) for x in refs), refs)


class ColdRead(RunCase):  # T-9262: a planned head whose only gap is a cold rival read gets its read from the fill pass
    """T-9262: _fill_plans starts the cold rival read of each head its fill leaves alone (no fillable gap), at most
    COLD_READS_PER_PASS a pass, and a head with fillable gaps still goes to the model call."""

    def setUp(self):
        super().setUp()
        for name in ("src/a.py", "src/b.py", "src/c.py"):
            path = os.path.join(self.repo, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("x = 1\n")
        subprocess.run(["git", "-C", self.repo, "add", "src"], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "sources"], check=True)
        self.p = c.find_project(self.repo)

    def mtask(self, title="the widget parser drops its last row"):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "M", "--ac", "works :: true",
                            "--step", "fix it")["id"]

    def filler(self, plans, scope=("src/a.py",)):
        """A stub model: the fill prompt (it shows the skeleton's marks) gets `plans`, the scope prompt a scope."""
        prompts = []

        def ask(prompt):
            prompts.append(prompt)
            if c.TODO_MARK in prompt:
                return json.dumps({"plans": plans})
            ids = re.findall(r"^Task (T-\d+):", prompt, re.M)
            return json.dumps({"plans": [{"id": i, "scope": list(scope), "verify": ["true"]} for i in ids]})
        return ask, prompts

    def cold_heads(self, n):
        """n approved L tasks whose plans the fill writes, leaving only the cold rival read (its start mocked away)."""
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ids = [self.fm_json("task", "new", f"the widget parser drops row {i}", "--type", "FIX", "--tier", "L",
                            "--ac", "works :: true", "--step", "fix it")["id"] for i in range(n)]
        for tid in ids:
            self.fm("task", "set", tid, "approved=true")
        ask, _ = self.filler([{"id": t, "interpretation": inter, "approach": appr, "risks": risks} for t in ids])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True):
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, t) for t in ids], ask=ask)
        self.assertEqual(written, set(ids), refused)
        sserve._COLD_READS.clear()
        return ids

    def test_cold_read_a_planned_head_whose_only_gap_is_the_cold_read_gets_one_read_from_the_fill_pass(self):
        from unittest import mock
        from sampo import lanes
        (tid,) = self.cold_heads(1)
        calls = []
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, _refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)],
                                                   ask=lambda pr: calls.append(pr) or "{}")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the fill pass starts the read of the head it left alone")
        self.assertEqual(calls, [], "nothing to fill: no model call")
        self.assertEqual(written, set())

    def test_cold_read_a_second_pass_within_PLAN_RETRY_starts_no_read_for_the_same_head(self):
        from unittest import mock
        from sampo import lanes
        (tid,) = self.cold_heads(1)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            for _ in range(2):
                sserve._fill_plans(self.p, [c.find_brief(self.p, tid)], ask=lambda pr: "{}")
        spawn.assert_called_once()

    def test_cold_read_at_most_COLD_READS_PER_PASS_heads_start_a_read_in_one_pass(self):
        from unittest import mock
        from sampo import lanes
        ids = self.cold_heads(6)
        self.assertEqual(sserve.COLD_READS_PER_PASS, 4)
        briefs = [c.find_brief(self.p, t) for t in ids]
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
            self.assertEqual(spawn.call_count, 4, "one pass starts COLD_READS_PER_PASS reads, the rest wait a pass")
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual([a[0][1].id for a in spawn.call_args_list], ids,
                         "the next pass starts the two left, and none of the four again")

    def test_cold_read_plan_heads_adds_no_read_beyond_the_fill_pass_cap(self):
        from unittest import mock
        from sampo import lanes
        ids = self.cold_heads(6)
        briefs = [c.find_brief(self.p, t) for t in ids]
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            sserve.plan_heads(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual(spawn.call_count, sserve.COLD_READS_PER_PASS, "the pass starts no more reads than the cap")

    def test_cold_read_a_head_with_fillable_gaps_still_goes_to_the_model_call(self):
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        inter, appr = valid_m_plan()
        (cold,) = self.cold_heads(1)
        fill = self.mtask()
        ask, prompts = self.filler([{"id": fill, "interpretation": inter, "approach": appr}])
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, _refused = sserve._fill_plans(self.p, [c.find_brief(self.p, cold), c.find_brief(self.p, fill)],
                                                   ask=ask)
        self.assertEqual(written, {fill})
        self.assertIn(f"Task {fill}:", prompts[0], "the head with a fillable gap goes to the model call")
        self.assertNotIn(f"Task {cold}:", prompts[0], "the cold-only head does not")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, cold, "and the cold-only head's read starts")

    def test_cold_read_a_head_whose_fill_is_refused_still_starts_its_read(self):  # T-9262 review: fill refused, not written
        from unittest import mock
        from sampo import lanes
        tid = self.fm_json("task", "new", "the widget parser drops row refused", "--type", "FIX", "--tier", "L",
                           "--ac", "works :: true", "--step", "fix it")["id"]
        self.fm("task", "set", tid, "approved=true")
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, refused = sserve._fill_plans(self.p, [c.find_brief(self.p, tid)],
                                                  ask=lambda pr: json.dumps({"plans": []}))
        self.assertEqual(written, set())
        self.assertIn(tid, refused, "its fill entry is refused: nothing written for it")
        spawn.assert_called_once()
        self.assertEqual(spawn.call_args[0][1].id, tid, "the refused head's cold rival read still starts this pass")

    def l_tasks(self, n, tag):
        """n approved L tasks, none planned: the fill of a pass writes them."""
        ids = [self.fm_json("task", "new", f"the widget parser drops row {tag} {i}", "--type", "FIX", "--tier", "L",
                            "--ac", "works :: true", "--step", "fix it")["id"] for i in range(n)]
        for tid in ids:
            self.fm("task", "set", tid, "approved=true")
        return ids

    def test_cold_read_a_refused_start_does_not_use_up_the_pass_budget(self):  # T-9262 review: only a True start counts
        from unittest import mock
        from sampo import lanes
        ids = self.cold_heads(6)
        briefs = [c.find_brief(self.p, t) for t in ids]
        refusals = [False] * sserve.COLD_READS_PER_PASS + [True] * (len(ids) - sserve.COLD_READS_PER_PASS)
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", side_effect=refusals) as spawn:
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual([a[0][1].id for a in spawn.call_args_list], ids,
                         "the four refused starts leave the budget: heads 5 and 6 are tried in this pass too")
        self.assertEqual({t for (_root, t) in sserve._COLD_READS}, set(ids[4:]), "and only their two reads are recorded")

    def test_cold_read_written_heads_and_cold_only_heads_share_one_pass_budget(self):  # T-9262 review: one budget, written first
        from unittest import mock
        from sampo import lanes
        from helpers import valid_m_plan
        cold = self.cold_heads(4)  # planned by a planner, so held only by the cold read
        new = self.l_tasks(4, "fresh")  # the fill of this pass writes these
        inter, appr = valid_m_plan()
        risks = "a parser change drops the last row again: revert the commit, the parser is one function"
        ask, _ = self.filler([{"id": t, "interpretation": inter, "approach": appr, "risks": risks} for t in new])
        briefs = [c.find_brief(self.p, t) for t in cold + new]  # the cold-only heads come first in the list
        with mock.patch.dict(os.environ, {"FOREMAN_NO_RIVAL": "0"}), \
                mock.patch.object(lanes, "_rival_spawn", return_value=True) as spawn:
            written, _refused = sserve._fill_plans(self.p, briefs, ask=ask)
            self.assertEqual(written, set(new))
            self.assertEqual([a[0][1].id for a in spawn.call_args_list], new,
                             "the written heads take the pass's four reads first; the cold-only heads wait")
            sserve._fill_plans(self.p, briefs, ask=lambda pr: "{}")
        self.assertEqual([a[0][1].id for a in spawn.call_args_list], new + cold,
                         "the next pass starts the cold-only heads' reads, not the written heads' again")


class ScopedGapRetry(RunCase):  # T-9691: a scoped planned head held by a lane gap waits PLAN_RETRY, never the whole run
    def task(self, title, approach=True, tier="M", scope="x.py"):
        from helpers import valid_m_plan
        interpretation, plan = valid_m_plan()
        args = ["task", "new", title, "--type", "FEATURE", "--tier", tier, "--interpretation", interpretation,
                "--ac", "works :: true", "--step", "fix it", "--scope", scope, "--json"]
        if approach:
            args += ["--approach", plan]
        return json.loads(self.fm(*args).stdout)["id"]

    def test_a_scoped_head_held_by_a_lane_gap_names_its_gap_and_is_planned_again_after_PLAN_RETRY(self):
        gappy = self.task("Scoped gap", approach=False)  # scoped, with an Approach gap the fill pass may write
        self.fm("serve", env=self.env())
        self.stub("claude", self.finisher)
        out = self.fm("run", check=False, env=self.env(FOREMAN_PLAN_RETRY="1")).stdout  # PLAN_RETRY 1 s: the wait is short
        bare = [re.sub(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ ", "", l) for l in out.splitlines()]  # T-10412: each line is stamped
        lines = [l for l in bare if l.startswith(f"{gappy}: no lane can take it")]
        self.assertEqual(len(lines), 2, out)  # held, then planned again after PLAN_RETRY (the run ends after that)
        self.assertIn("Approach", lines[0], "the pool line names the gap the lane start refuses, not a default")
        self.assertNotIn("needs S/M", lines[0])
        self.assertIn("planned again in", lines[0], "held as a gap that is tried again, not skipped for the whole run")
        self.assertIn(f"fm run: {gappy} planned again in", out, "with nothing else live, the run waits for the retry")

    def test_replan_wait_is_the_scoped_held_heads_retry_once_per_run(self):
        self.assertIsNone(sserve._replan_wait({"T-1": 100.0}, set(), set(), 101.0), "no scoped head held: the run ends")
        self.assertIsNone(sserve._replan_wait({"T-1": 100.0}, {"T-1"}, {"T-1"}, 101.0), "already waited for once")
        secs, held = sserve._replan_wait({"T-1": 100.0, "T-2": 100.0}, {"T-1"}, set(), 101.0)
        self.assertEqual(held, {"T-1"}, "T-2 was not held by a lane gap: no wait for it")
        self.assertEqual(secs, 100.0 + sserve.PLAN_RETRY - 101.0)
        self.assertEqual(sserve._replan_wait({"T-1": 100.0}, {"T-1"}, set(), 100.0 + sserve.PLAN_RETRY + 5)[0], 0.0,
                         "a due head is not waited for")

    def test_replan_due_a_scoped_head_held_by_a_lane_gap_waits_PLAN_RETRY_and_is_due_after_it(self):
        from types import SimpleNamespace as NS
        every = [NS(id="T-1", meta={"scope": ["x.py"]}), NS(id="T-2", meta={"scope": ["y.py"]})]
        gapped = {"T-1": 100.0, "T-2": 100.0}
        self.assertEqual(sserve._replan_due(gapped, every, 101.0, {"T-1"}), {"T-2"},
                         "T-2 was scoped after its gap (T-7148): due at once; T-1 was scoped at its gap: it waits")
        self.assertEqual(sserve._replan_due(gapped, every, 100.0 + sserve.PLAN_RETRY - 1, {"T-1"}), {"T-2"})
        self.assertEqual(sserve._replan_due(gapped, every, 100.0 + sserve.PLAN_RETRY, {"T-1"}), {"T-1", "T-2"})

    def test_replan_due_a_task_scoped_after_its_gap_is_still_due_at_once(self):  # T-7148's shortcut, kept
        from types import SimpleNamespace as NS
        every = [NS(id="T-3", meta={"scope": ["z.py"]})]
        self.assertEqual(sserve._replan_due({"T-3": 100.0}, every, 101.0), {"T-3"})
        self.assertEqual(sserve._replan_due({"T-3": 100.0}, every, 101.0, set()), {"T-3"})

    def test_skip_reason_names_the_lane_gap_when_the_planning_pass_left_no_gap(self):
        # T-9691: a cold rival read the planning pass left is the gap, not the default 'needs S/M' line
        held = ["a cold rival read: the lane start reads the task's lines in the background"]
        self.assertIn("cold rival read", sserve._skip_reason("", held))
        self.assertEqual(sserve._skip_reason("T-1: plan gap: Approach", held), "T-1: plan gap: Approach",
                         "a gap the pass names stands as it is")
        self.assertIn("needs S/M", sserve._skip_reason("", []), "no lane gap: the default line")
        self.assertIn("(and 1 more)", sserve._skip_reason("", held + ["an approval: the user's yes"]),
                      "every held gap is counted, not only the first")

    def test_the_backlog_pass_holds_a_scoped_member_a_lane_gap_holds_for_PLAN_RETRY_not_the_next_wake(self):
        # T-9691 review (HIGH): a scoped member the backlog's fill cannot write was due at once through _replan_due
        fillable = self.task("Scoped backlog", approach=False)
        p = c.find_project(self.repo)
        every = c.load_briefs(p)
        gapped, scoped, planned, skip = {}, set(), set(), set()
        sserve._plan_backlog(p, every, set(), planned, skip, gapped, "planned again", ask=lambda pr: "{}",
                             scoped_at_gap=scoped)
        self.assertEqual(set(gapped), {fillable}, "the member the pass could not write is gapped")
        self.assertEqual(scoped, {fillable}, "and it had a scope before its gap: no shortcut")
        t0 = gapped[fillable]
        self.assertEqual(sserve._replan_due(gapped, every, t0 + 1, scoped), set(), "not replanned on the next wake")
        self.assertEqual(sserve._replan_due(gapped, every, t0 + sserve.PLAN_RETRY, scoped), {fillable})

    def test_plan_group_admits_a_scoped_task_a_fill_holds_or_only_a_cold_read_holds_and_refuses_an_approval(self):
        from unittest import mock
        fillable = self.task("Scoped fillable", approach=False)  # its Approach gap is one the fill pass writes
        cold = self.task("Scoped cold read")  # its only gap is the cold rival read (mocked below)
        approval = self.task("Scoped approval", tier="L")  # an L plan's approval: the user's, never a fill's
        free = self.task("Scoped free")  # scoped, nothing held
        real = sserve._lane_gaps

        def gaps(p, b, autonomy):
            if b.id == cold:
                return ["a cold rival read: the lane start reads the task's lines in the background"]
            return real(p, b, autonomy)
        p = c.find_project(self.repo)
        every = c.load_briefs(p)
        with mock.patch.object(sserve, "_lane_gaps", side_effect=gaps):
            group = {b.id for b in sserve._plan_group(p, None, every, set(), 16)}
        self.assertIn(fillable, group, "a scoped task whose gap a fill holds joins the planning call")
        self.assertIn(cold, group, "a scoped task whose only gap is the cold rival read joins it too")
        self.assertNotIn(approval, group, "an approval gap is refused: a model never settles it")
        self.assertNotIn(free, group, "a scoped task with no gap is not planned again")


class OneWorkerPerLane(LaneResume):  # T-9797: two open tasks kept in one lane path never get a worker there at once
    """T-5379, T-7852 and T-7914 were kept in one worktree (run_kept on each) and resumed there together on 2026-12-01: the
    pool deduped the resumes by task id, so three sessions raced on one index, its commits and the pilot's fix rounds."""

    def shared(self, n=3):
        """n open tasks that a run kept in one lane with work: the first owns the lane, the others name it as theirs."""
        first, path = self.lane("one")
        tids = [first] + [self.task(f"joined {i}") for i in range(n - 1)]
        p = c.find_project(self.repo)
        for tid in tids:
            b = c.find_brief(p, tid)
            b.meta.update(run_kept=path, lane=path)
            c.save_brief(p, b)
        return tids, path

    def test_OneWorkerPerLane_three_tasks_kept_in_one_lane_run_one_at_a_time_and_each_once(self):
        tids, path = self.shared()
        p = c.find_project(self.repo)
        self.assertEqual([lane for _, lane in sserve._kept_lanes(p, set())], [path] * 3, "the premise: three resumes, one lane")
        log = os.path.join(self.tmp, "sessions.log")
        self.stub("claude", f't=$FOREMAN_DRIVE_TASK\necho "start $t $PWD" >> {log}\nsleep 1\n'
                            f'{self.finisher}echo "end $t" >> {log}\n')
        self.fm("serve", env=self.env())
        out = self.run_fm("--parallel", "3", check=False).stdout
        running, overlaps, starts = {}, [], {}
        for line in (read_text(log).splitlines() if os.path.exists(log) else []):
            kind, tid, rest = (line.split(None, 2) + [""])[:3]
            if kind == "start":
                if any(p_ == rest for p_ in running.values()):
                    overlaps.append((tid, rest))
                running[tid] = rest
                starts[tid] = starts.get(tid, 0) + 1
            elif kind == "end":
                running.pop(tid, None)
        self.assertEqual(overlaps, [], f"two workers in one lane at once\n{out}\n{read_text(log) if os.path.exists(log) else ''}")
        self.assertEqual({t: starts.get(t, 0) for t in tids}, {t: 1 for t in tids}, out)

    def test_OneWorkerPerLane_a_path_a_live_worker_holds_is_held_and_a_free_one_is_not(self):
        from sampo import pilotsig
        tids, path = self.shared(2)
        p = c.find_project(self.repo)
        free = os.path.join(self.tmp, "elsewhere")
        self.assertIn(path, sserve._held_paths(p, {path}), "the live worker's own lane is held")
        self.assertNotIn(free, sserve._held_paths(p, {path}), "a path no live worker holds is free")
        with mock.patch.object(pilotsig, "held", return_value=True):
            self.assertIn(path, sserve._held_paths(p, set()), "a pilot round on a brief that keeps the lane holds it too")
        with mock.patch.object(pilotsig, "held", return_value=False):
            self.assertNotIn(path, sserve._held_paths(p, set()), "no pilot round, no hold")


class HeldStartWaits(ReexecCase):  # T-9797 AC2: a fresh start whose lane a pilot round holds waits, and never spawns a second session
    def test_a_fresh_start_waits_while_a_pilot_round_holds_its_lane_then_starts(self):
        import threading
        from unittest import mock
        from sampo import pilotsig, serve
        self.task("one", "work-T-0001.txt")
        held, asked, removed, go = [True], threading.Event(), threading.Event(), threading.Event()
        real_fm = serve._fm

        def hold(b):  # the pool's question about the lane; `asked` says the pool has put it
            asked.set()
            return held[0]

        def fm(cwd, *a, **kw):
            """The first `lane rm` is the refusal's: the pool stops right after it until the test has looked. Without
            the stop the pool (it retries at once) makes the lane again before the check, or has not made it yet."""
            r = real_fm(cwd, *a, **kw)
            if a[:2] == ("lane", "rm") and not removed.is_set():
                removed.set()
                go.wait(120)
            return r
        # no wall-clock wait: a refused pass retries at once (LOAD_RETRY_S), and a hold may last any number of
        # passes (LOAD_TRIES), because this test lets go of the hold itself
        for patch in (mock.patch.object(pilotsig, "held", side_effect=hold), mock.patch.object(serve, "_fm", fm),
                      mock.patch.object(serve, "LOAD_RETRY_S", 0), mock.patch.object(serve, "LOAD_TRIES", 10 ** 6)):
            patch.start()
            self.addCleanup(patch.stop)
        result = []
        worker = threading.Thread(target=lambda: result.append(self.pool(self.merging(secs=0), n=1, left=1)), daemon=True)
        worker.start()
        self.assertTrue(asked.wait(120), "the pool never asked whether the lane is held")  # an event, not a sleep
        self.assertTrue(removed.wait(120), "the pool never removed the lane its refused start made")
        self.addCleanup(go.set)
        self.assertEqual([ln for ln in self.events() if ln.startswith("start ")], [],
                         "a lane a pilot round holds gets no session")
        from sampo import core as c  # T-10254: a refused start leaves no lane on the task: core.held_elsewhere would hide it
        held_b = [b for b in c.load_briefs(c.find_project(self.repo)) if b.id == "T-0001"][0]
        self.assertFalse(held_b.meta.get("lane"), "the refused start's lane is removed, so the pool still sees the task")
        held[0] = False  # the round ends: the task's start goes ahead
        go.set()
        worker.join(120)  # the pool returns once its one task is finished and merged (left=1)
        self.assertEqual(len([ln for ln in self.events() if ln.startswith("start ")]), 1,
                         "once the hold is gone the task starts exactly once")


class MaxCapRaise(ReexecCase):  # T-9715: a pool held to zero by --max says so once; a live run's --max is raised, never shrunk
    def live_runner(self, finished, live, cap):
        """A stand-in live runner: a process that holds the project's run lock and writes its run state the way a pool
        does (its own pid, its cap and its counts). Returns the process."""
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        code = ("import fcntl, sys, time\n"
                "f = open(sys.argv[1], 'w')\nfcntl.flock(f, fcntl.LOCK_EX)\nprint('ready', flush=True)\ntime.sleep(120)\n")
        proc = subprocess.Popen([sys.executable, "-c", code, os.path.join(p.dir, "run.lock")], stdout=subprocess.PIPE,
                                text=True)
        self.addCleanup(proc.kill)
        self.assertEqual(proc.stdout.readline().strip(), "ready")
        with open(os.path.join(p.dir, serve.RUN_STATE), "w") as f:
            json.dump({"pid": proc.pid, "cap": cap, "finished": finished, "live": live}, f)
        return proc

    def test_a_pool_held_to_zero_by_max_names_it_once(self):
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        finished, out = self.pool(self.merging(secs=0), n=2, left=1)  # --max 1: one task, two more runnable wait
        self.assertEqual(finished, 1)
        line = [x for x in out.splitlines() if "--max 1 reached" in x]
        self.assertEqual(len(line), 1, out)
        self.assertIn("2 runnable wait", line[0])
        self.assertIn("fm run --max", line[0], "the line says how to raise it")

    def test_a_raise_made_while_the_pool_runs_is_read_at_its_next_tick(self):
        from sampo import core as c
        for i in (1, 2, 3):
            self.task(f"task {i}", f"work-T-000{i}.txt")
        p = c.find_project(self.repo)
        merge = self.merging(secs=0)

        def raise_then_merge(p_, tid, path, timing=None):  # the first merge lands the raise: --max 1 becomes --max 3
            c.update_meta(p_, run_cap={"pid": os.getpid(), "start": c.proc_ticks(os.getpid()), "max": 3})
            return merge(p_, tid, path, timing)

        finished, out = self.pool(raise_then_merge, n=2, left=1)
        self.assertEqual(finished, 3, "the live pool took the raised cap at its next tick and started the rest")

    def test_the_cap_a_run_holds_is_its_own_or_a_raise_for_its_own_pid(self):
        import contextlib
        from sampo import core as c
        from sampo import serve
        p = c.find_project(self.repo)
        self.assertEqual(serve._run_cap(p, 2), 2)
        c.update_meta(p, run_cap={"pid": os.getpid(), "start": c.proc_ticks(os.getpid()), "max": 4})
        self.assertEqual(serve._run_cap(p, 2), 4, "a raise for this pid is the cap; a re-exec keeps the same pid")
        self.assertEqual(serve._run_cap(p, 6), 6, "a raise never lowers a run's own --max")
        c.update_meta(p, run_cap={"pid": os.getpid() + 1, "start": c.proc_ticks(os.getpid()), "max": 9})
        self.assertEqual(serve._run_cap(p, 2), 2, "a raise for another run's pid is not this run's cap")
        c.update_meta(p, run_cap={"pid": os.getpid(), "start": c.proc_ticks(os.getpid()) + 1, "max": 9})
        self.assertEqual(serve._run_cap(p, 2), 2, "a stale raise whose pid was reused (another start time) is not this run's cap")

    def test_fm_run_max_raises_a_live_runs_cap_and_exits_zero(self):
        from sampo import core as c
        from sampo import serve
        proc = self.live_runner(finished=1, live=1, cap=2)
        r = self.fm("run", "--max", "4", check=False, env=self.env())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("from 2 to 4", r.stdout + r.stderr)
        p = c.find_project(self.repo)
        self.assertEqual(c.read_meta(p).get("run_cap"), {"pid": proc.pid, "start": c.proc_ticks(proc.pid), "max": 4})
        self.assertEqual(serve._run_cap(p, 2), 2, "this test process is not the live run: its cap is its own")

    def test_a_cap_below_the_live_finished_plus_live_is_refused_with_the_numbers(self):
        from sampo import core as c
        self.live_runner(finished=3, live=2, cap=5)
        r = self.fm("run", "--max", "4", check=False, env=self.env())
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("finished 3", r.stdout + r.stderr)
        self.assertIn("running 2", r.stdout + r.stderr)
        self.assertNotIn("run_cap", c.read_meta(c.find_project(self.repo)), "a refused raise writes nothing")

    def test_a_run_without_an_explicit_max_keeps_the_refusal_it_had(self):
        self.live_runner(finished=1, live=1, cap=2)
        r = self.fm("run", check=False, env=self.env())
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("another fm run is already working", r.stdout + r.stderr)


class PlanRetrySpan(unittest.TestCase):  # T-10009: FOREMAN_PLAN_RETRY parses or defaults; the pool line reads in s under a minute
    def test_a_positive_whole_number_is_the_retry_in_seconds(self):
        self.assertEqual(sserve._plan_retry_s("1"), 1)
        self.assertEqual(sserve._plan_retry_s(" 90 "), 90)

    def test_a_value_that_is_not_a_positive_whole_number_keeps_the_default(self):
        for raw in (None, "", "abc", "1.5", "30m", "0", "-5"):
            self.assertEqual(sserve._plan_retry_s(raw), 1800, raw)

    def test_a_huge_value_is_clamped_to_a_day_so_no_wait_outlasts_it(self):
        # T-10009 review (adversary): an operator value of 10**9 made the pool's sleep block for decades
        self.assertEqual(sserve._plan_retry_s("999999999999"), sserve.PLAN_RETRY_MAX)
        self.assertEqual(sserve._plan_retry_s("86400"), 86400)
        self.assertEqual(sserve._plan_retry_s("86401"), sserve.PLAN_RETRY_MAX)
        self.assertEqual(sserve.PLAN_RETRY_MAX, 86400)

    def test_the_span_reads_in_seconds_under_a_minute_and_minutes_above(self):
        self.assertEqual(sserve._retry_span(1), "1 s")
        self.assertEqual(sserve._retry_span(59), "59 s")
        self.assertEqual(sserve._retry_span(60), "1 min")
        self.assertEqual(sserve._retry_span(1800), "30 min")


class LadderCaptureRuns(LaneResume):  # T-9628: the FIX the ladder files for a parked lane is picked before ordinary work
    def park_stuck(self):
        stuck, path = self.lane("stuck")
        self.mark(stuck, path, status="blocked")
        return stuck, c.find_project(self.repo)

    def test_LadderCaptureRuns_a_new_ladder_capture_is_planned_and_picked_before_ordinary_planned_work(self):
        self.task("ordinary one")  # planned and older: the queue's order without the ladder's FIX
        self.task("ordinary two")
        stuck, p = self.park_stuck()
        cap = sserve._ladder(p, c.find_brief(p, stuck), "the land parked it")
        self.assertTrue(cap)
        head = sserve._next_runnable(p, set(), set())
        self.assertEqual(head.id, cap, "the ladder's FIX is the runner's next pick, ahead of ordinary work")
        self.assertEqual(c.find_brief(p, cap).status, "planned", "and it is planned, so the planning pass can take it")

    def test_LadderCaptureRuns_a_capture_filed_before_the_fix_is_planned_by_the_next_pick(self):
        from sampo import eco
        self.task("ordinary one")
        stuck, p = self.park_stuck()
        text = f"FIX: {stuck}'s lane stopped for good, and the runner won't resume it\nlane stuck: {stuck}\n"
        cap, new = eco.capture_once(p, text, "FIX", "discovered", key=f"lane stuck: {stuck}", trigger="lane-stuck",
                                    open_only=True)
        self.assertTrue(new)
        self.assertEqual(c.find_brief(p, cap.id).status, "captured", "the capture as it stood before this fix")
        self.assertEqual(sserve._next_runnable(p, set(), set()).id, cap.id)
        self.assertEqual(c.find_brief(p, cap.id).status, "planned")

    def test_LadderCaptureRuns_a_capture_for_a_closed_stuck_task_is_not_picked(self):
        from sampo import eco
        self.task("ordinary one")
        stuck, p = self.park_stuck()
        text = f"FIX: {stuck}'s lane stopped for good\nlane stuck: {stuck}\n"
        cap, _ = eco.capture_once(p, text, "FIX", "discovered", key=f"lane stuck: {stuck}", trigger="lane-stuck",
                                  open_only=True)
        self.mark(stuck, c.find_brief(p, stuck).meta["lane"], status="dropped", dead=False)
        head = sserve._next_runnable(p, set(), set())
        self.assertFalse(head and head.id == cap.id, "a moot capture stays a capture")
        self.assertEqual(c.find_brief(p, cap.id).status, "captured")

    def test_LadderCaptureRuns_under_a_slowed_budget_the_ladder_fix_still_comes_first(self):
        self.task("ordinary one")  # a small planned task: the tier sort alone would pick it first under fit
        stuck, p = self.park_stuck()
        cap = sserve._ladder(p, c.find_brief(p, stuck), "the land parked it")
        head = sserve._next_runnable(p, set(), set(), fit=True)
        self.assertEqual(head.id, cap, "fit keeps urgent ahead of a smaller ordinary task")

    def test_LadderCaptureRuns_a_muted_lane_stuck_trigger_leaves_the_capture_a_capture(self):
        from sampo import triggers
        stuck, p = self.park_stuck()
        cap = sserve._ladder(p, c.find_brief(p, stuck), "the land parked it")
        self.assertTrue(cap)
        with open(os.path.join(p.dir, "trigger-table.json"), "w", encoding="utf-8") as f:
            json.dump({"lane-stuck": {"route": "muted"}}, f)
        self.assertEqual(triggers.row(p, "lane-stuck")["route"], "muted")
        sserve._next_runnable(p, set(), set())
        self.assertEqual(c.find_brief(p, cap).status, "captured", "a muted trigger's capture is not planned")


class RunLogTimestamps(RunCase):  # T-10412: the request-to-start metric: UTC-stamped lines, a per-minute row, a status line
    STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ ")

    def scoped(self, n):
        """n tasks on disjoint files: a run with --parallel 2 takes two at once through the pool."""
        return [json.loads(self.fm("task", "new", f"Scoped {i}", "--type", "FEATURE", "--tier", "S", "--ac", "works :: true",
                                   "--step", "fix it", "--scope", f"z{i}.py", "--json").stdout)["id"] for i in range(n)]

    def test_every_line_a_run_prints_starts_with_a_utc_stamp(self):
        self.scoped(3)
        self.stub("claude", self.finisher)
        r = self.run_fm("--parallel", "2", check=False)
        lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
        self.assertTrue(lines, "the run printed nothing")
        bare = [l for l in lines if not self.STAMP.match(l)]
        self.assertEqual(bare, [], "a line without a UTC stamp")

    def test_the_stamp_goes_at_each_line_start_once_even_when_a_line_arrives_in_pieces(self):
        buf = io.StringIO()
        s = sserve._Stamped(buf)
        s.write("a")
        s.write("b\nc\n\nd")
        s.write("e\n")
        got = buf.getvalue().split("\n")
        self.assertEqual([self.STAMP.sub("", l) for l in got[:-1]], ["ab", "c", "", "de"])
        self.assertEqual(sum(1 for l in got if self.STAMP.match(l)), 3, "a blank line is bare; the others carry one stamp")
        self.assertEqual(got[-1], "")

    def test_a_stream_is_wrapped_once_across_nested_and_repeated_installs(self):
        raw = io.StringIO()
        with mock.patch.object(sys, "stdout", raw), mock.patch.object(sys, "stderr", io.StringIO()):
            with sserve._stamped(args=types.SimpleNamespace()):
                outer = sys.stdout
                with sserve._stamped(args=types.SimpleNamespace()):
                    self.assertIs(sys.stdout, outer, "the second install leaves the first")
                print("x")
            self.assertIs(sys.stdout, raw, "the installer restores the stream")
        self.assertEqual(len(self.STAMP.findall(raw.getvalue())), 1)

    def test_a_service_install_or_all_projects_run_is_not_stamped(self):
        raw = io.StringIO()
        with mock.patch.object(sys, "stdout", raw):
            with sserve._stamped(args=types.SimpleNamespace(service="install")):
                self.assertIs(sys.stdout, raw)
            with sserve._stamped(args=types.SimpleNamespace(all_projects=True)):
                self.assertIs(sys.stdout, raw)

    def test_a_string_exit_is_stamped_as_the_run_says_it(self):
        err = io.StringIO()
        with mock.patch.object(sys, "stdout", io.StringIO()), mock.patch.object(sys, "stderr", err):
            with self.assertRaises(SystemExit) as cm:
                with sserve._stamped(args=types.SimpleNamespace()):
                    sys.exit("fm run: stopping")
        self.assertEqual(cm.exception.code, 1)
        self.assertRegex(err.getvalue(), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ fm run: stopping\n$")

    def test_a_pool_run_appends_a_row_with_runnable_free_live_and_the_held_tally_beside_the_run_log(self):
        self.scoped(3)
        self.stub("claude", self.finisher)
        self.run_fm("--parallel", "2", check=False)
        path = os.path.join(c.state_dir(), "logs", f"run-{self.slug}.jsonl")
        self.assertEqual(path, sserve._metric_path(os.path.join(c.state_dir(), "logs", f"run-{self.slug}.log")))
        rows = [json.loads(l) for l in read_text(path).splitlines()]
        self.assertTrue(rows, "the first tick wrote no row")
        self.assertLessEqual(len(rows), 2, "a run of seconds writes at most the first row of its minute")
        row = rows[0]
        self.assertRegex(row["t"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        for k in ("runnable", "free", "live"):
            self.assertIn(k, row)
        self.assertIsInstance(row["held"], dict)
        self.assertEqual((row["live"], row["free"], row["runnable"]), (0, 2, 2), "the tick as it found the pool: two picked")

    def test_the_row_is_written_at_most_once_a_minute(self):
        path = os.path.join(self.tmp, "m.jsonl")
        now = [100.0]
        m = sserve._MetricLog(path, clock=lambda: now[0])
        self.assertTrue(m.row(runnable=1, free=2, live=3, held={"deps open": 1}))
        now[0] = 159.0
        self.assertFalse(m.row(runnable=9, free=9, live=9, held={}), "inside the minute: no second row")
        now[0] = 160.0
        self.assertTrue(m.row(runnable=0, free=0, live=4, held={}))
        rows = [json.loads(l) for l in read_text(path).splitlines()]
        self.assertEqual([(r["runnable"], r["free"], r["live"]) for r in rows], [(1, 2, 3), (0, 0, 4)])
        self.assertEqual(rows[0]["held"], {"deps open": 1})

    def test_a_row_that_cannot_be_written_never_stops_the_run(self):
        m = sserve._MetricLog(os.path.join(self.tmp, "no", "such", "dir", "m.jsonl"))
        self.assertFalse(m.row(runnable=1, free=1, live=0, held={}))

    def test_the_metric_file_rotates_past_its_cap(self):
        path = os.path.join(self.tmp, "m.jsonl")
        with open(path, "w") as f:
            f.write("x" * (sserve.METRIC_MAX + 1) + "\n")
        sserve._MetricLog(path).row(runnable=0, free=0, live=0, held={})
        self.assertTrue(os.path.exists(path + ".1"))
        self.assertEqual(len(read_text(path).splitlines()), 1)

    def test_the_held_back_pass_hands_back_its_tally_by_class_and_the_runnable_count(self):
        a = self.task("held by a dependency")
        b = json.loads(self.fm("task", "new", "waits", "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it",
                               "--depends", a, "--json").stdout)["id"]
        p = c.find_project(self.repo)
        out = {}
        line = sserve._held_back(p, {a}, [], None, (), out=out)
        self.assertEqual(out["tally"], {"held this run": 1, "no scope": 1}, line)
        self.assertEqual(out["runnable"], 0, "a held or dependent task is not runnable")
        self.assertEqual(c.find_brief(p, b).status, "planned")

    def test_status_names_the_top_blocking_class_from_the_newest_rows(self):
        self.serve()
        path = os.path.join(c.state_dir(), "logs", f"run-{self.slug}.jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(json.dumps({"t": "2026-12-04T10:00:00Z", "runnable": 4, "free": 2, "live": 3,
                                "held": {"unplanned": 1, "deps open": 5}}) + "\n")
            f.write(json.dumps({"t": "2026-12-04T10:01:00Z", "runnable": None, "free": 0, "live": 5, "held": {}}) + "\n")
            f.write("{torn\n")
        out = self.serve("status").stdout
        self.assertIn("top blocking class: deps open (5)", out)
        self.assertIn("2026-12-04T10:00:00Z", out)
        unit = json.loads(self.serve("status", "--json").stdout)["units"][0]
        self.assertEqual(unit["blocking"]["class"], "deps open")
        self.assertEqual(unit["blocking"]["n"], 5)
        self.assertEqual((unit["blocking"]["free"], unit["blocking"]["live"]), (0, 5), "the newest row's counts")

    def test_status_without_a_metric_file_adds_no_line(self):
        self.serve()
        out = self.serve("status").stdout
        self.assertNotIn("blocking", out)
        self.assertIsNone(json.loads(self.serve("status", "--json").stdout)["units"][0]["blocking"])

    def test_the_running_n_at_once_line_prints_only_on_change(self):
        ids = ["T-1", "T-2"]
        line, last = sserve._at_once_line(ids, None)
        self.assertEqual(line, "running 2 at once: T-1, T-2")
        again, last = sserve._at_once_line(list(ids), last)
        self.assertIsNone(again, "the same set on the next tick says nothing")
        line, last = sserve._at_once_line(["T-1"], last)
        self.assertEqual(line, "running 1 at once: T-1")
        self.assertIsNone(sserve._at_once_line([], last)[0], "none running: nothing to say")

    def test_an_all_zero_phase_line_is_omitted(self):
        zero = dict.fromkeys(sserve.PHASES, 0.0)
        self.assertEqual(sserve.phase_summary({"T-1": zero}), "")
        self.assertEqual(sserve.phase_summary({"T-1": zero}, idle_s=5.0, slot_s=10.0), "")
        tiny = dict(zero, plan=2.0, wait=1.0)  # seconds that round to 0.0 lane-minutes: still no 'slowest: plan 0.0'
        self.assertEqual(sserve.phase_summary({"T-1": tiny}), "")
        some = dict(zero, build=120.0)
        self.assertIn("slowest: build 2.0", sserve.phase_summary({"T-1": some}))
