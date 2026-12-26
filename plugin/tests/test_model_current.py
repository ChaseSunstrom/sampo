"""T-5293. Synthetic switch events and a file-only SDK inbox in a disposable home."""
import json
import os
import time
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, modelup as m, setup


class ReturnChoice(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.pl = {"session_id": "fixture-sid", "cwd": self.repo}
        self.inbox = Path(m._dir(), "sdk", "fixture-sid.jsonl")
        self.inbox.parent.mkdir(parents=True, exist_ok=True)
        self.inbox.touch()
        sdk = mock.patch.dict(os.environ, CLAUDE_CODE_ENTRYPOINT="sdk-cli")
        sdk.start()
        self.addCleanup(sdk.stop)
        m.on_switch(dict(self.pl, from_model="claude-sonnet-4-6", to_model="claude-haiku-4-5", source="auto"))

    def requests(self):
        return [json.loads(s)["request"] for s in self.inbox.read_text().splitlines()]

    def events(self):
        return [row for row in c.ledger_tail(self.p) if row.get("event") == "model_back"]

    def test_pin_is_the_sent_choice_even_when_status_is_read_after_a_pin_change(self):
        m.set_pin("opus[1m]")
        self.assertEqual(m.downgraded()[0]["way_back"], "/model opus[1m]")
        m.after_stop(self.pl)
        m.set_pin("sonnet")
        m.after_stop(self.pl)
        self.assertEqual(self.requests(), [{"subtype": "set_model", "model": "opus[1m]"}])
        self.assertIn("/model opus[1m] sent", m.downgraded()[0]["way_back"])
        self.assertEqual(len(self.events()), 1)

    def test_no_pin_uses_original_family_and_never_confirms_an_unrelated_switch(self):
        m.after_stop(self.pl)
        self.assertEqual(self.requests(), [{"subtype": "set_model", "model": "sonnet"}])
        self.assertIsNone(m.pre_switch(dict(self.pl, to_model="claude-opus-5", source="command")))
        self.assertIsNotNone(m.pre_switch(dict(self.pl, to_model="claude-sonnet-4-6", source="command")))

    def test_invalid_pin_neither_sends_nor_logs_a_success(self):
        m.set_pin("invalid choice")
        m.after_stop(self.pl)
        self.assertFalse(self.requests())
        self.assertFalse(self.events())
        self.assertNotIn("invalid choice", m.downgraded()[0]["way_back"])

    def test_partial_settings_and_a_pending_suspension_after_opt_out_never_switch(self):
        Path(m._cfg_path()).write_text("{")
        m.after_stop(self.pl)
        self.assertFalse(self.requests())
        Path(m._cfg_path()).write_text('{"newest": false}')
        state = m._load("fixture-sid")
        state["error"] = {"kind": "suspended", "to": "haiku"}
        m._save("fixture-sid", state)
        m.after_stop(self.pl)
        self.assertFalse(self.requests())

    def test_disabled_and_manual_choice_prevent_restore(self):
        m.set_newest(False)
        m.after_stop(self.pl)
        m.on_switch(dict(self.pl, from_model="claude-haiku-4-5", to_model="sonnet", source="picker"))
        m.set_newest(True)
        m.after_stop(self.pl)
        self.assertFalse(self.requests())
        self.assertFalse(self.events())


class DailyRefresh(ForemanTestCase):
    """T-5293: the settings refresh runs once a day per machine (one stamp under the Sampo home), from the timer's tick,
    and a change is logged as model_repin in the ledger of the project that ran it. Newest off changes nothing."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.other = SimpleNamespace(dir=self.p.dir, root=self.p.root, slug="other-project")  # a second project, same machine
        self.today = time.time()

    def repins(self):
        return [row for row in c.ledger_tail(self.p) if row.get("event") == "model_repin"]

    def test_one_refresh_a_day_across_two_projects(self):
        with mock.patch.object(setup, "fix_model", return_value="model = 'best' (was 'sonnet')") as fix:
            self.assertEqual(m.daily(self.p, now=self.today), "model = 'best' (was 'sonnet')")
            self.assertEqual(m.daily(self.other, now=self.today + 60), "")  # the same day, the other project: no second run
        fix.assert_called_once()
        self.assertEqual(len(self.repins()), 1)
        with mock.patch.object(setup, "fix_model", return_value="") as fix:
            m.daily(self.p, now=self.today + 2 * 86400)  # a later day runs once more, and nothing changed: no event
        fix.assert_called_once()
        self.assertEqual(len(self.repins()), 1)

    def test_newest_off_changes_nothing(self):
        with mock.patch.object(m, "newest_on", return_value=False), mock.patch.object(setup, "fix_model") as fix:
            self.assertEqual(m.daily(self.p, now=self.today), "")
        fix.assert_not_called()
        self.assertFalse(os.path.exists(os.path.join(c.state_dir(), m.DAILY)))
        self.assertEqual(self.repins(), [])
