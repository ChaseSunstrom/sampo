"""A lane that lacks private project state should be told why the required check cannot travel."""
# map-links: plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py
import json
from pathlib import Path

from helpers import ForemanTestCase
from sampo import core as c


class StateRelative(ForemanTestCase):
    def test_legacy_lane_brief_calls_out_the_criterion_without_redirecting_the_command(self):
        self.fm("init")
        cmd = "test -f './state/projects/local/research/proof.txt'"
        proof = Path(self.repo, "state/projects/local/research/proof.txt")
        proof.parent.mkdir(parents=True)
        proof.write_text("exists in the main checkout only")
        result = self.fm("task", "new", "Require a real proof", "--type", "FEATURE", "--tier", "S",
                         "--ac", "proof exists :: " + cmd, "--step", "check the proof", "--json")
        tid = json.loads(result.stdout)["id"]
        before = c.find_brief(c.find_project(self.repo), tid)
        out = json.loads(self.fm("lane", "brief", tid, "--no-verify", "--json").stdout)
        warnings = [w for w in out["warnings"] if "state/projects/" in w]
        self.assertEqual(len(warnings), 1, out["warnings"])
        self.assertIn("criterion 1", warnings[0])
        self.assertIn("fixture", warnings[0])
        self.assertIn(warnings[0], Path(out["path"]).read_text())
        after = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual(dict(before.verify_cmds()), dict(after.verify_cmds()))
        self.assertEqual(dict(after.verify_cmds()), {1: cmd})
        self.assertFalse(after.acceptance()[0].checked)

    def test_only_project_state_at_worktree_root_is_named(self):
        for path in ("./state/projects/x", "state/projects/x", "././state/projects/x", "state/projects"):
            with self.subTest(path=path):
                self.assertTrue(any("lane" in w for w in c.lint_verify(f"test -e '{path}'", self.repo)))
        for path in ("other/state/projects/x", "/state/projects/x", "$HOME/state/projects/x", "state/projectstore/a",
                     "a-state/projects/x", "../state/projects/x", "state/tasks/x", "tests/./state/projects/x"):
            with self.subTest(path=path):
                self.assertFalse(any("lane" in w for w in c.lint_verify(f"test -e '{path}'", self.repo)))
