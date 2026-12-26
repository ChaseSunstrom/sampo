"""T-10567 (k9 of T-10493): the readers honour the layers. With no layer set the budget caps, the standing autonomy and the
model resolution return exactly what they did before; with a task-layer value set for one task id, the run of that task
(SAMPO_TASK names it) sees the value and another task's run, or a run with no task, does not."""
# map-links: plugin/lib/sampo/knobs/consume.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/profile.py
import json
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import budget, models, profile
from sampo import core as c
from sampo.knobs import layers as L


class Consume(ForemanTestCase):
    def setUp(self):
        super().setUp()
        for name in ("SAMPO_TASK", "FOREMAN_TASK"):
            self.addCleanup(self._restore, name, os.environ.pop(name, None))

    def _restore(self, name, was):
        if was is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = was

    def put_budget(self, data):
        os.makedirs(c.state_dir(), exist_ok=True)
        with open(os.path.join(c.state_dir(), "budget.json"), "w") as f:
            json.dump(data, f)

    def as_task(self, tid):
        os.environ.pop("SAMPO_TASK", None)
        if tid is None:
            os.environ.pop("FOREMAN_TASK", None)
        else:
            os.environ["FOREMAN_TASK"] = tid  # mirror_env moves SAMPO_TASK here; the reader takes either spelling

    def table(self):
        """What each reader returns now: the before and after table's one row."""
        try:
            model = models.resolve("no-such-model-profile")
        except models.ModelError as e:
            model = str(e)
        return {"caps": budget.caps(), "standing": profile.standing_autonomy(), "model": model}

    # the before and after table: no layer set changes nothing
    def test_with_no_layer_set_every_reader_returns_what_it_did_before(self):
        before = self.table()
        self.assertEqual(before["caps"], budget.DEFAULTS)
        self.assertIsNone(before["standing"])
        for tid in (None, "T-0007"):
            self.as_task(tid)
            self.assertEqual(self.table(), before, tid)

    def test_a_stored_machine_value_is_still_what_the_readers_return(self):
        self.put_budget({"day": 22.5, "run": 4})
        profile.set_standing_autonomy("full")
        self.as_task("T-0007")
        self.assertEqual(budget.caps(), {"day": 22.5, "run": 4.0})
        self.assertEqual(profile.standing_autonomy(), "full")

    # a task layer is seen by that task's run only
    def test_a_task_layer_value_is_seen_by_that_task_and_not_by_another(self):
        L.set("task", "budget.day", 3.0, task="T-0007")
        profile.set_standing_autonomy("full")
        L.set("task", "autonomy.level", "standard", task="T-0007")
        self.as_task("T-0007")
        self.assertEqual(budget.caps(), {"day": 3.0, "run": budget.DEFAULTS["run"]}, "only the day cap is set")
        self.assertEqual(profile.standing_autonomy(), "standard")
        self.assertEqual(L.ADAPTERS["autonomy.level"].read(None), "full")
        for other in ("T-0008", None):
            self.as_task(other)
            self.assertEqual(budget.caps(), budget.DEFAULTS, other)
            self.assertEqual(profile.standing_autonomy(), "full", other)

    def test_the_task_layer_beats_the_machine_value_and_unsetting_it_gives_the_machine_value_back(self):
        self.put_budget({"day": 22.5})
        L.set("task", "budget.run", 1.5, task="T-0007")
        self.as_task("T-0007")
        self.assertEqual(budget.caps(), {"day": 22.5, "run": 1.5})
        L.unset("task", "budget.run", task="T-0007")
        self.assertEqual(budget.caps(), {"day": 22.5, "run": budget.DEFAULTS["run"]})

    def test_a_task_layer_that_cannot_be_read_leaves_the_old_read(self):
        folder = os.path.join(c.state_dir(), "config", "task")
        os.makedirs(folder)
        with open(os.path.join(folder, "T-0007.json"), "w") as f:
            f.write("{not json")
        self.as_task("T-0007")
        self.assertEqual(budget.caps(), budget.DEFAULTS, "the reader never fails on a bad layer file")
        self.assertIsNone(profile.standing_autonomy())

    def test_a_task_id_that_is_no_task_id_reads_no_layer(self):
        for bad in ("../x", "T-", "t-7", "T-7/../T-8", "", " "):
            self.as_task(bad)
            self.assertIsNone(profile.standing_autonomy())
            self.assertEqual(budget.caps(), budget.DEFAULTS)

    def test_a_value_the_reader_would_refuse_is_not_taken_from_a_layer(self):
        folder = os.path.join(c.state_dir(), "config", "task")
        os.makedirs(folder)
        with open(os.path.join(folder, "T-0007.json"), "w") as f:
            json.dump({"budget.day": -5, "autonomy.level": "chaos"}, f)  # written by hand, past the setter's checks
        self.as_task("T-0007")
        self.assertEqual(budget.caps(), budget.DEFAULTS, "a negative cap is not a cap")
        self.assertIsNone(profile.standing_autonomy(), "an unknown level is no level")

    def test_layer_cannot_raise_spending_or_grant_autonomy_and_machine_writes_stay_separate(self):
        self.put_budget({"day": 2, "run": 1})
        L.set("task", "budget.day", 10, task="T-0007")
        L.set("task", "budget.run", 0.5, task="T-0007")
        L.set("task", "autonomy.level", "full", task="T-0007")
        self.as_task("T-0007")
        self.assertEqual(budget.caps(), {"day": 2, "run": 0.5})
        self.assertIsNone(profile.standing_autonomy())
        profile.set_standing_autonomy("standard")
        self.assertEqual(profile.standing_autonomy(), "standard")
        with mock.patch.object(c, "consent_overridden", return_value=True):
            self.assertIsNone(profile.standing_autonomy())
        budget.set_caps(day=1.5)
        self.as_task(None)
        self.assertEqual(budget.caps(), {"day": 1.5, "run": 1})

    def test_task_cap_applies_to_admission_before_economy_and_job_limits(self):
        L.set("task", "budget.run", 2.0, task="T-0007")
        os.environ["SAMPO_TASK"] = "T-0007"
        with mock.patch.object(budget, "usage_high", return_value="high"), mock.patch.object(budget, "ledger", return_value=[]):
            self.assertEqual(budget.effective(admission=True)[0]["run"], 1.0)
            with self.assertRaises(budget.BudgetError):
                budget.check("fixture", 1.1, run_cap=10)
            with self.assertRaises(budget.BudgetError):
                budget.check("fixture", 0.8, run_cap=1)

    def test_malformed_task_budgets_cannot_fall_back_to_an_unguarded_paid_admission(self):
        folder = os.path.join(c.state_dir(), "config", "task")
        os.makedirs(folder, exist_ok=True)
        self.as_task("T-0007")
        for text in ("[", "[]", '{"budget.run":true}', '{"budget.run":-2}', '{"budget.day":1e999}'):
            with open(os.path.join(folder, "T-0007.json"), "w") as f:
                f.write(text)
            with self.assertRaises(budget.BudgetError):
                budget.effective(admission=True)

    def test_the_model_resolution_is_unchanged_by_a_task_layer(self):
        # routes have no key in the catalogue yet (T-10565 waits on a text type), so a layer cannot move them
        want = [None, "T-0007"]
        got = []
        for tid in want:
            self.as_task(tid)
            try:
                got.append(models.resolve("no-such-model-profile"))
            except models.ModelError as e:
                got.append(str(e))
        self.assertEqual(got[0], got[1])


if __name__ == "__main__":
    unittest.main()
