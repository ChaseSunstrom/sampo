"""T-1156: a live builder lane with no file change, commit or ledger event for FM_STALL_MIN minutes is stalled: fm lane
list marks it and fm next names it. A fresh edit, or a stopped builder, is not stalled."""
import json
import os
import subprocess
import time
import unittest

from helpers import ForemanTestCase

from sampo import bus
from sampo import core as c


class LaneStall(ForemanTestCase):
    ENV = {"FM_STALL_MIN": "0.05", "FM_STALL_CACHE_S": "0"}  # 3 s

    def builder(self, live=True):
        tid = json.loads(self.fm("task", "new", "Built", "--type", "FEATURE", "--tier", "M", "--ac", "ok :: true",
                                 "--step", "work in notes.md", "--interpretation", "Reading 1: a. Reading 2: b.", "--approach", "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a", "--json").stdout)["id"]
        self.path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["builder"] = c.now()
        b.meta["builder_proc"] = (f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}" if live
                                  else f"{bus.host_id()}|999999999|1")
        c.save_brief(p, b)
        self.wip = os.path.join(self.path, "wip.py")
        with open(self.wip, "w") as f:
            f.write("x = 1\n")
        return tid

    def lane_row(self):
        rows = json.loads(self.fm("lane", "list", "--json", env=self.ENV).stdout)["lanes"]
        return next(r for r in rows if r["path"] == os.path.realpath(self.path))

    def test_a_live_lane_with_nothing_new_is_stalled_and_a_fresh_edit_clears_it(self):
        tid = self.builder()
        old = time.time() - 3600
        for root, _, names in os.walk(self.path):
            if ".git" not in root.split(os.sep):
                for n in names:
                    os.utime(os.path.join(root, n), (old, old))
        time.sleep(4)
        self.assertIsNotNone(self.lane_row().get("stalled_min"))
        self.assertIn("STALLED", self.fm("lane", "list", env=self.ENV).stdout)
        nxt = self.fm("next", env=self.ENV).stdout
        self.assertIn(tid, nxt[nxt.index("stalled"):])
        os.utime(self.wip)  # a fresh edit
        self.assertIsNone(self.lane_row().get("stalled_min"))

    def test_a_returned_builder_with_commits_and_a_clean_worktree_is_not_stalled(self):
        self.builder()
        subprocess.run(["git", "-C", self.path, "add", "-A"], check=True)
        subprocess.run(["git", "-C", self.path, "commit", "-qm", "work"], check=True)
        time.sleep(4)
        row = self.lane_row()
        self.assertIn("stalled_min", row)
        self.assertIsNone(row["stalled_min"])
        self.assertNotIn("stalled", self.fm("next", env=self.ENV).stdout)

    def test_a_merged_lane_is_not_stalled(self):
        tid = self.builder()
        c.log_event(c.find_project(self.repo), "lane_merge", task=tid)
        time.sleep(0.1)
        self.assertIsNone(self.lane_row()["stalled_min"])

    def test_the_result_is_cached_and_a_bad_threshold_means_the_default(self):
        from sampo import lanes
        self.builder()
        p = c.find_project(self.repo)
        os.environ["FM_STALL_MIN"] = "0"
        self.addCleanup(os.environ.pop, "FM_STALL_MIN", None)
        self.assertEqual(lanes.stalled(p), {})  # 0 is the default 15 min, not "always"
        os.environ["FM_STALL_MIN"] = "0.0001"
        time.sleep(1)
        self.assertEqual(lanes.stalled(p), {}, "cached: the 60 s old answer stands")
        os.environ["FM_STALL_CACHE_S"] = "0"
        self.addCleanup(os.environ.pop, "FM_STALL_CACHE_S", None)
        self.assertEqual(len(lanes.stalled(p)), 1)

    def test_a_stopped_lane_keeps_its_own_label(self):
        tid = self.builder(live=False)
        time.sleep(4)
        out = self.fm("lane", "list", env=self.ENV).stdout
        self.assertNotIn("STALLED", out)
        self.assertIn(f"fm lane recover {tid}", self.fm("next", env=self.ENV).stdout)


class RecoverAllDormant(ForemanTestCase):
    """T-7786: the same DORMANT reading as lane list, including lanes no automatic recovery can touch."""
    builder = LaneStall.builder

    def dormant(self, status=None):
        from sampo import lanes
        self.fm("init")
        tid = self.builder()
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        old = time.time() - 7 * 3600
        b.meta.update(builder=c.iso(old), updated=c.iso(old))
        if status:
            b.meta["status"] = status
        c.save_brief(p, b, touch=False)
        os.utime(self.wip, (old, old))
        os.utime(os.path.join(self.path, ".git"), (old, old))
        self.assertIn(tid, lanes._slots(p, c.load_briefs(p))[2])
        return p, tid

    def run_all(self, p):
        import contextlib
        import io
        import types
        from unittest import mock
        from sampo import lanes
        buf = io.StringIO()
        with mock.patch.object(lanes, "resume", side_effect=lambda *a, **k: print('{"agent":"fixture"}')) as resume, \
                contextlib.redirect_stdout(buf):
            lanes.recover_all(p, self.repo, types.SimpleNamespace(agent_stopped=False, force=None, json=True))
        return json.loads(buf.getvalue()), resume

    def test_a_dormant_builder_is_offered_once_without_force(self):
        p, tid = self.dormant()
        data, resume = self.run_all(p)
        self.assertEqual([x["id"] for x in data["launch"]], [tid])
        self.assertEqual(data["left"], [])
        resume.assert_called_once()
        self.assertIsNone(resume.call_args.args[3].force)

    def test_a_dormant_blocked_lane_is_left_with_the_reason(self):
        p, tid = self.dormant("blocked")
        data, resume = self.run_all(p)
        resume.assert_not_called()
        self.assertEqual([x["id"] for x in data["left"]], [tid])
        self.assertIn("blocked", data["left"][0]["why"])


