"""T-4310. Priority work can only be put behind a parent with an explicit exception."""
import json
from pathlib import Path

from test_big_adopt import Base, C1, DESIGN, INTEGRATION


class ExpressParent(Base):
    def test_unplanned_express_item_is_not_silently_closed_even_among_ordinary_items(self):
        parent = self.parent()
        regular = self.task("ordinary", ac=False, status="captured")
        for props in (dict(type="PERFORMANCE"), dict(type="SECURITY"), dict(priority="urgent")):
            item = self.task("expedited", ac=False, status="captured", **props)
            self.assertIn("--anyway", self.refused("fold", parent, regular, item))
            self.assertEqual(self.brief(item).status, "captured")
            self.assertEqual(self.brief(regular).status, "captured")
            self.assertNotIn(item, self.brief(parent).section("Folded"))
        self.fm("big", "fold", parent, item, "--anyway")
        self.assertEqual(self.brief(item).status, "dropped")

    def test_interrupted_fold_revalidates_all_open_items_before_any_write(self):
        parent = self.parent()
        first = self.task("ordinary", ac=False, status="captured")
        urgent = self.task("reclassified", ac=False, status="captured", priority="urgent")
        self.fm("task", "set", parent, "--section", "Folded", "--text", f"- {urgent}: reclassified")
        self.assertIn("--anyway", self.refused("fold", parent, first, urgent))
        self.assertEqual(self.brief(first).status, "captured")
        self.assertEqual(self.brief(urgent).status, "captured")
        self.assertNotIn(first, self.brief(parent).section("Folded"))
        self.fm("big", "fold", parent, urgent, "--anyway")
        self.assertEqual(self.brief(urgent).status, "dropped")
        self.assertEqual(self.brief(parent).section("Folded").count(urgent), 1)

    def test_explicit_adoption_is_idempotent_and_keeps_cycle_checks(self):
        parent = self.parent()
        child = self.task(type="PERFORMANCE")
        self.assertIn("--anyway", self.refused("adopt", parent, child))
        self.assertFalse(self.brief(child).meta.get("parent"))
        self.adopt(parent, child, "--anyway")
        self.assertEqual(self.brief(child).meta.get("parent"), parent)
        self.adopt(parent, child)
        self.assertEqual(self.brief(parent).section("Children").count(child), 1)
        waiting = self.task(priority="urgent", depends_on=[parent])
        self.assertIn("waits on", self.refused("adopt", parent, waiting, "--anyway"))

    def test_planning_from_file_refuses_express_children_before_writing_sections(self):
        parent = self.parent(plan=False)
        child = self.task(type="SECURITY")
        plan = Path(self.tmp, "proposal.json")
        plan.write_text(json.dumps(dict(Design=DESIGN, Breakdown=C1, Integration=INTEGRATION, adopt=[child])))
        before = Path(self.brief(parent).path).read_bytes()
        for extra in (["--dry-run"], []):
            self.assertIn("--anyway", self.refused("plan", parent, "--from", str(plan), *extra))
            self.assertEqual(Path(self.brief(parent).path).read_bytes(), before)
        preview = self.fm("big", "plan", parent, "--from", str(plan), "--anyway", "--dry-run")
        self.assertIn(f"sampo big adopt {parent} {child} --anyway", preview.stdout)
        self.assertFalse(self.brief(child).meta.get("parent"))
