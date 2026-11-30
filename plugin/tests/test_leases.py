"""T-7341: a lease on a relative .fm-scratch path is keyed on its own worktree. .fm-scratch is git-ignored and per
worktree, so two lanes' report.txt are two files; a bare relative key made the second lane's take collide with the first."""
import os

from test_bus import Base, linked_lane

from sampo import bus


class ScratchLease(Base):
    def test_T7341_a_scratch_file_in_each_lane_takes_its_own_lease_and_is_not_refused_by_the_other(self):
        lanes = {}
        for name, sid in (("agent-a", "sess-a"), ("agent-b", "sess-b")):
            lane = linked_lane(self.repo, name)
            os.makedirs(os.path.join(lane, ".fm-scratch"), exist_ok=True)
            with open(os.path.join(lane, ".fm-scratch", "report.txt"), "w") as f:
                f.write("report\n")
            lanes[sid] = lane
        for sid, lane in lanes.items():
            r = self.fm("lease", "take", ".fm-scratch/report.txt", cwd=lane, check=False,
                        env={"CLAUDE_CODE_SESSION_ID": sid})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        files = sorted(v["file"] for v in bus._leases().values())
        self.assertEqual(len(files), 2, files)
        for lane in lanes.values():
            self.assertTrue(any(f.startswith(os.path.realpath(lane) + os.sep) and f.endswith(".fm-scratch/report.txt")
                                for f in files), (lane, files))

    def test_T7341_an_edit_in_scratch_is_keyed_by_its_worktree_path_not_the_bare_relative_one(self):
        p = self.project()
        lane = linked_lane(self.repo, "agent-c")
        path = os.path.join(lane, ".fm-scratch", "note.md")
        self.assertEqual(bus._lease_rel(p, path), os.path.realpath(path),
                         "a scratch file's key is the resolved path in its own worktree")
        self.assertEqual(bus._lease_rel(p, os.path.join(p.root, "mod.py")), "mod.py", "tracked files keep their relative key")
        alias = os.path.join(lane, "alias")
        os.symlink(os.path.join(lane, ".fm-scratch"), alias)
        self.assertEqual(bus._lease_rel(p, os.path.join(alias, "note.md")), bus._lease_rel(p, path),
                         "a symlink to the scratch folder keys the same file as the folder itself")

    def test_T7341_a_denied_edit_refuses_the_other_lanes_scratch_file_and_never_its_own(self):
        p = self.project()
        lanes = {}
        for name, sid in (("agent-a", "sess-a"), ("agent-b", "sess-b")):
            lane = linked_lane(self.repo, name)
            os.makedirs(os.path.join(lane, ".fm-scratch"), exist_ok=True)
            with open(os.path.join(lane, ".fm-scratch", "report.txt"), "w") as f:
                f.write("report\n")
            lanes[sid] = lane
            r = self.fm("lease", "take", ".fm-scratch/report.txt", cwd=lane, check=False,
                        env={"CLAUDE_CODE_SESSION_ID": sid})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a_file = os.path.join(lanes["sess-a"], ".fm-scratch", "report.txt")
        b_file = os.path.join(lanes["sess-b"], ".fm-scratch", "report.txt")
        pl = {"session_id": "sess-b", "tool_name": "Edit"}
        self.assertIsNone(bus.conflict(pl, p, b_file), "a lane's own scratch file is not refused")
        self.assertIsNotNone(bus.conflict(pl, p, a_file), "the other lane's scratch file is refused")
