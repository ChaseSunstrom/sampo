"""T-7173/T-7174/T-7589/T-7590/T-7591: the dated rows in models.py's retiring table flip on their own day. Each test
pins the announced day and replacement as literals (the dates the user was told), so editing a row's date in the table
without also editing the pin fails here, instead of the test following the table. Each row is checked two ways: with an
explicit today, and through $FOREMAN_TODAY on the default path (retired(id) with no today), so neither the argument nor
the env pin can break unnoticed. No test reads the clock."""
import datetime
import os
import unittest
import unittest.mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m


class RetiringRowsFlipOnTheirDay(unittest.TestCase):
    def assertFlips(self, model_id, day, replacement):
        # a day after models.RETIRED_AS_OF is announced (RETIRING, for RETIRING_DAYS before it); on or before it the row
        # lives in RETIRED with no announcement (T-6711 moved sonnet 4.5 there). The date decides the table, so a row
        # moved across the line fails here instead of the test following the table.
        announced = day > m.RETIRED_AS_OF
        self.assertIs(model_id in m.RETIRING, announced, f"{model_id} is in the wrong table for {day}")
        self.assertIs(model_id in m.RETIRED, not announced, f"{model_id} is in the wrong table for {day}")
        table = m.RETIRING if announced else m.RETIRED
        self.assertEqual(table[model_id][:2], (day, replacement), f"{model_id} table row drifted from its pin")
        before = (datetime.date.fromisoformat(day) - datetime.timedelta(days=1)).isoformat()
        self.assertIsNone(m.retired(model_id, today=before), f"{model_id} retired before {day}")
        if announced:
            self.assertIsNotNone(m.retiring(model_id, today=before), f"{model_id} not announced before {day}")
        else:
            self.assertIsNone(m.retiring(model_id, today=before), f"{model_id} announced after it was retired")
        hit = m.retired(model_id, today=day)
        self.assertIsNotNone(hit, f"{model_id} not retired on {day}")
        self.assertEqual((hit["date"], hit["replacement"]), (day, replacement))
        self.assertIsNone(m.retiring(model_id, today=day), f"{model_id} still announced on its day")
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_TODAY": before}):
            self.assertIsNone(m.retired(model_id), f"{model_id} retired by $FOREMAN_TODAY before {day}")
        with unittest.mock.patch.dict(os.environ, {"FOREMAN_TODAY": day}):
            self.assertEqual(m.retired(model_id)["replacement"], replacement, f"{model_id} default path on {day}")

    def test_T7173_gpt5_retires_on_its_day_to_its_table_replacement(self):
        self.assertFlips("gpt-5-2025-08-07", "2026-12-11", "gpt-5.6-sol")

    def test_T7174_o3_retires_on_its_day_to_its_table_replacement(self):
        self.assertFlips("o3-2025-04-16", "2026-12-11", "gpt-5.6-sol")

    def test_gpt4o_retires_on_its_day_to_its_table_replacement(self):
        # T-7589's pin, claude-sonnet-4-5, flipped on 2026-11-30 and moved to RETIRED; this pins a row still in _RETIRING_ROWS
        self.assertFlips("gpt-4o-2024-08-06", "2027-01-14", "gpt-6-luna")

    def test_T7590_gpt5_mini_retires_on_its_day_to_its_table_replacement(self):
        self.assertFlips("gpt-5-mini-2025-08-07", "2026-12-11", "gpt-5.6-terra")

    def test_T7591_gpt5_nano_retires_on_its_day_to_its_table_replacement(self):
        self.assertFlips("gpt-5-nano-2025-08-07", "2026-12-11", "gpt-5.6-luna")


if __name__ == "__main__":
    unittest.main()
