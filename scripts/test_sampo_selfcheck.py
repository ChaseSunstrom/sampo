"""Private repositories and markers only. No operator state, live projects or agents."""
import contextlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import sampo_selfcheck as check


class Diagnostic(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.base = Path(work.name).resolve()
        self.root = self.base / "probe"
        self.primary = self.base / "main"
        self.primary.mkdir()

        def git(*args):
            subprocess.run(["/usr/bin/git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                            "-c", "core.hooksPath=/dev/null", *args], cwd=self.primary, env=check.BASE, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

        git("init", "-q")
        (self.primary / ".gitignore").write_text("state/\n")
        (self.primary / "one").write_text("tracked\n")
        git("add", ".")
        git("commit", "-m", "fixture")
        git("worktree", "add", "--detach", str(self.root))
        self.enterContext(mock.patch.object(check, "ROOT", self.root))

    def test_refuses_a_primary_tree_including_its_state(self):
        with mock.patch.object(check, "ROOT", self.primary), self.assertRaises(ValueError):
            check.checkout()

    def test_refuses_changes_and_even_ignored_state_before_mounting(self):
        check.checkout()
        (self.root / "one").write_text("edit\n")
        with self.assertRaises(ValueError):
            check.checkout()
        (self.root / "one").write_text("tracked\n")
        (self.root / "state").mkdir()
        (self.root / "state/settings.json").write_text("{}")
        with self.assertRaises(ValueError):
            check.checkout()

    def test_no_fallback_or_success_report_on_launch_failure(self):
        with (mock.patch.object(check, "checkout", return_value=("a" * 40, None, None, ())),
              mock.patch.object(check, "diagnostic", side_effect=OSError("no bwrap")) as invoke,
              contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())):
            self.assertEqual(check.main([]), 2)
            self.assertEqual(invoke.call_count, 1)

    def test_preserves_the_failed_diagnostic_and_runs_both(self):
        out = io.StringIO()
        with (mock.patch.object(check, "diagnostic", side_effect=(1, 0)) as invoke, contextlib.redirect_stdout(out)):
            self.assertEqual(check.main([]), 1)
            self.assertEqual([call.args[0] for call in invoke.call_args_list], ["doctor", "replay"])
        self.assertIn("Diagnostic only", out.getvalue())
        self.assertIn("No operator history", out.getvalue())

    def test_only_the_two_unmodified_commands_are_available(self):
        with self.assertRaises(ValueError):
            check.command("replay --accept", self.base, check.checkout())
        with self.assertRaises(ValueError):
            check.command("doctor --fix", self.base, check.checkout())


    def test_empty_output_or_no_commands_cannot_be_reported_as_a_pass(self):
        meta = check.checkout()
        for name, output in (("doctor", ""), ("replay", "Guard replay: 0 real commands from the last 14 days\n"
                                                      "  guard cases: 131 labelled, 0 drifted\n"),
                             ("replay", "Guard replay: 3 real commands from the last 14 days\n")):
            with (self.subTest(name=name, output=output), contextlib.redirect_stdout(io.StringIO()),
                  mock.patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, output)),
                  self.assertRaises(ValueError)):
                check.diagnostic(name, meta)

    def test_an_input_revision_change_invalidates_the_result(self):
        with (mock.patch.object(check, "checkout", side_effect=[("a" * 40,), ("b" * 40,)]),
              mock.patch.object(check, "diagnostic", return_value=0),
              contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())):
            self.assertEqual(check.main(["replay"]), 2)

    def test_doctor_can_reuse_its_own_imports_but_never_a_host_cache(self):
        lib = self.root / "plugin/lib"
        cache = lib / "sampo/__pycache__"
        cache.mkdir(parents=True)
        (cache / "stale").write_text("private")
        # A second Python process must see the same private cache, even with the source mounted read-only.
        program = r"""
import os, pathlib, sys, subprocess
root = pathlib.Path("/work/plugin/lib")
assert not (root / "sampo/__pycache__/stale").exists()
assert not sys.dont_write_bytecode
for location in [root, root / "sampo"]:
    path = location / "__pycache__" / "marker"
    assert not path.exists()
    path.write_text("current")
    subprocess.run([sys.executable, "-c", "import pathlib,sys; assert not sys.dont_write_bytecode and "
                    "pathlib.Path(sys.argv[1]).read_text() == 'current'", str(path)], check=True)
    try:
        (location / "changed.py").write_text("bad")
    except OSError:
        pass
    else:
        raise AssertionError("candidate sources are writable")
print("fm doctor: OK (1 pass, 0 warn, 0 fail)")
"""
        meta = check.checkout()
        for _ in range(2):
            out = io.StringIO()
            with mock.patch.object(check, "PREPARE", program), contextlib.redirect_stdout(out):
                self.assertEqual(check.diagnostic("doctor", meta), 0, out.getvalue())
            self.assertEqual(check.checkout(), meta)
            self.assertEqual(list(cache.iterdir()), [cache / "stale"])
            self.assertFalse((lib / "__pycache__").exists())

    def test_an_indirect_cache_refuses_the_launch_and_unwinds_the_first_mount_point(self):
        lib = self.root / "plugin/lib"
        package = lib / "sampo"
        package.mkdir(parents=True)
        external = self.base / "outside"
        external.mkdir()
        meta = check.checkout()
        (package / "__pycache__").symlink_to(external, target_is_directory=True)
        with self.assertRaises(ValueError):
            check.checkout()
        # Even a redirect inserted after the checkout check must fail before the guest runs.
        with mock.patch.object(subprocess, "run") as launch, self.assertRaises(ValueError):
            check.diagnostic("doctor", meta)
        launch.assert_not_called()
        self.assertFalse((lib / "__pycache__").exists())
        self.assertEqual(list(external.iterdir()), [])

    def test_the_guest_has_its_own_namespace_and_only_the_checkout(self):
        cache = self.root / "__pycache__"
        cache.mkdir()
        (cache / "stale").write_text("unused")
        (self.base / "foreign").write_text("not available to the guest")
        meta = check.checkout()
        seen = self.base / "scratch"
        seen.mkdir()
        with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR="/foreign", FOREMAN_STATE="/foreign",
                             GIT_CONFIG_GLOBAL="/foreign", BASH_ENV="/foreign", OTHER_SECRET="marker"):
            argv = check.command("doctor", seen, meta)
            self.assertIn("--unshare-all", argv)
            self.assertNotIn("--share-net", argv)
            self.assertNotIn("--ro-bind / /", " ".join(argv))
            self.assertEqual(argv[-2:], [check.PREPARE, "doctor"])
            # Test the real mount and environment without loading any doctor code.
            argv[-2:] = [r"""
import os, pathlib, subprocess, sys
P = pathlib.Path
assert not P(sys.argv[1]).exists()
assert os.readlink("/proc/self/ns/net") != sys.argv[2]
assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == sys.argv[3]
assert P("/work/one").read_text() == "tracked\n"
assert not P("/work/__pycache__/stale").exists()
assert not P("/git/config").exists()
assert os.environ.get("OTHER_SECRET") is None and os.environ.get("BASH_ENV") is None
assert os.environ["GIT_CONFIG_GLOBAL"] == "/dev/null"
assert os.environ["CLAUDE_CONFIG_DIR"] == "/home/probe/.claude"
assert os.environ["FOREMAN_STATE"] == "/home/probe/state"
assert P.home() == P("/home/probe")
try:
    P("/work/one").write_text("changed")
except OSError:
    pass
else:
    raise AssertionError("checkout was writable")
P("/home/probe/result").write_text("private")
""", str(self.base / "foreign"), os.readlink("/proc/self/ns/net"), meta[0]]
            proc = subprocess.run(argv, env=check.GUEST, stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
            self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual((seen / "home/result").read_text(), "private")
        self.assertEqual((self.root / "one").read_text(), "tracked\n")
