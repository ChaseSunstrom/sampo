"""T-10504 (T-4131 part 4): the steer meter by session age and by compaction count, from the rows the book already
holds (no model call beyond the tick's own), and the scorecard measure steer_age that fails when the rate rises with age.
A new row carries age_s (seconds from the transcript's first timestamp) and compactions (summaries seen before it)."""
import datetime
import json
import os
import time
import unittest.mock

import test_steermeter as tsm

from sampo import scorecard
from sampo import steermeter as sm

H = 3600


class Stamped(tsm.Meter):
    """A session on disk, read by a tick with a double model: the rows carry the age and the compaction count."""

    SUMMARY = "This session is being continued from a previous conversation that ran out of context. Summary: ..."

    def test_a_new_row_carries_its_age_in_the_session_and_the_compactions_before_it(self):
        t0 = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)  # one clock for every entry: exact ages
        ts = lambda h: (t0 - datetime.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
        self.session([
            self.user("first words", timestamp=ts(14)),
            self.said("ok"),
            self.user("second words", timestamp=ts(10)),
            dict(self.user(self.SUMMARY, timestamp=ts(9)), isCompactSummary=True),   # a flagged summary
            self.user("third words", timestamp=ts(8)),
            self.user(self.SUMMARY, timestamp=ts(7)),                                 # an unflagged one: the text says it
            self.user("fourth words", timestamp=ts(1)),
            dict(self.user("a sub-agent's summary", timestamp=ts(0.5)), isSidechain=True),
        ])
        self.model(tsm.reply())
        got = sm.tick(self.p)
        self.assertEqual((got["read"], got["unread"]), (4, 0))
        by = {r["text"]: r for r in self.rows()}
        self.assertEqual([(by[t]["age_s"], by[t]["compactions"]) for t in
                          ("first words", "second words", "third words", "fourth words")],
                         [(0, 0), (4 * H, 0), (6 * H, 1), (13 * H, 2)])

    def test_list_summary_counts_once_and_never_becomes_a_request(self):
        block = {"type": "text", "text": self.SUMMARY}
        rows = sm._scan("sid", [
            self.user([block, block], isSidechain=True),
            self.said(self.SUMMARY),
            self.user([{"type": "tool_result", "content": self.SUMMARY}]),
            self.user("before"),
            self.user([block, block]),
            self.user([block], isCompactSummary=True),
            self.user("after"),
        ], set(), "")
        self.assertEqual([(r["text"], r["compactions"]) for r in rows], [("before", 0), ("after", 2)])
        self.assertEqual(rows[-1]["earlier"], ["before"])

    def test_a_junk_first_timestamp_or_a_missing_one_never_gives_a_negative_or_absent_age(self):
        self.session([dict(self.said("hi"), timestamp="not a time"), self.user("one", timestamp=tsm.stamp(hours=2)),
                      dict(self.said("hm"), timestamp="2999-01-01T00:00:00Z"), self.user("two", timestamp=tsm.stamp(hours=1))])
        self.model(tsm.reply())
        sm.tick(self.p)
        got = {r["text"]: r["age_s"] for r in self.rows()}
        self.assertEqual(set(got), {"one", "two"})
        self.assertTrue(all(isinstance(a, int) and a >= 0 for a in got.values()), got)

    def test_the_stamp_is_the_only_new_cost_one_model_call_per_message(self):
        self.session([self.user("one"), self.user("two")])
        self.model(tsm.reply())
        sm.tick(self.p)
        self.assertEqual(len(self.prompts), 2)
        self.assertTrue(all(isinstance(r["age_s"], int) and isinstance(r["compactions"], int) for r in self.rows()))


class Base(tsm.Meter):
    def book(self, rows):
        """rows: (age_h, compactions or None, avoidable); every one is its own session's later message unless `s` says."""
        with open(os.path.join(self.p.dir, sm.STEERS), "w") as f:
            for i, (age_h, comp, avoidable) in enumerate(rows):
                r = {"session": f"s{i}", "uuid": f"u{i}", "at": tsm.stamp(hours=1), "kind": "steer", "avoidable": avoidable,
                     "root": "R1" if avoidable else "none", "missed_thought": "", "model": "fake", "text": f"m{i}"}
                if age_h is not None:
                    r["age_s"] = int(age_h * H)
                if comp is not None:
                    r["compactions"] = comp
                f.write(json.dumps(r) + "\n")

    @staticmethod
    def many(age_h, comp, n, avoidable):
        return [(age_h, comp, i < avoidable) for i in range(n)]


class Book(Base):
    def test_by_age_gives_the_rate_per_100_of_each_band(self):
        self.book(self.many(0.5, 0, 10, 1) + self.many(2, 0, 10, 2) + self.many(6, 1, 10, 3) + self.many(20, 2, 10, 5))
        got = {b["band"]: b for b in sm.by_age(sm.rows(self.p))}
        self.assertEqual(list(got), ["<1h", "1-4h", "4-12h", "12h+"])
        self.assertEqual([(got[k]["read"], got[k]["avoidable"], got[k]["per100"]) for k in got],
                         [(10, 1, 10.0), (10, 2, 20.0), (10, 3, 30.0), (10, 5, 50.0)])

    def test_the_band_edges_belong_to_the_older_band(self):
        self.book(self.many(1, 0, 1, 0) + self.many(4, 0, 1, 0) + self.many(12, 0, 1, 0) + self.many(59 / 60, 0, 1, 0))
        got = {b["band"]: b["read"] for b in sm.by_age(sm.rows(self.p))}
        self.assertEqual(got, {"<1h": 1, "1-4h": 1, "4-12h": 1, "12h+": 1})

    def test_by_compactions_gives_each_count_and_three_or_more_share_a_band(self):
        self.book(self.many(1, 0, 10, 1) + self.many(1, 1, 10, 2) + self.many(1, 2, 10, 4) + self.many(1, 3, 5, 1)
                  + self.many(1, 9, 5, 4))
        got = {b["band"]: b for b in sm.by_compactions(sm.rows(self.p))}
        self.assertEqual(list(got), ["0", "1", "2", "3+"])
        self.assertEqual([(got[k]["read"], got[k]["per100"]) for k in got], [(10, 10.0), (10, 20.0), (10, 40.0), (10, 50.0)])

    def test_unread_rows_and_rows_outside_the_window_are_in_no_band(self):
        self.book(self.many(1, 0, 6, 1))
        with open(os.path.join(self.p.dir, sm.STEERS), "a") as f:
            f.write(json.dumps({"session": "x", "uuid": "x1", "at": tsm.stamp(hours=1), "unread": True, "age_s": 10,
                                "compactions": 0, "text": "u"}) + "\n")
            f.write(json.dumps({"session": "y", "uuid": "y1", "at": tsm.stamp(days=40), "avoidable": True, "age_s": 10,
                                "compactions": 0, "text": "old"}) + "\n")
        rs = sm.rows(self.p)
        self.assertEqual(sum(b["read"] for b in sm.by_age(rs, since=tsm.stamp(days=30))), 6)
        self.assertEqual(sum(b["read"] for b in sm.by_age(rs)), 7)

    def test_a_row_booked_before_the_stamp_falls_back_to_its_time_after_the_session_first_row(self):
        # one old session: rows 0h, 2h and 13h after the first booked row; no stamp, so no compaction count
        rows = [{"session": "old", "uuid": f"o{i}", "kind": "steer", "avoidable": i == 2, "root": "R1" if i == 2 else "none",
                 "at": tsm.stamp(hours=20 - h), "text": f"o{i}", "model": "fake"} for i, h in enumerate((0, 2, 13))]
        with open(os.path.join(self.p.dir, sm.STEERS), "w") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows))
        rs = sm.rows(self.p)
        got = {b["band"]: b["read"] for b in sm.by_age(rs)}
        self.assertEqual(got, {"<1h": 1, "1-4h": 1, "4-12h": 0, "12h+": 1})
        self.assertEqual(sum(b["read"] for b in sm.by_compactions(rs)), 0, "no stamp, no count: left out of that table")

    def test_a_stamp_beats_the_fallback_and_a_junk_stamp_is_ignored(self):
        rows = [{"session": "s", "uuid": "a", "at": tsm.stamp(hours=3), "avoidable": False, "age_s": 20 * H, "compactions": 0},
                {"session": "s", "uuid": "b", "at": tsm.stamp(hours=2), "avoidable": False, "age_s": "soon", "compactions": True},
                {"session": "s", "uuid": "c", "at": tsm.stamp(hours=1), "avoidable": False, "age_s": -5, "compactions": -1}]
        got = {b["band"]: b["read"] for b in sm.by_age(rows)}
        self.assertEqual(got["12h+"], 1)
        self.assertEqual(got["<1h"] + got["1-4h"], 2, "the junk ones fall back to their place after the session's first row")
        self.assertEqual(sum(b["read"] for b in sm.by_compactions(rows)), 1, "a bool or a negative is no count")

    # ---- the trend

    def test_age_trend_is_up_when_the_oldest_band_is_flat_pts_over_the_youngest_with_enough_read_in_both(self):
        self.book(self.many(0.5, 0, 20, 2) + self.many(2, 0, 20, 4) + self.many(20, 0, 20, 3))  # 10, 20, 15 per 100
        t = sm.age_trend(sm.by_age(sm.rows(self.p)))
        self.assertEqual((t["youngest"], t["oldest"], t["diff"], t["trend"]), ("<1h", "12h+", 5.0, "up"))  # exactly FLAT_PTS

    def test_age_trend_just_under_flat_pts_is_flat_and_a_fall_is_down(self):
        self.book(self.many(0.5, 0, 100, 10) + self.many(20, 0, 100, 14))
        self.assertEqual(sm.age_trend(sm.by_age(sm.rows(self.p)))["trend"], "flat")
        self.book(self.many(0.5, 0, 20, 10) + self.many(20, 0, 20, 2))
        t = sm.age_trend(sm.by_age(sm.rows(self.p)))
        self.assertEqual((t["diff"], t["trend"]), (-40.0, "down"))

    def test_age_trend_needs_min_trend_read_in_two_bands_and_ignores_a_thin_band(self):
        self.book(self.many(0.5, 0, sm.MIN_TREND, 0) + self.many(20, 0, sm.MIN_TREND - 1, sm.MIN_TREND - 1))
        self.assertIsNone(sm.age_trend(sm.by_age(sm.rows(self.p))), "the old band is one short")
        self.book(self.many(0.5, 0, sm.MIN_TREND, 0) + self.many(2, 0, sm.MIN_TREND - 1, 4) + self.many(20, 0, sm.MIN_TREND, 5))
        t = sm.age_trend(sm.by_age(sm.rows(self.p)))
        self.assertEqual((t["youngest"], t["oldest"], t["diff"]), ("<1h", "12h+", 100.0), "the thin middle band is skipped")
        self.book([])
        self.assertIsNone(sm.age_trend(sm.by_age(sm.rows(self.p))))

    # ---- the verb

    def test_the_report_and_the_verb_carry_both_tables_and_the_trend(self):
        self.book(self.many(0.5, 0, 10, 1) + self.many(20, 3, 10, 6))
        r = sm.report(self.p)
        self.assertEqual([b["band"] for b in r["by_age"]], ["<1h", "1-4h", "4-12h", "12h+"])
        self.assertEqual([b["band"] for b in r["by_compactions"]], ["0", "1", "2", "3+"])
        self.assertEqual((r["age_trend"]["trend"], r["age_trend"]["diff"]), ("up", 50.0))
        j = json.loads(self.fm("steers", "--json").stdout)
        self.assertEqual(j["by_age"][3]["per100"], 60.0)
        self.assertEqual(j["by_compactions"][3]["per100"], 60.0)
        text = self.fm("steers").stdout
        self.assertIn("by session age", text)
        self.assertIn("by compactions", text)
        self.assertIn("12h+", text)
        self.assertIn("up", text)

    def test_the_verb_says_nothing_of_age_when_nothing_was_read(self):
        text = self.fm("steers").stdout
        self.assertNotIn("by session age", text)


