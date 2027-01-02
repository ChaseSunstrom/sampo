"""T-11018 (step 1 of the re-architecture): sampo/base/ is the bottom layer. Every module in it imports only the standard
library or another module of sampo.base, at any depth (a function-level import counts), so nothing it holds can pull
sampo.core or a higher layer in: an import cycle through the base would be a silent partial module at start-up."""
import ast
import os
import sys
import unittest

from helpers import LIB, SampoTestCase

BASE = os.path.join(LIB, "sampo", "base")
STDLIB = getattr(sys, "stdlib_module_names", frozenset())


def foreign_imports(src):
    """The imported module names in src that are neither standard library nor sampo.base. A relative import of one
    dot stays in sampo.base (`from . import x`, `from .text import y`); two or more dots reach past it (`from ..core`)."""
    bad = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if node.level > 1:
                    bad.append("." * node.level + (node.module or ""))
                continue
            names = [node.module or ""]
        else:
            continue
        for name in names:
            if name.split(".")[0] in STDLIB or name == "sampo.base" or name.startswith("sampo.base."):
                continue
            bad.append(name)
    return bad


def base_files():
    return sorted(os.path.join(BASE, f) for f in os.listdir(BASE) if f.endswith(".py"))


class Layers(SampoTestCase):
    def test_base_holds_the_expected_modules(self):
        names = sorted(os.path.basename(p) for p in base_files())
        self.assertEqual(names, ["__init__.py", "clock.py", "deniedfiles.py", "infra.py", "paths.py", "text.py"])

    def test_every_base_module_imports_only_stdlib_or_base(self):
        seen = 0
        for path in base_files():
            with open(path, encoding="utf-8") as f:
                src = f.read()
            seen += sum(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(ast.parse(src)))
            self.assertEqual(foreign_imports(src), [], os.path.relpath(path, LIB))
        self.assertGreater(seen, 0)  # the walk saw imports at all: a vacuous pass would be no pass

    def test_a_change_under_base_counts_as_a_code_change(self):
        # a loop re-execs when Sampo's code moved; a module moved into sampo/base/ is that code too
        from sampo import core as c
        stamp = c.code_stamp()
        self.assertIn(os.path.join(BASE, "paths.py"), stamp)
        self.assertIn(os.path.join(c.os.path.dirname(c.__file__), "core.py"), stamp)

    def test_checker_sees_function_level_and_relative_imports(self):
        # the checker is tested on text, not on the real files: a function-level import of sampo.core is caught
        src = "def f():\n    import sampo.core\n    from sampo import hooks\n    from ..core import x\n    import json\n"
        self.assertEqual(foreign_imports(src), ["sampo.core", "sampo", "..core"])
        self.assertEqual(foreign_imports("from sampo.base.text import plain\nimport re\n"), [])


if __name__ == "__main__":
    unittest.main()
