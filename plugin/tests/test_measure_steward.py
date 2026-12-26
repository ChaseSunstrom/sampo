"""The actual exam producer and both measure readers must agree on the denominator and units."""
# map-links: plugin/lib/sampo/steward_exam.py, plugin/lib/sampo/measure.py
import json

from helpers import SampoTestCase
from test_steward_exam import Exam
from sampo import core as c


class ExamToMeasure(SampoTestCase):
    def test_an_empty_exam_does_not_zero_the_next_scored_window(self):
        self.fm("init")
        self.fm("steward", "exam")
        Exam.plant(self, c.find_project(self.repo))
        scored = json.loads(self.fm("steward", "exam", "--json").stdout)["heads"]
        for name, key, pick in (("steward-ms", "p50_ms", max), ("steward-heldout", "heldout", min)):
            result = json.loads(self.fm("measure", name, "--json").stdout)
            expected = pick(h[key] for h in scored.values() if h[key] is not None)
            self.assertEqual(result["median"], round(expected, 2))
