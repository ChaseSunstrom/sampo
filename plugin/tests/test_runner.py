"""T-6880 and T-7137: the queue runner's planning pass hands its verify commands to the builder it starts, and the resumed
builder clears the park reason the runner resumed it for, so a later pass or prompt cannot carry it.

  python3 plugin/tests/run.py test_runner -k plan_verify_wired
  python3 plugin/tests/run.py test_runner -k resume_why_cleared
"""
import contextlib
import fcntl
import io
import json
import os
import re
import subprocess
import tempfile
import threading
import types
import unittest
from unittest import mock

from helpers import PLUGIN, SampoTestCase, unfenced_path

from sampo import cli
from sampo import core as c
from sampo import serve as sserve
from sampo import train


class RunnerBrief(SampoTestCase):
    repo_seed = ("seed", (("src/app.py", "x = 1\n"),))

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def task(self, title="tidy the app"):
        return self.fm_json("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works", "--step", "fix it")["id"]

    def set_meta(self, tid, **meta):
        cli.mutate(self.p, tid, lambda x: [x.meta.__setitem__(k, v) for k, v in meta.items()], None)


class PlanVerifyWired(RunnerBrief):
    def test_plan_verify_wired_into_the_builder_prompt(self):  # T-6880: the planning pass's commands reach the builder
        tid = self.task()
        self.set_meta(tid, plan_verify=["python3 -m unittest test_app", "python3 -m unittest test_other"])
        prompt = sserve._prompt(self.p, c.find_brief(self.p, tid))
        self.assertIn("The planning pass's verify commands for this task: python3 -m unittest test_app; "
                      "python3 -m unittest test_other.", prompt)

    def test_no_plan_verify_no_sentence(self):
        tid = self.task()
        self.assertNotIn("planning pass's verify commands", sserve._prompt(self.p, c.find_brief(self.p, tid)))

    def test_plan_verify_quotes_are_one_line(self):  # the commands are task data: no quote or backtick reaches the argv prompt
        tid = self.task()
        self.set_meta(tid, plan_verify=["echo \"hi\" `id`; rm -rf x"])
        prompt = sserve._prompt(self.p, c.find_brief(self.p, tid))
        line = prompt.split("verify commands for this task: ", 1)[1].split(" Autonomy is full", 1)[0]
        for bad in ('"', "`"):
            self.assertNotIn(bad, line)
        self.assertIn("rm -rf x", line)

    def test_lookup_when_checks_cannot_fit_preserves_data_boundaries(self):
        tid = self.task()
        original = 'python3 -m unittest test_a -k "first  second"'
        self.set_meta(tid, plan_verify=[original, "check --password " + "v" * 100,
                                        "oversize " + "x" * 500, "more-checks"],
                      verify_gaps=["old --password " + "v" * 100])
        prompt = sserve._prompt(self.p, c.find_brief(self.p, tid))
        self.assertNotIn("v" * 10, prompt)
        self.assertNotIn("oversize", prompt)
        self.assertNotIn(" -k  first", prompt)
        self.assertIn("display only", prompt)
        for name in ("plan_verify", "verify_gaps"):
            self.assertIn(name, prompt)
        self.assertIn(f"sampo task show {tid} --section plan_verify", prompt)
        data = self.fm_json("task", "show", tid, "--section", "plan_verify")
        self.assertEqual(data["text"].splitlines()[0], original)
        self.assertNotIn("v" * 10, data["text"])

    def test_neither_prompt_nor_section_suggests_malformed_or_multiline_commands(self):
        tid = self.task()
        self.set_meta(tid, plan_verify=["broken 'filter", "multi\nline", "good check"])
        prompt = sserve._prompt(self.p, c.find_brief(self.p, tid))
        data = self.fm_json("task", "show", tid, "--section", "plan_verify")
        for text in (prompt, data["text"]):
            self.assertIn("good check", text)
            self.assertNotIn("broken", text)
            self.assertNotIn("multi", text)
        self.assertIn("withheld", data["text"])

    def test_long_command_and_missing_commands_never_suggest_a_prefix(self):
        tid = self.task()
        self.set_meta(tid, plan_verify=["missingargument " + "x" * 500, None, "", "check ok", "check ok"])
        prompt = sserve._prompt(self.p, c.find_brief(self.p, tid))
        self.assertNotIn("missingargument", prompt)
        self.assertEqual(prompt.count("check ok"), 1)
        self.assertIn("--section plan_verify", prompt)


class ResumeWhyCleared(RunnerBrief):
    def test_resume_why_cleared_once_the_resumed_builder_starts(self):  # T-7137
        tid = self.task()
        self.set_meta(tid, run_kept="/tmp/lane-one", resume_why="the pilot's findings: fix the test")
        # the builder that starts reads the park reason ...
        self.assertIn("because the pilot's findings: fix the test", sserve._prompt(self.p, c.find_brief(self.p, tid)))
        # ... and the runner clears it, so no later pass or prompt carries it
        b = c.find_brief(self.p, tid)
        with c.lock(self.p.dir), mock.patch.object(sserve, "_launch_session") as launch:
            self.assertIs(sserve._launch_lane_session(self.p, b, b, []), launch.return_value)
        self.assertFalse(c.find_brief(self.p, tid).meta.get("resume_why"))
        self.assertNotIn("took this lane back", sserve._prompt(self.p, c.find_brief(self.p, tid)))

    def test_a_busy_lock_keeps_the_reason_for_the_next_start(self):
        tid = self.task()
        self.set_meta(tid, run_kept="/tmp/lane-one", resume_why="the pilot's findings: fix the test")
        b = c.find_brief(self.p, tid)
        with c.lock(self.p.dir), mock.patch.object(sserve, "_launch_session", side_effect=c.LockTimeout("busy")):
            with self.assertRaises(c.LockTimeout):
                sserve._launch_lane_session(self.p, b, b, [])
        self.assertEqual(c.find_brief(self.p, tid).meta.get("resume_why"), "the pilot's findings: fix the test")

    def test_a_new_note_defers_the_old_prompt_and_stays_on_disk(self):
        tid = self.task()
        before = c.find_brief(self.p, tid)
        self.set_meta(tid, resume_why="new note")
        with c.lock(self.p.dir), mock.patch.object(sserve, "_launch_session") as launch:
            self.assertIsNone(sserve._launch_lane_session(self.p, before, c.find_brief(self.p, tid), []))
            launch.assert_not_called()
        self.assertEqual(c.find_brief(self.p, tid).meta["resume_why"], "new note")

    def test_a_failed_ack_still_returns_the_live_child_without_printing_the_note(self):
        tid = self.task()
        self.set_meta(tid, resume_timeout=True)
        b = c.find_brief(self.p, tid)
        with (c.lock(self.p.dir), mock.patch.object(sserve, "_launch_session") as launch,
              mock.patch.object(c, "save_brief", side_effect=OSError("sensitive")),
              mock.patch("sys.stderr") as err):
            self.assertIs(sserve._launch_lane_session(self.p, b, b, []), launch.return_value)
            launch.assert_called_once()
            self.assertIn("OSError", str(err.write.call_args_list))
            self.assertNotIn("sensitive", str(err.write.call_args_list))
        self.assertTrue(c.find_brief(self.p, tid).meta["resume_timeout"])


