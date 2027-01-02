"""T-8313: `sampo run --service on|off|status` runs the queue as an enabled user unit and wires the pipewatch unit
beside it, so the watch runs without a manual start. Stub systemctl/journalctl/claude/loginctl: nothing real starts."""
import os
from unittest import mock

from helpers import read_text
from test_serve import ServeCase

from sampo import core as c
from sampo import serve as sserve


class RunServiceWatch(ServeCase):
    def setUp(self):
        super().setUp()
        self.stub("sampo", "")  # the unit runs `env sampo`, so `on` needs sampo on the PATH it freezes
        self.stub("systemctl", 'if [ "$2" = is-active ]; then echo inactive; fi\n')  # nothing is running before `on`

    def run_service(self, *args, check=True):
        return self.fm("run", "--service", *args, check=check, env=self.env())

    def unit_dir(self):
        return os.path.join(self.uhome, ".config", "systemd", "user")

    def run_unit(self):
        return os.path.join(self.unit_dir(), f"foreman-run-{self.slug}.service")

    def watch_unit(self):
        return os.path.join(self.unit_dir(), f"foreman-sentinel-{self.slug}.service")

    def test_on_writes_an_enabled_run_unit_under_the_sampo_name_with_the_restart_rules(self):
        self.run_service("on", "--max", "3", "--parallel", "2")
        self.assertTrue(os.path.exists(self.run_unit()))
        text = read_text(self.run_unit())
        exec_line = next(line for line in text.splitlines() if line.startswith("ExecStart="))
        self.assertRegex(exec_line, r"^ExecStart=\S*/env sampo run --max 3 --parallel 2 -p ",
                         "sampo is found on the PATH at each start, not pinned to a checkout's bin")
        self.assertNotIn("--service", exec_line, "the unit runs the queue, not another --service")
        self.assertIn("Restart=on-failure", text)
        self.assertIn("WantedBy=default.target", text)
        self.assertIn(f"RestartPreventExitStatus={sserve.STOPPED_EXIT}", text, "a deliberate stop stays down")
        self.assertIn("StartLimitIntervalSec=0", text, "a network outage restarts each start, never hits a start limit (T-8408)")
        self.assertIn(f"systemctl --user enable --now foreman-run-{self.slug}.service", self.called())

    def test_on_also_enables_the_pipewatch_unit_and_off_removes_both(self):
        self.run_service("on", "--max", "3")
        self.assertTrue(os.path.exists(self.watch_unit()), "the watch runs without a manual start")
        self.assertIn(f"systemctl --user enable --now foreman-sentinel-{self.slug}.service", self.called())
        self.run_service("off")
        self.assertFalse(os.path.exists(self.run_unit()))
        self.assertFalse(os.path.exists(self.watch_unit()))
        self.assertIn(f"systemctl --user disable --now foreman-sentinel-{self.slug}.service", self.called())
        self.assertFalse(os.path.exists(self.unit), "the serve unit is never touched by the run unit")

    def test_a_failed_watch_install_leaves_no_run_unit_behind(self):  # the pair is all-or-nothing
        self.stub("systemctl", 'case "$*" in *"enable --now foreman-sentinel"*) exit 1;; esac\n'
                               'if [ "$2" = is-active ]; then echo inactive; fi\n')
        p = self.run_service("on", "--max", "3", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(os.path.exists(self.run_unit()), "a run unit with no watch is a half-set state")
        self.assertFalse(os.path.exists(self.watch_unit()))

    def test_all_projects_is_refused_with_the_service_verb(self):
        p = self.fm("run", "--service", "on", "--all-projects", check=False, env=self.env())
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("one project", p.stderr)
        self.assertFalse(os.path.exists(self.run_unit()))

    def test_a_spend_cap_is_refused_because_each_restart_would_get_a_fresh_one(self):  # a capped exit is 0: restarts spend again
        for flag in ("--max-usd", "--stall-usd"):
            with self.subTest(flag=flag):
                p = self.run_service("on", flag, "1", check=False)
                self.assertNotEqual(p.returncode, 0)
                self.assertIn(flag, p.stderr)
                self.assertFalse(os.path.exists(self.run_unit()))

    def test_the_run_unit_carries_the_state_folder_this_shell_reads(self):
        p = c.find_project(self.repo)
        with mock.patch.dict(os.environ, self.env()):  # sampo stands on PATH here, installed or not
            text = sserve._run_unit_text(p, ["--max", "3"])
        self.assertIn('Environment="FOREMAN_HOME=', text)
        self.assertIn(f"WorkingDirectory={self.repo}", text)

    def test_the_supervisor_service_carries_the_path_and_state_its_runs_need(self):  # T-11389: the timer's unit has no shell's environment
        self.fm("run", "--supervise", "on", env=self.env())
        text = read_text(os.path.join(self.unit_dir(), "foreman-supervise.service"))
        self.assertIn('Environment="PATH=', text)
        inner = os.path.join(self.repo, 'bin')  # T-9443: the folder a repo puts on PATH is not the unit's
        env = self.env()
        self.fm("run", "--supervise", "on", env=dict(env, PATH=inner + os.pathsep + env.get("PATH", os.environ["PATH"])))
        self.assertNotIn(inner, read_text(os.path.join(self.unit_dir(), "foreman-supervise.service")))
        self.assertIn('Environment="FOREMAN_HOME=', text)

    def test_the_supervisor_unit_takes_no_folder_agents_work_in(self):  # GR-1: it starts tools for every project, outside any lane
        env = self.env()
        mine = [os.path.join(self.repo, "bin"), os.path.join(self.repo + ".lanes", "T-1", "node_modules", ".bin"),
                os.path.join(self.repo, ".venv", "bin")]
        for folder in mine:
            os.makedirs(folder)
            planted = os.path.join(folder, "sampo")
            with open(planted, "w") as f:
                f.write("#!/bin/sh\nexit 0\n")
            os.chmod(planted, 0o755)
        env["PATH"] = os.pathsep.join([*mine, env["PATH"]])
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        self.fm("run", "--supervise", "on", env=env, cwd=elsewhere)
        text = read_text(os.path.join(self.unit_dir(), "foreman-supervise.service"))
        for folder in mine:
            self.assertNotIn(folder, text)
        line = next(x for x in text.splitlines() if x.startswith("ExecStart="))
        self.assertRegex(line, r"^ExecStart=/\S+/sampo run --supervise tick$", "by its full path, never looked up again")

    def test_the_run_unit_marks_its_start_so_the_start_waits_for_a_held_lock(self):  # T-7051 review
        with mock.patch.dict(os.environ, self.env()):
            text = sserve._run_unit_text(c.find_project(self.repo), ["--max", "3"])
        self.assertIn('Environment="FOREMAN_RUN_UNIT=1"', text)

    def test_a_unit_start_waits_for_a_held_run_lock_instead_of_exiting_into_the_restart_limit(self):  # T-7051 review
        import fcntl
        import threading
        self.fm("pause", "--now", env=self.env())  # the queue then stops at its first task start: the test stays quick
        lock = open(os.path.join(c.find_project(self.repo).dir, "run.lock"), "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        threading.Timer(3.0, lock.close).start()  # an interactive run lets go a few seconds into the unit's start
        p = self.fm("run", "--max", "1", check=False, env=dict(self.env(), FOREMAN_RUN_UNIT="1"))
        self.assertEqual(p.returncode, sserve.STOPPED_EXIT, p.stderr)
        self.assertNotIn("already working", p.stderr, "a unit exit 1 here burns its StartLimitBurst")

    def test_an_interactive_start_still_refuses_a_held_run_lock(self):  # the wait is the unit's start only
        import fcntl
        self.fm("pause", "--now", env=self.env())
        lock = open(os.path.join(c.find_project(self.repo).dir, "run.lock"), "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            p = self.fm("run", "--max", "1", check=False, env=self.env())
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("already working", p.stderr)
        finally:
            lock.close()

    def test_a_flag_with_a_control_character_never_reaches_the_run_unit(self):
        with self.assertRaises(c.PolicyError):
            sserve._run_unit_text(c.find_project(self.repo), ["--max", "3\nKillMode=none"])
        self.assertFalse(os.path.exists(self.run_unit()))

    def test_the_unit_PATH_leaves_out_folders_inside_the_project(self):  # T-7051 review (adversary): direnv's PATH_add
        p = c.find_project(self.repo)
        inner = os.path.join(p.root, "bin")
        with mock.patch.dict(os.environ, {"PATH": inner + os.pathsep + "/usr/bin"}):
            self.assertNotIn(inner, sserve._path_env(p.root).split(":"))
            self.assertIn("/usr/bin", sserve._path_env(p.root).split(":"))

    def test_a_second_on_is_refused_with_the_unit_name_when_systemd_loaded_it_from_another_xdg_home(self):  # T-7051 review
        other = os.path.join(self.tmp, "other-xdg")
        self.fm("run", "--service", "on", env=self.env(XDG_CONFIG_HOME=other))
        frag = os.path.join(other, "systemd", "user", f"foreman-run-{self.slug}.service")
        self.stub("systemctl", f'if [ "$2" = is-active ]; then echo active; fi\nif [ "$2" = show ]; then echo {frag}; fi\n')
        p = self.fm("run", "--service", "on", check=False, env=self.env())
        self.assertNotEqual(p.returncode, 0)
        self.assertIn(f"foreman-run-{self.slug}.service", p.stderr)
