"""T-6119: a model's test command reaches the builder brief only with the flags its runner takes, boolean ones by their exact
spelling. A glued short option with a value (pytest -pevil, -c.ini, cargo -Z…) and a valued flag whose next word is a
test file (pytest --basetemp tests/test_mod.py) are refused, so no positional path is read as a flag's value."""
# map-links: plugin/lib/sampo/workset.py

from helpers import ForemanTestCase

TRACKED = {"plugin/tests/run.py", "tests/test_mod.py", "pkg/mod.py"}


class FlagAllowlist(ForemanTestCase):
    def why(self, cmd):
        from sampo import workset
        return workset._test_cmd(cmd, TRACKED)

    def test_the_boolean_flags_of_each_runner_pass(self):
        for cmd in ("pytest -q", "pytest -x tests/test_mod.py -k beta", "pytest --lf", "pytest --ff -v",
                    "pytest -s -vv tests/test_mod.py::T::test_beta", "python3 -m pytest -m slow -q",
                    "python3 tests/test_mod.py -v", "python3 -m unittest tests/test_mod.py -q",
                    "cargo test -q", "cargo test --verbose", "go test -v -short", "npm test --silent"):
            with self.subTest(cmd):
                self.assertEqual(self.why(cmd), "")

    def test_a_glued_short_option_with_a_value_is_refused(self):
        for cmd in ("pytest -pevil", "pytest -p evil tests/test_mod.py", "pytest -c.ini", "pytest -cfoo.ini",
                    "pytest -o.addopts=x", "pytest -W.error", "pytest -n2", "cargo test -Zunstable-options",
                    "cargo test -Z unstable-options", "go test -exec=sh", "go test -count=1", "go test -run TestX"):
            with self.subTest(cmd):
                self.assertNotEqual(self.why(cmd), "")

    def test_a_valued_flag_does_not_take_a_test_file_as_its_value(self):
        for cmd in ("pytest -c tests/test_mod.py", "pytest --basetemp tests/test_mod.py",
                    "pytest --rootdir tests/test_mod.py", "python3 -m pytest -p tests/test_mod.py",
                    "python3 -m pytest --confcutdir tests/test_mod.py", "npm test --userconfig tests/test_mod.py",
                    "cargo test -q --target-dir tests/test_mod.py", "pytest -k tests/test_mod.py"):
            with self.subTest(cmd):
                self.assertNotEqual(self.why(cmd), "")

    def test_a_flag_of_another_runner_is_refused(self):
        for cmd in ("cargo test -k beta", "go test -k beta", "npm test -k beta", "cargo test -x",
                    "go test -q", "npm test -v tests/test_mod.py -x"):
            with self.subTest(cmd):
                self.assertNotEqual(self.why(cmd), "")
