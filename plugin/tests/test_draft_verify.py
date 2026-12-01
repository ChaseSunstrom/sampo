"""T-6976 (T-8283): a batch's members get a verify command drafted from their scope's own test module, for Python, Go and
plain JavaScript scopes alike. A module that holds no test drafts nothing. Only files are made here; no command runs."""
import os
import tempfile
import types
import unittest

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
        self.assertEqual(c.draft_verify(self.p, self.brief("lib/m.py")), "python3 -m pytest -q lib/tests/test_m.py")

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

    def test_a_test_file_in_the_scope_is_not_the_scope(self):
        self.write("ui/card.test.js", "test('card', () => {});\n")
        self.assertIsNone(c.draft_verify(self.p, self.brief("ui/card.test.js")))

    def test_an_absolute_or_escaping_scope_path_drafts_nothing(self):
        self.write("x.go", "package main\n")
        self.write("x_test.go", "package main\n\nfunc TestX(t *testing.T) {}\n")
        self.assertIsNone(c.draft_verify(self.p, self.brief(os.path.join(self.p.root, "x.go"))))
        self.assertIsNone(c.draft_verify(self.p, self.brief("../x.go")))
