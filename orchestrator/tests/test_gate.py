import unittest

from orchestrator.tests.fake_engine import FakeEngine
from orchestrator import bench, gate


def run(texts, kinds=None, errors=0):
    kinds = kinds or {}
    cases = {i: {"text": t, "ok": t is not None, "kind": kinds.get(i, "chat")} for i, t in texts.items()}
    return {"cases": cases, "errors": errors, "n": len(cases), "error_samples": ["x"] * min(errors, 1)}


A = "the quick brown fox jumps over the lazy dog again and again today"


class SimilarityTests(unittest.TestCase):
    def test_similarity_bounds(self):
        self.assertEqual(gate.similarity(A, A), 1.0)
        self.assertEqual(gate.similarity("", ""), 1.0)
        self.assertEqual(gate.similarity(A, ""), 0.0)
        self.assertEqual(gate.similarity("a b c d", "w x y z"), 0.0)
        self.assertAlmostEqual(gate.similarity("a b c d", "a b c x"), 0.75)

    def test_a_change_after_the_first_400_words_counts(self):
        words = " ".join(f"w{i}" for i in range(800))
        garbled_tail = " ".join(f"w{i}" if i < 500 else f"x{i}" for i in range(800))
        self.assertEqual(gate.similarity(words, words), 1.0)
        self.assertLess(gate.similarity(words, garbled_tail), 0.9)
        self.assertLess(gate.similarity(words, " ".join(f"w{i}" for i in range(400))), 0.9)  # a cut-off answer

    def test_tool_call_validity(self):
        self.assertTrue(gate.tool_call_valid('{"name": "read", "arguments": {"p": 1}}'))
        self.assertTrue(gate.tool_call_valid('```json\n{"name": "read", "arguments": {}}\n```'))
        for bad in ('{"name": "read"}', '{"name": "", "arguments": {}}', '{"name": "r", "arguments": [1]}', '{"name": "r", "argu', "[]", ""):
            self.assertFalse(gate.tool_call_valid(bad), bad)


