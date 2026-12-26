"""A local queue can be classified, reviewed and monitored with no providers or task mutations."""
# map-links: plugin/lib/sampo/steward.py, plugin/lib/sampo/steward_dup.py, plugin/lib/sampo/steward_gate.py, plugin/lib/sampo/steward_stall.py
from pathlib import Path
import time
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, models, steward, steward_dup, steward_gate, steward_stall


class Queue(SampoTestCase):
    def test_cpu_only_advice_on_a_fresh_queue_neither_folds_nor_updates_a_task(self):
        self.fm("init")
        p = c.find_project(self.repo)
        title = "Repair parser timeout when restoring jobs"
        for tid in ("T-0101", "T-0102"):
            b = c.Brief.new(tid, title, "FIX", "S", status="planned")
            b.add_ac("All interrupted jobs resume and the parser completes")
            c.save_brief(p, b)
        def snapshot():
            return {path: path.read_bytes() for path in Path(p.dir, "tasks").glob("*.md")}
        old = snapshot()
        now = time.time()
        records = [dict(ts=c.iso(now - 4000), event="accepted", task="T-0101")]
        with mock.patch.object(models, "complete", side_effect=AssertionError), \
                mock.patch.object(models, "registry", side_effect=AssertionError):
            verdict = steward.classify(p, title)
            self.assertEqual(verdict["source"], "priors")
            self.assertIn(verdict["tier"], c.TIERS)
            self.assertIn(verdict["type"], steward.TYPE_LABELS)
            pair, = steward_dup.run(p)
            self.assertEqual((pair["kind"], pair["keep"], pair["fold"]), ("duplicate", "T-0101", "T-0102"))
            self.assertEqual(steward_gate.pick(p, b, ["parser.py"], ""), {})
            self.assertEqual(steward_stall.monitor(records, now)[0]["task"], "T-0101")
        self.assertEqual(snapshot(), old)
