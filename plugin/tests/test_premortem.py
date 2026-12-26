"""T-14455 (recurrence batch 5, K55): every builder brief opens its work with a pre-mortem: one sentence naming how the change
could pass its criteria and still be wrong, checked in the self-review. The rule lives in the builder's rules, which every
brief copies (lanes.brief_contract), so no brief is missing it. The pre-mortem's bytes are measured and bounded here.
The load forecast K55 also names is not built: the load gate already refuses a launch past the memory and load bounds."""
import os
import unittest

from helpers import PLUGIN, read_text
from sampo import lanes

MARK = "Pre-mortem (T-14455)"
NO_MAIN = "/nonexistent-main-for-t-14455"  # no plugin/tests/run.py there: the repo-only rules stay out of the brief


class PreMortem(unittest.TestCase):
    def test_the_builder_rules_carry_one_pre_mortem_line(self):
        rules = read_text(os.path.join(PLUGIN, "agents", "builder.md")).split("break none of it:\n", 1)[1]
        lines = [ln for ln in rules.splitlines() if MARK in ln]
        self.assertEqual(len(lines), 1, "one pre-mortem rule, not a copy per section")
        self.assertLessEqual(len(lines[0].encode("utf-8")), 330, "the pre-mortem line is measured: kept to one sentence")

    def test_every_builder_loads_the_pre_mortem_from_its_definition(self):
        # the brief does not copy the rules: it says they are the agent definition's, which every builder loads as its
        # system prompt (lanes.brief_contract), so the one line reaches every builder without a copy per brief
        self.assertIn(MARK, lanes.agent_text())
        text = lanes.brief_contract("T-9001", "a" * 9, NO_MAIN)
        self.assertIn("The rules are the agent definition's", text)
        self.assertNotIn(MARK, text, "no copy per brief: the definition is the one source")


if __name__ == "__main__":
    unittest.main()
