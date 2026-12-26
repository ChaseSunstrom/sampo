"""T-4202: a concern opened this turn with no task, proof or answer holds the stop once (T-4188 part C). The Stop hook
reads the folded concerns only (the meter's booked rows and the ledger; no model runs there); rows are written as the
meter writes them (steers.jsonl). hold: it fires once per concern per session. release: a task, a proof or an answer
each let it go, and a drive that is off or a machine that is paused never holds."""
import datetime
import json
import os
import time

from test_hooks import HookCase, parse

from sampo import concerns as cn
from sampo import core as c


def stamp(seconds=0.0):
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=seconds)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class Case(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = self.project()

    def make_task(self, title="publish it"):
        """A real task: a capture event for a task that is not there links to nothing (T-4663)."""
        return self.fm_json("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                            "--step", "a")["id"]

    def prompt(self, session="sess-1"):
        self.hook("UserPromptSubmit", {"prompt": "where can I see it", "session_id": session})

    def book(self, uuid="u1", concern="the work reaches GitHub", session="sess-1", at=None, repeat_of=None, text=None,
             kind="steer"):
        r = {"session": session, "uuid": uuid, "at": at or stamp(), "model": "fake", "text": text or f"{concern}, why not",
             "kind": kind, "avoidable": True, "root": "R7", "missed_thought": "check the push", "why": "said done",
             "concern": concern, "surface": "the push"}
        if repeat_of:
            r["repeat_of"] = repeat_of
        c.append_line(os.path.join(self.p.dir, "steers.jsonl"), json.dumps(r, ensure_ascii=False))
        return cn.concern_id(session, uuid)

    def stop(self, msg="Done, the tests pass.", session="sess-1"):
        out = self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": session})
        return parse(out) or {}

    def backlog(self):
        path = os.path.join(self.p.dir, "steers.jsonl")
        stale = stamp(86400)
        before = os.path.getsize(path) if os.path.exists(path) else 0
        with open(path, "a", encoding="utf-8") as f:
            for i in range(400):
                row = dict(session="other", uuid=f"old-{i}", at=stale, kind="steer",
                           text="out of order " * 8, concern="from yesterday")
                f.write(json.dumps(row) + "\n")
        self.assertGreater(os.path.getsize(path) - before, 2 * cn.HOLD_MAX)
        return path

    def held(self, out):
        return out.get("decision") == "block" and "Sampo concerns" in (out.get("reason") or "")


class Hold(Case):
    def test_fresh_saying_at_a_new_books_start_survives_a_backlog_beyond_the_tail(self):
        self.prompt()
        cid = self.book("fresh", "ship a café change")
        self.backlog()
        latest = self.book("latest", "check the package")
        out = self.stop()
        self.assertIn(cid, out.get("reason", ""))
        self.assertIn(latest, out["reason"])
        self.assertNotIn("from yesterday", out["reason"])
        self.assertFalse(self.held(self.stop()))

    def test_late_booking_since_the_previous_stop_survives_a_second_turn_and_a_large_backlog(self):
        self.backlog()
        self.prompt()
        self.assertFalse(self.held(self.stop()))
        cid = self.book("late", "the page should load", at=stamp(5))
        self.backlog()
        self.prompt()
        self.assertIn(cid, self.stop().get("reason", ""))
        self.assertFalse(self.held(self.stop()))

    def test_nonzero_turn_start_is_session_local_even_after_more_backlog(self):
        self.backlog()
        self.prompt()
        self.prompt("other")
        first = self.book("first", "repair a form")
        second = self.book("second", "update status", session="other")
        self.backlog()
        out = self.stop()
        self.assertIn(first, out.get("reason", ""))
        self.assertNotIn(second, out["reason"])
        self.assertIn(second, self.stop(session="other").get("reason", ""))
        self.assertFalse(self.held(self.stop()))

    def test_rotation_does_not_seek_to_an_old_books_offset_in_the_new_book(self):
        path = self.backlog()
        self.prompt()
        os.rename(path, path + ".old")
        cid = self.book("rotated", "check the new book")
        self.backlog()
        self.assertIn(cid, self.stop().get("reason", ""))
        self.assertFalse(self.held(self.stop()))

    def test_hold_an_open_concern_with_nothing_behind_it_holds_the_stop_once(self):
        self.prompt()
        cid = self.book()
        out = self.stop()
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])
        self.assertIn("the work reaches GitHub", out["reason"])
        self.assertIn("sampo concerns", out["reason"])
        self.assertFalse(self.held(self.stop()), "the same concern never holds twice")
        self.prompt()
        self.assertFalse(self.held(self.stop()), "nor in the next turn of the session")

    def test_hold_a_second_concern_holds_again_and_names_only_the_new_one(self):
        self.prompt()
        first = self.book("u1", "the work reaches GitHub")
        self.assertTrue(self.held(self.stop()))
        self.prompt()
        second = self.book("u2", "the login page works")
        out = self.stop()
        self.assertTrue(self.held(out), out)
        self.assertIn(second, out["reason"])
        self.assertNotIn(first, out["reason"])

    def test_hold_a_concern_booked_after_the_turn_ended_holds_at_the_next_stop(self):
        self.prompt()
        self.assertFalse(self.held(self.stop()), "nothing booked yet: the meter is detached")
        self.book("u1", "the work reaches GitHub", at=stamp(5))
        self.prompt()
        self.assertTrue(self.held(self.stop()))

    def test_hold_quiet_with_no_concerns_another_sessions_or_an_old_one(self):
        self.prompt()
        self.assertFalse(self.held(self.stop()), "no concerns at all")
        self.book("u1", "someone else's ask", session="other")
        self.assertFalse(self.held(self.stop()), "another session's concern is not this turn's")
        self.book("u2", "asked yesterday", at=stamp(86400))
        self.assertFalse(self.held(self.stop()), "a concern from long before this turn")

    def test_out_of_order_backlog_does_not_hide_this_turn_or_hold_it_twice(self):
        self.prompt()
        cid = self.book("recent")
        for i in range(48):
            self.book(f"old-{i}", "from yesterday", session="another", at=stamp(86400))
        self.assertLess(os.stat(os.path.join(self.p.dir, "steers.jsonl")).st_size, cn.HOLD_MAX)
        out = self.stop()
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])
        self.assertNotIn("from yesterday", out["reason"])
        self.assertFalse(self.held(self.stop()))

    def test_hold_the_reply_that_asks_the_user_something_is_not_held(self):
        self.prompt()
        self.book()
        self.assertFalse(self.held(self.stop("Which branch should I push to?")))


