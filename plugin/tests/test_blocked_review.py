"""T-3303: blocked work never sits. The review frees a blocked task held only by tasks that all closed, and one held only
by capacity (a model reads the reason; no answer keeps the block), sampo task block refuses a capacity-only reason, and
a block over 48 h that can't move is named on the Next line with one proposed action, the user-only ones told once a
day. The model is replaced by a stub here: blocked._ask is the one place a model is asked."""
import contextlib
import datetime
import io
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import blocked
from sampo import cli
from sampo import core as c

T0 = "2026-11-01T00:00:00Z"  # when the blocks are written
LATER = "2026-11-03T02:00:00Z"  # 50 hours on: past STALE_H
UNTIL = datetime.datetime.fromisoformat(T0.replace("Z", "+00:00")) + datetime.timedelta(days=6)  # a block's --until stays inside FAR_DAYS


class Stub:
    """blocked._ask's stand-in: answers by kind; counts the questions. sure=False answers under the bar; down=True is a
    backend that gives no answer."""

    def __init__(self, holds=None, action=None, sure=True, down=False):
        self.answers = {"block-holds": holds, "block-stale": action}
        self.sure, self.down, self.asked = sure, down, []

    def __call__(self, p, kind, prompt, choices, **kw):
        self.asked.append(kind)
        got = self.answers.get(kind)
        got = got(prompt) if callable(got) else got
        if self.down or not got:
            return None
        return {"choice": got, "probability": 0.9 if self.sure else 0.5, "cleared": self.sure}


