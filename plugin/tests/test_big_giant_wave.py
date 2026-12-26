"""T-5242: a programme guides milestone planning, waves and close without launching milestones as builders."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/core.py plugin/lib/sampo/cli.py
# map-links: plugin/lib/sampo/bigview.py plugin/lib/sampo/lanes.py plugin/lib/sampo/train.py
import test_big_close as close
import test_big_plan as plan

from sampo import big, core as c


class Programme(close.Base):
    def programme(self, after=False, integration=close.CLOSE_OK, count=2):
        tid = self.make(tier="GIANT", title="Programme")
        blocks = [f"[m{i}] Milestone {i}\ntier: XL\noutcome: stage {i} works\ncovers: 1, 2, 3\n"
                  + ("after: m1\n" if after and i == 2 else "") for i in range(1, count + 1)]
        self.plan(tid, plan.breakdown(*blocks), integration=integration)
        self.fm("big", "expand", tid)
        return tid, [b.id for b in self.kids(tid)]

    def expand(self, tid, integration=close.CLOSE_OK):
        self.good(tid, integration=integration)
        self.fm("big", "expand", tid)
        return {k: i for k, (i, _) in big._children(c.find_brief(self.p, tid)).items()}


class GiantWave(Programme):
    def test_three_needs_and_no_own_child_wait_in_run_and_next(self):
        giant, (a, b, d) = self.programme(count=3)
        self.expand(b)
        self.finish(d, self.expand(d))
        row = self.run_json(giant)
        self.assertEqual(row["waiting"], [])
        self.assertFalse(row["wave"])
        self.assertEqual([(r["id"], r["need"]) for r in row["plan"]], [(a, "plan"), (b, "wave"), (d, "close")])
        for text in (self.fm("big", "run", giant).stdout, big.wave_line(self.p, c.find_brief(self.p, giant))):
            for verb, tid in (("plan", a), ("run", b), ("close", d)):
                self.assertIn(f"sampo big {verb} {tid}", text)
        self.assertEqual(big.giant_of(self.p, c.find_brief(self.p, d)).id, giant)

    def test_after_is_still_required_but_an_ordinary_wave_needs_no_planner(self):
        giant, (a, b) = self.programme(after=True)
        kids = self.expand(b)
        row = self.run_json(giant)
        self.assertEqual(row["waiting"][0]["waits"], [a])
        inner = self.run_json(b, "--dry-run")
        self.assertNotIn("plan", inner)
        self.assertEqual([r["id"] for r in inner["wave"]], [kids["c1"], kids["c2"]])
