"""T-10548 (c7 of T-10491): a standing order has a kind. An order of a non-code kind (DOCUMENT, ANALYSIS, OPS, MESSAGE)
captures a task seeded from the kind's table on its period; an outward kind's task is always a draft that asks first,
whatever the project's kind policy says; `sampo orders test N` runs one order once into a scratch folder, makes what it
would produce and sends nothing. The workspace and the outbox of T-10544 and T-10545 are not built: the test run writes its
own files under the project's state (see orders.test_run)."""
import json
import os
import unittest

from helpers import ForemanTestCase

from sampo import core as c
from sampo import orders


class KindOrders(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def tasks(self, type_=None):
        return [b for b in c.load_briefs(self.p) if type_ is None or b.type == type_]

    def add(self, *args):
        return self.fm("orders", "add", *args)

    def test_an_order_of_kind_document_fires_on_its_period_into_a_seeded_task(self):
        self.add("--every", "1d", "--kind", "document", "Write the weekly status report for the team")
        (order,) = orders.load(self.p)
        self.assertEqual((order["kind"], order["type"]), ("DOCUMENT", "DOCUMENT"))
        fired = orders.run(self.p, now=1_000_000)
        self.assertEqual([o["n"] for o in fired], [1])
        (task,) = self.tasks("DOCUMENT")
        self.assertEqual(task.meta.get("source"), "order")
        self.assertIn("no placeholder text left", task.section("Acceptance criteria"), "the kind's done-when seeds the brief")
        self.assertFalse(task.meta.get("draft"), "a document order is not an outward one")
        self.assertEqual(orders.run(self.p, now=1_000_000 + 3600), [], "not due again inside its period")
        self.assertEqual(len(orders.run(self.p, now=1_000_000 + 90_000)), 1)

    def test_an_order_message_is_always_a_draft_that_asks_first_whatever_the_policy_says(self):
        meta = os.path.join(self.p.dir, "meta.json")
        with open(meta, encoding="utf-8") as f:
            cur = json.load(f)
        cur["kind_policy"] = {"MESSAGE": "auto"}
        with open(meta, "w", encoding="utf-8") as f:
            json.dump(cur, f)
        self.add("--every", "1w", "--kind", "MESSAGE", "Send the Monday digest to the team")
        orders.run(self.p, now=2_000_000)
        (task,) = self.tasks("MESSAGE")
        self.assertTrue(task.meta.get("draft"))
        self.assertEqual(task.meta.get("policy"), "ask")
        from sampo import kinds
        self.assertEqual(kinds.policy("MESSAGE", {**c.read_meta(self.p), **task.meta}), "ask",
                         "the task's own policy outranks the project's kind_policy table")

    def at(self, when, tz="UTC"):  # an instant from a wall clock, for the --at tests (T-14941)
        import datetime
        import zoneinfo
        return datetime.datetime.fromisoformat(when).replace(tzinfo=zoneinfo.ZoneInfo(tz)).timestamp()

    def test_a_time_of_day_is_due_once_after_it_passed_in_its_zone(self):  # T-14941
        def order(**more):
            orders._save(self.p, [{"n": 1, "text": "Read the mail", "type": "FIX", "added_ts": self.at("2026-07-06 05:00"), **more}])
        order(at="mon-fri 09:00", tz="Europe/Berlin")  # 07:00 UTC in summer; the 6th is a Monday
        self.assertEqual(orders.run(self.p, now=self.at("2026-07-06 06:59")), [])
        self.assertEqual(len(orders.run(self.p, now=self.at("2026-07-06 07:01"))), 1)
        self.assertEqual(orders.run(self.p, now=self.at("2026-07-06 20:00")), [], "once per time")
        self.assertEqual(len(orders.run(self.p, now=self.at("2026-07-10 08:00"))), 1, "missed days give one capture")
        self.assertEqual(orders.run(self.p, now=self.at("2026-07-12 12:00")), [], "not at the weekend")
        order(at="nonsense")
        self.assertEqual(orders.run(self.p, now=self.at("2026-07-13 12:00")), [], "a broken line waits and stops no other order")

    def test_cron_fields_days_and_clock_changes(self):  # T-14941
        def last(line, since, now, tz="UTC"):
            return orders.last_time(line, tz, self.at(since, tz), self.at(now, tz))
        self.assertEqual(last("*/15 8-9 * * *", "2026-07-06 00:00", "2026-07-06 09:20"), self.at("2026-07-06 09:15"))
        self.assertEqual(last("0 9 1 * mon", "2026-07-01 10:00", "2026-07-07 00:00"), self.at("2026-07-06 09:00"), "either day field is enough")
        self.assertEqual(last("0 0 * * 7", "2026-07-01 00:00", "2026-07-06 00:00"), self.at("2026-07-05 00:00"), "7 is Sunday too")
        self.assertIsNone(last("0 9 * * *", "2026-07-06 09:00", "2026-07-07 08:59"))
        # 02:30 does not exist on 29 March in Berlin, and comes twice on 25 October: once each
        zone = "Europe/Berlin"
        self.assertEqual(last("30 2 * * *", "2026-03-28 12:00", "2026-03-29 12:00", zone), self.at("2026-03-29 02:30", zone))
        twice = self.at("2026-10-25 02:30", zone)
        self.assertEqual(last("30 2 * * *", "2026-10-24 12:00", "2026-10-25 12:00", zone), twice)
        self.assertIsNone(orders.last_time("30 2 * * *", zone, twice, twice + 7200))
        for bad in ("9", "25:00", "0 9 * *", "61 * * * *", "0 9 31 2 *", "5-1 * * * *", "*/0 * * * *"):
            with self.subTest(bad), self.assertRaises(ValueError):
                orders.schedule(bad)
        with self.assertRaises(ValueError):
            orders.zone("Mars/Olympus")

    def test_a_code_order_is_what_it_was(self):
        self.add("--every", "1d", "--type", "FIX", "Check the dependencies")
        orders.run(self.p, now=3_000_000)
        (task,) = self.tasks("FIX")
        self.assertIsNone(task.meta.get("draft"))
        self.assertNotIn("kind", orders.load(self.p)[0], "no kind unless one was given")

    def test_an_unknown_kind_is_refused_with_the_names(self):
        p = self.fm("orders", "add", "--every", "1d", "--kind", "POEM", "x", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("DOCUMENT", p.stderr)
        self.assertEqual(orders.load(self.p), [])

    def test_a_test_run_makes_the_draft_and_the_files_and_sends_nothing(self):
        self.add("--every", "1w", "--kind", "MESSAGE", "Send the Monday digest to the team")
        before = [b.id for b in self.tasks()]
        events = len(c.ledger_events(self.p))
        got = orders.test_run(self.p, 1)
        self.assertEqual(got["kind"], "MESSAGE")
        self.assertEqual(got["sent"], [], "nothing is sent")
        self.assertIsNone(got["task"], "no task is captured by a test run")
        self.assertEqual([b.id for b in self.tasks()], before)
        self.assertEqual(len(c.ledger_events(self.p)), events, "and no ledger event says one was")
        files = got["files"]
        self.assertTrue(files and all(os.path.isfile(f) for f in files))
        self.assertTrue(all(f.startswith(os.path.join(self.p.dir, "work")) for f in files), "inside the project's work folder")
        with open(got["draft"], encoding="utf-8") as f:
            draft = json.load(f)
        self.assertEqual((draft["status"], draft["sent"]), ("draft", False))
        self.assertIn("Monday digest", draft["body"])
        self.assertEqual(orders.load(self.p)[0].get("last_ts"), None, "a test run does not use up the order's period")
        again = orders.test_run(self.p, 1)
        self.assertEqual(again["files"], files, "rerunning rewrites the same files")

    def test_a_test_run_of_a_document_order_has_files_but_no_draft_to_send(self):
        self.add("--every", "1w", "--kind", "DOCUMENT", "Write the quarterly overview")
        got = orders.test_run(self.p, 1)
        self.assertIsNone(got["draft"])
        self.assertTrue(got["files"])
        self.assertEqual(got["sent"], [])

    def test_the_verb_runs_a_test_and_names_an_order_that_is_not_there(self):
        self.add("--every", "1w", "--kind", "ANALYSIS", "Summarise the failing tests")
        out = json.loads(self.fm("orders", "test", "1", "--json").stdout)
        self.assertEqual(out["kind"], "ANALYSIS")
        bad = self.fm("orders", "test", "9", check=False)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("sampo orders list", bad.stderr)


if __name__ == "__main__":
    unittest.main()
