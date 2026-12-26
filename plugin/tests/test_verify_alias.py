"""T-2866: a criterion's verify command may use Sampo's own verb names: core.unrunnable parses it the way the CLI does,
through cli._alias (sampo moons check was refused as 'unknown moons' though it runs)."""
# map-links: plugin/lib/sampo/core.py plugin/lib/sampo/cli.py
from pathlib import Path
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli, core as c


class VerifyAlias(ForemanTestCase):
    def test_a_sampo_alias_verb_is_a_runnable_verify_and_an_unknown_one_is_not(self):
        for cmd in ("sampo moons check", "sampo rune status", "fm louhi --help", "sampo genesis moonshot check"):
            self.assertIsNone(c.unrunnable(cmd, self.repo), cmd)
        self.assertIn("doesn't take", c.unrunnable("sampo moonz check", self.repo) or "")


class LaneDirectory(ForemanTestCase):
    """T-13772 and T-13773 both stored a literal directory from an example."""

    def test_the_batch_verify_cannot_be_saved_with_a_missing_lane_directory(self):
        p = SimpleNamespace(root=self.repo)
        for prefix in ("cd LANE &&", "cd -- 'LANE' &&", 'cd "./LANE/";'):
            cmd = prefix + " python3 plugin/tests/run.py test_docs.PluginFiles"
            with self.subTest(cmd=cmd), self.assertRaisesRegex(cli.UsageError, "cd LANE.*checkout"):
                cli._refuse_unrunnable(p, [cmd])

    def test_a_legacy_brief_needs_a_real_directory_before_launch_and_on_return(self):
        b = c.Brief.new("T-13773", "Compare the baseline", "FIX", "S")
        cmd = "cd LANE && test -f report"
        b.add_ac("verify the baseline", cmd)
        b.add_step("compare")
        self.assertTrue(any("criterion 1" in gap and "cd LANE" in gap for gap in c.plan_gaps(b, root=self.repo)))
        self.assertTrue(any("cd LANE" in gap for gap in c.lint_verify(cmd, self.repo)))
        self.assertTrue(c.verify_gaps(b, self.repo))
        self.assertEqual(b.verify_cmds(), [(1, cmd)])
        Path(self.repo, "LANE").mkdir()
        self.assertIsNone(c.unrunnable(cmd, self.repo))
        self.assertEqual(c.lint_verify(cmd, self.repo), [])
        self.assertEqual(c.verify_gaps(b, self.repo), [])
        self.assertEqual(c.plan_gaps(b, root=self.repo), [])

    def test_do_not_guess_dynamic_or_nested_directories_or_read_arguments_as_commands(self):
        for cmd in ('cd "$LANE" && test -f report', 'grep "cd LANE &&" README.md',
                    "cd lane && test -f report", "mkdir LANE && cd LANE && test -f report", "cd LANE || exit 0"):
            self.assertIsNone(c.unrunnable(cmd, self.repo), cmd)
            self.assertFalse(any("cd LANE" in gap for gap in c.lint_verify(cmd, self.repo)), cmd)


