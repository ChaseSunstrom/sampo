"""Offline specialist runner. Tests use tiny fabricated examples, never real GPU calls or project data."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

from helpers import PLUGIN

sys.path.insert(0, str(Path(PLUGIN) / "lib"))
from sampo import jeffexport as jeff  # noqa: E402

spec = importlib.util.spec_from_file_location("jeff_specialists", Path(PLUGIN).parent / "bench/jeff_specialists.py")
js = importlib.util.module_from_spec(spec)
spec.loader.exec_module(js)


def examples():
    for group in (*js.FOLDS, "recent", "replay"):
        day = "2025-12-02" if group == "recent" else "2025-11-02"
        family = "train" if group in ("recent", "replay") else group
        row = {"prov": {"project": family, "day": day, "task": group, "kind": "real"},
               "fields": {"request": {"text": "FIX: repair " + group}}, "features": {"files": 2}}
        for use, request, label in jeff._rows_of(row):
            yield jeff._example(use, row, request, label)


class Specialists(unittest.TestCase):
    def setUp(self):
        self.rows = list(examples())
        self.plan = {k: [k] for k in js.FOLDS}
        self.plan.update(recent_from="2025-12-01", prior=["sampo-intake-type:replay"])
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def test_no_labels_or_replays_in_training_and_no_cross_project_duplicates(self):
        self.rows.append(dict(self.rows[0], id="copy", state="  REPAIR   project  "))
        groups = js.split(self.rows, self.plan)
        for head in js.HEADS:
            folds = groups[head]
            self.assertEqual([r["state"] for r in folds["train"]], ["repair train"])
            self.assertEqual(folds["recent"][0]["state"], "repair recent")
            self.assertEqual(folds["project"][0]["family"], "project")
            self.assertTrue(all(row["suite"] == "sampo-intake-" + head for v in folds.values() for row in v))
        self.assertEqual(len(groups["type"]["prior"]), 1)
        self.assertFalse(groups["tier"]["prior"])
        js.prepare(self.work, groups)
        self.assertEqual(len(js.read_examples(self.work / "type/eval.jsonl")), 3)
        self.assertEqual(len(js.read_examples(self.work / "tier/eval.jsonl")), 2)

    def test_invalid_splits_are_rejected(self):
        for bad in (dict(project=["train"]), dict(dev=["unknown"]), dict(prior=["not-present"]), dict(temperature=[]),
                    dict(recent_from="2030-01-01")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                js.split(self.rows, {**self.plan, **bad})

    def test_training_data_excludes_fixtures_non_intake_and_canaries(self):
        real = {"prov": {"project": "p", "task": "1", "kind": "real", "day": "2025-12-02"},
                "label": "held", "fields": {"request": {"text": "FIX: label"}}, "features": {"files": 3}}
        rows = [real, {"canary": True}, dict(real, prov=dict(real["prov"], kind="fixture"))]
        with mock.patch.object(js.lake, "collect", return_value=(rows, {})):
            result = list(js.population())
        self.assertEqual([(r["state"], r["label"]) for r in result], [("label", "FIX"), ("label", "M")])

    def test_scores_only_complete_matched_predictions_and_reports_abstention(self):
        row = self.rows[0]
        pred = dict(id=row["id"], family=row["family"], suite=row["suite"], label=row["label"],
                    prediction="FIX", confidence=0.51)
        path = self.work / "predictions"
        for batch in ([], [pred, pred], [dict(pred, label="CLEAN")], [dict(pred, suite="other")],
                      [dict(pred, confidence=float("nan"))], [dict(pred, prediction="unknown")]):
            with self.subTest(batch=batch), self.assertRaises(ValueError):
                path.write_bytes(js.encode(batch))
                js.predictions(path, [row])
        path.write_bytes(js.encode([pred]))
        candidate = js.predictions(path, [row])
        score = js.measures([row], "type", {row["id"]: dict(pred, prediction="CLEAN")}, candidate)
        self.assertEqual((score["candidate"], score["old"], score["with_fallback"], score["wins"]), (1, 0, 0, 1))

    def test_saves_selected_checkpoint_only_and_keeps_installed_adapter(self):
        original = self.work / "adapters/sampo-decide"
        original.mkdir(parents=True)
        (original / "marker").write_text("original")
        output = self.work / "offline"
        output.mkdir()
        checkpoints = self.work / "type/out"
        selected = checkpoints / "step-00015"
        selected.mkdir(parents=True)
        (selected / "decision_config.json").write_text('{"step":15,"temperature":1}')
        summary = dict(complete=True, best_step=15, selected_temperature=1, steps=30, planned_steps=30,
                       examples_seen=30, elapsed_seconds=2, data_sha256={})
        for key, fold in (("train", "train"), ("development", "dev"), ("temperature", "temperature")):
            data = self.work / "type" / (fold + ".jsonl")
            data.write_bytes(fold.encode())
            summary["data_sha256"][key] = js.digest(data.read_bytes())
        run = self.work / "type/run"
        run.mkdir()
        (run / "summary.json").write_text(json.dumps(summary))
        for filename in ("adapter_config.json", "adapter_model.safetensors", "readout.safetensors", "private.jsonl"):
            (selected / filename).write_bytes(b"sample")
        (checkpoints / "selected").symlink_to(selected.name)
        (checkpoints / "step-00030").mkdir()
        dest = js.publish_candidate(self.work, output, "type")
        self.assertFalse((dest / "private.jsonl").exists())
        self.assertEqual(json.loads((dest / "decision_config.json").read_text())["step"], 15)
        with self.assertRaises(FileExistsError):
            js.publish_candidate(self.work, output, "type")
        (self.work / "type/dev.jsonl").write_text("swapped")
        with self.assertRaisesRegex(ValueError, "mismatch for development"):
            js.publish_candidate(self.work, output, "type")
        self.assertEqual((original / "marker").read_text(), "original")

    def test_normal_off_switch_prevents_training_or_inference(self):
        for action in ("--plan", "--probe"):
            with self.subTest(action=action), mock.patch.object(sys, "argv", ["run", action, "here"]), \
                    mock.patch.object(js.models, "local_off", return_value=True), \
                    mock.patch.object(js.subprocess, "run") as run, mock.patch("sys.stderr"), self.assertRaises(SystemExit):
                try:
                    js.main()
                finally:
                    run.assert_not_called()

    def test_gpu_busy_never_starts_training_or_touches_served_models(self):
        with mock.patch.object(jeff, "busy_gpu", return_value="busy"), mock.patch.object(js.subprocess, "run") as run:
            with self.assertRaisesRegex(RuntimeError, "busy"):
                js.train(self.work, self.work, "tier")
            run.assert_not_called()


    def test_prompts_track_capture_truncation_and_chosen_type(self):
        sent = {}

        def simulated(project, text, use, rule, why, uses, prompt, *args, **kwargs):
            sent[use] = prompt
            return {"choice": "FIX" if use == "intake-type" else "M"}

        request = "  A long request\n" + ("unusual 'format' " * 120) + "end  "
        with mock.patch.object(js.capclass, "_use", side_effect=simulated):
            js.capclass.classify(None, request)
        self.assertEqual(sent["intake-type"], js.intake_state(request))
        self.assertEqual(sent["intake-tier"], js.intake_state(request, "FIX"))
        self.assertLess(len(sent["intake-type"]), len(request))
        clipped = js.intake_state(request, request_only=True)
        self.assertIn(repr(clipped), sent["intake-type"])
        self.assertEqual(js.intake_state(request, "FIX", request_only=True), clipped)
        self.assertNotIn("What kind", clipped)

    @staticmethod
    def simulated_eval(home, work, checkpoint, data, name):
        path = work / (name + ".predictions.jsonl")
        predictions = []
        for row in js.read_examples(data):
            if row["suite"] == "sampo-intake-type":
                pred, confidence = "FIX", js.capclass.BAR
            else:
                if "this FIX request?" not in row["state"]:
                    raise AssertionError("missing upstream prediction")
                pred, confidence = "M", js.capclass.BAR - 0.001
            predictions.append(dict(row, prediction=pred, confidence=confidence))
        path.write_bytes(js.encode(predictions))
        return path

    def test_replay_scores_only_real_labels_and_uses_type_for_sizing_fallback(self):
        groups = js.split(self.rows, self.plan)
        paths = {h: self.work / h for h in js.HEADS}
        with mock.patch.object(js, "evaluate", side_effect=self.simulated_eval):
            result = js.replay(self.work, self.work, paths, groups, "mock")
        self.assertEqual(sum(v["n"] for v in result["type"].values()), 3)
        self.assertEqual(result["type"]["recent"]["cleared"], 1)
        self.assertEqual(result["tier"]["prior"]["n"], 0)
        self.assertEqual(result["joint"], {"n": 2, "baseline": 0, "routed": 2})
        self.assertEqual(len(js.read_examples(self.work / "mock-type.jsonl")), 3)
        self.assertEqual(result["tier"]["project"], dict(n=1, cleared=0, correct_cleared=0,
                                                         baseline=0, fallback=1, raw=0, routed=1))

    def test_replay_uses_an_unscored_placeholder_only_for_a_size_only_task(self):
        groups = js.split(self.rows, self.plan)
        paths = {h: self.work / h for h in js.HEADS}
        row = groups["tier"]["recent"][0]
        groups["tier"]["recent"].append(dict(row, id="sampo-intake-tier:extra", state="one more"))
        with mock.patch.object(js, "evaluate", side_effect=self.simulated_eval):
            result = js.replay(self.work, self.work, paths, groups, "mock")
            row["state"] = "changed"
            with self.assertRaisesRegex(ValueError, "conflicting requests"):
                js.replay(self.work, self.work, paths, groups, "bad")
        self.assertEqual(result["tier"]["recent"]["n"], 2)
        self.assertEqual(result["type"]["recent"]["n"], 1)
        self.assertEqual(result["joint"]["n"], 2)
        self.assertEqual(len(js.read_examples(self.work / "mock-type.jsonl")), 4)

    def test_probe_preserves_offline_mode_and_reports_both_answers(self):
        with mock.patch.object(js, "evaluate", side_effect=self.simulated_eval):
            result = js.probe(self.work, self.work, self.work, "FIX: repair a link")
            with self.assertRaises(ValueError):
                js.probe(self.work, self.work, self.work, "  ")
        self.assertTrue(result["type"]["clears_bar"])
        self.assertEqual(result["tier"]["label"], "M")
        self.assertEqual(result["tier"]["with_fallback"], "S")
        self.assertNotIn("FIX:", js.read_examples(self.work / "type.jsonl")[0]["state"])

    def test_train_stages_private_bundle_and_never_overwrites_an_existing_one(self):
        plan = self.work / "plan.json"
        plan.write_text(json.dumps(self.plan))
        dest = self.work / "result"
        args = ["run", "--allow-local-eval", "--plan", str(plan), "--output", str(dest)]
        mode = js.os.umask(0o077)
        self.addCleanup(js.os.umask, mode)

        def train(home, work, output, received):
            self.assertEqual(received, self.plan)
            (output / "report.json").write_text("{}")
            self.assertFalse(dest.exists())
            raise RuntimeError("interrupted")

        with mock.patch.object(sys, "argv", args), mock.patch.object(js, "run", side_effect=train) as run, \
                mock.patch.object(js.models, "local_off", return_value=True), mock.patch("sys.stderr"):
            with self.assertRaisesRegex(RuntimeError, "interrupted"):
                js.main()
            self.assertFalse(dest.exists())
            self.assertEqual(list(self.work.iterdir()), [plan])
            run.side_effect = lambda home, work, output, received: (output / "report.json").write_text("{}")
            js.main()
            self.assertEqual(dest.stat().st_mode & 0o077, 0)
            with self.assertRaises(SystemExit):
                js.main()
            self.assertEqual(run.call_count, 2)
            self.assertEqual((dest / "report.json").read_text(), "{}")

    def test_rejects_publication_into_the_served_adapter_tree(self):
        mode = js.os.umask(0o077)
        self.addCleanup(js.os.umask, mode)
        path = self.work / "adapters/sampo-intake-type"
        args = ["run", "--allow-local-eval", "--plan", "unused", "--output", str(path)]
        with mock.patch.object(sys, "argv", args), mock.patch.object(jeff, "jeff_home", return_value=self.work), \
                mock.patch.object(js, "run") as run, mock.patch("sys.stderr"), self.assertRaises(SystemExit):
            try:
                js.main()
            finally:
                run.assert_not_called()
                self.assertFalse(path.exists())

    def test_isolated_environment_keeps_device_limits_without_inheriting_unrelated_settings(self):
        with mock.patch.dict(js.os.environ, {"JEFF_DEVICE": "cpu", "CUDA_VISIBLE_DEVICES": "1", "OTHER": "value"}, clear=True):
            env = js.environment(self.work)
        self.assertEqual(env["CUDA_VISIBLE_DEVICES"], "")
        self.assertEqual(env["JEFF_DEVICE"], "cpu")
        self.assertNotIn("OTHER", env)
        self.assertEqual(env["HF_HUB_OFFLINE"], "1")
        for mask in ("", "1"):
            with mock.patch.dict(js.os.environ, {"CUDA_VISIBLE_DEVICES": mask}, clear=True):
                self.assertEqual(js.environment(self.work)["CUDA_VISIBLE_DEVICES"], mask)

    def test_cpu_evaluator_skips_the_cuda_only_accelerator_in_the_child(self):
        data = self.work / "data.jsonl"
        data.write_bytes(b"{}\n")
        for cpu in (False, True):
            name = "cpu" if cpu else "default"
            output = self.work / (name + ".json")
            output.write_text(json.dumps({"dataset_sha256": js.digest(data.read_bytes())}))
            with mock.patch.dict(js.os.environ, {"JEFF_DEVICE": "cpu"} if cpu else {}, clear=True), \
                    mock.patch.object(js.subprocess, "run") as run:
                js.evaluate(self.work, self.work, self.work, data, name)
            argv = run.call_args.args[0]
            env = run.call_args.kwargs["env"]
            self.assertEqual(argv[argv.index("--data") + 1], data)
            if cpu:
                self.assertEqual(argv[:3], [self.work / ".venv/bin/python", "-I", "-c"])
                self.assertIn('sys.modules["fla"] = None', argv[3])
                self.assertEqual(env["USE_HUB_KERNELS"], "NO")
                self.assertEqual(env["CUDA_VISIBLE_DEVICES"], "")
            else:
                self.assertEqual(argv[0], self.work / ".venv/bin/jeff-evaluate")
                self.assertNotIn("USE_HUB_KERNELS", env)

    def test_after_freeze_excludes_unknown_times_same_second_and_normalized_repeats(self):
        cutoff = js.parse_date("2026-12-27T07:17:25Z")
        later = js.parse_date("2026-12-27T01:17:26-06:00")
        self.assertGreater(later, cutoff)
        with self.assertRaises(ValueError):
            js.parse_date("2026-12-27")
        old = self.rows[0]
        tag = "sampo-intake-type:"
        rows = [dict(old, id=tag + key, state=state) for key, state in [
            ("prior", "repair T-1200 link"), ("repeat", "REPAIR T-1234  link"),
            ("unknown", "lost time"), ("other", "lost time"), ("fresh", "new issue"), ("dup", "new issue")]]
        dates = {(old["family"], key): later for key in ("repeat", "other", "fresh", "dup")}
        dates[old["family"], "prior"] = cutoff
        self.assertEqual(js.after_freeze(rows, dates, cutoff), [rows[-2]])

    def test_empty_confirmation_never_calls_a_model_or_counts_a_win(self):
        with mock.patch.object(js, "future_examples", return_value=[]), mock.patch.object(js, "evaluate") as ask:
            result = js.confirm(self.work, self.work, self.work, js.parse_date("2026-12-27T00:00:00Z"))
        self.assertEqual(result["status"], "empty")
        self.assertEqual(result["n"], 0)
        ask.assert_not_called()

    def test_confirmation_scores_both_prompts_and_checks_the_candidate(self):
        folder = self.work / "sampo-intake-type"
        folder.mkdir()
        files = {}
        for filename in ("adapter_model.safetensors", "readout.safetensors", "adapter_config.json", "decision_config.json"):
            (folder / filename).write_bytes(b"candidate")
            files[filename] = js.digest(b"candidate")
        (self.work / "report.json").write_text(json.dumps(dict(candidates=dict(type=dict(files=files)))))
        with mock.patch.object(js, "future_examples", return_value=[self.rows[0]]), \
                mock.patch.object(js, "evaluate", side_effect=self.simulated_eval) as ask:
            cutoff = js.parse_date("2026-12-27T00:00:00Z")
            result = js.confirm(self.work, self.work, self.work, cutoff)
            self.assertEqual(ask.call_count, 4)
            self.assertEqual(result["request_only"]["specialist"]["with_fallback"], 1)
            self.assertEqual(result["intake"]["installed"]["with_fallback"], 1)
            (folder / "decision_config.json").write_bytes(b"new config")
            with self.assertRaisesRegex(ValueError, "candidate changed"):
                js.confirm(self.work, self.work, self.work, cutoff)
            self.assertEqual(ask.call_count, 4)

    def test_intake_scores_explicit_new_labels_without_waiting_for_close(self):
        from types import SimpleNamespace as Obj
        from sampo import foresight

        def captured(n, message, time="2026-12-28T04:30:00+02:00"):
            return Obj(id=str(n), meta={"status": "captured", "created": time},
                       sections=[("Raw request", "> " + message)])

        briefs = [
            captured(1, "old problem T-342", "2026-12-28T00:00:00Z"),
            captured(2, "FIX: old problem T-907"),
            captured(3, "prior without time", ""),
            captured(4, "FIX: prior without time"),
            captured(5, "unknown type"),
            captured(6, "FEATURE: add the bell"),
            captured(7, "FEATURE: add the bell"),
            captured(8, "PERF: speed up the clock"),
        ]
        projects = [(Obj(root="/" + name, slug=name), {}) for name in
                    ["ordinary", "secret", "optout", "private", "fixtures", "alias"]]
        projects[-1][0].root = "/private"
        cutoff = js.parse_date("2026-12-28T00:00:00Z")
        with mock.patch.object(js.core, "all_projects", return_value=projects), \
                mock.patch.object(js.core, "read_meta", side_effect=lambda p: {
                    "lake_optout": p.slug == "optout", "sensitive": p.slug == "alias"}), \
                mock.patch.object(js.core, "detect_sensitive", side_effect=lambda p: p == "/secret"), \
                mock.patch.object(js.core, "run_command", side_effect=AssertionError("verification queue")), \
                mock.patch.object(js.core, "_git", return_value="tester\n") as config, \
                mock.patch.object(foresight, "github_repo", return_value=""), \
                mock.patch.object(js.core, "load_briefs", return_value=briefs) as load:
            rows = js.intake_examples(cutoff)
        self.assertEqual(config.call_count, len({p.root for p, _ in projects}))
        config.assert_any_call("/ordinary", "config", "--get", "user.name", timeout=5, fresh=True)
        load.assert_called_once_with(projects[0][0], include_archive=True)
        self.assertEqual(sorted((r["label"], r["state"]) for r in rows),
                         [("FEATURE", "add the bell"), ("PERFORMANCE", "speed up the clock")])
        self.assertTrue(all(r["suite"] == "sampo-intake-type" for r in rows))

    def test_at_intake_label_is_separate_even_when_empty(self):
        with mock.patch.object(js, "intake_examples", return_value=[]), \
                mock.patch.object(js, "future_examples") as closed, mock.patch.object(js, "evaluate") as ask:
            result = js.confirm(self.work, self.work, self.work, js.parse_date("2026-12-27T00:00:00Z"),
                                at_intake=True)
        self.assertEqual(result["cohort"], "intake_including_open")
        self.assertEqual(result["status"], "empty")
        closed.assert_not_called()
        ask.assert_not_called()