class GateTests(unittest.TestCase):
    def baseline(self, margin=0.03):
        a = run({"c1": A, "c2": A + " x", "t1": '{"name": "r", "arguments": {}}'}, {"t1": "tool"})
        b = run({"c1": A, "c2": A + " y", "t1": '{"name": "r", "arguments": {}}'}, {"t1": "tool"})
        return gate.make_baseline(a, b, margin)

    def test_two_partially_overlapping_or_incomplete_baselines_never_produce_a_gate(self):
        good = run({"one": A, "two": A})
        for bad in (run({"one": A}), run({"one": A, "two": A}, {"two": "tool"}),
                    run({"one": A, "two": None}), run({"one": A, "two": "  "}), {**good, "n": 3}):
            with self.subTest(bad=bad), self.assertRaises(gate.GateError):
                gate.make_baseline(good, bad)
        for margin in (float("nan"), float("inf"), -0.1, True):
            with self.subTest(margin=margin), self.assertRaises(gate.GateError):
                gate.make_baseline(good, good, margin)

    def test_extra_relabelled_or_missing_answers_cannot_improve_the_score(self):
        good = run({"one": A, "two": A})
        baseline = gate.make_baseline(good, good)
        for bad in (run({"one": A, "two": A, "extra": A}), run({"one": A, "two": A}, {"one": "tool"}),
                    {**good, "n": 3}, run({"one": A, "two": "  "})):
            with self.subTest(bad=bad):
                self.assertFalse(gate.check(baseline, bad)["passed"])
        self.assertTrue(gate.check(baseline, run({"two": A, "one": A}))["passed"])

    def test_baseline_measures_its_own_disagreement(self):
        bl = self.baseline()
        self.assertLess(bl["self_agreement"], 1.0)
        self.assertGreater(bl["self_agreement"], 0.9)
        self.assertEqual(bl["tool_valid"], 1.0)

    def test_a_candidate_as_good_as_the_baseline_passes_though_not_identical(self):
        bl = self.baseline()
        cand = run({"c1": A, "c2": A + " z", "t1": '{"name": "r", "arguments": {}}'}, {"t1": "tool"})
        v = gate.check(bl, cand)
        self.assertTrue(v["passed"], v)
        self.assertEqual(v["reasons"], [])

    def test_a_degraded_candidate_fails_on_agreement(self):
        bl = self.baseline()
        cand = run({"c1": "totally different words here now", "c2": "nothing in common at all really", "t1": '{"name": "r", "arguments": {}}'}, {"t1": "tool"})
        v = gate.check(bl, cand)
        self.assertFalse(v["passed"])
        self.assertTrue(any("agreement" in r for r in v["reasons"]), v)

    def test_broken_tool_json_fails_even_when_the_words_agree(self):
        bl = self.baseline()
        cand = run({"c1": A, "c2": A + " x", "t1": '{"name": "r", "arguments": {'}, {"t1": "tool"})
        v = gate.check(bl, cand)
        self.assertFalse(v["passed"])
        self.assertTrue(any("tool-call JSON" in r for r in v["reasons"]), v)

    def test_errors_and_unanswered_cases_fail(self):
        bl = self.baseline()
        cand = run({"c1": A, "c2": None, "t1": '{"name": "r", "arguments": {}}'}, {"t1": "tool"}, errors=1)
        v = gate.check(bl, cand)
        self.assertFalse(v["passed"])
        self.assertTrue(any("errors" in r for r in v["reasons"]) and any("unanswered" in r for r in v["reasons"]), v)

    def test_a_broken_baseline_gives_no_gate(self):
        good = run({"c1": A})
        with self.assertRaises(gate.GateError):
            gate.make_baseline(run({"c1": A}, errors=1), good)
        with self.assertRaises(gate.GateError):
            gate.make_baseline(run({"c1": A}), run({"c9": A}))

    def test_one_changed_word_in_a_long_answer_is_drift_at_the_default_margin(self):
        words = " ".join(f"w{i}" for i in range(40))
        bl = gate.make_baseline(run({"c1": words}), run({"c1": words}))
        v = gate.check(bl, run({"c1": words.replace("w20", "x20")}))
        self.assertFalse(v["passed"], v)
        self.assertAlmostEqual(v["agreement"], 0.975)

    def test_an_unstable_baseline_fails_everything_closed(self):
        bl = gate.make_baseline(run({"c1": "a b c d"}), run({"c1": "w x y z"}))
        v = gate.check(bl, run({"c1": "a b c d"}))
        self.assertFalse(v["passed"])
        self.assertTrue(any("unstable" in r for r in v["reasons"]))


class AgainstTheFakeEngine(unittest.TestCase):
    def test_identical_case_ids_and_outputs_do_not_hide_different_prompts_or_budgets(self):
        with FakeEngine({"max_seqs": 1}) as engine:
            def sample(**options):
                cases = bench.build_workload(agents=1, turns=1, **options)
                return bench.run_bench(engine.endpoint, "fixture", cases, 1)
            first = sample(seed=1)
            changes = (sample(seed=2), sample(seed=1, max_tokens=32))
        baseline = gate.make_baseline(first, first)
        for changed in changes:
            with self.subTest():
                for k, result in changed["cases"].items():
                    result["text"] = first["cases"][k]["text"]
                with self.assertRaises(gate.GateError):
                    gate.make_baseline(first, changed)
                self.assertFalse(gate.check(baseline, changed)["passed"])

    def runs(self, config):
        cases = bench.build_workload(agents=6, turns=3)
        with FakeEngine({"max_seqs": 6}, token_delay=0.0005, prefill_delay=0.002) as e:
            a = bench.run_bench(e.endpoint, "m", cases, 6)
            b = bench.run_bench(e.endpoint, "m", cases, 6)
        with FakeEngine(config, token_delay=0.0005, prefill_delay=0.002) as e:
            c = bench.run_bench(e.endpoint, "m", cases, 6)
        return gate.make_baseline(a, b), c

    def test_noise_alone_passes_and_fp8_corruption_fails(self):
        bl, same = self.runs({"max_seqs": 6})
        self.assertLess(bl["self_agreement"], 1.0)  # the fake's batching noise: the baseline disagrees with itself
        self.assertTrue(gate.check(bl, same)["passed"], gate.check(bl, same))
        bl, lossy = self.runs({"max_seqs": 6, "kv_dtype": "fp8"})
        v = gate.check(bl, lossy)
        self.assertFalse(v["passed"])
        self.assertLess(v["agreement"], v["threshold"])


if __name__ == "__main__":
    unittest.main()
