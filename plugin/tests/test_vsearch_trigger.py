"""T-5144: paired local search defaults and actual early candidate selection without any service."""
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import helpers  # noqa: F401  adds plugin/lib
from sampo import callcards, landlock, smith, vsearch

LOCAL = dict(name="small", kind="openai", base_url="http://127.0.0.1:12345")


def grade(arm, closed_ids, **changes):
    ids = [str(i) for i in range(12)]
    return dict(dict(run="s30-001", agent="smith-s" + arm, search=arm, seed=4, model="small", thinking="off",
                     ids="0123456789ab", gen=3, split="all", answered={"holdout": ids},
                     closed={"holdout": [str(i) for i in closed_ids]}, holdout={"scenarios": len(ids), "errors": 0},
                     ungraded=[]), **changes)


def proof(n=6):
    return [grade("1", []), grade("auto", range(n))]


class Default(unittest.TestCase):
    def pick(self, lines):
        return vsearch.default_on(lines, "small", thinking="off", planner=None, small=False)[0]

    def test_significance_uses_untied_held_out_pairs(self):
        with mock.patch.object(callcards, "sign_test", wraps=callcards.sign_test) as sign:
            self.assertTrue(self.pick([grade("1", [0, 1]), grade("auto", range(8))]))
            sign.assert_called_once_with(6, 0)
        self.assertFalse(self.pick(proof(5)))
        self.assertFalse(self.pick([grade("1", range(10)), grade("auto", [0])]))
        self.assertFalse(self.pick(proof() + [grade("auto", [])]), "a regrade replaces its earlier win")
        with mock.patch.object(callcards, "sign_test", return_value=0.05):
            self.assertFalse(self.pick(proof()))

    def test_replayed_mismatched_or_incomplete_grades_cannot_enable_draws(self):
        for delta in (dict(model="other"), dict(thinking="native"), dict(planner="different"), dict(gen=4),
                      dict(small=True), dict(ids="fedcba987654"), dict(ungraded=["cut"]), dict(run="s31-001"),
                      dict(request="different"), dict(seed=2), dict(answered={"holdout": ["1"]}),
                      dict(holdout={"scenarios": 12, "errors": 1}), dict(closed={"holdout": ["0"] * 7})):
            self.assertFalse(self.pick([grade("1", []), grade("auto", range(7), **delta)]), delta)
        self.assertFalse(self.pick(proof(1) * 20))

    def test_local_default_is_explained_and_does_not_override_explicit_or_remote(self):
        run = SimpleNamespace(worker=False, vote=None, read_only=False, search_n=None, reason="off", small=False,
                              planner=None, emit=mock.Mock())
        with mock.patch.object(smith.core, "tail_jsonl", return_value=proof(5)) as read:
            smith.search_default(run, SimpleNamespace(dir="/fixture"), LOCAL)
            self.assertIsNone(run.search_n)
            self.assertIn("off", run.emit.call_args.args[1])
            read.return_value = proof()
            for prof in (dict(LOCAL, price=[1, 2]), dict(LOCAL, base_url="https://example.invalid")):
                smith.search_default(run, SimpleNamespace(dir="/fixture"), prof)
                self.assertIsNone(run.search_n)
            run.search_n = 1
            smith.search_default(run, SimpleNamespace(dir="/fixture"), LOCAL)
            self.assertEqual(run.search_n, 1)
            run.search_n = None
            smith.search_default(run, SimpleNamespace(dir="/fixture"), LOCAL)
            self.assertEqual(run.search_n, "auto")


class EarlyStep(unittest.TestCase):
    def search(self, turns, red=False, green=False, profile=LOCAL):
        with tempfile.TemporaryDirectory() as root:
            run = SimpleNamespace(plan={"steps": ["change calc", "finish"], "criteria": [{"verify": "python3 test_calc.py"}]},
                                  red=red, green={"check"} if green else set(), explored=0, budget=lambda: 8,
                                  turns=turns + 3, turn_base=3, max_steps=10, read_only=False, worker=False,
                                  waived={}, root=root, search_n="auto", auto_search_for="small", search_spent=0.0,
                                  cap=100, ends=None, max_usd=None, deadline=None, check_secs=None, usage=mock.Mock(),
                                  guard=lambda *a: "", env=lambda: {}, search_apply=lambda *a: "", emit=mock.Mock(), log=mock.Mock())
            def edit(value):
                return {"text": "", "stop": "tool", "tool_calls": [{"name": "edit",
                        "args": {"file": "calc.py", "old": "a", "new": value}}]}
            with mock.patch.object(smith, "worker_confinement", return_value=(True, "")), \
                    mock.patch.object(landlock, "prepare", return_value=None), mock.patch.object(smith, "_repair_capacity", return_value=True), \
                    mock.patch.object(smith, "complete_retrying", return_value=edit("green")) as fake, \
                    mock.patch.object(smith, "run_bounded", side_effect=[(1, ""), (0, "")]) as check:
                got = smith.Run.search_turn(run, "step:1", profile, [], [], {}, 100, edit("red"))
            return got["tool_calls"][0]["args"]["new"], fake.call_count, check.call_count

    def test_failed_plan_check_rescues_a_step_without_its_own_verify(self):
        self.assertEqual(self.search(2, red=True), ("green", 1, 2))

    def test_turn_budget_since_resume_not_look_budget(self):
        self.assertEqual(self.search(4), ("red", 0, 0))
        self.assertEqual(self.search(5), ("green", 1, 2))
        self.assertEqual(self.search(5, green=True), ("red", 0, 0))

    def test_escalation_or_exhaustion_cannot_inherit_default_draws(self):
        self.assertEqual(self.search(6, red=True, profile=dict(LOCAL, price=[1, 2])), ("red", 0, 0))
        self.assertEqual(self.search(6, red=True, profile=dict(LOCAL, name="other")), ("red", 0, 0))
        self.assertEqual(self.search(10, red=True), ("red", 0, 0))
