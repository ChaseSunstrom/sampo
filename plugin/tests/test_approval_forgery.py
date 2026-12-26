"""T-14021. Shared consent checks for the local task worker and plugin hook."""
import json
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

import helpers  # noqa: F401
from sampo import core, hooks, smith


class TrustLifetime(unittest.TestCase):
    """T-13145. Only the mod's current UTC record can enable trust."""

    def setUp(self):
        from pathlib import Path
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "trust.json"
        self.enterContext(mock.patch.object(core, "trust_path", return_value=str(self.path)))
        self.enterContext(mock.patch.object(core, "consent_overridden", return_value=False))

    def test_trust_lasts_until_it_is_turned_off_and_never_from_the_future(self):
        at = "2026-12-23T14:00:00Z"
        issued = core.parse_ts(at).timestamp()
        self.path.write_text(json.dumps({"on": True, "at": at, "via": "composer"}))
        with mock.patch.object(core.time, "time") as now:
            for later in (0, 900, 30 * 86400):
                now.return_value = issued + later
                self.assertIsNotNone(core.trusted())
            now.return_value = issued - 1
            self.assertIsNone(core.trusted())
        with mock.patch.object(core, "log_event"):
            core.end_trust(object())
        self.assertIsNone(core.trusted())

    def test_a_record_typed_when_trust_lasted_15_minutes_stays_expired(self):
        at = "2026-12-22T00:03:02Z"
        self.path.write_text(json.dumps({"on": True, "at": at, "via": "composer"}))
        with mock.patch.object(core.time, "time", return_value=core.parse_ts(at).timestamp() + 86400):
            self.assertIsNone(core.trusted())

    def test_unknown_or_expired_time_does_not_authorize_and_off_remains_available(self):
        for stamp in (None, True, 0, {}, "", "yesterday", "2020-01-01T00:00:00Z"):
            with self.subTest(stamp=stamp):
                self.path.write_text(json.dumps({"on": True, "at": stamp}))
                self.assertIsNone(core.trusted())
        with mock.patch.object(core, "log_event") as logged:
            self.assertTrue(core.end_trust(object()))
            self.assertFalse(self.path.exists())
            self.assertFalse(core.end_trust(object()))
            logged.assert_called_once()


class ConsentReaders(unittest.TestCase):
    def test_only_a_list_of_category_names_can_authorize_work(self):
        with mock.patch.object(core, "consent_overridden", return_value=False):
            for value in (None, True, "plugin", {"plugin": False}, ["plugin", None], ["plugin", {}]):
                with self.subTest(value=value):
                    self.assertEqual(core.consent_allow(SimpleNamespace(meta={"allow": value})), set())
            self.assertEqual(core.consent_allow(SimpleNamespace(meta={"allow": ["plugin"]})), {"plugin"})

    def test_task_worker_stops_at_the_shared_decision_before_it_reads_checks(self):
        task = {"id": "T-0001", "status": "planned", "confirm": True, "allow": ["confirm"], "criteria": []}
        run = SimpleNamespace(fm=lambda *a: (0, json.dumps(task)))
        with mock.patch.object(core, "consent_allow", return_value=set()) as read:
            with self.assertRaisesRegex(smith.CodeError, "waits for your own yes"):
                smith._load_task(run, task["id"])
        read.assert_called_once()
        self.assertEqual(read.call_args.args[0].meta["allow"], task["allow"])

    def test_plugin_consumer_preserves_the_grant_when_consent_is_absent(self):
        brief = SimpleNamespace(meta={"allow": ["plugin"]})
        guard = SimpleNamespace(plugin_target=lambda _: "?")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(core, "find_brief", return_value=brief), \
                mock.patch.object(core, "consent_allow", return_value=set()) as read, \
                mock.patch.object(core, "save_brief") as save:
            refusal = hooks._use_plugin_grant(SimpleNamespace(dir=tmp), "T-0001", "fixture", "sid", guard=guard)
        self.assertTrue(refusal)
        read.assert_called_once_with(brief)
        save.assert_not_called()
        self.assertEqual(brief.meta["allow"], ["plugin"])
