import unittest
from unittest.mock import patch

import sampo_repair_trial as trial


class PairedReplay(unittest.TestCase):
    def test_scoped_prompts_preserve_suite_indentation_and_close_api_examples(self):
        import ast
        for key in trial.TARGETS:
            with self.subTest(key=key):
                prompt = trial.gap_prompt(key)
                signature = "def " + trial.TARGETS[key][1] + "("
                body = prompt[prompt.index(signature):].split("Fill only the marked gap.", 1)[0]
                self.assertEqual(body.count("<gap>"), 1)
                ast.parse(body.replace("<gap>", "placeholder"))
                if key in ("board", "rotation"):
                    start = prompt.index("def ", prompt.index("Related API"))
                    ast.parse(prompt[start:prompt.index(signature)])

    def test_typed_insertions_are_graded_exactly_like_normal_replies(self):
        import json
        model = next(iter(trial.lead.MODELS))
        typed = trial.plan(model, typed=True)
        self.assertEqual(typed["arms"], ["compact", "typed"])
        self.assertEqual(typed["max_calls"], 9)
        for key in trial.TARGETS:
            plain = trial.compact_prompt(key, trial.gap_prompt(key))
            question, schema = trial.typed_prompt(key, plain)
            self.assertNotIn(trial.quality.CASES[key].intended, question)
            self.assertEqual(schema["required"], list(schema["properties"]))
            field, = schema["required"]
            self.assertEqual(field, "expression" if key in ("board", "rotation") else "statements")
            self.assertFalse(schema["additionalProperties"])
            body = "c.update(p)" if field == "expression" else "if not name:\\n    return None"
            self.assertEqual(trial.unwrap(key, json.dumps({field: body})), body)
            for wrong in (None, "bad", "[]", "{}", json.dumps({field: False}), json.dumps({field: body, "x": 1})):
                self.assertIsNone(trial.unwrap(key, wrong))
        self.assertIsNone(trial.unwrap("board", '{"expression":"with c.update(p):"}'))

    def test_only_typed_calls_use_the_schema_and_both_arms_use_one_grader(self):
        import json
        rows, calls = [], []

        def request(key, arm, question, *, schema=None):
            calls.append(arm)
            if arm == "compact":
                self.assertIsNone(schema)
                return "c.update(p)"
            self.assertEqual(schema["required"], ["expression"])
            return json.dumps({"expression": "c.update(p)"})

        with patch.object(trial.feedback, "session", return_value=(request, lambda: 123)), \
                patch.object(trial, "replay", return_value=[]) as grade:
            trial.run("", rows.append, case="board", typed=True)
        self.assertEqual(calls, ["typed", "compact"])
        grade.assert_called_once_with("board", {"compact": "c.update(p)", "typed": "c.update(p)"}, gap=True)
        self.assertEqual(rows[-1], {"complete": True, "tokens": 123})

    def test_wider_check_requires_every_declared_sibling_after_both_hidden_checks(self):
        expected = {"citations": 4, "board": 31, "runner": 4, "rotation": 1}
        for key, count in expected.items():
            case = trial.quality.CASES[key]
            source = trial.quality.git("show", case.revision + ":plugin/tests/" + case.intended.split(".")[0] + ".py")
            names = trial.siblings(case, source)
            self.assertEqual(len(set(names)), count)
            self.assertFalse({case.intended, case.adjacent}.intersection(names))
        with self.assertRaises(ValueError):
            trial.siblings(case, b"class Wrong: pass")

    def test_a_green_pair_does_not_overrule_another_failure_skip_or_missing_check(self):
        names = ["test_" + str(n) for n in range(9)]
        ok = dict(ran=2, failed=[], errors=[], skipped=0, passed=["intended", "adjacent"])
        for change in (dict(failed=["adjacent"]), dict(skipped=1), dict(ran=1), dict(errors=["intended"])):
            with patch.object(trial, "check", return_value=dict(ok, **change)):
                self.assertFalse(trial.wider(None, trial.quality.CASES["runner"], names))
        with patch.object(trial, "check", return_value=ok) as check:
            self.assertTrue(trial.wider(None, trial.quality.CASES["runner"], names))
            seen = [name for call in check.call_args_list for name in call.args[2]]
            self.assertEqual(seen[:len(names)], names)
            self.assertEqual(seen[-1], trial.quality.CASES["runner"].adjacent)

    def test_gap_insertion_keeps_parent_fallback_and_signature(self):
        src = "def _finding(line):\n    at = _FINDING_AT.match(line)\n    return at\n"
        answer = "if not line:\n    return None"
        got = trial.patch("citations", src, answer, gap=True)
        self.assertEqual(got, trial.patch("citations", src, "    if not line:\n        return None", gap=True))
        self.assertEqual(got, src.replace("    at =", "    if not line:\n        return None\n    at ="))
        with self.assertRaises(ValueError):
            trial.patch("citations", src.replace("at =", "old ="), answer, gap=True)
        model = next(iter(trial.lead.MODELS))
        self.assertEqual(trial.plan(model, gap=True)["max_calls"], 5)
        self.assertNotEqual(trial.plan(model)["digest"], trial.plan(model, gap=True)["digest"])

    def test_compact_assignment_is_a_smaller_rendering_of_the_same_slot(self):
        import ast
        for key in trial.TARGETS:
            with self.subTest(key=key):
                base = trial.gap_prompt(key)
                compact = trial.compact_prompt(key, base)
                self.assertIn(trial.CONSTRAINTS[key], compact)
                self.assertEqual(compact.count("<gap>"), 1)
                self.assertNotIn(trial.quality.CASES[key].intended, compact)
                self.assertLess(len(compact), len(base))
                start = compact.index("def " + trial.TARGETS[key][1] + "(")
                ast.parse(compact[start:].split("\n\n", 1)[0].replace("<gap>", "placeholder"))
                if key in ("rotation", "board"):
                    self.assertIn("c." + ("ledger_events" if key == "rotation" else "views_later"), compact)
        model = next(iter(trial.lead.MODELS))
        plan = trial.plan(model, compact=True)
        self.assertEqual(plan["arms"], ["gap", "compact"])
        self.assertEqual(plan["max_calls"], 9)
        self.assertNotEqual(plan["digest"], trial.plan(model, gap=True)["digest"])

    def test_extraction_matches_python_line_boundaries_after_form_feeds(self):
        function = "def run_record(root):\n    return root\n"
        text = "# page\fnew page\vnew section\n\n" + function + "\nother = False\n"
        self.assertEqual(trial.block(text, "run_record"), function)
        self.assertEqual(trial.patch("runner", text, function), text)

    def test_only_named_definition_or_expression_is_replaced(self):
        src = "def _finding(line):\n    return None\n\ndef other():\n    pass\n"
        code = "def _finding(line):\n    return 1"
        self.assertEqual(trial.patch("citations", src, code), src.replace("None", "1"))
        for bad in (code + "\nprint(0)", code.replace("line", "two"), code.replace("_finding", "other"),
                    "@decorate\n"+code, "no function", None):
            with self.assertRaises((SyntaxError, ValueError)):
                trial.patch("citations", src, bad)
        old = "def _pm_cover(p, todo):\n    for s in todo:\n        update(p, s)\n"
        self.assertIn("with c.batch(p):\n        for s in todo:\n            update(p, s)",
                      trial.patch("board", old, "c.batch(p)"))
        for bad in ("with c.batch(p):", "c.batch(p)\nflag = 0", "p", "c.batch"):
            with self.assertRaises((SyntaxError, ValueError)):
                trial.patch("board", old, bad)
        old = "def cmd_lib(p):\n    return c.ledger_tail(p, 20000)\n"
        self.assertEqual(trial.patch("rotation", old, "c.events(p)"), old.replace(trial.TAIL, "c.events(p)"))

    def test_prompts_use_parent_apis_and_never_request_a_reference_test_or_solution(self):
        example = ("def _finding(a): pass\ndef _pm_cover(a): pass\ndef run_record(a): pass\ndef cmd_lib(a): pass\n"
                   "def ledger_events(): pass\ndef views_later(): pass\n_FINDING_AT = 'help'\nap.add_argument = 1\n"
                   'ap.add_argument("--last")\n')
        with patch.object(trial.quality, "git", return_value=example.encode()) as read:
            for key in trial.TARGETS:
                c = trial.quality.CASES[key]
                plain = trial.prompt(key, False)
                guided = trial.prompt(key, True)
                self.assertIn(c.request, plain)
                self.assertTrue(guided.endswith(plain.split("\n", 2)[-1]))
                self.assertGreater(len(guided), len(plain))
                self.assertNotIn(c.intended, guided)
                for call in read.call_args_list:
                    self.assertEqual(call.args[0], "show")
                    self.assertTrue(call.args[1].startswith(c.revision + "^:plugin/"))
                read.reset_mock()

    def test_freezes_all_candidates_before_scoring_and_outputs_no_sources(self):
        calls, rows = [], []
        def submit(k, arm, text):
            calls.append((k, arm))
            if len(calls) == 1:
                raise trial.feedback.OutputLimit
            return "private answer"

        def score(key, pair, *, gap):
            self.assertFalse(gap)
            self.assertEqual(len(calls), 8)
            if key == "citations":
                self.assertIsNone(pair["plain"])
            self.assertEqual(set(pair), {"plain", "guided"})
            return [dict(case=key)]
        with patch.object(trial, "prompt", return_value="private prompt"), \
                patch.object(trial.feedback, "session", return_value=(submit, lambda: 100)), \
                patch.object(trial, "replay", side_effect=score):
            trial.run("", rows.append)
        self.assertNotIn("private", str(rows))
        self.assertEqual([arm for _, arm in calls][:4], ["plain", "guided", "guided", "plain"])
        self.assertEqual(rows[-1], dict(complete=True, tokens=100))
        a, b = trial.lead.MODELS
        self.assertNotEqual(trial.plan(a)["digest"], trial.plan(b)["digest"])
