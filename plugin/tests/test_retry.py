"""T-7374 (and the retried_command batch, T-8310): a retry row names the refusal the failed call printed."""
import unittest

from test_hooks import HookCase


class RetryGap(HookCase):
    def test_retry_belongs_to_one_caller_task_and_action(self):  # T-12893
        from unittest import mock
        from sampo import hooks
        failed = dict(tool="Bash", session_id="s", project="p", ok=False,
                      target="sampo task finish T-0001", error="Exit code 1")
        rec = dict(project="p", target="fm task finish T-0001 --commit fixed")
        for change in (dict(agent_id="another"), dict(project="other"),
                       dict(target="sampo task finish T-0002"), dict(target="sampo task show T-0001"),
                       dict(target="echo sampo task finish T-0001"), dict(target="sampo task finish --help"),
                       dict(error="PreToolUse:Bash hook error: Sampo: blocked")):
            with self.subTest(change=change), mock.patch.object(hooks.c, "tail_jsonl", return_value=[dict(failed, **change)]), \
                    mock.patch.object(hooks.c, "log_turn_waste") as log:
                hooks._retry_waste(None, {"session_id": "s"}, rec)
                log.assert_not_called()
        with mock.patch.object(hooks.c, "tail_jsonl", return_value=[failed, dict(failed, agent_id="other", ok=True)]), \
                mock.patch.object(hooks.c, "log_turn_waste") as log:
            hooks._retry_waste(None, {"session_id": "s"}, rec)
            log.assert_called_once_with(None, "retried_command", what="task", gap="Exit code 1", session="s", wait=False,
                                        task="T-0001")  # T-7440: the task the retried call names

    def test_an_edit_between_the_two_calls_is_a_fix_not_a_retry(self):  # T-6344
        from unittest import mock
        from sampo import hooks
        failed = dict(tool="Bash", session_id="s", project="p", ok=False,
                      target="sampo task finish T-0001", error="Exit code 1")
        rec = dict(project="p", target="sampo task finish T-0001")
        edit = dict(tool="Edit", session_id="s", project="p", ok=True, target="/x/y.py")
        with mock.patch.object(hooks.c, "tail_jsonl", return_value=[failed, edit]), \
                mock.patch.object(hooks.c, "log_turn_waste") as log:
            hooks._retry_waste(None, {"session_id": "s"}, rec)
            log.assert_not_called()

    def test_a_pretool_refusal_never_ran(self):  # T-12993
        from sampo import core as c
        self.fm("init")
        bash = {"tool_name": "Bash", "tool_input": {"command": "sampo ask --help | head"}}
        deny = self.out_of(self.hook("PreToolUse", bash))
        self.assertEqual(deny["permissionDecision"], "deny")
        err = "PreToolUse:Bash hook error: " + deny["permissionDecisionReason"]
        self.hook("PostToolUseFailure", dict(bash, error=err))
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "sampo ask --help"}})
        self.assertFalse([r for r in self.events() if r.get("kind") == "tool_fail"])
        self.assertTrue([r for r in self.events() if r.get("kind") == "guard_block"])
        rows = c.ledger_events(self.project(), ["turn_waste"])
        self.assertEqual([r["data"]["cause"] for r in rows], ["guard_refusal"])

    def test_retry_two_verbs_gap_names_the_refusal_line_not_failed_once(self):
        # T-7374: a sampo call that exits 0 but prints its refusal failed in the ledger's eyes only as
        # "failed once", because the failure row kept no error line; the retry row now carries the refusal's own line
        self.fm("init")
        from sampo import core as c
        p = c.find_project(self.repo)
        bash = {"tool_name": "Bash", "tool_input": {"command": "sampo task finish T-1"}}
        refusal = "sampo: refused: T-1 not finished; failing (recorded): - ac 1: python3 plugin/tests"
        self.hook("PostToolUse", dict(bash, tool_response={"stdout": refusal, "stderr": ""}))
        self.hook("PostToolUse", bash)
        rows = [r["data"] for r in c.ledger_events(p, ("turn_waste",)) if r["data"]["cause"] == "retried_command"]
        self.assertEqual([(r["what"], r["gap"]) for r in rows], [("task", refusal[:120])], rows)


class WatchMarkNoFollow(unittest.TestCase):
    def test_t6344_the_watch_mark_never_writes_through_a_symlink(self):  # T-6344
        import os
        import tempfile
        from unittest import mock
        from sampo import hooks
        with tempfile.TemporaryDirectory() as d:
            victim = os.path.join(d, "victim.txt")
            with open(victim, "w") as f:
                f.write("keep")
            watch = os.path.join(d, "hook-watch")
            os.makedirs(watch)
            os.symlink(victim, os.path.join(watch, f"{os.getpid()}.json"))
            with mock.patch.object(hooks, "_watch_dir", return_value=watch):
                with self.assertRaises(OSError):
                    hooks._mark_watch('{"session_id": "s"}')
            with open(victim) as f:
                self.assertEqual(f.read(), "keep", "the link's target is untouched")
