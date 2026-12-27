"""docs/measurements.md: the table of full coding tasks says what bench/smith_tasks.json recorded, no better and no worse."""
import json
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
TASKS = {"Alignment migration": "alignment", "Interval arithmetic": "interval", "Text and invoice wrapping": "wrap"}
MODELS = {"Qwen 4B": "qwen3.5-4b", "MiMo 9B": "mimo-v2.6:9b"}
COUNTS = {"None": 0, "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5, "Six": 6}


def section():
    with open(os.path.join(ROOT, "docs", "measurements.md"), encoding="utf-8") as f:
        return f.read().split("\n## Completing a coding task\n", 1)[1].split("\n## ", 1)[0]


def record():
    with open(os.path.join(ROOT, "bench", "smith_tasks.json"), encoding="utf-8") as f:
        data = json.load(f)
    return data["pilot_runs"] + data["runs"]


class CodingTasks(unittest.TestCase):
    def test_each_row_of_the_table_is_a_recorded_run(self):
        rows = [[c.strip(" *") for c in line.strip("|\n").split("|")] for line in section().splitlines()
                if line.startswith("| ") and not line.startswith("| Task ")]
        shown = [(TASKS[r[0]], r[2].split(",")[0].lower(), r[3] == "Yes", *(c == "Pass" for c in r[4:7])) for r in rows]
        runs = [(x["task"], x["mode"], x["terminal"] == "closed", x["regressions"], x["example"], x["held_out"]) for x in record()]
        self.assertEqual(shown, runs)
        for r, x in zip(rows, record()):
            self.assertTrue(x["model"].startswith(MODELS[r[1]]), (r[1], x["model"]))

    def test_the_headline_counts_the_runs_that_passed_every_check(self):
        said = re.search(r"(\w+) of (\w+) finished attempts passed every check", section())
        self.assertTrue(said, "the section leads with how many attempts passed")
        runs = record()
        self.assertEqual((COUNTS[said.group(1)], COUNTS[said.group(2).capitalize()]), (sum(x["passed"] for x in runs), len(runs)))


if __name__ == "__main__":
    unittest.main()
