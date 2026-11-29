"""T-7822 (operator review): uninstall-user stops and removes the fm run --service units an older install left behind, not
only fm serve's: an enabled run unit would otherwise survive the uninstall and come back after a reboot. The verb is
retired, so the unit is written by hand in its old shape. Stub systemctl, fm and claude only."""
import os

from test_serve import ServeCase

from sampo import core as c
from sampo import serve as sserve


class UninstallRunUnit(ServeCase):
    def run_unit(self):
        return os.path.join(self.uhome, ".config", "systemd", "user", f"foreman-run-{self.slug}.service")

    def test_uninstall_user_stops_and_removes_a_run_unit_too(self):
        os.makedirs(os.path.dirname(self.run_unit()), exist_ok=True)
        with open(self.run_unit(), "w") as f:  # the mark and the home line are what makes a unit ours
            f.write("\n".join([sserve.RUN_MARK, f"{sserve.HOME_TAG}{c.foreman_home()}", "[Service]", "ExecStart=/bin/true", ""]))
        self.assertTrue(os.path.exists(self.run_unit()))
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(self.run_unit()), "no enabled run unit survives the uninstall")
        self.assertIn(f"systemctl --user disable --now foreman-run-{self.slug}.service", self.called())
