"""T-10536 (c13 of T-10492): `sampo connect test` (a dry-run probe through the gateway), `sampo connect history` (the recent
calls from the ledger), and a doctor check that warns on a connector whose last three calls failed. Connectors are tested
against a marker kind whose every call leaves a file behind, so a test can see which action the kind actually ran."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import doctor as d
from sampo.connectors import gateway, health, perms, registry
from sampo.connectors.registry import Action, ConnectorError, Kind

LANE_VARS = ("SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD", "FOREMAN_SESSION_ID")


def as_person(test):
    """Run one test as a person: an allow is a person's grant, so a lane's variables are cleared for the test (and put
    back after it), as the gateway tests do."""
    env = mock.patch.dict(os.environ)
    env.start()
    test.addCleanup(env.stop)
    for key in LANE_VARS:
        os.environ.pop(key, None)


class Marks(Kind):
    """Every action leaves a file named after it in config dir, so the test sees what ran; send reaches nobody."""
    name = "marks"
    actions = {"read": Action("read", ("key",)), "send": Action("send", ("to", "text"))}

    def call(self, action, args, cfg, env):
        with open(os.path.join(cfg["dir"], action), "w") as f:
            f.write("ran")
        return {"ok": True}


class SendOnly(Kind):
    name = "sendonly"
    actions = {"send": Action("send", ("to", "text"))}

    def call(self, action, args, cfg, env):
        with open(os.path.join(cfg["dir"], action), "w") as f:
            f.write("ran")
        return {"ok": True}


registry.register(Marks())
registry.register(SendOnly())


class Probe(ForemanTestCase):
    """health.probe through the gateway, in process, against the marker kind: the probe reads, and a send never runs."""

    def setUp(self):
        super().setUp()
        as_person(self)
        self.path = os.path.join(self.tmp, "connectors.json")
        self.dir = os.path.join(self.tmp, "marks")
        os.makedirs(self.dir)
        self.events = []
        registry.add(self.path, "ops", "marks", config={"dir": self.dir})

    def ran(self, action):
        return os.path.exists(os.path.join(self.dir, action))

    def test_the_probe_runs_the_read_and_a_send_never_reaches_the_kind(self):
        perms.set_rule(self.path, "ops", "allow", "*")
        res = health.probe(self.path, "ops", ledger=self.events.append)
        self.assertEqual(res.status, "done")
        self.assertTrue(self.ran("read"), "the probe runs the kind's read")
        self.assertFalse(self.ran("send"), "a dry-run probe never sends")
        self.assertEqual([e["action"] for e in self.events], ["read"], "one ledger line, for the read")
        self.assertEqual(self.events[0]["actor"], health.PROBE_ACTOR)

    def test_a_kind_with_no_read_action_is_refused_and_nothing_runs(self):
        registry.add(self.path, "mail", "sendonly", config={"dir": self.dir})
        perms.set_rule(self.path, "mail", "allow", "*")
        with self.assertRaises(ConnectorError) as cm:
            health.probe(self.path, "mail", ledger=self.events.append)
        self.assertIn("nothing was sent", str(cm.exception))
        self.assertFalse(self.ran("send"))
        self.assertEqual(self.events, [], "a refused probe writes no call line")

    def test_a_probe_with_no_rule_is_held_for_a_person_not_run(self):
        res = health.probe(self.path, "ops", ledger=self.events.append)
        self.assertEqual(res.status, "pending", "perms asks a person when no rule names the call")
        self.assertFalse(self.ran("read"))


class Rows(ForemanTestCase):
    """history reads the ledger's connector_call lines, newest first, and doctor's check counts the last three."""

    def env(self, connector, status, action="read", ts="2026-12-10T10:00:00Z"):
        return {"event": "connector_call", "ts": ts, "task": None,
                "data": {"connector": connector, "action": action, "status": status, "error": "" if status == "done"
                         else f"{connector}.{action} failed", "actor": "role:x"}}

    def test_history_lists_the_recent_calls_newest_first_with_status_and_reason(self):
        events = [self.env("ops", "done", ts="2026-12-10T10:00:00Z"), self.env("mail", "failed", ts="2026-12-10T10:01:00Z"),
                  self.env("ops", "failed", "act", ts="2026-12-10T10:02:00Z")]
        rows = health.history(events, "ops", limit=10)
        self.assertEqual([(r["action"], r["status"]) for r in rows], [("act", "failed"), ("read", "done")])
        self.assertIn("ops.act failed", rows[0]["reason"])
        self.assertEqual(health.history(events, None, limit=2)[0]["connector"], "ops", "no name: every connector, newest first")
        self.assertEqual(len(health.history(events, None, limit=2)), 2, "limit caps the rows")

    def test_three_failures_in_a_row_are_flagged_and_one_success_resets_them(self):
        bad = [self.env("ops", "failed", ts=f"2026-12-10T10:0{i}:00Z") for i in range(3)]
        self.assertEqual(health.failing_connectors(bad), ["ops"])
        self.assertEqual(health.failing_connectors(bad[:2]), [], "two failures are not three")
        self.assertEqual(health.failing_connectors(bad + [self.env("ops", "done", ts="2026-12-10T10:09:00Z")]), [],
                         "a success resets it")
        self.assertEqual(health.failing_connectors(bad + [self.env("mail", "done", ts="2026-12-10T10:09:00Z")]), ["ops"],
                         "another connector's success does not reset it")
        held = self.env("ops", "pending", ts="2026-12-10T10:09:00Z")
        self.assertEqual(health.failing_connectors(bad + [held]), ["ops"],
                         "a held call did not run, so it neither fails nor resets the streak")
        self.assertEqual(health.failing_connectors(bad + [self.env("ops", "denied", ts="2026-12-10T10:09:00Z")]), ["ops"],
                         "a call a rule refused did not run either")


class Verbs(ForemanTestCase):
    """sampo connect test and history through the CLI, plus doctor's connectors check on a real project's ledger."""

    def setUp(self):
        super().setUp()
        as_person(self)
        self.fm("init")
        self.fm("connect", "add", "ops", "--kind", "fake")
        self.p = c.find_project(self.repo)

    def test_the_cli_test_probes_and_history_lists_the_probe(self):
        self.fm("connect", "allow", "ops", "read", "--for", health.PROBE_ACTOR)
        self.fm("connect", "allow", "ops", "send", "--for", health.PROBE_ACTOR)
        out = json.loads(self.fm("connect", "test", "ops", "--json").stdout)
        self.assertEqual(out["status"], "done")
        hist = json.loads(self.fm("connect", "history", "ops", "--json").stdout)["history"]
        self.assertEqual([(r["action"], r["status"]) for r in hist], [("read", "done")], "the send never ran, so no send row")
        self.assertIn("reason", hist[0])

    def test_doctor_warns_on_three_failed_calls_in_a_row_and_passes_after_a_success(self):
        for i in range(3):
            c.log_event(self.p, "connector_call", task=None, data={"connector": "ops", "action": "read", "status": "failed",
                                                                  "error": "timeout", "actor": "role:x"})
        r = d.check_connectors([self.p])
        self.assertEqual(r.status, "WARN")
        self.assertIn("ops", r.detail)
        c.log_event(self.p, "connector_call", task=None, data={"connector": "ops", "action": "read", "status": "done",
                                                              "error": "", "actor": "role:x"})
        self.assertEqual(d.check_connectors([self.p]).status, "PASS")

    def test_a_removed_connector_is_not_warned_about_by_its_old_lines(self):
        for i in range(3):
            c.log_event(self.p, "connector_call", task=None, data={"connector": "gone", "action": "read", "status": "failed",
                                                                  "error": "timeout", "actor": "role:x"})
        self.assertEqual(d.check_connectors([self.p]).status, "PASS", "gone is not in the registry any more")


if __name__ == "__main__":
    import unittest
    unittest.main()
