"""T-5264. Spend a bounded number of local questions on old deferrals without usable conditions."""
# map-links: plugin/lib/sampo/deferral.py
import datetime
from unittest import mock

from test_defer_review import Fixture
from sampo import budget, core as c, deferral, models


class Read(Fixture):
    def setUp(self):
        super().setUp()
        self.backend = [{"name": "fixture", "local": True}]
        self.enterContext(mock.patch.object(models, "own_backends", return_value=self.backend))
        self.decide = self.enterContext(mock.patch.object(models, "decide"))

    def verdict(self, choice, probability=.97):
        return dict(choice=choice, probability=probability, cleared=probability >= .8)

    def test_structural_conditions_use_only_the_reason_dependencies_and_usage_floor(self):
        tasks = self.seed(1, reason="Need T-5, then T-5")
        usage = self.seed(2, reason="Weekly usage must fall below 75%")
        external = self.seed(3, "2099-10-10", reason="Waiting on the vendor")
        self.decide.side_effect = [self.verdict(x) for x in ("tasks", "usage", "outside")]
        result = deferral.review(self.p)
        self.assertEqual(result["asked"], 3)
        self.assertEqual(self.get(tasks).meta.get("revisit"), "closed T-5")
        self.assertEqual(self.get(usage).meta.get("revisit"), "usage under 75")
        self.assertEqual(self.get(external).meta.get("revisit"), "match")
        self.assertEqual(self.decide.call_args.kwargs["backends"], self.backend)
        self.assertFalse(deferral.check(self.p))
        self.assertEqual(deferral.review(self.p)["asked"], 0)
        self.assertEqual(self.decide.call_count, 3)

    def test_a_revival_a_suggested_drop_and_an_uncertain_read(self):
        ready, old, unsure = (self.seed(i) for i in range(1, 4))
        held = self.seed(4, source="genesis-anticipation")
        self.decide.side_effect = [self.verdict("nothing"), self.verdict("superseded"), self.verdict("nothing", .3)]
        result = deferral.review(self.p)
        self.assertEqual(self.get(ready).status, "planned")
        self.assertEqual(result["superseded"], [old])
        self.assertNotIn(held, str(result))
        for tid in (old, unsure, held):
            self.assertEqual(self.get(tid).status, "deferred")
        self.assertEqual(deferral.review(self.p)["superseded"], [old])
        self.assertEqual(self.decide.call_count, 3)
        self.fm("task", "defer", unsure, "waiting on a new reason")
        self.decide.side_effect = [self.verdict("outside")]
        self.assertEqual(deferral.review(self.p)["asked"], 1)
        self.assertEqual(self.get(unsure).meta.get("revisit"), "match")

    def test_no_guessing_identifiers_or_numbers_and_no_early_release_of_a_real_date(self):
        soon = (datetime.date.today() + datetime.timedelta(days=2)).isoformat()
        self.seed(1, soon, reason="just wait")
        waiting = self.seed(2, reason="wait for threshold")
        deps = self.seed(3, reason="only these tasks", depends_on=["T-9", "T-8"])
        missing = self.seed(4, reason="no identified blocker")
        self.decide.side_effect = [self.verdict(x) for x in ("usage", "tasks", "tasks")]
        deferral.review(self.p)
        self.assertEqual(self.get(waiting).meta.get("revisit"), f"usage under {budget.PACE_FLOOR}")
        self.assertEqual(self.get(deps).meta.get("revisit"), "closed T-9,T-8")
        self.assertFalse(self.get(missing).meta.get("revisit"))
        self.assertEqual(self.get("T-0001").meta.get("revisit"), soon)

    def test_read_only_calls_and_offline_backends_do_not_ask_or_release_anything(self):
        for i in range(deferral.ASKS + 2):
            self.seed(i + 1)
        deferral.check(self.p)
        deferral.review(self.p, apply=False)
        with mock.patch.object(models, "own_backends", return_value=[]):
            self.assertFalse(deferral.review(self.p)["revived"])
        self.decide.assert_not_called()
        self.decide.return_value = self.verdict("outside")
        self.assertEqual(deferral.review(self.p)["asked"], deferral.ASKS)
        self.assertEqual(self.decide.call_count, deferral.ASKS)
        self.assertEqual(deferral.review(self.p)["asked"], 2)

    def test_a_model_cannot_supply_a_task_number_or_override_a_low_probability(self):
        unknown = self.seed(1, reason="wait on T-1")
        ambiguous = self.seed(2, reason="wait for 70% or 80%")
        low = self.seed(3)
        self.decide.side_effect = [dict(self.verdict("tasks"), task="T-5"),
                                   self.verdict("usage"), dict(self.verdict("nothing"), probability=.1)]
        self.assertFalse(deferral.review(self.p)["revived"])
        for tid in (unknown, ambiguous, low):
            self.assertFalse(self.get(tid).meta.get("revisit"))

    def test_a_changed_hold_wins_and_an_outage_stops_further_questions(self):
        first = self.seed(1)
        self.seed(2)
        self.seed(3)
        def answer(*a, **kw):
            if self.decide.call_count > 1:
                return None
            b = self.get(first)
            b.meta["revisit"] = "installed example"
            c.save_brief(self.p, b)
            return self.verdict("outside")
        self.decide.side_effect = answer
        deferral.review(self.p)
        self.assertEqual(self.get(first).meta["revisit"], "installed example")
        self.assertEqual(self.decide.call_count, 2)
