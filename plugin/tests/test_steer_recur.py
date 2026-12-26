"""T-4191: three avoidable steers of one root, or one concern, in 7 days file one meta-task: why did the mechanism that
should have caught it not act. The mechanism comes from plugin/data/steer-mechanisms.json, its last firings from the
ledger; one task per group per week; no model is called. Rows are written as the meter books them (steers.jsonl)."""
import datetime
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import concerns as cn
from sampo import core as c
from sampo import eco
from sampo import steerrecur as sr


def stamp(days=0.0, hours=0.0):
    t = c.clock() - datetime.timedelta(days=days, hours=hours)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class Recur(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.n = 0

    def book(self, root="R7", days=1.0, avoidable=True, concern=None, repeat_of=None, session="s1", kind="steer"):
        """One row as steermeter books it; each has its own words (the twin rule) and, unless named, its own concern."""
        self.n += 1
        r = {"session": session, "uuid": f"u{self.n}", "at": stamp(days=days, hours=self.n * 0.01), "model": "fake",
             "text": f"message number {self.n} about something", "kind": kind, "avoidable": avoidable,
             "root": root if avoidable else "none", "missed_thought": f"check the live page {self.n}", "why": "it said done",
             "concern": concern or f"concern {self.n}", "surface": "the page"}
        if repeat_of:
            r["repeat_of"] = repeat_of
        c.append_line(os.path.join(self.p.dir, "steers.jsonl"), json.dumps(r))
        return r

    def fire(self, kind, n=1, **data):
        for i in range(n):
            c.log_event(self.p, kind, task=f"T-{9000 + i}", data=dict(data, i=i))

    def tasks(self):
        return [b for b in c.load_briefs(self.p) if "steer-recur" in b.section("Raw request")]


class Root(Recur):
    def test_a_competing_tick_cannot_consume_a_waiting_group_or_rewrite_its_deadline(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        self.assertIsNotNone(cn.sweep_task(self.p, {"id": "K-A0A0A0", "text": "one report", "said": 1}))
        self.assertEqual(sr.tick(self.p), [])
        path = os.path.join(self.p.dir, "steerrecur.waiting")
        with open(path, encoding="utf-8") as f:
            waiting = json.load(f)
        self.assertIn("R7", waiting["groups"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            with c.lock_hold(os.path.join(self.p.dir, "steerrecur.lock")):
                self.assertEqual(sr.tick(self.p), [])
                with open(path, encoding="utf-8") as f:
                    self.assertEqual(json.load(f), waiting)
                self.assertEqual(self.tasks(), [])
            self.assertEqual([x["group"] for x in sr.tick(self.p) if x["new"]], ["R7"])

    def test_only_the_waiting_concern_recovers_its_old_window(self):
        for name in ("old exporter", "other report"):
            first = self.book("R1", days=6.6, concern=name)
            kid = cn.concern_id(first["session"], first["uuid"])
            self.book("R2", days=6.3, concern=name, repeat_of=kid)
            self.book("R3", days=6.1, concern=name, repeat_of=kid)
        groups = [x for x in sr.groups(self.p) if x["kind"] == "concern"]
        self.assertEqual(len(groups), 2)
        owed = groups[0]["group"]
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            later = sr.groups(self.p, waiting={owed: stamp(hours=25)})
        self.assertEqual([(x["kind"], x["group"], len(x["rows"])) for x in later],
                         [("concern", owed, 3)])

    def test_an_expired_root_cannot_borrow_the_window_of_a_waiting_root(self):
        for root in ("R7", "R4"):
            for d in (6.6, 6.3, 6.1):
                self.book(root, days=d)
        when = stamp()
        self.assertCountEqual([g["group"] for g in sr.groups(self.p)], ["R4", "R7"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            self.assertEqual(sr.groups(self.p), [])
            eligible = sr.groups(self.p, waiting={"R7": when})
        self.assertEqual([(g["group"], len(g["rows"])) for g in eligible], [("R7", 3)])

    def test_three_avoidable_steers_of_one_root_in_a_week_file_one_task_naming_the_mechanism_and_its_last_firings(self):
        for i in range(5):  # five firings: only the last three are shown
            c.log_event(self.p, "unproven_claim", task=f"T-90{i}", data={"kind": f"claim{i}"})
        for d in (1, 2, 3):
            self.book("R7", days=d)
        got = sr.tick(self.p)
        self.assertEqual([(x["group"], x["new"]) for x in got], [("R7", True)])
        (b,) = self.tasks()
        self.assertEqual(b.type, "FIX")
        self.assertIn("unproven-claim check", b.title)
        self.assertIn("runs is not done", b.title)
        raw = b.section("Raw request")
        for i in (2, 3, 4):
            self.assertIn(f"T-90{i}", raw)
        for i in (0, 1):
            self.assertNotIn(f"T-90{i}", raw)
        self.assertIn("never a new one", raw)
        self.assertIn("check the live page", raw)  # the missed thoughts of the three steers

    def test_two_steers_file_none_and_rows_older_than_a_week_do_not_count(self):
        self.book("R7", days=1)
        self.book("R7", days=2)
        self.assertEqual(sr.tick(self.p), [])
        self.book("R7", days=8)
        self.book("R7", days=9)
        self.assertEqual(sr.tick(self.p), [])
        self.assertEqual(self.tasks(), [])

    def test_steers_that_were_not_avoidable_or_fit_no_root_do_not_count(self):
        self.book("R7", days=1)
        self.book("R7", days=1, avoidable=False)
        self.book("new", days=1)
        self.book("new", days=1)
        self.book("new", days=1)
        self.assertEqual(sr.tick(self.p), [])

    def test_a_second_run_files_nothing_and_an_open_one_stands_in_for_the_next_week(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        self.assertEqual(len(sr.tick(self.p)), 1)
        again = sr.tick(self.p)
        self.assertEqual([x["new"] for x in again], [False])
        self.assertEqual(len(self.tasks()), 1)

    def test_the_next_week_while_the_task_is_open_files_no_second_one_and_once_closed_it_files_again(self):
        wed, mon = "2026-11-18T12:00:00Z", "2026-11-23T12:00:00Z"  # ISO weeks 47 and 48
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": wed}):
            for d in (1, 2, 3):
                self.book("R7", days=d)
            self.assertEqual([x["new"] for x in sr.tick(self.p)], [True])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": mon}):
            for d in (1, 2, 3):
                self.book("R7", days=d)
            self.assertEqual([x["new"] for x in sr.tick(self.p)], [False])
            self.assertEqual(len(self.tasks()), 1)
            (b,) = self.tasks()
            self.fm("task", "drop", b.id, "test", "--force")
            self.assertEqual([x["new"] for x in sr.tick(self.p)], [True])
        self.assertEqual(len(self.tasks()), 2)

    def test_two_roots_each_with_three_file_two_tasks(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
            self.book("R4", days=d)
        self.assertEqual([x["group"] for x in sr.tick(self.p)], ["R4"])
        self.assertEqual([x["new"] for x in sr.tick(self.p)], [False])
        self.assertEqual(len(self.tasks()), 1)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            self.assertCountEqual([(x["group"], x["new"]) for x in sr.tick(self.p)], [("R4", False), ("R7", True)])
        self.assertEqual(len(self.tasks()), 2)

    def test_three_groups_read_the_briefs_and_the_archive_once_each(self):  # T-12207
        for d in (1, 2, 3):
            for root in ("R7", "R4", "R2"):
                self.book(root, days=d)
        with mock.patch.object(eco, "capture_once", return_value=(None, False)) as asked, \
                mock.patch.object(sr.c, "load_briefs", wraps=sr.c.load_briefs) as read:
            sr.tick(self.p)
        self.assertEqual(asked.call_count, 3)
        self.assertEqual(sorted(bool(x.kwargs.get("include_archive")) for x in read.call_args_list), [False, True])

    def test_deferred_group_crosses_the_seven_day_cutoff_without_repeated_scans(self):
        for d in (6.9, 6.6, 6.3):
            self.book("R7", days=d)
        blocker = {"id": "K-ABCDEF", "text": "another report", "said": 1}
        self.assertIsNotNone(cn.sweep_task(self.p, blocker))
        self.assertEqual(sr.tick(self.p), [])
        with mock.patch.object(sr, "_filed_at", side_effect=AssertionError("rescanned archive")), \
                mock.patch.object(eco, "capture_once", side_effect=AssertionError("retried on a full day")):
            self.assertEqual(sr.tick(self.p), [])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            self.assertEqual(sr.groups(self.p), [], "ordinarily all three would have aged out")
            self.assertEqual([(x["group"], x["new"]) for x in sr.tick(self.p)], [("R7", True)])
            self.assertFalse(any(x["new"] for x in sr.tick(self.p)))
        self.assertEqual(len(self.tasks()), 1)

    def test_an_older_deferred_group_precedes_new_ones_in_root_sort_order(self):
        for d in (2, 1, 0):
            self.book("R7", days=d)
        cn.sweep_task(self.p, {"id": "K-ABCDEF", "text": "another report", "said": 1})
        self.assertEqual(sr.tick(self.p), [])
        for d in (2, 1, 0):
            self.book("R4", days=d)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            self.assertEqual([x["group"] for x in sr.tick(self.p) if x["new"]], ["R7"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-50)}):
            self.assertEqual([x["group"] for x in sr.tick(self.p) if x["new"]], ["R4"])

    def test_a_deferred_group_must_still_have_evidence(self):
        for d in (6.9, 6.6, 6.3):
            self.book("R7", days=d)
        blocker = {"id": "K-ABCDEF", "text": "another report", "said": 1}
        self.assertIsNotNone(cn.sweep_task(self.p, blocker))
        self.assertEqual(sr.tick(self.p), [])
        with open(os.path.join(self.p.dir, "steers.jsonl"), "w") as f:
            f.write("{}\n")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            self.assertEqual(sr.tick(self.p), [])
            self.assertEqual(self.tasks(), [])

    def test_T6866_r6_says_no_firing_when_only_the_old_stop_gate_and_ask_rows_exist(self):
        """T-6866: R6 is the concern hold; the evidence and ask-queue rows of the old mapping are not its firings."""
        c.log_event(self.p, "stop_gate", task="T-9001", data={"step": 2})
        c.log_event(self.p, "ask_queued", task="T-9002", data={})
        for d in (1, 2, 3):
            self.book("R6", days=d)
        sr.tick(self.p)
        (b,) = self.tasks()
        raw = b.section("Raw request")
        self.assertIn("no firing in the last", raw)
        self.assertNotIn("T-9001", raw)
        self.assertNotIn("T-9002", raw)
        self.assertIn("concern hold", b.title)

    def test_T6866_r6_lists_the_concern_hold_firings(self):
        c.log_event(self.p, "stop_gate", task="T-9001", data={"step": 2})
        c.log_event(self.p, "concern_hold", task="T-9003", data={"concerns": ["c1"]})
        for d in (1, 2, 3):
            self.book("R6", days=d)
        sr.tick(self.p)
        (b,) = self.tasks()
        raw = b.section("Raw request")
        self.assertIn("T-9003", raw)
        self.assertNotIn("T-9001", raw)

    def test_a_mechanism_that_never_fired_says_so(self):
        for d in (1, 2, 3):
            self.book("R5", days=d)
        sr.tick(self.p)
        (b,) = self.tasks()
        self.assertIn("no firing in the last", b.section("Raw request"))

    def test_a_root_the_table_does_not_know_is_left_alone(self):
        for d in (1, 2, 3):
            self.book("R99", days=d)
        self.assertEqual(sr.tick(self.p), [])

    def test_current_week_capture_hash_matches_even_if_the_request_was_edited(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        key = f"{sr.KEY} R7 {sr.week(c.clock())}"
        b, _ = eco.capture_once(self.p, "edited recurrence", "FIX", "steer-recur", key=key)
        self.assertEqual([(x["task"], x["new"]) for x in sr.tick(self.p)], [(b.id, False)])

    def test_edited_open_capture_still_owns_its_group_in_a_later_week(self):
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-18T12:00:00Z"}):
            for d in (1, 2, 3):
                self.book("R7", days=d)
            first, = sr.tick(self.p)
            b = self.tasks()[0]
            b.set_section("Raw request", "edited recurrence\n")
            c.save_brief(self.p, b)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-23T12:00:00Z"}):
            for d in (1, 2, 3):
                self.book("R7", days=d)
            self.assertEqual(sr.tick(self.p), [dict(first, new=False)])
            self.assertEqual(len(c.load_briefs(self.p)), 1)

    def test_edited_archived_capture_still_consumes_its_original_steers(self):
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-22T12:00:00Z"}):
            for d in (1, 2, 3):
                self.book("R7", days=d)
            sr.tick(self.p)
            b = self.tasks()[0]
            b.set_section("Raw request", "edited recurrence\n")
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
            folder = os.path.join(self.p.dir, "archive", "prior")
            os.makedirs(folder)
            os.rename(b.path, os.path.join(folder, os.path.basename(b.path)))
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-23T12:00:00Z"}):
            self.assertEqual(sr.tick(self.p), [], "three old rows already belonged to the archived fix")
            for d in (0.1, 0.2, 0.3):
                self.book("R7", days=d)
            self.assertEqual([r["new"] for r in sr.tick(self.p)], [True], "three new rows can still file")

    def test_other_key_cannot_claim_a_group_by_quoting_its_line(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        current = f"{sr.KEY} R7 {sr.week(c.clock())}"
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(days=1)}):
            eco.capture_once(self.p, "another report\n" + current, "FIX", "steer-recur", key="unrelated")
        self.assertEqual([r["new"] for r in sr.tick(self.p)], [True])

    def test_unkeyed_discovered_recurrences_still_own_their_group(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        legacy, _ = eco.capture_once(self.p, "old report\nCONTEXT: steer-recur R7 2026-W16: prior",
                                     "FIX", "discovered")
        self.assertEqual([(x["task"], x["new"]) for x in sr.tick(self.p)], [(legacy.id, False)])

    def test_a_user_quoting_a_report_does_not_own_the_daily_filing(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        current = f"{sr.KEY} R7 {sr.week(c.clock())}"
        eco.capture_once(self.p, "an example\n" + current, "FIX", "user")
        self.assertEqual([r["new"] for r in sr.tick(self.p)], [True])

    def test_a_muted_join_quoting_a_key_midline_is_not_a_recurrence(self):
        for d in (1, 2, 3):
            self.book("R7", days=d)
        key = f"{sr.KEY} R7 {sr.week(c.clock())}"
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(days=2)}):
            eco.capture_once(self.p, f"mentioned {key} once", "FIX", "steer-recur")
        with open(os.path.join(self.p.dir, "trigger-routes.json"), "w") as f:
            json.dump({"steer-recur": "muted"}, f)
        self.assertEqual(sr.tick(self.p), [])

    def test_the_words_of_a_firing_are_redacted(self):
        token = "ghp_" + "a1B2c3D4" * 4
        c.log_event(self.p, "unproven_claim", task="T-901", data={"kind": f"used {token}"})
        for d in (1, 2, 3):
            self.book("R7", days=d)
        sr.tick(self.p)
        (b,) = self.tasks()
        self.assertNotIn(token, b.section("Raw request"))

    def test_steers_already_filed_for_are_not_filed_again_in_the_next_week(self):
        wed, mon = "2026-11-18T12:00:00Z", "2026-11-23T12:00:00Z"  # ISO weeks 47 and 48
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": wed}):
            for d in (1, 2, 3):
                self.book("R7", days=d)
            self.assertEqual([x["new"] for x in sr.tick(self.p)], [True])
            (b,) = self.tasks()
            self.fm("task", "drop", b.id, "test", "--force")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": mon}):
            self.assertEqual(sr.tick(self.p), [])  # the same three steers are still in the 7 days
            self.assertEqual(len(self.tasks()), 1)

    def test_a_muted_discovered_trigger_does_not_stop_it_and_a_muted_own_trigger_files_no_false_task(self):
        routes = os.path.join(self.p.dir, "trigger-routes.json")
        with open(routes, "w") as f:
            json.dump({"discovered": "muted"}, f)
        eco.capture_once(self.p, "an unrelated finding", "FIX", "discovered", key="other-key")
        for d in (1, 2, 3):
            self.book("R7", days=d)
        self.assertEqual([(x["group"], x["new"]) for x in sr.tick(self.p)], [("R7", True)])  # its own trigger
        (b,) = self.tasks()
        self.assertEqual(b.meta.get("trigger"), "steer-recur")
        with open(routes, "w") as f:
            json.dump({"steer-recur": "muted"}, f)
        self.fm("task", "drop", b.id, "test", "--force")
        for d in (1, 2, 3):
            self.book("R2", days=d)
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            got = sr.tick(self.p)  # R2's filing is joined onto R7's task by the mute: no task is named for R2
        self.assertEqual([x for x in got if x["group"] == "R2"], [])
        self.assertEqual(len(self.tasks()), 1)


class Concern(Recur):
    def test_deferred_concerns_are_retried_without_a_new_message_or_a_second_meta_task(self):
        import fcntl
        from sampo import cli, steermeter
        kids = []
        for i in range(5):
            label = f"page {i} must work"
            first = self.book("R7", days=6, concern=label)
            kid = cn.concern_id(first["session"], first["uuid"])
            kids.append(kid)
            for days in range(5, 0, -1):
                self.book("R7", days=days, concern=label, repeat_of=kid)
        # Exercise the real handoff between passes with an idle meter and no model.
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cli, "out") as out, \
                mock.patch.object(steermeter, "tick", side_effect=lambda p: dict(read=0, unread=0, left=0, model=None)), \
                mock.patch("sampo.escapegap.safe_tick", return_value=[]):
            def run_tick():
                steermeter.cmd_steers(mock.Mock(tick=True))
                return out.call_args.args[1]

            with open(os.path.join(self.p.dir, "concerns.lock"), "a") as f:
                fcntl.flock(f, fcntl.LOCK_EX)
                self.assertEqual(run_tick()["recurring"], [], "another pass owns the repeat decisions")
            first = run_tick()
            self.assertEqual((first["repeats"], first["repeats_deferred"]), (1, 4))
            self.assertEqual(first["recurring"], [], "the independent root shares the same daily slot")
            self.assertEqual(len(cn.repeated(self.p)), 4)
            self.assertEqual(run_tick()["repeats_deferred"], 4)
            for day in range(1, 6):
                with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25 * day)}):
                    got = run_tick()
                self.assertEqual(got["repeats"], int(day < 5))
                self.assertEqual([x["group"] for x in got["recurring"]], ["R7"] if day == 5 else [])
        events = [e for e in cn._events(self.p) if e["event"] == "repeat"]
        self.assertCountEqual([e["concern"] for e in events], kids)
        holds = list(c.ledger_events(self.p, ["repeat_deferred"]))
        self.assertEqual([e["data"] for e in holds], [{"count": n, "cap": 1} for n in (4, 3, 2, 1)])
        self.assertEqual(len({e["task"] for e in events}), 5)
        self.assertEqual(len(self.tasks()), 1, "only the independent root recurred")

    def test_one_concern_said_three_times_in_a_week_files_one_task_even_under_three_roots(self):
        first = self.book("R1", days=3, concern="the page must work")
        kid = cn.concern_id(first["session"], first["uuid"])
        self.book("R2", days=2, concern="the page must work", repeat_of=kid)
        self.book("R3", days=1, concern="the page must work", repeat_of=kid)
        got = sr.tick(self.p)
        self.assertEqual([(x["group"], x["new"]) for x in got], [(kid, True)])
        (b,) = self.tasks()
        self.assertIn("concerns repeat pass", b.title)
        self.assertIn(kid, b.section("Raw request"))
        self.assertEqual([x["new"] for x in sr.tick(self.p)], [False])
        self.assertEqual(len(self.tasks()), 1)

    def test_the_meta_task_is_not_one_of_the_concerns_own_tasks(self):
        first = self.book("R1", days=3, concern="the page must work")
        kid = cn.concern_id(first["session"], first["uuid"])
        self.book("R2", days=2, concern="the page must work", repeat_of=kid)
        self.book("R3", days=1, concern="the page must work", repeat_of=kid)
        sr.tick(self.p)
        (b,) = self.tasks()
        self.assertEqual(cn._briefs_naming(self.p, [b]), {})

    def test_two_said_in_the_week_and_one_older_is_not_three(self):
        first = self.book("R1", days=20, concern="the page must work")
        kid = cn.concern_id(first["session"], first["uuid"])
        self.book("R2", days=2, concern="the page must work", repeat_of=kid)
        self.book("R3", days=1, concern="the page must work", repeat_of=kid)
        self.assertEqual(sr.tick(self.p), [])

    def test_a_root_and_its_concern_that_both_recur_file_both(self):
        first = self.book("R7", days=3, concern="done means works")
        kid = cn.concern_id(first["session"], first["uuid"])
        self.book("R7", days=2, concern="done means works", repeat_of=kid)
        self.book("R7", days=1, concern="done means works", repeat_of=kid)
        self.assertEqual([x["group"] for x in sr.tick(self.p)], ["R7"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            self.assertEqual(sorted(x["group"] for x in sr.tick(self.p)), sorted([kid, "R7"]))


class ConcernPass(Recur):
    """T-9875: a concern of three avoidable steers in the week; the concerns pass's own record is concerns.jsonl."""

    def three(self):
        first = self.book("R1", days=3, concern="the page must work")
        kid = cn.concern_id(first["session"], first["uuid"])
        self.book("R2", days=2, concern="the page must work", repeat_of=kid)
        last = self.book("R3", days=1, concern="the page must work", repeat_of=kid)
        return kid, last

    def repeat(self, kid, since, task="T-4242", action="captured"):
        cn._write(self.p, {"event": "repeat", "concern": kid, "task": task, "action": action, "trigger": "said",
                           "since": since, "ts": c.now()})

    def raw(self):
        (b,) = self.tasks()
        return b.section("Raw request")


class ConcernOwnFirings(ConcernPass):
    def test_unrelated_discovered_captures_and_another_concerns_repeat_are_not_its_firings_and_the_pass_did_not_act(self):
        kid, _ = self.three()
        c.log_event(self.p, "capture", task="T-9870", data={"source": "discovered", "findings": 3})
        self.repeat("K-OTHER1", stamp(days=1), task="T-7777")
        sr.tick(self.p)
        raw = self.raw()
        self.assertNotIn("T-9870", raw)
        self.assertNotIn("T-7777", raw)
        self.assertIn("no repeat event for this concern: the pass did not act on it", raw)

    def test_a_repeat_event_for_this_concern_is_shown_with_its_task_and_action(self):
        kid, _ = self.three()
        c.log_event(self.p, "capture", task="T-9870", data={"source": "discovered", "findings": 3})
        self.repeat(kid, stamp(days=3.5), task="T-4242", action="reopened")
        sr.tick(self.p)
        raw = self.raw()
        self.assertIn("T-4242", raw)
        self.assertIn("reopened", raw)
        self.assertNotIn("T-9870", raw)
        self.assertNotIn("the pass did not act on it", raw)

    def test_only_the_last_few_repeat_events_are_shown_and_a_secret_in_one_is_redacted(self):
        kid, _ = self.three()
        for i in range(5):
            self.repeat(kid, stamp(days=3.9 - i * 0.1), task=f"T-{5000 + i}",
                        action="captured sk-ant-api03-abcdefghijklmnopqrstuvwxyz0123456789" if i == 4 else "captured")
        sr.tick(self.p)
        raw = self.raw()
        for i in (2, 3, 4):
            self.assertIn(f"T-500{i}", raw)
        for i in (0, 1):
            self.assertNotIn(f"T-500{i}", raw)
        self.assertNotIn("abcdefghijklmnopqrstuvwxyz0123456789", raw)


class ConcernActedOn(ConcernPass):
    def test_the_repeat_pass_can_resolve_a_group_while_it_waits_for_tomorrow(self):
        kid, last = self.three()
        cn.sweep_task(self.p, {"id": "K-ABCDEF", "text": "another report", "said": 1})
        self.assertEqual(sr.tick(self.p), [])
        self.repeat(kid, last["at"])
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(hours=-25)}):
            self.assertEqual(sr.tick(self.p), [])
        self.assertEqual(self.tasks(), [])

    def test_a_repeat_event_at_the_newest_row_files_no_meta_task(self):
        kid, last = self.three()
        self.repeat(kid, last["at"])
        self.assertEqual(sr.tick(self.p), [])
        self.assertEqual(self.tasks(), [])

    def test_a_repeat_event_after_the_newest_row_files_none(self):
        kid, last = self.three()
        self.repeat(kid, stamp())
        self.assertEqual(sr.tick(self.p), [])

    def test_a_repeat_event_of_another_concern_files_one(self):
        kid, last = self.three()
        self.repeat("K-OTHER1", last["at"])
        self.assertEqual([(x["group"], x["new"]) for x in sr.tick(self.p)], [(kid, True)])

    def test_a_concern_never_acted_on_files_one_and_a_root_group_is_not_held_back_by_a_concern_event(self):
        for r in range(3):
            self.book("R7", days=3 - r)
        self.repeat("K-OTHER1", stamp())
        self.assertEqual([x["group"] for x in sr.tick(self.p)], ["R7"])


class ActedOn(Recur):
    """T-10351: steers the concerns repeat pass already acted on (a repeat event's since) are not a miss of the pass."""

    def said(self, n=3, first_days=3.0, text="the page must work"):
        """n steers of one concern, oldest first; returns (the concern id, the rows)."""
        rows = [self.book("R1", days=first_days, concern=text)]
        kid = cn.concern_id(rows[0]["session"], rows[0]["uuid"])
        rows += [self.book("R2", days=first_days - i * 0.5, concern=text, repeat_of=kid) for i in range(1, n)]
        return kid, rows

    def acted(self, kid, since):
        cn._write(self.p, {"event": "repeat", "concern": kid, "task": "T-9999", "action": "captured", "trigger": "said",
                           "since": since, "ts": c.now()})

    def test_three_steers_the_pass_already_acted_on_file_no_task(self):
        kid, rows = self.said()
        self.acted(kid, rows[-1]["at"])
        self.assertEqual(sr.tick(self.p), [])
        self.assertEqual(self.tasks(), [])

    def test_answered_question_is_not_a_miss_and_only_new_steers_can_recur(self):
        kid, rows = self.said(first_days=6)
        cn._write(self.p, {"event": "answer", "concern": kid, "text": "answered", "ts": stamp(days=4)})
        self.assertEqual(cn.fold(self.p)[0]["state"], "answered")
        self.assertEqual(sr.tick(self.p), [])
        for root, age in (("R3", 3), ("R4", 2)):
            self.book(root, days=age, concern="the page must work", repeat_of=kid)
        self.assertEqual(sr.tick(self.p), [])
        self.book("R5", days=1, concern="the page must work", repeat_of=kid)
        self.assertEqual([x["group"] for x in sr.tick(self.p)], [kid])
        (task,) = self.tasks()
        self.assertIn("3 avoidable steers", task.section("Raw request"))
        self.assertNotIn(rows[-1]["at"], task.section("Raw request"))

    def test_malformed_empty_and_unrelated_answers_do_not_hide_a_miss(self):
        kid, rows = self.said()
        for cid, ts, text in ((kid, "wrong", "yes"), (kid, stamp(), " "), ("K-OTHER1", stamp(), "other")):
            cn._write(self.p, {"event": "answer", "concern": cid, "text": text, "ts": ts})
        self.assertEqual([x["group"] for x in sr.tick(self.p)], [kid])

    def test_three_newer_steers_after_the_act_still_file_one(self):
        kid, rows = self.said(first_days=5)
        self.acted(kid, rows[-1]["at"])
        for i, root in enumerate(("R3", "R4", "R5")):  # three roots: only the concern recurs
            self.book(root, days=1 - i * 0.1, concern="the page must work", repeat_of=kid)
        got = sr.tick(self.p)
        self.assertEqual([(x["group"], x["new"]) for x in got], [(kid, True)])
        (b,) = self.tasks()
        self.assertIn("3 avoidable steers", b.section("Raw request"))  # the three new ones, not the six
        self.assertNotIn(rows[0]["at"], b.section("Raw request"))

    def test_two_newer_steers_after_the_act_are_not_three(self):
        kid, rows = self.said(first_days=5)
        self.acted(kid, rows[-1]["at"])
        for i in range(2):
            self.book("R3", days=1 - i * 0.1, concern="the page must work", repeat_of=kid)
        self.assertEqual(sr.tick(self.p), [])

    def test_a_repeat_event_of_another_concern_hides_nothing(self):
        kid, rows = self.said()
        self.acted("K-OTHER1", rows[-1]["at"])
        self.assertEqual([x["group"] for x in sr.tick(self.p)], [kid])

    def test_no_repeat_event_files_as_before(self):
        kid, _ = self.said()
        self.assertEqual([(x["group"], x["new"]) for x in sr.tick(self.p)], [(kid, True)])

    def test_the_acts_of_a_concern_do_not_hide_a_root_that_recurs(self):
        kid, rows = self.said()
        self.acted(kid, rows[-1]["at"])
        for d in (1, 2, 3):
            self.book("R7", days=d)
        self.assertEqual([x["group"] for x in sr.tick(self.p)], ["R7"])


class Safe(Recur):
    def test_a_failure_is_logged_and_returns_nothing(self):
        with mock.patch.object(sr, "tick", side_effect=RuntimeError("boom")):
            self.assertEqual(sr.safe_tick(self.p), [])
