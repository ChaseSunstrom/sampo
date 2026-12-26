"""T-4308. A staged land and its full verification must together cover the shipped tree."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/lanes.py plugin/lib/sampo/release.py
import os
from unittest import mock

from test_train_live import FrontCase
from sampo import core as c, lanes, release, train


class StagedChecks(FrontCase):
    def publish(self):
        self.base = self.git("rev-parse", "HEAD")
        tip = train._run(self.p, self.repo, [self.make(1)], defer_verify=True)["tip"]
        self.assertEqual(self.writes.read_text().splitlines(), ["front"])
        self.assertIsNone(self.verified())
        return tip

    def verified(self):
        return release._verified(self.p, self.repo, "sh suite.sh", self.base, "")[0]

    def test_one_full_run_and_each_extra_gate_once_suffice_on_the_same_tree(self):
        tip = self.publish()
        lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.writes.read_text().splitlines(), ["front", "behind"])
        self.assertEqual(self.verified(), tip)
        self.assertEqual(self.writes.read_text().splitlines(), ["front", "behind"])
        c.update_meta(self.p, checks=["sh suite.sh", self.front, self.other, "false"])
        self.assertIsNone(self.verified())

    def test_missing_expired_or_foreign_front_evidence_cannot_complete_the_proof(self):
        tip = self.publish()
        lanes.pm_run(self.p, self.repo)
        front = lanes.pm_records(self.p)[tip]["front"]
        self.assertEqual(self.verified(), tip)
        for change in (None, [], {}, dict(front, at="2000-01-01T00:00:00Z"), dict(front, env="other"),
                       dict(front, sha=self.base), dict(front, tree="a" * 40), dict(front, passed="bad"),
                       dict(front, passed=[{}]), dict(front, passed=[])):
            with self.subTest(change=change):
                lanes.pm_set(self.p, tip, front=change)
                self.assertIsNone(self.verified())

    def test_only_the_final_merged_head_received_front_checks(self):
        ids = [self.make(1), self.make(2)]
        tip = train._run(self.p, self.repo, ids, defer_verify=True)["tip"]
        records = lanes.pm_records(self.p)
        self.assertEqual(len(records), 2)
        self.assertEqual([s for s, r in records.items() if r.get("front")], [tip])

    def test_an_override_does_not_erase_the_omitted_suite(self):
        with mock.patch.dict(os.environ, FM_POSTMERGE_CMD="true"):
            tip = self.publish()
            self.assertEqual(lanes.pm_records(self.p)[tip]["behind"], ["sh suite.sh", self.other])
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.writes.read_text().splitlines(), ["front", "behind"])
        self.assertTrue(os.path.isfile(self.suite))