class MergedHandClose(RunnerBrief):
    """T-9304: a queued task whose own merge is on trunk is never the runner's head, and the idle tally names it."""

    def merged_task(self, title):
        tid = self.task(title)
        self.set_meta(tid, scope=["src/app.py"])
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty",
                        "-m", f"Merge {tid}: {title}"], check=True, capture_output=True)
        return tid

    def test_a_hand_merge_or_batch_member_waits_for_the_sweep_without_inventing_a_retry(self):
        hand = self.task("hand merge")
        batch = self.task("batch member")
        other = self.task("next work")
        for tid, subject in ((hand, f"Merge {hand} (manual landing)"),
                             (batch, f"Merge branch 'foreman/{batch}' into foreman/T-99999")):
            self.set_meta(tid, scope=[f"src/{tid}.py"])
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", subject], check=True)
        self.set_meta(other, scope=["src/other.py"])
        with mock.patch.object(sserve, "_retry_merged_closes") as retry:
            got = sserve._next_runnable(self.p, set(), set(), retry=True)
        self.assertEqual(got.id, other)
        self.assertFalse(retry.call_args.args[1], "only the landing sweep can settle the extra forms")
        self.assertEqual(sserve._merged_queued(self.p, c.load_briefs(self.p)), {hand, batch})
        self.assertIn("merged on trunk: hand close", sserve._held_back(self.p, set(), []))
        self.assertEqual(c.find_brief(self.p, hand).status, "planned")

    def test_sampo_next_steps_over_a_merge_that_left_no_stamp_and_comes_back_after_a_revert(self):  # T-14057 (T-10082)
        landed, other = self.merged_task("landed by hand"), self.task("next work")
        self.set_meta(landed, lane_branch=f"foreman/{landed}", priority="urgent")

        def named():
            out = self.fm("next").stdout
            return [t for t in (landed, other) if t in out.split("\n")[0]], out
        first, out = named()
        self.assertEqual(first[-1:], [other], out)
        self.assertIn(f"{landed} open after a recorded merge", out, "the landed one is named as waiting for its close")
        self.assertNotIn("lane_stop", c.find_brief(self.p, landed).meta, "a read: the brief is left as it was")
        merge = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m",
                        f'Revert "Merge {landed}: landed by hand"\n\nThis reverts commit {merge}.'], check=True)
        first, out = named()
        self.assertEqual(first, [landed], out)

    def test_a_branch_past_its_hand_merge_is_still_work(self):
        tid = self.task()
        self.set_meta(tid, scope=["src/app.py"])
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", f"Merge foreman/{tid}"], check=True)
        new = subprocess.check_output(["git", "-C", self.repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD",
                                       "-m", "next change"], text=True).strip()
        subprocess.run(["git", "-C", self.repo, "branch", f"foreman/{tid}", new], check=True)
        self.assertEqual(sserve._next_runnable(self.p, set(), set()).id, tid)
        with mock.patch.object(train, "_laneless_on_trunk", return_value=None):
            self.assertIsNone(sserve._next_runnable(self.p, set(), set()))

    def test_the_runner_passes_over_a_task_merged_on_trunk(self):
        merged = self.merged_task("already merged")
        open_ = self.task("really open")
        self.set_meta(open_, scope=["src/app.py"])
        got = sserve._next_runnable(self.p, set(), set())
        self.assertNotEqual(got and got.id, merged, "a merged task never heads the queue")
        self.assertEqual(got and got.id, open_, "the next open task is taken instead")

    def test_a_replaced_fix_is_never_cleared_by_an_old_release(self):
        waiting, old, new = self.task("waiting"), self.task("old"), self.task("new")
        self.set_meta(waiting, close_waits_on=old)
        mutate = cli.mutate

        def change_first(*a, **kw):
            mutate(self.p, waiting, lambda b: b.meta.update(close_waits_on=new), None)
            return mutate(*a, **kw)

        with mock.patch.object(cli, "mutate", side_effect=change_first):
            self.assertFalse(train._fix_released(self.p, self.repo, waiting, landed=[old]))
        self.assertEqual(c.find_brief(self.p, waiting).meta["close_waits_on"], new)
        self.assertFalse(c.ledger_events(self.p, ["close_queued_again"]))

    def test_pending_fix_does_not_take_the_only_background_close_slot(self):
        waiting, ready, fix = self.merged_task("waiting"), self.merged_task("ready"), self.task("fix")
        self.set_meta(waiting, close_waits_on=fix)
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            self.assertEqual(sserve._next_retry(self.p, [waiting, ready]), ready)
            self.set_meta(fix, status="done")
            self.assertEqual(sserve._next_retry(self.p, [waiting]), waiting)
        with mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_close_now(self.p, self.repo, [waiting])
            self.assertEqual(close.call_args.args[2], [waiting])
        self.assertNotIn("close_waits_on", c.find_brief(self.p, waiting).meta)
        self.assertEqual(c.find_brief(self.p, waiting).status, "planned")

    def test_unchanged_laneless_refusal_yields_the_slot_until_the_brief_changes(self):
        held, ready = self.merged_task("missing close field"), self.merged_task("checked and ready")
        self.set_meta(held, status="active", hand_close=c.now())
        b = c.find_brief(self.p, held)
        b.append_log(train._refusal_record("missing acceptance proof", b, ""))
        c.save_brief(self.p, b)
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            self.assertEqual(sserve._next_retry(self.p, [held, ready]), ready)
            self.assertIsNone(sserve._next_retry(self.p, [held]))
            b.add_ac("a new check is present", "test -s src/app.py")
            c.save_brief(self.p, b)
            self.assertEqual(sserve._next_retry(self.p, [held]), held)
        self.assertEqual(c.find_brief(self.p, held).status, "active")

    def test_unchanged_lane_refusal_yields_the_slot_until_its_actual_tip_changes(self):
        held, ready = self.merged_task("already refused"), self.merged_task("ready")
        self.set_meta(held, lane=self.repo)
        b, tip = train._retry_snapshot(self.p, held)
        b.append_log(train._refusal_record("missing acceptance proof", b, tip))
        c.save_brief(self.p, b)
        with mock.patch.dict(sserve._close_tried, {}, clear=True), c.git_seen():
            self.assertEqual(c._git(self.repo, "rev-parse", "--short", "HEAD").strip(), tip)
            self.assertEqual(sserve._next_retry(self.p, [held, ready]), ready)
            self.assertIsNone(sserve._next_retry(self.p, [held]))
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", "new work"], check=True)
            self.assertEqual(sserve._next_retry(self.p, [held]), held)

    def test_unreadable_lane_does_not_consume_a_retry_or_inherit_its_parent_tip(self):
        held, ready = self.merged_task("missing checkout"), self.merged_task("ready")
        folder = os.path.join(self.repo, "leftover")
        os.mkdir(folder)
        self.set_meta(held, lane=folder)
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            self.assertEqual(sserve._next_retry(self.p, [held, ready]), ready)
            self.set_meta(held, lane=self.repo)
            with mock.patch.object(c, "_git", side_effect=AssertionError("no previous refusal: avoid a Git probe")):
                self.assertEqual(sserve._next_retry(self.p, [held]), held)

    def test_released_fix_may_clear_an_old_refusal(self):
        held, fix = self.merged_task("waiting for the fix"), self.task("correct the shared check")
        self.set_meta(held, close_waits_on=fix)
        b = c.find_brief(self.p, held)
        b.append_log(train._refusal_record("needs the fix", b, ""))
        c.save_brief(self.p, b)
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            self.assertIsNone(sserve._next_retry(self.p, [held]))
            self.set_meta(fix, status="done")
            self.assertEqual(sserve._next_retry(self.p, [held]), held)

    def test_a_claimed_or_no_longer_runnable_task_does_not_take_the_close_slot(self):
        busy, stopped, ready = self.merged_task("in progress"), self.merged_task("blocked"), self.merged_task("ready")
        self.set_meta(stopped, status="blocked")
        claim = os.path.join(self.p.dir, "closing", str(c.id_num(busy)))
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            with c.lock(claim):
                self.assertEqual(sserve._next_retry(self.p, [busy, stopped, ready]), ready)
            self.assertEqual(sserve._next_retry(self.p, [busy]), busy)
            self.assertIsNone(sserve._next_retry(self.p, [stopped, "T-900001"]))
        self.assertEqual(c.find_brief(self.p, stopped).status, "blocked")

    def test_a_slow_dependency_read_cannot_starve_the_next_candidate(self):
        waiting, ready, fix = self.task("waiting"), self.task("ready"), self.task("fix")
        self.set_meta(waiting, close_waits_on=fix)
        with mock.patch.dict(sserve._close_tried, {}, clear=True), mock.patch.object(sserve, "time") as clock:
            clock.monotonic.side_effect = [100, 100, 101, 102, 102, 103]
            self.assertIsNone(sserve._next_retry(self.p, [waiting, ready]))
            self.assertEqual(sserve._next_retry(self.p, [waiting, ready]), ready)

    def test_a_pending_fix_on_trunk_needs_no_second_landing(self):
        waiting, fix = self.merged_task("waiting"), self.merged_task("fix")
        self.set_meta(waiting, close_waits_on=fix)
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            self.assertEqual(sserve._next_retry(self.p, [waiting, fix]), waiting)
        with mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_close_now(self.p, self.repo, [waiting])
            self.assertEqual(close.call_args.args[2], [waiting])
        self.assertNotIn("close_waits_on", c.find_brief(self.p, waiting).meta)
        self.assertEqual(c.find_brief(self.p, waiting).status, "planned")

    def test_a_wait_added_after_selection_is_rechecked_under_the_land_lock(self):
        waiting, fix = self.merged_task("waiting"), self.task("fix")
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            self.assertEqual(sserve._next_retry(self.p, [waiting]), waiting)
        self.set_meta(waiting, close_waits_on=fix)
        with mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_close_now(self.p, self.repo, [waiting])
            close.assert_not_called()
        self.assertEqual(c.find_brief(self.p, waiting).meta["close_waits_on"], fix)

    def test_the_runner_retries_a_merged_tasks_close_once_per_interval(self):  # T-11405
        """A merged task the land left for a hand close gets the runner's close again on a pass, at most once per
        RETRY_CLOSE_S: the pick still passes over it, and a busy lock or a refusal is not an error for the run."""
        merged = self.merged_task("merged, close refused")
        open_ = self.task("really open")
        self.set_meta(open_, scope=["src/app.py"])
        sserve._close_tried.clear()
        with mock.patch("sampo.train.close_landed", return_value=([], [(merged, "no close fields")])) as close:
            got = sserve._next_runnable(self.p, set(), set(), retry=True)
            self.assertEqual(got and got.id, open_, "the merged task is still passed over")
            self.assertEqual(close.call_args.args[2], [merged], "the runner asks for its close once")
            sserve._next_runnable(self.p, set(), set(), retry=True)
            self.assertEqual(close.call_count, 1, "not again within RETRY_CLOSE_S")
        sserve._close_tried.clear()
        with mock.patch("sampo.train.close_landed", side_effect=c.LockTimeout("busy")) as close:
            got = sserve._next_runnable(self.p, set(), set(), retry=True)  # a busy lock: the pass goes on
            self.assertEqual(got and got.id, open_)
            self.assertEqual(close.call_count, 1)

    def test_held_fields_yield_the_close_slot_until_evidence_changes(self):
        a, b = self.merged_task("waiting"), self.merged_task("free")
        for _ in range(3):
            train._field_attempt(self.p, c.find_brief(self.p, a), "", False, record=True)
        with mock.patch.dict(sserve._close_tried, {}, clear=True), \
                mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_merged_closes(self.p, [a, b])
            self.assertEqual(close.call_args.args[2], [b])
            self.assertIn(a, sserve._close_tried)
            sserve._close_tried.clear()
            sserve._retry_merged_closes(self.p, [a])
            close.assert_called_once()
            cli.mutate(self.p, a, lambda x: x.set_section("Close fields", "CHANGELOG: Repair the count."), None)
            sserve._close_tried.clear()
            sserve._retry_merged_closes(self.p, [a])
            self.assertEqual(close.call_args.args[2], [a])

    def test_missing_audit_yields_the_only_retry_slot_until_a_review_arrives(self):
        held, ready = self.merged_task("review needed"), self.merged_task("next task")
        b = c.find_brief(self.p, held)
        why, _ = train._audit_gate(b, 0, "")
        with mock.patch.object(train, "_run_audit_prep", return_value="prepared") as prep:
            for _ in range(train.AUDIT_PREP_AT):
                self.assertFalse(train.retry_fields_held(self.p, held), "selection cannot consume an attempt")
                train._audit_refused(self.p, b, why)
            prep.assert_called_once()
        cli.mutate(self.p, held, lambda x: x.append_log("still waiting"), None)
        with mock.patch.dict(sserve._close_tried, {}, clear=True), \
                mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_merged_closes(self.p, [held, ready])
            self.assertEqual(close.call_args.args[2], [ready])
            sserve._retry_close_now(self.p, self.repo, [held])  # a selection made before the last refusal
            close.assert_called_once()
            cli.mutate(self.p, held, lambda x: x.add_audit("intent", "read diff", "changes needed"), None)
            sserve._close_tried.clear()
            self.assertEqual(sserve._next_retry(self.p, [held, ready]), held)
        # A new audit permits a retry only. The normal close still checks its verdict.
        why, _ = train._audit_gate(c.find_brief(self.p, held), 0, "")
        self.assertIn("asks for changes", why)
        self.assertEqual(c.find_brief(self.p, held).status, "planned")

    def test_missing_audit_hold_is_bound_to_the_actual_lane_revision(self):
        tid = self.merged_task("review needed")
        self.set_meta(tid, lane=self.repo)
        b, tip = train._retry_snapshot(self.p, tid)
        why, _ = train._audit_gate(b, 0, tip)
        for _ in range(train.AUDIT_PREP_AT):
            train._audit_attempt(self.p, b, "close:audit", why, tip)
        with c.git_seen():
            self.assertTrue(train.retry_fields_held(self.p, tid))
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m", "changed tip"], check=True)
            self.assertFalse(train.retry_fields_held(self.p, tid))

    def test_a_busy_retry_worker_does_not_block_the_picker_or_consume_another_slot(self):
        from sampo import handclose
        a, b = self.merged_task("first"), self.merged_task("second")
        open_ = self.task("ready for a builder")
        self.set_meta(open_, scope=["src/other.py"])
        started, finish = threading.Event(), threading.Event()

        def wait(*args, **kwargs):
            started.set()
            finish.wait(5)
            return 0

        with mock.patch.dict(os.environ), mock.patch.dict(sserve._close_tried, {}, clear=True), \
                mock.patch.object(handclose, "_run_closer", side_effect=wait) as worker, \
                mock.patch.object(train, "close_landed", return_value=([], [])) as sync:
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            try:
                got = sserve._next_runnable(self.p, set(), set(), retry=True)
                self.assertEqual(got.id, open_)
                sync.assert_not_called()
                self.assertTrue(started.wait(2))
                self.assertTrue(sserve._close_workers[self.p.dir].is_alive())
                self.assertEqual(len(sserve._close_tried), 1)
                sserve._retry_merged_closes(self.p, [a, b])
                self.assertEqual(len(sserve._close_tried), 1, "the busy slot cannot delay another candidate")
                worker.assert_called_once()
                self.assertIn("-I", worker.call_args.args[0])
                self.assertEqual(worker.call_args.args[1], self.repo)
            finally:
                finish.set()
                if started.is_set():
                    sserve._close_workers[self.p.dir].join(5)
            self.assertFalse(sserve._close_workers[self.p.dir].is_alive())

    def test_an_existing_merged_sweep_owns_the_close_slot(self):
        tid = self.merged_task("waiting")
        with mock.patch.object(train, "merged_landing", return_value=True), \
                mock.patch.dict(sserve._close_tried, {}, clear=True), \
                mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_merged_closes(self.p, [tid])
            close.assert_not_called()
            self.assertNotIn(tid, sserve._close_tried)

    def test_a_timed_out_worker_releases_the_slot_and_records_no_completion(self):
        import sys
        from sampo import handclose
        tid = self.merged_task("long check")
        argv = [sys.executable, "-I", "-c", "import time; time.sleep(15)"]
        with mock.patch.dict(os.environ), mock.patch.dict(sserve._close_tried, {}, clear=True), \
                mock.patch.object(handclose, "VERB_WAIT", 0.2), mock.patch.object(sserve, "_retry_argv", return_value=argv):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)
            sserve._retry_merged_closes(self.p, [tid])
            worker = sserve._close_workers[self.p.dir]
            worker.join(5)
            self.assertFalse(worker.is_alive())
        events = c.ledger_events(self.p, ["retry_close_ended"])
        self.assertEqual([(e["task"], e["data"]["exit"]) for e in events], [(tid, 124)])
        self.assertEqual(c.find_brief(self.p, tid).status, "planned")

    def test_three_worker_timeouts_survive_a_runner_restart_and_only_hold_that_task(self):
        from sampo import handclose
        stuck = self.merged_task("hung checks")
        ready = self.merged_task("good checks")
        with mock.patch.object(handclose, "_run_closer", return_value=124):
            for _ in range(3):
                sserve._watch_retry(self.p, self.repo, stuck)
        with mock.patch.dict(sserve._close_tried, {}, clear=True):
            self.assertEqual(sserve._next_retry(self.p, [stuck, ready]), ready)
        events = c.ledger_events(self.p, ["retry_close_stalled"])
        self.assertEqual([(e["task"], e["data"]["exit"]) for e in events], [(stuck, 124)])
        self.assertTrue(train.retry_fields_held(self.p, stuck))
        cli.mutate(self.p, stuck, lambda b: b.append_log("still waiting"), None)
        self.assertTrue(train.retry_fields_held(self.p, stuck))
        cli.mutate(self.p, stuck, lambda b: b.set_section("Close fields", "LESSON: Changed after review."), None)
        self.assertFalse(train.retry_fields_held(self.p, stuck))
        self.assertEqual(c.find_brief(self.p, stuck).status, "planned")

    def test_a_different_worker_error_or_normal_return_starts_a_fresh_timeout_budget(self):
        from sampo import handclose
        tid = self.merged_task("occasionally slow")
        with mock.patch.object(handclose, "_run_closer", side_effect=[124, 124, 127, 124, 124, 0, 124, 124, 124]):
            for step in range(9):
                self.assertFalse(train.retry_fields_held(self.p, tid), step)
                sserve._watch_retry(self.p, self.repo, tid)
        self.assertTrue(train.retry_fields_held(self.p, tid))

    def test_a_new_backlog_sweep_has_priority_over_a_single_retry(self):
        self.merged_task("one less worker")
        with mock.patch.object(sserve, "_start_close_land", return_value=True), \
                mock.patch.object(sserve, "_retry_merged_closes") as retry:
            sserve._next_runnable(self.p, set(), set(), retry=True)
        retry.assert_not_called()

    def test_a_retry_child_checks_the_project_and_current_trunk_before_acting(self):
        tid = self.merged_task("first landing")
        with mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            self.assertNotEqual(sserve._retry_child(self.p.dir + "-other", tid, self.repo), 0)
            close.assert_not_called()
            self.assertEqual(sserve._retry_child(self.p.dir, tid, self.repo), 0)
            self.assertEqual(close.call_args.args[2], [tid])
            self.assertFalse(close.call_args.kwargs["draft"])
            close.reset_mock()
            subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m",
                            f'Revert "Merge {tid}: first landing"'], check=True)
            self.assertEqual(sserve._retry_child(self.p.dir, tid, self.repo), 0)
            close.assert_not_called()

    def test_a_retry_child_can_start_in_an_isolated_interpreter(self):
        tid = self.task("still unmerged")
        argv = sserve._retry_argv(self.p, tid)
        env = c.env_without_sessions(os.environ)
        result = subprocess.run(argv, cwd=self.repo, capture_output=True, text=True, timeout=15, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(c.find_brief(self.p, tid).status, "planned")

    def test_a_retry_rechecks_the_merge_after_taking_the_land_lock(self):
        tid = self.merged_task("later reverted")
        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m",
                        f'Revert "Merge {tid}: later reverted"'], check=True)
        with mock.patch.dict(sserve._close_tried, {}, clear=True), \
                mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_merged_closes(self.p, [tid])
        close.assert_not_called()

    def test_retry_checks_one_task_under_its_claim_without_holding_up_other_lands(self):
        tid = self.merged_task("ready for checks")
        claim = os.path.join(self.p.dir, "closing", str(c.id_num(tid)), ".lock")
        observed = []

        def check(p, main, task, *args, **kw):
            observed.append((task, bool(train._LAND), c.lock_held(claim), kw["draft"]))
            return "acceptance still fails", ""

        with mock.patch.object(train, "_close", side_effect=check):
            sserve._retry_close_now(self.p, self.repo, [tid])
        self.assertEqual(observed, [(tid, False, True, False)])
        self.assertEqual(c.find_brief(self.p, tid).status, "planned")

    def test_direct_retry_cannot_start_without_the_checkout_snapshot_or_with_drafting(self):
        tid = self.merged_task("must recheck")
        with mock.patch.object(train, "_land_prerun") as prepare, mock.patch.object(train, "_close") as finish:
            for draft, sweep in ((False, None), (False, {}), (True, {tid: ""})):
                with self.subTest(draft=draft, sweep=sweep), self.assertRaises(c.PolicyError):
                    train.close_landed(self.p, self.repo, [tid], draft=draft, sweep=sweep, direct_retry=True)
            prepare.assert_not_called()
            finish.assert_not_called()

    def test_retry_rechecks_retained_laneless_worktree_before_the_actual_close(self):
        tid = self.merged_task("kept checkout")
        path = os.path.join(self.tmp, "retained")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "foreman/" + tid, path], check=True)
        note = os.path.join(path, "unfinished")
        with open(note, "w") as f:
            f.write("local changes\n")
        with mock.patch.object(train, "_close", return_value=("unexpected", "")) as close:
            sserve._retry_close_now(self.p, self.repo, [tid])
            close.assert_not_called()
        self.assertTrue(os.path.isfile(note))
        self.assertEqual(c.find_brief(self.p, tid).status, "planned")

    def test_retry_cannot_consume_a_changed_task_or_a_reverted_landing_after_selection(self):
        for case in ("blocked", "new hold", "reverted", "replacement hand merge", "paused"):
            tid = self.merged_task("ready")

            def between(*args):
                if case == "blocked":
                    self.set_meta(tid, status="blocked")
                elif case == "new hold":
                    self.set_meta(tid, close_waits_on="T-4444")
                elif case == "paused":
                    pause.return_value = "paused"
                else:
                    subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m",
                                    f'Revert "Merge {tid}: ready"'], check=True)
                    if case == "replacement hand merge":
                        subprocess.run(["git", "-C", self.repo, "commit", "-q", "--allow-empty", "-m",
                                        f"Merge {tid} (hand merge)"], check=True)

            with self.subTest(case=case), mock.patch.object(train, "_land_prerun", side_effect=between) as select, \
                    mock.patch.object(train, "paused_stop", return_value="") as pause, \
                    mock.patch.object(train, "_close", return_value=("unexpected", "")) as close:
                sserve._retry_close_now(self.p, self.repo, [tid])
                select.assert_called_once()
                close.assert_not_called()
                self.assertNotIn(c.find_brief(self.p, tid).status, c.CLOSED)

    def test_a_kept_branch_ahead_of_the_merge_never_gets_a_retry_close(self):
        tid = self.merged_task("earlier change")
        new = subprocess.check_output(["git", "-C", self.repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD",
                                       "-m", "follow-up"], text=True).strip()
        subprocess.run(["git", "-C", self.repo, "branch", f"foreman/{tid}", new], check=True)
        with mock.patch.dict(sserve._close_tried, {}, clear=True), \
                mock.patch.object(train, "close_landed", return_value=([], [])) as close:
            sserve._retry_merged_closes(self.p, [tid])
        close.assert_not_called()

    def test_a_git_failure_is_not_a_deleted_branch(self):
        tid = self.merged_task("work")
        b = c.find_brief(self.p, tid)
        for code in (124, 127, 128):
            with self.subTest(code=code), mock.patch.object(
                    train, "_git", return_value=subprocess.CompletedProcess([], code, "", "unreadable")):
                self.assertIsNone(train._laneless_on_trunk(self.repo, b))
        self.assertTrue(train._laneless_on_trunk(self.repo, b))
        self.assertFalse(train._laneless_on_trunk(self.repo, b, by_commit=True))

    def test_the_runner_retry_never_runs_the_paid_drafter(self):  # T-11405 review: a pass closes with draft=False
        merged = self.merged_task("merged, changelog missing")
        open_ = self.task("really open")
        self.set_meta(open_, scope=["src/app.py"])
        sserve._close_tried.clear()
        with mock.patch("sampo.train.close_landed", return_value=([], [(merged, "no close fields")])) as close:
            sserve._next_runnable(self.p, set(), set(), retry=True)
        self.assertIs(close.call_args.kwargs.get("draft"), False, "the runner's own close drafts no CHANGELOG line")

    def test_retry_after_finish_refuses_missing_lesson_without_paying_or_supplying_a_placeholder(self):
        tid = self.merged_task("Keep the review result")
        reply = (cli.LOGGED_RC, "1. lesson missing: --lesson", "")
        fields = {"changelog": "Keep the review result."}
        with mock.patch.object(train, "_audit_gate", return_value=("", [])), \
                mock.patch.object(train, "_close_record", return_value=(fields, {})), \
                mock.patch.object(train, "_settle_mechanical", return_value=([], "")), \
                mock.patch.object(train, "_sampo", return_value=reply) as finish, \
                mock.patch.object(train, "_Drafter") as writer:
            writer.return_value.return_value = "Record an actual lesson."
            for _ in range(3):
                why, line = train._close(self.p, self.repo, tid, draft=False)
                self.assertIn("lesson missing", why)
                self.assertFalse(line)
            writer.assert_not_called()
            self.assertEqual(finish.call_count, 3)
            self.assertTrue(train.retry_fields_held(self.p, tid))
            self.assertEqual(c.find_brief(self.p, tid).status, "planned")
            train._close(self.p, self.repo, tid, draft=True)
            writer.assert_called_once()
            writer.return_value.assert_called_once_with("lesson")
            self.assertEqual(finish.call_count, 5)
            self.assertFalse(train.retry_fields_held(self.p, tid), "a newly kept lesson releases the retry hold")

    def test_a_paused_project_or_a_held_land_lock_retries_no_close(self):  # T-11405 review: the land's own checks hold here too
        merged = self.merged_task("merged, project paused")
        sserve._close_tried.clear()
        with mock.patch("sampo.train.paused_stop", return_value="refused: this project is paused"), \
                mock.patch("sampo.train.close_landed", return_value=([], [])) as close:
            sserve._next_runnable(self.p, set(), set(), retry=True)
        self.assertFalse(close.called, "a pause refuses the retry's close, as it refuses the land's")
        sserve._close_tried.clear()
        with mock.patch("sampo.train._land_lock", side_effect=c.PolicyError("another land runs")), \
                mock.patch("sampo.train.close_landed", return_value=([], [])) as close:
            sserve._next_runnable(self.p, set(), set(), retry=True)
        self.assertFalse(close.called, "a land that holds the lock is not raced by the retry")

    def test_an_unreadable_trunk_retries_no_close(self):  # T-11405: an unmerged open task is never closed on a guess
        open_ = self.task("open, trunk unreadable")
        self.set_meta(open_, scope=["src/app.py"])
        sserve._close_tried.clear()
        with mock.patch("sampo.lanes._trunk_merges", side_effect=c.PolicyError("trunk unreadable")), \
                mock.patch("sampo.train.close_landed") as close:
            got = sserve._next_runnable(self.p, set(), set(), retry=True)
        self.assertFalse(close.called, "no close is run while trunk cannot be read")
        self.assertIsNone(got, "the pass heads nothing while trunk is unreadable, as before")

    def test_the_idle_tally_names_a_merged_task_as_a_hand_close(self):
        self.merged_task("already merged")
        self.assertIn("merged on trunk: hand close", sserve._held_back(self.p, set(), []))

    def test_a_fix_round_suffix_on_trunk_does_not_hold_a_queued_task(self):
        tid = self.task("fixed in a round, not merged")
        self.set_meta(tid, scope=["src/app.py"])
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty",
                        "-m", f"Fix the parser ({tid})"], check=True, capture_output=True)
        got = sserve._next_runnable(self.p, set(), set())
        self.assertEqual(got and got.id, tid, "only a Merge T-N: subject marks a merge: a (T-N) fix round does not hold it")

    def test_the_idle_tally_names_a_merged_task_left_active_as_a_hand_close(self):
        merged = self.merged_task("already merged, lane removed")
        self.set_meta(merged, status="active")  # what lanes.remove leaves for a hand close
        self.assertIn("merged on trunk: hand close", sserve._held_back(self.p, set(), []),
                      "the label is not hidden behind 'unplanned'")

    def test_a_merge_older_than_the_last_2000_subjects_still_holds_the_task(self):  # T-9304: the window read it as unmerged
        merged = self.merged_task("merged long ago")
        for i in range(2001):  # push the merge out of the last 2000 subjects
            subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty",
                            "-m", f"filler {i}"], check=True, capture_output=True)
        got = sserve._next_runnable(self.p, set(), set())
        self.assertNotEqual(got and got.id, merged, "a Merge T-N: older than the window is still on trunk")