class Reopen(Case):
    def test_hold_a_concern_said_again_after_it_was_held_holds_once_more(self):
        self.prompt()
        cid = self.book("u1", "the work reaches GitHub")
        self.assertTrue(self.held(self.stop()))
        self.prompt()
        self.book("u2", "the work reaches GitHub", repeat_of="u1", text="I said the work must reach GitHub")
        out = self.stop()
        self.assertTrue(self.held(out), "said again: it holds once more")
        self.assertIn(cid, out["reason"])
        self.assertIn("said 2x", out["reason"])
        self.assertFalse(self.held(self.stop()), "but never twice for one saying")
        self.prompt()
        self.assertFalse(self.held(self.stop()), "nor in the next turn")

    def test_hold_a_concern_said_again_with_a_task_behind_it_is_released(self):
        self.prompt()
        self.book("u1", "the work reaches GitHub", at=stamp(30))
        c.log_event(self.p, "capture", task=self.make_task(), data={"source": "user", "type": "FEATURE"}, session="sess-1")
        self.assertFalse(self.held(self.stop()))
        self.prompt()
        self.book("u2", "the work reaches GitHub", repeat_of="u1", text="I said the work must reach GitHub")
        self.assertFalse(self.held(self.stop()), "its task is still behind it")


    def closed(self, cid, seconds_ago, archived=False):
        """A task that names the wish, closed that long ago (its Log says when), in the archive when asked."""
        from unittest import mock
        b = c.find_brief(self.p, self.make_task(f"push it ({cid})"))
        with mock.patch.dict(os.environ, {"FOREMAN_NOW": stamp(seconds_ago)}):
            b.meta["status"] = "done"
            b.append_log("done", close=True)
        c.save_brief(self.p, b)  # a later write: the brief's updated stamp is now
        if archived:
            folder = os.path.join(self.p.dir, "archive", "2026-11")
            os.makedirs(folder, exist_ok=True)
            os.replace(b.path, os.path.join(folder, os.path.basename(b.path)))
        return b.id

    def test_hold_a_wish_said_again_after_its_task_closed_whether_archived_or_not(self):  # S-B2 review: it was let go
        for n, archived in enumerate((True, False)):
            with self.subTest(archived=archived):
                words = f"the {('chart', 'legend')[n]} reaches the page"
                cid = self.book(f"a{n}", words, at=stamp(7200))
                self.closed(cid, 3600, archived)
                self.prompt()
                self.book(f"b{n}", words, repeat_of=f"{words}, why not")
                out = self.stop()
                self.assertTrue(self.held(out), out)
                self.assertIn(cid, out["reason"])
                self.assertFalse(self.held(self.stop()), "once a saying")

    def test_hold_nothing_for_a_wish_whose_task_closed_after_it_was_said(self):
        cid = self.book("a1", at=stamp(7200))
        self.prompt()
        self.book("b1", repeat_of="the work reaches GitHub, why not", at=stamp(20))
        self.closed(cid, 5, archived=True)
        self.assertFalse(self.held(self.stop()))

    def test_hold_a_concern_first_said_before_this_turn_and_said_again_names_its_first_id(self):
        cid = self.book("u1", "the work reaches GitHub", at=stamp(3 * 3600))
        self.prompt()
        self.book("u2", "the work reaches GitHub", repeat_of="u1", text="I said the work must reach GitHub")
        out = self.stop()
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])
        self.assertIn("said 2x", out["reason"])
        self.assertFalse(self.held(self.stop()), "one saying holds once, and its next Stop reads no whole book")


