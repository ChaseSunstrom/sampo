"""T-1146: fm guard try asks the real hook decision path (task, grants, cwd) about a command and prints the verdict,
never running it."""
import json
import os
import unittest

from helpers import ForemanTestCase


class GuardTry(ForemanTestCase):
    def try_(self, *args, cwd=None):
        return self.fm("guard", "try", *args, cwd=cwd)

    def test_allow_and_never_runs(self):
        self.assertEqual(self.try_("ls").stdout.strip(), "allow")
        self.try_("touch tried-marker")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "tried-marker")))

    def test_state_write_is_denied_with_category_and_message(self):
        out = self.try_(f"echo x > {self.home}/state/x.json").stdout
        self.assertTrue(out.startswith("deny "), out)
        self.assertIn("state", out.lower())

    def test_cwd_changes_the_answer_for_a_relative_path(self):
        state = os.path.join(self.home, "state")
        os.makedirs(state, exist_ok=True)
        cmd = "python3 - <<'EOF'\np='x.json'\nopen(p,'w').write('x')\nEOF"
        self.assertEqual(self.try_(cmd, "--cwd", self.repo).stdout.strip(), "allow")
        self.assertTrue(self.try_(cmd, "--cwd", state).stdout.startswith("deny "))

    def test_a_bare_file_name_python_writes_in_the_state_folder_is_denied_however_the_code_is_fed(self):  # T-11806
        state = os.path.join(self.home, "state")
        os.makedirs(state, exist_ok=True)
        shapes = {  # this env inherits PYTHONPATH (the key shim): the guard can't prove what python imports, as for a user's
            "unquoted marker": "python3 - <<EOF\np='x.json'\nopen(p,'w').write('x')\nEOF",
            "an import": "python3 - <<'EOF'\nimport os\np='x.json'\nopen(p,'w').write(os.sep)\nEOF",
            "a mode by keyword": "python3 - <<'EOF'\nf = open(file='x.json', mode='a')\nEOF",
            "pathlib": "python3 - <<'EOF'\nfrom pathlib import Path\nPath('x.json').write_text('x')\nEOF",
            # review round 1: names bound otherwise than `p = 'x.json'`, built names, argv, a Path in a name
            "a tuple": "python3 - <<'EOF'\np, q = 'x.json', 'y'\nopen(p,'w').write(q)\nEOF",
            "+=": "python3 - <<'EOF'\np = 'x'\np += '.json'\nopen(p,'w').write('x')\nEOF",
            "an f-string": "python3 - <<'EOF'\nn = 'x'\nopen(f'{n}.json','w').write('x')\nEOF",
            "argv": "python3 - x.json <<'EOF'\nimport sys\nopen(sys.argv[1],'w').write('x')\nEOF",
            "a Path in a name": "python3 - <<'EOF'\nfrom pathlib import Path\np = Path('x.json')\np.write_text('x')\nEOF",
            "-c after a comment": "python3 -c \"p='x.json'; open(p,'w').write('x')\" # save",
        }
        for name, cmd in shapes.items():
            with self.subTest(name):
                self.assertTrue(self.try_(cmd, "--cwd", state).stdout.startswith("deny "), name)
                self.assertEqual(self.try_(cmd, "--cwd", self.repo).stdout.strip(), "allow", name)
        read = "python3 - <<'EOF'\nimport os\np='x.json'\nprint(open(p).read(), os.sep)\nEOF"
        self.assertEqual(self.try_(read, "--cwd", state).stdout.strip(), "allow", "reading a state file is no write")
        read = "python3 - <<'EOF'\nfrom pathlib import Path\nimport os\nprint(Path('x.json').open().read(), os.sep)\nEOF"
        self.assertEqual(self.try_(read, "--cwd", state).stdout.strip(), "allow", "Path.open() with no mode reads")

    def test_a_computed_name_moved_or_removed_in_the_state_folder_is_denied(self):  # T-5379: the file-moving calls too
        state = os.path.join(self.home, "state")
        os.makedirs(state, exist_ok=True)
        # with no task active every computed write waits for one (T-0308), which would refuse these for another reason
        tid = json.loads(self.fm("task", "new", "a state write", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", tid, "add", "run the script")
        self.fm("task", "ac", tid, "add", "works", "--verify", "pytest")
        self.fm("focus", tid)
        key = "chr(78)"  # the name comes from the environment (no quoted name: a quoted one is read as a relative path)
        shapes = {  # the name is computed: the guard can't read it, so it can't rule the write out
            "shutil.copy": f"python3 - <<'EOF'\nimport os, shutil\nshutil.copy('/tmp/a', os.environ[{key}])\nEOF",
            "os.remove": f"python3 - <<'EOF'\nimport os\nos.remove(os.environ[{key}])\nEOF",
            "Path.unlink": f"python3 - <<'EOF'\nimport os\nfrom pathlib import Path\nPath(os.environ[{key}]).unlink()\nEOF",
            "os.rename": f"python3 - <<'EOF'\nimport os\nos.rename('/tmp/a', os.environ[{key}])\nEOF",
        }
        for name, cmd in shapes.items():
            with self.subTest(name):
                self.assertTrue(self.try_(cmd, "--cwd", state).stdout.startswith("deny "), name)

    def test_edit_tool_path_and_json(self):
        out = json.loads(self.fm("guard", "try", "--tool", "Edit", "--path", f"{self.home}/state/x.json", "--json").stdout)
        self.assertEqual(out["decision"], "deny")
        self.assertTrue(out["category"] and out["message"])
        ok = json.loads(self.fm("guard", "try", "--tool", "Edit", "--path", os.path.join(self.repo, "a.txt"), "--json").stdout)
        self.assertEqual(ok["decision"], "allow")

    def test_help_on_serve_is_allowed_and_serve_stays_denied(self):  # T-5647: --help runs nothing
        self.assertIn("allow", self.try_("sampo serve --help").stdout.splitlines())
        self.assertIn("allow", self.try_("sampo serve -h").stdout.splitlines())
        self.assertTrue(self.try_("sampo serve").stdout.startswith("deny "))
        self.assertTrue(self.try_("sampo serve -- --help").stdout.startswith("deny "))  # review: after -- it is a positional

    def test_help_on_agents_uninstall_is_allowed_and_uninstall_stays_denied(self):  # T-8157: as serve, for --help before --
        self.assertIn("allow", self.try_("sampo agents uninstall --help").stdout.splitlines())
        self.assertTrue(self.try_("sampo agents uninstall").stdout.startswith("deny "))
        self.assertTrue(self.try_("sampo agents uninstall -- --help").stdout.startswith("deny "))


if __name__ == "__main__":
    unittest.main()
