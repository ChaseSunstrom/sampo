"""T-7347: the generation arm's funnel (kill and tier) judged by the review model. A local generator's bench never sends its
review to a paid model: the funnel runs local-only, and the user's MOONS_LOCAL is left as it was, not forced empty."""
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts the lib on sys.path)

from sampo import louhi

LOCAL = {"name": "jarvis-local", "base_url": "http://127.0.0.1:8080/v1", "kind": "openai"}
CLOUD = {"name": "cloud-gen", "base_url": "https://api.example.com/v1", "kind": "openai"}


class GenFunnel(unittest.TestCase):
    def run_funnel(self, prof):
        seen = []

        def fake(sp, stage=None, max_calls=None, local_only=False):
            seen.append((stage, local_only, os.environ.get("MOONS_LOCAL")))
            return {"stages": {stage: {"kept": 1}} if stage in ("kill", "tier") else {}}
        env = {k: v for k, v in os.environ.items() if k != "MOONS_LOCAL"}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch("sampo.moonscale.funnel", side_effect=fake):
            louhi._gen_funnel(None, "/scratch", 5, prof)
        return seen

    def test_T7347_a_local_generators_funnel_is_local_only_and_never_sends_a_review_to_haiku(self):
        seen = self.run_funnel(LOCAL)
        self.assertTrue(seen, "the funnel ran")
        self.assertTrue(all(local for _, local, _ in seen), seen)
        self.assertTrue(all(menv == LOCAL["name"] for _, _, menv in seen),
                        "MOONS_LOCAL unset: the local generator itself is the judge, never an own cloud profile")

    def test_T7347_a_local_bench_whose_MOONS_LOCAL_names_a_cloud_profile_judges_with_the_generator_not_the_paid_one(self):
        from sampo import models

        def resolve(name):
            if name == CLOUD["name"]:
                return CLOUD
            raise models.ModelError(name)
        env = {**os.environ, "MOONS_LOCAL": CLOUD["name"]}
        seen = []

        def fake(sp, stage=None, max_calls=None, local_only=False):
            seen.append((local_only, os.environ.get("MOONS_LOCAL")))
            return {"stages": {}}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch("sampo.models.resolve", side_effect=resolve), \
                mock.patch("sampo.models.profile_local", side_effect=lambda p: p is LOCAL), \
                mock.patch("sampo.moonscale.funnel", side_effect=fake):
            louhi._gen_funnel(None, "/scratch", 5, LOCAL)
            self.assertEqual(os.environ.get("MOONS_LOCAL"), CLOUD["name"], "restored after the funnel")
        self.assertTrue(seen)
        self.assertTrue(all(local and menv == LOCAL["name"] for local, menv in seen), seen)

    def test_T7347_a_local_bench_with_MOONS_LOCAL_off_stays_off(self):
        seen = []

        def fake(sp, stage=None, max_calls=None, local_only=False):
            seen.append(os.environ.get("MOONS_LOCAL"))
            return {"stages": {}}
        with mock.patch.dict(os.environ, {"MOONS_LOCAL": ""}), mock.patch("sampo.models.profile_local", return_value=True), \
                mock.patch("sampo.moonscale.funnel", side_effect=fake):
            louhi._gen_funnel(None, "/scratch", 5, LOCAL)
        self.assertTrue(seen and all(menv == "" for menv in seen), seen)

    def test_T7347_a_local_judge_that_is_down_is_said_in_the_result_not_read_as_no_yield(self):
        def fake(sp, stage=None, max_calls=None, local_only=False):
            if stage == "kill":
                return {"stages": {}, "stopped": "local", "error": "local-only: no local model answered"}
            return {"stages": {}, "stopped": "done", "error": ""}
        with mock.patch("sampo.moonscale.funnel", side_effect=fake):
            out = louhi._gen_funnel(None, "/scratch", 5, LOCAL)
        self.assertEqual(out["stopped"], "local", out)
        self.assertIn("no local model", out["error"], out)

    def test_T7347_a_cloud_generators_funnel_keeps_the_review_on_the_cheap_cloud_model(self):
        seen = self.run_funnel(CLOUD)
        self.assertTrue(seen)
        self.assertFalse(any(local for _, local, _ in seen), seen)
        self.assertTrue(all(menv == "" for _, _, menv in seen), "a cloud generator keeps the local judges off, as before")


if __name__ == "__main__":
    unittest.main()
