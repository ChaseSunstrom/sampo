"""T-5369 (catch-it-earlier for T-4984): the cap judged whole folders, and the doctor named only the lanes' folders. The
gate's own dead incremental state and crates no run used sat in its folder, unsized and unnamed, until the disk ran low.
"""
import os
import time
import unittest.mock as mock

from test_cargo_disk import RustCase
from test_lane_cargo_target import write

from sampo import core as c
from sampo import lanes, tidy


class GateFolderArtifacts(RustCase):
    def stable(self, hours_old):
        """The gate's stable folder and its lock, as old as its last run (what test_cargo_disk's TheGateFolders builds)."""
        gate = c.cargo_gate_dir(self.slug)
        self.fake(os.path.join(gate, "debug", "deps", "x.rlib"), hours_old)
        then = time.time() - hours_old * 3600
        lock = os.path.join(self.base, c.GATE_LOCK)
        write(lock, "")
        for mark in (gate, lock):
            os.utime(mark, (then, then))
        return gate

    def test_folder_artifacts_the_gate_entries_no_run_uses_are_sized_and_named_and_the_cap_leaves_the_gate(self):
        gate = self.stable(2)  # the gate was last used two hours ago
        f = lambda rel, hours: self.fake(os.path.join(gate, *rel.split("/")), hours, blocks=4)
        dead = [f("debug/deps/worker-a-bbbb", 72), f("debug/.fingerprint/worker-a-bbbb/bin-worker-a", 72),
                f("debug/incremental/worker-a-1xyz/s-abc/dep-graph.bin", 3)]
        live = f("debug/deps/worker-a-cccc", 2)
        names = ["debug/deps/worker-a-bbbb", "debug/.fingerprint/worker-a-bbbb", "debug/incremental/worker-a-1xyz"]
        # The cache cap charges allocated regular files. Nested directories can also
        # occupy blocks, which belong to the physical footprint reported separately.
        want = sum(os.lstat(path).st_blocks * 512 for path in dead)

        # the crates' ages count only on a disk that keeps access times, and the test's temp folder may be on one that doesn't
        self.enterContext(mock.patch.object(lanes, "_noatime", return_value=False))
        sweep = lanes.sweep_gate_stale(self.p, held=[], dry=True)
        self.assertEqual(sorted(n for n, _ in sweep["removed"]), sorted(names), "each dead entry is named, the live crate is not")
        self.assertEqual(sweep["bytes"], want, "and sized: each stale file contributes exactly its allocated blocks")
        self.assertTrue(all(os.path.exists(p) for p in dead) and os.path.exists(live), "dry: nothing removed")

        found = lanes.cargo_cache_findings(self.p, False, [], tidy.finding)
        sweeps = [x for x in found if x["kind"] == "cargo_gate_sweep"]
        self.assertEqual(len(sweeps), 1, found)
        self.assertIn(f"3 gate build entries no run used ({lanes.human(want)})", sweeps[0]["detail"])

        self.assertEqual(lanes.prune_cargo_cache(self.p, held=[])["removed"], [], "the lane cap never takes the gate's folder")
        self.assertTrue(os.path.isdir(gate) and os.path.exists(live), "the cap leaves the gate and its live crate alone")
        self.assertTrue(all(os.path.exists(p) for p in dead), "the cap alone removes no gate entry")