class Card(Base):
    def setUp(self):
        super().setUp()
        self.now = time.time()

    def measure(self):
        return {r["name"]: r for r in scorecard.compute(self.p, self.now)}["steer_age"]

    def test_steer_age_fails_when_the_oldest_band_is_flat_pts_over_the_youngest(self):
        self.book(self.many(0.5, 0, 20, 2) + self.many(20, 0, 20, 3))  # 10 vs 15: exactly FLAT_PTS
        r = self.measure()
        self.assertEqual((r["value"], r["bar"], r["op"], r["unit"], r["ok"]), (5.0, sm.FLAT_PTS, "<", "pts", False))
        self.assertIn("12h+", r["detail"])
        self.assertIn("<1h", r["detail"])
        out = scorecard.line(r)
        self.assertTrue(out.startswith("✗ "), out)
        self.assertIn("bar < 5 pts", out)
        self.assertTrue(out.endswith("→ `sampo steers`"), out)

    def test_steer_age_passes_when_the_rate_is_flat_or_falls_with_age(self):
        self.book(self.many(0.5, 0, 100, 10) + self.many(20, 0, 100, 14))
        self.assertEqual((self.measure()["value"], self.measure()["ok"]), (4.0, True))
        self.book(self.many(0.5, 0, 20, 10) + self.many(20, 0, 20, 2))
        r = self.measure()
        self.assertEqual((r["value"], r["ok"]), (-40.0, True))
        self.assertNotIn("→", scorecard.line(r))

    def test_steer_age_is_n_a_until_two_bands_have_min_trend_read(self):
        self.assertIsNone(self.measure()["ok"], "nothing booked")
        self.book(self.many(0.5, 0, 30, 9))
        r = self.measure()
        self.assertEqual((r["value"], r["ok"]), (None, None))
        self.assertIn("read", r["detail"])

    def test_steer_age_reads_only_the_window_and_never_a_model(self):
        self.book(self.many(0.5, 0, 20, 2) + self.many(20, 0, 20, 12))
        with unittest.mock.patch("sampo.models.complete", side_effect=AssertionError("a model call")):
            self.assertIs(self.measure()["ok"], False)
        # the same rows read 40 days on are outside the window
        self.now += 40 * 86400
        self.assertIsNone(self.measure()["ok"])

    def test_steer_age_is_the_measure_after_steers_and_has_a_label(self):
        names = [r["name"] for r in scorecard.compute(self.p, self.now)]
        self.assertEqual(names[names.index("steers") + 1], "steer_age")
        self.assertIn("steer_age", scorecard.LABELS)
