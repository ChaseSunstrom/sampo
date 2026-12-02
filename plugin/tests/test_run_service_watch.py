"""T-8313: `sampo run --service on|off|status` runs the queue as an enabled user unit and wires the pipewatch unit
beside it, so the watch runs without a manual start. Stub systemctl/journalctl/claude/loginctl: nothing real starts."""
import os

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
        text = sserve._run_unit_text(p, ["--max", "3"])
        self.assertIn('Environment="FOREMAN_HOME=', text)
        self.assertIn(f"WorkingDirectory={self.repo}", text)

    def test_a_flag_with_a_control_character_never_reaches_the_run_unit(self):
        with self.assertRaises(c.PolicyError):
            sserve._run_unit_text(c.find_project(self.repo), ["--max", "3\nKillMode=none"])
        self.assertFalse(os.path.exists(self.run_unit()))
