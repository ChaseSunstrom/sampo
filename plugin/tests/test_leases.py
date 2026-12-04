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


class UnionLease(Base):  # T-9041: a lease on a union-merged file (CHANGELOG.md) parks no lane; an ordinary file still does
    def test_T9041_a_builder_lease_on_a_union_file_never_parks_another_lane(self):
        from types import SimpleNamespace
        from sampo import lanes as slanes
        p = self.project()
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("CHANGELOG.md merge=union\n")
        data = {}
        bus._claim(data, p, "sess-a", "T-0001", "CHANGELOG.md", "*", 600, by="lane")
        bus._claim(data, p, "sess-a", "T-0001", "mod.py", "*", 600, by="lane")
        bus._write_leases(data)
        other = SimpleNamespace(id="T-0002")
        self.assertEqual(slanes._lease_clashes(p, other, ["CHANGELOG.md"], {}), [],
                         "a union file's lease never refuses or parks another lane")
        self.assertEqual(len(slanes._lease_clashes(p, other, ["mod.py"], {})), 1,
                         "an ordinary file's builder lease still parks another lane")

    def test_a_builder_lease_on_a_merge_driver_file_never_parks_another_lane(self):
        """2026-12-04: a builder's MASTER.md::* lease held 2 accepted lanes out of a fast merge; MASTER.md merges by the
        sampo-map driver, so it keeps no two lanes apart."""
        from types import SimpleNamespace
        from sampo import lanes as slanes
        p = self.project()
        with open(os.path.join(self.repo, ".gitattributes"), "w") as f:
            f.write("MASTER.md merge=sampo-map\n")
        with open(os.path.join(self.repo, ".git", "config"), "a") as f:
            f.write('[merge "sampo-map"]\n\tdriver = true %O %A %B\n')
        data = {}
        bus._claim(data, p, "sess-a", "T-0001", "MASTER.md", "*", 600, by="lane")
        bus._write_leases(data)
        self.assertEqual(slanes._lease_clashes(p, SimpleNamespace(id="T-0002"), ["MASTER.md"], {}), [])


class AcceptedLaneLease(Base):  # T-10713: a finished, accepted lane lands; the builder holding the lease merges trunk later
    def test_an_accepted_lane_is_never_held_by_another_builders_function_lease(self):
        """2026-12-04 13:05: three accepted lanes in a row were refused because builders started an hour earlier leased
        the functions they change (fm5 lost three the same way at 10:21). Landing first: the accepted lane merges, and
        the builder that holds the lease merges trunk on its return as for any moved base."""
        from types import SimpleNamespace
        from sampo import lanes as slanes
        p = self.project()
        data = {}
        bus._claim(data, p, "sess-a", "T-0001", "mod.py", "*", 600, by="lane")
        bus._write_leases(data)
        accepted = SimpleNamespace(id="T-0002", meta={"accepted_at": "1796400000.0"})
        building = SimpleNamespace(id="T-0003", meta={})
        self.assertEqual(slanes._lease_clashes(p, accepted, ["mod.py"], {}), [], "an accepted lane is never held")
        self.assertEqual(len(slanes._lease_clashes(p, building, ["mod.py"], {})), 1, "a lane not yet accepted still is")
