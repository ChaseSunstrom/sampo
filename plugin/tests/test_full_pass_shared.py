"""T-5099: a clean whole run can serve both release and behind verification on exactly its committed tree."""
# map-links: plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py
import json
import os
import shlex
from unittest import mock

from test_postmerge import PmCase

from sampo import core as c
from sampo import lanes, release


class FullPassShared(PmCase):
    def setUp(self):
        super().setUp()
        script = os.path.join(self.tmp, "suite.py")
        with open(script, "w") as f:
            f.write(f"with open({self.mark!r}, 'a') as out: print('full', file=out)\n")
        self.command = f"python3 {script}"
        self.env(FM_POSTMERGE_CMD=self.command, FM_POSTMERGE_SHAPE=f"echo shape >> {self.mark}")
        self.tid = self.task()
        self.lane("one")
        self.sha = self.merge("one", self.tid)
        self.tree = self.git("rev-parse", "HEAD^{tree}")
        self.full = os.path.join(lanes._pm_dir(self.p), ".full.json")

    def record_ship(self):
        release._record_pass(self.p, self.repo, self.sha, self.tree, self.command, shlex.split(self.command))
        return lanes.pm_full_passes(self.p)[-1]

    def test_one_ship_receipt_also_covers_the_merge_and_later_release(self):
        receipt = self.record_ship()
        self.assertTrue(lanes.pm_verify(self.p, self.repo, self.sha))
        self.assertEqual(self.ran(), [])
        row = self.rec(self.sha)
        self.assertEqual((row["state"], row["reused_from"], row["uncached"]), ("green", self.sha, True))
        self.assertEqual(c.find_brief(self.p, self.tid).meta["lane_verified"], self.sha)
        self.assertIn("reused", c.find_brief(self.p, self.tid).section("Log"))
        self.assertFalse(lanes._pm_uncached_due(self.p))
        self.assertIn(self.tree, release._proof_trees(self.p, self.repo, self.command, {}))
        self.assertEqual(lanes.pm_full_passes(self.p), [receipt], "reuse must not refresh the receipt")

    def test_same_tree_new_commit_can_cover_two_pending_tasks_without_freshening_the_proof(self):
        source = self.record_ship()
        self.git("commit", "--allow-empty", "-qm", "metadata only")
        next_sha = self.git("rev-parse", "HEAD")
        second = self.task("next")
        lanes.pm_record(self.p, next_sha, second, self.repo, spawn=False)
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), [])
        self.assertEqual([self.rec(s)["state"] for s in (self.sha, next_sha)], ["green", "green"])
        self.assertEqual(lanes._pm_anchor(self.p, self.repo, lanes.pm_records(self.p)), next_sha)
        receipt = lanes.pm_full_passes(self.p)[-1]
        self.assertEqual((receipt["reused_from"], receipt["at"]), (self.sha, source["at"]))
        self.assertTrue(lanes._pm_green_at(self.p, self.repo, next_sha))
        self.assertEqual(len(lanes.pm_full_passes(self.p)), 2)
        self.assertEqual(self.ran(), [])

    def test_changed_home_and_ancestor_git_invalidate_shared_full_results(self):
        parent = os.path.join(self.tmp, "outside")
        home = os.path.join(parent, "one")
        other = os.path.join(parent, "two")
        for folder in (home, other):
            os.makedirs(folder)
        with mock.patch.dict(os.environ, {"HOME": home}):
            self.record_ship()
            self.assertIsNotNone(lanes._pm_shared_pass(self.p, self.repo, self.sha))
            for key in ("HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
                with self.subTest(key=key), mock.patch.dict(os.environ, {key: other}):
                    self.assertIsNone(lanes._pm_shared_pass(self.p, self.repo, self.sha))
                    self.assertNotIn(self.tree, release._proof_trees(self.p, self.repo, self.command, {}))
            os.mkdir(os.path.join(parent, ".git"))
            self.assertIsNone(lanes._pm_shared_pass(self.p, self.repo, self.sha))
            self.assertNotIn(self.tree, release._proof_trees(self.p, self.repo, self.command, {}))

    def test_strict_proof_rejects_a_changed_home_even_when_the_commit_matches(self):
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        self.record_ship()
        self.assertIn(self.tree, release._proof_trees(self.p, self.repo, self.command, {}))
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": self.tmp + "/different"}):
            self.assertNotIn(self.tree, release._proof_trees(self.p, self.repo, self.command, {}))
            self.assertEqual(lanes.pm_strict_passes(self.p, self.repo), {})

    def test_wrong_tree_command_environment_or_incomplete_run_always_misses(self):
        row = self.record_ship()
        for change in (dict(env="other"), dict(cmd="something else"), dict(tree="0"*40), dict(sha=self.base),
                       dict(at="2001-01-01T00:00:00Z"), dict(at="2099-12-01T00:00:00Z"), dict(at=None),
                       dict(after_reverts=["a"]), dict(partial=True), dict(cached=True), dict(flaky=["m.A"]),
                       dict(narrowed=True), dict(unrelated=["m.B"]), dict(complete=False)):
            with self.subTest(change=change):
                c.write_atomic(self.full, json.dumps([dict(row, **change)]))
                self.assertIsNone(lanes._pm_shared_pass(self.p, self.repo, self.sha))
        c.write_atomic(self.full, json.dumps([row]))
        self.lane("two")
        other = self.merge("two", self.task("next"))
        self.assertTrue(lanes._pm_green_at(self.p, self.repo, other))
        self.assertEqual(self.ran(), ["shape", "full"])

    def test_reconstructed_tree_and_prior_red_require_a_new_run(self):
        self.record_ship()
        lanes.pm_set(self.p, self.sha, ship_red={"sha": self.sha, "classes": ["m.A"]})
        lanes.pm_verify(self.p, self.repo, self.sha)
        self.assertEqual(self.ran(), ["shape", "full"])
        lanes.pm_set(self.p, self.sha, state="pending", ship_red=None, after_reverts=[self.base])
        with mock.patch.object(lanes, "_pm_rebuild", return_value=True):
            lanes.pm_verify(self.p, self.repo, self.sha)
        self.assertEqual(self.ran(), ["shape", "full"]*2)

    def test_ineligible_pass_neither_proves_a_release_nor_anchors_its_cached_run(self):
        source = self.record_ship()
        current = dict(source, sha=self.base, tree=self.git("rev-parse", self.base + "^{tree}"), cached=True)
        with mock.patch.object(lanes, "pm_full_passes", return_value=[source, current]):
            self.assertEqual(set(release._proof_trees(self.p, self.repo, self.command, {})),
                             {source["tree"], current["tree"]})
        for change in (dict(at="2099-01-01T00:00:00Z"), dict(partial=True), dict(narrowed=True),
                       dict(after_reverts=[self.base]), dict(unrelated=["m.B"]), dict(flaky=["m.A"]),
                       dict(behind_flaky=True), dict(complete=False), dict(tree="missing"), dict(sha=None),
                       dict(sha=self.base), dict(cached=""), dict(checks=[])):
            with self.subTest(change=change), mock.patch.object(
                    lanes, "pm_full_passes", return_value=[dict(source, **change), current]):
                self.assertEqual(release._proof_trees(self.p, self.repo, self.command, {}), {})

    def test_cached_run_via_environment_is_never_an_uncached_pass(self):
        with mock.patch.dict(os.environ, {"SAMPO_CACHE_FULL": "1"}):
            self.assertTrue(self.record_ship()["cached"])
        self.assertIsNone(lanes._pm_shared_pass(self.p, self.repo, self.sha))

    def test_requeued_batch_never_uses_a_previous_heads_same_tree_receipt(self):
        self.record_ship()
        self.git("commit", "--allow-empty", "-qm", "metadata only")
        second = self.git("rev-parse", "HEAD")
        lanes.pm_record(self.p, second, self.task("next"), self.repo, spawn=False)
        lanes.pm_set(self.p, second, requeued=True, after_reverts=[self.base])
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.ran(), ["shape", "full"])

    def test_concurrent_claim_change_cannot_receive_verification_or_brief_credit(self):
        self.record_ship()
        real = lanes.pm_set
        def change(p, sha, **kw):
            if kw.get("reused_from"):
                real(p, sha, state="conflict")
            return real(p, sha, **kw)
        with mock.patch.object(lanes, "pm_set", side_effect=change):
            self.assertFalse(lanes.pm_verify(self.p, self.repo, self.sha))
        self.assertEqual(self.rec(self.sha)["state"], "conflict")
        self.assertNotIn("lane_verified", c.find_brief(self.p, self.tid).meta)
        self.assertEqual(self.ran(), [])

    def test_strict_release_and_close_agree_on_the_evidence(self):
        c.write_atomic(os.path.join(self.p.dir, "run.require-proof"), "")
        row = self.record_ship()
        legacy = dict(row)
        legacy.pop("complete")
        # An apparently green record cannot rescue a mismatched, partial or pre-migration receipt.
        recs = {self.sha: dict(state="green", uncached=True, at=row["at"])}
        for change in (legacy, dict(row, env="wrong"), dict(row, cmd="wrong"), dict(row, partial=True),
                       dict(row, sha=self.base), dict(row, cached=True), dict(row, complete=False)):
            with self.subTest(change=change):
                c.write_atomic(self.full, json.dumps([change]))
                self.assertEqual(release._proof_trees(self.p, self.repo, self.command, recs), {})
                self.assertFalse(lanes._pm_anchor(self.p, self.repo, recs))
        c.write_atomic(self.full, json.dumps([row]))
        self.assertIn(self.tree, release._proof_trees(self.p, self.repo, self.command, recs))
        self.assertEqual(lanes._pm_anchor(self.p, self.repo, recs), self.sha)

    def test_release_sees_the_tree_actually_under_test_during_a_batch(self):
        self.lane("two")
        head = self.merge("two", self.task("second"))
        tree = self.git("rev-parse", "HEAD^{tree}")
        seen = []
        def probe(*args, **kw):
            active = self.rec(self.sha)
            seen.append((active["state"], active["run_at"]))
            with mock.patch.object(c, "wait_while") as wait:
                release._verify_on_tree(self.p, self.repo, self.command, tree)
                self.assertEqual(wait.call_count, 1)
                release._verify_on_tree(self.p, self.repo, self.command, self.tree)
                self.assertEqual(wait.call_count, 1, "the claimed oldest merge is not the tree under test")
            return True
        with mock.patch.object(lanes, "_pm_green_at", side_effect=probe):
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(seen, [("running", head)])
        self.assertEqual(self.rec(self.sha)["state"], "green")
