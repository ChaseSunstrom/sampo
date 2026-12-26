"""T-13314. Check the plan writer against divergent lane and trunk trees, without running candidate tests."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/core.py
import subprocess
from pathlib import Path

from helpers import ForemanTestCase
from sampo import core as c


class LaneCriteria(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.tid = self.fm_json("task", "new", "Refresh", "--type", "FIX", "--tier", "S",
                                "--ac", "it runs :: true", "--step", "do it")["id"]
        self.p = c.find_project(self.repo)
        self.lane = Path(self.tmp) / "lane"
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "--detach", str(self.lane), "HEAD"], check=True)
        self.populate(self.lane, "Fresh")
        b = c.find_brief(self.p, self.tid)
        b.meta["lane"] = str(self.lane)
        c.save_brief(self.p, b)

    def populate(self, tree, name):
        tests = Path(tree) / "plugin/tests"
        tests.mkdir(parents=True, exist_ok=True)
        (tests / "run.py").write_text("raise RuntimeError('do not execute')\n")
        (tests / "test_widget.py").write_text(f"class {name}:\n    def test_one(self): pass\n")

    def add(self, cls):
        return self.fm("task", "ac", self.tid, "add", f"widget :: python3 plugin/tests/run.py test_widget.{cls}",
                       check=False)

    def test_existing_classes_in_a_lane_only_suite_and_lane_pytest_advice(self):
        ok = self.add("Fresh")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        warned = self.fm("task", "ac", self.tid, "add", "test it :: pytest plugin/tests/test_widget.py")
        self.assertIn("pytest isn't this repo's runner", warned.stderr)

    def test_add_and_edit_refuse_trunk_only_selectors_without_changing_the_brief(self):
        self.populate(self.repo, "Old")
        for cls in ("Old", "Nowhere"):
            bad = self.add(cls)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("the task lane", bad.stderr)
        self.assertEqual(len(c.find_brief(self.p, self.tid).acceptance()), 1)
        edit = ["task", "ac", self.tid, "edit", "1", "--verify"]
        bad = self.fm(*edit, "python3 plugin/tests/run.py test_widget.Old", check=False)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("the task lane", bad.stderr)
        self.assertEqual(dict(c.find_brief(self.p, self.tid).verify_cmds())[1], "true")
        self.fm(*edit, "python3 plugin/tests/run.py test_widget.Fresh.test_one")

    def test_unrelated_tree_cannot_replace_the_project_for_runner_probes(self):
        other = Path(self.tmp) / "unrelated"
        self.populate(other, "Unrelated")
        b = c.find_brief(self.p, self.tid)
        b.meta["lane"] = str(other)
        c.save_brief(self.p, b)
        bad = self.add("Unrelated")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("plugin/tests/run.py", bad.stderr)
        self.populate(self.repo, "Old")
        self.assertNotEqual(self.add("Unrelated").returncode, 0)
        self.assertEqual(self.add("Old").returncode, 0)

    def test_different_checkout_at_the_old_lane_directory_cannot_supply_a_selector(self):
        self.populate(self.repo, "Old")
        self.lane.rename(self.lane.with_name("closed"))  # the old registration still names this directory
        subprocess.run(["git", "init", "-q", str(self.lane)], check=True)
        self.populate(self.lane, "Other")
        bad = self.add("Other")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("in trunk", bad.stderr)
        self.assertEqual(self.add("Old").returncode, 0)

    def test_missing_former_lane_uses_trunk(self):
        self.populate(self.repo, "Old")
        self.lane.rename(self.lane.with_name("closed"))
        self.assertEqual(self.add("Old").returncode, 0)
        bad = self.add("Fresh")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("in trunk", bad.stderr)
