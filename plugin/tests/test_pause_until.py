"""T-5314. Pause lifetimes use the fixture clock. Never set a real pause or start a process."""
import os
from pathlib import Path
from unittest import mock
from helpers import ForemanTestCase
from sampo import core as c

START = "2030-04-01T12:00:00Z"
DUE = "2030-04-01T13:00:00Z"


class Lifetime(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.flag = Path(c.state_dir(), "PANIC")
        self.p = c.find_project(self.repo)

    def pause(self, at, *args, agent=False, check=True):
        if agent:
            c.stamp_pause("worker")
        return self.fm("pause", *args, env={"FOREMAN_NOW": at, "CLAUDE_CODE_SESSION_ID": "worker"}, check=check)

    def test_new_agent_record_has_a_one_hour_lift_logged_once(self):
        self.pause(START, "on", agent=True)
        status = self.pause("2030-04-01T12:59:59Z").stdout
        self.assertIn(DUE, status)
        self.assertIn("this session's", status)
        self.assertTrue(self.flag.exists())
        for _ in range(2):
            self.assertIn("Not paused", self.pause(DUE).stdout)
        self.assertFalse(self.flag.exists())
        events = [e for e in c.ledger_tail(self.p) if e.get("event") == "pause_off"]
        self.assertEqual([e["data"]["by"] for e in events], ["expiry"])

    def test_repeating_an_agents_soft_pause_keeps_the_first_lift_and_owner(self):
        for args in ((), ("--until", DUE)):
            self.pause(START, "on", *args, agent=True)
            before = self.flag.read_bytes()
            self.pause("2030-04-01T12:59:59Z", "on", agent=True)
            self.assertEqual(self.flag.read_bytes(), before)
            self.assertIn("Not paused", self.pause(DUE).stdout)
        self.pause(START, "on", agent=True)
        self.pause("2030-04-01T12:59:59Z", "on", "--for-user", agent=True)
        self.assertIn("only they lift it", self.pause(DUE).stdout)

    def test_user_controls_the_lift_and_agent_never_shortens_it(self):
        self.pause(START, "on", "--until", "2030-04-01T15:00:00+02:00")
        self.pause(START, "on", "--until", "2030-04-01T12:02:00Z", agent=True)
        self.assertIn(DUE, self.pause("2030-04-01T12:03:00Z").stdout)
        self.assertIn("Not paused", self.pause(DUE).stdout)
        self.pause(START, "on")
        self.pause(START, "on", "--until", DUE, agent=True)
        self.assertIn("only they lift it", self.pause("2031-04-01T12:00:00Z").stdout)
        self.assertTrue(self.flag.exists())

    def test_explicit_agent_deadline_and_invalid_inputs(self):
        self.pause(START, "on", "--until", "2030-04-01T12:01:00Z", agent=True)
        self.assertIn("Not paused", self.pause("2030-04-01T12:01:00Z").stdout)
        for args in (("on", "--until", START), ("on", "--until", "tomorrow"), ("off", "--until", DUE),
                     ("--until", DUE), ("on", "--until", "2030-04-01T13:00:00")):
            self.assertNotEqual(self.pause(START, *args, check=False).returncode, 0)
        self.assertFalse(self.flag.exists())

    def test_relative_and_local_time_including_next_day(self):
        for text, due in (("+60m", DUE), ("13:00", DUE), ("11:15", "2030-04-02T11:15:00Z")):
            self.fm("pause", "on", "--until", text, env={"FOREMAN_NOW": START, "TZ": "UTC"})
            self.assertEqual(c.pause_info()["until"], due)
            self.assertIn("Not paused", self.pause(due).stdout)
        for text in ("+0m", "-10m", "24:00", "01:60"):
            self.assertNotEqual(self.pause(START, "on", "--until", text, check=False).returncode, 0)

    def test_legacy_corrupt_and_reboot_holds_never_expire(self):
        for text in (START + "\n", START + ' hard\n{"until":"2000-01-01T00:00:00Z"}\n',
                     START + '\n{"by":"agent","until":"broken"}\n'):
            self.flag.write_text(text)
            self.assertIn("Paused", self.pause(DUE).stdout)
            self.assertEqual(self.flag.read_text(), text)
        self.pause(START, "off")
        self.pause(START, "on", "--until", DUE)
        safe = self.flag.parent / "safe" / "PANIC"
        safe.parent.mkdir(exist_ok=True)
        safe.write_text(START + " hard\n")
        self.assertIn("Paused", self.pause(DUE).stdout)
        self.assertTrue(safe.exists())

    def test_emergency_and_legacy_agent_holds_stay_indefinite(self):
        for level in ("", " hard"):
            self.flag.write_text(START + level + '\n{"by":"agent","session":"worker","at":"' + START + '"}\n')
            self.pause(START, "on", agent=True)
            self.assertIn("Paused", self.pause("2031-04-01T12:00:00Z").stdout)
            self.assertNotIn("until", self.flag.read_text())
            self.assertEqual(c.panicked(hard=True), bool(level))

    def test_a_reboot_hold_does_not_change_a_new_user_pause_or_its_deadline(self):
        safe = self.flag.parent / "safe" / "PANIC"
        safe.parent.mkdir(exist_ok=True)
        original = START + " hard\n"
        safe.write_text(original)
        with mock.patch.dict(os.environ, FOREMAN_NOW=START):
            c.set_panic(True, until=DUE)
            self.assertTrue(c.panicked(hard=True))
            self.assertFalse(c.pause_info()["hard"])
            self.assertEqual(c.pause_info()["until"], DUE)
        with mock.patch.dict(os.environ, FOREMAN_NOW=DUE):
            self.assertTrue(c.panicked(hard=True))
            self.assertEqual(safe.read_text(), original)
            safe.unlink()  # consume only this fixture's simulated reboot hold
            self.assertFalse(c.panicked())

    def test_hard_agent_and_for_user_have_no_default_lift(self):
        with mock.patch.dict(os.environ, CLAUDE_CODE_SESSION_ID="worker", FOREMAN_NOW=START):
            c.stamp_pause("worker")
            self.assertEqual(c.set_panic(True, hard=True)["by"], "agent")
        self.pause(START, "on", "--until", DUE)
        self.assertIn("Paused", self.pause(DUE).stdout)
        self.assertTrue(c.panicked(hard=True))
        self.assertNotEqual(self.pause(DUE, "off", check=False).returncode, 0)
        self.assertTrue(c.panicked(hard=True))
        self.fm("pause", "off", env={"FOREMAN_NOW": DUE})  # operator outside the session
        self.assertFalse(c.panicked())
        self.pause(START, "on", "--for-user", agent=True)
        self.assertIn("only they lift it", self.pause(DUE).stdout)
        self.assertNotEqual(self.pause(DUE, "off", agent=True, check=False).returncode, 0)
        self.assertTrue(self.flag.exists())

    def test_partial_or_unrecognized_timed_record_is_never_a_resume(self):
        self.pause(START, "on", "--until", DUE)
        row = self.flag.read_text()
        for broken in (row.rstrip(), row.replace(DUE, "bad"), row.replace("}", ', "maintenance": true}'),
                       row.replace("04-01", "4-1"), row.replace("Z", "z")):
            self.flag.write_text(broken)
            self.assertIn("Paused", self.pause(DUE).stdout)
            self.assertEqual(self.flag.read_text(), broken)

    def test_unavailable_lock_leaves_pause_and_replacement_intact(self):
        self.pause(START, "on", "--until", DUE)
        with mock.patch.dict(os.environ, FOREMAN_NOW=DUE):
            with mock.patch.object(os, "remove", side_effect=PermissionError):
                self.assertTrue(c.panicked())
            with c.lock(c._pause_lock()):
                self.assertTrue(c.panicked())
            self.assertTrue(self.flag.exists())
            self.pause(START, "on")
            self.assertTrue(c.panicked())
            self.assertEqual(c.pause_info()["by"], "user")
