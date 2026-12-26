"""T-5104: selection replay on disposable historical commits, without launching a test."""
import json
from pathlib import Path
import subprocess
import time
import unittest

from helpers import ForemanTestCase
from sampo import core as c


class Replay(ForemanTestCase):
    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args], text=True).strip()

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("check", "affected", "python3 plugin/tests/run.py {names}")
        self.marker = Path(self.tmp, "ran")
        tests = Path(self.repo, "plugin/tests")
        tests.mkdir(parents=True)
        (tests / "run.py").write_text(f"from pathlib import Path\nPath({str(self.marker)!r}).touch()\n")
        for mod in ("calc", "other"):
            (tests / f"test_{mod}.py").write_text(f"# map-links: {mod}.py\nclass Example:\n    pass\n")
            Path(self.repo, f"{mod}.py").write_text("x = 2\n")
        self.git("add", ".")
        self.git("commit", "-qm", "suite")
        for mod in ("calc", "other"):
            Path(self.repo, f"{mod}.py").write_text("x = 3\n")
            self.git("commit", "-qam", mod)
        self.sha = self.git("rev-parse", "HEAD^")
        self.last = self.git("rev-parse", "HEAD")

    def verify(self, *classes, state="reverted", at=None):
        path = Path(self.p.dir, "postmerge", self.sha + ".json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(dict(sha=self.sha, at=at or c.now(), state=state, classes=list(classes))))

    def check(self, expected, *args):
        result = self.fm("check", "--affected", "--backtest", "7", *args, check=False)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertFalse(self.marker.exists())
        return result.stdout

    def test_window_miss_and_isolation(self):
        self.verify("test_calc.Example", "test_other.Example", "test_other.Example")
        before = self.git("worktree", "list", "--porcelain")
        cache = Path(self.p.dir, "map.json")
        cache.write_text("untouched")
        text = self.check(1)
        self.assertEqual(text.count("test_other.Example"), 1)
        self.assertIn(self.sha[:10], text)
        self.assertIn("today", text)
        self.assertEqual(cache.read_text(), "untouched")
        self.assertEqual(before, self.git("worktree", "list", "--porcelain"))
        self.assertEqual(self.git("rev-parse", "HEAD"), self.last)

    def test_replay_distinct_train_and_postmerge_objects(self):
        self.verify("test_calc.Example", state="red")
        c.log_event(self.p, "lane_train_red", task="T-0001",
                    data={"merge": self.last, "failing": ["test_other.Example.test_a", "test_other.Example.test_b"]})
        report = json.loads(self.check(0, "--json"))
        self.assertEqual((report["merges"], report["classes"], report["missed"]), (2, 2, 0))

    def test_gaps_and_old_rows_are_not_passes(self):
        self.verify("test_calc.Example", at=c.iso(time.time() - 10 * 86400))
        c.log_event(self.p, "lane_train_red", task="T-0001", data={"failing": ["test_calc.Example"]})
        c.log_event(self.p, "lane_train_red", task="T-0002", data={"merge": "f" * 40, "failing": ["test_other.Example"]})
        report = json.loads(self.check(2, "--json"))
        self.assertEqual(report["merges"], 0)
        self.assertEqual(report["inconclusive"], 2)

    def test_unknowns_neither_hide_a_miss_nor_turn_into_one(self):
        self.verify("suite exit 1", "test_other.Example")
        report = json.loads(self.check(1, "--json"))
        self.assertEqual(report["misses"], [{"merge": self.sha, "class": "test_other.Example"}])
        self.assertEqual(report["inconclusive"], 1)

    def test_rebuilt_verdict_is_not_a_verdict_on_the_original_merge(self):
        self.verify("test_calc.Example")
        path = Path(self.p.dir, "postmerge", self.sha + ".json")
        path.write_text(json.dumps(dict(json.loads(path.read_text()), after_reverts=["e" * 40])))
        report = json.loads(self.check(2, "--json"))
        self.assertEqual(report["merges"], 0)

    def test_no_red_history_never_claims_success(self):
        self.verify("test_calc.Example", state="green")
        self.assertIn("inconclusive", self.check(2))

    def test_wrong_flags_do_not_run_checks(self):
        for args in (("--backtest", "7"), ("--affected", "--backtest", "0"), ("--affected", "--backtest", "7", "--why")):
            self.assertNotEqual(self.fm("check", *args, check=False).returncode, 0)
        self.assertFalse(self.marker.exists())


class Coverage(unittest.TestCase):
    def test_a_narrowed_module_does_not_cover_its_other_classes(self):
        from sampo import selectproof
        self.assertEqual(selectproof.selected("python3 plugin/tests/run.py test_x::One test_y && "
                                              "python3 plugin/tests/run.py test_z.Other"),
                         {"test_x.One", "test_y", "test_z.Other"})
        self.assertIsNone(selectproof.selected("python3 plugin/tests/run.py test_x -k some_name"))
        self.assertIsNone(selectproof.selected("echo test_x"))