class SessionRunnerState(RunnerBrief):
    """T-11390. One queue writer and pilot in this fixture only."""

    def setUp(self):
        super().setUp()
        self.lock = open(os.path.join(self.p.dir, "run.lock"), "a")
        self.addCleanup(self.lock.close)
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sserve._publish_run(self.p, 10, 2, 3, slots=8, free=4, tasks=["T-0003"])

    def test_session_summary_counts_every_omitted_task_for_both_worker_kinds(self):
        from sampo import recover, session
        ids = [f"T-{n:04d}" for n in range(1, 10)]
        sserve._publish_run(self.p, 12, 0, 9, slots=10, free=1, tasks=ids)
        for tid in ids[1:]:
            self.assertTrue(recover.beat(self.p, tid, "gate"))
        report = session.runner_line(self.p)
        self.assertIn("T-0006 3 left out", report)
        self.assertIn("T-0007 2 left out", report)
        self.assertNotIn("T-0008", report)

    def test_session_next_routes_a_scoped_task_once_without_taking_it_or_changing_worker_prompts(self):
        tid = self.fm_json("task", "new", "one", "--type", "FIX", "--tier", "S", "--scope", "src/app.py",
                           "--ac", "works :: true", "--step", "fix it")["id"]
        brief = c.find_brief(self.p, tid)
        self.assertIn("Leave " + tid + " queued", c._next_for(self.p, [brief])[2])
        self.assertNotIn("Leave " + tid, sserve._prompt(self.p, brief))
        self.assertNotIn("run_next", c.read_meta(self.p))
        self.assertEqual(c.find_brief(self.p, tid).status, "planned")
        for state in (dict(skipped=[tid]), dict(tasks=[tid]), dict(free=0), dict(slots=True)):
            sserve._publish_run(self.p, 10, 0, 1, **(dict(slots=2, free=1) | state))
            self.assertNotIn("Leave " + tid, c._next_for(self.p, [brief])[2])
        sserve._publish_run(self.p, 10, 0, 1, slots=2, free=1)
        with mock.patch.object(sserve, "_held", return_value=True):
            self.assertNotIn("Leave " + tid, c._next_for(self.p, [brief])[2])
        with mock.patch.object(sserve, "_on_trunk", return_value=True):
            self.assertNotIn("Leave " + tid, c._next_for(self.p, [brief])[2])
        brief.meta["status"] = "active"
        self.assertNotIn("Leave " + tid, c._next_for(self.p, [brief])[2])

    def test_a_next_line_that_routes_nothing_still_names_the_working_runner(self):  # T-11390: no free slot, still its state
        tid = self.fm_json("task", "new", "two", "--type", "FIX", "--tier", "S", "--scope", "src/app.py",
                           "--ac", "works :: true", "--step", "fix it")["id"]
        brief = c.find_brief(self.p, tid)
        sserve._publish_run(self.p, 10, 0, 1, slots=2, free=0, tasks=["T-0003"])
        got = c._next_for(self.p, [brief])[2]
        self.assertNotIn("Leave " + tid, got, "no free slot routes nothing")
        self.assertIn("(runner 0/2 free T-0003)", got)

    def test_the_session_start_and_both_status_layouts_name_active_workers(self):
        from sampo import recover
        self.assertTrue(recover.beat(self.p, "T-0005", "gate"))
        proc = self.hook("SessionStart", {"source": "startup", "session_id": "s-runner"},
                         env={"CLAUDE_ENV_FILE": os.path.join(self.tmp, "env.sh")})
        ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
        expected = "runner 4/8 free T-0003 · pilot 1 T-0005"
        self.assertIn(expected, ctx)
        for ui in (True, False):
            home = os.path.join(self.tmp, "status" + str(ui))
            os.makedirs(os.path.join(home, ".claude"))
            with open(os.path.join(home, ".claude", "settings.json"), "w") as f:
                json.dump({"enabledPlugins": {i: ui for i in c.plugin_ids("ui")}}, f)
            # a write fence on PATH starts the line in a process namespace of its own, where the pid of the runner names another process
            env = dict(os.environ, FOREMAN_HOME=self.home, HOME=home, COLUMNS="160", PATH=unfenced_path())
            env.pop("CLAUDE_CONFIG_DIR", None)
            out = subprocess.run([os.path.join(PLUGIN, "hooks", "statusline")], cwd=self.repo, timeout=10,
                                 input=json.dumps({"cwd": self.repo, "session_id": "s-runner"}),
                                 capture_output=True, text=True, env=env, check=True)
            self.assertIn(expected, re.sub(r"\x1b\[[0-9;]*m", "", out.stdout))

    def test_a_session_does_not_report_reused_processes_bad_beats_or_an_unlocked_run(self):
        from sampo import recover, session
        self.assertTrue(recover.beat(self.p, "T-0008", "accept"))
        self.assertTrue(recover.beat(self.p, "T-0009", "merge"))  # unknown phase, even with a live pid
        folder = os.path.join(self.p.dir, recover.BEAT_DIR)
        os.mkfifo(os.path.join(folder, "T-0011.json"))
        os.symlink("T-0008.json", os.path.join(folder, "T-0012.json"))
        self.assertEqual(session.runner_line(self.p), "runner 4/8 free T-0003 · pilot 1 T-0008")
        with mock.patch.object(c, "proc_ticks", return_value=c.proc_ticks(os.getpid()) + 1):
            self.assertEqual(session.runner_line(self.p), "")
        self.lock.close()
        self.assertEqual(session.runner_line(self.p), "pilot 1 T-0008")
        recover.drop_beat(self.p, "T-0008")
        self.assertEqual(session.runner_line(self.p), "")


