"""T-5120. A bounded, abstaining steward decision uses only project-local counts."""
# map-links: plugin/lib/sampo/steward_head.py, plugin/lib/sampo/steward.py
import json
from pathlib import Path
from statistics import median
import time

from helpers import ForemanTestCase, cpu_scale
from sampo import core as c, steward_head as head


class StewardHead(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.use = "audit-adversary"
        self.classes = head.HEADS[self.use]
        self.rows = [(("parse strict schema" if i % 2 else "polish manual chapters"),
                      ("hit" if i % 2 else "miss"), f"2026-12-{i + 1:02d}", "here") for i in range(20)]

    def test_held_out_time_split_beats_the_majority_and_rejects_low_confidence(self):
        score = head.evaluate(self.rows[::-1], self.classes)
        self.assertGreater(score["model"], score["rule"])
        self.assertEqual((score["train"], score["test"]), (16, 4))
        model = head.train(self.rows, self.classes)
        result = head.predict(model, "parse strict", bar=.8)
        self.assertEqual(result["choice"], "hit")
        self.assertAlmostEqual(sum(result["probs"].values()), 1)
        self.assertIsNone(head.predict(model, "parse strict", bar=1))
        self.assertIsNone(head.predict(model, "unrelated", bar=.8))
        self.assertIsNone(head.predict(head.train([], self.classes), "parse strict", bar=0))
        self.assertEqual(head.evaluate([], self.classes)["test"], 0)

    def test_the_newest_rows_cannot_train_the_answer_that_scores_them(self):
        rows = [(text, label if i < 16 else ("miss" if label == "hit" else "hit"), stamp)
                for i, (text, label, stamp, _) in enumerate(self.rows)]
        score = head.evaluate(rows[::-1], self.classes)
        self.assertEqual((score["model"], score["rule"]), (0, .5))

    def test_count_round_trip_is_private_and_a_corrupt_file_abstains(self):
        model = head.train(self.rows, self.classes)
        self.assertIsNone(head.load(self.p, self.use))
        path = Path(head.save(self.p, self.use, model))
        self.assertEqual(path, Path(self.p.dir, "research", "models", "steward", self.use + ".json"))
        self.assertNotIn("schema", path.read_text())
        self.assertEqual(head.load(self.p, self.use), model)
        model["docs"]["miss"] = -1
        path.write_text(json.dumps(model))
        self.assertIsNone(head.load(self.p, self.use))
        path.write_text("{")
        self.assertIsNone(head.load(self.p, self.use))

    def test_invalid_key_and_linked_directory_cannot_leave_the_model_folder(self):
        model = head.train(self.rows, self.classes)
        with self.assertRaises(ValueError):
            head.save(self.p, "../outside", model)
        target = Path(self.tmp, "outside")
        target.mkdir()
        path = Path(self.p.dir, "research", "models")
        path.mkdir(parents=True, exist_ok=True)
        (path / "steward").symlink_to(target, target_is_directory=True)
        with self.assertRaises(OSError):
            head.save(self.p, self.use, model)
        self.assertIsNone(head.load(self.p, self.use))
        self.assertEqual(list(target.iterdir()), [])

    def test_cli_registry_and_cpu_budget(self):
        data = json.loads(self.fm("steward", "head", "--json").stdout)
        self.assertIn(self.use, data["heads"])
        self.assertIn("intake-type", data["heads"])
        model = head.train(self.rows, self.classes)
        samples = []
        for _ in range(60):
            start = time.perf_counter()
            got = head.predict(model, "parse strict schema", bar=.8)
            samples.append((time.perf_counter() - start) * 1000)
            self.assertEqual(got["choice"], "hit")
        self.assertLess(median(samples), 5 * cpu_scale())
