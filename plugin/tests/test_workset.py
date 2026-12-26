"""T-6119: a model's test command reaches the builder brief only with the flags its runner takes, boolean ones by their exact
spelling. A glued short option with a value (pytest -pevil, -c.ini, cargo -Z…) and a valued flag whose next word is a
test file (pytest --basetemp tests/test_mod.py) are refused, so no positional path is read as a flag's value."""
# map-links: plugin/lib/sampo/workset.py

import os
import unittest

from helpers import ForemanTestCase

TRACKED = {"plugin/tests/run.py", "tests/test_mod.py", "pkg/mod.py"}


class DirectoryTraversal(unittest.TestCase):
    @unittest.skipUnless(hasattr(os, "O_PATH"), "search-only directory descriptors")
    def test_confirming_a_known_file_needs_no_directory_listing(self):
        import tempfile
        from unittest import mock
        from sampo import workset

        real_open = os.open

        def restricted(path, flags, *args, **kwargs):
            if flags & os.O_DIRECTORY and not flags & os.O_PATH:
                raise PermissionError("no directory listing")
            return real_open(path, flags, *args, **kwargs)

        with tempfile.TemporaryDirectory() as root:
            os.mkdir(os.path.join(root, "pkg"))
            source = os.path.join(root, "pkg", "code")
            with open(source, "wb") as f:
                f.write(b"data")
            os.symlink("pkg", os.path.join(root, "other"))
            os.symlink("code", os.path.join(root, "pkg", "alias"))
            with mock.patch.object(workset.os, "open", side_effect=restricted):
                identity, data = workset._regular(root, "pkg/code", 4, True)
                self.assertEqual(data, b"data")
                self.assertEqual(workset._regular(root, "pkg/code", 4, False), (identity, None))
                self.assertEqual(workset._regular(root, "pkg/code", 3, True), (None, None))
                for link in ("other/code", "pkg/alias"):
                    with self.assertRaises(OSError):
                        workset._regular(root, link, 4, True)
            os.link(source, os.path.join(root, "copy"))
            self.assertEqual(workset._regular(root, "pkg/code", 4, True), (None, None))


class Attribution(ForemanTestCase):
    def test_the_fallback_child_keeps_the_request_identity(self):
        from unittest import mock
        from sampo import ideas, workset
        self.fm("init")
        with mock.patch.object(ideas, "run_children", return_value=[("ok", None)]) as run:
            workset._haiku("find files", project="fixture", task="T-0088")
        self.assertEqual({k: run.call_args.kwargs[k] for k in ("project", "task", "role")},
                         {"project": "fixture", "task": "T-0088", "role": "working-set"})


class NoPytestHere(ForemanTestCase):  # T-14254: a pytest line fails in every check of a machine without pytest
    def no_pytest(self, cmd, root, notes=None):
        return "python3 can't import pytest" if "pytest" in cmd else None

    def test_a_note_s_pytest_line_becomes_run_py_and_one_with_no_run_py_is_refused(self):
        from unittest import mock
        from sampo import core as c, workset
        root = os.path.join(self.tmp, "r")
        for d in ("tests", "other"):
            os.makedirs(os.path.join(root, d))
        open(os.path.join(root, "tests", "run.py"), "w").close()
        doc = {"ranges": [], "tests": ["python3 -m pytest -q tests/test_mod.py"]}
        with mock.patch.object(c, "unrunnable", side_effect=self.no_pytest):
            note, why = workset.validate(root, "HEAD", doc, tracked=TRACKED)
            self.assertEqual((note and note["tests"], note and note["files"]),
                             (["python3 tests/run.py test_mod"], ["tests/test_mod.py"]), why)
            note, why = workset.validate(root, "HEAD", {"ranges": [], "tests": ["python3 -m pytest -m slow -q"]}, tracked=TRACKED)
        self.assertIsNone(note)
        self.assertIn("pytest", why)

    def test_a_worker_is_offered_the_run_py_form_of_a_stored_pytest_line(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core as c, serve
        os.makedirs(os.path.join(self.tmp, "tests"))
        open(os.path.join(self.tmp, "tests", "run.py"), "w").close()
        b = SimpleNamespace(id="T-1", meta={"plan_verify": ["python3 -m pytest -q tests/test_mod.py"]})
        with mock.patch.object(c, "unrunnable", side_effect=self.no_pytest):
            text = serve._worker_checks(b, "plan_verify", "Checks", 200, self.tmp)
        self.assertIn("python3 tests/run.py test_mod", text)
        self.assertNotIn("pytest", text)


class FlagAllowlist(ForemanTestCase):
    def why(self, cmd):
        from sampo import workset
        return workset._test_cmd(cmd, TRACKED)

    def test_the_boolean_flags_of_each_runner_pass(self):
        for cmd in ("pytest -q", "pytest -x tests/test_mod.py -k beta", "pytest --lf", "pytest --ff -v",
                    "pytest -s tests/test_mod.py::T::test_beta", "python3 -m pytest -m slow -q",
                    "python3 tests/test_mod.py -v", "python3 -m unittest tests/test_mod.py -q",
                    "cargo test -q", "cargo test -v", "go test -v"):
            with self.subTest(cmd):
                self.assertEqual(self.why(cmd), "")

    def test_a_flag_the_request_did_not_list_is_refused(self):  # T-8952: the listed set only (T-6119), not a runner's wider one
        for cmd in ("pytest -vv tests/test_mod.py", "pytest -s -vv tests/test_mod.py::T::test_beta", "cargo test --quiet",
                    "cargo test --verbose", "go test -race", "go test -v -short", "npm test --silent"):
            with self.subTest(cmd):
                self.assertNotEqual(self.why(cmd), "")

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


class BaseFailures(ForemanTestCase):
    def test_missing_tests_and_malformed_results_never_displace_a_real_base_failure(self):
        from sampo import workset
        failures = [(1, "cmd", "✗ exit 1 · no test matches selected_case"),
                    (2, "cmd", "✗ exit 126 · cannot execute"),
                    (3, "cmd", "✗ exit 127 · missing"),
                    (4, "cmd", "✗ exit 1 · aborted [inconclusive]"),
                    (5, "cmd", "✗ exit 1 · bad\ud800"),
                    (6, "cmd", "✗ exit 1 · bad\u202e"),
                    (7, "cmd", "✗ exit 1 · " + "é" * 400),
                    (8, "cmd", "✗ exit " + "9" * 5000),
                    (9, "cmd", "✗ exit 1 · AssertionError")]
        result = workset._failed_at_base(failures, [])
        self.assertEqual(result.count("Criterion"), 1)
        self.assertIn("Criterion 9 failed at base", result)
        self.assertIn("AssertionError", result)


class TokenTotals(ForemanTestCase):
    def test_cache_writes_are_counted_once_across_client_spellings(self):
        from sampo import workset
        for fields in ({"cache_write": 31}, {"cache_creation": 31}, {"cache_write": 31, "cache_creation": 31},
                       {"cache_creation_input_tokens": 31}, {"cache_write": True, "cache_creation": 31}):
            with self.subTest(fields=fields):
                self.assertEqual(workset._tokens(dict(fields, cache_read=50, input_tokens=19, output_tokens=11)),
                                 (100, 11))
        self.assertEqual(workset._tokens({"cache_read_input_tokens": 17, "cache_write": -1}), (17, 0))
