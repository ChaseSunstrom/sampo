"""T-10707: a recorded real fast-merge batch (plugin/tests/fixtures/fastmerge/) replayed in shadow: the lanes' tips, trunk's
tip, the affected template and the run-cache snapshot are the batch's own, read from the fixture. The replay's merges are
real git on a scratch tree at the recorded base; the test runs are the recorded ones (no suite runs here)."""
import os
import subprocess
import time
import types
import unittest

import fastmerge_batch as fb
from helpers import LIB  # noqa: F401: puts plugin/lib (the sampo package) on sys.path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _has(sha):
    return subprocess.run(["git", "-C", ROOT, "cat-file", "-e", sha + "^{commit}"], capture_output=True).returncode == 0


class RecordedBatch(unittest.TestCase):
    def setUp(self):
        self.fx = fb.load()

    def test_fixture_shape(self):
        fx = self.fx
        self.assertEqual(fx["template"], "python3 plugin/tests/run.py {names}")
        self.assertEqual([r["id"] for r in fx["merged"]], ["T-10733", "T-10723", "T-9594"])
        self.assertEqual(sorted(fx["refused"]), ["T-10713", "T-10727", "T-10731", "T-10732"])
        self.assertEqual(len(fx["trunk_reds"]), 16)
        self.assertTrue(all(r["files"] for r in fx["merged"]), "every recorded lane names the files it changed")
        snap = fx["run_cache"]
        self.assertEqual(len(snap["classes"]) + len(snap["absent"]), 16, "each trunk red is cached green or absent (red)")
        self.assertTrue(all(i < len(snap["paths"]) for recs in snap["classes"].values() for r in recs for i in r[2]))

    def test_commits_are_the_recorded_ones(self):
        fx = self.fx
        shas = [fx["base"], fx["trunk_tip"]] + [r["tip"] for r in fx["merged"]] + [r["fork"] for r in fx["merged"]]
        if not all(_has(s) for s in shas):
            self.skipTest("the recorded commits are not in this clone (the replay needs the batch's own history)")
        for r in fx["merged"]:
            self.assertEqual(subprocess.run(["git", "-C", ROOT, "merge-base", "--is-ancestor", r["tip"], fx["trunk_tip"]],
                                            capture_output=True).returncode, 0, r["id"] + " is on trunk's recorded tip")
            diff = subprocess.run(["git", "-C", ROOT, "diff", "--name-only", r["fork"], r["tip"]],
                                  capture_output=True, text=True, check=True).stdout.split()
            self.assertEqual(sorted(diff), sorted(r["files"]), r["id"] + " changes the recorded files")

    def test_recorder_reads_the_same_batch(self):
        """record() rebuilds the fixture from git and the ledger event: the same lanes, tips and forks as the file."""
        fx = self.fx
        if not _has(fx["trunk_tip"]):
            self.skipTest("the recorded commits are not in this clone")
        lanes = fb._lanes(ROOT, fx["base"], fx["trunk_tip"])
        for r in fx["merged"]:
            self.assertEqual(lanes[r["id"]], (r["tip"], r["fork"]), r["id"])

    def test_replay_verdict_is_fast(self):
        """The verdict step of the recorded batch: a class red on both sides is forgiven, none is new."""
        from sampo import fastmerge
        t0 = time.monotonic()
        reds = set(self.fx["trunk_reds"])
        new, forg = fastmerge.verdict(("red", reds, ""), ("red", reds, ""))
        self.assertEqual((new, forg), (set(), reds))
        self.assertLess(time.monotonic() - t0, 1.0)


def _red_output(classes):
    """A red run's output as unittest prints it, one FAIL line per class (the names _judge reads back)."""
    lines = [f"FAIL: test_it ({k}.test_it)" for k in sorted(classes)]
    return "\n".join(lines) + f"\n\nFAILED (failures={len(lines)})\n"


