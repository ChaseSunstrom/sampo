"""T-5662: `sampo module new NAME "summary"` scaffolds a plugin/lib module in a scratch copy of the repo: test_docs and
test_left_out stay green there, and the report names each file it wrote, one line each."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the path)
import test_rename_aliases  # the module, not its class: a class imported by name would run twice
from sampo import movemod

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(PLUGIN)


class ModuleNew(unittest.TestCase):
    def scratch(self):
        """A copy of what the repo-shape tests read: the lib, the tests and their runner, the docs and the index files.
        The 9.7k-file repo itself is not copied (cards and state stay out)."""
        tmp = tempfile.mkdtemp(prefix="module-new-")
        self.addCleanup(shutil.rmtree, tmp, True)
        skip = shutil.ignore_patterns("__pycache__", "*.pyc")
        for rel in ("lib", "tests", "bin", "fence"):  # fence: ideas.safe_root reaches plugin/fence through fence.helper() when a parent is not ours
            shutil.copytree(os.path.join(PLUGIN, rel), os.path.join(tmp, "plugin", rel), ignore=skip, symlinks=True)
        shutil.copytree(os.path.join(ROOT, "docs"), os.path.join(tmp, "docs"), ignore=skip)
        for name in ("MASTER.md", "README.md", "CHANGELOG.md"):
            shutil.copy(os.path.join(ROOT, name), tmp)
        return tmp

    def run_repo_test(self, root, module, pattern=None):
        """The module's own tests, run by unittest in the scratch copy (its own lib, its own tests)."""
        tests = os.path.join(root, "plugin", "tests")
        env = dict(os.environ, PYTHONPATH=os.pathsep.join((os.path.join(root, "plugin", "lib"), tests)))
        args = [sys.executable, "-m", "unittest", *(["-k", pattern] if pattern else []), module]
        r = subprocess.run(args, cwd=tests, env=env, capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, f"{module} {pattern or ''} in the scratch copy:\n{r.stderr[-2500:]}")

    def read(self, root, rel):
        with open(os.path.join(root, rel), encoding="utf-8") as fh:
            return fh.read()

    def test_keeps_shape_green_a_scaffolded_module_leaves_test_docs_and_test_left_out_green(self):
        root = self.scratch()
        movemod.new_module(root, "zedshape", "a scaffolded module for the shape gate")
        self.run_repo_test(root, "test_docs", "master")
        self.run_repo_test(root, "test_left_out")

    def test_a_module_written_by_hand_is_registered_by_the_one_command_the_red_names(self):  # T-12264
        root = self.scratch()
        path = os.path.join(root, "plugin", "lib", "sampo", "zedhand.py")
        text = '"""T-12264: what a hand-written module is for. More of it here."""\nX = 1\n'
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        rep = movemod.new_module(root, "zedhand", "")
        self.assertEqual(self.read(root, "plugin/lib/sampo/zedhand.py"), text, "the module stays as it was written")
        self.assertIn("- `sampo/zedhand.py` (T-12264: what a hand-written module is for)", self.read(root, "MASTER.md"))
        self.assertIn("kept plugin/lib/sampo/zedhand.py", movemod.module_report(rep))
        self.run_repo_test(root, "test_docs", "master")
        self.assertRegex(self.read(root, "plugin/lib/fmzedhand.py"), test_rename_aliases.SHIM, "the shim RenameAliases takes")
        with self.assertRaisesRegex(movemod.MoveError, "exists already"):
            movemod.new_module(root, "zedhand", "again")

    def test_a_module_that_says_nothing_of_itself_needs_a_summary(self):  # T-12264
        root = self.scratch()
        with open(os.path.join(root, "plugin", "lib", "sampo", "zedmute.py"), "w", encoding="utf-8") as f:
            f.write("X = 1\n")
        with self.assertRaisesRegex(movemod.MoveError, "one-line summary"):
            movemod.new_module(root, "zedmute", "")

    def test_reports_files_names_the_shim_the_master_bullet_and_the_map_line_one_line_each(self):
        root = self.scratch()
        rep = movemod.new_module(root, "zedfiles", "reports the files it wrote")
        self.assertTrue(os.path.exists(os.path.join(root, "plugin", "lib", "sampo", "zedfiles.py")))
        self.assertTrue(os.path.exists(os.path.join(root, "plugin", "lib", "fmzedfiles.py")), "the fm shim")
        master = self.read(root, "MASTER.md")
        self.assertEqual(master.count(rep["master"]), 1, "one MASTER bullet, in the plugin/lib modules section")
        self.assertIn("- `sampo/zedfiles.py` (reports the files it wrote)", master)
        self.assertEqual(self.read(root, rep["shard"]).count(rep["map"]), 1, "one docs/map line, in the shard for the name")
        lines = movemod.module_report(rep).split("\n")
        self.assertEqual(len(lines), 4, lines)
        self.assertIn("plugin/lib/fmzedfiles.py (the fm shim)", lines[1])
        self.assertIn("MASTER.md: - `sampo/zedfiles.py`", lines[2])
        self.assertTrue(lines[3].strip().startswith(rep["shard"]), lines[3])

    def test_a_project_without_the_map_or_master_file_is_refused_with_a_message(self):  # T-5662: no traceback in any other project
        bare = tempfile.mkdtemp(prefix="module-new-bare-")
        self.addCleanup(shutil.rmtree, bare, True)
        with self.assertRaisesRegex(movemod.MoveError, "docs/map or MASTER.md"):
            movemod.new_module(bare, "zedfoo", "a summary")
        root = self.scratch()
        os.remove(os.path.join(root, "MASTER.md"))
        with self.assertRaisesRegex(movemod.MoveError, "docs/map or MASTER.md"):
            movemod.new_module(root, "zedfoo", "a summary")
        self.assertFalse(os.path.exists(os.path.join(root, "plugin", "lib", "sampo", "zedfoo.py")))

    def test_a_name_in_use_or_an_unusable_summary_is_refused_before_anything_is_written(self):
        root = self.scratch()
        before = self.read(root, "MASTER.md")
        with self.assertRaises(movemod.MoveError):
            movemod.new_module(root, "movemod", "a name that is taken")
        with self.assertRaises(movemod.MoveError):
            movemod.new_module(root, "zedbad", 'a summary with "quotes"')
        with self.assertRaises(movemod.MoveError):
            movemod.new_module(root, "Not-A-Name", "x")
        self.assertEqual(self.read(root, "MASTER.md"), before)
        self.assertFalse(os.path.exists(os.path.join(root, "plugin", "lib", "sampo", "zedbad.py")))


if __name__ == "__main__":
    unittest.main()
