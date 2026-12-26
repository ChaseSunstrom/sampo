"""The selected-generation measure uses distinct generation fractions, never a job count."""
import json
import time

from helpers import ForemanTestCase
from sampo import core as c, measure


class Generations(ForemanTestCase):
    def test_rollover_replay_empty_and_bounds(self):
        self.fm("init")
        p = c.find_project(self.repo)
        name = "generation-landed-share"
        self.assertEqual(self.fm("measure", name, "--min", "0", check=False).returncode, 1)
        now = time.time()
        c.log_event(p, "kalevala_landed", data={"gen": 1, "share": 1}, ts=c.iso(now - 90000))
        for gen, fraction in [(2, .4), (2, .4), (3, .8), (4, True), (5, -1), (6, 2)]:
            c.log_event(p, "kalevala_landed", data={"gen": gen, "share": fraction})
        c.log_event(p, "kalevala_landed", data={"gen": 7, "share": 1}, ts=c.iso(now + 600))
        val = measure.summary(p, name, now=now)
        self.assertEqual((val["value"], val["count"]), (.6, 2))
        result = self.fm("measure", name, "--min", ".6", "--json")
        self.assertEqual(json.loads(result.stdout)["median"], .6)
        self.assertEqual(self.fm("measure", name, "--min", ".61", check=False).returncode, 1)
