"""T-5169. Validate the input and what the Board actually paints."""
from helpers import SampoTestCase
from sampo import boardspecs, panels
from test_boardkit import readings
from test_boardspecs_jobs import pictures

KINDS = dict(gpu="tanks", bench="tanks", closed="river", moons="funnel")


class Deck(SampoTestCase):
    def check(self, snap, empty=False):
        kit = panels.kit()
        for spec in boardspecs.discover():
            if spec["key"] not in KINDS:
                continue
            kind = KINDS[spec["key"]]
            self.assertEqual(kind, spec["kind"])
            item = spec["build"](snap, dict(clean=str))
            self.assertEqual(kit.check_spec({"panels": [dict(item, kind=kind, title=spec["title"])]}), [])
            if empty:
                self.assertTrue(item["empty"])
            else:
                self.assertEqual(kit.check_data(kind, item["data"]), [])

    def test_typical(self):
        snap = readings()
        snap["models"] = [dict(where="gpu", name="tiny", loaded=True, vram_mb=32)]
        snap["stats"]["moons"]["pace"] = dict(kept=50, target=100, per_hour={"1h": 4})
        self.check(snap)
        for key, expected in dict(gpu=["77%", "40%", "tiny", "32 MB"], closed=["T-0999", "12:12"],
                                  bench=["review", "writer", "90%", "80%"], moons=["verify", "12/4/7", "4/h", "50/100"]).items():
            for entry, text, _ in pictures(snap, key, KINDS[key]):
                for value in expected:
                    self.assertIn(value, text)
                if key == "gpu":
                    self.assertEqual(entry["stat"], "40/100 MB")

    def test_the_gpu_deck_shows_other_processes_and_free_and_the_moons_forecast(self):  # T-5169: the old figures, kept
        from sampo.boardspecs import deck
        gpu = dict(gpu=dict(total_mb=1000, used_mb=500), models=[dict(where="gpu", name="tiny", loaded=True, vram_mb=100)])
        labels = [t["label"] for t in deck.gpu(gpu, dict(clean=str))["data"]["tanks"]]
        self.assertEqual(labels, ["VRAM", "other processes", "free", "tiny"])
        moons = dict(stages=dict(verify=dict(kept=1)), candidates=5,
                     pace=dict(kept=50, target=100, per_hour={"1h": 4}, finish=dict(**{"from": "2027-01-03", "to": "2027-01-03"})))
        result = deck.moons(dict(stats=dict(moons=moons)), dict(clean=str))["data"]["result"]
        self.assertEqual(result["sub"], "50/100 by 2027-01-03")

    def test_large(self):
        snap = readings()
        snap["models"] = [dict(where="gpu", name="x" * 50, loaded=True, vram_mb=1)] * 120
        snap["closed_today"] *= 120
        snap["stats"]["bench"] *= 120
        snap["stats"]["moons"]["stages"] = {f"s{i}": dict(kept=10**12, rejected=4, waiting=0) for i in range(120)}
        self.check(snap)
        for key, more in dict(gpu=117, closed=112, bench=117, moons=112).items():
            for entry, text, _ in pictures(snap, key, KINDS[key]):
                self.assertIn(f"{more} more", entry["foot"])
                self.assertNotIn("unavailable", text)

    def test_empty_and_single_readings(self):
        self.check({}, empty=True)
        snap = readings()
        snap.update(gpu=dict(util_pct=0))
        snap["stats"].update(bench=[dict(use="test", accuracy=80)], moons=dict(candidates=0, stages=dict(test={})))
        self.check(snap)
        for key, value in dict(bench="80%", gpu="0%", moons="0/0/0").items():
            for entry, text, _ in pictures(snap, key, KINDS[key]):
                self.assertIn(value, text)
