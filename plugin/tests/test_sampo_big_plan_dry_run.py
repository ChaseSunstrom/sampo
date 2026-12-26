"""T-7290: sampo big plan --from FILE --dry-run prints the chain it would run and writes nothing: no section, no adopted
child, no status change."""
import json

from big_plan_support import BigPlanCase, SECTIONS


class BigPlanDryRun(BigPlanCase):
    def snapshot(self, tid, kids):
        b = self.brief(tid)
        return (b.status, {n: b.section(n) for n in SECTIONS}, b.section("Children"),
                [(self.brief(k).status, self.brief(k).meta.get("parent")) for k in kids])

    def test_dry_run_prints_the_chain_and_writes_nothing(self):
        tid = self.parent("XL")
        kids = [self.kid("Adopt me", "S", n=1), self.kid("Adopt me too", "S", n=2)]
        path = self.plan_file(SECTIONS, kids)
        before = self.snapshot(tid, kids)
        r = self.fm("big", "plan", tid, "--from", path, "--dry-run")
        self.assertEqual(self.snapshot(tid, kids), before)
        for name in SECTIONS:
            self.assertIn(name, r.stdout)
        for kid in kids:
            self.assertIn(kid, r.stdout)
        self.assertIn(f"sampo big check {tid}", r.stdout)

    def test_dry_run_json_names_the_steps_and_writes_nothing(self):
        tid = self.parent("XL")
        kids = [self.kid("Adopt me", "S", n=1)]
        before = self.snapshot(tid, kids)
        data = json.loads(self.fm("big", "plan", tid, "--from", self.plan_file(SECTIONS, kids), "--dry-run",
                                  "--json").stdout)
        self.assertTrue(data["dry_run"])
        self.assertEqual(data["sections"], list(SECTIONS))
        self.assertEqual(data["adopt"], kids)
        self.assertEqual(self.snapshot(tid, kids), before)