class WithTask(Case):
    """T-4668: the drive's continuation runs before the hold in the Stop hook, so an open task used to silence a concern
    with no task, proof or answer. The hold now rides in the drive's one continuation, once."""

    def test_hold_with_an_open_task_is_carried_by_the_drive_continuation_once(self):
        tid = self.task()
        self.prompt()
        cid = self.book(kind="new-request")
        out = self.stop("Continuing with the retry helper next.")
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])
        self.assertIn("the work reaches GitHub", out["reason"])
        self.assertIn(f"Sampo drive: {tid}", out["reason"], "the drive's line is still in the same continuation")
        self.assertEqual(out["reason"].count("Sampo concerns"), 1)
        self.read_a_file()
        out = self.stop("Continuing with the retry helper next.")
        self.assertFalse(self.held(out), "the concern holds once: the next Stop is the drive alone")
        self.assertIn(f"Sampo drive: {tid}", out.get("reason") or "", out)


class Applied(Case):
    """T-4218: a steer is a correction of the work in progress: with a task active, the session applies it there, so the
    stop is not held for it. A new ask (new-request) still holds, and so does a steer with no active task."""

    def test_applied_a_steer_on_the_active_task_does_not_hold_the_stop(self):
        tid = self.task()
        self.prompt()
        self.book(kind="steer")
        out = self.stop("Continuing with the retry helper next.")
        self.assertFalse(self.held(out), out)
        self.assertIn(f"Sampo drive: {tid}", out.get("reason") or "", "the drive's own line is not lost")

    def test_applied_a_new_ask_with_an_active_task_still_holds(self):
        self.task()
        self.prompt()
        cid = self.book(kind="new-request")
        out = self.stop("Continuing with the retry helper next.")
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])

    def test_applied_a_steer_with_no_active_task_still_holds(self):
        self.prompt()
        cid = self.book(kind="steer")
        out = self.stop()
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])

    def test_applied_a_skipped_steer_is_handled_and_never_read_again(self):
        self.task()
        self.prompt()
        self.book(kind="steer")
        self.assertFalse(self.held(self.stop("Continuing with the retry helper next.")))
        self.assertFalse(self.held(self.stop()), "no active task now (a plain stop): the skipped saying is spent")

    def test_applied_a_concern_first_said_as_a_new_request_and_said_again_as_a_steer_still_holds(self):
        self.prompt()
        self.book("u1", "the work reaches GitHub", kind="new-request", at=stamp(30))
        self.book("u2", "the work reaches GitHub", kind="steer", repeat_of="u1", text="it still does not reach GitHub")
        self.task()
        out = self.stop("Continuing with the retry helper next.")
        self.assertTrue(self.held(out), "its first saying never got a task: a steer repeat does not skip it")

    def test_applied_the_skip_is_lane_wide_a_second_sessions_steer_is_skipped_for_the_lanes_active_task(self):
        self.task()  # the lane's one active task: the brief names no session, so the skip cannot tell whose it is
        self.prompt("sess-2")
        self.book("u9", "the work reaches GitHub", session="sess-2", kind="steer")
        self.assertFalse(self.held(self.stop("Continuing with the retry helper next.", session="sess-2")))

    def test_applied_the_fold_carries_each_concerns_kind(self):
        self.book("u1", "the work reaches GitHub", kind="steer")
        self.book("u2", "the login page works", kind="new-request")
        kinds = {x["text"]: x["kind"] for x in cn.fold(self.p)}
        self.assertEqual(kinds, {"the work reaches GitHub": "steer", "the login page works": "new-request"})

    def test_applied_hold_skips_a_steer_only_when_told_an_active_task(self):
        self.book(kind="steer", at=stamp(5))
        floor = time.time() - 60
        self.assertEqual(len(cn.hold(self.p, "sess-1", floor, active="T-0001")[0]), 0)
        self.assertEqual(len(cn.hold(self.p, "sess-1", floor)[0]), 1)