class WrappedPython(ForemanTestCase):
    """T-13988: a `python -m MODULE` behind a wrapper (timeout, nice, env, nohup, stdbuf, time) is still probed: the
    module that can't import is named before the verify runs, not after its wait."""
    def test_a_wrapped_python_module_that_cannot_import_is_named(self):
        for wrap in ("timeout 60 ", "timeout -k 5 60 ", "nice -n 5 ", "nice -7 ", "env FOO=1 ", "nohup ", "stdbuf -oL ",
                     "stdbuf -o L ", "stdbuf --output L ", "time "):
            why = c.unrunnable(wrap + "python3 -m nonexistent_mod_xyz", self.repo)
            self.assertIn("can't import nonexistent_mod_xyz", why or "", wrap)

    def test_a_wrapped_python_module_that_imports_is_left_alone(self):
        self.assertIsNone(c.unrunnable("timeout 60 python3 -m json.tool --help", self.repo))

    def test_nested_wrappers_are_refused_at_plan_time(self):
        with self.assertRaisesRegex(cli.UsageError, "can't import nonexistent_mod_xyz"):
            cli._refuse_unrunnable(SimpleNamespace(root=self.repo),
                                   ["timeout 60 env FLAG=1 nice -n 3 python3 -u -m nonexistent_mod_xyz"])

    def test_no_repo_walk_or_wrapper_execution_for_a_wrapped_module(self):
        with mock.patch.object(c.os, "walk") as walk, mock.patch.object(c.subprocess, "run") as run:
            run.return_value.returncode = 0
            self.assertIsNone(c.unrunnable("timeout 60 python3 -m unittest test_example", self.repo, []))
            run.assert_called_once()
            self.assertEqual(run.call_args.args[0][:3], ["python3", "-I", "-c"])
            walk.assert_not_called()

    def test_direct_arguments_are_not_interpreter_options(self):
        # These commands pass -m to a script. The CLI used to reject them before the script could run.
        with mock.patch.object(c.subprocess, "run") as probe:
            for cmd in ("python3 check.py -m missing_marker", "python3 -c 'pass' -m missing_marker",
                        "python3 -- check.py -m missing_marker", "python3 - -m missing_marker",
                        "python3 -W -m missing_marker", "python3 -X -m missing_marker"):
                with self.subTest(cmd=cmd):
                    self.assertIsNone(c.unrunnable(cmd, self.repo))
            probe.assert_not_called()

    def test_direct_path_overrides_do_not_probe_the_wrong_python(self):
        with mock.patch.object(c.subprocess, "run") as probe:
            for prefix in ("PYTHONPATH=src", "PATH=other/bin", "A=a HOME=other", "PYTHONHOME=other"):
                self.assertIsNone(c.unrunnable(prefix + " python3 -m missing_marker", self.repo), prefix)
            probe.assert_not_called()

    def test_direct_module_preflight_still_rejects_missing_imports(self):
        for cmd in ("python3 -uB -m nonexistent_mod_xyz", "CI=1 python3 -W ignore -m nonexistent_mod_xyz",
                    "python3 -X dev -m nonexistent_mod_xyz", "python3 -I -m nonexistent_mod_xyz"):
            self.assertIn("can't import nonexistent_mod_xyz", c.unrunnable(cmd, self.repo) or "", cmd)

    def test_absolute_current_python_gets_the_same_module_check_in_a_wrapper(self):
        import shlex
        import sys
        for prefix in ("", "timeout 60 ", "env CI=1 nice -n 2 "):
            cmd = prefix + shlex.quote(sys.executable) + " -m nonexistent_mod_xyz"
            self.assertIn("can't import nonexistent_mod_xyz", c.unrunnable(cmd, self.repo) or "", cmd)

    def test_a_task_cannot_supply_its_own_interpreter_during_preflight(self):
        import shlex
        import sys
        fake = Path(self.repo, "python3")
        fake.symlink_to(sys.executable)
        with mock.patch.object(c.subprocess, "run") as probe:
            for command in (shlex.quote(str(fake)), "./python3", "timeout 2 " + shlex.quote(str(fake)),
                            "PYTHONPATH=x " + shlex.quote(sys.executable)):
                self.assertIsNone(c.unrunnable(command + " -m nonexistent_mod_xyz", self.repo))
            probe.assert_not_called()

    def test_another_environment_or_an_argument_is_not_probed(self):
        with mock.patch.object(c.subprocess, "run") as run:
            for prefix in ("echo", "env -C elsewhere", "env -i", "timeout 60 env PYTHONPATH=elsewhere",
                           "PATH=elsewhere nice", "timeout 60 uv run", "nice sudo", "nice python3 script.py"):
                self.assertIsNone(c.unrunnable(prefix + " python3 -m nonexistent_mod_xyz", self.repo), prefix)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
