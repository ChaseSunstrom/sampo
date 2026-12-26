"""T-10647: `sampo rules --diff [BASE]` names the owed registrations of the files a diff changes, so a builder learns the
shape rules before a train runs its tests, and the registration to add is the one it names."""
# map-links: plugin/lib/sampo/rules.py
import argparse
import contextlib
import io
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)

from sampo import rules

OWED = {"id": "env-switch", "kind": "env-switch", "test": "test_run.EnvClassified", "requirement": "every SAMPO_ name is listed",
        "edit": "add the name to run.OPERATOR_SWITCHES", "owed": True, "note": "SAMPO_NEWSWITCH is read and in no list"}


class DiffOwed(unittest.TestCase):
    def run_verb(self, base):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rules.cmd_rules(argparse.Namespace(diff=base, paths=[], json=False))
        return out.getvalue()

    def test_the_verb_names_only_the_owed_rules_of_the_changed_files(self):
        hits = [OWED, dict(OWED, owed=False, note="already registered")]
        with mock.patch.object(rules, "changed_paths", return_value=["plugin/lib/sampo/x.py"]) as changed, \
                mock.patch.object(rules, "touches", return_value=hits):
            text = self.run_verb("")
        changed.assert_called_once_with(rules.root_dir(), "main")  # no BASE: the trunk
        self.assertIn("plugin/lib/sampo/x.py", text)
        self.assertIn("OWED: SAMPO_NEWSWITCH", text)
        self.assertIn("edit: add the name to run.OPERATOR_SWITCHES", text)
        self.assertNotIn("already registered", text)

    def test_changed_paths_are_the_diffs_changed_and_untracked_files_not_the_deleted_ones(self):
        import os
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as top:
            def git(*a):
                return subprocess.run(["git", "-C", top, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                      capture_output=True, text=True, check=True).stdout
            git("init", "-q", "-b", "main")
            for name in ("keep.py", "gone.py", "edit.py"):
                with open(os.path.join(top, name), "w", encoding="utf-8") as f:
                    f.write("x = 1\n")
            git("add", "-A")
            git("commit", "-q", "-m", "base")
            os.remove(os.path.join(top, "gone.py"))
            with open(os.path.join(top, "edit.py"), "a", encoding="utf-8") as f:
                f.write("y = 2\n")
            with open(os.path.join(top, "new.py"), "w", encoding="utf-8") as f:
                f.write("z = 3\n")
            self.assertEqual(rules.changed_paths(top, "main"), ["edit.py", "new.py"])

    def test_a_diff_with_nothing_owed_says_so_and_names_the_base(self):
        with mock.patch.object(rules, "changed_paths", return_value=["README.md"]), \
                mock.patch.object(rules, "touches", return_value=[]):
            text = self.run_verb("HEAD~1")
        self.assertIn("no owed rule in the diff against HEAD~1", text)


if __name__ == "__main__":
    unittest.main()
