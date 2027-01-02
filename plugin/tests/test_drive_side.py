"""T-1176: the drive's side-task offer never hands a builder lane work a builder can't do (a brainstorm, a release),
and a task whose gates run in the background (meta gates_running with a live pid) is in progress, not a side task."""
import json
import os
import subprocess
import time
from unittest import mock

from test_hooks import HookCase, parse

from sampo import core as c


class LaneHeld(HookCase):
    """T-1469: with every queued task held by a builder lane, the drive said 'fm focus T-x' each Stop, which fm focus
    refuses ('held by lane'); a lane's task is running work, said once."""

    def stop(self):
        return self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "Waiting on the builders.",
                                  "session_id": "sess-1"}).stdout

    def test_a_task_a_lane_holds_is_not_offered_to_focus(self):
        self.fm("init")
        self.fm("autonomy", "full")
        tid = self.task("Lane work", focus=False)
        from sampo import cli
        cli.mutate(self.project(), tid, lambda x: x.meta.__setitem__("builder", c.now()), "lane_builder", {})
        first = self.stop()
        self.assertNotIn(f"fm focus {tid}", first)
        self.assertIn(tid, first)
        self.assertNotIn(tid, self.stop(), "said once, not on every Stop")

    def test_fm_next_skips_a_task_a_lane_holds(self):
        # T-1478: the Stop note's trailing "Next: T-x: fm focus T-x" (fm next) still named a lane's task
        self.fm("init")
        held = self.task("Lane work", focus=False)
        free = self.task("Free work", focus=False)
        from sampo import cli
        cli.mutate(self.project(), held, lambda x: x.meta.__setitem__("builder", c.now()), "lane_builder", {})
        out = self.fm("next").stdout
        self.assertNotIn(f"fm focus {held}", out)
        self.assertIn(free, out)


    def test_a_task_waiting_on_an_open_dependency_is_not_offered(self):
        # T-1708: T-1637 depends on T-1636, which a lane held; the Stop drive and fm next named T-1637 every Stop
        self.fm("init")
        self.fm("autonomy", "full")
        dep = self.task("Lane work", focus=False)
        waits = self.task("Waits on it", focus=False)
        free = self.task("Free work", focus=False)
        self.fm("task", "set", waits, f"depends_on=[{dep}]")
        from sampo import cli
        cli.mutate(self.project(), dep, lambda x: x.meta.__setitem__("builder", c.now()), "lane_builder", {})
        out = self.stop()
        self.assertNotIn(f"fm focus {waits}", out)
        self.assertIn(free, out)
        self.assertNotIn(f"fm focus {waits}", self.fm("next").stdout)


class DriveSide(HookCase):
    def stop(self, msg):
        return self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": "sess-1"})

    def reasons(self, n=3):
        self.hook("SubagentStart", {"agent_id": "a1", "agent_type": "sampo:reviewer"})
        return [self.stop("Waiting for the review.").stdout for _ in range(n)]

    def offered(self, n=3):
        return " ".join(self.reasons(n))

    def test_research_and_release_get_no_lane(self):
        self.fm("init")
        research = self.task("Brainstorm ideas", type_="RESEARCH", focus=False)
        release = self.task("Release v2.0", focus=False)
        self.task("Current work")
        text = self.offered()
        self.assertIn(research, text)
        self.assertIn(release, text)
        self.assertNotIn("fm lane brief", text)

    def test_live_gate_run_is_not_offered_but_a_dead_one_is(self):
        self.fm("init")
        busy = self.task("Gates running", focus=False)
        self.task("Current work")
        p = self.project()
        c.update_meta(p, gates_running={"task": busy, "pid": os.getpid(), "at": c.now()})
        self.assertNotIn(f"Start {busy}", self.offered())
        done = subprocess.Popen(["true"])
        done.wait()
        c.update_meta(p, gates_running={"task": busy, "pid": done.pid, "at": c.now()})
        self.assertIn(f"Start {busy}", self.offered())

    def test_a_task_waiting_on_an_open_task_that_is_not_active_is_not_offered(self):
        # T-1899: T-1898 depended on T-1877 (queued, not active) and was offered as side work on every Stop
        self.fm("init")
        dep = self.task("First in the chain", focus=False)
        waits = self.task("Waits on it", focus=False)
        self.fm("task", "set", waits, f"depends_on=[{dep}]")
        self.task("Current work")
        text = self.offered()
        self.assertIn(f"Start {dep}", text)
        self.assertNotIn(f"Start {waits}", text)


