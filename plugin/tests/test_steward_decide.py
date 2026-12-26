"""T-5127. A CPU decision needs both matching authorization and usable evidence."""
# map-links: plugin/lib/sampo/models.py, plugin/lib/sampo/steward_exam.py
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase, recorded_run
from sampo import core as c, models, steward_exam as exam, steward_head as head


class Decision(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.enterContext(mock.patch.object(models, "registry", side_effect=AssertionError("no model lookup")))
        self.enterContext(mock.patch.object(models, "complete", side_effect=AssertionError("no provider")))
        self.run_id = "m20261120-112233456"

    def answer(self, name):
        labels = head.HEADS[name]
        return models.decide(name, "repair the parser", labels, rule=lambda _: (labels[-1], .95), p=self.p)

    def test_shadow_records_a_guess_but_majority_scores_cannot_authorize_a_decision(self):
        for name in ("intake-type", "intake-tier", "dedupe", "lead-triage"):
            classes = head.HEADS[name]
            model = head.train([("repair the parser", classes[0])] * 30, classes)
            head.save(self.p, name, model)
            models.shadow(self.p, name, "repair the parser", classes[-1])
            row = json.loads(Path(self.p.dir, models.SHADOW).read_text().splitlines()[-1])
            self.assertEqual(row["steward"]["choice"], classes[0])
            self.assertGreater(row["steward"]["p"], .8)
            self.assertGreaterEqual(row["steward"]["ms"], 0)
            self.assertEqual(self.answer(name)["backend"], "rule")
            models._set_state(self.p, "live", "steward-" + name, "exam " + self.run_id)
            c.log_event(self.p, "steward_exam", data=dict(run=self.run_id, heads={name: dict(
                baseline="training majority", digest=exam.fingerprint(model), heldout=1, rule=0)}))
            with mock.patch.object(exam, "answer", wraps=exam.answer) as gate:
                self.assertEqual(self.answer(name)["backend"], "rule")
                gate.assert_called_once_with(self.p, name, "repair the parser", .8)

    def test_backend_adoption_is_not_steward_adoption(self):
        recorded_run(self.p, self.run_id)  # T-13961: a live row must cite a recorded run
        models._set_state(self.p, "live", "intake-type", "exam " + self.run_id)
        with mock.patch.object(exam, "answer", side_effect=AssertionError) as gate:
            self.assertEqual(self.answer("intake-type")["backend"], "rule")
            gate.assert_not_called()

    def test_invalid_prediction_never_shadows_the_rule(self):
        for change in ({"p": .79999}, {"p": True}, {"p": float("nan")}, {"ms": -1}, {"choice": "foreign"}):
            guess = dict(choice=head.HEADS["intake-type"][0], p=1, ms=.1)
            with mock.patch.object(exam, "answer", return_value={**guess, **change}):
                self.assertEqual(self.answer("intake-type")["backend"], "rule")

    def test_an_impossible_win_or_negative_delta_cannot_authorize_the_head(self):
        model = {"docs": {"FEATURE": 1}}
        row = dict(baseline="intake rule", digest=exam.fingerprint(model), bar=.8,
                   heldout=1, rule=0, answered=21, test=20, cold=dict(test=10, model=1, rule=0),
                   loo=dict(backend="steward", baseline="path", thr=.8, projects=3, adopt=True, delta_lb=.3, delta=.4))
        data = dict(run=self.run_id, heads={"intake-type": row})
        def approved():
            return exam.approved(self.p, "intake-type", model, "model-live: steward-intake-type: exam " + self.run_id, data)
        self.assertFalse(approved())
        row["answered"] = 1
        self.assertFalse(approved())
        row["answered"] = 20
        row["loo"]["delta"] = -.4
        self.assertFalse(approved())
