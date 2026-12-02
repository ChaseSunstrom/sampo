"""T-4611: a Stop while one background job (a CI watcher) runs lets the turn end on 'the drive waits for background
work' only when no queued task could move meanwhile. JARVIS idled 5+ minutes on a watcher with three queued tasks, three
times in one evening: with no task focused, only a builder-laneable task was offered (none while the host strained or for a
research task), and a planned, reviewed task with no free lane was skipped. An independent queued task (not the focused
one, not waiting on an open task, not under way here) is told to start, naming the running job; with only dependent
tasks, an empty queue, the drive off or a pause, the wait is as before."""
import json
import os

from test_hooks import HookCase, parse

from sampo import core as c


class DriveWaitQueue(HookCase):
    JOB = {"id": "bci1", "type": "shell", "status": "running", "description": "watch the pipeline"}

    def stop(self, jobs=None, msg="Waiting on CI."):
        return parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": "sess-1",
                                        "background_tasks": [self.JOB] if jobs is None else jobs})) or {}

    def review(self, tid):
        self.fm("task", "set", tid, "--section", "Plan review", "--text", "Reviewed: the plan holds.")

    def test_an_unfocused_session_is_told_to_start_a_queued_research_task_and_names_the_job(self):
        self.fm("init")
        queued = self.task("Survey the field", type_="RESEARCH", focus=False)  # no builder lane takes a research task
        out = self.stop()
        self.assertEqual(out.get("decision"), "block", out)
        self.assertIn(f"Start {queued}", out["reason"])
        self.assertIn("bci1", out["reason"], "the still-running job is named")
        self.assertIn(f"sampo focus {queued}", out["reason"], "no task is focused: start it by focusing it")
        self.assertNotIn("waits for background work", out.get("systemMessage", ""))

    def test_a_focused_session_checkpoints_its_task_and_starts_a_planned_one_no_lane_takes(self):
        self.fm("init")
        self.task("Fix the pipeline")
        big = self.task("Rework the store", tier="L", focus=False)
        self.review(big)  # planned and reviewed, L tier: no lane takes it, so side work skipped it
        out = self.stop()
        self.assertEqual(out.get("decision"), "block", out)
        self.assertIn(f"Start {big}", out["reason"])
        self.assertIn("bci1", out["reason"])
        self.assertIn(f"sampo focus {big}", out["reason"])
        self.assertIn("checkpoint", out["reason"], "the waiting task is kept, not dropped")

    def test_a_queued_task_is_offered_again_until_it_is_blocked_then_the_wait_is_as_before(self):
        # T-4670: no longer once per session (a session that answered 'after the log' idled); test_drive_wait_requeue
        self.fm("init")
        only = self.task("Survey the field", type_="RESEARCH", focus=False)
        self.assertIn(f"Start {only}", self.stop().get("reason", ""))
        self.assertIn(f"Start {only}", self.stop().get("reason", ""), "told again at the next Stop of the wait")
        self.fm("task", "block", only, "cannot start")
        self.assertIsNone(self.stop().get("decision"), "blocked: the wait is as before")

    def test_only_dependent_tasks_wait_as_before(self):
        self.fm("init")
        first = self.task("Survey the field", type_="RESEARCH", focus=False)
        second = self.task("Survey more", type_="RESEARCH", focus=False)
        active = self.task("Fix the pipeline")
        self.fm("task", "set", first, f"depends_on={active}")
        self.fm("task", "set", second, f"depends_on={first}")
        for out in (self.stop(), self.stop()):  # the first Stop's own "meanwhile" push, then the wait
            self.assertNotIn("Start T-", out.get("reason", ""), out)
            self.assertNotIn("sampo focus", out.get("reason", ""), out)
        self.assertIn("the drive waits for background work (bci1)", out.get("systemMessage", ""))

    def test_an_empty_queue_waits_as_before(self):
        self.fm("init")
        self.task("Fix the pipeline")
        for out in (self.stop(), self.stop()):
            self.assertNotIn("Start T-", out.get("reason", ""), out)
            self.assertNotIn("sampo focus", out.get("reason", ""), out)
        self.assertIn("the drive waits for background work (bci1)", out.get("systemMessage", ""))

    def test_a_task_under_way_here_is_not_started_over_the_waiting_one(self):
        self.fm("init")
        started = self.task("Done here, waiting on its gate", type_="RESEARCH", focus=False)
        self.fm("task", "evidence", started, "--step", "1", "--run", "true")
        self.task("Fix the pipeline")
        self.assertNotIn(f"Start {started}", self.stop().get("reason", ""))

    def test_a_running_builder_keeps_the_unfocused_session_waiting(self):
        # T-3539: the merge-keeping session isn't pushed to focus a task while a builder lane runs
        self.fm("init")
        self.task("Survey the field", type_="RESEARCH", focus=False)
        agent = {"id": "aw1", "type": "agent", "status": "running", "description": "Build"}
        out = self.stop([agent, self.JOB])
        self.assertIsNone(out.get("decision"), out)

    def test_drive_off_and_a_pause_leave_the_wait_alone(self):
        self.fm("init")
        self.task("Survey the field", type_="RESEARCH", focus=False)
        self.fm("drive", "off")
        self.assertIsNone(self.stop().get("decision"), "drive off")
        self.fm("drive", "on")
        self.fm("pause", "on")
        self.assertIsNone(self.stop().get("decision"), "paused")


