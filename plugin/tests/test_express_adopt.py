"""T-5196. Check both express overrides across all priority classes using persisted briefs."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/train.py plugin/lib/sampo/cli.py
from pathlib import Path

from test_big_adopt import Base


class ExpressAdoption(Base):
    def test_rejected_operations_are_read_only_and_explicit_exceptions_preserve_the_requested_action(self):
        help_text = " ".join(self.fm("big", "--help").stdout.split())
        self.assertIn("adopt, plan or fold an express item", help_text)
        for action in ("adopt", "fold"):
            parent = self.parent()
            for props in (dict(type="PERFORMANCE"), dict(type="SECURITY"), dict(priority="urgent")):
                with self.subTest(action=action, **props):
                    kid = self.task(f"Priority work {self.newid()}", scope=f"lib/item-{self.newid()}.py", **props)
                    paths = [Path(self.brief(t).path) for t in (parent, kid)]
                    before = [path.read_bytes() for path in paths]
                    kind = "big_" + action
                    commits = len(self.events(kind))
                    why = self.refused(action, parent, kid)
                    self.assertIn(kid, why)
                    self.assertIn("express", why)
                    self.assertIn("land before the parent", why)
                    self.assertIn("--anyway", why)
                    self.assertEqual([path.read_bytes() for path in paths], before)
                    self.assertEqual(len(self.events(kind)), commits)
                    self.fm("big", action, parent, kid, "--anyway")
                    self.assertEqual(len(self.events(kind)), commits + 1)
                    after = self.brief(kid)
                    if action == "adopt":
                        self.assertEqual(after.status, "planned")
                        self.assertEqual(after.meta["parent"], parent)
                        self.assertIn(kid, self.brief(parent).meta["depends_on"])
                        self.assertEqual(self.brief(parent).section("Children").count(kid), 1)
                    else:
                        self.assertEqual(after.status, "dropped")
                        self.assertEqual(after.meta["folded_into"], parent)
                        self.assertEqual(self.brief(parent).section("Folded").count(kid), 1)
