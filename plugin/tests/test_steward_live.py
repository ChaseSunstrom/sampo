"""A CPU prediction needs a matching win, model and decision. All histories live in fixtures."""
# map-links: plugin/lib/sampo/models.py, plugin/lib/sampo/capclass.py, plugin/lib/sampo/steward_exam.py
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from test_steward_exam import Exam
from sampo import capclass, core as c, models, steward_base, steward_exam as exam, steward_head as head


class Live(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        Exam.plant(self, self.p, month=4)
        self.name = "intake-type"
        self.route = "steward-" + self.name
        self.enterContext(mock.patch.object(models, "registry", side_effect=AssertionError("unexpected provider lookup")))
        self.enterContext(mock.patch.object(models, "complete", side_effect=AssertionError("unexpected call")))
        self.model = head.train(head.rows(self.p, self.name), head.HEADS[self.name])
        head.save(self.p, self.name, self.model)
        projects = []
        for month in range(1, 4):
            other = c._project(f"fixture{month}", str(Path(self.tmp, f"project{month}")))
            Exam.plant(self, other, month)
            projects.append((other, other.root))
        with mock.patch.object(steward_base, "kept", return_value=projects):
            self.data = exam.examine(self.p, shared=True)

    def decide(self, kind=None, **kwargs):
        return models.decide(kind or self.route, "repair the broken parser", head.HEADS[self.name],
                             rule=lambda _: ("FEATURE", .7), p=self.p, ref="sample", **kwargs)

    def test_only_the_cited_exact_winner_can_answer_and_changed_weights_cannot(self):
        self.assertEqual(self.decide()["backend"], "rule")
        models._set_state(self.p, "live", self.route, "exam m20261010-123456789")
        self.assertEqual(self.decide()["backend"], "rule")
        models._set_state(self.p, "live", self.route, "exam " + self.data["run"])
        for use in (self.name, self.route):
            result = self.decide(use)
            self.assertEqual((result["backend"], result["choice"]), ("steward", "FIX"))
        self.assertEqual(self.decide(bar=1)["backend"], "rule")
        self.assertEqual(self.decide(self.name, backends=[])["backend"], "rule")
        from sampo import foresight
        self.assertTrue(any(row.get("ref") == "sample" and row.get("backend") == "steward"
                            for row in foresight._book(self.p)))
        with mock.patch.object(models, "own_backends", side_effect=AssertionError):
            verdict = capclass.classify(self.p, "repair the broken parser", tier="S")
        self.assertEqual(verdict["type"]["backend"], "steward")
        self.assertEqual(verdict["tier"]["backend"], "user")
        shadow = json.loads(Path(self.p.dir, models.SHADOW).read_text().splitlines()[-1])
        self.assertEqual(shadow["steward"]["choice"], "FIX")
        self.assertEqual(shadow["path"], "FEATURE")
        head.save(self.p, self.name, head.train([("repair the broken parser", "FIX")], head.HEADS[self.name]))
        self.assertEqual(self.decide()["backend"], "rule")

    def test_lost_holdout_or_later_demotion_prevents_live_use(self):
        models._set_state(self.p, "live", self.route, "exam " + self.data["run"])
        self.assertEqual(self.decide()["backend"], "steward")
        self.data["heads"][self.name]["cold"]["model"] = 0
        c.log_event(self.p, "steward_exam", data=self.data)
        self.assertEqual(self.decide()["backend"], "rule")
        self.data["heads"][self.name]["cold"]["model"] = 1
        c.log_event(self.p, "steward_exam", data=self.data)
        models._set_state(self.p, "shadow", self.route, "operator")
        self.assertEqual(self.decide()["backend"], "rule")
