"""Timer and nightly moon work never trigger an actual process or model here."""
import os
import time
from unittest import mock

import test_moons_scale as T
from sampo import core as c, doctor, models, moonheld, night, scout


class NightMoons(T._Moons):
    def test_jobs_budget_the_grow_and_recheck_when_the_target_is_met(self):
        def jobs(kept, model):
            with mock.patch.object(self.ms, "_local", return_value=model), mock.patch.object(self.ms, "survivors", return_value=kept):
                return {name: argv for name, argv, _ in night.jobs(self.p) if name.startswith("moons")}

        active = jobs(1, T.PROFILE)
        grow = active["moons grow"]
        self.assertEqual(grow[grow.index("--keep") + 1], "10000")
        self.assertNotIn("--max-calls", grow)
        hours = float(grow[grow.index("--hours") + 1])
        self.assertGreater(hours, 0)
        self.assertLess(hours * 3600, night.JOB_TIMEOUT)
        held = active["moons held"]
        self.assertIn("--local-only", held)
        self.assertLessEqual(int(held[held.index("--sample") + 1]), 20)
        self.assertIn("moons ground", jobs(self.ms.TARGET, None))
        self.assertNotIn("moons grow", jobs(self.ms.TARGET, T.PROFILE))
        self.assertFalse(jobs(0, None))

    def test_only_timer_enters_fill_gate(self):
        with mock.patch.object(night, "_moon_fill", return_value=None) as gate:
            night.tick(self.p, fetch_ci=False)
            gate.assert_not_called()
            night.tick(self.p)
            gate.assert_called_once()


class Fill(T._Moons):
    def setUp(self):
        super().setUp()
        for patch in [mock.patch.object(night.subprocess, "Popen"), mock.patch.object(scout, "_is_home", return_value=True),
                      mock.patch.object(doctor, "busy", return_value=None), mock.patch.object(c, "host_strain", return_value=None),
                      mock.patch.object(models, "local_off", return_value=False), mock.patch.object(self.ms, "_local", return_value=T.PROFILE),
                      mock.patch.object(c, "proc_ticks", return_value=930), mock.patch.object(c, "same_process", return_value=False),
                      mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_NO_NET": "", "INVOCATION_ID": ""})]:
            patch.start()
            self.addCleanup(patch.stop)
        self.spawn = night.subprocess.Popen
        self.spawn.return_value.pid = 882
        self.now = time.time()

    def test_starts_one_detached_local_child_at_idle_priority_and_saves_its_identity(self):
        seen = {}
        self.assertEqual(night._moon_fill(self.p, {}, seen, self.now), 882)
        cmd, kw = self.spawn.call_args.args[0], self.spawn.call_args.kwargs
        self.assertTrue(kw["start_new_session"])
        self.assertEqual(kw["env"]["FOREMAN_NO_BACKGROUND"], "1")
        self.assertEqual(cmd[cmd.index("moons"):][:7], ["moons", "grow", "--keep", "10000", "--hours", "1", "--local-only"])
        self.assertIn("19", cmd)
        self.assertEqual(seen["moon_fill"]["ticks"], 930)
        with mock.patch.object(c, "same_process", return_value=True):
            self.assertIsNone(night._moon_fill(self.p, {}, seen, self.now + 3600))
        self.assertEqual(self.spawn.call_count, 1)

    def test_oneshot_timer_uses_a_separate_scope_or_skips_it(self):
        with mock.patch.dict(os.environ, {"INVOCATION_ID": "fixture"}):
            with mock.patch.object(night.shutil, "which", return_value=None):
                self.assertIsNone(night._moon_fill(self.p, {}, {}, self.now))
            self.spawn.assert_not_called()
            with mock.patch.object(night.shutil, "which", side_effect=lambda x: "/usr/bin/" + x):
                self.assertEqual(night._moon_fill(self.p, {}, {}, self.now), 882)
            self.assertIn("--scope", self.spawn.call_args.args[0])
            self.assertIn("--user", self.spawn.call_args.args[0])

    def test_gate_obeys_consent_resources_and_cooldown(self):
        for meta in [{"paused": True}, {"sensitive": True}]:
            self.assertIsNone(night._moon_fill(self.p, meta, {}, self.now))
        for patch in [mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": "1"}),
                      mock.patch.dict(os.environ, {"FOREMAN_NO_NET": "1"}),
                      mock.patch.object(c, "panicked", return_value=True), mock.patch.object(models, "local_off", return_value=True),
                      mock.patch.object(scout, "_is_home", return_value=False), mock.patch.object(self.ms, "_local", return_value=None),
                      mock.patch.object(c, "host_strain", return_value="memory"), mock.patch.object(doctor, "busy", return_value="load"),
                      mock.patch.object(self.ms, "survivors", return_value=self.ms.TARGET),
                      mock.patch.object(moonheld, "latest", return_value=.1), self.ms.grow_lock(self.p),
                      mock.patch.object(self.ms, "store_lock", side_effect=self.ms.Busy("busy"))]:
            with patch:
                self.assertIsNone(night._moon_fill(self.p, {}, {}, self.now))
        for reason in ("bar-slipped", "low-yield"):
            with mock.patch.object(c, "ledger_events", return_value=[{"ts": c.now(), "data": {"stopped": reason}}]):
                self.assertIsNone(night._moon_fill(self.p, {}, {}, self.now))
        self.spawn.assert_not_called()
        c.log_event(self.p, "moons_grow", data={"stopped": "low-yield"}, ts=c.iso(self.now - 86460))
        self.assertEqual(night._moon_fill(self.p, {}, {}, self.now), 882)
