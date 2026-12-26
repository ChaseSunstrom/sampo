"""T-8501: a land that ends on 'ship joined' (or on any end) with a lane accepted after it began and still awaiting a merge
starts one detached successor land, so the accepted lane never waits for someone to start the next land. The successor
starts once, after the land lock is released; none starts when no such lane waits, under FOREMAN_NO_BACKGROUND, when the
land restarts on new code, for a --first run, or when the successor check itself fails (a land is never failed by it)."""
# map-links: plugin/lib/sampo/train.py
import contextlib
import io
import os
import subprocess
import time
import types
import unittest
from unittest import mock

from test_lane_land import LandCase

from sampo import cli
from sampo import core as c
from sampo import lanes
from sampo import train


OLD = 1.0  # an accepted_at long before any land began
LATE = time.time() + 3600.0  # an accepted_at after any land that runs in this test began


def args(**kw):
    base = dict(batch=None, first=None, merged=False, bg=False, keep=False, until=None, then_train=None, at=None,
                drop_empty=False, json=False)
    base.update(kw)
    return types.SimpleNamespace(**base)


class LandTipReads(LandCase):
    def lanes_at(self, count):
        rows = [types.SimpleNamespace(id=f"T-{i:04d}", meta={}) for i in range(1, count + 1)]
        for b in rows:
            self.git("branch", "foreman/" + b.id)
        return rows

    def admit(self, rows, main=None):
        """Exercise serial admission through the handoff to the real train's review holds."""
        class AtHolds(Exception):
            pass

        for b in rows:
            b.status = "active"
        p = c.find_project(self.repo)
        with mock.patch.object(cli, "need_brief", side_effect=rows), \
                mock.patch.object(train, "_holds", side_effect=AtHolds) as holds, self.assertRaises(AtHolds):
            train._run(p, main or self.repo, [b.id for b in rows])
        return [(b.id, tip) for b, tip in holds.call_args.args[2]]

    def test_admission_reads_21_loose_branches_in_two_processes_and_reads_again_on_move(self):
        rows = self.lanes_at(21)
        first = self.git("rev-parse", "HEAD")
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as runs:
            self.assertEqual(self.admit(rows), [(b.id, first) for b in rows])
        reads = [a for call in runs.call_args_list if (a := call.args[0])[0] == "git" and "rev-parse" in a
                 and ("--git-common-dir" in a or "--revs-only" in a or any("foreman/" in arg for arg in a))]
        self.assertEqual(len(reads), 2)
        self.git("commit", "--allow-empty", "-qm", "move")
        self.git("branch", "-f", "foreman/T-0007")
        second = self.git("rev-parse", "HEAD")
        self.assertNotEqual(second, first)
        self.assertEqual(self.admit(rows), [(b.id, second if b is rows[6] else first) for b in rows])

    def test_linked_checkout_reads_the_common_refs_and_never_keeps_a_prior_batch(self):
        rows = self.lanes_at(2)
        linked = os.path.join(self.tmp, "linked")
        self.git("worktree", "add", "-q", "-b", "linked", linked)
        first = self.git("rev-parse", "HEAD")
        with c.git_seen(), mock.patch.object(train, "_ref_ok", wraps=train._ref_ok) as one:
            self.assertEqual(self.admit(rows, linked), [(b.id, first) for b in rows])
            self.git("commit", "--allow-empty", "-qm", "moved")
            self.git("branch", "-f", "foreman/T-0001")
            self.assertEqual(self.admit(rows, linked), [(rows[0].id, self.git("rev-parse", "HEAD")), (rows[1].id, first)])
            one.assert_not_called()

    def test_admission_keeps_missing_packed_and_corrupt_refs_distinct(self):
        rows = self.lanes_at(3)
        head = self.git("rev-parse", "HEAD")
        self.git("branch", "-D", "foreman/T-0002")
        self.assertEqual(self.admit(rows), [(rows[0].id, head), (rows[2].id, head)])
        self.git("pack-refs", "--all")
        self.assertEqual(self.admit(rows), [(rows[0].id, head), (rows[2].id, head)])
        path = os.path.join(self.repo, ".git", "refs", "heads", "foreman", rows[0].id)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb"):
            pass
        with self.assertRaisesRegex(c.PolicyError, "is corrupt"):
            self.admit(rows)

    def test_a_bad_batch_reply_never_reuses_an_individual_tip_from_a_prior_admission(self):
        rows = self.lanes_at(2)
        first = self.git("rev-parse", "HEAD")
        real = train._git

        def partial(root, *args, **kw):
            if "--revs-only" in args:
                return types.SimpleNamespace(returncode=0, stdout=(first + "\n") * 3, stderr="")
            return real(root, *args, **kw)

        with c.git_seen(), mock.patch.object(train, "_git", side_effect=partial):
            self.assertEqual(self.admit(rows), [(b.id, first) for b in rows])
            self.git("branch", "-D", "foreman/T-0001")
            self.git("commit", "--allow-empty", "-qm", "new head")
            self.git("branch", "-f", "foreman/T-0002")
            self.assertEqual(self.admit(rows), [(rows[1].id, self.git("rev-parse", "HEAD"))])

    def test_admission_falls_back_on_ambiguity_or_a_move_during_the_read(self):
        rows = self.lanes_at(2)
        first = self.git("rev-parse", "HEAD")
        self.git("commit", "--allow-empty", "-qm", "new head")
        second = self.git("rev-parse", "HEAD")
        branch = "foreman/T-0002"
        real = train._git

        def move(root, *args, **kw):
            if "--revs-only" in args:
                self.git("branch", "-f", branch)
            return real(root, *args, **kw)

        with mock.patch.object(train, "_git", side_effect=move), mock.patch.object(train, "_ref_ok", wraps=train._ref_ok) as one:
            self.assertEqual(self.admit(rows), [(rows[0].id, first), (rows[1].id, second)])
            self.assertEqual(one.call_count, 2)
        self.git("tag", branch, first)
        with mock.patch.object(train, "_ref_ok", wraps=train._ref_ok) as one:
            self.assertEqual(self.admit(rows), [(rows[0].id, first), (rows[1].id, second)])
            self.assertEqual(one.call_count, 2)

    def test_tag_never_substitutes_for_a_lane_branch(self):
        rows = self.lanes_at(2)
        original = self.git("rev-parse", "HEAD")
        self.git("commit", "--allow-empty", "-qm", "unrelated tag target")
        branch = "foreman/T-0002"
        self.git("tag", branch, "HEAD")
        for present in (True, False):
            if not present:
                self.git("branch", "-D", branch)
            expected = original if present else ""
            with self.subTest(present=present, lookup="batch"):
                self.assertEqual(train._land_tips(self.repo, rows), {rows[0].id: original, rows[1].id: expected})
            with self.subTest(present=present, lookup="single"):
                self.assertEqual(train._lane_tip(self.repo, rows[1], fresh=True), expected)
            with self.subTest(present=present, lookup="admission"):
                self.assertEqual(self.admit(rows[1:]), [(rows[1].id, original)] if present else [])
            with self.subTest(present=present, lookup="prefetch"), mock.patch.object(c, "find_brief", return_value=rows[1]), \
                    mock.patch.object(train, "start_prefetch") as start:
                train._prefetch_next(None, self.repo, original, [rows[1].id], False)
                self.assertEqual(start.call_args.args[3], [(rows[1], original)] if present else [])

    def test_one_read_for_the_named_train_and_no_reuse_when_the_next_pass_moves(self):
        rows = self.lanes_at(24)
        self.git("branch", "-m", "foreman/T-0009", "foreman/feature9")
        rows[8].meta["lane_branch"] = "foreman/feature9"
        first = self.git("rev-parse", "HEAD")
        with c.git_seen(), mock.patch.object(train, "_git", wraps=train._git) as calls:
            self.assertEqual(train._land_tips(self.repo, iter(rows)), {b.id: first for b in rows})
            self.assertEqual(calls.call_count, 1)
            self.git("commit", "--allow-empty", "-qm", "second")
            self.git("branch", "-f", "foreman/T-0007")
            moved = self.git("rev-parse", "HEAD")
            self.assertNotEqual(moved, first)
            current = train._land_tips(self.repo, rows)
            self.assertEqual(current.pop("T-0007"), moved)
            self.assertEqual(set(current.values()), {first})
            self.assertEqual(calls.call_count, 2)

    def test_a_missing_middle_branch_never_shifts_a_later_answer(self):
        rows = self.lanes_at(3)
        self.git("branch", "-D", "foreman/T-0002")
        self.git("commit", "--allow-empty", "-qm", "third")
        self.git("branch", "-f", "foreman/T-0003")
        got = train._land_tips(self.repo, rows)
        self.assertEqual(got, {b.id: train._lane_tip(self.repo, b, fresh=True) for b in rows})
        self.assertEqual(got["T-0002"], "")
        self.assertNotEqual(got["T-0001"], got["T-0003"])
        rows[1].meta["lane_branch"] = "main"
        self.assertEqual(train._land_tips(self.repo, rows)["T-0002"], self.git("rev-parse", "main"))

    def test_partial_diagnostic_and_malformed_replies_fall_back_to_individual_reads(self):
        rows = self.lanes_at(2)
        want = {b.id: self.git("rev-parse", "HEAD") for b in rows}
        answer = ("a" * 40 + "\n") * 2
        for rc, out, err in ((1, answer, ""), (0, answer, "ambiguous"), (0, "bad\n" * 2, ""), (0, answer[:41], "")):
            real = train._git

            def read(root, *args, **kw):
                if "--revs-only" in args:
                    return types.SimpleNamespace(returncode=rc, stdout=out, stderr=err)
                return real(root, *args, **kw)

            with self.subTest(rc=rc, err=err, out=out), mock.patch.object(train, "_git", side_effect=read):
                self.assertEqual(train._land_tips(self.repo, rows), want)


