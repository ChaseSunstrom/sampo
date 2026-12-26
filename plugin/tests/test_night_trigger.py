"""T-5265 offline migration review only. Real staging and installation remain held."""
# map-links: plugin/lib/sampo/night.py
from types import SimpleNamespace
import os
import shutil
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import night


class Preview(unittest.TestCase):
    def setUp(self):
        self.p = SimpleNamespace(slug="example-1", root="/example/project folder")
        self.enterContext(mock.patch.object(night.c, "foreman_home", return_value="/fixture/Sampo"))
        self.enterContext(mock.patch.object(night.serve, "_systemctl", side_effect=AssertionError))
        self.enterContext(mock.patch.object(night.c, "write_atomic", side_effect=AssertionError))
        self.enterContext(mock.patch.object(night.subprocess, "Popen", side_effect=AssertionError))
        self.current = night.units(self.p)
        self.old = night._legacy_clock(self.p)  # the 02:30 pair an older install wrote
        self.installed = {**self.current, **self.old}

    def test_only_hourly_in_the_preview_and_no_change_to_the_current_plan(self):
        snapshot = dict(self.installed)
        report = night.preview_idle_plan(self.p, snapshot)
        self.assertEqual(report["legacy"], "matching nightly clock")
        files = report["preview"]
        self.assertEqual(set(files), {"foreman-tick-example-1.timer", "foreman-tick-example-1.service", "crontab.txt"})
        self.assertIn("OnCalendar=hourly", files["foreman-tick-example-1.timer"])
        self.assertIn("night --tick", files["foreman-tick-example-1.service"])
        self.assertNotIn("--max-usd", str(files))
        [cron] = files["crontab.txt"].splitlines()
        self.assertTrue(cron.startswith("0 * * * * "))
        self.assertTrue(cron.endswith(" night --tick"))
        self.assertIn("idle", report["notes"][0])
        self.assertIn("Catch-up", report["notes"][1])
        self.assertEqual(snapshot, self.installed)
        self.assertEqual(night.units(self.p), self.current)

    def test_foreign_home_or_partial_legacy_install_is_manual_review(self):
        partial = dict(self.installed)
        partial.pop("foreman-night-example-1.service")
        self.assertEqual(night.preview_idle_plan(self.p, partial)["legacy"], "manual review")
        with mock.patch.object(night.c, "foreman_home", return_value="/another/home"):
            self.assertEqual(night.preview_idle_plan(self.p, self.installed)["legacy"], "manual review")
        other = {k.replace("example-1", "example-10"): v for k, v in self.installed.items()}
        report = night.preview_idle_plan(self.p, other)
        self.assertEqual((report["seen"], report["legacy"]), ([], "absent"))

    def test_units_hold_only_the_hourly_timer_and_no_nightly_clock(self):  # T-5265
        timers = {k: v for k, v in self.current.items() if k.endswith((".service", ".timer"))}
        self.assertEqual(set(timers), {"foreman-tick-example-1.service", "foreman-tick-example-1.timer"})
        self.assertNotIn("02:30", str(self.current))
        self.assertEqual(set(self.old), {"foreman-night-example-1.service", "foreman-night-example-1.timer"})
        self.assertIn("OnCalendar=*-*-* 02:30", self.old["foreman-night-example-1.timer"])

    def test_installed_nightly_timer_is_named_as_a_leftover_clock(self):  # T-5265
        udir = tempfile.mkdtemp(prefix="night-trigger-")
        self.addCleanup(shutil.rmtree, udir, ignore_errors=True)
        open(os.path.join(udir, "foreman-night-example-1.timer"), "w").close()
        self.enterContext(mock.patch.object(night.serve, "unit_dir", return_value=udir))
        rows = night.liveness(now=0, show=lambda unit, *props: {})
        self.assertEqual([r[0] for r in rows], ["foreman-night-example-1"])  # rows are named by unit, as the others are
        self.assertIn("leftover nightly clock", rows[0][1])

    def test_the_docs_name_the_idle_trigger_and_no_nightly_clock(self):  # T-5266
        home = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
        for name in ("README.md", "MASTER.md", "docs/headless.md", "docs/map/ops-3.md", "docs/map/ops-4.md", "docs/map/files-lib-3.md",
                     "docs/map/files-lib-5.md"):
            with self.subTest(name), open(os.path.join(home, name), encoding="utf-8") as f:
                text = f.read()
                self.assertNotRegex(text, r"(?i)nightly|02:30|--print-timer` prints", "sampo night has no clock of its own; --print-timer is gone")
                if name in ("README.md", "docs/map/ops-3.md", "docs/map/files-lib-3.md"):
                    self.assertIn("first idle stretch of a day", text)
                if name.endswith("-3.md"):
                    self.assertIn("catch-up", text)