class EconomyOffer(HookCase):  # T-2495: past 80% weekly (economy mode) a side task is main-thread prep, never a lane
    stop, reasons, offered = DriveSide.stop, DriveSide.reasons, DriveSide.offered  # its helpers, not its tests

    def usage(self, pct):
        import json
        import time
        d = os.path.join(self.home, "state", "sessions")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "snap.json"), "w") as f:  # a day left in the week: on pace, so side work is offered
            json.dump({"rate_limits": {"seven_day": {"used_percentage": pct, "resets_at": time.time() + 86400}}}, f)

    def test_past_80_percent_weekly_the_offer_drafts_in_the_scratchpad_instead_of_a_builder_lane(self):
        self.fm("init")
        side = self.task("Fix the parser", focus=False)
        self.task("Current work")
        self.usage(85)
        text = self.offered()
        self.assertIn(side, text)
        self.assertNotIn("fm lane brief", text)
        self.assertIn("scratchpad", text)

    def test_under_80_percent_the_builder_lane_offer_stays(self):
        self.fm("init")
        side = self.task("Fix the parser", focus=False)
        self.task("Current work")
        self.usage(40)
        self.assertIn(f"sampo lane brief {side}", self.offered())


class CantMove(HookCase):  # T-13507: the drive's side offer never names a task that can't move (its lane is on trunk, or its close runs)
    stop, reasons, offered = DriveSide.stop, DriveSide.reasons, DriveSide.offered

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = self.project()

    def queued(self, title, status="planned", **meta):
        """A queued task with the given brief meta (its lane, its review's tip, its land's stamp, its status)."""
        tid = self.task(title, focus=False)
        b = c.find_brief(self.p, tid)
        b.meta["status"] = status
        b.meta.update(meta)
        c.save_brief(self.p, b)
        return tid

    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def head(self):
        return self.git("rev-parse", "HEAD")

    def test_a_task_whose_lane_is_stamped_merged_is_not_offered(self):
        # T-12137, T-12261: the land merged the lane; the task stays active and waits for a hand close nobody runs
        merged = self.queued("Merged lane", lane_stop="merged 2026-12-10T07:10:12Z")
        free = self.task("Free work", focus=False)
        text = self.offered()
        self.assertIn(f"Start {free}", text, "control: the drive offers a free task")
        self.assertNotIn(f"Start {merged}", text)

    def test_a_task_whose_reviewed_tip_is_on_trunk_with_no_branch_is_not_offered(self):
        # T-12311: the lane's branch is gone, its reviewed tip is trunk's HEAD: the work is on trunk
        merged = self.queued("Reviewed and merged", reviewed_tip=self.head())
        free = self.task("Free work", focus=False)
        text = self.offered()
        self.assertIn(f"Start {free}", text, "control: the drive offers a free task")
        self.assertNotIn(f"Start {merged}", text)

    def test_a_lane_that_moved_past_its_reviewed_tip_is_still_offered(self):
        # new commits on the lane's branch that trunk lacks: the lane still has work, so it can move
        tid = self.queued("Lane with new work", reviewed_tip=self.head())
        ahead = subprocess.run(["git", "-C", self.repo, "commit-tree", self.head() + "^{tree}", "-p", self.head(),
                                "-m", "lane work"], check=True, capture_output=True, text=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "branch", f"foreman/{tid}", ahead], check=True, capture_output=True)
        self.assertIn(f"Start {tid}", self.offered())

    def test_a_fresh_lane_with_no_review_is_still_offered(self):
        # a fresh lane's branch sits at its base, which trunk holds too: no review means no merge
        tid = self.queued("Fresh lane")
        subprocess.run(["git", "-C", self.repo, "branch", f"foreman/{tid}", self.head()], check=True, capture_output=True)
        self.assertIn(f"Start {tid}", self.offered())

    def test_a_task_whose_close_is_running_is_not_offered(self):
        # T-10924: a live `sampo task finish` holds a closing marker for the task (its pid is alive)
        closing = self.queued("Closing now")
        free = self.task("Free work", focus=False)
        c.update_meta(self.p, closing={str(os.getpid()): {"task": closing, "pid": os.getpid(), "root": self.p.root,
                                                          "at": c.now()}})
        text = self.offered()
        self.assertIn(f"Start {free}", text, "control: the drive offers a free task")
        self.assertNotIn(f"Start {closing}", text)

    def test_a_close_marker_whose_finish_died_does_not_hold_the_task(self):
        dead = subprocess.Popen(["true"])
        dead.wait()
        tid = self.queued("Close died")
        c.update_meta(self.p, closing={str(dead.pid): {"task": tid, "pid": dead.pid, "root": self.p.root,
                                                       "at": c.now()}})
        self.assertIn(f"Start {tid}", self.offered())

    def commit(self, subject):
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", subject], check=True,
                       capture_output=True)

    def test_a_task_whose_commits_are_on_trunk_with_no_lane_branch_is_not_offered(self):
        # T-12429 and its kin: the batch merged, the lane branch was deleted, the task waits for a close, not work
        named = self.queued("Merged in a batch")  # no lane meta, no branch: only trunk's subject names it
        free = self.task("Free work", focus=False)
        self.commit(f"{named}: merged batch commit")
        text = self.offered()
        self.assertIn(f"Start {free}", text, "control: the drive offers a free task")
        self.assertNotIn(f"Start {named}", text)

    def test_a_named_task_with_a_part_still_missing_is_offered_until_its_own_merge(self):  # T-15430
        tid = self.queued("Merged in a batch, but not all of it")
        self.commit(f"{tid}: merged batch commit")
        self.assertNotIn(f"Start {tid}", self.offered())
        self.assertIn(f"{tid} unblocked: planned.", self.fm("task", "unblock", tid, "--missing", "the second half, in a.py").stdout)
        self.assertIn("still missing: the second half, in a.py", c.find_brief(self.p, tid).section("Log"))
        self.assertIn(f"Start {tid}", self.offered())
        b = c.find_brief(self.p, tid)
        self.assertTrue(c.part_left(b))
        b.meta["lane_stop"] = "merged 2026-12-28T10:00:00Z"
        self.assertFalse(c.part_left(b), "its own merge ends that")

    def test_a_named_task_whose_branch_has_work_past_trunk_is_still_offered(self):
        # a reopened task: trunk holds an earlier batch's commit, and its live branch has commits trunk lacks
        tid = self.queued("Reopened with new work")
        self.commit(f"{tid}: earlier batch")
        ahead = subprocess.run(["git", "-C", self.repo, "commit-tree", self.head() + "^{tree}", "-p", self.head(),
                                "-m", "new work"], check=True, capture_output=True, text=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "branch", f"foreman/{tid}", ahead], check=True, capture_output=True)
        self.assertIn(f"Start {tid}", self.offered())

    def test_a_recorded_lane_or_kept_branch_takes_precedence_over_the_default(self):
        from sampo import hooks
        for key in ("lane_branch", "kept_branch"):
            branch = "worktree-agent-" + key
            tid = self.queued("More work " + key, **{key: branch})
            self.commit(f"{tid}: merged first part")
            ahead = self.git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "later edit")
            self.git("branch", branch, ahead)
            self.git("branch", f"foreman/{tid}", "HEAD")
            self.git("pack-refs", "--all")
            b = c.find_brief(self.p, tid)
            b.meta["reviewed_tip"] = self.head()
            self.assertFalse(hooks._on_trunk(self.p, b), key)
            self.assertEqual(hooks._waiting_close(self.p, {"queue": [{"id": tid}]}, [b], {tid}), [], key)
        self.assertIn("Start T-", self.offered())

    def test_absent_is_cheap_but_an_unreadable_branch_is_never_considered_absent(self):
        from unittest import mock
        from sampo import hooks
        b = c.find_brief(self.p, self.queued("Missing", reviewed_tip=self.head()))
        with mock.patch.object(c, "_git", side_effect=AssertionError("unexpected git process")):
            self.assertEqual(hooks._drive_lane_tip(self.p, b), "")
            with mock.patch.object(c, "packed_refs", side_effect=PermissionError()):
                self.assertIsNone(hooks._drive_lane_tip(self.p, b))
            for invalid in ("--output=file", "x/../../HEAD", "branch~1", ["bad"]):
                b.meta["lane_branch"] = invalid
                self.assertIsNone(hooks._drive_lane_tip(self.p, b))

    def test_a_git_read_failure_cannot_certify_a_landing(self):
        from unittest import mock
        from sampo import hooks
        tid = self.queued("Review recorded", reviewed_tip=self.head())
        self.git("branch", f"foreman/{tid}", "HEAD")
        b = c.find_brief(self.p, tid)
        git = c._git

        def failed(root, *args, **kw):
            if args[0] == "rev-parse":
                return subprocess.CompletedProcess(args, 124, "", "timeout") if kw.get("proc") else ""
            return git(root, *args, **kw)
        with mock.patch.object(c, "_git", failed):
            self.assertFalse(hooks._on_trunk(self.p, b))
            self.assertEqual(hooks._waiting_close(self.p, {"queue": [{"id": tid}]}, [b], {tid}), [])

    def test_a_task_named_on_trunk_is_said_once_as_waiting_for_a_close(self):
        named = self.queued("Merged in a batch")
        self.commit(f"{named}: merged batch commit")
        text = self.offered(3)
        self.assertEqual(text.count("lane land --merged"), 1, "said once, not on every Stop")
        self.assertIn(named, text)

    def test_a_merged_task_ahead_of_a_free_one_is_not_the_drive_pick(self):
        # T-13507: with no background job the primary pick (not the side offer) must skip a task trunk already holds
        merged = self.queued("Merged lane ahead", lane_stop="merged 2026-12-10T07:10:12Z")
        free = self.queued("Free work behind")
        text = DriveSide.stop(self, "Done with the last task.").stdout
        self.assertIn(free, text, "control: the drive picks the free task")
        self.assertNotIn(merged, text)

    def test_a_merged_task_alone_is_said_as_waiting_for_a_close_not_picked(self):
        merged = self.queued("Merged lane alone", lane_stop="merged 2026-12-10T07:10:12Z")
        text = DriveSide.stop(self, "Done with the last task.").stdout
        self.assertNotIn(f"{merged} is next", text)
        self.assertNotIn(f"Start {merged}", text)
        self.assertIn("lane land --merged", text, "the existing close notice names it")

    def test_the_drive_discards_old_hints_and_recognizes_batch_and_hand_merges(self):
        from sampo import hooks
        self.commit("T-6781 notes about a task")
        self.commit("Merge foreman/T-6782")
        self.commit("Merge branch 'foreman/T-6783' into foreman/T-6782")
        with open(os.path.join(self.p.dir, hooks._TRUNK_NAMED_FILE), "w", encoding="utf-8") as f:
            json.dump({"head": self.head(), "ids": ["T-6781"]}, f)
        self.assertEqual(hooks._trunk_named(self.p), {"T-6782", "T-6783"})
        self.assertEqual(hooks._trunk_named(self.p), {"T-6782", "T-6783"})

    def test_the_drive_forgets_a_reverted_landing_until_explicitly_restored(self):
        from sampo import hooks
        tid = self.queued("Ready again")
        self.commit(f"Merge {tid}: first landing")
        self.assertIn(tid, hooks._trunk_named(self.p))
        self.commit(f'Revert "Merge {tid}: first landing"')
        self.assertNotIn(tid, hooks._trunk_named(self.p))
        self.assertIn(f"Start {tid}", self.offered())
        self.commit(f"{tid}: preparatory work")
        self.assertNotIn(tid, hooks._trunk_named(self.p))
        self.commit(f"Merge {tid}: corrected landing")
        self.assertIn(tid, hooks._trunk_named(self.p))

    def test_the_trunk_named_set_refreshes_when_trunk_moves(self):
        from sampo import hooks
        first = self.queued("First batch")
        second = self.queued("Second batch")
        self.commit(f"{first}: batch one")
        self.assertIn(first, hooks._trunk_named(self.p))
        self.assertNotIn(second, hooks._trunk_named(self.p))
        self.commit(f"{second}: batch two")
        self.assertIn(second, hooks._trunk_named(self.p), "a moved trunk head is read again, not kept")

    def test_a_waiting_close_is_not_named_while_a_land_holds_the_land_lock(self):
        # The general land lock has a live holder stamp. A bare flock can also be an idle probe.
        tid = self.queued("Waits for its close")
        self.commit(f"{tid}: merged batch commit")
        with c.lock(os.path.join(self.p.dir, "land")):
            text = self.offered(3)
        self.assertNotIn("waiting for a close", text, "a land runs: no line tells the lead to start a close")
        self.assertNotIn('"decision": "block"', text, "the Stop is not blocked for it")
        self.assertIn(tid, self.offered(1), "the land ended: the waiting set is named once it can be closed")

    def test_waiting_for_postmerge_is_still_one_land(self):
        from sampo import train
        tid = self.queued("Landing waits on verification")
        self.commit(f"{tid}: merged batch commit")
        with c.lock(os.path.join(self.p.dir, train.MERGED_LOCK)):
            self.assertNotIn("waiting for a close", self.offered(3))
        self.assertIn(tid, self.offered(1))

    def test_an_unrecordable_stop_and_an_empty_git_read_preserve_the_episode(self):
        from sampo import hooks
        state = {"close_named": ["T-1"]}
        queue = [{"id": "T-1"}, {"id": "T-2"}]
        self.assertEqual(hooks._close_notice(self.p, state, queue, ["T-2"], saved=False), [])
        self.assertEqual(hooks._close_notice(self.p, state, queue, [], saved=True), [])
        self.assertEqual(hooks._close_notice(self.p, state, queue, ["T-1", "T-2"], saved=True), ["T-2"])
        self.assertEqual(hooks._close_notice(self.p, state, [], [], saved=True), [])
        self.assertEqual(hooks._close_notice(self.p, state, queue, ["T-1"], saved=True), ["T-1"])

    def test_a_shrinking_waiting_set_is_not_named_again_but_a_new_id_is(self):
        # T-13653: a close pass closes one task at a time, so the set shrinks; a shrunk set is no news, a new id is
        first = self.queued("First batch")
        second = self.queued("Second batch")
        self.commit(f"{first}: batch one")
        self.commit(f"{second}: batch two")
        self.assertIn("waiting for a close", self.offered(1))
        b = c.find_brief(self.p, first)
        b.meta["status"] = "done"  # the close pass closed it
        c.save_brief(self.p, b)
        self.assertNotIn("waiting for a close", self.offered(3), "the set shrank: nothing new to say")
        third = self.queued("Third batch")
        self.commit(f"{third}: batch three")
        self.assertIn(third, self.offered(1), "a task not named before is named")

    def revisions_git_was_asked(self, fn):
        """Run fn with c._git recording its argv: (args, result) for each call, git itself still runs."""
        from unittest import mock
        seen, real = [], c._git

        def record(root, *args, **kw):
            seen.append(args)
            return real(root, *args, **kw)
        with mock.patch.object(c, "_git", side_effect=record):
            out = fn()
        return seen, out

    def test_a_ref_file_holding_an_option_is_no_revision(self):
        # T-13646: a ref file's text is a revision only when it is a full sha. "--output=PATH" as git log's option makes
        # git write PATH, so neither the ref read nor the git call may take it
        from sampo import hooks
        victim = os.path.join(self.tmp, "victim.out")
        ref_file = os.path.join(self.repo, ".git", subprocess.run(["git", "-C", self.repo, "symbolic-ref", "HEAD"],
                                check=True, capture_output=True, text=True).stdout.strip())
        with open(ref_file, encoding="utf-8") as f:
            real_ref = f.read()
        with open(ref_file, "w", encoding="utf-8") as f:
            f.write(f"--output={victim}\n")
        try:
            self.assertIsNone(hooks._head_sha(self.p.root), "a non-sha ref file is not read as the head")
            seen, _ = self.revisions_git_was_asked(lambda: hooks._trunk_named(self.p))
        finally:
            with open(ref_file, "w", encoding="utf-8") as f:
                f.write(real_ref)
        self.assertFalse(os.path.exists(victim), "git log was never handed the option (it would have written the file)")
        self.assertFalse(any(str(a).startswith("--output") for args in seen for a in args), seen)

    def test_a_packed_ref_holding_an_option_is_no_head(self):
        from sampo import hooks
        ref_file = subprocess.run(["git", "-C", self.repo, "symbolic-ref", "HEAD"], check=True, capture_output=True,
                                  text=True).stdout.strip()
        loose = os.path.join(self.repo, ".git", ref_file)
        os.remove(loose)
        with open(os.path.join(self.repo, ".git", "packed-refs"), "w", encoding="utf-8") as f:
            f.write(f"--output={self.tmp}/victim.out {ref_file}\n")
        self.assertIsNone(hooks._head_sha(self.p.root), "a packed-refs value that is not a sha is no head")

    def test_a_cached_head_holding_an_option_is_no_revision(self):
        # the cache file's "head" (the old trunk sha) is a revision too: a value that is no sha is never passed to git
        from sampo import hooks
        victim = os.path.join(self.tmp, "victim.out")
        self.commit("T-1: a trunk commit")
        with open(os.path.join(self.p.dir, hooks._TRUNK_NAMED_FILE), "w", encoding="utf-8") as f:
            json.dump({"head": f"--output={victim}", "ids": ["T-9"]}, f)
        seen, ids = self.revisions_git_was_asked(lambda: hooks._trunk_named(self.p))
        self.assertFalse(os.path.exists(victim))
        self.assertFalse(any(str(a).startswith("--output") for args in seen for a in args), seen)
        self.assertIn("T-1", ids, "the full read still names trunk's tasks")

    def test_a_reviewed_tip_holding_an_option_is_not_on_trunk(self):
        # the merge-base test reads the brief's reviewed_tip: an option string there is no tip, and git is not asked
        victim = os.path.join(self.tmp, "victim.out")
        from sampo import hooks
        tid = self.queued("Reviewed tip option", reviewed_tip=f"--output={victim}")
        seen, on_trunk = self.revisions_git_was_asked(lambda: hooks._on_trunk(self.p, c.find_brief(self.p, tid)))
        self.assertFalse(on_trunk)
        self.assertFalse(os.path.exists(victim))
        self.assertFalse(any(str(a).startswith("--output") for args in seen for a in args), seen)

    def test_the_trunk_reads_pass_end_of_options_before_their_revisions(self):
        # defence in depth: a valid sha still runs the same two git calls, each with --end-of-options before revisions
        from sampo import hooks
        first = self.queued("First batch")
        self.commit(f"{first}: batch one")
        hooks._trunk_named(self.p)
        self.commit("T-5: batch two")
        seen, ids = self.revisions_git_was_asked(lambda: hooks._trunk_named(self.p))
        self.assertEqual([args[0] for args in seen], ["merge-base", "log"], "the incremental read: no extra git call")
        for args in seen:
            self.assertIn("--end-of-options", args, args)
            self.assertLess(args.index("--end-of-options"), len(args) - 1, "a revision follows it")
        self.assertIn("T-5", ids)

    def test_the_lane_and_repo_head_readers_take_a_full_sha_only(self):
        # the sweep: _lane_head (a lane's HEAD file) and core._git_head read the same kind of file raw, as a revision
        from sampo import hooks
        lane = os.path.join(self.tmp, "lane")
        os.makedirs(os.path.join(lane, ".git"))
        with open(os.path.join(lane, ".git", "HEAD"), "w", encoding="utf-8") as f:
            f.write(f"--output={self.tmp}/victim.out\n")
        self.assertEqual(hooks._lane_head(lane), "", "a detached HEAD that is no sha is unreadable")
        self.assertIsNone(c._git_head(lane), "the same read in core is no sha either")
        good = "ab" * 20
        with open(os.path.join(lane, ".git", "HEAD"), "w", encoding="utf-8") as f:
            f.write(good + "\n")
        self.assertEqual(hooks._lane_head(lane), good, "a sha is still read")
        self.assertEqual(c._git_head(lane), good)