class SuccessorCase(LandCase):
    def setUp(self):
        super().setUp()
        os.environ.pop("FOREMAN_NO_BACKGROUND", None)  # SampoTestCase restores it; a test that wants none sets it
        self.p = c.find_project(self.repo)

    def run_land(self, accepted, awaiting, restart=False, land_args=None, env=None, check_raises=None):
        """cmd_land with the land itself stubbed: `_land_report` says whether the land restarted on new code, the lane
        check reads `awaiting` (ids) and the briefs carry the accepted_at of each lane in `accepted`. Returns the spawn
        mock and cmd_land's result."""
        briefs = [types.SimpleNamespace(id=tid, meta={"accepted_at": at}, status="active") for tid, at in accepted.items()]

        def report(p, a, main, t_land, succ=None):
            if succ is not None:
                succ["restart"] = restart
            return "report"

        check = mock.patch.object(lanes, "awaiting_merge", return_value=awaiting)
        if check_raises:
            check = mock.patch.object(lanes, "awaiting_merge", side_effect=check_raises)
        with mock.patch.object(train, "_land_report", side_effect=report), \
                mock.patch.object(train.c, "load_briefs", return_value=briefs), \
                mock.patch.object(cli, "need_brief", return_value=None), \
                mock.patch.object(train, "spawn_land", return_value=(4242, "land.log")) as spawn, \
                check, mock.patch.dict(os.environ, env or {}):
            got = train.cmd_land(self.p, land_args or args(), self.repo)
        return spawn, got

    def test_a_lane_accepted_after_the_land_began_and_still_awaiting_a_merge_starts_one_successor(self):
        spawn, got = self.run_land({"T-1": LATE}, ["T-1"])
        self.assertEqual(got, "report", "the land's own report is returned unchanged")
        spawn.assert_called_once()

    def test_two_accepts_of_one_second_fall_on_their_own_side_of_a_lands_start(self):  # T-13915, T-8068
        began = 1_800_000_000.5
        briefs = [types.SimpleNamespace(id=tid, meta={"accepted_at": str(at)}, status="active")
                  for tid, at in (("T-1", began - 0.3), ("T-2", began + 0.3))]
        with mock.patch.object(lanes, "awaiting_merge", return_value=["T-1", "T-2"]), \
                mock.patch.object(train.c, "load_briefs", return_value=briefs), \
                mock.patch.object(train, "spawn_land", return_value=(4242, "land.log")), \
                contextlib.redirect_stderr(io.StringIO()) as said:
            train._successor(self.p, self.repo, began, args(), {"restart": False})
        self.assertIn("for T-2: accepted after", said.getvalue(), "T-1 was the first land's own input")

    def test_named_merged_snapshots_read_only_the_listed_tasks_even_after_an_arrival(self):
        # T-13533: closed tasks can still owe their commit. Filtering to open briefs would also be wrong.
        folder = os.path.join(self.p.dir, "tasks")
        os.makedirs(folder, exist_ok=True)

        def add(tid):
            path = os.path.join(folder, f"{tid}-sample.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"---\nid: {tid}\nstatus: done\n---\n# Example\n")
            return path

        one = add("T-310")
        add("T-311")
        selection = {"T-310", "T-312"}
        history = types.SimpleNamespace(landed={}, undone=set())
        with (mock.patch.object(lanes, "_trunk_merges", return_value=history),
              mock.patch.object(c, "_read_brief", wraps=c._read_brief) as read,
              mock.patch.object(train, "_commit_pending", return_value=False) as pending):
            self.assertEqual(train._merged_lanes(self.p, self.repo, only=selection), ([], [], []))
            other = add("T-312")
            self.assertEqual(train._merged_lanes(self.p, self.repo, only=selection), ([], [], []))
        self.assertEqual([a.args[0].id for a in pending.call_args_list], ["T-310", "T-310", "T-312"])
        self.assertCountEqual([a.args[0] for a in read.call_args_list], [one, one, other])

    def test_named_keep_does_not_load_unrelated_tasks_and_preserves_listing_order(self):
        folder = os.path.join(self.p.dir, "tasks")
        os.makedirs(folder, exist_ok=True)
        for tid in ("T-32", "T-314", "T-33"):
            with open(os.path.join(folder, f"{tid}-sample.md"), "w", encoding="utf-8") as f:
                f.write(f"---\nid: {tid}\nstatus: active\n---\n# Example\n")
        with (mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as full,
              mock.patch.object(lanes, "awaiting_merge", return_value=[]) as ready):
            train._keep_seen(self.p, only=["T-32", "T-314", "T-32"])
            self.assertEqual([b.id for b in ready.call_args.args[1]], ["T-314", "T-32"])
            full.assert_not_called()
            train._keep_seen(self.p)
            full.assert_called_once_with(self.p)
            self.assertIn("T-33", [b.id for b in ready.call_args.args[1]])

    def test_named_keep_does_not_retry_because_an_unrelated_lane_or_priority_stays_ready(self):
        from sampo import hitl
        other = types.SimpleNamespace(id="T-2", meta={})
        train.first_ids(self.p, ["T-2"])
        probes = []

        def ready(p, rows, **kwargs):
            probes.append([b.id for b in rows])
            return list(probes[-1])

        with (mock.patch.object(c, "load_briefs", return_value=[other]),
              mock.patch.object(lanes, "awaiting_merge", side_effect=ready),
              mock.patch.object(hitl, "land_scope", return_value={"T-1"}),
              mock.patch.object(train, "_land_report"),
              mock.patch.object(train, "_successor"),
              mock.patch.object(train, "_keep_stop", return_value="paused") as stop):
            train._land_keep_loop(self.p, args(keep=True, id="T-1"), self.repo, None)
        self.assertFalse(stop.call_args.args[4], "no pending work in this selection")
        self.assertEqual(stop.call_args.args[1], set())
        self.assertEqual(probes, [[], []])
        self.assertEqual(train.first_ids(self.p, peek=True), ["T-2"])

    def test_keep_looks_again_for_an_answer_only_while_a_held_lane_could_land(self):
        """What awaits a merge before the pass, for its gate and after it; whether the wait then asks for a pass by itself. A lane
        that waits for a lease is not among those that await a merge (lanes.awaiting_merge)."""
        from sampo import hitl
        for name, looks, again in (("held, and it waits for the answer", (["T-1"], ["T-1"], ["T-1"]), True),
                                   ("held, and it came during the look", ([], ["T-1"], ["T-1"]), True),
                                   ("held, and it waits for a lease now", (["T-1"], ["T-1"], []), False),
                                   ("held, and it is not ready any more", ([], ["T-1"], []), False),
                                   ("one waits for a lease, one for the answer", (["T-1", "T-2"], ["T-1", "T-2"], ["T-2"]), True)):
            with (self.subTest(name), mock.patch.object(c, "load_briefs", return_value=[]),
                  mock.patch.object(lanes, "awaiting_merge", side_effect=[list(x) for x in looks]),
                  mock.patch.object(hitl, "land_scope", return_value=set()),
                  mock.patch.object(hitl, "extend_land_scope", return_value="the land stage asks"),
                  mock.patch.object(train, "_land_report"), mock.patch.object(train, "_successor"),
                  mock.patch.object(train, "_keep_stop", return_value="paused") as stop):
                train._land_keep_loop(self.p, args(keep=True), self.repo, None)
                self.assertIs(stop.call_args.args[4], again)

    def test_named_idle_wait_ignores_other_priorities_and_wakes_for_its_own(self):
        train.first_ids(self.p, ["T-2"])

        def wake(*_):
            train.first_ids(self.p, ["T-1"])
            return True

        with (mock.patch.object(train, "paused_stop", return_value=""),
              mock.patch.object(c, "panicked", return_value=False),
              mock.patch.object(c, "load_briefs", return_value=[]),
              mock.patch.object(c, "wait_watch", side_effect=wake) as wait):
            self.assertEqual(train._keep_stop(self.p, set(), None, 30.0, only={"T-1"}), "")
        wait.assert_called_once()
        self.assertEqual(train.first_ids(self.p, peek=True), ["T-2", "T-1"])

    def test_named_land_passes_only_the_late_accept_to_a_new_gate(self):
        spawn, _ = self.run_land({"T-1": OLD, "T-2": LATE, "T-3": OLD}, ["T-2", "T-3"],
                                 land_args=args(id="T-1", gate_ids=["T-1"]))
        spawn.assert_called_once_with(self.p, self.repo, ["T-2"], approved=False)

    def test_no_successor_when_the_only_awaiting_lane_was_accepted_before_the_land(self):
        spawn, _ = self.run_land({"T-1": OLD}, ["T-1"])
        spawn.assert_not_called()

    def test_no_successor_when_no_lane_waits_for_a_merge(self):
        spawn, _ = self.run_land({"T-1": LATE}, [])
        spawn.assert_not_called()

    def test_no_successor_under_foreman_no_background(self):
        spawn, _ = self.run_land({"T-1": LATE}, ["T-1"], env={"FOREMAN_NO_BACKGROUND": "1"})
        spawn.assert_not_called()

    def test_no_successor_when_the_land_restarts_on_new_code(self):
        spawn, _ = self.run_land({"T-1": LATE}, ["T-1"], restart=True)
        spawn.assert_not_called()

    def test_no_successor_for_a_first_run(self):
        with mock.patch.object(train, "first_ids", return_value=[]):
            spawn, _ = self.run_land({"T-1": LATE}, ["T-1"], land_args=args(first="T-9"))
        spawn.assert_not_called()

    def test_an_unreadable_accepted_at_hides_only_its_own_lane(self):
        spawn, _ = self.run_land({"T-1": "soon", "T-2": LATE}, ["T-1", "T-2"])
        spawn.assert_called_once()

    def test_a_failing_successor_check_never_fails_the_land(self):
        spawn, got = self.run_land({"T-1": LATE}, None, check_raises=RuntimeError("boom"))
        self.assertEqual(got, "report", "the land still returns its report")
        spawn.assert_not_called()

    def test_the_successor_is_not_refused_by_a_land_lock_adopted_from_a_restart(self):
        # a restart's exec hands this process the land lock; no block drops it, so it is still held when the successor runs
        brief = types.SimpleNamespace(id="T-1", meta={"accepted_at": LATE}, status="active")
        seen = {}

        def spawn(p, main, extra=(), **kw):  # T-13430: approved= is the successor's gated lanes (or False)
            seen["landing"] = train.landing(p)  # what spawn_land's own check reads
            return (4242, "land.log")

        train._take_land_lock(self.p)
        try:
            with mock.patch.object(train, "spawn_land", side_effect=spawn), \
                    mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]), \
                    mock.patch.object(train.c, "load_briefs", return_value=[brief]):
                train._successor(self.p, self.repo, 0.0, args(), {"restart": False})
        finally:
            train._drop_land()
        self.assertEqual(seen, {"landing": False}, "the successor starts once the adopted lock is released")

    def test_a_successor_check_whose_pause_read_raises_is_said_not_raised(self):
        # the environment, panic and pause reads sit inside the guarded block: a corrupt meta.json never escapes the land
        with mock.patch.object(train.c, "panicked", side_effect=RuntimeError("meta.json unreadable")), \
                mock.patch.object(train, "spawn_land") as spawn:
            train._successor(self.p, self.repo, 0.0, args(), {"restart": False})
        spawn.assert_not_called()

    def test_a_keep_land_that_stops_with_a_late_lane_starts_one_successor(self):
        from sampo import hitl
        # The real keep cycle extends a process-wide scope. Isolate this synthetic T-1 from the next land.
        previous = hitl.land_scope()
        brief = types.SimpleNamespace(id="T-1", meta={"accepted_at": LATE}, status="active")
        with mock.patch.dict(os.environ, {"FOREMAN_LAND_KEEP_POLL_S": "0.05"}), \
                mock.patch.object(train, "_keep_seen", return_value=set()), \
                mock.patch.object(train, "_keep_stop", side_effect=["until 18:00 reached"]), \
                mock.patch.object(train, "_land_report", return_value="report"), \
                mock.patch.object(lanes, "awaiting_merge", return_value=["T-1"]), \
                mock.patch.object(train.c, "load_briefs", return_value=[brief]), \
                mock.patch.object(train, "spawn_land", return_value=(4242, "land.log")) as spawn:
            with mock.patch.object(hitl, "_LAND_SCOPE", None):
                train._land_keep_loop(self.p, args(keep=True), self.repo, None)
        self.assertEqual(hitl.land_scope(), previous)
        spawn.assert_called_once()


if __name__ == "__main__":
    unittest.main()
