"""A priority fix can land independently even when the rest of the batch cannot pass."""
# map-links: plugin/lib/sampo/train.py
from pathlib import Path

from test_express_lane import ExpressBase

from sampo import core as c


class FirstTrain(ExpressBase):
    def test_gated_performance_fix_lands_before_the_other_work_and_survives_its_red_gate(self):
        other, fix = self.made(2)
        self.fm("task", "set", fix, "type=PERFORMANCE")
        self.queue(other, fix)
        self.fm("check", "add", "test ! -f 1.txt")
        result = self.land("--batch", "2", check=False)
        self.assertEqual(self.trains(result)[:2], [fix, other], result.stderr)
        self.assertTrue(Path(self.repo, "2.txt").is_file())
        self.assertFalse(Path(self.repo, "1.txt").exists())
        self.assertEqual(self.brief(fix).status, "done")
        self.assertNotEqual(self.brief(other).status, "done")
        ledger = c.ledger_tail(c.find_project(self.repo), 50, ["land_train"])
        self.assertEqual([(d["lanes"], d["express"]) for e in ledger
                          if (d := e["data"]).get("lanes")], [([fix], [fix])])
