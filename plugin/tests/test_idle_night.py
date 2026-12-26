"""T-5262. Replay timer and sweep snapshots offline, and the live trigger with a fake Popen (no child starts)."""
# map-links: plugin/lib/sampo/night.py
from types import SimpleNamespace
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import core as c
from sampo import idle
from sampo import night

DAY = 86400
HOUR = 3600


def snapshot(at, **overrides):
    row = dict(at=at, boot=0, last_prompt=None, last_start=None, load_per_core=.3, authorized=True,
               paused=False, sensitive=False, budget_ok=True, landing=False, running=False, typing=False)
    return {**row, **overrides}


class IdleNight(unittest.TestCase):
    def test_daytime_week_with_two_triggers_and_no_night_samples(self):
        samples, expected = [], []
        for day in range(5):
            login = day * DAY + 9 * HOUR
            last = login + 10 * 60
            expected.append(last + night.IDLE_MIN * 60)
            for minute in range(0, 8 * 60, 5):
                at = login + minute * 60
                row = snapshot(at, boot=login, last_prompt=min(at, last))
                samples.extend((row, row))
        with mock.patch.object(night.time, "time", side_effect=AssertionError), \
                mock.patch.object(night.subprocess, "Popen", side_effect=AssertionError):
            events = list(night.evaluate_idle(samples))
        self.assertEqual([row["at"] for row in events if row["eligible"]], expected)

    def test_manual_start_anchors_due_and_no_burst_after_days_away(self):
        at = DAY
        samples = [snapshot(at, last_start=at), snapshot(at + DAY - 1), snapshot(at + 8 * DAY), snapshot(at + 8 * DAY)]
        self.assertEqual([r["eligible"] for r in night.evaluate_idle(samples)], [False, False, True, False])

    def test_overdue_waives_only_load(self):
        samples = [snapshot(HOUR, load_per_core=2)]
        late = HOUR + int(night.NIGHT_LATE_H * HOUR)
        for key in ("paused", "sensitive", "typing", "landing", "running", "budget_ok", "authorized"):
            samples.append(snapshot(late, load_per_core=2, **{key: key not in ("authorized", "budget_ok")}))
        samples += [snapshot(late + 1, load_per_core=2),
                    snapshot(late + 60 * night.IDLE_MIN, load_per_core=2)]
        events = list(night.evaluate_idle(samples))
        self.assertFalse(any(row["eligible"] for row in events[:-1]))
        self.assertEqual(events[-1]["reason"], "catch-up")
        self.assertEqual(events[0]["reason"], "load")

    def test_boot_is_an_activity_boundary_even_after_a_long_absence(self):
        row = snapshot(10 * DAY, boot=10 * DAY, last_start=DAY)
        self.assertFalse(next(night.evaluate_idle([row]))["eligible"])

    def test_missing_signals_and_clock_regression(self):
        for key in ("authorized", "running", "last_start", "last_prompt", "boot", "load_per_core", "landing", "paused"):
            row = snapshot(DAY)
            del row[key]
            self.assertFalse(next(night.evaluate_idle([row]))["eligible"])
        with self.assertRaises(ValueError):
            list(night.evaluate_idle([snapshot(DAY), snapshot(HOUR)]))


