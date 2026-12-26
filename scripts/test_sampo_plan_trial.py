import contextlib
import io
import json
from unittest import TestCase, mock

import sampo_plan_trial as plan


class Planner(TestCase):
    def setUp(self):
        self.model = next(iter(plan.lead.MODELS))
        self.row = ("fixture", "short prompt", ["src", "test", "extra"], {"src"}, "test")

    def test_history_scores_only_parent_files_and_does_not_call_a_model(self):
        test = "plugin/tests/test_ledger.py"
        src = "plugin/lib/sampo/factory/store.py"
        first, second = "a" * 40, "b" * 40
        rows = "".join(f"@{rev}\n{src}\n{test}\n" for rev in (first, second))
        with mock.patch.object(plan.scope, "git", side_effect=[rows, f"{src}\n{test}", test]) as git, \
                mock.patch.object(plan.serve, "_plan_test_uses", return_value=("missing", src)) as rank, \
                mock.patch.object(plan, "run") as infer:
            group = plan.import_history()["nested"]
        rank.assert_called_once_with(str(plan.scope.ROOT), first + "^", test)
        self.assertEqual(git.call_args.args[3], second + "^")
        self.assertEqual(group, dict(sampled=2, new_file=1, cases=1, hints=1, first=1, first_two=1))
        infer.assert_not_called()

    def test_unlisted_names_and_missing_tests_cannot_pass(self):
        def check(names):
            return plan.grade(json.dumps(dict(scope=names)), *self.row[2:])
        self.assertTrue(check(["src", "test"])["exact"])
        self.assertEqual(check(["src", "test", "extra"])["extra"], 1)
        for bad in ([], ["src"], ["src", "test", "new"], ["src", "test", {}], ["src", "test"]*4, "src"):
            self.assertFalse(check(bad)["both"])

    def test_preview_requires_same_cases_and_makes_no_requests(self):
        self.assertNotEqual(plan.preview(self.model, [self.row]), plan.preview(self.model, []))
        with mock.patch.object(plan, "cases", return_value=[self.row]), mock.patch.object(plan, "run") as run, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            plan.main(["--model", self.model])
            with self.assertRaises(SystemExit):
                plan.main(["--model", self.model, "--execute", "wrong"])
            run.assert_not_called()

    def test_focused_trial_is_separate_from_both_other_comparisons(self):
        plans = [plan.preview(self.model, [self.row], **opts) for opts in ({}, {"contract": True}, {"focused": True})]
        self.assertEqual(len({p["digest"] for p in plans}), 3)
        self.assertEqual(plans[2]["arm"], "focused")
        with self.assertRaises(ValueError):
            plan.preview(self.model, [], True, focused=True)

    def test_constrained_selector_only_sees_the_displayed_choices(self):
        model = self.model
        rows = [self.row]
        self.assertNotEqual(plan.preview(model, rows, focused=True)["digest"],
                            plan.preview(model, rows, constrained=True)["digest"])
        calls = []

        def request(method, body=None):
            if method == "tags":
                return {"models": [{"name": model, "digest": plan.lead.MODELS[model]}]}
            calls.append(body)
            names = [*body["format"]["properties"]["scope"]["items"]["enum"]][:2] if "format" in body else []
            return dict(message={"content": json.dumps({"scope": names})}, prompt_eval_count=4, eval_count=3,
                        done_reason="stop")

        seen = []
        with mock.patch.object(plan.lead, "request", side_effect=request), \
                mock.patch.object(plan.lead, "capacity", return_value=dict(gpu=15000, ram=30000,
                                  cpu_pressure=0, memory_pressure=0)), \
                mock.patch.object(plan.lead, "resident", side_effect=[set(), set()] + [{model}] * 5):
            plan.run(model, rows, seen.append, constrained=True)
        self.assertNotIn("format", calls[1])
        self.assertEqual(calls[2]["format"]["properties"]["scope"]["items"]["enum"], self.row[2])
        self.assertTrue(seen[2]["both"])
        self.assertEqual(seen[-1]["tokens"], 21)

    def test_other_resident_prevents_load(self):
        with mock.patch.object(plan.lead, "resident", return_value={"other"}), mock.patch.object(plan.lead, "request") as call:
            with self.assertRaisesRegex(RuntimeError, "in use"):
                plan.run(self.model, [self.row], self.fail)
            call.assert_not_called()

    def test_full_plan_assessment_separates_parser_filter_and_contract(self):
        candidate = dict(interpretation="Reading 1: list the active queue. Reading 2: include archived tasks.",
                         approach=("1) use what exists: filter the index. fails if: it lags. "
                                   "2) do less: reuse the view. fails if: it includes archived work. "
                                   "3) rebuild the list. likely outcome: slower startup. Choice 1 (81%): fast."),
                         criteria=["the queue lists open tasks :: python3 plugin/tests/run.py test_queue"],
                         steps=["Edit the queue filter"], risks="Revert if closed tasks return.",
                         scope=["src.py", "test.py"], functions=["src.py::queue"])

        def grade(**kw):
            return plan.contract_grade(json.dumps(dict(candidate, **kw)), ["src.py", "test.py"], {"src.py"}, "test.py")

        self.assertTrue(grade()["content"])
        self.assertTrue(grade()["joint"])
        self.assertFalse(grade(criteria=["the queue works"])["content"])
        self.assertFalse(grade(approach="just do it")["content"])
        for field in ("risks", "steps", "criteria", "approach", "interpretation", "functions"):
            with self.subTest(field=field):
                result = grade(**{field: plan.serve.DIRECT_PLAN_EXAMPLE[field]})
                self.assertTrue(result["parsed"])
                self.assertFalse(result["content"])
                self.assertFalse(result["joint"])
        wrong = grade(scope=["src.py", "invented.py", "test.py"])
        self.assertTrue(wrong["filtered"])
        self.assertFalse(wrong["joint"])
        self.assertEqual(wrong["unlisted"], 1)
        self.assertFalse(grade(functions=["invented.py::name"])["content"])
        self.assertFalse(plan.contract_grade("no plan", [], {"src"}, "t")["parsed"])

    def test_contract_example_is_valid_json_and_preserves_the_rules(self):
        parsed = json.loads(plan.EXAMPLE.split("\n")[-1])
        self.assertEqual(set(parsed), {"interpretation", "approach", "steps", "criteria", "scope", "functions", "risks"})
        self.assertIn("do less", parsed["approach"])
        self.assertIn("use what exists", parsed["approach"])
        self.assertIn("::", parsed["criteria"][0])

    def test_single_named_test_is_resolved_from_the_prompt_not_the_scorer(self):
        test = "plugin/tests/test_code.py"
        names = ["plugin/lib/sampo/one.py", test, "plugin/lib/sampo/two.py", "plugin/tests/test_other.py"]
        prompt = "Keep test_code.Fix.test_one passing.\nFiles:\n" + "\n".join(names)
        packed, paths, match = plan.owner_menu(prompt, names)
        self.assertEqual(match, test)
        self.assertEqual(paths, [names[0], names[2]])
        self.assertIn("1 plugin/lib/sampo/one.py", packed)
        self.assertEqual(json.loads(plan.owner_scope('{"edit":[2]}', paths, match)), {"scope": [names[2], test]})
        for text in ('{}', '{"edit":[]}', '{"edit":[0]}', '{"edit":[99]}', '{"edit":[true]}',
                     '{"edit":[1,1]}', '{"edit":["2"]}', '{"edit":[1],"scope":["new"]}'):
            self.assertEqual(plan.owner_scope(text, paths, match), "")
        for prefix in ("No module named", "Both test_code and test_other"):
            self.assertIsNone(plan.owner_menu(prefix + "\nFiles:\n" + "\n".join(names), names))

    def test_owner_preview_commits_to_an_independent_arm(self):
        info = plan.preview(self.model, [self.row], owners=True)
        self.assertEqual(info["arm"], "owners")
        self.assertNotEqual(info["digest"], plan.preview(self.model, [self.row], constrained=True)["digest"])
        with self.assertRaises(ValueError):
            plan.preview(self.model, [self.row], focused=True, owners=True)

    def test_no_model_comparison_uses_the_request_method_and_parent_paths_only(self):
        names = ["plugin/tests/test_record.py", "plugin/lib/sampo/visible.py", "plugin/lib/sampo/also.py"]
        row = ("fixture", "test_record.Writer.test_write\nFiles:\n" + "\n".join(names), names, {names[2]}, names[0])
        with mock.patch.object(plan.scope, "git", return_value="123"), \
                mock.patch.dict(plan.scope.CASES, {"fixture": mock.Mock(revision="abc")}), \
                mock.patch.object(plan.serve, "_plan_test_uses", return_value=["not-in-menu", names[1]]) as read, \
                mock.patch.object(plan.lead, "request") as network:
            records = list(plan.import_baseline([row]))
        self.assertEqual([r["arm"] for r in records], ["module", "method"])
        self.assertFalse(any(r["both"] for r in records))
        self.assertEqual([r["extra"] for r in records], [1, 1])
        self.assertEqual(read.call_args_list[-1].args[1:], ("123", names[0], ("Writer", "test_write")))
        network.assert_not_called()
