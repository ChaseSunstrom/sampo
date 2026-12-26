"""T-7981. Exercise project discovery and writes from a fresh interpreter in the shadow environment."""
# map-links: plugin/lib/sampo/shadow.py
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import LIB
from sampo import shadow
from test_code import CLOSE, FIX, FM, CodeCase, call, plan
from test_local_shadow import _project_fixture


class BuildInsideTheWall(CodeCase):
    def test_a_whole_run_plans_edits_runs_checks_and_commits_inside_the_job_sandbox(self):
        """T-14881: `sampo code` keeps its model on loopback, its own second sandbox and its commit in the walls run() puts round it."""
        from sampo import sandbox
        if not sandbox.available()[0]:
            self.skipTest("requires a local job sandbox")
        fake = self.serve("openai", plan(), call("run", cmd="python3 -c 'print(6 * 7)'"), *FIX, CLOSE)
        with mock.patch.dict(os.environ, {"HOME": "/nonexistent"}):  # the folder that holds the test's homes stays writable
            cmd = shadow._walled([sys.executable, FM, "code", "fix add", "--model", "fake"], self.repo, self.tmp)
        r = subprocess.run(cmd, cwd=self.repo, env=self.env(), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=110)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("a + b", self.calc())
        self.assertIn("42", fake.said(2), "the model's own command ran in its second sandbox")
        self.assertIn("calc.py", self.last_commit())


class ShadowChildProject(unittest.TestCase):
    def test_a_new_interpreter_can_find_the_brief_from_the_private_clone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, state, home, source = (Path(tmp, name) for name in ("repo", "state", "child", "source"))
            _, parent = _project_fixture(str(root), str(state))
            subprocess.run(["git", "init", "-q", str(source)], check=True)
            subprocess.run(["git", "-C", str(source), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                            "commit", "--allow-empty", "-qm", "start"], check=True)
            wt = shadow.throwaway(str(source), "T-0001")
            try:
                with mock.patch.dict(os.environ, {"FOREMAN_STATE": str(state)}):
                    self.assertTrue(shadow._seed(str(home), str(root), "T-0001", checkout=wt))
                    env = shadow._child_env(str(home))
                probe = """
import json, os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from sampo import core
p = core.find_project(os.getcwd())
if not p or Path(p.root).resolve() != Path.cwd().resolve():
    sys.exit("clone was not discovered")
if not Path(p.dir).resolve().is_relative_to(Path.home().resolve()):
    sys.exit("brief not private")
meta = json.loads(Path(p.dir, "meta.json").read_text())
if "trust" in meta or Path(meta["path"]).resolve() != Path.cwd().resolve():
    sys.exit("incorrect clone metadata")
print(Path(p.dir, "tasks", "T-0001-first.md").read_text(), end="")
"""
                result = subprocess.run([sys.executable, "-I", "-B", "-c", probe, LIB], check=True, capture_output=True,
                                        text=True, cwd=wt, env=env, timeout=30)
                self.assertEqual(result.stdout, Path(parent, "tasks", "T-0001-first.md").read_text())
            finally:
                shadow._drop(str(source), wt)

    def test_writing_the_discovered_project_leaves_parent_trust_and_brief_intact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, state, home = (Path(tmp, name) for name in ("repo", "state", "child"))
            home.mkdir()
            slug, parent = _project_fixture(str(root), str(state))
            meta = Path(parent, "meta.json")
            brief = Path(parent, "tasks", "T-0001-first.md")
            before = meta.read_bytes(), brief.read_bytes()
            with mock.patch.dict(os.environ, {"FOREMAN_STATE": str(state)}):
                self.assertTrue(shadow._seed(str(home), str(root), "T-0001"))
                env = shadow._child_env(str(home))
            child = home / ".claude" / "foreman" / "state" / "projects" / slug
            # Pin the destination before writing anything, even on a regression in discovery.
            probe = """
import json, os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from sampo import core
p = core.find_project(os.getcwd())
if not p or Path(p.dir).resolve() != Path(sys.argv[2]).resolve():
    sys.exit("failed to resolve the private project")
meta = Path(p.dir, "meta.json")
if "trust" in json.loads(meta.read_text()):
    sys.exit("inherited a grant")
meta.write_text('{"trust": "child"}')
Path(p.dir, "tasks", "T-0001-first.md").write_text("child")
"""
            subprocess.run([sys.executable, "-I", "-B", "-c", probe, LIB, child],
                           env=env, cwd=root, check=True, timeout=30)
            self.assertEqual((child / "tasks" / brief.name).read_text(), "child")
            self.assertEqual((meta.read_bytes(), brief.read_bytes()), before)
