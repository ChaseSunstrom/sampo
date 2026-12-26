import os
import sys
import tempfile
import unittest

from orchestrator import _files, profile, swap


def read(path):
    with open(path) as f:
        return f.read()


class Discovery(unittest.TestCase):
    def test_named_orchestrator_tests_leave_other_suites_import_paths_alone(self):
        import subprocess
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]
        probe = """import importlib, pathlib, sys
before = sys.path.copy()
for path in sorted(pathlib.Path('orchestrator/tests').glob('test_*.py')):
    importlib.import_module('orchestrator.tests.' + path.stem)
    if sys.path != before:
        raise SystemExit('changed module search path in ' + path.name)
"""
        result = subprocess.run([sys.executable, "-B", "-c", probe], cwd=root, timeout=20,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


class SafeWrites(unittest.TestCase):
    def test_create_new_refuses_an_existing_file_and_a_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            victim = os.path.join(d, "victim")
            with open(victim, "w") as f:
                f.write("keep")
            link = os.path.join(d, "link")
            os.symlink(victim, link)
            for p in (link, victim):
                with self.assertRaises(FileExistsError):
                    _files.create_new(p)
            self.assertEqual(read(victim), "keep")
            with _files.create_new(os.path.join(d, "new")) as f:
                f.write(b"x")
            self.assertEqual(os.stat(os.path.join(d, "new")).st_mode & 0o777, 0o600)

    def test_a_predictable_temp_name_symlink_is_not_followed_by_the_savers(self):
        with tempfile.TemporaryDirectory() as d:
            victim = os.path.join(d, "victim")
            with open(victim, "w") as f:
                f.write("keep")
            target = os.path.join(d, "profile.json")
            os.symlink(victim, f"{target}.tmp{os.getpid()}")  # the name the old saver used
            profile.save({"schema": profile.SCHEMA}, target)
            self.assertEqual(read(victim), "keep")
            self.assertEqual(profile.load(target)["schema"], profile.SCHEMA)
            swap.write(os.path.join(d, "s.yaml"), "a: 1\n")
            self.assertEqual(read(victim), "keep")
            self.assertEqual(sorted(n for n in os.listdir(d) if n.startswith(".orch-")), [])


if __name__ == "__main__":
    unittest.main()
