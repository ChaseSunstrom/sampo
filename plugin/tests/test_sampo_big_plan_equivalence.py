"""T-7290: sampo big plan --from FILE leaves the same big check and big adopt effects as the hand chain it replaces
(task set --section for each section, sampo big adopt per child, sampo big check), for three programmes of one plan
script (one version, three programmes). Their Design, Breakdown and Integration shapes are in fixtures/big_plan_shapes.json,
so the test never reads a home cache."""
import json
import os
import re

from big_plan_support import BigPlanCase

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "big_plan_shapes.json")


def normal(text):
    """Parent and child ids differ between the two parents; the structure must not."""
    return re.sub(r"T-\d+", "T-N", text)


class BigPlanEquivalence(BigPlanCase):
    with open(FIXTURE, encoding="utf-8") as f:
        PROGRAMMES = json.load(f)["programmes"]  # each: its parent tier, the children adopted, their tier, its sections

    def test_three_plan_shapes_leave_the_same_check_and_adopt_effects_as_the_hand_chain(self):
        for prog in self.PROGRAMMES:
            tier, n_kids, kid_tier = prog["tier"], prog["kids"], prog["kid_tier"]
            with self.subTest(programme=prog["name"], tier=tier, kids=n_kids):
                sections = prog["sections"]
                via_verb = self.parent(tier, title=f"{tier} by the verb")
                by_hand = self.parent(tier, title=f"{tier} by hand")
                # the same titles and scopes on both sides, so only the parent differs
                kids_a = [self.kid(f"Kid {i}", kid_tier, n=i) for i in range(1, n_kids + 1)]
                kids_b = [self.kid(f"Kid {i}", kid_tier, n=i) for i in range(1, n_kids + 1)]

                verb = self.fm("big", "plan", via_verb, "--from", self.plan_file(sections, kids_a, f"{tier}-a.json"),
                               check=False)

                for name, text in sections.items():
                    self.fm("task", "set", by_hand, "--section", name, "--text", text)
                for kid in kids_b:  # the adopt case: sampo big adopt PARENT CHILD, as plan17's spec gives it (adopt_spec)
                    self.fm("big", "adopt", by_hand, kid, check=False)

                code_a, check_a = self.check(via_verb)
                code_b, check_b = self.check(by_hand)
                self.assertEqual(verb.returncode, code_a)
                self.assertEqual((code_a, check_a["problems"], check_a["waves"]),
                                 (code_b, check_b["problems"], check_b["waves"]))
                self.assertEqual(normal(self.brief(via_verb).section("Breakdown")),
                                 normal(self.brief(by_hand).section("Breakdown")))
                self.assertEqual(normal(self.brief(via_verb).section("Children")),
                                 normal(self.brief(by_hand).section("Children")))
                for kid in kids_a:
                    self.assertEqual(self.brief(kid).meta.get("parent"), via_verb)
                for kid in kids_b:
                    self.assertEqual(self.brief(kid).meta.get("parent"), by_hand)
