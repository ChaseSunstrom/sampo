"""T-5141. Run the real Smith CLI against scripted loopback fixtures."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/models.py
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, mock

from test_code import CLOSE, FIX, M_PLAN, CodeCase, plan
from sampo import models, smith


class Purpose(CodeCase):
    def tag(self, **tags):
        path = Path(self.home, "models.json")
        conf = json.loads(path.read_text())
        for name, fields in tags.items():
            conf["profiles"][name].update(model=name, **fields)
        path.write_text(json.dumps(conf))

    def test_unnamed_run_pins_code_and_routes_plan_and_close_only_to_reasoning(self):
        wrong = self.serve("openai", name="wrong")
        actor = self.serve("openai", *FIX, name="actor")
        planner = self.serve("openai", plan(M_PLAN), CLOSE, name="planner")
        self.tag(wrong={"avoid": ["code", "reasoning"]}, actor={"purposes": ["code"]},
                 planner={"purposes": ["reasoning"]})
        ledger = Path(self.tmp, "calls.jsonl")
        self.code("fix add", env={models.CALLS_ENV: str(ledger)})
        self.assertEqual(self.task()["status"], "done")
        self.assertEqual([len(f.seen) for f in (actor, planner, wrong)], [2, 2, 0])
        journal = Path(self.task()["path"]).parents[1] / "code" / "T-0001.jsonl"
        options = json.loads(journal.read_text().splitlines()[0])["options"]
        self.assertEqual((options["routed_actor"], options["slot_model"], options["planner"]), (True, "planner", None))
        calls = [json.loads(line) for line in ledger.read_text().splitlines()]
        self.assertEqual({(x["to"], x.get("kind")) for x in calls}, {("actor", "code"), ("planner", "reasoning")})

    def test_explicit_model_and_planner_stay_pinned(self):
        wrong = self.serve("openai", name="wrong")
        actor = self.serve("openai", *FIX, name="mine")
        planner = self.serve("openai", plan(), name="plan")
        self.tag(wrong={"purposes": ["code", "reasoning"]}, mine={}, plan={})
        self.code("fix add", "--model", "mine", "--planner", "plan")
        self.assertEqual([len(f.seen) for f in (actor, planner, wrong)], [2, 1, 0])

    def test_no_actor_never_calls_a_planner_or_paid_alternative(self):
        nope = self.serve("openai", name="nope")
        paid = self.serve("openai", name="paid")
        self.tag(nope={"avoid": ["code"]}, paid={"purposes": ["code"], "price": {"in": 1}})
        result = self.code("fix add", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("profile for code", result.stdout + result.stderr)
        self.assertEqual(nope.seen + paid.seen, [])


class Resume(TestCase):
    def test_a_saved_actor_can_neither_move_to_a_paid_profile_nor_be_replaced(self):
        run = SimpleNamespace(worker=None, planner=None, model_name="mine", routed_actor=True, slot_model=None)
        prof = dict(name="mine", kind="openai", base_url="http://127.0.0.1:8100/v1", model="code", purposes=["code"])
        for change in ({"key_env": "MY_KEY"}, {"price": {"in": 1}}, {"base_url": "https://example.org"},
                       {"purposes": ["vision"]}, {"cli_fallback": True}):
            with self.subTest(change=change), mock.patch.object(models, "_config", return_value=(
                    None, {"mine": dict(prof, **change), "other": dict(prof, name="other")})):
                with self.assertRaises(models.ModelError):
                    smith.choose_profile(run, None)

    def test_saved_reasoner_stays_pinned_and_must_still_be_safe(self):
        run = SimpleNamespace(worker=None, planner=None, model_name="actor", routed_actor=True, saved_slot="old")
        prof = dict(name="actor", kind="openai", base_url="http://127.0.0.1:8100/v1", model="code")
        conf = {"actor": prof, "other": dict(prof, name="other", purposes=["reasoning"]), "old": dict(prof, name="old")}
        with mock.patch.object(models, "_config", return_value=(None, conf)):
            self.assertEqual(smith.choose_profile(run, None), prof)
            self.assertEqual(run.slot_model["name"], "old")
            conf["old"]["avoid"] = ["reasoning"]
            with self.assertRaisesRegex(models.ModelError, "reasoning"):
                smith.choose_profile(run, None)

    def test_an_already_planned_small_task_needs_no_separate_reasoner(self):
        run = SimpleNamespace(worker=None, planner=None, model_name=None, plan={"tier": "S"}, slot_model=None)
        prof = dict(name="actor", kind="openai", base_url="http://127.0.0.1:8100/v1", model="code", purposes=["code"])
        with mock.patch.object(models, "_config", return_value=(None, {"actor": prof})):
            self.assertEqual(smith.choose_profile(run, None), prof)
            self.assertIsNone(run.slot_model)
        for option, args in (("tools", {"tools": [{}]}), ("structured", {"schema": {"type": "object"}})):
            with self.assertRaisesRegex(models.ModelError, option):
                models.complete(dict(prof, avoid=[option]), [], purpose="code", **args)