class Unplannable(RunnerBrief):
    def test_a_captured_unplanned_task_is_refused_with_the_plan_hint(self):  # T-7962: the gate is intended, pinned here
        self.fm("capture", "a captured task")  # filed unplanned, as sampo capture files it
        b = next(x for x in c.load_briefs(self.p) if x.status == "captured")
        tid = b.id
        gap = sserve._unplannable(b, self.p)
        self.assertIn("unplanned", gap)
        self.assertIn(f"sampo task plan {tid}", gap, "a run names the planning call that comes first")


class RunAllParsedOptions(RunnerBrief):
    def test_run_all_passes_the_parsed_options_not_sys_argv(self):  # T-7601: a programmatic call keeps its own options
        import sys
        args = mock.Mock(project=None)
        with mock.patch.object(cli, "_ARGV", ["run", "--all-projects", "--wait", "5"]), \
                mock.patch.object(sys, "argv", ["fm", "typed", "otherwords"]), \
                mock.patch.object(c, "all_projects", return_value=[(self.p, None)]), \
                mock.patch.object(c, "order_queue", return_value=(["T-1"],)), \
                mock.patch.object(subprocess, "run", return_value=mock.Mock(returncode=0)) as run:
            sserve._run_all(args)
        cmd = run.call_args[0][0]
        self.assertIn("--wait", cmd, "the parsed run options reach each project's run")
        self.assertIn("5", cmd)
        self.assertNotIn("otherwords", cmd, "sys.argv is not the source of the options")
