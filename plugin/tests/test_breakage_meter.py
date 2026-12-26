"""T-13307: breakage_tick writes one foresight_meter row per local day. recall = caught / left_out: left_out are the tasks a
merge train red-listed (lane_train_red) in the METER_DAYS window; caught are those of them whose red an earlier red had
already named on the same files (what a hazard card would have said before the lane was built). The row is a ledger event,
written once on the day's tick, so a second tick the same day writes nothing and the next day writes one more."""
import datetime
import unittest
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c
from sampo import foresight as fs


def iso(day, hour=12):
    return f"{day.isoformat()}T{hour:02d}:00:00Z"


class MeterFormula(unittest.TestCase):
    def test_concurrent_reds_cannot_predict_each_other(self):
        day = datetime.date(2026, 12, 10)
        reds = [dict(task=tid, at=iso(day), failing=["k"], files=["a.py"]) for tid in ("T-1", "T-2")]
        reds.append(dict(task="T-3", at=iso(day, 13), failing=["k"], files=["a.py"]))
        for events in (reds, reversed(reds)):
            got = fs.meter_numbers(events, day, day + datetime.timedelta(days=1))
            self.assertEqual(got, dict(left_out=3, caught=1, recall=0.3333))

    def test_recall_is_caught_over_left_out_and_a_red_needs_an_earlier_red_on_the_same_files(self):
        d = datetime.date(2026, 12, 10)
        reds = [
            {"task": "T-1", "at": iso(d), "failing": ["test_a.ClassA"], "files": ["plugin/lib/x.py"]},
            {"task": "T-2", "at": iso(d, 13), "failing": ["test_a.ClassA"], "files": ["plugin/lib/x.py"]},  # named before
            {"task": "T-3", "at": iso(d, 14), "failing": ["test_b.ClassB"], "files": ["plugin/lib/y.py"]},  # a new class
            {"task": "T-4", "at": iso(d, 15), "failing": ["test_a.ClassA"], "files": ["plugin/lib/z.py"]},  # other files
        ]
        got = fs.meter_numbers(reds, start=d, end=d + datetime.timedelta(days=1))
        self.assertEqual((got["left_out"], got["caught"]), (4, 1))
        self.assertEqual(got["recall"], round(1 / 4, 4))

    def test_only_reds_in_the_window_are_left_out_but_history_before_it_still_names_them(self):
        d = datetime.date(2026, 12, 10)
        reds = [{"task": "T-0", "at": iso(d - datetime.timedelta(days=3)), "failing": ["k"], "files": ["a.py"]},
                {"task": "T-1", "at": iso(d), "failing": ["k"], "files": ["a.py"]}]
        got = fs.meter_numbers(reds, start=d, end=d + datetime.timedelta(days=1))
        self.assertEqual((got["left_out"], got["caught"], got["recall"]), (1, 1, 1.0))

    def test_no_left_out_task_gives_no_recall(self):
        got = fs.meter_numbers([], start=datetime.date(2026, 12, 10), end=datetime.date(2026, 12, 11))
        self.assertEqual((got["left_out"], got["caught"], got["recall"]), (0, 0, None))


class MeterRowPerDay(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.day = datetime.date(2026, 12, 10)
        for i, (task, cls, files) in enumerate([("T-1", "test_a.ClassA", ["x.py"]), ("T-2", "test_a.ClassA", ["x.py"]),
                                                  ("T-3", "test_b.ClassB", ["y.py"])]):
            c.log_event(self.p, "lane_train_red", task=task, data={"failing": [cls], "files": files},
                        ts=iso(self.day, 10 + i))

    def tick(self, days=0):
        return fs.breakage_tick(c.find_project(self.repo), today=self.day + datetime.timedelta(days=days), budget=10 ** 12)

    def meters(self):
        return [e for e in c.ledger_events(self.p, ("foresight_meter",))]

    def test_a_tick_writes_one_row_with_the_formula_and_a_second_tick_the_same_day_writes_none(self):
        self.tick()
        self.tick()
        rows = self.meters()
        self.assertEqual(len(rows), 1)
        d = rows[0]["data"]
        self.assertEqual((d["day"], d["left_out"], d["caught"]), (self.day.isoformat(), 3, 1))
        self.assertEqual(d["recall"], round(1 / 3, 4))

    def test_the_next_day_writes_one_more_row(self):
        self.tick()
        self.tick(1)
        self.assertEqual([e["data"]["day"] for e in self.meters()],
                         [self.day.isoformat(), (self.day + datetime.timedelta(days=1)).isoformat()])

    def test_exactly_thirty_dates_count_and_the_day_before_can_predict(self):
        for n, age in enumerate((30, 29, -1), start=4):
            c.log_event(self.p, "lane_train_red", task=f"T-{n}", data={"failing": ["k"], "files": ["a.py"]},
                        ts=iso(self.day - datetime.timedelta(days=age)))
        self.tick()
        row = self.meters()[0]["data"]
        self.assertEqual((row["window_days"], row["left_out"], row["caught"], row["recall"]), (30, 4, 2, 0.5))

    def test_interrupted_meter_append_does_not_lose_the_day_or_double_count_on_retry(self):
        log = c.log_event
        for day in (0, 1):
            def interrupted(p, event, *args, **kw):
                if event != "foresight_meter":
                    return log(p, event, *args, **kw)
                if day:
                    log(p, event, *args, **kw)
                raise OSError("interrupted meter append")

            with mock.patch.object(c, "log_event", side_effect=interrupted), \
                    self.assertRaisesRegex(OSError, "interrupted meter append"):
                self.tick(day)
            self.tick(day)
            self.tick(day)
            wanted = (self.day + datetime.timedelta(days=day)).isoformat()
            self.assertEqual([e["data"]["day"] for e in self.meters()].count(wanted), 1)


if __name__ == "__main__":
    unittest.main()
