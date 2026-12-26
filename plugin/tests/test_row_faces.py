"""T-5269. Verify generated tokens plus real Python and mod rendering with no host session."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import helpers  # noqa: F401  (provide the library path in isolated runner children)
from sampo import smithtui

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods" / "sampo-ui"
LIVE = ROOT / "plugin" / "web" / "live"


class RowFaces(unittest.TestCase):
    def test_smith_uses_the_same_action_and_status_for_each_tool(self):
        data = json.loads((LIVE / "row-faces.json").read_text())
        for action in ("read", "edit", "write", "run"):
            face = data["tools"][data["actions"][action]]
            for status in ("ok", "running", "error", "background", "refused"):
                parts = smithtui.entry_segments(dict(kind="action", action=action, result=status, target="file"), 80)
                self.assertEqual(parts[0][0].strip(), data["marks"][status][0])
                self.assertEqual(parts[1][0].strip(), face["icon"] + " " + face["verb" if status == "running" else "done"])
                self.assertEqual(parts[1][1], face["role"])
                if status == "refused":
                    self.assertEqual(parts[2], ("file", "bad"))
                    self.assertEqual(parts[-1][0].strip(), "GUARD")

    def test_the_generator_fails_on_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            mod = Path(tmp) / "mods" / "sampo-ui"
            live = Path(tmp) / "plugin" / "web" / "live"
            for dest in (mod / "tools", mod / "hooks", live):
                dest.mkdir(parents=True)
            for name in ("tools/board_palette.py", "hooks/board-palette.ts", "hooks/row-faces.ts"):
                shutil.copyfile(MOD / name, mod / name)
            for name in ("row-faces.json", "board-tokens.json"):
                shutil.copyfile(LIVE / name, live / name)
            cmd = [sys.executable, str(mod / "tools/board_palette.py"), "--check"]
            good = subprocess.run(cmd, capture_output=True, timeout=30)
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            (mod / "hooks/row-faces.ts").write_text("stale")
            bad = subprocess.run(cmd, capture_output=True, timeout=30)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b"row-faces.ts", bad.stdout)

    @unittest.skipUnless(shutil.which("bun"), "Bun is needed to execute the mod's TypeScript offline")
    def test_toolface_dynamic_edits_aliases_palette_and_unknown_inputs(self):
        code = """
import assert from 'node:assert/strict'
import { ROW } from './hooks/row-faces'
import { BOARD } from './hooks/board-palette'
import { toolFace, spin, setPalette } from './hooks/kit'
setPalette('default')
for (const [name, face] of Object.entries(ROW.tools)) {
  const f = toolFace(name, {})
  assert.equal(f.icon, face.icon)
  assert.equal(f.color, BOARD[face.role], name)
}
for (const [name, tool] of Object.entries(ROW.aliases)) assert.equal(toolFace(name, {}).icon, ROW.tools[tool].icon)
assert.equal(toolFace('MultiEdit', {edits:[{new_string:'a',old_string:'b'}]}).add, 1)
assert.equal(toolFace('mcp__docs__lookup', {}).verb, 'lookup')
assert.equal(toolFace('__proto__', {}).icon, ROW.tools.Unknown.icon)
assert.equal(spin(3), ROW.marks.running[3])
"""
        result = subprocess.run(["bun", "--no-install", "-e", code], cwd=MOD, timeout=30, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
