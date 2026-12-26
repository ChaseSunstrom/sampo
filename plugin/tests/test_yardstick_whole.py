"""T-5207: one pinned set from CLI input through the two runs, persistent score and held measures."""
from test_yardrun import YardFixture
from sampo import core as c, yardstick


class YardstickWhole(YardFixture):
    def test_three_suites_report_the_pinned_pair_and_survive_a_plain_report(self):
        pin = self.command("pin", "--swe", "1", "--tbench", "1", "--replay", "l001")
        local = self.command("run", "--arm", "local", "--model", "tester")
        self.assertEqual(local["set"], pin["key"])
        self.assertEqual(self.fm("measure", "yardstick-gap", check=False).returncode, 1)
        both = self.command("run", "--arm", "claude", "--model", "reference", "--final")
        self.assertEqual(both["set"], pin["key"])
        self.assertEqual(both["skipped"], {})
        self.assertAlmostEqual(both["gap"]["all"]["gap"], 1 / 6)
        self.fm("bench", "yardstick")
        saved, report = c.tail_jsonl(yardstick.ledger_path())
        self.assertFalse(report["paired"])
        self.assertTrue(saved["paired"])
        self.assertEqual(saved["models"], {"local": "tester", "claude": "reference"})
        self.assertEqual(self.fm_json("measure", "yardstick-suites", "--min", "3")["median"], 3)
        self.assertEqual(self.fm_json("measure", "yardstick-gap")["median"], 16.67)
        self.assertEqual(self.fm_json("measure", "yardstick-gap:swe:repo")["median"], 100)
