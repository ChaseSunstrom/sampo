"""T-3539: with no active task (a session that keeps the main checkout unfocused for lane merges) a Stop while
background work runs waits instead of pushing the next task, and a drive block that only repeats the last one is said
once: 361 identical "Sampo drive: T-1331 …" blocks in one session, each a forced turn and a Stop hook error.
T-6705 supersedes the first rule for one case: a lone running builder with a queued task names that task (sampo focus)
instead of waiting, so test_no_active_task_and_a_running_builder_names_the_queued_task replaces the T-3539 'never
blocks' expectation. The other tests here keep the T-3539 rules."""
import test_hooks
from test_hooks import HookCase, parse


class DriveWait(HookCase):
    # the backdate helper lives on StopOnlyWaits (T-6311); a module reference, not a class import, so discovery
    # does not run StopOnlyWaits' tests a second time here
    backdate = test_hooks.StopOnlyWaits.backdate

    def stop(self, msg="Waiting on the builders."):
        return parse(self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg,
                                        "session_id": "sess-1"})) or {}

    def test_no_active_task_and_a_running_builder_names_the_queued_task(self):
        """T-6705 (pinned by T-7848, which dropped the builders set): a lone builder is a subagent in flight too, so the
        unfocused drive names the queued task to start instead of waiting on it (test_drive_wait_queue, the same rule).
        This replaces the T-3539 'never blocks' expectation, which the two rules cannot both keep."""
        self.fm("init")
        queued = self.task("Survey the field", type_="RESEARCH", focus=False)  # no builder lane takes it
        self.hook("SubagentStart", {"agent_id": "a1", "agent_type": "sampo:fm-builder", "session_id": "sess-1"})
        out = self.stop()
        self.assertEqual(out.get("decision"), "block", out)
        self.assertIn(f"sampo focus {queued}", out["reason"])
        self.assertIn("a1", out["reason"], "the running builder is named")
        self.hook("SubagentStop", {"agent_id": "a1", "agent_type": "sampo:fm-builder", "session_id": "sess-1"})
        self.assertEqual(self.stop("The builder returned.").get("decision"), "block", "nothing runs: the drive goes on")

    def test_no_active_task_offers_only_a_builder_lane_once(self):
        self.fm("init")
        small = self.task("Small fix", focus=False)
        self.hook("SubagentStart", {"agent_id": "a1", "agent_type": "sampo:fm-builder", "session_id": "sess-1"})
        first = self.stop()
        self.assertEqual(first.get("decision"), "block")
        self.assertIn(f"sampo lane brief {small}", first["reason"], "a lane starts without a focus here")
        self.assertNotIn("sampo focus", first["reason"])
        self.assertIsNone(self.stop().get("decision"), "offered once")

    def test_the_same_drive_block_twice_is_said_once(self):
        self.fm("init")
        tid = self.task()
        self.stop("Done for now.")  # the evidence gate's own hold, said once
        said = [self.stop("Done for now.").get("reason") for _ in range(4)]  # (a skill hint rides only the first)
        self.assertTrue(said[0].startswith("Sampo drive"), said)
        self.assertEqual(len([r for r in said if r]), len(set(filter(None, said))), "each text said once")
        self.assertIsNone(said[-1], "nothing changed the work: not repeated")
        self.fm("focus", tid)  # a focus changes the work
        self.assertIn("Sampo drive", self.stop("Done for now.").get("reason", ""))
        self.assertIsNone(self.stop("Done for now.").get("decision"))
        self.hook("UserPromptSubmit", {"prompt": "carry on with the login fix", "session_id": "sess-1"})
        self.assertIn("Sampo drive", self.stop("Done for now.").get("reason", ""), "a new turn of the user's: said again")

    def test_a_drained_queue_is_held_by_a_fresh_job_and_not_by_an_old_service_with_no_record(self):
        """T-8773 review: the payload sends no background_tasks list and no Stop dated the job, so the drained check had no
        start for it and aged it from 0: a dev server 40 min old held the drain forever. It ages from its own start now."""
        self.fm("init")
        self.fm("autonomy", "full")
        self.hook("UserPromptSubmit", {"prompt": "fix the login", "session_id": "sess-1"})
        self.fm("task", "drop", self.task("Fix the login"), "done in the test", "--force")
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "npm run dev", "run_in_background": True},
                                  "session_id": "sess-1", "tool_response": {"backgroundTaskId": "dev1"}})
        r = self.stop("Serving.")
        self.assertNotIn("queue is empty", r.get("reason", ""), "a fresh job started this turn holds the drain")
        self.backdate("dev1", 40 * 60, kinds=("bg_start",))  # past LONG_JOB_S: a service, no wait
        r = self.stop("Still serving.")
        self.assertEqual(r.get("decision"), "block", r)
        self.assertIn("queue is empty", r["reason"])
