"""Exercise the post-integration compiler only in a disposable Sampo layout."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import sampo_warm as warm


class WarmModules(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.lib = self.root / "plugin/lib"
        self.lib.mkdir(parents=True)
        warm.git(self.root, "init", "-q")
        self.a = self.lib / "a.py"
        self.b = self.lib / "b.py"
        self.dst = Path(importlib.util.cache_from_source(str(self.a), optimization=""))
        self.a.write_text("answer = 1\n")
        (self.lib / "same.py").write_text("unchanged = 1\n")
        self.base = self.commit()
        self.a.write_text("answer = 2\n")
        self.b.write_text("raise AssertionError('module imported during compilation')\n")
        (self.root / "elsewhere.py").write_text("plain text\n")
        self.commit()

    def commit(self):
        warm.git(self.root, "add", ".")
        warm.git(self.root, "-c", "user.name=Test", "-c", "user.email=fixture@example.invalid",
                 "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture")
        return warm.git(self.root, "rev-parse", "HEAD").decode().strip()

    def test_preview_and_compile_only_changed_sources_without_importing_them(self):
        self.assertEqual(warm.refresh(self.root, self.base), dict(selected=2, compiled=0))
        self.assertFalse(self.dst.parent.exists())
        self.assertEqual(warm.refresh(self.root, self.base, True), dict(selected=2, compiled=2))
        self.assertEqual(len(list(self.root.rglob("*.pyc"))), 2)
        self.assertEqual(int.from_bytes(self.dst.read_bytes()[4:8], "little"), 3)
        before = self.a.stat()
        self.a.write_text("answer = 3\n")
        os.utime(self.a, ns=(before.st_atime_ns, before.st_mtime_ns))
        # A same-size edit with identical mtime must invalidate the cache.
        result = subprocess.check_output([sys.executable, "-IB", "-c",
                                         "import sys; sys.path.insert(0, 'plugin/lib'); import a; print(a.answer)"],
                                         cwd=self.root)
        self.assertEqual(result.strip(), b"3")

    def test_dirty_source_refuses_the_whole_batch_before_writing(self):
        self.b.write_text("changed = True\n")
        with self.assertRaisesRegex(ValueError, "working source"):
            warm.refresh(self.root, self.base, True)
        self.assertFalse(self.dst.parent.exists())

    def test_redirected_folder_or_file_never_writes_through_a_link(self):
        outside = self.root / "outside"
        outside.mkdir()
        self.dst.parent.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "bytecode path"):
            warm.refresh(self.root, self.base, True)
        self.dst.parent.unlink()
        self.dst.parent.mkdir()
        self.dst.symlink_to(outside / "new")
        with self.assertRaisesRegex(ValueError, "bytecode path"):
            warm.refresh(self.root, self.base, True)
        self.assertEqual(list(outside.iterdir()), [])

    def test_leave_unrecognized_cache_contents_alone(self):
        self.dst.parent.mkdir()
        self.dst.write_bytes(b"unrelated")
        with self.assertRaisesRegex(ValueError, "cache contents"):
            warm.refresh(self.root, self.base, True)
        self.assertEqual(self.dst.read_bytes(), b"unrelated")

    def test_refuse_a_symlink_source_and_options_instead_of_commit_ids(self):
        with self.assertRaisesRegex(ValueError, "commit ID"):
            warm.refresh(self.root, "--all", True)
        self.b.unlink()
        self.b.symlink_to(self.a)
        self.commit()
        with self.assertRaisesRegex(ValueError, "ordinary"):
            warm.refresh(self.root, self.base, True)
        self.assertFalse(self.dst.parent.exists())


if __name__ == "__main__":
    unittest.main()
