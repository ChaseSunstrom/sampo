"""T-13603 (part of T-10242): `sampo runway`'s forecast, a pure function over closes and arrivals: closes per day over
7 days and 24 hours, arrivals per day, a days-to-drain figure when closes beat arrivals, 'does not drain' when they do
not, 'not enough history' under three days of rows, 'drained' on an empty queue."""
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on the path)

from sampo import runway

DAY = 86400.0
NOW = 1_800_000_000.0


def spread(n, days, now=NOW):
    """n timestamps spread evenly over the last `days` days (the oldest at days ago, the newest just before now)."""
    return [now - days * DAY + i * (days * DAY - 60) / max(n - 1, 1) for i in range(n)]


class Forecast(unittest.TestCase):
    def test_closes_beating_arrivals_give_a_days_figure(self):
        f = runway.forecast(spread(70, 7), spread(14, 7), queue_n=40, urgent_n=2, now=NOW)  # 10 closes/day, 2 arrive
        self.assertEqual(f["closes_per_day_7d"], 10.0)
        self.assertEqual(f["arrivals_per_day"], 2.0)
        self.assertEqual(f["days_to_drain"], 5.0)  # 40 / (10 - 2)
        self.assertIn("drains in about 5.0 days", f["verdict"])
        self.assertEqual((f["queue"], f["urgent"]), (40, 2))

    def test_arrivals_meeting_closes_do_not_drain_and_the_net_rate_is_named(self):
        f = runway.forecast(spread(14, 7), spread(21, 7), queue_n=40, urgent_n=0, now=NOW)  # 2 closes, 3 arrivals a day
        self.assertIsNone(f["days_to_drain"])
        self.assertIn("does not drain", f["verdict"])
        self.assertIn("-1.0/day", f["verdict"])
        eq = runway.forecast(spread(14, 7), spread(14, 7), queue_n=5, urgent_n=0, now=NOW)
        self.assertIn("does not drain", eq["verdict"])

    def test_under_three_days_of_history_gives_no_number(self):
        f = runway.forecast(spread(10, 2), spread(2, 2), queue_n=30, urgent_n=0, now=NOW)
        self.assertIsNone(f["days_to_drain"])
        self.assertIn("not enough history", f["verdict"])
        self.assertNotIn("drains in", f["verdict"])

    def test_an_empty_queue_is_drained(self):
        f = runway.forecast(spread(10, 7), spread(3, 7), queue_n=0, urgent_n=0, now=NOW)
        self.assertEqual(f["verdict"], "drained: nothing is queued")
        self.assertEqual(f["days_to_drain"], 0.0)

    def test_the_slower_of_the_two_close_rates_sets_the_figure(self):
        done = [t for t in spread(70, 7) if t < NOW - DAY]  # 10 a day over the week, but none in the last 24 h
        f = runway.forecast(done, [], queue_n=10, urgent_n=0, now=NOW)
        self.assertEqual(f["closes_per_24h"], 0.0)
        self.assertIsNone(f["days_to_drain"])  # the last day closed nothing: no honest figure
        self.assertIn("does not drain", f["verdict"])

    def test_a_task_counts_once_whatever_events_name_it(self):
        rows = [("T-1", NOW - 3 * DAY), ("T-1", NOW - 3 * DAY + 5), ("T-2", NOW - 4 * DAY)]
        self.assertEqual(sorted(runway.first_seen(rows)), [NOW - 4 * DAY, NOW - 3 * DAY])


