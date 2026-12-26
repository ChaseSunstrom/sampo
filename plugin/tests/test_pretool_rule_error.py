"""T-10168: a PreToolUse guard rule that raises fails closed. The rules ran in one chained expression under one except
that set the decision to None, so one raising rule let the call through unchecked. Now each rule runs in its own try:
an exception denies the call (exit 2) with a reason naming the rule, unless the tool is a pure read (Read, Grep, Glob),
so a broken rule never locks the session out of the code and the log needed to repair it."""
import contextlib
import io
import json
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase, read_text

RULES = ("_ask_prompt", "_taint_check", "_gate_pipe_deny", "_builder_check_deny", "_wait_loop", "_rm_var",
         "_self_match", "_deadline_wait", "_stdin_hang", "_state_env_ask")


class RuleError(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def run_hook(self, tool="Bash", tool_input=None, **patches):
        """_pre_tool_use run here with the named rules patched: (exit code, hook output dict or None, stderr)."""
        from sampo import hooks
        out, err = io.StringIO(), io.StringIO()
        with contextlib.ExitStack() as stack:
            for name, how in patches.items():
                stack.enter_context(mock.patch.object(hooks, name, **how))
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.enter_context(contextlib.redirect_stderr(err))
            code = hooks._pre_tool_use(json.dumps({"tool_name": tool, "session_id": "sess-1",
                                                   "tool_input": tool_input or {"command": "ls"}}))
        text = out.getvalue().strip()
        return code, (json.loads(text.splitlines()[0])["hookSpecificOutput"] if text.startswith("{") else None), err.getvalue()

    def log(self):
        from sampo import core
        path = os.path.join(core.state_dir(), "logs", "hooks.log")
        return read_text(path) if os.path.exists(path) else ""

    def test_raising_rule_denies_and_names_the_rule(self):
        for name in RULES:
            with self.subTest(rule=name):
                code, out, _ = self.run_hook(**{name: {"side_effect": RuntimeError("boom")}})
                self.assertEqual(code, 2, name)
                self.assertEqual(out["permissionDecision"], "deny", name)
                self.assertIn(name.lstrip("_"), out["permissionDecisionReason"], name)
                self.assertIn("RuntimeError", out["permissionDecisionReason"], name)
                self.assertIn("hooks.log", out["permissionDecisionReason"], name)

    def test_raising_rule_is_logged_to_hooks_log(self):
        self.run_hook(_gate_pipe_deny={"side_effect": RuntimeError("boom-gate-pipe")})
        self.assertIn("boom-gate-pipe", self.log())
        self.assertIn("PreToolUse", self.log())

    def test_raising_rule_denies_the_file_tools_too(self):
        for tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
            with self.subTest(tool=tool):
                code, out, _ = self.run_hook(tool, {"file_path": os.path.join(self.tmp, "x.txt"), "content": "x"},
                                             _rm_var={"side_effect": RuntimeError("boom")})
                self.assertEqual((code, out["permissionDecision"]), (2, "deny"), tool)

    def test_a_call_where_no_rule_raises_behaves_as_before(self):
        code, out, _ = self.run_hook()
        self.assertEqual(code, 0)
        self.assertIsNone(out, "a plain ls is allowed with no output")

    def test_order_a_later_raising_rule_denies_when_the_earlier_ones_return_none(self):
        code, out, _ = self.run_hook(_ask_prompt={"return_value": None}, _taint_check={"return_value": None},
                                     _gate_pipe_deny={"return_value": None}, _builder_check_deny={"return_value": None},
                                     _wait_loop={"return_value": None}, _rm_var={"return_value": None},
                                     _self_match={"return_value": None}, _stdin_hang={"side_effect": ValueError("late")})
        self.assertEqual((code, out["permissionDecision"]), (2, "deny"))
        self.assertIn("stdin_hang", out["permissionDecisionReason"])

    def test_order_an_earlier_decision_wins_and_the_later_rule_is_not_needed(self):
        late = mock.Mock(side_effect=RuntimeError("never run"))
        code, out, _ = self.run_hook(_ask_prompt={"return_value": ("ask", "earlier ask")}, _gate_pipe_deny={"new": late})
        self.assertEqual(code, 0)
        self.assertEqual((out["permissionDecision"], out["permissionDecisionReason"]), ("ask", "earlier ask"))
        self.assertFalse(late.called, "first match wins: the later rule did not run")

    def test_order_an_earlier_raising_rule_denies_before_a_later_ask(self):
        code, out, _ = self.run_hook(_taint_check={"side_effect": RuntimeError("boom")},
                                     _rm_var={"return_value": ("ask", "later ask")})
        self.assertEqual((code, out["permissionDecision"]), (2, "deny"))

    def test_read_tools_pass_a_raising_rule(self):
        for tool, ti in (("Read", {"file_path": os.path.join(self.tmp, "a")}), ("Grep", {"pattern": "x"}),
                         ("Glob", {"pattern": "*.py"})):
            for name in RULES:
                with self.subTest(tool=tool, rule=name):
                    code, out, _ = self.run_hook(tool, ti, **{name: {"side_effect": RuntimeError("boom")}})
                    self.assertEqual(code, 0)
                    self.assertTrue(out is None or out["permissionDecision"] != "deny", (tool, name, out))

    def test_a_raising_ward_tighten_keeps_the_rules_deny(self):  # it can only tighten: its failure never turns a deny into an allow
        code, out, _ = self.run_hook(_gate_pipe_deny={"return_value": ("deny", "piped")},
                                     _ward_tighten={"side_effect": RuntimeError("boom")})
        self.assertEqual((code, out["permissionDecision"]), (2, "deny"))
        code, out, _ = self.run_hook(_ward_tighten={"side_effect": RuntimeError("boom")})
        self.assertEqual((code, out), (0, None), "no rule decided: a failed tighten allows, as documented")


if __name__ == "__main__":
    unittest.main()
