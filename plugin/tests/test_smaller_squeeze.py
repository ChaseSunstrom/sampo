"""T-5220. Test each smaller model on the base's exact held-out run and stop at the first excessive loss."""
# map-links: plugin/lib/sampo/smaller.py, plugin/lib/sampo/louhi.py
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import helpers  # noqa: F401
from sampo import smaller as s, models as m
from test_smaller_pick import served, graded


class Squeeze(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.p = SimpleNamespace(root=root.name, dir=root.name)
        self.conf = {k: dict(name=k, model=k, base_url="http://127.0.0.1:1/v1", kind="openai")
                     for k in ("base", "draft", "xl")}
        self.gap = graded("base", 10, 8)
        self.rows = Path(root.name, "research/models/squeeze.jsonl")
        s._append(self.p, "serve.jsonl", dict(served("base"), quant="F16"))
        Path(root.name, "research/gap.jsonl").write_text(json.dumps(self.gap) + "\n" + json.dumps(graded("xl", 3, 1)) + "\n")

        def variant(prof, level):
            name = prof["name"] + "-" + level
            self.conf[name] = dict(prof, name=name, model=name)
            return self.conf[name], "made"

        for patch in (mock.patch.object(m, "configured", return_value=(None, self.conf)),
                      mock.patch.object(m, "resolve", side_effect=self.conf.__getitem__),
                      mock.patch.object(m, "local_off", return_value=False), mock.patch.object(m, "refuse_here"),
                      mock.patch.object(m, "_ollama_ps", return_value=("http://127.0.0.1:1", [])),
                      mock.patch.object(m, "_show_quant", return_value="F16"),
                      mock.patch.object(m, "quant_variant", side_effect=variant),
                      mock.patch.object(s, "probe", side_effect=lambda prof: served(prof["name"]))):
            patch.start()
            self.addCleanup(patch.stop)
        self.calls = []

    def run_exam(self, p, run, agent, *, model, split, limit, ids, reference):
        self.assertEqual((p, run, agent, split, limit, reference), (self.p, "s8-001", "smith", "holdout", 10, True))
        self.assertEqual(ids, set(self.gap["answered"]))
        self.calls.append(model)
        hits = {"draft": 9, "base-q4_K_M": 7, "base-q3_K_M": 5, "base-q2_K": 2}[model]
        return dict(run=run, model=model, answered={"holdout": list(ids)}, closed={"holdout": self.gap["answered"][:hits]})

    def test_named_candidate_and_quantized_models_use_the_same_paired_runner(self):
        rows = s.squeeze(self.p, "base", levels=["q4_K_M", "q3_K_M", "q2_K"], named=["draft"],
                         margin=10, runner=self.run_exam)
        self.assertEqual(self.calls, ["draft", "base-q4_K_M", "base-q3_K_M"])
        self.assertEqual(m.quant_variant.call_count, 2)
        self.assertEqual(s.probe.call_count, 3)
        self.assertEqual([r["drop_points"] for r in rows], [-10, 10, 30])
        self.assertEqual([r["stop"] for r in rows], [False, False, True])
        self.assertEqual([(r["wins"], r["losses"], r["kept"]) for r in rows],
                         [(1, 0, True), (0, 1, True), (0, 3, False)])
        self.assertEqual(rows, [json.loads(x) for x in self.rows.read_text().splitlines()])

    def test_wrong_precision_or_ascending_levels_stop_before_creation(self):
        for levels in (["q3_K_M", "q4_K_M"], ["q4_K_M", "q4_K_M"], ["bad"]):
            with self.assertRaises(ValueError):
                s.squeeze(self.p, "base", levels=levels, runner=self.run_exam)
        m._show_quant.return_value = "Q4_K_M"
        with self.assertRaisesRegex(ValueError, "F16"):
            s.squeeze(self.p, "base", levels=["q4_K_M"], runner=self.run_exam)
        m.quant_variant.assert_not_called()

    def test_larger_full_precision_base_waits_for_a_smaller_one(self):
        s._append(self.p, "serve.jsonl", dict(served("xl"), size=900, quant="BF16"))
        with self.assertRaisesRegex(ValueError, "base"):
            s.squeeze(self.p, "xl", levels=["q4_K_M"], runner=self.run_exam)
        m.quant_variant.assert_not_called()

    def test_wrong_run_partial_answers_wrong_model_or_ungraded_do_not_count(self):
        for change in (dict(run="s8-002"), dict(answered={"holdout": ["h-0"]}), dict(model="wrong"),
                       dict(ungraded=["h-1"]), dict(closed={"holdout": ["unknown"]})):
            def runner(*a, **kw):
                return {**self.run_exam(*a, **kw), **change}
            with self.subTest(change=change), self.assertRaises(ValueError):
                s.squeeze(self.p, "base", levels=[], named=["draft"], runner=runner)
        self.assertFalse(self.rows.exists())

    def test_failed_probe_skips_grading_and_stops_the_walk(self):
        s.probe.side_effect = lambda p: dict(served(p["name"]), status="skipped", reason="busy")
        with self.assertRaisesRegex(ValueError, "busy"):
            s.squeeze(self.p, "base", levels=[], named=["draft"], runner=self.run_exam)
        self.assertEqual(self.calls, [])

    def test_reject_remote_before_probing_or_generating(self):
        self.conf["draft"]["base_url"] = "https://example.invalid/v1"
        with self.assertRaises(m.ModelError):
            s.squeeze(self.p, "base", named=["draft"], runner=self.run_exam)
        s.probe.assert_not_called()
        m.quant_variant.assert_not_called()

    def test_saving_the_first_result_survives_a_later_interruption(self):
        def flaky(*a, **kw):
            if self.calls:
                raise OSError("interrupted")
            return self.run_exam(*a, **kw)
        with self.assertRaisesRegex(OSError, "interrupted"):
            s.squeeze(self.p, "base", levels=["q4_K_M", "q3_K_M"], margin=10, runner=flaky)
        self.assertEqual(json.loads(self.rows.read_text())["profile"], "base-q4_K_M")

    def test_wrong_base_model_and_shadowed_variant_stop_before_grading(self):
        self.conf["base"]["model"] = "new-base"
        with self.assertRaises(ValueError):
            s.squeeze(self.p, "base", named=["draft"], runner=self.run_exam)
        self.conf["base"]["model"] = "base"
        m.resolve.side_effect = lambda name: dict(self.conf[name], model="wrong") if name != "base" else self.conf[name]
        with self.assertRaises(ValueError):
            s.squeeze(self.p, "base", levels=["q4_K_M"], runner=self.run_exam)
        s.probe.assert_not_called()

    def test_default_runner_remains_on_named_variant_without_creating_levels(self):
        with mock.patch("sampo.louhi.run_agent", side_effect=self.run_exam):
            rows = s.squeeze(self.p, "base", named=["draft"])
        self.assertEqual(rows[0]["hits"], 9)
        m.quant_variant.assert_not_called()


class Command(helpers.ForemanTestCase):
    def test_requires_a_base_and_recognizes_margin_and_levels(self):
        self.fm("init")
        r = self.fm("smaller", "squeeze", "--margin", "2", "--level", "q4_K_M", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("squeeze requires BASE", r.stderr)
