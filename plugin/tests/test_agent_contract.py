"""T-14455 (recurrence batch 5, K34): the builder's contract carries the four rules the lead kept relaying by hand on
2026-12-14: an adversary pass over each guard, ledger, trust, exec or state-writing commit before the report (findings
that come late go to the lane, not to the lead); decide a safe default and carry on; one blocking wait with a deadline,
messages with results only; the five-lens audit before accept. The report names a brief defect. The SubagentStart
context carries one short pointer to the rules, measured in bytes."""
import os
import re
import unittest
from unittest import mock

from helpers import PLUGIN, read_text
from sampo import core as c
from sampo import hooks as h

AGENT = os.path.join(PLUGIN, "agents", "builder.md")


def _rules():
    """The builder's rules: the text after the contract mark, which the brief copies whole."""
    text = read_text(AGENT)
    return text.split("break none of it:\n", 1)[1]


class AgentContract(unittest.TestCase):
    def test_guard_commits_get_an_adversary_pass_before_the_report(self):  # gap 1
        rules = _rules()
        self.assertRegex(rules, r"guard, ledger, trust, exec or state-writing")
        self.assertRegex(rules, r"adversary pass[^\n]*before you return", "the pass happens in the lane, before the report")
        self.assertIn("HIGH and MEDIUM", rules, "each HIGH and MEDIUM finding is fixed before the report")
        self.assertIn("sampo:reviewer", rules, "the rule says who runs the independent pass")
        self.assertIn("goes to your lane's task log", rules, "a late finding reaches the owning lane, not the lead")

    def test_a_safe_default_is_decided_not_asked(self):  # gap 2
        rules = _rules()
        self.assertIn("Decide, do not ask", rules)
        self.assertIn("fail-closed", rules, "the default keeps guards fail-closed")
        self.assertIn("sampo decide", rules, "the choice is recorded")
        self.assertIn("user", rules, "only a user-only grant stops the run")

    def test_one_blocking_wait_with_a_deadline_and_results_only_messages(self):  # gap 3
        rules = _rules()
        self.assertIn("One blocking wait", rules)
        self.assertIn("timeout 590 tail --pid=PID", rules, "the wait is one foreground call with a deadline")
        self.assertIn("results only", rules, "a message back carries results, never a status")
        self.assertIn("still waiting", rules)

    def test_a_wait_names_a_real_pid_or_file_and_the_turn_never_ends_while_a_run_is_live(self):  # coordinator, 2026-12-14
        rules = _rules()
        self.assertIn("names a real PID or file", rules, "a wait is on a PID or a file that exists, never a guess")
        self.assertIn("never end your turn while one of your runs is live", rules)

    def test_the_five_lens_audit_runs_before_accept(self):  # gap 5
        rules = _rules()
        self.assertIn("sampo audit prep", rules)
        self.assertIn("five lenses", rules)
        self.assertRegex(rules, r"five lenses[^\n]*before accept|before accept[^\n]*five lenses")

    def test_the_report_names_a_brief_defect(self):  # K34
        self.assertIn("brief defect", c.REPORT_SHAPE.lower(), "a brief that cannot pass is reported, not worked around")
        self.assertIn("Self-review", c.REPORT_SHAPE, "the shape every builder gets asks for the self-review line (review)")
        self.assertIn("at most 3000 characters", c.REPORT_SHAPE, "the report cap is unchanged")
        self.assertLessEqual(len(c.REPORT_SHAPE), 720, "the shape stays short: it is in every builder brief")

    def test_the_contract_rules_cost_a_bounded_number_of_bytes(self):  # measured, not guessed
        size = len(_rules().encode("utf-8"))
        # 2026-12-22: 22282, after the FIX return's class, edge and sibling lines (T-8667), the Claims block (T-8683), the
        # near-copy rule (T-8685), three card pointers (T-10432, T-10433, T-9106) and the FIX close fields (T-10710)
        self.assertLessEqual(size, 22500, f"the rules a builder brief copies grew to {size} bytes")


class SubagentStartPointer(unittest.TestCase):
    def test_the_subagent_start_context_carries_one_short_rule_pointer(self):  # K34: measured in bytes
        p = mock.Mock()
        p.lane = None
        p.root = PLUGIN
        with mock.patch.object(h.c, "find_project", return_value=p), mock.patch.object(h.c, "log_event"), \
                mock.patch.object(h, "_agent_line", return_value="Sampo, after compaction: no task is focused."):
            out = h._subagent_start({"session_id": "s"})
        ctx = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn(h.SUBAGENT_RULE, ctx)
        self.assertLessEqual(len(h.SUBAGENT_RULE.encode("utf-8")), 160, "measured: one pointer, not the rules")
        self.assertRegex(h.SUBAGENT_RULE, r"decide")
        self.assertRegex(h.SUBAGENT_RULE, r"one blocking wait")
        self.assertNotRegex(h.SUBAGENT_RULE, re.compile(r"[\x00-\x08\x0b-\x1f]"))


if __name__ == "__main__":
    unittest.main()