class NoBuilderStall(ForemanTestCase):
    """T-11406: an open lane whose builder is gone and that has sat with nothing new past the stall limit is resumed
    by the queue runner's pass if clean. T-7419: a returned dirty lane needs a separate reason to resume.
    A returned lane with commits past its base is the pilot's, and a live builder's lane is not a stall."""
    ENV = {"FM_STALL_MIN": "0.02"}  # 1.2 s

    def lane(self, returned=True, commits=False, live=False, dirty=False):
        tid = json.loads(self.fm("task", "new", "Stalled work", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "s", "--json").stdout)["id"]
        path = json.loads(self.fm("lane", "new", tid, "--json").stdout)["path"]
        if commits:
            with open(os.path.join(path, "work.py"), "w") as f:
                f.write("x = 1\n")
            subprocess.run(["git", "-C", path, "add", "-A"], check=True, capture_output=True)
            subprocess.run(["git", "-C", path, "commit", "-qm", "work"], check=True, capture_output=True)
        if dirty:  # uncommitted work the returned builder left, written before the stall clock starts
            with open(os.path.join(path, "wip.py"), "w") as f:
                f.write("y = 2\n")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        proc = (f"{bus.host_id()}|{os.getpid()}|{bus._proc(os.getpid())[1]}" if live
                else f"{bus.host_id()}|999999999|1")
        b.meta.update(lane=path, builder=c.now(), builder_proc=proc)
        if returned:
            b.meta["builder_returned"] = c.now()
        c.save_brief(p, b)
        os.environ["FM_STALL_MIN"] = "0.02"  # read in this process too: _stall_limit is the limit the runner uses
        self.addCleanup(os.environ.pop, "FM_STALL_MIN", None)
        time.sleep(2)  # the lane is past the stall limit
        return p, c.find_brief(p, tid), path

    def test_a_returned_builder_with_no_commit_is_a_stall_and_resumes(self):
        from sampo import lanes
        p, b, path = self.lane(returned=True, commits=False)
        self.assertGreater(lanes.stalled_no_builder(b), 0)
        why = lanes.resume_cause(p, b)
        self.assertIn("nothing new in its lane", why)

    def test_a_builder_that_never_returned_is_resumed_past_the_stall_limit(self):
        from sampo import lanes
        p, b, path = self.lane(returned=False, commits=False)
        self.assertGreater(lanes.stalled_no_builder(b), 0)
        self.assertTrue(lanes.resume_cause(p, b))

    def test_a_returned_lane_with_commits_is_the_pilots_not_a_stall(self):
        from sampo import lanes
        p, b, path = self.lane(returned=True, commits=True)
        self.assertEqual(lanes.stalled_no_builder(b), 0)
        self.assertNotIn("nothing new in its lane", lanes.resume_cause(p, b))

    def test_a_live_builder_is_not_a_stall(self):
        from sampo import lanes
        p, b, path = self.lane(returned=False, commits=False, live=True)
        self.assertEqual(lanes.stalled_no_builder(b), 0)

    def test_a_stalled_returned_lane_with_uncommitted_work_needs_a_stop_and_quiet(self):
        from unittest import mock
        from sampo import lanes
        p, b, path = self.lane(returned=True, commits=False, dirty=True)
        self.assertGreater(lanes.stalled_no_builder(b), 0)
        with mock.patch.object(lanes, "ORPHAN_QUIET_S", 0):
            self.assertEqual(lanes.resume_cause(p, b), "", "elapsed time alone cannot reclaim returned edits")

        # A run started by this builder with no exit marker records an unknown exit (T-14214: no rc, not a claimed kill).
        with open(os.path.join(p.dir, f"builder-{b.id}.log"), "w") as log:
            log.write(json.dumps({"type": "sampo_start", "builder": b.meta["builder"]}) + "\n")
        self.assertEqual(lanes.run_stop_of(p, b), "unknown exit")
        self.assertEqual(lanes.resume_cause(p, b), "", "the lane is still fresh")
        with mock.patch.object(lanes, "ORPHAN_QUIET_S", 0):
            self.assertIn("uncommitted work", lanes.resume_cause(p, b))
        with open(os.path.join(path, "wip.py")) as work:
            self.assertEqual(work.read(), "y = 2\n")


if __name__ == "__main__":
    unittest.main()
