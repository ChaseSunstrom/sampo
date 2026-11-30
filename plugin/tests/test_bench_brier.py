"""T-7348: 'Brier no worse' for a bench take-live verdict. The bar is the lower of two flat guesses: the candidate's own
accuracy (a model with no sense of which answers are right), and each baseline's accuracy (the rules path and the
majority, each taken as a calibrated constant at its own accuracy). A candidate must beat both bars on Brier."""
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts the lib on sys.path)

from sampo import louhi

IDS = [f"t{i}" for i in range(200)]


def ok(hits, p_right=None, p_wrong=None):
    """{task: [hit, stated probability the answer is right]}: the first `hits` tasks are right."""
    return {t: [int(i < hits), p_right if i < hits else p_wrong] for i, t in enumerate(IDS)}


class BrierBar(unittest.TestCase):
    def verdict(self, model_hits, p_right, p_wrong, path_hits, maj_hits):
        row = {"backend": "kev", "model": None, "ok": ok(model_hits, p_right, p_wrong)}
        bases = {"path": {"ok": ok(path_hits)}, "majority": {"ok": ok(maj_hits)}}
        return louhi.promote_verdict(row, bases, IDS)

    def test_T7348_a_candidate_whose_brier_beats_its_own_flat_guess_but_not_a_calibrated_baseline_fails(self):
        # 120 of 200 right (acc 0.6, own flat guess 0.24). Stated 0.6 when right, 0.534 when wrong: Brier
        # 0.6*0.16 + 0.4*0.285 = 0.21, under its own flat guess. The path (0.3, flat 0.21) and majority (0.25, flat 0.1875)
        # bars: the lower one, 0.1875, is the bar, so this is refused on Brier and not on gain (60 v 0 and 70 v 0 wins).
        v = self.verdict(120, 0.6, 0.534, path_hits=60, maj_hits=50)
        self.assertTrue(v["judgeable"], v)
        self.assertFalse(v["pass"], v)
        self.assertIn("Brier", v["why"])
        self.assertNotIn("points over", v["why"])

    def test_T7348_a_candidate_well_calibrated_against_both_baselines_passes(self):
        v = self.verdict(120, 0.8, 0.2, path_hits=60, maj_hits=50)  # Brier 0.04: under every bar
        self.assertTrue(v["pass"], v)


if __name__ == "__main__":
    unittest.main()