class Supervisor(unittest.TestCase):  # no FOREMAN_HOME: every call that would reach state is patched, so the tests stay fast
    """T-11389: the supervisor starts one runner unit per project with queued work or a live session, up to a machine-wide
    slot cap, and keeps the manual run unchanged. Fake projects: the supervisor reads only slug, root and dir."""

    def setUp(self):
        hold = mock.patch.object(sserve.c, "project_hold", return_value=False)  # no meta on disk for a fake project
        hold.start()
        self.addCleanup(hold.stop)

    def fake(self, slug):
        return types.SimpleNamespace(slug=slug, root=os.path.join("/nonexistent-sampo", slug),
                                     dir=os.path.join("/nonexistent-sampo", slug))

    def tick(self, rows, wanted, running=(), seen=None, now=10_000.0, slots=2):
        starts = []
        with mock.patch.object(sserve, "_supervise_wanted", side_effect=lambda p: p.slug in wanted), \
             mock.patch.object(sserve, "_supervise_running", side_effect=lambda p: p.slug in running), \
             mock.patch.object(sserve, "_supervise_load", return_value=dict(seen or {})), \
             mock.patch.object(sserve.c, "write_atomic"), \
             mock.patch.object(sserve, "run_service_on", side_effect=lambda p, flags: starts.append((p.slug, flags))):
            out = sserve.supervise_tick(projects=rows, now=now, slots=slots)
        return starts, out

    def test_supervis_starts_a_runner_only_for_wanted_projects(self):
        starts, _ = self.tick([self.fake("alpha"), self.fake("beta")], wanted={"alpha"})
        self.assertEqual(starts, [("alpha", [])], "the same entry point as sampo run --service on, no options")

    def test_supervis_starts_an_own_unit_that_exists_with_the_flags_it_has(self):  # T-11389: a rewrite with no flags drops a cap or roles
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            unit = os.path.join(tmp, "foreman-run-alpha.service")
            with open(unit, "w", encoding="utf-8") as f:
                f.write("ExecStart=/usr/bin/env sampo run --max 20 --roles build=3 -p alpha\n")
            with mock.patch.object(sserve, "_run_unit_path", return_value=unit), \
                 mock.patch.object(sserve, "_run_unit_ours", return_value=True), \
                 mock.patch.object(sserve, "_supervise_wanted", return_value=True), \
                 mock.patch.object(sserve, "_supervise_running", return_value=False), \
                 mock.patch.object(sserve, "_supervise_load", return_value={}), \
                 mock.patch.object(sserve.c, "write_atomic"), \
                 mock.patch.object(sserve, "_systemctl") as systemctl, \
                 mock.patch.object(sserve, "run_service_on") as rewrite:
                out = sserve.supervise_tick(projects=[self.fake("alpha")], now=10_000.0, slots=2)
        rewrite.assert_not_called()
        systemctl.assert_any_call("enable", "--now", sserve.run_unit_name("alpha"), feature="sampo run --supervise")
        self.assertEqual(out, [("alpha", "started its runner")])

    def test_supervis_restarts_a_failed_runner(self):
        # a failed unit is not in RUN_ACTIVE, so the pass starts it again (after a crash or a reboot)
        with mock.patch.object(sserve, "_run_unit_state", return_value="failed"), \
             mock.patch.object(sserve, "_run_active", return_value=False):
            with mock.patch.object(sserve, "_supervise_wanted", return_value=True), \
                 mock.patch.object(sserve, "_supervise_load", return_value={}), \
                 mock.patch.object(sserve.c, "write_atomic"), \
                 mock.patch.object(sserve, "run_service_on") as run:
                sserve.supervise_tick(projects=[self.fake("alpha")], now=10_000.0, slots=2)
        run.assert_called_once()

    def test_supervis_never_starts_a_running_project_twice(self):
        starts, _ = self.tick([self.fake("alpha")], wanted={"alpha"}, running={"alpha"})
        self.assertEqual(starts, [])

    def test_supervis_slots_cap_the_starts_and_count_running_runners(self):
        rows = [self.fake(s) for s in ("alpha", "beta", "gamma")]
        starts, out = self.tick(rows, wanted={"alpha", "beta", "gamma"}, running={"gamma"}, slots=2)
        self.assertEqual([s for s, _ in starts], ["alpha"], "gamma's runner takes one slot, so one more starts")
        self.assertIn(("beta", "waiting: every runner slot is in use"), out)

    def test_supervis_slots_least_recently_started_goes_first(self):
        rows = [self.fake(s) for s in ("alpha", "beta", "gamma")]
        now = 10_000.0
        seen = {"alpha": now - 3_000, "beta": now - 9_000, "gamma": now - 6_000}  # all past the cooldown
        starts, _ = self.tick(rows, wanted={"alpha", "beta", "gamma"}, seen=seen, now=now, slots=2)
        self.assertEqual([s for s, _ in starts], ["beta", "gamma"], "beta and gamma were started longest ago")

    def test_supervis_cooldown_holds_a_project_started_recently(self):
        starts, out = self.tick([self.fake("alpha")], wanted={"alpha"}, seen={"alpha": 9_940.0}, now=10_000.0)
        self.assertEqual(starts, [])
        self.assertIn(("alpha", "cooling down after its last start"), out)

    def test_supervis_a_refused_start_is_reported_and_the_pass_goes_on(self):
        rows = [self.fake("alpha"), self.fake("beta")]
        with mock.patch.object(sserve, "_supervise_wanted", return_value=True), \
             mock.patch.object(sserve, "_supervise_running", return_value=False), \
             mock.patch.object(sserve, "_supervise_load", return_value={}), \
             mock.patch.object(sserve.c, "write_atomic"), \
             mock.patch.object(sserve, "run_service_on", side_effect=[c.PolicyError("not trusted"), None]) as run:
            out = sserve.supervise_tick(projects=rows, now=10_000.0, slots=2)
        self.assertEqual(run.call_count, 2)
        self.assertTrue(any(slug == "alpha" and what.startswith("not started") for slug, what in out), out)
        self.assertIn(("beta", "started its runner"), out)

    def test_supervis_leaves_alone_a_project_the_user_held_or_stopped(self):
        # S-04 repair (T-13638, T-12934, T-11389): the user's hold on a project, and a service stopped with
        # `sampo run --service off`, hold the tick too; the tick starts neither, and takes no cooldown or slot for them
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            stopped = types.SimpleNamespace(slug="stopped", root=d, dir=d)
            open(os.path.join(d, "service.off"), "w").close()
            with mock.patch.object(sserve.c, "project_hold", side_effect=lambda p: p.slug == "held"):
                starts, out = self.tick([self.fake("held"), stopped], wanted={"held", "stopped"}, seen={})
        self.assertEqual(starts, [])
        self.assertTrue(any(slug == "held" and "held by the user" in what for slug, what in out), out)
        self.assertTrue(any(slug == "stopped" and "stopped by the user" in what for slug, what in out), out)

    def test_the_users_service_off_holds_the_supervisor_until_service_on(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = types.SimpleNamespace(slug="alpha", root=d, dir=os.path.join(d, "state"))
            sserve._service_off_mark(p, True)  # `sampo run --service off`
            self.assertIsNotNone(sserve._supervise_user_stop(p))
            sserve._service_off_mark(p, False)  # `sampo run --service on`
            self.assertIsNone(sserve._supervise_user_stop(p))

    def test_run_service_on_checks_the_hold_and_the_sandbox_for_every_caller(self):
        # the supervisor calls run_service_on directly, so the checks cmd_run_service made live in run_service_on (S-04)
        with mock.patch.object(sserve.c, "panicked", return_value=False), \
             mock.patch.object(sserve.c, "project_hold", return_value=True), \
             mock.patch.object(sserve, "_check_session_launch"), mock.patch.object(sserve, "_systemctl") as sysctl:
            with self.assertRaises(c.PolicyError):
                sserve.run_service_on(self.fake("alpha"), [])
        sysctl.assert_not_called()

    def test_supervis_wanted_by_queued_work_or_a_live_session(self):
        p = self.fake("alpha")
        with mock.patch.object(sserve.c, "load_briefs", return_value=[]), \
             mock.patch.object(sserve.c, "order_queue", return_value=([], [])), \
             mock.patch.object(sserve.c, "other_live_session", return_value=None):
            self.assertFalse(sserve._supervise_wanted(p))
        with mock.patch.object(sserve.c, "load_briefs", return_value=[]), \
             mock.patch.object(sserve.c, "order_queue", return_value=(["T-1"], [])):
            self.assertTrue(sserve._supervise_wanted(p), "queued work alone is wanted")
        with mock.patch.object(sserve.c, "load_briefs", return_value=[]), \
             mock.patch.object(sserve.c, "order_queue", return_value=([], [])), \
             mock.patch.object(sserve.c, "other_live_session", return_value=("s1", 0.0001)):
            self.assertTrue(sserve._supervise_wanted(p), "a live session alone is wanted")

    def test_supervis_period_gives_a_runner_within_two_minutes(self):
        self.assertLessEqual(sserve.SUPERVISE_EVERY_S, 120)


class SessionFocusLeftAlone(RunnerBrief):  # T-11389: a live session's focused task is that session's; the runner takes the queue
    def test_runner_skips_a_live_sessions_focused_task(self):
        focused = self.task("the session's own work")
        queued = self.task("queued work")
        self.fm("focus", focused)
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "sess-live.seen"), "w") as f:  # a fresh marker of this project's live session
            f.write(f"4242 {self.p.slug}")
        got = sserve._next_runnable(self.p, set(), set())
        self.assertEqual(got and got.id, queued, "the runner took the task a live session has in focus")

    def test_runner_takes_the_focused_task_when_no_session_is_live(self):
        focused = self.task("a focused task nobody is in")
        self.fm("focus", focused)
        got = sserve._next_runnable(self.p, set(), set())
        self.assertEqual(got and got.id, focused)