class SubagentInFlight(HookCase):
    """T-4522: the kith session ended its turn waiting on a reviewer subagent with three tasks queued. With drive on, a
    Stop whose only thing in flight is one subagent (or one background job) names the next queued task at every autonomy
    level; two things in flight (a builder and a watcher) keep the wait as before (T-3539)."""
    REVIEWER = {"id": "aw2", "type": "agent", "status": "running", "description": "Review the branch"}

    def stop(self, jobs):
        return parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "Waiting on a reviewer.",
                                        "session_id": "sess-1", "background_tasks": jobs})) or {}

    def check_lone_subagent(self, level):
        self.fm("init")
        self.fm("autonomy", level)
        queued = self.task("Survey the field", type_="RESEARCH", focus=False)
        out = self.stop([self.REVIEWER])
        self.assertEqual(out.get("decision"), "block", (level, out))
        self.assertIn(f"Start {queued}", out["reason"], level)
        self.assertIn(f"sampo focus {queued}", out["reason"], level)

    def test_a_lone_subagent_names_the_queued_task_at_standard_autonomy(self):
        self.check_lone_subagent("standard")

    def test_a_lone_subagent_names_the_queued_task_at_full_autonomy(self):
        self.check_lone_subagent("full")

    def test_a_subagent_and_a_job_in_flight_keep_the_wait(self):
        self.fm("init")
        self.task("Survey the field", type_="RESEARCH", focus=False)
        job = {"id": "bci1", "type": "shell", "status": "running", "description": "watch the pipeline"}
        self.assertIsNone(self.stop([self.REVIEWER, job]).get("decision"), "two things in flight: as before")

    def test_a_lone_builder_subagent_names_the_queued_task_too(self):
        # T-6705 review: a builder recorded by its subagent_start (an editing agent) is a subagent in flight as well;
        # the builder exemption left it waiting with three tasks queued. The bg list alone never marks a builder.
        self.fm("init")
        queued = self.task("Survey the field", type_="RESEARCH", focus=False)
        with open(os.path.join(self.home, "state", "events.jsonl"), "a") as f:
            f.write(json.dumps({"kind": "subagent_start", "session_id": "sess-1", "agent_id": "abuild2",
                                "agent_type": c.EDITING_AGENT_NAMES[0]}) + "\n")
        builder = {"id": "abuild2", "type": "agent", "status": "running", "description": "Build"}
        out = self.stop([builder])
        self.assertEqual(out.get("decision"), "block", out)
        self.assertIn(f"Start {queued}", out["reason"])
        self.assertIn(f"sampo focus {queued}", out["reason"])

    def test_a_lone_builder_of_the_focused_task_keeps_the_wait(self):
        # T-6705 review (intent, focus lock): with a task focused, its own builder still running is the wait; a push to
        # checkpoint and focus the queued task would switch away from the work the builder is doing.
        self.fm("init")
        self.task("Survey the field", type_="RESEARCH", focus=False)
        self.task("Fix the login", focus=True)
        with open(os.path.join(self.home, "state", "events.jsonl"), "a") as f:
            f.write(json.dumps({"kind": "subagent_start", "session_id": "sess-1", "agent_id": "abuild3",
                                "agent_type": c.EDITING_AGENT_NAMES[0]}) + "\n")
        builder = {"id": "abuild3", "type": "agent", "status": "running", "description": "Build"}
        out = self.stop([builder])
        reason = out.get("reason", "")
        self.assertNotIn("checkpoint", reason, out)  # no switch away from the focused task: the lone path's push is off
        self.assertNotIn("sampo focus", reason, out)
