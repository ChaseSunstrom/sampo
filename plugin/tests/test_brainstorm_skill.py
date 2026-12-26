"""T-2659: the brainstorm skill's grounding step holds a grounding pass to what found built work it missed: three of four
slate items brainstorm-20261102's pass marked new or partial were already built (fm task prove --hunks, survival by
close grade, decision --sunset)."""
import os
import unittest

from helpers import ForemanTestCase

# T-5601: the full steps live in references/procedure.md; SKILL.md is the stub a compaction re-attaches
SKILL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "brainstorm", "references",
                     "procedure.md")


class Grounding(unittest.TestCase):
    def test_step_4_names_master_three_phrasings_help_strings_and_a_spot_check(self):
        with open(SKILL, encoding="utf-8") as f:
            step = f.read().split("4. **Merge, cluster, ground", 1)[1].split("\n5. ", 1)[0]
        for want in ("MASTER.md", "three phrasings", "help strings", "spot-check"):
            self.assertIn(want, step)

    def test_step_3_names_the_grid_lens_for_exhaustive_requests(self):  # T-2672
        with open(SKILL, encoding="utf-8") as f:
            step = f.read().split("3. **Fan out", 1)[1].split("\n4. ", 1)[0]
        self.assertIn("--lens grid", step)



class SkillAnswer(unittest.TestCase):
    """T-3859: skills come up in every brainstorm: a repeated multi-step procedure's answer can be a skill."""

    def test_the_procedure_names_a_skill_as_an_answer_and_the_verb_that_drafts_one(self):
        with open(SKILL, encoding="utf-8") as f:
            text = f.read()
        steps = text.split("4. **Merge, cluster, ground", 1)[1].split("\n6. ", 1)[0]  # grounding and scoring
        self.assertIn("package it as a skill", steps)
        self.assertIn("sampo repeats --sequences --forge", steps)
        self.assertIn("playbooks eval", steps)  # admitted only after the ablation eval shows lift


class Canary(unittest.TestCase):
    """T-2674: an empty search proves absence only if the same search finds something known to be there."""

    def test_step_4_runs_a_canary_before_any_not_found(self):
        with open(SKILL, encoding="utf-8") as f:
            step = f.read().split("4. **Merge, cluster, ground", 1)[1].split("\n5. ", 1)[0]
        self.assertIn("canary", step)
        self.assertIn("same tool and scope", step)
        self.assertIn("canary:", step)  # the verdict records it, so a catalogue can count the "new" verdicts that carry one
        self.assertIn("near the idea", step)  # T-2686: Mission 7's catalogue met the rule with 'def main' 156 times

    def test_one_canary_term_across_most_verdicts_is_flagged(self):  # T-2686
        from sampo import ideas
        same = "".join(f"- [new] idea {i}: grep 'x{i}': none; canary: def main found\n" for i in range(9))
        varied = "".join(f"- [new] idea {i}: none; canary: fm{i}.thing found (fm{i}.py:3)\n" for i in range(12))
        self.assertEqual(ideas.canary_spread(same + "- [new] y: canary: fmcost.burden found\n"), ("def main", 9, 10))
        self.assertIsNone(ideas.canary_spread(varied))
        self.assertIsNone(ideas.canary_spread(same))  # under 10 canaries: too few to judge


class IntakeDedupe(unittest.TestCase):
    """T-7271: the intake files a finding as a task; before it does, it checks the captured and open tasks for the same
    key, so a finding that matches one attaches to it (T-6008/T-7264 were filed twice)."""

    def test_intake_checks_captured_tasks_for_the_same_key_before_filing(self):  # Dedupe
        with open(SKILL, encoding="utf-8") as f:
            step = f.read().split("6. **Record.", 1)[1].split("\n7. ", 1)[0]
        self.assertIn("same key", step)
        self.assertIn("captured", step)
        self.assertIn("sampo find", step)


class BranchFigures(unittest.TestCase):
    """T-8167: the procedure names no hardcoded land branch; the configured main branch is what it means. Point-in-time
    figures are not pinned here: they change on every refresh (Figures)."""

    def test_figures_the_procedure_hardcodes_no_branch_target(self):  # Figures
        with open(SKILL, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("foreman/build", text, "the land branch is the configured main branch, not a fixed name")


class CanaryWarning(ForemanTestCase):
    def test_research_add_warns_on_a_generic_canary(self):  # T-2686
        self.fm("init")
        path = os.path.join(self.tmp, "cat.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(f"- [new] idea {i}: none; canary: def main found\n" for i in range(12)))
        out = self.fm("research", "add", "brainstorm-x", "--file", path).stdout
        self.assertIn("12 of 12 canaries are 'def main'", out)



if __name__ == "__main__":
    unittest.main()
