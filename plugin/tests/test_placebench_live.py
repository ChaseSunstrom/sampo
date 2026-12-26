"""T-5248: the examiner and doctor agree on which decision is live and which run earned it."""
import json
from unittest import mock

from helpers import ForemanTestCase, recorded_run
from sampo import core as c, doctor, models

RUN = "m20261201-120000001"


class LiveUses(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def report(self, registry=True):
        with mock.patch.object(models, "registry", return_value=[{"name": "local", "local": True}] if registry else []), \
                mock.patch.object(models, "embedding_profiles", return_value=[]):
            return doctor.check_model_backends(self.p).detail

    def test_none_one_and_two_show_only_the_cited_exam(self):
        for run in (RUN, "s21-013"):
            recorded_run(self.p, run)  # T-13961: a live row must cite a recorded run
        self.assertIn("live: none", self.report())
        models._set_state(self.p, "live", "capture-place", f"exam {RUN}: private decision text")
        self.assertIn(f"capture-place ({RUN})", self.report())
        models._set_state(self.p, "live", "steward-pick", "exam s21-013")
        detail = self.report(registry=False)
        self.assertIn(f"capture-place ({RUN})", detail)
        self.assertIn("steward-pick (s21-013)", detail)
        self.assertNotIn("private decision", detail)

    def test_newest_row_even_when_uncited_or_shadow(self):
        models._set_state(self.p, "live", "intake-tier", "exam l007")
        models._set_state(self.p, "live", "capture-place", f"exam {RUN}")
        models._set_state(self.p, "shadow", "capture-place", "fell below floor")
        models._set_state(self.p, "live", "intake-tier", "no exam id")
        self.assertIn("live: none", self.report())


class Adoption(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def exam(self, *, adopt=True, backend="local", cleared=True, n=None, choice="new"):
        from types import SimpleNamespace
        from sampo import cli, louhi, louhi_pipeline, placebench
        config = SimpleNamespace(action="models", loo=True, adopt=adopt, limit=None)
        lake = [{"text": f"New widget for panel {i}", "project": f"p{j}", "type": "FEATURE", "tier": "S"}
                for i in range(6) for j in range(3)]
        def make(train, use):
            return lambda text: ("FEATURE" if use == "intake-type" else "S", 1.0)
        at = c.now()  # the capture timestamps on a ledger replay stay fixed
        def events(p, kinds):
            if "capture" not in kinds:
                return []
            return [{"event": "capture", "ts": at, "data": {"placed": {
                "new": f"T-{i:04}", "text": "never copy this",
                "place": {"rule": {"where": "merge"}, "model": {"choice": choice, "cleared": cleared, "backend": backend}}}}}
                    for i in range(count)]
        count = models.LIVE_MIN if n is None else n
        items = [SimpleNamespace(id=f"T-{i:04}", status="done", title="sample", meta={}) for i in range(count)]
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cli, "out", side_effect=lambda a, r, t: r), \
                mock.patch.object(models, "configured", return_value=({}, {})), mock.patch.object(models, "demote", return_value=[]), \
                mock.patch.object(models, "systemone_profiles", return_value=[]), mock.patch.object(models, "embedding_profiles", return_value=[]), \
                mock.patch.object(louhi, "lake_rows", return_value=lake), mock.patch.object(louhi_pipeline, "contestants", return_value={"local": make}), \
                mock.patch.object(c, "ledger_events", side_effect=events), mock.patch.object(c, "load_briefs", return_value=items), \
                mock.patch.object(placebench, "adopt", wraps=placebench.adopt) as promote:
            result = louhi.cmd_exam(config)
        return result, promote

    def test_authorized_exam_replays_actual_capture_decisions(self):
        from pathlib import Path
        from sampo import placebench
        result, promote = self.exam()
        promote.assert_called_once_with(self.p, result["run"])
        self.assertTrue(placebench._graded(self.p, result["run"]))
        self.assertIn(result["run"], models.live_decision(self.p, placebench.USE))
        self.assertNotIn("never copy this", Path(c.bench_path(self.p)).read_text())

    def test_intake_only_or_unattributed_answers_cannot_authorize_placement(self):
        for options in ({"adopt": False}, {"backend": None}, {"backend": "rule"}, {"cleared": False}):
            _, promote = self.exam(**options)
            promote.assert_not_called()
            self.assertFalse(models.live(self.p, "capture-place"))

    def test_too_few_actual_answers_stay_shadow(self):
        result, promote = self.exam(n=models.LIVE_MIN - 1)
        promote.assert_called_once_with(self.p, result["run"])
        self.assertFalse(models.live(self.p, "capture-place"))

    def test_wrong_child_prediction_counts_as_a_miss_instead_of_discarding_the_run(self):
        result, promote = self.exam(choice="child")
        promote.assert_called_once_with(self.p, result["run"])
        self.assertEqual(result["placement"][0]["accuracy"], 0)
        self.assertFalse(models.live(self.p, "capture-place"))
        result, promote = self.exam(choice="unknown")
        promote.assert_not_called()
        self.assertEqual(result["placement"], [])

    def test_replay_cannot_authorize_other_backends_different_captures_or_incomplete_grades(self):
        from pathlib import Path
        from sampo import louhi, placebench
        good = placebench.Row("private capture", "merge", "new", "new", c.now())
        original = {"local": [good] * models.LIVE_MIN, "second": [good]}
        current = original

        def read(p, *, by_backend=None):
            if by_backend is not None:
                by_backend.update(current)
            return [r for group in current.values() for r in group]

        path = Path(c.bench_path(self.p))
        path.parent.mkdir(parents=True, exist_ok=True)
        intake = dict(run=RUN, project="pooled", arm="loo", answered=1, backend="local")
        path.write_text(json.dumps(intake) + "\n")
        with mock.patch.object(placebench, "rows", side_effect=read):
            grades = louhi._placement_exam(self.p, RUN)
            self.assertEqual(len(grades), 2)
            self.assertNotIn(good.text, path.read_text())
            for current in ({"other": original["local"], "second": [good]},
                            dict(original, second=[good._replace(text="changed capture")]),
                            dict(original, second=[good._replace(truth="merge")]),
                            dict(original, second=[good, good])):
                with self.assertRaisesRegex(ValueError, "replay"):
                    placebench.adopt(self.p, RUN)
                self.assertFalse(models.live(self.p, placebench.USE))
            current = original
            self.assertEqual(placebench.adopt(self.p, RUN)[0], "live")
            missing_hashes = [{k: v for k, v in g.items() if k != "cohort"} for g in grades]
            for damaged in (grades[:1], grades + grades, missing_hashes):
                path.write_text("".join(json.dumps(g) + "\n" for g in damaged))
                with self.assertRaisesRegex(ValueError, "replay"):
                    placebench.adopt(self.p, RUN)
                self.assertTrue(models.live(self.p, placebench.USE))
