"""T-7822 (operator review): uninstall-user stops and removes the fm run --service units too, not only fm serve's: an
enabled run unit would otherwise survive the uninstall and come back after a reboot. Stub systemctl, fm and claude only."""
import os

from test_serve import ServeCase


class UninstallRunUnit(ServeCase):
    def setUp(self):
        super().setUp()
        self.stub("fm", "")  # the run unit runs `env fm`, so `on` needs fm on the PATH it freezes

    def run_unit(self):
        return os.path.join(self.uhome, ".config", "systemd", "user", f"foreman-run-{self.slug}.service")

    def test_uninstall_user_stops_and_removes_a_run_unit_too(self):
        self.fm("run", "--service", "on", "--max", "3", env=self.env())
        self.assertTrue(os.path.exists(self.run_unit()))
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(self.run_unit()), "no enabled run unit survives the uninstall")
        self.assertIn(f"systemctl --user disable --now foreman-run-{self.slug}.service", self.called())