class Cost(Case):
    """The Stop hook runs in every session, so the hold reads this turn's tail of the book and the ledger, not the 30
    days of either (T-4202 review: 5,000 rows and 50,000 ledger lines were read at every Stop)."""
    ROWS, EVENTS, BUDGET = 5000, 50000, 64 * 1024

    def setUp(self):
        super().setUp()
        now = time.time()
        rows, events = [], []
        for i in range(self.ROWS):  # oldest first, spread over 30 days, none of them this session's
            at = datetime.datetime.fromtimestamp(now - 30 * 86400 + i * (30 * 86400 - 3600) / self.ROWS,
                                                 datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            rows.append(json.dumps({"session": f"other-{i % 40}", "uuid": f"o{i}", "at": at, "model": "fake",
                                    "text": f"an ask number {i}, " + "words " * 12, "kind": "steer", "avoidable": True,
                                    "root": "R7", "missed_thought": "check the push", "why": "said done",
                                    "concern": f"concern number {i} of the project", "surface": "the push",
                                    "repeat_of": None}))
        for i in range(self.EVENTS):
            at = datetime.datetime.fromtimestamp(now - 30 * 86400 + i * (30 * 86400 - 3600) / self.EVENTS,
                                                 datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            events.append(json.dumps({"ts": at, "event": "capture", "task": f"T-{i:04d}", "session_id": f"other-{i % 40}",
                                      "data": {"source": "user", "type": "FIX"}}))
        with open(os.path.join(self.p.dir, "steers.jsonl"), "a", encoding="utf-8") as f:
            f.write("\n".join(rows) + "\n")
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write("\n".join(events) + "\n")

    def decide(self, session="sess-1", calls=1, **marks):
        """The hold's decision (what the Stop hook calls) `calls` times, each with a fresh gate record: (reason of the
        last call, bytes read from the project's files in total, ms per call)."""
        import builtins
        from unittest import mock
        from sampo import hooks
        counted, real = [0], builtins.open

        class Counting:
            def __init__(self, f):
                self.f = f

            def __enter__(self):
                self.f.__enter__()
                return self

            def __exit__(self, *a):
                return self.f.__exit__(*a)

            def __iter__(self):
                for line in self.f:
                    counted[0] += len(line)
                    yield line

            def read(self, *a):
                got = self.f.read(*a)
                counted[0] += len(got)
                return got

            def __getattr__(self, name):
                return getattr(self.f, name)

        def opening(path, *a, **k):
            f = real(path, *a, **k)
            if isinstance(path, str) and path.startswith(self.p.dir) and "jsonl" in path:
                return Counting(f)
            return f

        sd = {"panic": False, "drive": True, "paused": False, "autonomy": "standard"}
        pl = {"session_id": session, "last_assistant_message": "Done, the tests pass."}
        reason, t0 = None, time.perf_counter()
        with mock.patch("builtins.open", opening):
            for _ in range(calls):
                g = {"drive": {session: {"count": 0, "turn_at": time.time() - 60, **marks}}}
                reason = hooks._concern_hold(self.p, sd, [], pl, g)
        ms = (time.perf_counter() - t0) * 1000 / calls
        if os.environ.get("HOLD_BENCH"):
            with open(os.environ["HOLD_BENCH"], "a") as out:  # the path to append the numbers to
                out.write(f"{self._testMethodName}: {ms:.1f} ms/call, {counted[0] // calls} bytes/call\n")
        return reason, counted[0] // calls, ms

    def test_hold_reads_only_this_turns_tail_of_a_large_book_and_ledger(self):
        reason, read, _ = self.decide(calls=20)
        self.assertIsNone(reason, "no row of this session: nothing to hold")
        self.assertLess(read, self.BUDGET, f"nothing booked this turn: {read} bytes read per call")
        self.book("u1", "the work reaches GitHub", at=stamp(30))
        reason, read, _ = self.decide(calls=20)
        self.assertIn("the work reaches GitHub", reason or "", "a fresh concern of this session still holds")
        self.assertLess(read, self.BUDGET, f"a fresh concern: {read} bytes read per call")

    def test_hold_another_sessions_fresh_concern_does_not_hold_this_one_on_a_large_book(self):
        self.book("u1", "someone else's ask", session="other-3", at=stamp(30))
        reason, read, _ = self.decide()
        self.assertIsNone(reason)
        self.assertLess(read, self.BUDGET)

    def test_two_far_apart_turn_marks_and_a_recent_tail_stay_inside_the_read_budget(self):
        from sampo import hooks
        turn = {}
        hooks._concern_turn(self.p, turn)
        cid = self.book("between", "late item")
        self.backlog()
        hooks._concern_turn(self.p, turn)
        fresh = self.book("now", "current item")
        self.backlog()
        newest = self.book("last", "latest item")
        reason, read, _ = self.decide(**turn)
        for key in (cid, fresh, newest):
            self.assertIn(key, reason or "")
        self.assertLess(read, self.BUDGET)
        reason, read, _ = self.decide(concern_start=[1, 2, -1], concern_prior=["0"] * 3)
        self.assertIn(newest, reason or "")
        self.assertLess(read, self.BUDGET)


class FoldOnce(Case):
    """T-4483: a said-again concern whose first message is older than the tail needs the whole fold. The fold is kept
    while the files it reads are unchanged, so each saying (each hold) does not fold the book again."""

    def setUp(self):
        super().setUp()
        tasks = os.path.join(self.p.dir, "tasks")  # the store settles: a folder changed in the last 2 s is not cached
        os.utime(tasks, (time.time() - 60, time.time() - 60))
        self.book("u1", "the work reaches GitHub", at=stamp(7200))  # first said before the tail
        self.book("u2", "the work reaches GitHub", at=stamp(60), repeat_of="u1", text="I said the work must reach GitHub")

    def holds(self, times):
        """cn.hold `times` times on the same book (told is empty each time): the results and the number of full folds."""
        from unittest import mock
        floor = time.time() - 600
        with mock.patch.object(cn, "fold", wraps=cn.fold) as fold:
            outs = [cn.hold(self.p, "sess-1", floor) for _ in range(times)]
        return outs, fold.call_count

    def test_a_said_again_old_concern_folds_the_book_once_per_file_state(self):
        outs, folds = self.holds(3)
        self.assertEqual(outs[0][0], outs[1][0], "the same concern is held")
        self.assertEqual(outs[1][0], outs[2][0])
        self.assertEqual(len(outs[0][0]), 1)
        self.assertEqual(folds, 1, f"three holds on one file state folded {folds} times")

    def test_a_new_saying_changes_the_files_so_the_book_folds_again(self):
        self.holds(2)
        self.book("u3", "the work reaches GitHub", at=stamp(30), repeat_of="u2", text="again: the work must reach GitHub")
        outs, folds = self.holds(1)
        self.assertEqual(folds, 1, "a file changed since the last fold: it folds again")
        self.assertEqual(len(outs[0][0]), 1)
        self.assertEqual(outs[0][0][0]["said"], 3)

    def test_a_new_version_of_the_fold_code_folds_again(self):
        """The key covers the code that folds: a cache written by another sampo version is not served as this one's."""
        import shutil, tempfile
        from unittest import mock
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "concerns.py")
        with open(path, "w") as f:
            f.write("version one")
        with mock.patch.object(cn, "__file__", path):
            self.holds(1)
            with open(path, "w") as f:
                f.write("version two, longer")
            _, folds = self.holds(1)
        self.assertEqual(folds, 1, "the fold code changed since the cache was written: it folds again")

    def test_a_caller_briefs_list_is_never_served_from_the_disk_cache(self):
        """The cache key covers the caller's briefs: a list the disk did not give (say []) folds to its own answer,
        never the cached fold of the briefs read from disk; the same list again is served from the cache."""
        from unittest import mock
        self.holds(1)  # the cache now holds the fold of the briefs read from disk
        with mock.patch.object(cn, "fold", wraps=cn.fold) as fold:
            got = cn._full_fold(self.p, [])
            self.assertEqual(fold.call_count, 1, "a caller's list not in the cache folds")
            cn._full_fold(self.p, [])
            self.assertEqual(fold.call_count, 1, "the same list again is served from the cache")
        self.assertEqual(got, cn.fold(self.p, []))

    def test_the_stop_hooks_own_briefs_list_is_cached_too(self):
        """hooks._concern_hold passes its load_briefs(p) list: that path folds the book once per file state as well."""
        from unittest import mock
        floor = time.time() - 600
        briefs = c.load_briefs(self.p)
        with mock.patch.object(cn, "fold", wraps=cn.fold) as fold:
            outs = [cn.hold(self.p, "sess-1", floor, briefs=briefs) for _ in range(3)]
        self.assertEqual(len(outs[0][0]), 1, "the concern is held")
        self.assertEqual(outs[1][0], outs[0][0])
        self.assertEqual(fold.call_count, 1, f"three holds with the hook's briefs folded {fold.call_count} times")


class Release(Case):
    def test_release_a_task_made_from_the_message_lets_it_go(self):
        self.prompt()
        self.book()
        c.log_event(self.p, "capture", task=self.make_task(), data={"source": "user", "type": "FEATURE"}, session="sess-1")
        self.assertFalse(self.held(self.stop()))

    def test_release_an_agents_own_discovered_capture_does_not_let_it_go(self):
        """T-4663: only a task made from the user's words releases the hold, not any capture of the session."""
        self.prompt()
        cid = self.book(at=stamp(30))
        tid = self.make_task("an unrelated bug")
        c.log_event(self.p, "capture", task=tid, data={"source": "discovered", "type": "FIX"}, session="sess-1")
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "done"  # not open work: the drive's own block must not stand in for the hold
        c.save_brief(self.p, b)
        out = self.stop()
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])

    def test_release_a_dropped_task_does_not_let_it_go(self):
        """T-4663: a concern whose only task was dropped has no task: it holds."""
        self.prompt()
        cid = self.book(at=stamp(30))
        tid = self.make_task()
        c.log_event(self.p, "capture", task=tid, data={"source": "user", "type": "FEATURE"}, session="sess-1")
        b = c.find_brief(self.p, tid)
        b.meta["status"] = "dropped"
        c.save_brief(self.p, b)
        out = self.stop()
        self.assertTrue(self.held(out), out)
        self.assertIn(cid, out["reason"])

    def test_release_a_proof_lets_it_go(self):
        self.prompt()
        cid = self.book()
        cn.show(self.p, cid, "path:README.md")
        self.assertFalse(self.held(self.stop()))

    def test_release_an_answer_lets_it_go(self):
        self.prompt()
        cid = self.book()
        cn.answer(self.p, cid, "it is on main since 10:42")
        self.assertFalse(self.held(self.stop()))

    def test_release_a_drive_that_is_off_never_holds(self):
        self.fm("drive", "off")
        self.prompt()
        self.book()
        self.assertFalse(self.held(self.stop()))
        self.fm("drive", "on")
        self.assertTrue(self.held(self.stop()), "the hold was not spent while the drive was off")

    def test_release_a_paused_machine_never_holds(self):
        self.fm("pause", "on")
        self.prompt()
        self.book()
        self.assertFalse(self.held(self.stop()))

    def test_release_the_hooks_load_concerns_only_in_the_branch_that_needs_it(self):
        from sampo import hooks
        self.assertFalse(hasattr(hooks, "concerns"), "no module-level import on the hooks' path (the hook bench)")