class VerifiedForecast(unittest.TestCase):
    @staticmethod
    def rows(task, ago=10):
        from sampo import core
        return [dict(ts=core.iso(NOW - ago - offset), task=task, event=event, data=data)
                for offset, event, data in ((2, "gate_passed", {"gates": ["close:audit"]}),
                                             (1, "finish", {"runs": 1, "failed": 0}),
                                             (0, "task_done", {"verified": "strong", "close_status": "done"}))]

    def test_verified_only_no_reopened_duplicate_or_future_credit(self):
        from sampo import core
        ev = [dict(ts=core.iso(NOW - 6 * DAY), event=e, task="T-1") for e in ("capture", "task_new")]
        ev += self.rows("T-1") + self.rows("T-2") + self.rows("T-3")[-1:] + self.rows("T-4", -1)
        ev += self.rows("T-1")[-1:]
        ev += [dict(ts=core.iso(NOW), task="T-2", event="lane_reopened_by_revert")]
        results = runway.window(ev, NOW, lambda _: "done")
        self.assertEqual([len(x) for x in results], [1, 1])
        self.assertEqual(results[0], [NOW - 10])

    def test_forecast_waits_for_linked_checks_even_when_the_gate_has_no_task(self):
        from sampo import core
        ev = self.rows("T-1")
        ev.insert(2, dict(ev[1], event="close_affected", data={"deferred": "next full gate", "linked": ["test_a"]}))
        ok = {"cmd": "python3 plugin/tests/run.py", "exit": 0}
        gate = dict(ts=core.iso(NOW), event="check_run", data={"results": [ok]})
        excluded = {}
        self.assertEqual(runway.window(ev, NOW, lambda _: "done", excluded=excluded)[0], [])
        self.assertEqual(excluded, {"linked_checks_pending": 1})
        self.assertEqual(runway.window(ev + [dict(gate, ts=core.iso(NOW + 1))], NOW, lambda _: "done")[0], [])
        self.assertEqual(runway.window(ev + [gate], NOW, lambda _: "done")[0], [NOW - 10])
        self.assertFalse(runway.window(ev + [gate], NOW, lambda _: "verifying")[0])
        self.assertIn("close_affected", runway.COVERAGE_EVENTS)
        self.assertIn("check_run", runway.COVERAGE_EVENTS)

    def test_a_taskless_linked_suite_covers_only_the_exact_deferral_that_it_proved(self):
        from sampo import core, ledger
        rows = self.rows("T-1")
        deferred = dict(rows[1], event="close_affected", prev="a" * 16,
                        data={"deferred": ledger.DEFERRED_TO_FULL, "linked": ["test_a"]})
        rows.insert(2, deferred)
        probe = dict(origin="verify", ok=True, whole=True, run_id="b" * 16, ran=5, classes=2,
                     cached=0, joined=0, n_not_run=0, n_failed=0, n_admission_stop=0)
        data = dict(sha="c" * 40, tree="d" * 40, deferrals=["T-1/" + deferred["prev"]], probe=probe,
                    results=[{"cmd": "python3 plugin/tests/run.py", "exit": 0}])
        receipt = dict(ts=core.iso(NOW), event=ledger.LINKED_PASS, task=None, data=data)
        for extra in ([dict(receipt, data=dict(data, probe=dict(probe, joined=1)))],
                      [dict(receipt, ts=core.iso(NOW + 1))],
                      [dict(deferred, prev="f" * 16, ts=core.iso(NOW - 1)), receipt]):
            excluded = {}
            self.assertFalse(runway.window(rows + extra, NOW, lambda _: "done", excluded=excluded)[0])
            self.assertEqual(excluded, {"linked_checks_pending": 1})
        self.assertEqual(runway.window(rows + [receipt, receipt], NOW, lambda _: "done")[0], [NOW - 10])

    def test_no_credit_after_false_success_or_invalidated_evidence(self):
        for bad in (False, None, "0", 1):
            ev = self.rows("T-3")
            ev[1]["data"]["failed"] = bad
            self.assertEqual(runway.window(ev, NOW, lambda _: "done")[0], [])
        for event in ("gate_refused", "task_verifying", "run_lane", "task_reopen", "touched"):
            ev = self.rows("T-3")
            ev.insert(2, dict(ev[0], event=event, data={}))
            self.assertEqual(runway.window(ev, NOW, lambda _: "done")[0], [])

    def test_a_repeated_close_cannot_move_an_old_delivery_into_today(self):
        rows = self.rows("T-1", 2 * DAY) + self.rows("T-1")[-1:]
        self.assertEqual(runway.window(rows, NOW, lambda _: "done")[0], [NOW - 2 * DAY])
        self.assertEqual(runway.window(rows, NOW, lambda _: "verifying")[0], [])

    def test_every_unverified_done_id_gets_one_reason_and_a_fresh_success_clears_it(self):
        events = []
        for tid in ("edit", "fresh", "refused", "active", "reset", "note", "unknown"):
            events += self.rows(tid)
        stamp = events[-1]["ts"]
        for tid, kind in (("edit", "touched"), ("edit", "gate_refused"), ("refused", "gate_refused"),
                          ("fresh", "focus"), ("reset", "task_reopen")):
            events.append(dict(ts=stamp, task=tid, event=kind))
        events.append(dict(ts=stamp, task="note", event="touched", data=dict(tool="close", file="/app/CHANGELOG.md")))
        events += self.rows("fresh", 5) + self.rows("weak")[-1:]
        events[-1]["data"]["verified"] = "ok"
        events += self.rows("missing")[-1:] * 2 + self.rows("unchecked")[::2]
        outcomes = {}
        verified, _ = runway.window(events, NOW, lambda tid: {"active": "active", "unknown": None}.get(tid, "done"),
                                    "/app", excluded=outcomes)
        self.assertEqual(len(verified), 2)
        self.assertEqual(outcomes, {"edited_after_close": 1, "gate_refused_after_close": 1, "weak_close": 1,
                                    "missing_close_gate": 1, "missing_checks": 1})


if __name__ == "__main__":
    unittest.main()
