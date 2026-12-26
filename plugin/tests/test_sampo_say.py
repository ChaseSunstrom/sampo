"""T-7192: only the named project or recipient sees local steering. No services or models."""
# map-links: plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py
import json
from unittest import mock

from test_bus import Base
from sampo import bus, core as c


class Steering(Base):
    def setUp(self):
        super().setUp()
        self.p = self.project()
        self.task_id = c.active_brief_fast(self.p, self.p.lane).id
        self.snap("builder-one")
        self.snap("builder-two")
        self.snap("outside-id", project="outside")
        self.snap("sender-000")

    def submit(self, *args, check=True):
        return self.fm("say", *args, "--json", env={"CLAUDE_CODE_SESSION_ID": "sender-000"}, check=check)

    def test_the_five_kinds_are_visible_once_at_the_next_real_hook_and_only_to_the_target(self):
        for kind in ("steer", "requirement", "priority", "question", "stop"):
            sent = json.loads(self.submit("--to", "builder-o", "--kind", kind, "inspect the parser").stdout)
            self.assertEqual((sent["type"], sent["targets"]), (kind, ["builder-one"]))
            self.assertEqual(sent["needs_decision"], kind in ("requirement", "question"))
            self.assertIn(kind.capitalize(), self.note("builder-one")[1].get("additionalContext", ""))
            self.assertNotIn("inspect the parser", self.note("builder-one")[1].get("additionalContext", ""))
        self.assertFalse(bus.unread("builder-two"))
        self.assertFalse(bus.unread("builder-other"))
        self.assertFalse(bus.unread("outside-id"))
        self.assertEqual(bus.steering_tick(self.p), [])

    def test_broadcast_is_explicit_and_frozen_in_the_project(self):
        sent = json.loads(self.submit("--to", "all", "check again").stdout)
        self.assertEqual(set(sent["targets"]), {"builder-one", "builder-two"})
        self.assertEqual(sent["type"], "steer")
        self.assertFalse(bus.unread("outside-id"))
        self.assertFalse(bus.unread("sender-000"))
        self.assertFalse(bus.unread("future-worker"))
        self.assertEqual(len(bus.unread("builder-one")), 1)

    def test_an_ambiguous_or_cross_project_target_never_turns_into_a_broadcast(self):
        for args in (["plain"], ["--to", "all", " "], ["--to", "all", "x" * 2001],
                     ["--to", "", "plain"], ["--to", "builder", "plain"], ["--to", "builder-o!", "plain"],
                     ["--to", "outside-id", "plain"], ["--to", "T-9090", "plain"],
                     ["--to", "sender-000", "plain"], ["--to", "all", "--kind", "hand", "plain"]):
            self.assertNotEqual(self.submit(*args, check=False).returncode, 0)
        self.assertEqual(bus._mail(), [])

    def test_runner_and_pilot_have_independent_cursors_and_no_authority_to_act(self):
        self.submit("--to", self.task_id, "--kind", "question", "investigate the parser")
        self.submit("--to", "all", "--kind", "stop", "look before proceeding")
        with mock.patch.object(bus, "_mail", wraps=bus._mail) as read:
            for task, expected in [(None, ["question", "stop"]), ("T-1234", []),
                                   (self.task_id, ["question", "stop"])]:
                rows = bus.steering_tick(self.p, task)
                self.assertEqual([r["type"] for r in rows], expected)
                self.assertEqual(bus.steering_tick(self.p, task), [])
            self.assertEqual(read.call_count, 3)
        self.assertEqual(len(bus.unread("builder-two")), 2)
        self.assertFalse(c.panicked())
        self.assertFalse(any("investigate the parser" in json.dumps(e) for e in c.ledger_tail(self.p, 12)))
        self.assertEqual(bus.steering_tick(self.p), [])

    def test_a_refused_delivery_survives_and_cannot_spend_the_builders_receipt(self):
        self.submit("--to", "all", "--kind", "requirement", "read carefully")
        with mock.patch.object(c, "log_event", side_effect=OSError("full")):
            self.assertEqual(bus.steering_tick(self.p), [])
        with mock.patch.object(c, "log_event", return_value=None) as busy:
            self.assertEqual(bus.steering_tick(self.p), [])
            self.assertFalse(busy.call_args.kwargs["wait"])
        self.assertEqual(len(bus.steering_tick(self.p)), 1)
        self.assertEqual(len(bus.unread("builder-one")), 1)
        self.assertEqual(bus.steering_tick(self.p), [])