class InhibitFallback(unittest.TestCase):
    """T-11389: systemd-inhibit can list but refuse an inhibit (JARVIS). The run then goes on without inhibit and says so."""

    def run_inhibit(self, probe_rc, probe_err=""):
        done = subprocess.CompletedProcess([], 0, "", "")
        probe = subprocess.CompletedProcess([], probe_rc, "", probe_err)
        err = io.StringIO()
        with mock.patch.dict(os.environ, {}, clear=False), \
             mock.patch.object(sserve.shutil, "which", return_value="/usr/bin/systemd-inhibit"), \
             mock.patch.object(sserve.subprocess, "run", side_effect=[done, probe]), \
             mock.patch.object(sserve.os, "execvpe") as exe, \
             mock.patch("sampo.recover.forget"), contextlib.redirect_stderr(err):
            os.environ.pop("FOREMAN_INHIBITED", None)
            sserve._inhibit(None)
        return exe, err.getvalue()

    def test_inhibit_refused_runs_uninhibited_and_says_so(self):
        exe, err = self.run_inhibit(1, "Failed to inhibit: Access denied")
        exe.assert_not_called()  # the run goes on here: no wrapper that exits at once
        self.assertIn("goes on without inhibit", err)
        self.assertIn("Access denied", err)

    def test_inhibit_granted_still_wraps_the_run(self):
        exe, err = self.run_inhibit(0)
        exe.assert_called_once()
        self.assertEqual(exe.call_args[0][0], "systemd-inhibit")
        self.assertEqual(err, "")


