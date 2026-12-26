"""T-5091. Exercise real publications and recovery locally. The tiny plugin's guard is only a fixture."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/release.py plugin/lib/sampo/lanes.py plugin/hooks/hook
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest import mock

from test_train_live import FrontCase
from test_reach_needs import commit
from sampo import core as c, greenref, hooksmoke, lanes, release, train

HOOKS = """import json, sys
def log_error(event, message):
    print(message, file=sys.stderr)
def run(event, raw):
    if event == "PreToolUse":
        return 0 if json.loads(raw)["tool_input"]["command"] == "ls" else 2
    return 0
"""


class LiveAtOnce(FrontCase):
    def install(self):
        # The real dispatcher and a small deterministic library exercising every smoke payload.
        self.entry = Path(self.repo, "plugin", "hooks", "hook")
        return commit(self.repo, {
            "plugin/hooks/hook": Path(c.PLUGIN_ROOT, "hooks", "hook").read_text(),
            "plugin/lib/sampo/__init__.py": "",
            "plugin/lib/sampo/core.py": "",
            "plugin/lib/fmguard.py": "",
            "plugin/lib/sampo/hooks.py": HOOKS,
            "test_unrelated.py": """import unittest
from pathlib import Path
class Elsewhere(unittest.TestCase):
    def test_format(self):
        self.assertTrue(Path("src/a.py").read_text().startswith("A = "))
""",
        }, "working plugin and a test outside the recorded reach")

    def publish(self):
        task = self.make(1)
        with mock.patch.object(c, "PLUGIN_ROOT", str(self.entry.parents[1])), \
                mock.patch.object(hooksmoke, "run", wraps=hooksmoke.run) as smoke:
            out = train._run(self.p, self.repo, [task], defer_verify=True)
            smoke.assert_called_once()
        self.assertEqual(out["merged"], [task])
        self.assertEqual(self.writes.read_text().splitlines(), ["front"])
        self.assertTrue(out["verify_owed"])
        tip = out["tip"]
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)
        self.assertEqual(greenref.read(self.repo), tip)
        self.assertNotIn("test_unrelated.py", lanes.pm_records(self.p)[tip]["reach"])
        return tip

    def test_red_outside_reach_keeps_the_merge_and_never_proves_the_red_tree(self):
        base = self.install()
        tip = self.publish()
        with mock.patch.dict(os.environ, FM_POSTMERGE_RERUN="sh suite.sh"):
            lanes.pm_run(self.p, self.repo)
        row = lanes.pm_records(self.p)[tip]
        self.assertEqual(row["state"], "kept", row)
        self.assertIn("test_unrelated.Elsewhere", row["classes"])
        self.assertEqual(self.git("rev-parse", "HEAD"), tip, "trunk stays")
        self.assertIsNone(release._verified(self.p, self.repo, "sh suite.sh", base, "", at=tip)[0])

    def test_pre_tool_import_recovery_uses_the_train_receipt(self):
        self.install()
        tip = self.publish()
        commit(self.repo, {"plugin/lib/sampo/hooks.py": HOOKS + "def broken(:\n"}, "interrupted edit")
        for command, expected in (("ls", 0), ("other", 2)):
            result = subprocess.run([sys.executable, self.entry, "PreToolUse"], cwd=self.repo,
                                    input=json.dumps({"tool_input": {"command": command}}),
                                    capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, expected, result.stderr)
            self.assertIn("tested library " + tip[:12], result.stderr)
