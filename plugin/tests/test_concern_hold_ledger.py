"""T-5223: the Stop hook's concern hold also books a project ledger event, concern_hold, with the session and the held
concern ids, so a report reads it with c.ledger_events and never the machine-wide events file. A Stop that holds nothing,
and a second Stop on the same saying, book none. Built on test_concerns_hold's seeded book and Stop runs."""
# map-links: plugin/lib/sampo/hooks.py
from test_concerns_hold import Case

from sampo import core as c


class HoldLedger(Case):
    def booked(self):
        return c.ledger_events(self.p, ("concern_hold",))

    def test_a_hold_books_one_ledger_event_with_the_session_and_the_concern_ids(self):
        self.prompt()
        cid = self.book()
        self.assertTrue(self.held(self.stop()))
        evs = self.booked()
        self.assertEqual(len(evs), 1, evs)
        self.assertEqual(evs[0]["data"]["concerns"], [cid])
        self.assertEqual(evs[0].get("session_id"), "sess-1")

    def test_a_second_stop_on_the_same_saying_books_none(self):
        self.prompt()
        self.book()
        self.assertTrue(self.held(self.stop()))
        self.assertFalse(self.held(self.stop()))
        self.assertEqual(len(self.booked()), 1)

    def test_logging_failure_does_not_lose_the_hold_or_wait_on_the_ledger(self):
        from unittest.mock import patch
        from sampo import hooks, concerns
        import time
        self.book()
        sd, pl = {"drive": True, "paused": False}, {"session_id": "sess-1", "last_assistant_message": "done"}
        with patch.object(hooks, "_turn_began", return_value=time.time() - 10), patch.object(hooks, "_event"), \
                patch.object(c, "log_event", side_effect=OSError) as emit, \
                patch.object(concerns, "hold", return_value=([{"id": "item"}], ["key"])), \
                patch.object(concerns, "hold_reason", return_value="reason"):
            self.assertEqual(hooks._concern_hold(self.p, sd, [], pl, {"drive": {}}), "reason")
        emit.assert_called_once_with(self.p, "concern_hold", session="sess-1", data={"concerns": ["item"]}, wait=False)

    def test_a_stop_that_holds_nothing_books_none(self):
        self.prompt()
        self.stop()
        self.assertEqual(self.booked(), [])