class ManualRun(unittest.TestCase):
    """T-11389: sampo run stays the manual form: without --supervise it runs in the foreground as before."""

    def test_manual_run_goes_to_the_foreground_path_not_the_supervisor(self):
        args = types.SimpleNamespace(supervise=None, service=None, all_projects=False, parallel=None, runner=None)
        with mock.patch.object(sserve, "_check_run_args"), \
             mock.patch.object(sserve, "cmd_supervise", side_effect=AssertionError("the supervisor took a manual run")), \
             mock.patch.object(sserve, "_inhibit", side_effect=RuntimeError("foreground path reached")):
            with self.assertRaisesRegex(RuntimeError, "foreground path reached"):
                sserve._cmd_run(args)

    def test_supervise_routes_to_the_supervisor(self):
        args = types.SimpleNamespace(supervise="tick", service=None, all_projects=False, parallel=None, runner=None)
        with mock.patch.object(sserve, "_check_run_args"), \
             mock.patch.object(sserve, "cmd_supervise", return_value=0) as sup:
            self.assertEqual(sserve._cmd_run(args), 0)
        sup.assert_called_once_with(args)


class LockHolderPid(unittest.TestCase):  # T-7294: a unit's waiting start names the pid that holds the run lock
    def test_lock_holder_names_the_pid_holding_the_flock(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "run.lock")
            with open(path, "a") as f:
                self.assertIsNone(sserve._lock_holder(path), "a free lock has no holder")
                fcntl.flock(f, fcntl.LOCK_EX)
                self.assertEqual(sserve._lock_holder(path), os.getpid())

    def test_a_units_wait_for_the_lock_ends_and_names_the_holder(self):
        from sampo import cli
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "run.lock")
            with open(path, "a") as held, open(path, "a") as mine, contextlib.redirect_stdout(io.StringIO()) as out:
                fcntl.flock(held, fcntl.LOCK_EX)
                with self.assertRaisesRegex(cli.UsageError, f"held by pid {os.getpid()} after"):
                    sserve._unit_lock_wait(mine, "proj", wait_s=0.05, poll_s=0.01)
                with mock.patch.object(sserve.time, "sleep", side_effect=lambda s: fcntl.flock(held, fcntl.LOCK_UN)):
                    sserve._unit_lock_wait(mine, "proj")  # the other run ends inside the hour: this start takes the lock
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertIn("60 min at most", out.getvalue())


