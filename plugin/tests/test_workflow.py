"""T-6821 step 5 (T-5929): a Workflow's agent() stage must name a sampo:* agentType or a haiku/sonnet model, or the PreToolUse
hook denies the call with the stages named (T-5680's check, pinned end to end here). An untyped stage is refused in every
permission mode; a typed or model-named one passes. The Agent/Task-tool warning (T-5497) is its own task and is not tested here."""
import contextlib
import io
import json
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo import hooks

UNTYPED = "const r = await agent('look at the code', { label: 'lens:intent', phase: 'Review' })\nreturn r\n"
TYPED = "const r = await agent('find the file', { label: 'lookup', agentType: 'sampo:scout' })\nreturn r\n"
HAIKU = "const r = await agent('find the file', { label: 'lookup', model: 'haiku' })\nreturn r\n"


def run_hook(script, mode="default"):
    """(rc, reply) of the Workflow stage check on one script; reply is None when it lets the call go."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = hooks._workflow_stages({"tool_input": {"script": script}, "permission_mode": mode})
    text = out.getvalue().strip()
    return rc, (json.loads(text)["hookSpecificOutput"] if text else None)


class AgentTypeRefusal(unittest.TestCase):
    def test_an_untyped_stage_is_denied_naming_its_label_and_the_fix(self):
        for mode in ("default", "acceptEdits", "bypassPermissions"):
            with self.subTest(mode=mode):
                rc, reply = run_hook(UNTYPED, mode)
                self.assertEqual(rc, 0)
                self.assertEqual(reply["permissionDecision"], "deny", reply)
                self.assertIn("lens:intent", reply["permissionDecisionReason"])
                self.assertIn("sampo:scout", reply["permissionDecisionReason"])
                self.assertIn("haiku", reply["permissionDecisionReason"])

    def test_a_typed_stage_passes_untouched(self):
        self.assertEqual(run_hook(TYPED), (0, None))

    def test_a_stage_typed_by_an_old_name_passes_too(self):  # T-5501: scripts written before the roles lost their fm-
        for old in ("sampo:fm-scout", "foreman:fm-scout"):
            with self.subTest(old=old):
                self.assertEqual(run_hook(TYPED.replace("sampo:scout", old)), (0, None))

    def test_a_haiku_stage_passes_without_a_type(self):
        self.assertEqual(run_hook(HAIKU), (0, None))

    def test_a_script_naming_no_agent_passes(self):
        self.assertEqual(run_hook("return 1\n"), (0, None))


if __name__ == "__main__":
    unittest.main()