class BlockedReview(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        for t in ("Build the parser", "Wire the parser in", "Ship the docs"):
            self.fm("task", "new", t, "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)

    def legacy_block(self, tid):
        old = c.find_brief(self.p, tid)
        old.meta["status"] = "blocked"
        old.append_log("blocked", ts=T0)
        c.save_brief(self.p, old)

    def block(self, tid, reason, at=T0, *more):
        self.fm("task", "block", tid, reason, *more, env={"FOREMAN_NOW": at})

    def review(self, stub=None, now=LATER, **kw):
        with mock.patch.object(blocked, "_ask", stub or Stub()), mock.patch.dict(os.environ, {"FOREMAN_NOW": now}):
            return blocked.review(self.p, **kw)

    def status(self, tid):
        return c.find_brief(self.p, tid).status

    def test_closed_dependencies_and_no_reason_free_it_without_a_model(self):
        self.fm("task", "set", "T-0002", "depends_on+=T-0001")
        self.legacy_block("T-0002")
        stub = Stub()
        self.assertEqual(self.review(stub, now="2026-11-01T02:00:00Z")["freed"], [])  # T-0001 still open
        self.assertEqual(self.status("T-0002"), "blocked")
        self.fm("task", "drop", "T-0001", "done elsewhere")
        res = self.review(stub, now="2026-11-01T04:00:00Z")
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0002"])
        self.assertEqual(self.status("T-0002"), "planned")
        self.assertIn("unblocked: blocked review: every task it waited on is closed (T-0001)",
                      c.find_brief(self.p, "T-0002").section("Log"))
        self.assertEqual(stub.asked, [])

    def test_a_reason_naming_closed_tasks_frees_it_when_read_as_tasks_only(self):
        self.block("T-0003", "waits for T-0001 to land")
        self.fm("task", "drop", "T-0001", "done elsewhere")
        res = self.review(Stub(holds="tasks"))
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0003"])
        self.assertEqual(self.status("T-0003"), "planned")

    def test_closed_dependencies_with_a_real_reason_stay_blocked(self):
        self.fm("task", "set", "T-0002", "depends_on+=T-0001")
        self.fm("task", "drop", "T-0001", "done elsewhere")
        self.block("T-0002", "needs the user's API key")  # its dependency closed long ago: that isn't what holds it
        self.review(Stub(holds="real"))
        self.assertEqual(self.status("T-0002"), "blocked")
        self.review(Stub(), now="2026-11-03T04:00:00Z")  # nor with no answer
        self.assertEqual(self.status("T-0002"), "blocked")

    def test_every_named_id_must_close(self):
        self.block("T-0003", "waits for T-0001 and T-0002")
        self.fm("task", "drop", "T-0001", "done elsewhere")
        stub = Stub(holds="tasks")
        res = self.review(stub)
        self.assertEqual(self.status("T-0003"), "blocked")  # T-0002 is still open: a tasks reading can't free it
        self.assertEqual(res["stale"][0]["waits_on"], ["T-0002"])
        self.block("T-0002", "waits for T-0099")  # an id no task has is never read as closed
        self.review(Stub(holds="tasks"), now="2026-11-03T05:00:00Z")
        self.assertEqual(self.status("T-0002"), "blocked")

    def test_folded_block_follows_the_successor_even_over_a_capacity_answer(self):
        self.block("T-0003", "wait for T-0001")
        self.fm("task", "drop", "T-0001", "backlog consolidation 2026-12-14: folded into T-0002 (mentions T-9999)")
        res = self.review(Stub(holds="capacity"))
        self.assertEqual(res["freed"], [])
        self.assertEqual(res["waits"], {"T-0003": ["T-0002"]})
        self.assertEqual(self.status("T-0003"), "blocked")
        self.fm("task", "drop", "T-0002", "done elsewhere")
        self.assertEqual([x["id"] for x in self.review()["freed"]], ["T-0003"])

    def test_swept_dependency_and_unresolved_handoffs_hold_at_both_gates(self):
        self.fm("task", "set", "T-0003", "depends_on+=T-0001")
        self.legacy_block("T-0003")
        src = c.find_brief(self.p, "T-0001")
        src.meta["status"] = "dropped"
        for entry, expected in (("swept: joined T-0002 (same work)", ["T-0002"]),
                                ("dropped: folded into T-0099", ["T-0099"]),
                                ("dropped: folded into T-0002 and T-0003", ["T-0001"])):
            with self.subTest(entry=entry):
                src.append_log(entry)
                c.save_brief(self.p, src)
                by_id = {b.id: b for b in c.load_briefs(self.p)}
                self.assertEqual(c.open_deps(by_id["T-0003"], by_id), expected)
                self.assertEqual(self.review(apply=False)["waits"], {"T-0003": expected})
        src.append_log("dropped: no longer needed")
        c.save_brief(self.p, src)
        by_id = {b.id: b for b in c.load_briefs(self.p)}
        self.assertEqual(c.open_deps(by_id["T-0003"], by_id), [])

    def test_a_fold_cycle_never_becomes_a_satisfied_wait(self):
        self.block("T-0003", "wait for T-0001")
        cached = self.review(Stub(holds="real"), apply=False)
        cached["verdicts"]["T-0003"].update(holds="capacity", holds_p=0.9)
        self.fm("task", "drop", "T-0001", "folded into T-0002")
        self.fm("task", "drop", "T-0002", "folded into T-0001")
        # Even a confident capacity answer cannot turn a dependency cycle
        # into a free slot. Detecting the cycle needs no model judgment.
        for answer in ("tasks", "capacity"):
            with self.subTest(answer=answer):
                stub = Stub(holds=answer)
                res = self.review(stub, apply=answer == "capacity")
                self.assertEqual(res["waits"], {"T-0003": ["T-0001"]})
                self.assertFalse(res["freed"])
                self.assertEqual(self.status("T-0003"), "blocked")
                self.assertNotIn("block-holds", stub.asked)
        # A verdict about the same reason from before the fold is just as unsafe.
        with mock.patch.object(blocked, "load", return_value=cached):
            result = self.review()
        self.assertEqual(result["verdicts"]["T-0003"]["holds"], "capacity")
        self.assertFalse(result["freed"])
        self.assertEqual(result["waits"], {"T-0003": ["T-0001"]})
        self.assertEqual(self.status("T-0003"), "blocked")

    def test_drop_repoints_explicit_dependents_once_and_preserves_other_holds(self):
        self.fm("task", "new", "Validate", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "test")
        self.fm("task", "set", "T-0003", "depends_on=T-0001,T-0004,T-0002")
        self.block("T-0003", "needs the user's permission")
        self.fm("task", "drop", "T-0001", "backlog consolidation 2026-12-14: folded into T-0002 (also T-9999)")
        now = c.find_brief(self.p, "T-0003")
        self.assertEqual(now.meta["depends_on"], ["T-0002", "T-0004"])
        self.assertEqual(now.status, "blocked")
        self.assertEqual(blocked.last_block(now)[1], "needs the user's permission")
        self.review(Stub(holds="real"))
        self.assertEqual(c.find_brief(self.p, now.id).section("Log").count("T-0001 → T-0002"), 1)
        self.assertEqual([e["task"] for e in c.ledger_events(self.p, ["dependency_repoint"])], [now.id])

    def test_required_dependency_is_never_rewritten_to_its_own_dependent(self):
        self.fm("task", "set", "T-0003", "depends_on=T-0001")
        self.fm("task", "set", "T-0002", "depends_on=T-0003")
        self.fm("task", "drop", "T-0001", "folded into T-0002")
        self.review()
        by_id = {b.id: b for b in c.load_briefs(self.p)}
        self.assertEqual(by_id["T-0003"].meta["depends_on"], ["T-0001"])
        self.assertEqual(c.open_deps(by_id["T-0003"], by_id), ["T-0002"])
        self.assertFalse(c.ledger_events(self.p, ["dependency_repoint"]))

    def test_a_successor_cycle_or_newer_assignment_wins_over_the_review_snapshot(self):
        self.fm("task", "drop", "T-0001", "folded into T-0002")
        self.fm("task", "set", "T-0003", "depends_on=T-0001")
        snapshot = c.load_briefs(self.p)
        refused = self.fm("task", "set", "T-0002", "depends_on=T-0001", check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("cycle", refused.stderr)
        # Replay a self-cycle saved before task set checked the replacement.
        successor = c.find_brief(self.p, "T-0002")
        self.assertFalse(successor.meta.get("depends_on"))
        successor.meta["depends_on"] = ["T-0001"]
        c.save_brief(self.p, successor)
        self.assertFalse(blocked.repoint(self.p, snapshot, {}))
        self.fm("task", "set", "T-0002", "depends_on=")
        owner = c.find_brief(self.p, "T-0003")
        owner.meta["lane"] = self.repo
        c.save_brief(self.p, owner)
        self.assertFalse(blocked.repoint(self.p, snapshot, {}))
        self.assertEqual(c.find_brief(self.p, owner.id).meta["depends_on"], ["T-0001"])

    def test_archived_fold_is_followed_for_a_reasonless_explicit_dependency(self):
        self.fm("task", "set", "T-0003", "depends_on+=T-0001")
        self.legacy_block("T-0003")
        self.fm("task", "drop", "T-0001", "folded into T-0002")
        path = c.find_brief(self.p, "T-0001").path
        dest = os.path.join(self.p.dir, "archive", "2026-12")
        os.makedirs(dest, exist_ok=True)
        os.rename(path, os.path.join(dest, os.path.basename(path)))
        # Simulate an old dependency left behind before the immediate repair existed.
        legacy = c.find_brief(self.p, "T-0003")
        legacy.meta["depends_on"] = ["T-0001"]
        c.save_brief(self.p, legacy)
        before = c.find_brief(self.p, legacy.id).render()
        self.assertEqual(self.review(apply=False)["waits"], {"T-0003": ["T-0002"]})
        self.assertEqual(c.find_brief(self.p, legacy.id).render(), before)
        res = self.review()
        self.assertEqual(c.find_brief(self.p, legacy.id).meta["depends_on"], ["T-0002"])
        self.assertEqual(res["waits"], {"T-0003": ["T-0002"]})
        self.assertFalse(res["freed"])

    def test_a_newer_block_wins_over_an_inflight_capacity_verdict(self):
        self.block("T-0003", "wait for capacity")

        def change(prompt):
            cli.mutate(self.p, "T-0003", lambda b: b.append_log("blocked: wait for T-0002"), "task_block")
            return "capacity"
        res = self.review(Stub(holds=change), now="2026-11-01T02:00:00Z")
        self.assertFalse(res["freed"])
        b = c.find_brief(self.p, "T-0003")
        self.assertEqual(b.status, "blocked")
        self.assertEqual(blocked.last_block(b)[1], "wait for T-0002")

    def test_a_status_only_reblock_has_no_stale_diagnosis(self):
        self.block("T-0003", "wait for capacity")
        self.fm("task", "unblock", "T-0003")
        old = c.find_brief(self.p, "T-0003")  # legacy reasonless re-block, refused by today's CLI
        old.meta["status"] = "blocked"
        old.append_log("set status=blocked")
        c.save_brief(self.p, old)
        b = c.find_brief(self.p, "T-0003")
        self.assertEqual(blocked.last_block(b)[1], "")
        self.assertFalse(self.review(Stub(holds="capacity"))["freed"])

    def test_a_capacity_only_block_goes_back_to_planned(self):
        self.block("T-0003", "the vendor's API key hasn't arrived")
        res = self.review(Stub(holds="capacity"))
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0003"])
        self.assertEqual(self.status("T-0003"), "planned")
        self.assertIn("capacity is never a block", c.find_brief(self.p, "T-0003").section("Log"))

    def test_capacity_frees_it_beside_an_open_task_it_names_and_tasks_does_not(self):
        self.block("T-0003", "waits for T-0002's API key")
        self.review(Stub(holds="tasks"))
        self.assertEqual(self.status("T-0003"), "blocked")  # T-0002 is open: a tasks reading can't free it
        self.block("T-0003", "waits for T-0002's API key, still missing", LATER)
        self.review(Stub(holds="capacity"), now="2026-11-03T03:00:00Z")
        self.assertEqual(self.status("T-0003"), "planned")

    def test_verdicts_of_tasks_a_pass_skips_or_never_reaches_are_kept(self):
        self.block("T-0001", "the vendor's API key hasn't arrived")
        self.block("T-0002", "the user hasn't said which domain to use")
        self.review(Stub(holds="real", action="ask"))
        before = blocked.load(self.p)["verdicts"]
        self.assertEqual(set(before), {"T-0001", "T-0002"})
        with mock.patch.object(blocked, "_action", side_effect=RuntimeError("boom")), \
                mock.patch.object(blocked, "_may_ask", return_value=True):
            with self.assertRaises(RuntimeError):
                self.review(Stub(holds="real", action="ask"), now="2026-11-03T05:00:00Z")
        after = blocked.load(self.p)
        self.assertEqual(after["verdicts"]["T-0002"], before["T-0002"])  # never reached: carried over
        self.assertEqual({x["id"] for x in after["stale"]}, {"T-0001", "T-0002"})

    def test_a_block_until_a_date_is_left_alone_until_then(self):
        self.block("T-0003", "the vendor's API key hasn't arrived", T0, "--until", UNTIL.date().isoformat())
        stub = Stub(holds="capacity", action="ask")
        res = self.review(stub)
        self.assertEqual((self.status("T-0003"), res["stale"], stub.asked), ("blocked", [], []))
        self.review(stub, now=(UNTIL + datetime.timedelta(hours=9)).strftime("%Y-%m-%dT%H:%M:%SZ"))
        self.assertEqual(self.status("T-0003"), "planned")

    def test_a_real_block_is_kept_and_its_verdict_is_not_asked_again(self):
        self.block("T-0003", "the vendor's API key hasn't arrived")
        stub = Stub(holds="real", action="ask")
        self.review(stub)
        self.review(stub, now="2026-11-03T04:00:00Z")
        self.assertEqual(self.status("T-0003"), "blocked")
        self.assertEqual(stub.asked.count("block-holds"), 1)  # kept per (task, reason)
        self.assertEqual(stub.asked.count("block-stale"), 1)

    def test_no_answer_keeps_the_block_and_ends_the_reviews_questions(self):
        for tid in ("T-0001", "T-0002", "T-0003"):
            self.block(tid, f"the vendor's API key for {tid} hasn't arrived")
        stub = Stub(down=True)
        self.review(stub, now="2026-11-01T02:00:00Z")
        self.assertEqual(len(stub.asked), 1)  # a backend that gives no answer isn't asked twice in one review
        self.review(stub, now="2026-11-01T04:00:00Z")
        self.assertEqual(len(stub.asked), 2)  # and is asked again next time
        self.assertEqual({self.status(t) for t in ("T-0001", "T-0002", "T-0003")}, {"blocked"})

    def test_an_answer_under_the_bar_keeps_the_block_and_waits_before_asking_again(self):
        self.block("T-0003", "the vendor's API key hasn't arrived")
        stub = Stub(holds="capacity", sure=False)
        self.review(stub, now="2026-11-01T02:00:00Z")
        self.review(stub, now="2026-11-01T04:00:00Z")
        self.assertEqual((self.status("T-0003"), stub.asked.count("block-holds")), ("blocked", 1))
        self.review(Stub(holds="capacity"), now="2026-11-01T09:00:00Z")
        self.assertEqual(self.status("T-0003"), "planned")

    def test_dry_run_changes_nothing_and_writes_no_record(self):
        self.block("T-0003", "the user hasn't said which domain to use")
        told = []
        with mock.patch("sampo.selfcheck.notify", lambda p, text: told.append(text)):
            res = self.review(Stub(holds="capacity"), apply=False)
        self.assertEqual([x["id"] for x in res["freed"]], ["T-0003"])
        self.assertEqual((self.status("T-0003"), told, blocked.load(self.p)), ("blocked", [], {}))
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": LATER}):
            self.assertTrue(blocked.due(self.p))  # the hourly review still runs on time

    def test_a_task_blocked_again_after_the_review_freed_it_stays_blocked_a_day(self):
        self.block("T-0003", "the vendor's API key hasn't arrived")
        self.review(Stub(holds="capacity"))
        self.block("T-0003", "still no key, holding it", LATER)
        self.review(Stub(holds="capacity"), now="2026-11-03T05:00:00Z")
        self.assertEqual(self.status("T-0003"), "blocked")
        self.review(Stub(holds="capacity"), now="2026-11-04T03:00:00Z")
        self.assertEqual(self.status("T-0003"), "planned")

    def test_a_failure_part_way_keeps_the_record(self):
        self.block("T-0002", "the vendor's API key hasn't arrived")
        self.block("T-0003", "the vendor's key is still missing")
        # the stub's own fixture rule: the one reason that reads as capacity is the still-missing one
        holds = Stub(holds=lambda prompt: "capacity" if "still missing" in prompt else "real", action="decide")
        with mock.patch.object(blocked, "_free", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.review(holds)
        self.assertEqual(blocked.load(self.p)["verdicts"]["T-0002"]["holds"], "real")

    def test_task_block_refuses_a_capacity_only_reason(self):
        err = io.StringIO()
        with mock.patch.object(blocked, "_ask", Stub(holds="capacity")), contextlib.chdir(self.repo), \
                contextlib.redirect_stderr(err):
            rc = cli.main(["task", "block", "T-0001", "waiting on the merge queue"])
        self.assertEqual(rc, 2)
        self.assertIn("capacity is never a block", err.getvalue())
        self.assertEqual(self.status("T-0001"), "planned")
        for holds in ("real", "tasks"):
            with mock.patch.object(blocked, "_ask", Stub(holds=holds)), contextlib.chdir(self.repo), \
                    contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["task", "block", "T-0001", "needs the user's API key"]), 0)
            self.assertEqual(self.status("T-0001"), "blocked")
            self.fm("task", "unblock", "T-0001")

    def test_task_block_asks_one_backend_briefly(self):
        seen = []
        with mock.patch.object(blocked, "_ask", lambda p, kind, prompt, choices, **kw: seen.append(kw)):
            blocked.capacity(self.p, "waiting on the merge queue")
        self.assertEqual(seen, [{"timeout": blocked.BLOCK_TIMEOUT, "n": 1}])

    def test_task_block_keeps_the_block_when_no_model_answers(self):
        self.block("T-0001", "the vendor's API key hasn't arrived")  # the test machine has no model: no answer
        self.assertEqual(self.status("T-0001"), "blocked")

    def test_a_stale_block_is_named_with_one_action_and_the_user_told_once_a_day(self):
        self.block("T-0003", "the user hasn't said which domain to use")
        told = []
        with mock.patch("sampo.selfcheck.notify", lambda p, text: told.append(text)):
            res = self.review(Stub(holds="real", action="ask"))
            self.review(Stub(holds="real", action="ask"), now="2026-11-03T05:00:00Z")
        self.assertEqual([(x["id"], x["hours"], x["action"], x["user"]) for x in res["stale"]],
                         [("T-0003", 50, "ask", True)])
        self.assertEqual(len(told), 1)
        self.assertIn("T-0003", told[0])
        line = blocked.stale_line(self.p)  # the last review's record: 53 h at 05:00
        self.assertIn("T-0003 blocked 53 h (the user hasn't said which domain to use)", line)
        self.assertIn("the user's one ask", line)
        nxt = self.fm("next")
        self.assertIn("T-0003 blocked 53 h", nxt.stdout + nxt.stderr)

    def test_each_action_has_its_line_and_no_answer_proposes_decide(self):
        for act, words in (("drop", "drop it as superseded"), ("split", "sampo task split T-0003"),
                           ("decide", "sampo decide")):
            with self.subTest(act=act):
                self.setUp()
                self.block("T-0003", "the vendor's API key hasn't arrived")
                self.review(Stub(holds="real", action=act))
                self.assertIn(words, blocked.stale_line(self.p))
        self.setUp()
        self.block("T-0003", "the vendor's API key hasn't arrived")
        self.assertEqual(self.review(Stub())["stale"][0]["action"], "decide")

    def test_the_review_applies_a_cleared_verdict_once_under_full_autonomy(self):  # T-13538
        full = mock.patch.object(c, "effective_autonomy", return_value="full")
        self.block("T-0001", "which of two parsers to use is open")
        self.assertEqual(self.review(Stub(holds="real", action="decide"))["applied"], [], "standard autonomy only names it")
        with full:
            res = self.review(Stub(holds="real", action="decide"))
            self.assertEqual([x["id"] for x in res["applied"]], ["T-0001"])
            self.assertEqual((res["stale"], res["kept"], self.status("T-0001")), ([], [], "planned"))
            self.assertIn("take the default", c.find_brief(self.p, "T-0001").render())
            self.block("T-0001", "which of two parsers to use is open")
            self.assertEqual(self.review(Stub(holds="real", action="decide"), now="2026-11-09T02:00:00Z")["applied"], [],
                             "blocked again after an applied verdict: named, never bounced")
            self.assertEqual(self.status("T-0001"), "blocked")
            self.block("T-0002", "the user must pick the colour")
            self.assertEqual(self.review(Stub(holds="real", action="decide"))["applied"], [], "the user's call stays theirs")

    def test_a_drop_verdict_is_applied_only_to_a_discovery_whose_named_task_is_done(self):  # T-13538
        def set_meta(tid, **kw):
            b = c.find_brief(self.p, tid)
            b.meta.update(kw)
            c.save_brief(self.p, b)
        self.block("T-0002", "T-0001 may have made this moot")
        self.block("T-0003", "T-0001 may have made this moot")
        set_meta("T-0001", status="done")
        set_meta("T-0002", source="discovered")
        set_meta("T-0003", source="user")
        with mock.patch.object(c, "effective_autonomy", return_value="full"):
            res = self.review(Stub(holds="real", action="drop"))
        self.assertEqual([x["id"] for x in res["applied"]], ["T-0002"])
        self.assertEqual((self.status("T-0002"), self.status("T-0003")), ("dropped", "blocked"))
        self.assertIn("superseded by T-0001", c.find_brief(self.p, "T-0002").render())

    def test_a_young_block_is_not_stale_and_no_action_is_asked(self):
        self.block("T-0003", "the vendor's API key hasn't arrived")
        stub = Stub(holds="real", action="ask")
        res = self.review(stub, now="2026-11-01T10:00:00Z")
        self.assertEqual(res["stale"], [])
        self.assertNotIn("block-stale", stub.asked)
        self.assertEqual(blocked.stale_line(self.p), "")

    def test_the_question_count_is_capped_per_review(self):
        for tid in ("T-0001", "T-0002", "T-0003"):
            self.block(tid, f"reason {tid}")
        stub = Stub(holds="real", action="decide")
        self.review(stub, asks=2)
        self.assertEqual(len(stub.asked), 2)

    def test_the_tick_runs_the_review_once_an_hour(self):
        from sampo import night
        self.block("T-0003", "the vendor's API key hasn't arrived")
        with mock.patch.object(blocked, "_ask", Stub(holds="capacity")), \
                mock.patch.dict(os.environ, {"FOREMAN_NOW": LATER}):
            res = night.tick(self.p, fetch_ci=False)
        self.assertEqual(res.get("unblocked"), ["T-0003"])
        self.assertEqual(self.status("T-0003"), "planned")
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-03T02:30:00Z"}):
            self.assertFalse(blocked.due(self.p))
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": "2026-11-03T03:01:00Z"}):
            self.assertTrue(blocked.due(self.p))

    def test_the_verb_reports_the_review(self):
        self.block("T-0003", "the vendor's API key hasn't arrived")
        out = self.fm("blocked", "review", "--dry-run").stdout
        self.assertIn("Would free", out)
        self.assertIn("0 freed, 1 kept", out)  # no model on the test machine: the block stands
        self.fm("blocked", "review")
        self.assertEqual(self.fm_json("blocked", "list")["kept"], ["T-0003"])

    def test_the_list_names_every_blocked_item(self):
        """T-3302 (blocked_items): the list has each blocked task, longest first, with its reason and waits."""
        self.block("T-0003", "the vendor's API key hasn't arrived", T0)
        self.block("T-0002", "the user hasn't said which domain to use", LATER)
        items = self.fm_json("blocked", "list")["items"]
        self.assertEqual([x["id"] for x in items], ["T-0003", "T-0002"])
        self.assertEqual(items[0]["reason"], "the vendor's API key hasn't arrived")
        self.assertGreater(items[0]["hours"], items[1]["hours"])
        self.assertIsNone(items[0]["action"])  # no review has named it yet

    def test_the_list_prints_each_item_once_after_a_review(self):  # T-6634 review: stale lines were printed twice
        self.block("T-0003", "the user hasn't said which domain to use")
        self.review(Stub(holds="real", action="ask"))
        out = self.fm("blocked", "list").stdout
        self.assertEqual(out.count("T-0003"), 1, out)

    def test_the_list_prints_a_reason_with_escape_codes_as_text(self):  # T-6634 review: a reason is printed plain
        self.block("T-0002", "waiting\x1b]0;pwned\x07 on the vendor")
        out = self.fm("blocked", "list").stdout
        self.assertNotIn("\x1b", out)
        self.assertIn("waiting", out)

    def test_the_list_says_so_when_nothing_is_blocked(self):  # T-6634 review: the empty queue
        self.assertIn("No blocked items.", self.fm("blocked", "list").stdout)


class ListedRows(ForemanTestCase):
    """T-13958: a record with a numeric stale field reads as empty, and a lane its builder left shows once in the list."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        for t in ("Build the parser", "Wire the parser in"):
            self.fm("task", "new", t, "--type", "FEATURE", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        self.p = c.find_project(self.repo)

    def test_a_numeric_stale_record_reads_as_empty_and_the_blocked_task_still_lists(self):
        import json
        self.fm("task", "block", "T-0001", "waiting on infra", env={"FOREMAN_NOW": T0})
        with open(blocked._path(self.p), "w", encoding="utf-8") as f:
            json.dump({"at": T0, "stale": 3, "freed": "x", "kept": None}, f)
        rec = blocked.load(self.p)
        self.assertEqual((rec["stale"], rec["freed"], rec["kept"]), ([], [], []))
        with mock.patch.object(blocked, "_ask", Stub()), mock.patch.dict(os.environ, {"FOREMAN_NOW": LATER}):
            blocked.review(self.p)
        self.assertEqual([r["id"] for r in blocked.blocked_items(self.p)], ["T-0001"])

    def test_a_stalled_lane_shows_once_with_its_idle_minutes(self):
        from sampo import lanes
        self.fm("task", "block", "T-0001", "waiting on infra", env={"FOREMAN_NOW": T0})
        for tid in ("T-0001", "T-0002"):
            b = c.find_brief(self.p, tid)
            b.meta["lane"] = "/nonexistent/lane-T-13958"
            c.save_brief(self.p, b)
        idle = {"T-0001": 2700, "T-0002": 2700}  # 45 idle minutes, read as board.py reads orphaned
        def orphaned(b, busy=None, now=None):
            self.assertIsInstance(now, float, "lanes.orphaned takes an epoch, never a datetime (T-13958)")
            return idle[b.id]
        with mock.patch.object(lanes, "orphaned", side_effect=orphaned), \
                mock.patch.object(lanes, "_cwds", return_value=set()):
            rows = blocked.blocked_items(self.p)
        self.assertEqual(sorted(r["id"] for r in rows), ["T-0001", "T-0002"])  # the blocked task is not repeated
        row = next(r for r in rows if r["id"] == "T-0002")
        self.assertIn("idle 45 min", row["reason"])
        self.assertEqual(row["hours"], 0.8)
