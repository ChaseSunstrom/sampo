# map-links: plugin/lib/sampo/limits.py plugin/lib/sampo/cli.py
"""T-10502: `sampo limits` lists every limit in force with its value, when, why and who set it, changes nothing, and flags
a steer-set limit that has held a day. A pace drop set by a steer an hour ago is not flagged; the same drop two days old is."""
import json
import os
import time

from helpers import ForemanTestCase

from sampo import core as c
from sampo import limits


class LimitsRegistry(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("task", "new", "Limits fixture", "--type", "FEATURE", "--tier", "S", "--ac", "it lists :: true",
                "--step", "build it", "--focus")
        self.p = c.find_project(self.repo)

    def _steer_drop(self, ago):
        c.log_event(self.p, "drive", data={"on": True, "pace_drops": False}, session="s",
                    ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - ago)))
        c.update_meta(self.p, pace_drops=False)

    def test_a_steer_set_pace_drop_held_a_day_is_flagged_and_an_hour_old_one_is_not(self):
        self._steer_drop(3 * 86400)
        pace = [r for r in limits.rows(self.p) if r["limit"] == "pace drops"][0]
        self.assertEqual((pace["value"], pace["set_by"], pace["recheck"]), ("off", "steer", True))
        self.assertNotEqual(pace["set_at"], "unknown")
        self.assertEqual(pace["why"], "drive --pace off: a user steer")
        self._steer_drop(3600)  # the newest drive event that carries pace_drops decides when it was set
        pace = [r for r in limits.rows(self.p) if r["limit"] == "pace drops"][0]
        self.assertFalse(pace["recheck"], "a drop set an hour ago is not due for a re-check")

    def _bury(self, n=5001):
        """n newer ledger rows, as a busy pool writes in a day."""
        row = json.dumps({"ts": c.now(), "session_id": "s", "project": self.p.slug, "task": None, "event": "note", "data": {}})
        c.append_line(os.path.join(self.p.dir, "ledger.jsonl"), (row + "\n") * n)

    def _pace(self, now=None):
        return next(r for r in limits.rows(self.p, now) if r["limit"] == "pace drops")

    def test_a_pace_steer_is_still_named_and_flagged_under_thousands_of_newer_events(self):
        self.fm("drive", "on", "--pace", "off")
        self._bury()
        for later, due in ((60, False), (2 * 86400, True)):
            pace = self._pace(time.time() + later)
            self.assertEqual((pace["set_by"], pace["recheck"]), ("steer", due))
            self.assertNotEqual(pace["set_at"], "unknown")

    def test_a_pace_steer_from_before_its_time_was_stored_is_found_in_the_whole_ledger(self):
        self._steer_drop(3 * 86400)
        self._bury()
        self.assertEqual((self._pace()["set_by"], self._pace()["recheck"]), ("steer", True))

    def test_listing_changes_nothing_and_every_row_has_the_five_fields(self):
        self._steer_drop(60)
        before = c.read_meta(self.p)
        rows = limits.rows(self.p)
        self.assertEqual(before, c.read_meta(self.p))
        self.assertTrue(rows)
        for r in rows:
            self.assertTrue({"limit", "value", "set_at", "why", "set_by", "recheck"} <= set(r))
            self.assertIn(r["set_by"], ("user", "steer", "default", "unknown"))

    def test_the_verb_has_json_and_names_the_limits_to_recheck(self):
        self._steer_drop(2 * 86400)
        data = json.loads(self.fm("limits", "--json").stdout)
        self.assertIn("pace drops", [r["limit"] for r in data["limits"]])
        self.assertIn("pace drops", data["recheck"])
