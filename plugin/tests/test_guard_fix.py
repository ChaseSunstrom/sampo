"""T-5500: a guard block whose only cause is a $VAR the same command sets to a plain literal is fixed by the hook: the
command runs with the literal, the guard checks the rewritten command, and the block is logged with fixed=true so the
counts stay honest. A $VAR that nothing in the command sets stays a block."""
import json
import os

from helpers import ForemanTestCase


class GuardFix(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def pre(self, command):
        return self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": command}, "session_id": "sess-1"})

    def events(self):
        with open(os.path.join(self.home, "state", "events.jsonl")) as f:
            return [json.loads(line) for line in f if line.strip()]

    def test_rewrite_known_var_a_variable_the_command_sets_is_rewritten_and_allowed(self):
        p = self.pre("V=status; sampo $V")
        self.assertEqual(p.returncode, 0, p.stderr)
        out = json.loads(p.stdout.strip())["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "allow")
        self.assertEqual(out["updatedInput"]["command"], "V=status; sampo status")

    def test_rewrite_known_var_an_unresolvable_variable_is_still_blocked(self):
        p = self.pre("sampo $X status")
        self.assertEqual(p.returncode, 2)
        self.assertEqual(json.loads(p.stdout.strip())["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_rewrite_known_var_a_use_before_its_assignment_is_not_rewritten(self):
        self.assertEqual(self.pre("sampo $V; V=status").returncode, 2)

    def test_rewrite_known_var_only_a_plain_sampo_statement_is_ever_fixed(self):
        from sampo import hooks
        self.assertTrue(hooks._plain_shape("V=status; sampo status"))
        self.assertFalse(hooks._plain_shape("V=status; ls && sampo status"))
        self.assertFalse(hooks._plain_shape("V=status; cat x | sampo status"))
        self.assertFalse(hooks._plain_shape("V=status; sampo status > out"))
        self.assertFalse(hooks._plain_shape("V=status; echo $(sampo status)"))

    def test_fixed_block_logged_a_fixed_block_logs_a_guard_block_with_fixed_true(self):
        self.pre("V=status; sampo $V")
        rows = [e for e in self.events() if e.get("kind") == "guard_block"]
        self.assertTrue(rows, "a fixed block still logs its guard_block event")
        self.assertIs(rows[-1].get("fixed"), True)