class TrainReplay(unittest.TestCase):
    """T-14943: the same recorded batch through the train's cull and the test runner's cache, from the fixture alone: each
    lane gets its verdict in seconds. A made-up batch hid what the real one has: 16 classes red on trunk, one of them in a
    module a lane changed, and cached greens that read thousands of files."""

    def setUp(self):
        self.fx = fb.load()
        self.files = {r["id"]: r["files"] for r in self.fx["merged"]}
        self.reds = set(self.fx["trunk_reds"])

    def cull(self, broke=None):
        """The train's parks for the batch when trunk's reds are red in every tree, and `broke` {class: lane} where its lane is."""
        from sampo import train
        broke, runs = broke or {}, []

        def shape(sel, fresh=False):
            runs.append(tuple(sel))
            selected_reds = self.reds | {k for k, i in broke.items() if i in sel}
            # each run names its failing tests, as a real one does: a base with none excuses no lane (train._base_covers)
            return train.ShapeVerdict("red", ", ".join(sorted(selected_reds)), 60.0, ids=tuple(k + ".test_replay" for k in sorted(selected_reds)))

        def base(k):
            return train.ShapeVerdict("red", k, 5.0, ids=(k + ".test_replay",)) if k in self.reds else train.ShapeVerdict("green", "", 5.0)
        own = lambda sel: [os.path.basename(f)[:-3] for i in sel for f in self.files[i]  # noqa: E731
                           if f.startswith("plugin/tests/test_")]
        t0 = time.monotonic()
        got = train._shape_cull(list(self.files), shape, base_rerun=base, own_sel=own, own=own(self.files))
        self.assertLess(time.monotonic() - t0, 10, "the verdicts need no run of their own")
        self.assertLess(len(runs), 12, "the search is bounded")
        return {i: names for i, (_, names) in got.items()}

    def test_a_red_output_of_the_batch_is_read_whole(self):
        from sampo import train
        self.assertEqual(set(train._failed(_red_output(self.reds))), self.reds)
        self.assertEqual(train._mod("test_lanes.PostMergeVerify"), "test_lanes")

    def test_trunks_reds_park_no_lane_but_the_one_that_changed_the_red_test(self):
        self.assertEqual(self.cull(), {"T-10733": "test_lanes.PostMergeVerify"},
                         "T-10733 changed test_lanes.py: its red there stays its own, trunk red or not")

    def test_a_lane_that_breaks_a_class_is_named_among_trunks_reds(self):
        got = self.cull({"test_selfgate.PipelineRatchet": "T-10723"})
        self.assertEqual(got, {"T-10733": "test_lanes.PostMergeVerify", "T-10723": "test_selfgate.PipelineRatchet"})

    def test_the_runners_cache_serves_no_trunk_red_and_reruns_what_a_lane_changed(self):
        import json
        import tempfile
        import run
        snap = self.fx["run_cache"]
        tree = lambda changed=(): lambda p: "new" if p.split("::")[0].lstrip("?") in changed else "old"  # noqa: E731
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cache.json")
            with open(path, "w") as f:
                json.dump({"gen": 1, "paths": snap["paths"], "classes": snap["classes"]}, f)
            gen, recs = run.load_cache(path, self.fx["trunk_reds"])
        self.assertEqual((gen, sorted(recs)), (1, sorted(snap["classes"])))
        for rows in recs.values():  # the digest covers this runner's own bytes: stamped for the recorded tree as it stands
            for row in rows:
                row[0] = run.digest(row[2], tree())
        hit, _ = run._matching_records(self.fx["trunk_reds"], recs, tree())
        self.assertEqual(sorted(hit), sorted(snap["classes"]), "the same tree: each cached green is served")
        self.assertFalse(set(hit) & set(snap["absent"]), "a class with no green record is run")
        hit, _ = run._matching_records(self.fx["trunk_reds"], recs, tree(self.files["T-9594"]))
        self.assertEqual(hit, {}, "T-9594 changes lanes.py, test_postmerge.py and test_run.py: each record read one of them")


class ShadowReplay(unittest.TestCase):
    """The recorded batch through the quick land's own steps on real git: each lane merged into a scratch tree at the
    recorded base (train's merge and compile smoke), the touched tests judged by fastmerge's interaction grouping and its
    verify rounds. The test runs are the recorded outcomes (trunk's reds on both sides), so the replay checks the
    verdicts and the merge's result, not the suite's speed: its wall time is measured against the recorded one."""

    def setUp(self):
        self.fx = fb.load()
        if not _has(self.fx["trunk_tip"]) or not all(_has(r["tip"]) for r in self.fx["merged"]):
            self.skipTest("the recorded commits are not in this clone (the replay needs the batch's own history)")

    def test_verdicts_and_merged_tree(self):
        from unittest import mock

        from sampo import core as c
        from sampo import fastmerge
        fx = self.fx
        reds = set(fx["trunk_reds"])
        out = _red_output(reds)
        p = c.find_project(ROOT)
        live = [(types.SimpleNamespace(id=r["id"], title=r["id"], meta={}), r["tip"]) for r in fx["merged"]]
        refused, stats = {}, {}
        t0 = time.monotonic()
        with mock.patch.object(fastmerge, "_run", return_value=(1, out)), \
                mock.patch.object(fastmerge, "_run_trunk", return_value=(1, out)):
            kept, forgiven, tip = fastmerge._judged(p, ROOT, fx["base"], live, fx["template"], refused, stats)
        elapsed = time.monotonic() - t0
        self.assertEqual([b.id for b, _, _ in kept], [r["id"] for r in fx["merged"]], "every recorded lane lands")
        self.assertEqual(refused, {}, "no lane is refused by the replay's verdicts")
        self.assertEqual(forgiven, reds, "every class red on both sides is trunk's, none is new")
        self.assertEqual(stats.get("fallback", ""), "", "the interaction grouping answered for every lane")
        self.assertEqual(subprocess.run(["git", "-C", ROOT, "rev-parse", tip + "^{tree}"], capture_output=True,
                                        text=True).stdout, subprocess.run(["git", "-C", ROOT, "rev-parse",
                                        fx["trunk_tip"] + "^{tree}"], capture_output=True, text=True).stdout,
                         "the merged tree is the recorded trunk tip's tree")
        self.assertLess(elapsed, fx["secs"], f"the replay's own steps ({elapsed:.0f} s) fit the recorded run's time")


if __name__ == "__main__":
    unittest.main()
