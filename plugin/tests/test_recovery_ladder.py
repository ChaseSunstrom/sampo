"""T-7420: a lane the queue runner can't resume (blocked, or past its recovery cap) files one discovered FIX task with its
last reasons, once, and parks on its tip: no action and no new task until the tip moves, which re-arms it. A lane with no
work in it files nothing."""
import json
import os
import subprocess
import unittest

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes
from sampo import serve as sserve


def stuck_tasks(p, tid):
    """The open discovered tasks the ladder filed for lane `tid` (their raw request carries its key line)."""
    key = f"lane stuck: {tid}"
    out = []
    for x in c.load_briefs(p):
        if x.status in c.CLOSED or x.id == tid:
            continue
        with open(x.path, encoding="utf-8") as f:
            if key in f.read():
                out.append(x.id)
    return out


class RecoveryLadder(ForemanTestCase):
    def lane(self, title, work=True):
        tid = json.loads(self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                                 "--step", "fix it", "--scope", f"{title}.py", "--json").stdout)["id"]
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        if work:
            self.commit(path, f"{tid}.py")
        return tid, path

    def commit(self, path, name):
        with open(os.path.join(path, name), "w") as f:
            f.write(f"x = {name!r}\n")
        subprocess.run(["git", "-C", path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"work {name}"], check=True)

    def set_brief(self, tid, path, **meta):
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="blocked", lane=path, builder_returned=c.now(), builder_proc=f"x|999999999|1", **meta)
        b.append_log("blocked: the lane's builder stopped with an open finding")
        c.save_brief(p, b)

    def test_T14425_busy_worker_exit_keeps_sibling_running_and_resumes_the_same_lane(self):
        from unittest import mock
        from sampo import cli
        from test_serve import ReexecCase

        rig = ReexecCase()  # the pool with disposable shell workers and a stand-in merge
        self.addCleanup(rig.doCleanups)
        rig.setUp()
        rig.task("Interrupted", "work-T-0001.txt")
        rig.task("Sibling", "work-T-0002.txt")
        with open(os.path.join(rig.bin, "claude"), encoding="utf-8") as f:
            finish = f.read()
        rig.stub("claude", f"""
t=$FOREMAN_DRIVE_TASK
if [[ $t == T-0001 && ! -f work-$t.txt ]]; then
    echo partial > work-$t.txt
    echo "early $PWD" >> "{rig.log}"
    for i in {{1..400}}; do [[ -e "{rig.tmp}/sibling" ]] && exit 1; sleep 0.05; done
    exit 2
elif [[ $t == T-0002 ]]; then
    touch "{rig.tmp}/sibling"
    for i in {{1..400}}; do [[ -e "{rig.tmp}/resumed" ]] && break; sleep 0.05; done
else
    touch "{rig.tmp}/resumed"
fi
""" + finish)
        mutate, busy = cli.mutate, []

        def contend(p, tid, fn, event, *args, **kwargs):
            # The first bookkeeping write after the exit hits a busy project lock.
            if tid == "T-0001" and exited.called and not busy:
                busy.append(kwargs.get("wait"))
                raise c.LockTimeout("a land holds the lock")
            return mutate(p, tid, fn, event, *args, **kwargs)

        with mock.patch.object(sserve, "_hold_unfinished", wraps=sserve._hold_unfinished) as exited, \
                mock.patch.object(cli, "mutate", side_effect=contend), mock.patch.object(sserve, "RUN_LOCK_TRIES", 1):
            count, output = rig.pool(rig.merging())
        self.assertEqual(busy, [0], output)
        self.assertEqual(count, 2, output)
        events = rig.events()
        first = next(x[6:] for x in events if x.startswith("early "))
        self.assertEqual(events.count(f"start T-0001 {first}"), 1, events)
        self.assertEqual(events.count("end T-0002"), 1, events)
        self.assertLess(events.index(f"start T-0001 {first}"), events.index("end T-0002"))

    def test_T7420_a_blocked_lane_with_work_files_one_task_and_parks_on_its_tip(self):
        tid, path = self.lane("stuck")
        self.set_brief(tid, path)
        p = c.find_project(self.repo)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "a blocked lane is never resumed by the runner")
        filed = stuck_tasks(p, tid)
        self.assertEqual(len(filed), 1, "one discovered task for the lane")
        b = c.find_brief(p, tid)
        self.assertEqual(b.meta.get("parked_for"), filed[0], "the lane points at its task")
        self.assertEqual(b.meta.get("parked_tip"), slanes.return_tip(b))
        sserve._kept_lanes(p, set())
        self.assertEqual(stuck_tasks(p, tid), filed, "the same blocked lane at the same tip files nothing new")

    def test_T7420_a_key_is_a_whole_token_and_a_closed_fix_does_not_stand_for_a_new_stop(self):
        from sampo import eco
        p = c.find_project(self.repo, create=True)  # no task was made first, so the project is made here
        first, new = eco.capture_once(p, "FIX: a\nlane stuck: T-7420\n", "FIX", "discovered", key="lane stuck: T-7420",
                                      trigger="lane-stuck", open_only=True)
        self.assertTrue(new)
        other, new = eco.capture_once(p, "FIX: b\nlane stuck: T-742\n", "FIX", "discovered", key="lane stuck: T-742",
                                      trigger="lane-stuck", open_only=True)
        self.assertTrue(new, "T-742 is not T-7420: its own task")
        first.meta["status"] = "done"
        c.save_brief(p, first)
        again, new = eco.capture_once(p, "FIX: c\nlane stuck: T-7420\n", "FIX", "discovered", key="lane stuck: T-7420",
                                      trigger="lane-stuck", open_only=True)
        self.assertTrue(new, "a closed FIX does not park a new stop on itself")
        self.assertNotEqual(again.id, first.id)

    def test_a_key_ending_in_comma_space_matches_its_line_with_text_after_it(self):
        # the comma is the boundary (eco.py: issues/1 isn't issues/12): a CI or GitHub key dedupes the line its text follows
        from sampo import eco
        p = c.find_project(self.repo, create=True)
        first, new = eco.capture_once(p, "FIX: a\nCONTEXT: https://g.dev/i/1, opened by x\n", "FIX", "discovered",
                                      key="CONTEXT: https://g.dev/i/1, ", trigger="gh-key")
        self.assertTrue(new)
        again, new = eco.capture_once(p, "FIX: b\nCONTEXT: https://g.dev/i/1, the failed run's log\n", "FIX", "discovered",
                                      key="CONTEXT: https://g.dev/i/1, ", trigger="gh-key")
        self.assertFalse(new)
        self.assertEqual(again.id, first.id)
        other, new = eco.capture_once(p, "FIX: c\nCONTEXT: https://g.dev/i/12, opened by y\n", "FIX", "discovered",
                                      key="CONTEXT: https://g.dev/i/12, ", trigger="gh-key")
        self.assertTrue(new, "issue 12 is not issue 1")

    def test_T7420_the_filed_task_carries_the_lanes_reasons_and_its_tip(self):
        tid, path = self.lane("reasons")
        self.set_brief(tid, path, resume_why="the pilot's findings: the stamp is never cleared")
        p = c.find_project(self.repo)
        sserve._kept_lanes(p, set())
        b = c.find_brief(p, c.find_brief(p, tid).meta["parked_for"])
        with open(b.path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("the stamp is never cleared", text)
        self.assertIn(c.find_brief(p, tid).meta["parked_tip"][:12], text)
        self.assertEqual(b.meta.get("source"), "discovered")

    def test_T7420_a_moved_tip_rearms_the_parked_lane_and_the_open_task_is_reused(self):
        tid, path = self.lane("rearm")
        self.set_brief(tid, path)
        p = c.find_project(self.repo)
        sserve._kept_lanes(p, set())
        first = stuck_tasks(p, tid)
        old_tip = c.find_brief(p, tid).meta["parked_tip"]
        self.commit(path, "fix.py")  # a fix lands on the lane: its tip moves
        sserve._kept_lanes(p, set())
        b = c.find_brief(p, tid)
        self.assertNotEqual(b.meta.get("parked_tip"), old_tip, "re-armed: the lane parks on its new tip")
        self.assertEqual(stuck_tasks(p, tid), first, "the task still open for it is reused, not filed again")

    def test_T7420_a_lane_past_its_recovery_cap_is_blocked_and_files_one_task(self):
        tid, path = self.lane("capped")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="done", lane=path, builder_returned=c.now(), builder_proc="x|999999999|1",
                      lane_stop="conflict 2026-11-27T00:00:00Z src/a.py", lane_stop_tip=slanes.return_tip(b),
                      recoveries=[f"merge_conflict@{c.now()}"] * slanes.RESUME_CAP)
        c.save_brief(p, b)
        self.assertEqual(sserve._kept_lanes(p, set()), [], "past the cap nothing is resumed")
        b = c.find_brief(p, tid)
        self.assertEqual(b.status, "blocked", "the cap blocks the task")
        self.assertEqual(len(stuck_tasks(p, tid)), 1, "and files its one task")
        self.assertEqual(b.meta.get("parked_for"), stuck_tasks(p, tid)[0])

    def test_T7420_a_blocked_lane_with_no_work_files_nothing(self):
        tid, path = self.lane("clean", work=False)
        self.set_brief(tid, path)
        p = c.find_project(self.repo)
        sserve._kept_lanes(p, set())
        self.assertEqual(stuck_tasks(p, tid), [], "an empty lane has nothing to fix")
        b = c.find_brief(p, tid)
        self.assertTrue(b.meta.get("parked_tip"), "parked on its tip, so later passes stop at the tip check")
        self.assertIsNone(b.meta.get("parked_for"), "with no task to wait for")

    def test_T9311_a_brief_that_vanishes_at_the_escalation_returns_none_not_a_usage_error(self):
        tid, path = self.lane("vanish")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta.update(status="active", lane=path, recoveries=[f"run_unfinished@{c.now()}"] * slanes.RECOVERIES_MAX)
        c.save_brief(p, b)
        b = c.find_brief(p, tid)
        os.remove(b.path)  # the brief goes between the read and the escalation write
        self.assertIsNone(sserve._resume_model(p, b), "nothing to start on: None, not a UsageError")


if __name__ == "__main__":
    unittest.main()
