"""T-5187: the openings 'Today you cannot', 'Today, you can't', 'You can't' and 'You cannot' are written in the form
admit requires ('Today you can't'), as T-3045 did for with_this (2,521 rows were rejected for the today opening by
2026-11-19); rows shows the normalised line to every reader; an old write reject that passes now gets a new write event
through readmit; a today line saying something else stays rejected. No model runs: every row is planted."""
# map-links: plugin/lib/sampo/moonscale.py
import json
import os

from test_moons_scale import _Moons, good

TAIL = "tell a flaky test from a real failure until it has cost you a morning."
CELL = {"kind": "bugs", "scale": "file", "surface": "terminal"}


class TodayOpening(_Moons):
    def plant(self, today):
        """A stored candidate whose today line is `today`, with its old write reject, as the 2026-11-19 store held them."""
        d = self.ms._dir(self.p)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, self.ms.CANDIDATES), "w") as f:
            f.write(json.dumps(dict(good(today=today), id="C-000001", at="t", cell=CELL, model="haiku", batch=1)) + "\n")
        with open(os.path.join(d, self.ms.FUNNEL), "w") as f:
            f.write(json.dumps({"id": "C-000001", "at": "t", "stage": "write", "verdict": "rejected",
                                "reason": 'line: today must start "Today you can\'t"'}) + "\n")

    def test_each_opening_is_written_in_the_form_admit_requires_at_write(self):
        for opening in ("Today you cannot", "Today, you can't", "Today, you cannot", "You can't", "You cannot",
                        "today you can’t", "TODAY, YOU CANNOT"):
            with self.subTest(opening=opening):
                out = self.ms.add(self.p, [good(today=f"{opening} {TAIL}")], CELL, "haiku", 1)
                self.assertEqual(out[-1][1], "kept", out)
                self.assertEqual(self.ms.rows(self.p)[-1]["today"], f"Today you can't {TAIL}")

    def test_the_form_admit_requires_is_untouched(self):
        self.ms.add(self.p, [good(today=f"Today you can't {TAIL}")], CELL, "haiku", 1)
        self.assertEqual(self.ms.rows(self.p)[0]["today"], f"Today you can't {TAIL}")

    def test_a_today_line_saying_something_else_stays_rejected(self):
        for today in ("Today you can see every flaky test.", "Yesterday you couldn't tell a flaky test.",
                      "Today you can' t tell.", "You cannotate nothing.", "Today, nothing works.", "Today, you canned it."):
            with self.subTest(today=today):
                out = self.ms.add(self.p, [good(today=today)], CELL, "haiku", 1)
                self.assertEqual(out[-1][1], "rejected", today)
                self.assertTrue(out[-1][2].startswith("line: today"), out)

    def test_admit_itself_is_unchanged_for_a_raw_row(self):
        self.assertFalse(self.ms.admit(good(today=f"You can't {TAIL}"))[0], "the rule is on the written row: the write normalises")

    def test_rows_show_the_normalised_line_and_the_stored_one_is_untouched(self):
        self.plant(f"Today, you cannot {TAIL}")
        self.assertEqual(self.ms.rows(self.p)[0]["today"], f"Today you can't {TAIL}")
        with open(os.path.join(self.ms._dir(self.p), self.ms.CANDIDATES)) as f:
            self.assertEqual(json.loads(f.readline())["today"], f"Today, you cannot {TAIL}")

    def test_an_old_write_reject_that_passes_now_gets_a_new_event_and_a_rerun_adds_none(self):
        self.plant(f"You cannot {TAIL}")
        self.assertEqual(self.ms.readmit(self.p, dry=True), 1)
        self.assertEqual(self.ms.fate(self.p)["C-000001"]["verdict"], "rejected", "a dry count writes nothing")
        self.assertEqual(self.ms.readmit(self.p), 1)
        self.assertEqual((self.ms.fate(self.p)["C-000001"]["stage"], self.ms.fate(self.p)["C-000001"]["verdict"]),
                         ("write", "kept"))
        self.assertEqual(self.ms.readmit(self.p), 0)

    def test_an_old_reject_with_another_today_line_stays_rejected(self):
        self.plant("Today you can see every flaky test.")
        self.assertEqual(self.ms.readmit(self.p), 0)
        self.assertEqual(self.ms.fate(self.p)["C-000001"]["verdict"], "rejected")
