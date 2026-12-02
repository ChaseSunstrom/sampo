"""T-6880 and T-7137: the queue runner's planning pass hands its verify commands to the builder it starts, and the resumed
builder clears the park reason the runner resumed it for, so a later pass or prompt cannot carry it.

  python3 plugin/tests/run.py test_runner -k plan_verify_wired
  python3 plugin/tests/run.py test_runner -k resume_why_cleared
"""
import subprocess
import unittest
from unittest import mock

from helpers import SampoTestCase

from sampo import cli
from sampo import core as c
from sampo import serve as sserve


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


class ResumeWhyCleared(RunnerBrief):
    def test_resume_why_cleared_once_the_resumed_builder_starts(self):  # T-7137
        tid = self.task()
        self.set_meta(tid, run_kept="/tmp/lane-one", resume_why="the pilot's findings: fix the test")
        # the builder that starts reads the park reason ...
        self.assertIn("because the pilot's findings: fix the test", sserve._prompt(self.p, c.find_brief(self.p, tid)))
        # ... and the runner clears it, so no later pass or prompt carries it
        sserve._clear_resume_why(self.p, tid)
        self.assertFalse(c.find_brief(self.p, tid).meta.get("resume_why"))
        self.assertNotIn("took this lane back", sserve._prompt(self.p, c.find_brief(self.p, tid)))

    def test_a_busy_lock_keeps_the_reason_for_the_next_start(self):  # no launch with a reason the brief still holds
        tid = self.task()
        self.set_meta(tid, run_kept="/tmp/lane-one", resume_why="the pilot's findings: fix the test")
        with mock.patch.object(cli, "mutate", side_effect=c.LockTimeout("busy")):
            self.assertFalse(sserve._clear_resume_why(self.p, tid))
        self.assertEqual(c.find_brief(self.p, tid).meta.get("resume_why"), "the pilot's findings: fix the test")


class MergedHandClose(RunnerBrief):
    """T-9304: a queued task whose own merge is on trunk is never the runner's head, and the idle tally names it."""

    def merged_task(self, title):
        tid = self.task(title)
        self.set_meta(tid, scope=["src/app.py"])
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty",
                        "-m", f"Merge {tid}: {title}"], check=True, capture_output=True)
        return tid

    def test_the_runner_passes_over_a_task_merged_on_trunk(self):
        merged = self.merged_task("already merged")
        open_ = self.task("really open")
        self.set_meta(open_, scope=["src/app.py"])
        got = sserve._next_runnable(self.p, set(), set())
        self.assertNotEqual(got and got.id, merged, "a merged task never heads the queue")
        self.assertEqual(got and got.id, open_, "the next open task is taken instead")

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


if __name__ == "__main__":
    unittest.main()