class IdleTrigger(unittest.TestCase):
    """T-5262: the live trigger (idle.maybe_night) starts one detached night per due stretch; a fake Popen, no child."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="idle-night-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.p = SimpleNamespace(root=self.dir, dir=self.dir, slug="example-1")
        self.popen = mock.Mock()

    def live(self, at, **overrides):
        return {**snapshot(at, last_prompt=at - 2 * HOUR), **overrides}

    def test_starts_once_per_due_stretch(self):  # T-5262: a second trigger in the same stretch does not start it
        self.assertEqual(idle.maybe_night(self.p, now=2 * DAY, row=self.live(2 * DAY), popen=self.popen), "started")
        self.assertEqual(self.popen.call_count, 1)
        cmd = self.popen.call_args[0][0]
        self.assertEqual(cmd[-3:], ["night", "--max-usd", "2"])
        self.assertTrue(self.popen.call_args.kwargs["start_new_session"])
        again = idle.maybe_night(self.p, now=2 * DAY + 60, row=self.live(2 * DAY + 60), popen=self.popen)
        self.assertEqual(again, "interval")  # the run the first trigger started now counts as the day's run
        self.assertEqual(self.popen.call_count, 1)

    def test_busy_or_unknown_signals_hold_the_night(self):  # T-5262: never typing, under load, landing or paused
        holds = {"landing": True, "load_per_core": 2.0, "paused": True, "sensitive": True, "running": True,
                 "authorized": False, "budget_ok": False, "typing": True, "boot": None}
        for key, value in holds.items():
            with self.subTest(key=key):
                reason = idle.maybe_night(self.p, now=2 * DAY, row=self.live(2 * DAY, **{key: value}), popen=self.popen)
                self.assertNotEqual(reason, "started")
        self.popen.assert_not_called()

    def test_boot_grace_and_overdue_catch_up_under_load(self):  # T-5262
        boot_row = self.live(2 * DAY, boot=2 * DAY - 5 * 60)  # booted 5 minutes ago
        self.assertEqual(idle.maybe_night(self.p, now=2 * DAY, row=boot_row, popen=self.popen), "recent prompt or boot")
        overdue = self.live(3 * DAY, last_start=DAY, load_per_core=2.0, boot=0, last_prompt=0)
        self.assertEqual(idle.maybe_night(self.p, now=3 * DAY, row=overdue, popen=self.popen), "started")  # a day overdue

    def installed(self):
        units = [f"foreman-tick-{self.p.slug}.{kind}" for kind in ("service", "timer")]
        for name in units:
            with open(os.path.join(self.dir, name), "w") as f:
                f.write("fixture")
        return {"units": units, "home": c.foreman_home()}

    def trigger(self, installed, typing=None):
        with mock.patch.object(c, "read_meta", return_value={"night_units": installed}), \
                mock.patch("sampo.serve.unit_dir", return_value=self.dir), \
                mock.patch.object(c, "state_dir", return_value=self.dir), \
                mock.patch.object(c, "typed_refuse", return_value=typing), \
                mock.patch.object(c, "panicked", return_value=False), \
                mock.patch.object(c, "project_hold", return_value=False), \
                mock.patch("sampo.budget.usage_high", return_value=None), \
                mock.patch("sampo.train.landing", return_value=False), \
                mock.patch.object(idle, "_boot", return_value=0), \
                mock.patch.object(os, "getloadavg", return_value=(.1, .1, .1)):
            return idle.maybe_night(self.p, popen=self.popen)

    def test_live_trigger_requires_this_projects_installed_timer_and_service(self):
        installed = self.installed()
        for missing in (None, {}, {"units": []}, dict(installed, home="/old"),
                        dict(installed, units=["foreman-tick-other.timer"])):
            with self.subTest(value=missing):
                self.assertEqual(self.trigger(missing), "authorized")
        os.remove(os.path.join(self.dir, installed["units"][0]))
        self.assertEqual(self.trigger(installed), "authorized")
        self.popen.assert_not_called()
        self.assertFalse(os.path.exists(os.path.join(self.dir, idle.RUNS)))

    def test_tool_activity_holds_a_due_night_without_consuming_it(self):
        installed = self.installed()
        folder = os.path.join(self.dir, "sessions")
        os.makedirs(folder)
        def mark(sid, slug, age):
            path = os.path.join(folder, sid + ".seen")
            with open(path, "w") as f:
                f.write("0 " + slug)
            when = idle.time.time() - age
            os.utime(path, (when, when))
        mark("other", "other-project", 10)
        mark("busy", self.p.slug, night.IDLE_MIN * 60 + 10)  # hook throttles its stamp for up to 60 seconds
        self.assertEqual(self.trigger(installed), "recent tool activity")
        mark("busy", self.p.slug, (night.IDLE_MIN + 2) * 60)
        self.assertEqual(self.trigger(installed, typing=(True, 0)), "typing")
        self.popen.assert_not_called()
        self.assertFalse(os.path.exists(os.path.join(self.dir, idle.RUNS)))
        self.assertEqual(self.trigger(installed), "started")
        self.assertEqual(self.popen.call_count, 1)

    def test_touch_prompt_writes_at_most_once_a_minute(self):
        idle.touch_prompt(self.p, when=100.0)
        idle.touch_prompt(self.p, when=130.0)
        with open(os.path.join(self.dir, idle.PROMPT), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["at"], 100.0)
        idle.touch_prompt(self.p, when=161.0)
        with open(os.path.join(self.dir, idle.PROMPT), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["at"], 161.0)


class InUse(unittest.TestCase):  # T-3112: a long night job asks between its steps whether the machine is wanted
    def setUp(self):
        self.projects = tempfile.mkdtemp(prefix="in-use-")
        self.addCleanup(shutil.rmtree, self.projects, ignore_errors=True)
        self.p, self.other = (SimpleNamespace(root=d, dir=d, slug=n) for n in ("home", "other")
                              for d in [os.path.join(self.projects, n)])
        for x in (self.p, self.other):
            os.makedirs(x.dir)
        for owner, name, value in (("sampo.doctor", "busy", None), ("sampo.core", "host_strain", None),
                                   ("sampo.night", "_hold_reason", ""), ("sampo.cpu", "_app_state", ("", {}, {}))):
            patch = mock.patch(f"{owner}.{name}", return_value=value)
            setattr(self, name.strip("_"), patch.start())
            self.addCleanup(patch.stop)

    def test_a_prompt_in_any_project_a_named_app_load_memory_or_a_pause_is_a_reason(self):
        began = 10_000.0
        ask = lambda now=began + 3600: idle.in_use(self.p, began, now)  # noqa: E731
        idle.touch_prompt(self.other, when=began - 3600)
        self.assertEqual(ask(), "", "the user left an hour before the job began")
        self.assertIn("session", ask(began - 3000), "ten minutes ago is still here")
        self.busy.return_value = "cpu pressure 40%"
        self.assertEqual(ask(), "cpu pressure 40%")
        self.busy.return_value = None
        self.host_strain.return_value = "the host is low on memory"
        self.assertEqual(ask(), "the host is low on memory")
        self.host_strain.assert_called_with(memory=True)
        self.host_strain.return_value = None
        self.app_state.return_value = ("", {}, {"rules": [{"name": "Rocket League", "match": "rocketleague", "pct": 25}, "torn"]})
        with mock.patch("sampo.cpu.app_scan", return_value=(25, {}, ["Rocket League"])):
            self.assertEqual(ask(), "Rocket League is running")
        with mock.patch("sampo.cpu.app_scan", return_value=(None, {}, [])):
            self.assertEqual(ask(), "")
            idle.touch_prompt(self.other, when=began + 60)
            self.assertIn("session", ask(), "a prompt since the job began: the user is back")
            self.hold_reason.return_value = "paused"
            self.assertEqual(ask(), "paused")


class CronInstall(unittest.TestCase):  # review of T-2357: a night installed on a host without systemd is recorded and ticks from cron
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="cron-install-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.p = SimpleNamespace(root=self.dir, dir=self.dir, slug="example-1")

    def test_only_the_cron_record_for_this_home_authorises_the_tick(self):
        home = c.foreman_home()
        self.assertTrue(idle._installed(self.p, {"night_units": {"units": [], "cron": True, "home": home}}))
        for stamp in ({"units": [], "home": home}, {"units": [], "cron": True, "home": "/old"}, None):
            with self.subTest(stamp=stamp):
                self.assertFalse(idle._installed(self.p, {"night_units": stamp}))

    def test_a_night_install_without_systemd_records_the_cron_form_before_it_refuses(self):
        meta = {}
        with mock.patch.object(night, "_plan", return_value={"units": [], "watch": {}}), \
                mock.patch("shutil.which", return_value=None), \
                mock.patch.object(c, "read_meta", side_effect=lambda p: dict(meta)), \
                mock.patch.object(c, "write_meta", side_effect=lambda p, m: meta.update(m)), \
                mock.patch.object(c, "lock"):
            with self.assertRaises(c.PolicyError):
                night.install(self.p)
        self.assertIs(meta["night_units"]["cron"], True)
        self.assertTrue(idle._installed(self.p, meta))
