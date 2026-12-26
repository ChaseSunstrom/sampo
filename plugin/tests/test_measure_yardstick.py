"""T-5204: hold the latest paired result for this project, without launching anything."""
import json
import time
from pathlib import Path

from helpers import SampoTestCase
from sampo import core as c, measure, yardstick


class MeasureYardstick(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = Path(yardstick.ledger_path())
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.now = time.time()

    def append(self, seconds, gap, paired=True, project=None):
        at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.now - seconds))
        def item(value):
            return {"gap": value, "local_n": 4, "claude_n": 4}
        scores = {"all": item(gap), "swe:test/lib": item(-.25), "swe:test/api": item(.25),
                  "tbench:admin": item(.5), "replay:S": item(None)}
        c.append_line(str(self.path), json.dumps(dict(project=project or self.p.slug, at=at, paired=paired, gap=scores)))

    def test_latest_paired_comparison_ignores_report_other_project_and_future(self):
        self.append(180, .25)
        self.append(190, .75)
        self.append(150, -.5, paired=False)
        self.append(125, 1, project="another")
        self.append(-3600, -1)
        c.append_line(str(self.path), "{")
        self.assertEqual(measure.summary(self.p, "yardstick-gap", now=self.now)["value"], 25)
        self.assertEqual(self.fm_json("measure", "yardstick-suites", "--min", "2")["median"], 2)
        self.assertIn("25 points", self.fm("measure", "yardstick-gap", "--max", "25").stdout)
        self.assertIn("-25 points", self.fm("measure", "yardstick-gap:swe:test/lib", "--min", "-25").stdout)
        for name, flag, bound in (("yardstick-gap", "--max", "24"),
                                  ("yardstick-gap:swe:test/lib", "--min", "-24"),
                                  ("yardstick-suites", "--min", "3")):
            self.assertEqual(self.fm("measure", name, flag, bound, check=False).returncode, 1)

    def test_empty_stale_and_unpaired_mean_missing_even_without_bounds(self):
        self.append(2 * 86400, .75)
        self.append(1, 0, paired=False)
        for name in ("yardstick-suites", "yardstick-gap", "yardstick-gap:swe:test/lib"):
            r = self.fm("measure", name, "--json", check=False)
            self.assertEqual(r.returncode, 1)
            self.assertIsNone(json.loads(r.stdout)["median"])
        self.assertEqual(self.fm_json("measure", "yardstick-gap", "--window", "3")["median"], 75)
        self.append(5, None)
        self.assertEqual(self.fm("measure", "yardstick-gap", "--window", "3", check=False).returncode, 1)
        self.assertEqual(self.fm("measure", "yardstick-gap:replay:S", check=False).returncode, 1)
        missing = self.fm("measure", "yardstick-gap:typo", check=False)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("unknown yardstick kind", missing.stderr)
        self.assertIn("swe:test/lib", missing.stderr)
