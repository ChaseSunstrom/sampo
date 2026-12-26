"""T-5009: realistic saved results, real CLI, one aggregate row per invocation."""
import json
from pathlib import Path

from helpers import SampoTestCase
from sampo import core as c, yardstick


class YardstickCLI(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = Path(c.state_dir(), "bench", "yardstick.jsonl")

    def plant(self, slug, kind):
        folder = Path(c.state_dir(), "projects", slug, "bench")
        (folder / "results").mkdir(parents=True, exist_ok=True)
        cases = [{"id": "private-case", "type": kind}]
        (folder / "cases.json").write_text(json.dumps(cases))
        for name, passed in (("sonnet", True), ("local:7b", False)):
            row = dict(model=name, cases=[dict(id="private-case", **{"pass": passed})])
            (folder / "results" / (name + ".json")).write_text(json.dumps(row))

    def test_report_and_json_append_once_each_without_other_projects_or_case_ids(self):
        self.plant(self.p.slug, "FEATURE")
        self.plant("sensitive-neighbor", "PRIVATE")
        text = self.fm("bench", "yardstick").stdout
        self.assertIn("cases:FEATURE", text)
        self.assertIn("+100 pts", text)
        self.assertNotIn("PRIVATE", text)
        result = self.fm_json("bench", "yardstick", "--harness", "sampo")
        first, second = map(json.loads, self.path.read_text().splitlines())
        self.assertEqual(result, second)
        self.assertEqual(first["gap"], second["gap"])
        self.assertEqual(second["harness"], "sampo")
        self.assertEqual(first["project"], self.p.slug)
        self.assertFalse(first["paired"])
        self.assertEqual(first["gap"]["all"]["paired"], 1)
        self.assertEqual(first["gap"]["all"]["gap"], 1.0)
        for name in ("PRIVATE", "private-case", "local:7b"):
            self.assertNotIn(name, self.path.read_text())

    def test_replay_scores_exclude_goals_from_another_project(self):
        for slug, success in ((self.p.slug, True), ("sensitive-neighbor", False)):
            folder = Path(c.state_dir(), "projects", slug, "research", "genesis")
            folder.mkdir(parents=True, exist_ok=True)
            rows = [dict(tier="long", agent=agent, model=model, goals=[dict(id="T-0007", true_done=passed)])
                    for agent, model, passed in (("foreman", "sonnet", success), ("smith", "local:7b", not success))]
            (folder / "exam.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
        result = self.fm_json("bench", "yardstick", "--harness", "sampo")
        self.assertEqual(result["gap"]["all"]["paired"], 1)
        self.assertEqual(result["gap"]["all"]["gap"], 1.0)
        self.assertEqual(json.loads(self.path.read_text()), result)
        self.assertNotIn("T-0007", self.path.read_text())

    def test_empty_store_records_a_reading_without_a_fabricated_gap(self):
        self.assertEqual(Path(yardstick.ledger_path()), self.path)
        result = self.fm_json("bench", "yardstick")
        self.assertEqual(result["gap"], {})
        self.assertEqual(json.loads(self.path.read_text()), result)
