"""T-14454 (K11): a plan refusal says whose move each open gap is: the lead fills the fields, the user's yes cannot pass
until they give it."""
from helpers import ForemanTestCase

from sampo import core as c


class GapOwner(ForemanTestCase):
    def test_no_gaps_has_no_owner_line(self):
        self.assertEqual(c.whose_move([]), "")

    def test_fields_are_the_leads_move(self):
        line = c.whose_move(["Interpretation: 2+ readings", "step", "a criterion for \"x\" (sampo task ac ...)"])
        self.assertEqual(line, "The lead can address 3 plan gaps.")

    def test_a_yes_is_the_users_and_cannot_pass_yet(self):
        line = c.whose_move(["step", "approval (L tier needs it)"])
        self.assertIn("The lead can address 1 plan gap.", line)
        self.assertIn("1 decision needs user approval", line)

    def test_only_a_yes_is_the_users(self):
        self.assertEqual(c.whose_move(["the user's yes (sampo ask T-1 confirm: x)"]),
                         "1 decision needs user approval before work starts.")