class ClaudeCodeVersion(HookCase):
    """T-14170: below Claude Code 2.1.339 a Stop can carry an earlier turn's reply: no phrase is trusted, and the start says so."""

    def test_an_old_claude_code_leaves_the_push_cap_alone_to_end_the_drive(self):
        from sampo import hooks
        self.fm("init")
        p, tid = self.project(), self.task("Promise work", focus=False)
        b, pl = c.find_brief(p, tid), {"session_id": "s", "last_assistant_message": "ALL-GREEN."}
        b.meta.update(drive_promise="ALL-GREEN", drive_cap="2")
        for version, ends in (((2, 1, 338), False), ((), False), ((2, 1, 339), True)):
            with mock.patch.object(hooks, "_cc_version", return_value=version):
                self.assertEqual(hooks._drive_ended(p, b, pl, {}, True), ends, version)
                self.assertTrue(hooks._drive_ended(p, b, pl, {"pushes": {tid: 2}}, True), "the cap does everywhere")

    def test_the_start_names_an_upgrade_only_below_that_version_and_starts_no_process(self):
        from sampo import hooks
        folder = os.path.join(self.tmp, "versions")
        os.makedirs(folder)
        with mock.patch.object(hooks.subprocess, "run", side_effect=AssertionError("no process at a session's start")):
            for name, says in (("2.1.338", "2.1.338 is older than 2.1.339: an upgrade is due"), ("2.1.339", ""), ("claude", "")):
                path = os.path.join(folder, name)
                with open(path, "w"):
                    pass
                with mock.patch.object(hooks.shutil, "which", return_value=path):
                    note = hooks._cc_old_note()
                    self.assertTrue(says in note if says else note == "", (name, note))
            known, week = os.path.join(c.state_dir(), "claude-version"), time.time() - 7 * 86400  # an npm install's `claude`
            c.write_atomic(known, "2.1.300\n")
            os.utime(known, (week, week))
            with mock.patch.object(hooks.shutil, "which", return_value=path):
                self.assertEqual(hooks._cc_old_note(), "", "the program is newer than what was read")
                os.utime(path, (week - 60, week - 60))
                self.assertIn("2.1.300 is older", hooks._cc_old_note())


