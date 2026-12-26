"""T-5480: discovered and followup findings file no faster than the day closes tasks. The per-trigger allowance followed
only the trigger's own record (40 a day for a clean one), so a flood of findings filed 40 tasks a day whatever closed. Now
the day's filings from both triggers together are held to the tasks closed that day plus a small floor; an overdue held
item files past the allowance but never past that room; a noticed item naming a file an open task owns becomes a low
follow-up on that task, not a task of its own."""
import datetime
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import triggers


class GrowthGate(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.seq = 0

    def item(self, source="discovered"):
        self.seq += 1
        return {"text": f"FIX: {source} finding number {self.seq} of the day", "type": "FIX", "source": source, "tier": "S"}

    def close(self, n):
        for _ in range(n):
            c.log_event(self.p, "task_done", task="T-0", data={}, session="test")

    def test_the_day_files_no_more_than_it_closed_plus_a_floor(self):
        filed = [triggers.file_or_hold(self.p, self.item()) for _ in range(5)]
        self.assertEqual(sum(x is not None for x in filed), triggers.CLOSE_FLOOR, "nothing closed: only the floor files")
        self.assertEqual(len(triggers.held(self.p)), 5 - triggers.CLOSE_FLOOR)
        self.close(3)
        self.assertEqual(len(triggers.drain(self.p)), 3, "three tasks closed make room for three held findings")
        self.assertEqual(triggers.held(self.p), [])

    def test_only_a_budget_the_user_set_lifts_the_closed_room_and_only_for_its_trigger(self):
        now = triggers._local_now()
        with mock.patch.dict(triggers.SCRIPTS_BUDGET, {"discovered": 20}):  # a default Sampo ships is not the user's word
            self.assertEqual(triggers.row(self.p, "discovered")["budget"], 20)
            self.assertEqual(triggers._room(self.p, "discovered", now), triggers.CLOSE_FLOOR)
        self.fm("triggers", "set", "discovered", "--route", "inbox")  # a row of the user's with no number in it
        self.assertEqual(triggers._room(self.p, "discovered", now), triggers.CLOSE_FLOOR)
        self.fm("triggers", "set", "discovered", "--budget", "6")
        filed = [triggers.file_or_hold(self.p, self.item()) for _ in range(8)]
        self.assertEqual(sum(x is not None for x in filed), 6, "the user's six file, with no task closed today")
        self.assertIsNone(triggers.file_or_hold(self.p, self.item("followup")), "the other trigger keeps the closed room")

    def test_an_overdue_item_past_the_users_number_waits_for_a_closed_task(self):
        self.fm("triggers", "set", "discovered", "--budget", "3")
        for _ in range(5):
            triggers.file_or_hold(self.p, self.item())
        old = triggers._utc(triggers._local_now() - datetime.timedelta(days=triggers.MAX_WAIT_DAYS + 3))
        items = [dict(e, held_at=old) for e in triggers.held(self.p)]
        self.assertEqual(len(items), 2)
        triggers._write_held(self.p, items)
        self.assertEqual(triggers.drain(self.p), [], "three filed, no task closed: past the number and past the closed room")
        self.fm("triggers", "set", "discovered", "--budget", "unlimited")
        self.assertEqual(len(triggers.drain(self.p)), 2, "the user lifted the limit")

    def test_an_overdue_item_files_past_the_allowance_but_not_past_the_closed_room(self):
        for _ in range(triggers.CLOSE_FLOOR + 2):
            triggers.file_or_hold(self.p, self.item())
        old = triggers._utc(triggers._local_now() - datetime.timedelta(days=triggers.MAX_WAIT_DAYS + 3))
        items = triggers.held(self.p)
        for e in items:
            e["held_at"] = old
        triggers._write_held(self.p, items)
        self.assertEqual(triggers.drain(self.p), [], "overdue but no task closed today: nothing files")
        self.close(1)
        self.assertEqual(len(triggers.drain(self.p)), 1, "one closed task lets one overdue finding file")
        self.assertEqual(len(triggers.held(self.p)), len(items) - 1)

    def test_a_noticed_item_naming_an_open_tasks_file_is_a_low_follow_up_not_a_task(self):
        owner = self.fm_json("task", "new", "Tighten the held list ordering", "--type", "FIX", "--tier", "S",
                             "--scope", "plugin/lib/sampo/triggers.py")["id"]
        before = len(c.load_briefs(self.p))
        text = "FIX: the held list in plugin/lib/sampo/triggers.py drops an item on a second drain"
        tid = triggers.owned_note(self.p, text, "noticed by an agent in research R")
        self.assertEqual(tid, owner)
        self.assertEqual(len(c.load_briefs(self.p)), before, "no task of its own")
        follow = c.find_brief(self.p, owner).section(triggers.FOLLOW)
        self.assertIn("- [ ] low: Noticed:", follow)
        self.assertIn("noticed by an agent in research R", follow)
        self.assertIsNone(triggers.owned_note(self.p, "FIX: a fault in plugin/lib/sampo/other.py", "why"))
