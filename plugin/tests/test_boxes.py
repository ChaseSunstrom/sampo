"""T-5313. Conductor's health record uses the existing fleet request only. All remotes are fixtures."""
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace
from unittest import mock

from helpers import SampoTestCase
from sampo import bus, core as c

NOW = "2026-12-01T12:00:00Z"
LIFT = "2026-12-01T13:00:00Z"


def answer(free=75_000_000_000):
    data = dict(sessions=[dict(session="fixture", task="T-0001")],
                box=dict(disk=dict(total=300_000_000_000, free=free, level="ok"),
                         pause=dict(by="agent", until=LIFT, session="secret", why="secret")))
    return subprocess.CompletedProcess([], 0, json.dumps(data), "")


class BoxCase(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.base = Path(bus._dir())
        os.environ["FOREMAN_NOW"] = NOW
        self.register(local={"target": "fixture.example", "fm": "/usr/bin/fm"})

    def register(self, **hosts):
        (self.base / "remotes.json").write_text(json.dumps(hosts))

    def refresh(self, result, name="local"):
        with mock.patch.object(bus, "_ssh", side_effect=[result]) as ssh:
            bus.refresh(name)
        ssh.assert_called_once()
        return ssh.call_args.args[1]


class Health(BoxCase):
    def test_health_and_sessions_in_one_reply_classify_failures_without_storing_stderr(self):
        for result, status in [
                (answer(), "ok"),
                (subprocess.CompletedProcess([], 255, "", "secret Permission denied (publickey)."), "key refused"),
                (subprocess.CompletedProcess([], 255, "", "secret Host key verification failed."), "host key changed"),
                (subprocess.CompletedProcess([], 127, "", "secret"), "no sampo"),
                (subprocess.TimeoutExpired("secret", 20), "unreachable"),
                (subprocess.CompletedProcess([], 0, "not JSON", ""), "unreachable")]:
            with self.subTest(status=status):
                self.assertEqual(self.refresh(result), "/usr/bin/fm conductor --json")
                health = bus.box_health("local")
                self.assertEqual((health["reach"], health["at"]), (status, NOW))
                raw = (self.base / "remote-local.json").read_text()
                self.assertNotIn("secret", raw)
                if status == "ok":
                    self.assertEqual(health["disk"]["level"], "ok")
                    self.assertEqual(health["pause"], dict(by="agent", until=LIFT))
                    self.assertEqual(json.loads(raw)["sessions"][0]["task"], "T-0001")
                else:
                    self.assertIsNone(health["disk"])

    def test_disk_only_host_and_old_conductor(self):
        self.register(local=dict(target="fixture.example", fm="none"))
        result = subprocess.CompletedProcess([], 0, "Filesystem 1024-blocks Used Available Capacity Mounted on\n"
                                             "/private 40000000 39000000 1000000 98% /path\n", "")
        command = self.refresh(result)
        self.assertIn("df -Pk", command)
        self.assertNotIn("none", command)
        self.assertEqual(bus.box_health("local")["disk"], dict(total=40960000000, free=1024000000, level="fail"))
        self.assertNotIn("/private", (self.base / "remote-local.json").read_text())
        self.register(local=dict(target="other.example"))
        self.assertIsNone(bus.box_health("local"))
        self.refresh(subprocess.CompletedProcess([], 0, '{"sessions":[]}', ""))
        self.assertEqual(bus.box_health("local")["reach"], "ok")
        self.assertIsNone(bus.box_health("local")["disk"])

    def test_local_record_uses_existing_disk_rules_and_excludes_pause_session(self):
        with mock.patch("sampo.lanes.disk_usage", return_value=SimpleNamespace(total=90_000_000_000, free=4_900_000_000)), \
                mock.patch.object(c, "pause_info", return_value=dict(by="user", session="secret")), \
                mock.patch.object(bus, "live", return_value=[]), mock.patch("sampo.cli.out") as output:
            bus.cmd_conductor(SimpleNamespace(action=None, json=True))
        box = output.call_args.args[1]["box"]
        self.assertEqual(box["disk"]["level"], "fail")
        self.assertEqual(box["pause"], {"by": "user", "until": None})

    def test_real_conductor_json_with_fixture_disk_and_no_remote_lookup(self):
        payload = json.loads(self.fm("conductor", "--json", env={"FOREMAN_DISK_FREE": "3e9/1e11"}).stdout)
        self.assertEqual(payload["box"]["disk"], {"total": 100000000000, "free": 3000000000, "level": "fail"})
        self.assertIn("sessions", payload)
        self.assertFalse((self.base / "remote-local.json").exists())

    def test_stale_threshold_dedup_and_background_opt_out(self):
        self.refresh(answer())
        with mock.patch.object(bus.subprocess, "Popen") as spawn, mock.patch.object(bus, "_ssh") as ssh:
            os.environ["FOREMAN_NOW"] = "2026-12-01T12:10:00Z"
            self.assertFalse(bus.box_stale("local"))
            os.environ["FOREMAN_NOW"] = "2026-12-01T12:10:01Z"
            os.environ["FOREMAN_NO_BACKGROUND"] = "1"
            self.assertTrue(bus.box_stale("local"))
            spawn.assert_not_called()
            for key in ("SAMPO_NO_BACKGROUND", "FOREMAN_NO_BACKGROUND"):
                os.environ.pop(key, None)
            self.assertFalse(bus.box_stale("other"))
            self.assertTrue(bus.box_stale("local"))
            self.assertTrue(bus.box_stale("local"))
            with mock.patch.object(bus, "rows", return_value=[]):
                self.assertEqual(bus.fleet()[0]["task"], "T-0001")
            spawn.assert_called_once()
            self.assertEqual(spawn.call_args.args[0][-3:], ["conductor", "refresh", "local"])
            self.assertTrue(spawn.call_args.kwargs["start_new_session"])
            ssh.assert_not_called()

    def test_background_refresh_honors_offline_mode_before_touching_the_cooldown(self):
        with mock.patch.dict(os.environ, {}), mock.patch.object(bus.subprocess, "Popen") as spawn:
            for var in ("FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND", "FOREMAN_NO_NET", "SAMPO_NO_NET"):
                os.environ.pop(var, None)
            for var in ("FOREMAN_NO_NET", "SAMPO_NO_NET"):
                with mock.patch.dict(os.environ, {var: "1"}):
                    self.assertTrue(bus.box_stale("local"))
                    spawn.assert_not_called()
            self.assertTrue(bus.box_stale("local"))
            spawn.assert_called_once()

    def test_a_detached_refresh_does_not_claim_the_leads_session(self):
        with mock.patch.dict(os.environ, dict.fromkeys(c.SESSION_ENV, "initiator")), \
                mock.patch.object(bus.subprocess, "Popen") as spawn:
            for var in ("FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND", "FOREMAN_NO_NET", "SAMPO_NO_NET"):
                os.environ.pop(var, None)
            bus._queue_refresh("local")
            spawn.assert_called_once()
            child = spawn.call_args.kwargs.get("env", os.environ)
            self.assertTrue(set(c.SESSION_ENV).isdisjoint(child))
            self.assertTrue(all(os.environ[k] == "initiator" for k in c.SESSION_ENV))

    def test_invalid_registration_is_ignored_and_removal_validates_name(self):
        from sampo import cli
        self.register(**{"../other": {"target": "test"}, "bad": {"target": "-V"}})
        with mock.patch.object(bus, "_ssh") as ssh, mock.patch.object(os, "unlink") as unlink:
            bus.refresh("bad")
            bus.refresh("../other")
            with self.assertRaises(cli.UsageError):
                bus.cmd_conductor(SimpleNamespace(action="remote", words=["rm", "../other"]))
            ssh.assert_not_called()
            unlink.assert_not_called()


class Reports(BoxCase):
    def test_cached_reports_name_failures_and_age_but_never_start_a_child(self):
        from sampo import doctor
        self.register(**{k: dict(target=k+".example") for k in ("ok", "missing", "full", "key", "down", "old")})
        self.refresh(answer(), "ok")
        self.refresh(answer(free=3_000_000_000), "full")
        self.refresh(subprocess.CompletedProcess([], 255, "", "Permission denied (publickey)."), "key")
        self.refresh(subprocess.TimeoutExpired("secret", 20), "down")
        self.refresh(subprocess.CompletedProcess([], 0, '{"sessions":[]}', ""), "old")
        os.environ["FOREMAN_NOW"] = "2026-12-01T14:00:00Z"
        # Exercises the real CLI parser and JSON encoding in our disposable state. The list must use its cache.
        before = {p.name: p.read_bytes() for p in self.base.iterdir()}
        text = self.fm("conductor", "remote").stdout
        self.assertIn("disk fail, 3.0 GB free", text)
        self.assertIn("paused by agent, until " + LIFT, text)
        self.assertIn("120m ago", text)
        self.assertIn("key refused", text)
        self.assertIn("unreachable", text)
        self.assertIn("disk not reported", text)
        self.assertIn("not read yet", text)
        self.assertEqual(len(text.strip().splitlines()), 6)
        payload = json.loads(self.fm("conductor", "remote", "--json").stdout)
        self.assertEqual(payload["boxes"]["ok"]["age_s"], 7200)
        self.assertEqual(payload["boxes"]["ok"]["pause"]["by"], "agent")
        self.assertIsNone(payload["boxes"]["missing"])
        self.assertNotIn("secret", text + str(payload))
        self.assertNotIn("T-0001", text + str(payload))
        for key in ("FOREMAN_NO_BACKGROUND", "SAMPO_NO_BACKGROUND"):
            os.environ.pop(key, None)
        with mock.patch.object(bus, "_ssh") as ssh, mock.patch.object(bus.subprocess, "Popen") as spawn:
            result = doctor.check_boxes()
            self.assertEqual((result.name, result.status), ("boxes", "FAIL"))
            self.assertIn("full disk fail", result.detail)
            self.assertIn("down unreachable", result.detail)
            self.assertIn("key key refused", result.detail)
            self.assertIn("not read yet", bus.box_line("missing"))
            self.assertIn("older than one hour", result.detail)
            ssh.assert_not_called()
            spawn.assert_not_called()
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.base.iterdir()})

    def test_doctor_warns_without_a_disk_failure_and_passes_a_fresh_box_or_none(self):
        from sampo import doctor
        for result in (subprocess.CompletedProcess([], 255, "", "Permission denied (publickey)."),
                       subprocess.TimeoutExpired("fixture", 1), answer(free=12_000_000_000)):
            self.refresh(result)
            self.assertEqual(doctor.check_boxes().status, "WARN")
        self.refresh(answer())
        os.environ["FOREMAN_NOW"] = "2026-12-01T13:00:00Z"
        self.assertEqual(doctor.check_boxes().status, "PASS")
        os.environ["FOREMAN_NOW"] = "2026-12-01T13:00:01Z"
        self.assertEqual(doctor.check_boxes().status, "WARN")
        self.register()
        self.assertEqual(doctor.check_boxes().status, "PASS")
