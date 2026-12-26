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

    def test_uninstall_previews_then_disables_the_watcher_before_the_runner(self):
        from sampo import sentinel
        folder = os.path.dirname(self.run_unit())
        os.makedirs(folder, exist_ok=True)
        name = sentinel.service_name(self.slug)
        watcher = os.path.join(folder, name)
        for path, marker in ((watcher, sentinel.SVC_MARK), (self.run_unit(), sserve.RUN_MARK)):
            with open(path, "w") as f:
                f.write(f"{marker}\n{sserve.HOME_TAG}{c.foreman_home()}\n[Service]\nExecStart=/bin/true\n")
        preview = self.fm("uninstall-user", "--dry-run", env=self.env())
        self.assertIn(name, preview.stdout)
        self.assertTrue(os.path.exists(watcher))
        self.assertNotIn("disable --now", self.called())
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(watcher))
        self.assertLess(self.called().index(f"disable --now {name}"),
                        self.called().index(f"disable --now foreman-run-{self.slug}.service"))

    def test_uninstall_user_stops_and_removes_a_run_unit_too(self):
        os.makedirs(os.path.dirname(self.run_unit()), exist_ok=True)
        with open(self.run_unit(), "w") as f:  # the mark and the home line are what makes a unit ours
            f.write("\n".join([sserve.RUN_MARK, f"{sserve.HOME_TAG}{c.foreman_home()}", "[Service]", "ExecStart=/bin/true", ""]))
        self.assertTrue(os.path.exists(self.run_unit()))
        self.fm("uninstall-user", env=self.env())
        self.assertFalse(os.path.exists(self.run_unit()), "no enabled run unit survives the uninstall")
        self.assertIn(f"systemctl --user disable --now foreman-run-{self.slug}.service", self.called())

    def test_uninstall_leaves_another_installs_run_unit_alone(self):  # T-8100: a run unit another install wrote is not ours
        os.makedirs(os.path.dirname(self.run_unit()), exist_ok=True)
        with open(self.run_unit(), "w") as f:
            f.write("\n".join([sserve.RUN_MARK, f"{sserve.HOME_TAG}/elsewhere/foreman", "[Service]", "ExecStart=/bin/true", ""]))
        with open(self.run_unit()) as f:
            self.assertFalse(sserve._run_unit_ours(f.read()))
        self.fm("uninstall-user", env=self.env())
        self.assertTrue(os.path.exists(self.run_unit()), "another install's run unit is left in place")
        self.assertNotIn(f"disable --now foreman-run-{self.slug}.service", self.called())
