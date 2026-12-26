"""T-6976 (T-8283): a batch's members get a verify command drafted from their scope's own test module, for Python, Go and
plain JavaScript scopes alike. A module that holds no test drafts nothing. Only files are made here; no command runs."""
import os
import tempfile
import types
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the import path)
from helpers import ForemanTestCase  # noqa: F401 (puts plugin/lib on the path before sampo imports)
from sampo import core as c


class DraftVerify(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = types.SimpleNamespace(root=self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text=""):
        path = os.path.join(self.p.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def brief(self, *scope):
        return types.SimpleNamespace(meta={"scope": list(scope)})

    def test_python_scope_drafts_pytest_of_its_test_module(self):
        self.write("lib/m.py")
        self.write("lib/tests/test_m.py", "def test_m():\n    pass\n")
        with mock.patch.object(c, "_no_pytest", lambda env=None: False):  # T-12398: pytest importable, so the same on any worker
            self.assertEqual(c.draft_verify(self.p, self.brief("lib/m.py")), "python3 -m pytest -q lib/tests/test_m.py")

    def test_a_missing_pytest_drafts_a_unittest_command_that_runs_from_the_root(self):  # T-12398
        # a test that imports a root-level module must still run: the drafted command keeps the root on sys.path
        self.write("calc.py", "def add(a, b):\n    return a + b\n")
        self.write("tests/test_calc.py", "import unittest\nimport calc\n\n\nclass T(unittest.TestCase):\n"
                   "    def test_add(self):\n        self.assertEqual(calc.add(1, 2), 3)\n")
        with mock.patch.object(c, "_no_pytest", lambda env=None: True):
            cmd = c.draft_verify(self.p, self.brief("calc.py"))
        self.assertIn("unittest discover", cmd)
        self.assertNotIn("-I", cmd.split())
        self.assertNotIn("pytest", cmd)
        import shlex
        import subprocess
        r = subprocess.run(shlex.split(cmd), cwd=self.p.root, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])

    def test_the_probe_asks_the_projects_own_python3(self):  # T-12398: the .venv's python3 is the one the command runs
        venv = os.path.join(self.p.root, ".venv", "bin")
        os.makedirs(venv)
        stub = os.path.join(venv, "python3")
        self.write("lib/m.py")
        self.write("lib/tests/test_m.py", "def test_m():\n    pass\n")
        for code, no_pytest in ((0, False), (1, True)):  # the stub's exit: 0 imports pytest, 1 cannot; the ambient python3 is not asked
            with open(stub, "w", encoding="utf-8") as f:
                f.write(f"#!/bin/sh\nexit {code}\n")
            os.chmod(stub, 0o755)
            c._PYTEST_PROBE.clear()  # the probe is cached per PATH: this stub's PATH is the same in both rounds
            self.assertIs(c._no_pytest(env=c._probe_env(self.p.root)), no_pytest, code)
            cmd = c.draft_verify(self.p, self.brief("lib/m.py"))
            self.assertEqual(cmd.startswith("python3 -m pytest"), not no_pytest, cmd)
        c._PYTEST_PROBE.clear()

    def test_go_scope_drafts_go_test_of_its_package(self):
        self.write("svc/x.go", "package svc\n")
        self.write("svc/x_test.go", "package svc\n\nimport \"testing\"\n\nfunc TestX(t *testing.T) {}\n")
        self.assertEqual(c.draft_verify(self.p, self.brief("svc/x.go")), "go test ./svc")

    def test_go_scope_in_the_root_drafts_the_root_package(self):
        self.write("x.go", "package main\n")
        self.write("x_test.go", "package main\n\nfunc TestX(t *testing.T) {}\n")
        self.assertEqual(c.draft_verify(self.p, self.brief("x.go")), "go test .")

    def test_go_test_module_with_no_test_drafts_nothing(self):
        self.write("svc/x.go", "package svc\n")
        self.write("svc/x_test.go", "package svc\n")
        self.assertIsNone(c.draft_verify(self.p, self.brief("svc/x.go")))

    def test_js_scope_drafts_node_test_beside_it(self):
        self.write("ui/card.js", "export const card = 1;\n")
        self.write("ui/card.test.js", "test('card', () => {});\n")
        self.assertEqual(c.draft_verify(self.p, self.brief("ui/card.js")), "node --test ui/card.test.js")

    def test_cjs_scope_drafts_node_test_beside_it(self):  # T-8599
        self.write("ui/card.cjs", "module.exports = 1;\n")
        self.write("ui/card.test.cjs", "test('card', () => {});\n")
        self.assertEqual(c.draft_verify(self.p, self.brief("ui/card.cjs")), "node --test ui/card.test.cjs")

    def test_a_test_file_in_the_scope_is_not_the_scope(self):
        self.write("ui/card.test.js", "test('card', () => {});\n")
        self.assertIsNone(c.draft_verify(self.p, self.brief("ui/card.test.js")))

    def test_an_absolute_or_escaping_scope_path_drafts_nothing(self):
        self.write("x.go", "package main\n")
        self.write("x_test.go", "package main\n\nfunc TestX(t *testing.T) {}\n")
        self.assertIsNone(c.draft_verify(self.p, self.brief(os.path.join(self.p.root, "x.go"))))
        self.assertIsNone(c.draft_verify(self.p, self.brief("../x.go")))