class WorkerScope(unittest.TestCase):  # T-9736: a queue-launched worker gets a user scope of its own, or none where there is none
    def test_worker_argv_is_wrapped_in_a_scope_both_ways(self):
        argv = ["claude", "-p", "x"]
        with mock.patch.dict(os.environ), mock.patch.dict(c._SCOPE_KEEP, clear=True), \
                mock.patch.object(c, "_prio_scope", return_value="/usr/bin/systemd-run"):
            os.environ.pop("SAMPO_WORKER_SCOPE", None)
            os.environ.pop("FOREMAN_WORKER_SCOPE", None)
            self.assertEqual(c.worker_scope_argv(argv), ["/usr/bin/systemd-run", "--user", "--scope", "--quiet", *argv])
            with mock.patch.dict(os.environ, FOREMAN_WORKER_SCOPE="off"):
                self.assertEqual(c.worker_scope_argv(argv), argv, "the operator switch survives mirror_env")
            os.environ["SAMPO_WORKER_SCOPE"] = "off"
            self.assertEqual(c.worker_scope_argv(argv), argv, "the switch leaves the launch as it was")
        with mock.patch.dict(os.environ), mock.patch.object(c, "_prio_scope", return_value=None):
            os.environ.pop("SAMPO_WORKER_SCOPE", None)
            os.environ.pop("FOREMAN_WORKER_SCOPE", None)
            self.assertEqual(c.worker_scope_argv(argv), argv, "a host with no user scope starts it plainly")


class SupervisorOffByDefault(unittest.TestCase):  # T-11389: off unless SAMPO_SUPERVISE=1; then one install, stamped; off marker keeps it off
    def test_a_plain_start_does_no_timer_work_and_writes_no_stamp(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""), \
                mock.patch.object(c, "state_dir", return_value=d), mock.patch.object(c, "panicked", return_value=False), \
                mock.patch.object(sserve, "cmd_supervise") as sup, mock.patch.object(sserve.shutil, "which") as which:
            for key in ("SAMPO_SUPERVISE", "FOREMAN_SUPERVISE"):
                os.environ.pop(key, None)
            sserve.ensure_supervisor()
            with mock.patch.dict(os.environ, FOREMAN_SUPERVISE="0"):
                sserve.ensure_supervisor()
            with mock.patch.dict(os.environ, SAMPO_SUPERVISE="1", FOREMAN_NO_BACKGROUND="1"):
                sserve.ensure_supervisor()
            which.assert_not_called()
            sup.assert_not_called()
            self.assertFalse(os.path.exists(os.path.join(d, "supervise.ok")))

    def test_the_session_hook_does_not_request_an_install_by_default(self):
        from sampo import hooks
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""), \
                mock.patch.object(hooks, "_subagent_compact", return_value=False), \
                mock.patch.object(hooks, "_prepare_heal", side_effect=RuntimeError("past timer")), \
                mock.patch.object(sserve, "ensure_supervisor") as ensure, \
                tempfile.TemporaryDirectory() as d, mock.patch.object(c, "state_dir", return_value=d):
            os.environ.pop("SAMPO_SUPERVISE", None)
            os.environ.pop("FOREMAN_SUPERVISE", None)
            with self.assertRaisesRegex(RuntimeError, "past timer"):
                hooks._session_start({}, None)
            ensure.assert_not_called()
            os.environ["FOREMAN_SUPERVISE"] = "1"
            with self.assertRaisesRegex(RuntimeError, "past timer"):
                hooks._session_start({}, None)
            ensure.assert_called_once_with()
            os.environ["FOREMAN_NO_BACKGROUND"] = "1"
            with self.assertRaisesRegex(RuntimeError, "past timer"):
                hooks._session_start({}, None)
            ensure.assert_called_once_with()

    def test_ensure_supervisor_is_off_by_default_and_installs_once_when_switched_on(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"SAMPO_SUPERVISE": "", "FOREMAN_SUPERVISE": "", "FOREMAN_NO_BACKGROUND": ""}), \
             mock.patch.object(sserve.c, "state_dir", return_value=d), \
             mock.patch.object(sserve.c, "panicked", return_value=False), \
             mock.patch.object(sserve.shutil, "which", return_value="/usr/bin/systemctl"), \
             mock.patch.object(sserve, "_supervise_timer_paths",
                               return_value=(os.path.join(d, "svc"), os.path.join(d, "timer"))), \
             mock.patch.object(sserve, "cmd_supervise") as sup:
            sserve.ensure_supervisor()
            self.assertEqual(sup.call_count, 0, "off by default: a session start installs nothing")
            self.assertFalse(os.path.exists(os.path.join(d, "supervise.ok")), "and stamps nothing")
            os.environ.pop("SAMPO_SUPERVISE")
            os.environ["FOREMAN_SUPERVISE"] = "1"  # the switch after mirror_env
            sserve.ensure_supervisor()
            sserve.ensure_supervisor()  # the stamp: the second start installs nothing
            self.assertEqual(sup.call_count, 1)
            self.assertEqual(sup.call_args[0][0].supervise, "on")
            os.remove(os.path.join(d, "supervise.ok"))
            open(os.path.join(d, "supervise.off"), "w").close()  # `sampo run --supervise off` left this
            sserve.ensure_supervisor()
            self.assertEqual(sup.call_count, 1, "an off machine is left alone")


if __name__ == "__main__":
    unittest.main()