class CompletionPromise(HookCase):
    """T-8914: a task's completion phrase (drive_promise) or push cap (drive_cap) ends its drive pushes; the task's log, a
    drive_stop event and the screen say which."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("autonomy", "full")
        known = os.path.join(self.home, "state", "claude-version")  # (a machine with no claude: the version is as last read)
        with open(known, "w") as f:
            f.write("2.1.354\n")

    def stop(self, msg):
        return parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": "sess-1"})) or {}

    def field(self, tid, **meta):
        from sampo import cli
        cli.mutate(self.project(), tid, lambda x: x.meta.update(meta), "task_set", {})

    def pushes(self, msg="Still working."):  # a tool run since is work on the task, so the same push may come again (T-3539)
        self.read_a_file()
        return self.stop(msg)

    def stops(self):
        return [e["reason"] for e in self.events() if e.get("kind") == "drive_stop"]

    def test_completion_promise_stops_the_drive(self):
        tid = self.task("Promise work")
        self.field(tid, drive_promise="ALL-GREEN")
        first = self.pushes("Still fixing the failing test.")
        self.assertEqual(first.get("decision"), "block", first)
        self.assertIn('say "ALL-GREEN"', first["reason"])
        for not_yet in ("It is not ALL-GREEN.", 'I will say "ALL-GREEN" at the end.', "Then `ALL-GREEN` follows."):
            self.assertEqual(self.pushes(not_yet).get("decision"), "block", not_yet)
        done = self.pushes("The suite is ALL-GREEN.")
        self.assertIsNone(done.get("decision"), done)
        self.assertIn(f'the drive stopped on {tid}: completion promise "ALL-GREEN"', done["systemMessage"])
        self.assertIn('drive stopped: completion promise "ALL-GREEN"', self.fm("task", "show", tid, "--full").stdout)
        self.assertIsNone(self.pushes("I looked at the logs once more.").get("decision"), "it stays stopped")
        self.assertEqual(self.stops(), ['completion promise "ALL-GREEN"'], "said once")

    def test_completion_promise_cap_stops_the_drive_until_it_is_raised(self):
        tid = self.task("Capped work")
        self.field(tid, drive_cap="2")
        self.assertEqual([self.pushes().get("decision") for _ in range(4)], ["block", "block", None, None])
        self.assertEqual(self.stops(), ["iteration cap 2"])
        self.field(tid, drive_cap="3")
        self.assertEqual([self.pushes().get("decision") for _ in range(2)], ["block", None])
        self.assertEqual(self.stops(), ["iteration cap 2", "iteration cap 3"])

    def test_a_task_with_neither_field_is_pushed_as_before(self):
        self.task("Plain work")
        self.assertEqual([self.pushes("ALL-GREEN").get("decision") for _ in range(4)], ["block"] * 4)
        self.assertEqual(self.stops(), [])

    def test_the_friction_digest_counts_the_stops(self):  # T-12356
        tid = self.task("Capped work")
        self.field(tid, drive_cap="1")
        self.pushes()
        self.pushes()
        self.assertIn("1× the drive stopped at a task's completion phrase or push cap", self.fm("friction").stdout)
