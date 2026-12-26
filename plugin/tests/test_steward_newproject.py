"""A fresh project's status and answers agree, including a damaged shared model."""
# map-links: plugin/lib/sampo/steward_exam.py, plugin/lib/sampo/steward_base.py, plugin/lib/sampo/steward.py
import json
from pathlib import Path

from helpers import SampoTestCase
from sampo import core as c, steward, steward_base, steward_exam


class Fresh(SampoTestCase):
    def test_shared_prior_on_a_fresh_checkout_never_claims_project_training(self):
        self.fm("init")
        p = c.find_project(self.repo)
        rows = [c.Brief.new(f"T-{n:04d}", "klaxon runtime", "FIX", "S", status="done") for n in range(24)]
        heads, counts = steward.tally(p, briefs=rows)
        path = Path(steward_base.path())
        path.write_text(json.dumps(dict(heads=heads, trained_on={**counts, "extra": "unexpected"})))
        data = steward_exam.status(p)
        self.assertEqual((data["source"], data["shared_rows"]), ("shared", 24))
        self.assertEqual(data["heads"]["intake-type"]["rows"], 0)
        self.assertNotIn("unexpected", json.dumps(data))
        prediction = steward.classify(p, "klaxon runtime")
        self.assertEqual((prediction["source"], prediction["type"]), ("shared", "FIX"))
        path.write_text("{")
        self.assertEqual(steward_exam.status(p)["source"], "priors only")
        self.assertEqual(steward.classify(p, "klaxon runtime")["source"], "priors")
