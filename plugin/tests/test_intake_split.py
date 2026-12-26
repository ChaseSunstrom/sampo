"""Ordered, explicit small-task intake for Smith. Capture never starts work."""
from helpers import SampoTestCase
from sampo import core


class OrderedIntake(SampoTestCase):
    block = """MUST: keep existing formats
FEATURE: Add title @title.py
DONE-WHEN: Prints a title :: python3 test_title.py
SKIP: Changing the footer
FIX: Align footer @footer.py
DONE-WHEN: Footer lines align :: python3 test_footer.py"""

    def test_separate_checks_scope_constraints_and_order(self):
        result = self.fm_json("intake", "--smith-sequence", self.block)
        p = core.find_project(self.repo)
        first, second = [core.find_brief(p, row["id"]) for row in result["order"]]
        self.assertEqual([first.tier, second.tier], ["M", "S"])
        self.assertEqual(second.meta["depends_on"], [first.id])
        self.assertFalse(first.meta.get("depends_on"))
        for b, name in ((first, "title"), (second, "footer")):
            self.assertEqual(b.status, "captured")
            self.assertIn("MUST: keep existing formats", b.section("Raw request"))
            self.assertEqual(b.meta["scope"], [name + ".py"])
            self.assertEqual([core.verify_of(a.text) for a in b.acceptance()], [f"python3 test_{name}.py"])
        self.assertIn("Changing the footer", first.section("Non-goals"))
        self.assertNotIn("Changing the footer", second.section("Raw request"))
        self.assertFalse(result.get("batches"))

    def test_invalid_later_item_never_leaves_a_partial_split(self):
        self.fm("init")
        for bad in ("FIX: Repair schema\nDONE-WHEN: ready :: python3 test.py",
                    "FIX: No check", "FIX: No command\nDONE-WHEN: correct",
                    "Unstructured prose", "FIX: Fix it\nDONE-WHEN: works :: true"):
            with self.subTest(bad=bad):
                r = self.fm("intake", "--smith-sequence", self.block + "\n" + bad, check=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertFalse(core.load_briefs(core.find_project(self.repo)))
