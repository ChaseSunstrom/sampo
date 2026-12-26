"""T-4308. A tested import can recover a damaged library, never roll back a pending guard edit."""
# map-links: plugin/hooks/hook plugin/lib/sampo/greenref.py plugin/lib/sampo/doctor.py
import json
import subprocess
import sys
from pathlib import Path

from helpers import ForemanTestCase
from test_live_at_once import HOOKS
from test_reach_needs import commit
from sampo import core as c, greenref


class LastSmoke(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.entry = Path(self.repo, "plugin/hooks/hook")
        self.good = commit(self.repo, {
            "plugin/hooks/hook": Path(c.PLUGIN_ROOT, "hooks/hook").read_text(),
            "plugin/lib/sampo/__init__.py": "", "plugin/lib/sampo/core.py": "",
            "plugin/lib/fmguard.py": "# checked policy\n", "plugin/lib/sampo/hooks.py": HOOKS,
        }, "tested hook")
        greenref.record_smoke(self.repo, self.good)
        commit(self.repo, {"plugin/lib/sampo/hooks.py": HOOKS + "def broken(:\n"}, "interrupted append")

    def answer(self, command, event="PreToolUse"):
        return subprocess.run([sys.executable, self.entry, event], text=True, capture_output=True,
                              input=json.dumps({"tool_input": {"command": command}}), cwd=self.repo, timeout=20)

    def test_read_and_refusal_use_the_receipt_but_completion_cannot_borrow_it(self):
        for command, code in (("ls", 0), ("other", 2)):
            result = self.answer(command)
            self.assertEqual(result.returncode, code, result.stderr)
            self.assertIn("tested library " + self.good[:12], result.stderr)
        result = self.answer("", "TaskCompleted")
        self.assertEqual(result.returncode, 2)
        self.assertIn("evidence", result.stderr)

    def test_no_recovery_past_an_uncommitted_policy_change(self):
        Path(self.repo, "plugin/lib/fmguard.py").write_text("# pending rule change\n")
        refused = self.answer("ls")
        self.assertEqual(refused.returncode, 2, refused.stderr)
        self.assertNotIn("tested library", refused.stderr)
        subprocess.run(["git", "add", "plugin/lib/fmguard.py"], cwd=self.repo, check=True)
        Path(self.repo, "plugin/lib/fmguard.py").write_text("# checked policy\n")
        self.assertEqual(self.answer("ls").returncode, 2, "a staged rule must also be honored")
