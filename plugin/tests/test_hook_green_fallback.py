"""T-5085: the hook entry answers from the green tree (refs/sampo/green/hook) when both the working copy and HEAD of
Sampo's library fail to import; with no green ref it fails closed as before."""
# map-links: plugin/hooks/hook plugin/lib/sampo/greenref.py plugin/lib/sampo/train.py plugin/lib/sampo/doctor.py
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

from helpers import HOOK, ForemanTestCase, read_text

from sampo import core as c
from sampo import doctor, greenref


class GreenFallback(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", tid, "add", "reproduce")
        self.fm("task", "step", tid, "add", "fix")
        self.fm("task", "ac", tid, "add", "works", "--verify", "pytest")
        self.fm("focus", tid)

    def git(self, cwd, *args):
        return subprocess.run(["git", "-C", cwd, "-c", "user.email=t@t", "-c", "user.name=t", *args], check=True,
                              capture_output=True, text=True).stdout

    def copy_plugin(self, folder="fcopy"):
        """Sampo's plugin folder as a repo of its own (plugin/ at the top), committed as it is now: the good copy."""
        copy = os.path.join(self.tmp, folder)
        shutil.copytree(c.PLUGIN_ROOT, os.path.join(copy, "plugin"),
                        ignore=shutil.ignore_patterns("__pycache__", "tests"))
        self.git(copy, "init", "-q")
        self.git(copy, "add", "-A")
        self.git(copy, "commit", "-qm", "good")
        return copy

    def break_hooks(self, copy):
        with open(os.path.join(copy, "plugin", "lib", "sampo", "hooks.py"), "a") as f:
            f.write("\ndef broken(:\n")

    def pre(self, copy, path):
        """A PreToolUse Write to `path` through the copy's own hook entry, as Claude Code would run it."""
        payload = {"session_id": "sess-1", "cwd": self.repo, "hook_event_name": "PreToolUse", "tool_name": "Write",
                   "tool_input": {"file_path": path, "content": "x"}}
        return subprocess.run([sys.executable, os.path.join(copy, "plugin", "hooks", "hook"), "PreToolUse"],
                              input=json.dumps(payload), capture_output=True, text=True,
                              env=dict(os.environ, FOREMAN_HOME=self.home), cwd=self.repo, timeout=60)

    def protected(self):
        return os.path.join(self.home, "plugin", "lib", "fmcore.py")  # the guard refuses a write here (test_hooks)

    def ordinary(self):
        return os.path.join(self.repo, "src", "ok.py")

    def test_the_green_tree_answers_when_head_and_the_working_copy_both_fail(self):
        copy = self.copy_plugin()
        sha = greenref.record_smoke(copy, self.git(copy, "rev-parse", "HEAD").strip())
        self.assertEqual(greenref.read(copy), sha)
        self.break_hooks(copy)
        self.git(copy, "commit", "-qam", "broken head")
        self.break_hooks(copy)  # the working copy broken as well
        block = self.pre(copy, self.protected())
        self.assertEqual(block.returncode, 2, block.stderr)
        self.assertNotIn("fail-closed", block.stderr, "the green guard answers, it does not fail closed")
        allow = self.pre(copy, self.ordinary())
        self.assertEqual(allow.returncode, 0, allow.stderr)
        log = read_text(os.path.join(self.home, "state", "logs", "hooks.log"))
        self.assertIn(f"tested library {sha[:12]}", log)
        status = doctor.check_hook_fallback()
        self.assertEqual(status.status, "FAIL")
        self.assertIn(sha[:12], status.detail)
        gate = subprocess.run([sys.executable, os.path.join(copy, "plugin", "hooks", "hook"), "TaskCompleted"],
                              input="{}", text=True, capture_output=True, cwd=self.repo, timeout=60)
        self.assertEqual(gate.returncode, 2)
        self.assertIn("evidence", gate.stderr)

    def test_a_ref_alone_or_changed_policy_cannot_restore_an_old_authorization(self):
        copy = self.copy_plugin()
        old = self.git(copy, "rev-parse", "HEAD").strip()
        self.break_hooks(copy)
        self.git(copy, "commit", "-qam", "broken")
        greenref.mark(copy, old)
        self.assertIn("fail-closed", self.pre(copy, self.ordinary()).stderr)
        with self.assertRaises(greenref.RefusedSha):
            greenref.record_smoke(copy, old)  # checkout has moved

        copy = self.copy_plugin("other")
        greenref.record_smoke(copy, self.git(copy, "rev-parse", "HEAD").strip())
        self.break_hooks(copy)
        with open(os.path.join(copy, "plugin", "lib", "fmguard.py"), "a") as f:
            f.write("# new policy")
        self.git(copy, "commit", "-qam", "policy change")
        self.assertIn("fail-closed", self.pre(copy, self.ordinary()).stderr)

    def test_a_public_receipt_or_symbolic_ref_does_not_count(self):
        copy = self.copy_plugin()
        sha = greenref.record_smoke(copy, self.git(copy, "rev-parse", "HEAD").strip())
        receipt = os.path.join(copy, ".git", "sampo-hook-tested")
        self.break_hooks(copy)
        self.git(copy, "commit", "-qam", "broken")
        os.chmod(receipt, 0o644)
        self.assertIn("fail-closed", self.pre(copy, self.ordinary()).stderr)
        os.chmod(receipt, 0o600)
        self.git(copy, "branch", "old", sha)
        self.git(copy, "symbolic-ref", greenref.HOOK_REF, "refs/heads/old")
        self.assertIn("fail-closed", self.pre(copy, self.ordinary()).stderr)

    def test_with_no_green_ref_the_guard_fails_closed(self):
        copy = self.copy_plugin()
        self.break_hooks(copy)
        self.git(copy, "commit", "-qam", "broken head")
        self.break_hooks(copy)
        for path in (self.protected(), self.ordinary()):
            r = self.pre(copy, path)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn("fail-closed", r.stderr)

    def test_a_green_ref_naming_a_broken_commit_also_fails_closed(self):
        copy = self.copy_plugin()
        self.break_hooks(copy)
        self.git(copy, "commit", "-qam", "broken head")
        greenref.mark(copy, self.git(copy, "rev-parse", "HEAD").strip())  # the green ref points at the broken commit
        self.break_hooks(copy)
        r = self.pre(copy, self.ordinary())
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("fail-closed", r.stderr)

    def test_a_committed_copy_that_fails_to_run_is_unregistered_and_gives_none(self):  # T-12366
        from unittest import mock
        from sampo import hooks
        copy = self.copy_plugin()
        guard = os.path.join(copy, "plugin", "lib", "fmguard.py")
        with open(guard, "a") as f:
            f.write("\nraise RuntimeError('broken at import')\n")
        self.git(copy, "commit", "-qam", "guard that fails to run in HEAD")
        with mock.patch.object(c, "PLUGIN_ROOT", os.path.join(copy, "plugin")), \
                mock.patch.dict(hooks._PINNED, clear=True), mock.patch.dict(sys.modules):
            self.assertIsNone(hooks._committed("fmguard"))
            self.assertNotIn("fmguard_committed", sys.modules)

    def test_one_head_is_read_as_one_commit_even_when_head_moves_between_loads(self):  # T-11532
        from unittest import mock
        from sampo import hooks
        copy = self.copy_plugin()
        guard = os.path.join(copy, "plugin", "lib", "fmguard.py")
        with mock.patch.object(c, "PLUGIN_ROOT", os.path.join(copy, "plugin")), \
                mock.patch.dict(hooks._PINNED, clear=True), mock.patch.dict(sys.modules):
            first = hooks._committed("fmguard")
            self.assertIsNotNone(first)
            with open(guard, "a") as f:
                f.write("\nPINNED_MARK = 'moved'\n")
            self.git(copy, "commit", "-qam", "head moves on")
            again = hooks._committed("fmguard")
            self.assertIsNotNone(again)
            self.assertFalse(hasattr(again, "PINNED_MARK"), "the second load named the commit the first one pinned")

    def test_the_hook_entry_names_the_same_ref_as_greenref(self):
        m = re.search(r'^GREEN_REF = "([^"]+)"', read_text(HOOK), re.M)
        self.assertIsNotNone(m, "hooks/hook names its green ref")
        self.assertEqual(m.group(1), greenref.HOOK_REF)


if __name__ == "__main__":
    unittest.main()
