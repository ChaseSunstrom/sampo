"""T-13315: prediction muting applies to the breakage warnings too. A warning kind with WARN_KEEP_RATE (70%) or better hits over
its last WARN_KEEP_N (30) scored rows keeps its full daily cap, whatever was dropped; under that it is muted, log-only as a
muted prediction kind is (a probation capture still comes once PROBATION_DAYS have passed). Fewer scored rows than 30 leave
the drop-based cap as it was. An unmute starts the count again."""
import datetime
import json
import os
import unittest

from helpers import ForemanTestCase
from sampo import core as c
from sampo import foresight as fs


def score(day, hit, wkind="date"):
    return {"kind": "warning-score", "id": f"S-{day}", "wkind": wkind, "at": f"2026-12-{day:02d}T10:00:00Z", "hit": hit,
            "acted": False}


class Verdict(unittest.TestCase):
    def test_thirty_scored_rows_under_seventy_percent_mute_the_kind(self):
        rows = [score(d, d <= 20) for d in range(1, 31)]  # 20 of 30: 67%
        self.assertEqual(fs._warn_verdict(rows, ""), "mute")

    def test_seventy_percent_or_better_over_thirty_keeps_the_cap(self):
        rows = [score(d, d <= 21) for d in range(1, 31)]  # 21 of 30: exactly 70%
        self.assertEqual(fs._warn_verdict(rows, ""), "keep")

    def test_only_the_last_thirty_count_and_fewer_than_thirty_leave_the_cap_alone(self):
        rows = [score(d, False) for d in range(1, 10)]
        self.assertIsNone(fs._warn_verdict(rows, ""))
        old = [dict(score(d, False), at=f"2026-11-{d:02d}T10:00:00Z") for d in range(1, 11)]  # ten misses a month back
        rows = old + [score(d, True) for d in range(1, 31)]  # thirty hits: the last thirty are all of them
        self.assertEqual(fs._warn_verdict(rows, ""), "keep", "the old misses fall out of the last thirty")

    def test_rows_at_or_before_an_unmute_do_not_count(self):
        rows = [score(d, False) for d in range(1, 31)]  # the fifteen after the unmute are fewer than thirty
        self.assertIsNone(fs._warn_verdict(rows, "2026-12-15T00:00:00Z"))
        rows = [score(d, False) for d in range(1, 31)] + [score(d, True) for d in range(1, 31)]
        self.assertIsNone(fs._warn_verdict(rows, "2026-12-30T11:00:00Z"))

    def test_a_muted_kind_has_no_daily_cap_but_its_probation_capture(self):
        self.assertEqual(fs._rate_cap([], "date", datetime.date(2026, 12, 13), "mute"), (0, 0))
        self.assertEqual(fs._rate_cap([], "date", datetime.date(2026, 12, 13), "keep"), (fs.WARN_MAX, 0))
        self.assertEqual(fs._rate_cap([], "date", datetime.date(2026, 12, 13), None), (fs.WARN_MAX, 0))


class MutedKinds(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def seed(self, hits, wkind="date", day0=1):
        for i in range(30):
            c.append_line(os.path.join(self.p.dir, fs.PREDICTIONS),
                          json.dumps(dict(score(day0 + i, i < hits, wkind), id=f"S-{wkind}-{day0 + i}")) + "\n")

    def kind(self, name):
        return {k["kind"]: k for k in fs.prediction_kinds(self.p)}[name]

    def test_a_warning_kind_under_seventy_percent_is_muted_and_listed(self):
        self.seed(hits=20)
        k = self.kind("foresight-date")
        self.assertEqual((k["muted"], k["verdict"]), (True, "mute"))
        self.assertIn("foresight-date", [x["kind"] for x in fs.muted_kinds(self.p)])

    def test_a_warning_kind_at_seventy_percent_keeps_its_cap_and_is_not_muted(self):
        self.seed(hits=21)
        k = self.kind("foresight-date")
        self.assertEqual((k["muted"], k["verdict"]), (False, "keep"))

    def test_a_kind_with_no_scores_is_neither_muted_nor_judged(self):
        self.assertEqual((self.kind("foresight-cochange")["muted"], self.kind("foresight-cochange")["verdict"]), (False, None))

    def test_unmuting_a_warning_kind_starts_its_count_again(self):
        self.seed(hits=20)
        self.assertTrue(self.kind("foresight-date")["muted"])
        meta = c.read_meta(self.p)
        meta["predictions_unmuted"] = {"foresight-date": "2026-12-31T00:00:00Z"}
        c.write_meta(self.p, meta)
        k = self.kind("foresight-date")
        self.assertEqual((k["muted"], k["verdict"]), (False, None))


if __name__ == "__main__":
    unittest.main()
