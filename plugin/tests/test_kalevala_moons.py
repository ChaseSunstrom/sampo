"""Generation draws share the draw lock, never the grow lock."""
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import big, core as c, kalevala as k, kalevala_giant as giant, moondraw, moonground, moonscale


class Moons(GenerationCase):
    def test_only_saved_draws_are_recorded_once(self):
        def draw(p, gen, n, dry_run=False):
            self.assertTrue(dry_run)
            with c.lock(p.dir, timeout=.1):
                return {"draws": [{"id": "M-44", "title": "one\n## forged", "state": "partial"}]}

        with mock.patch.object(moondraw, "draw", side_effect=draw) as reader, \
                mock.patch.object(moonground, "state", return_value={"M-44": {"evidence": "T-77 (open): pending work"}}):
            with mock.patch.object(c, "save_brief", side_effect=OSError("disk")):
                self.assertIsNone(k.gen(self.p)["giant"])
            self.assertEqual(moonscale._drawn(self.p), {})
            res = k.gen(self.p)
            b = giant.giant_task(self.p, 1, [{"name": "memory"}])
            self.assertEqual(reader.call_count, 2)
        self.assertEqual(b.id, res["giant"])
        self.assertEqual(moonscale._drawn(self.p), {"M-44": "gen-1"})
        self.assertEqual(len(list(c.ledger_events(self.p, ["moons_drawn"]))), 1)
        design = b.section("Design")
        for word in ("M-44", "partial", "one", "T-77"):
            self.assertIn(word, design)
        self.assertNotIn("\n## forged", design)
        self.assertTrue(big.analyse(b, self.p.root)["ok"])

    def test_empty_pool_stays_valid(self):
        b = c.find_brief(self.p, k.gen(self.p)["giant"])
        self.assertTrue(big.analyse(b, self.p.root)["ok"])
        self.assertNotIn("input:", b.section("Design"))
        self.assertFalse(moonscale._drawn(self.p))
