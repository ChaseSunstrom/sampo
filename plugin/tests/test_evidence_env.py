"""Evidence runs inherit the default command environment, with a lane-local handoff for nested checks."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/py.py
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli, py
from sampo import core as c


class EvidenceEnv(ForemanTestCase):
    def test_a_run_command_gets_the_default_environment(self):
        with mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            cli._repeat_runs("/tmp", "sampo card list", 1, None)
        self.assertIsNone(run.call_args.kwargs.get("env"))

    def test_a_repeated_run_command_gets_the_default_environment_each_time(self):
        with mock.patch.object(c, "run_command", return_value=(0, "")) as run:
            cli._repeat_runs("/tmp", "true", 2, 60)
        self.assertEqual(run.call_count, 2)
        for call in run.call_args_list:
            self.assertIsNone(call.kwargs.get("env"))


class NestedLane(unittest.TestCase):
    """T-14787. Exercise the real evidence runner and selectors with inert entries. Mock both process boundaries."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.main = self.base / "main"
        (self.main / "plugin/bin").mkdir(parents=True)
        for binary in ("sampo", "fm"):
            (self.main / "plugin/bin" / binary).touch(mode=0o600)
        self.lane = self.worktree("subject")
        self.cli = self.lane / "plugin/lib/sampo/cli.py"
        self.cli.parent.mkdir(parents=True)
        self.cli.touch()

    def worktree(self, name):
        root = self.base / name
        entry = self.main / ".git/worktrees" / name
        entry.mkdir(parents=True)
        (root / "plugin/bin").mkdir(parents=True)
        root.chmod(0o700)
        (root / ".git").write_text(f"gitdir: {entry}\n")
        (root / ".git").chmod(0o600)
        (entry / "gitdir").write_text(f"{root / '.git'}\n")
        for binary in ("sampo", "fm"):
            (root / "plugin/bin" / binary).touch(mode=0o600)
        return root

    def evidence(self, parent, repeats=1, loaded=None):
        with mock.patch.dict(os.environ, parent, clear=True), \
                mock.patch.object(cli, "__file__", str(loaded or self.cli)), \
                mock.patch.object(c, "cargo_lane_env", return_value={}), \
                mock.patch.object(c, "_run_bash", return_value=(0, "")) as launch:
            cli._repeat_runs(str(self.lane), "sampo lane stats", repeats, 30)
            self.assertEqual(dict(os.environ), parent)
            self.assertEqual(launch.call_count, repeats)
            return [call.args[2] for call in launch.call_args_list]

    def selected(self, env, cwd=None, binary="sampo"):
        main = str(self.main / "plugin/bin" / binary)
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(os, "getcwd", return_value=str(cwd or self.lane)), \
                mock.patch.object(os, "execv") as handoff, mock.patch.object(sys, "stderr"):
            py.lane_reexec(main)
            py.lane_reexec(main)  # even an entry called again in this child gets no second handoff
            self.assertLessEqual(handoff.call_count, 1)
            return handoff.call_args.args[1][1] if handoff.called else main

    def test_nested_evidence_reselects_its_lane_once_on_each_run(self):
        for marker in ("FOREMAN_LANE_CHILD", "SAMPO_LANE_CHILD"):
            for repeats in (1, 2):
                with self.subTest(marker=marker, repeats=repeats):
                    parent = {marker: "1", "FOREMAN_PROJECT": "fixture", "FOREMAN_SKIP_TESTS": "old", "FOREMAN_SLOT": "2"}
                    for env in self.evidence(parent, repeats):
                        self.assertTrue(env[marker], "the worker permission marker remains set")
                        self.assertEqual(env["FOREMAN_PROJECT"], "fixture")
                        self.assertNotIn("FOREMAN_SKIP_TESTS", env)
                        for binary in ("sampo", "fm"):
                            self.assertEqual(self.selected(env, binary=binary), str(self.lane / "plugin/bin" / binary))

    def test_a_checkout_change_or_failed_trust_check_does_not_select_other_code(self):
        env, = self.evidence({"FOREMAN_LANE_CHILD": "1", "FOREMAN_SLOT": "2"})
        entry = self.lane / "plugin/bin/sampo"
        main = str(self.main / "plugin/bin/sampo")
        self.assertEqual(self.selected(env, self.lane / "plugin"), str(entry))
        self.assertEqual(self.selected(env, self.worktree("other")), main)
        self.assertEqual(self.selected({**env, "SAMPO_LANE_CHILD": "1"}), main)
        self.assertEqual(self.selected({**env, "FOREMAN_FENCE_EXEMPT": "1"}), main)
        entry.chmod(0o666)
        self.assertEqual(self.selected(env), main)
        entry.chmod(0o600)
        (self.main / ".git/worktrees/subject/gitdir").unlink()
        self.assertEqual(self.selected(env), main)

    def test_trunk_and_exempt_runs_keep_their_no_handoff_policy(self):
        parent = {"FOREMAN_LANE_CHILD": "1", "FOREMAN_SLOT": "2"}
        env, = self.evidence(parent, loaded=self.main / "plugin/lib/sampo/cli.py")
        main = str(self.main / "plugin/bin/sampo")
        self.assertEqual(self.selected(env), main)
        for name in ("SAMPO_FENCE_EXEMPT", "FOREMAN_FENCE_EXEMPT"):
            env, = self.evidence({**parent, name: "1"})
            self.assertEqual(self.selected(env), main)


if __name__ == "__main__":
    unittest.main()
