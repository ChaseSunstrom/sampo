"""Defensive checks for the existing committed hook fallback. All state is disposable."""
# map-links: plugin/hooks/hook plugin/lib/sampo/hooks.py
import contextlib
import io
import json
import os
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, hooks


class TaskReader(ForemanTestCase):
    def test_no_project_is_distinct_from_two_failed_task_readers(self):
        raw = json.dumps({"session_id": "sandbox", "tool_name": "Write", "cwd": self.repo,
                          "tool_input": {"file_path": self.repo + "/example.py", "content": "unused"}})
        with mock.patch.object(c, "find_project", return_value=None), mock.patch.object(hooks, "_committed") as fallback:
            self.assertEqual(hooks._pre_tool_use(raw), 0)
            fallback.assert_not_called()
        for reader in (None, mock.Mock()):
            if reader:
                reader.find_project.side_effect = RuntimeError("committed task reader unavailable")
            with self.subTest(reader=reader), mock.patch.object(c, "find_project", side_effect=RuntimeError("offline")), \
                    mock.patch.object(hooks, "_committed", side_effect=lambda name: reader if name == "sampo.core" else None) as fallback, \
                    contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(hooks._pre_tool_use(raw), 2)
                fallback.assert_any_call("sampo.core")


class CommittedModuleRun(ForemanTestCase):
    """T-12366: the committed copy of a library module runs once; one that fails to run leaves nothing registered."""

    def committed(self, source):
        import subprocess as sp
        from sampo import hooks
        real = sp.run

        def fake(args, *a, **kw):  # only the `git show` of the committed file is answered; the repo check runs for real
            if "show" in args:
                return sp.CompletedProcess(args, 0, stdout=source, stderr="")
            return real(args, *a, **kw)
        with mock.patch.object(sp, "run", side_effect=fake):
            return hooks._committed("fmguard")

    def test_a_committed_module_that_fails_to_run_gives_none_and_is_not_registered(self):
        import sys
        self.assertIsNone(self.committed("raise RuntimeError('half-applied edit')\n"))
        self.assertNotIn("fmguard_committed", sys.modules)

    def test_an_interruption_goes_on_and_leaves_no_half_loaded_module(self):
        """A deadline or a Ctrl-C is no failure of the module: the caller's own end of it must see it (hooks._OutOfTime)."""
        import sys
        from sampo import hooks
        for source, kind in (("raise KeyboardInterrupt()\n", KeyboardInterrupt),
                             ("from sampo import hooks\nraise hooks._OutOfTime()\n", hooks._OutOfTime),
                             ("from sampo import hooks\nraise hooks._GuardOutOfTime()\n", hooks._GuardOutOfTime)):
            with self.subTest(kind=kind.__name__):
                self.addCleanup(sys.modules.pop, "fmguard_committed", None)
                with self.assertRaises(kind):
                    self.committed(source)
                self.assertNotIn("fmguard_committed", sys.modules)

    def test_a_committed_module_that_runs_is_returned_and_registered(self):
        import sys
        self.addCleanup(sys.modules.pop, "fmguard_committed", None)
        mod = self.committed("VALUE = 1\n")
        self.assertIsNotNone(mod)
        self.assertEqual(mod.VALUE, 1)
        self.assertIs(sys.modules.get("fmguard_committed"), mod)


class CommittedLibrary(ForemanTestCase):
    def setUp(self):
        super().setUp()
        import shutil
        from pathlib import Path
        self.plugin = Path(self.repo, "plugin")
        self.library = self.plugin / "lib" / "sampo"
        self.library.mkdir(parents=True)
        (self.plugin / "hooks").mkdir()
        self.entry = shutil.copy(Path(c.PLUGIN_ROOT, "hooks", "hook"), self.plugin / "hooks")
        (self.library / "__init__.py").write_text("")

    def invoke(self, event):
        import subprocess
        import sys
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        return subprocess.run([sys.executable, self.entry, event], input="{}", text=True, cwd=self.repo, env=env,
                              capture_output=True, timeout=20)

    def test_lazy_imports_use_the_same_commit_after_head_moves(self):
        # In this miniature repository a landing changes HEAD when the committed core loads. The initially
        # selected hook and its lazy import must both come from that same revision.
        (self.library / "core.py").write_text("""import subprocess
subprocess.run(["git", "update-ref", "HEAD", "HEAD^"], check=True)
""")
        (self.library.parent / "fmguard.py").write_text("version = 'first'")
        (self.library / "hooks.py").write_text("""def log_error(*args): pass
def run(event, raw):
    import fmguard
    from sampo import late
    print(fmguard.version, late.version)
    return 2
""")
        (self.library / "late.py").write_text("version = 'same'")
        for args in (("add", "plugin"), ("commit", "-qm", "fixture")):
            self.assertEqual(c._git(self.repo, *args, proc=True).returncode, 0)
        before = c._git(self.repo, "rev-parse", "HEAD")
        (self.library / "hooks.py").write_text("raise ImportError('fixture')")
        result = self.invoke("PreToolUse")
        self.assertNotEqual(c._git(self.repo, "rev-parse", "HEAD", fresh=True), before)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout.strip(), "first same", result.stderr)

    def test_task_completion_refused_if_neither_library_loads(self):
        (self.library / "hooks.py").write_text("raise ImportError('fixture')")
        result = self.invoke("TaskCompleted")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("evidence", result.stderr)
        self.assertEqual(self.invoke("SessionStart").returncode, 0)
        self.assertEqual(self.invoke("PreSkillShellCommand").returncode, 2)


class CompletionGate(ForemanTestCase):
    def test_task_completion_requires_a_working_checker_and_never_retries_a_fault(self):
        for failure in (RuntimeError("fixture"), c.StateTimeout("unavailable"), None):
            handler = mock.Mock(side_effect=failure) if failure else None
            with self.subTest(failure=failure), mock.patch.dict(hooks.HANDLERS, TaskCompleted=handler), \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(hooks.run("TaskCompleted", "{}"), 2)
                self.assertIn("evidence", err.getvalue())
                if handler:
                    handler.assert_called_once()
