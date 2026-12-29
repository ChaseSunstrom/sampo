"""T-3160: fm code offers its task the calling cards that fit it, as a native tool and as a JSON action; a card call
runs through the card runner (schema, confinement, checker) and fm code's own guard, and the model reads its result."""
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

from test_callcards import Base as CardBase, confined
from test_code import CLOSE, CodeCase, call, journal_text, plan, text_action

GUARD = {"path": "calc.py", "function": "add", "param": "a", "value": "0"}
NONE_BUG = "import calc\ncalc.add(None, 3)\nprint('ok')\n"  # T-3181: the first failure is the None, a TypeError
SLOT = {"text": json.dumps({"param": "a"})}  # the one open slot of py-none-guard: which parameter may be None


def card(name, inputs):  # test_code's call() takes the action's name as its own first argument
    return {"calls": [("card", {"name": name, "inputs": inputs})]}


def card_text(name, inputs):
    return {"text": "I'll do this:\n" + json.dumps({"action": "card", "name": name, "inputs": inputs})}


class ExampleCalls(CardBase):
    """T-5654: only a completed card test can supply an example. Rendering never runs card code."""

    def note(self):
        from sampo import callcards, smith
        run = smith.Run(types.SimpleNamespace(), self.repo, self.tmp)
        run.request = "uppercase the text file a.txt"
        run.emit = mock.Mock()
        with mock.patch.object(callcards, "run_tests", side_effect=AssertionError("hidden test run")), \
                mock.patch.object(callcards, "_spawn", side_effect=AssertionError("hidden card execution")):
            return run.cards_note({"tools": True})

    @confined
    def test_example_call_first_passing_case_one_per_card_no_other_lines_change(self):
        from sampo import callcards
        names = ("shout", "whisper")
        for name in names:
            path = f"{name}.txt"
            self.card(name, tests=[{"inputs": {"path": "missing.txt"}},
                                   {"files": {path: "ok"}, "inputs": {"path": path}, "after": {path: "OK"}}])
        cold = self.note()
        self.assertIn("shout (changes files)", cold)
        self.assertNotIn("example:", cold)
        for name in names:
            results = callcards.run_tests(callcards.cards(self.repo)[0][name])
            self.assertTrue(results[0][1])
            self.assertFalse(results[1][1])
        warm = self.note()
        for name in names:
            example = '\n    example: {"path":"' + name + '.txt"}'
            self.assertEqual(warm.count(example), 1, warm)
            warm = warm.replace(example, "")
        self.assertEqual(warm, cold)

    def _checked_card(self, name, cases):
        from sampo import callcards
        self.card(name, tests=cases)
        cd = callcards.cards(self.repo)[0][name]
        answers = [callcards._result(name, case.get("expect", "applied")) for case in cases]
        with mock.patch.object(callcards, "call", side_effect=answers):
            self.assertFalse(any(why for _, why in callcards.run_tests(cd)))
        return cd

    def test_example_call_first_pass_decides_even_a_refusal_empty_or_long_case(self):
        from sampo import callcards
        short = {"inputs": {"path": "a.txt"}}
        self._checked_card("refused", [{"expect": "bad_input", "inputs": {"path": "gone"}}, short])
        self._checked_card("empty", [{"inputs": {}}, short])
        self._checked_card("long", [{"inputs": {"path": "a" * 109}}, short])  # 120 after JSON framing
        self._checked_card("brief", [{"inputs": {"path": "a" * 108}}])
        lines = [line.strip() for line in self.note().splitlines() if "example:" in line]
        self.assertEqual(lines, ['example: {"path":"' + "a" * 108 + '"}'])
        self.assertNotIn("example", callcards.pick("uppercase the text file a.txt", root=self.repo)["cards"][0])

    def test_example_call_stale_tests_or_checker_and_corrupt_evidence_are_ignored(self):
        from sampo import callcards
        case = {"inputs": {"path": "a.txt"}}
        cd = self._checked_card("shout", [case])
        self.assertIn('example: {"path":"a.txt"}', self.note())
        with open(os.path.join(cd["dir"], "tests.json"), "w") as f:
            json.dump([{"inputs": {"path": "new.txt"}}], f)
        self.assertNotIn("example:", self.note())
        with open(os.path.join(cd["dir"], "tests.json"), "w") as f:
            json.dump([case], f)
        self.assertIn('example: {"path":"a.txt"}', self.note())
        with open(callcards._example_path(cd)) as f:
            proof = f.read()
        self.assertNotIn("a.txt", proof)
        with open(callcards._example_path(cd), "w") as f:
            f.write("{")
        self.assertNotIn("example:", self.note())
        with open(callcards._example_path(cd), "w") as f:
            f.write(proof)
        with open(os.path.join(cd["dir"], "check.py"), "a") as f:
            f.write("\n# changed\n")
        self.assertNotIn("example:", self.note())

    def test_example_call_private_inputs_and_unreadable_private_terms_are_omitted(self):
        from sampo import core as c
        self._checked_card("shout", [{"inputs": {"path": "privateword.txt"}}])
        terms = os.path.join(c.state_dir(), c.PRIVATE_TERMS)
        c.write_atomic(terms, '["privateword"]')
        self.assertNotIn("example:", self.note())
        c.write_atomic(terms, "{")
        self.assertNotIn("example:", self.note())

    def test_example_call_mutation_tests_and_unwritable_evidence_never_launch_fallback_tests(self):
        from sampo import callcards
        self.card("shout", tests=[{"inputs": {"path": "a.txt"}}])
        cd = callcards.cards(self.repo)[0]["shout"]
        with mock.patch.object(callcards, "call", return_value=callcards._result("shout", "applied")):
            callcards.run_tests(cd, deadline=float("inf"))
            self.assertNotIn("example:", self.note())
            with mock.patch.object(callcards.c, "write_atomic", side_effect=OSError("full")):
                self.assertEqual(callcards.run_tests(cd), [("case 1", [])])
        self.assertNotIn("example:", self.note())


@confined
class Cards(CodeCase):
    def test_a_native_card_call_changes_the_file_and_the_model_reads_its_diff(self):
        f = self.serve("openai", plan(), card("py-none-guard", GUARD),
                       call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="adds"), CLOSE)
        r = self.code("make calc.add add, and return early if the parameter a is None", "--model", "fake",
                      check=False)
        self.assertIn("    if a is None:\n        return 0\n    return a + b", self.calc(), r.stdout + r.stderr)
        tools = [t["function"]["name"] for t in f.seen[1]["tools"]]
        self.assertIn("card", tools)
        self.assertIn("py-none-guard", f.said(1), "the card is offered by name")
        self.assertIn("card py-none-guard: applied", f.said(2))
        self.assertIn("+    if a is None:", f.said(2), "the model reads the diff")
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)

    def test_the_json_action_path_calls_a_read_card(self):
        f = self.serve("openai", plan(), card_text("py-outline", {"path": "calc.py"}),
                       text_action("edit", file="calc.py", old="a - b", new="a + b"),
                       text_action("done", summary="adds"), CLOSE, tools=False)
        # T-8287: the ranker drops stop-words and weighs rare ones, so the request says what the card's facts are
        # (`sampo card why-not` scores this 0.355 against the 0.15 floor)
        r = self.code("outline calc.py: list its functions, classes and decorators, then make calc.add add instead of "
                      "subtract", "--model", "fake", check=False)
        self.assertIn('\\"action\\": \\"card\\"', f.said(1), "the text form is taught")
        self.assertIn("py-outline", f.said(1))
        self.assertIn("card py-outline: facts", f.said(2))
        self.assertIn("return a + b", self.calc(), r.stdout + r.stderr)

    def test_a_card_not_offered_or_misspelt_is_named(self):
        f = self.serve("openai", plan(), card("py-none-gaurd", GUARD),
                       call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="adds"), CLOSE)
        self.code("make calc.add add, and return early if the parameter a is None", "--model", "fake", check=False)
        self.assertIn("did you mean 'py-none-guard'", f.said(2))
        self.assertNotIn("if a is None", self.calc())

    def test_an_unknown_action_lists_card_among_the_actions(self):
        f = self.serve("openai", plan(), call("call_card", card="py-none-guard"),
                       call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="adds"), CLOSE)
        self.code("make calc.add add, and return early if the parameter a is None", "--model", "fake", check=False)
        self.assertIn("no action 'call_card'; the actions are read, search, edit, write, run, done and card",
                      f.said(2))

    def test_cards_off_offers_none(self):
        f = self.serve("openai", plan(), call("edit", file="calc.py", old="a - b", new="a + b"),
                       call("done", summary="adds"), CLOSE)
        self.code("make calc.add add, and return early if the parameter a is None", "--model", "fake",
                  env={"SAMPO_CARDS": "off"}, check=False)
        self.assertNotIn("card", [t["function"]["name"] for t in f.seen[1]["tools"]])
        self.assertNotIn("py-none-guard", f.said(1))

    def test_a_model_step_card_and_a_chain_of_it_are_called_like_any_card(self):  # T-4837
        pick = {"text": json.dumps({"name": "add"})}  # the card's own local-model call: the fake server answers it next
        wrong = {"text": json.dumps({"name": "plus"})}
        f = self.serve("openai", plan(), card("pick-function", {"path": "calc.py", "description": "adds two numbers"}),
                       pick, card("locate-function", {"path": "calc.py", "description": "adds two numbers"}), pick,
                       card("locate-function", {"path": "calc.py", "description": "sums two values"}), wrong,
                       call("done", summary="calc.add (calc.py line 1) subtracts"))
        self.code("locate the function in calc.py that adds two numbers, and which lines it spans", "--model", "fake",
                  check=False)  # T-8287: scores 0.209 against the 0.15 floor (`sampo card why-not`)
        self.assertIn("locate-function (reads)", f.said(1), "a chain card is offered by name like any card")
        self.assertIn("card pick-function: facts", f.said(3), "a model-step card returns its checked answer")
        self.assertIn('\\"name\\": \\"add\\"', f.said(3))
        self.assertIn("card locate-function: facts", f.said(5), "a chain runs its steps and returns the last one's facts")
        self.assertIn('\\"end_line\\": 2', f.said(5))
        self.assertIn("step 1 (pick-function)", f.said(7), "a step the checker refuses is named")  # requests 2, 4, 6 are the model steps
        self.assertEqual(self.calc(), "def add(a, b):\n    return a - b\n")

    def test_a_question_runs_read_cards_only(self):
        judged = {"text": json.dumps({"wants_change": False, "why": "it asks what the code does"})}  # T-4284: no --ask
        f = self.serve("openai", {"text": json.dumps({"answer": "it subtracts"})}, judged,
                       card("py-outline", {"path": "calc.py"}), card("py-none-guard", GUARD),
                       call("done", summary="calc.add (calc.py line 1) subtracts"))
        r = self.code("outline calc.py: what does calc.add do?", "--model", "fake", "--json")
        self.assertIn("card py-outline: facts", f.said(3), r.stdout)
        notes = [json.loads(ln) for ln in r.stdout.splitlines() if '"cards"' in ln and ln.startswith("{")]
        self.assertIn("py-outline", notes[0]["cards"], "the run says what it was offered (the card bench reads it)")
        self.assertIn("refused", f.said(4))
        self.assertNotIn("py-none-guard", json.dumps(f.seen[2]["tools"]), "a write card isn't offered to a question")
        self.assertEqual(self.calc(), "def add(a, b):\n    return a - b\n")


@confined
class Harness(CodeCase):  # T-3181: the harness runs the read cards before turn 1, and applies a fix card a failure matches
    def code(self, *args, env=None, **kw):  # the harness is opt-in (SAMPO_CARDS=on) until a pilot proves it
        return super().code(*args, env={"SAMPO_CARDS": "on", **(env or {})}, **kw)

    def seed_none_bug(self, test=NONE_BUG, calc=None):
        for name, body in (("test_calc.py", test), ("calc.py", calc)):
            if body:
                with open(os.path.join(self.repo, name), "w") as f:
                    f.write(body)

    def test_multiline_failure_keeps_the_location_next_to_the_first_line(self):
        self.seed_none_bug('raise AssertionError("bad sum\\nsecond line of detail")\n')
        f = self.serve("openai", plan(), call("done", summary="looked"), CLOSE)
        self.code("make calc.add add", "--model", "fake", check=False)
        prompt = f.said(1)
        self.assertIn("AssertionError: bad sum at test_calc.py:1", prompt)
        self.assertIn("second line of detail", prompt)  # the full error remains in the facts

    def test_read_cards_run_before_turn_one_and_their_facts_reach_the_prompt(self):
        f = self.serve("openai", plan(), call("done", summary="looked"), CLOSE)  # the seeded assertion: no fix card
        self.code("make calc.add add, and return early if the parameter a is None", "--model", "fake", check=False)
        self.assertIn("card failing-frame: facts", f.said(1), "the first turn already has the failing frame")
        self.assertIn("AssertionError: -1 at test_calc.py:2", f.said(1), "the frame's summary, with its numbered lines, is in the prompt")
        self.assertIn("assert calc.add(2, 3) == 5", f.said(1), "the frame's code line is in the prompt")
        s = f.said(1)  # the frame names only the test file here: its outline is run and its facts are in the prompt
        self.assertIn("card py-outline: facts", s, "the outline of each file the frame names is run too")
        self.assertIn("symbols", s[s.index("card py-outline: facts"):], "the outline's facts reach the prompt")
        self.assertNotIn("response_format", json.dumps(f.seen), "no fix card matched, so no slot was asked")
        self.assertIn("return a - b", self.calc())

    def test_a_matched_fix_card_is_applied_and_the_model_fills_one_schema_slot(self):
        self.seed_none_bug()
        f = self.serve("openai", plan(), SLOT, call("done", summary="guarded"), CLOSE)
        r = self.code("make calc.add handle None", "--model", "fake", check=False)
        self.assertIn("    if a is None:\n        return None\n    return a - b\n", self.calc(), r.stdout + r.stderr)
        schema = f.seen[1]["response_format"]["json_schema"]["schema"]
        self.assertEqual(sorted(schema["properties"]), ["param"], "the model fills the card's one open slot")
        self.assertEqual(schema["properties"]["param"]["enum"], ["a", "b"], "and only a parameter of the function")
        self.assertIn('"harness"', journal_text(self), "the journal records the harness step, so a resume replays it")
        self.assertIn("card py-none-guard: applied", f.said(2), "the step's first turn reads what the harness did")
        self.assertIn("def add(a, b)", f.said(2), "the frame's file was outlined too: the function the fix went into is listed")
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)

    def test_a_slot_answer_outside_the_schema_changes_nothing_and_the_run_goes_on(self):
        self.seed_none_bug()
        f = self.serve("openai", plan(), {"text": json.dumps({"param": "c"})}, call("done", summary="looked"), CLOSE)
        r = self.code("make calc.add handle None", "--model", "fake", check=False)
        self.assertEqual(self.calc(), "def add(a, b):\n    return a - b\n", r.stdout + r.stderr)
        self.assertIn("do step 1", f.said(2), "the run still reaches its first step")

    def test_a_failure_no_fix_card_matches_asks_no_slot(self):
        f = self.serve("openai", plan(), call("done", summary="looked"), CLOSE)
        self.code("make calc.add add, and return early if the parameter a is None", "--model", "fake", check=False)
        self.assertNotIn("response_format", json.dumps(f.seen))
        self.assertIn("return a - b", self.calc())

    def test_cards_off_runs_no_harness_step(self):
        self.seed_none_bug()
        f = self.serve("openai", plan(), call("done", summary="looked"), CLOSE)
        self.code("make calc.add handle None", "--model", "fake", env={"SAMPO_CARDS": "off"}, check=False)
        self.assertNotIn("response_format", json.dumps(f.seen))
        self.assertNotIn("card failing-frame", f.said(1))
        self.assertIn("return a - b", self.calc())

    def test_a_fix_that_leaves_the_verify_red_is_reverted_and_the_log_says_so(self):
        self.seed_none_bug("import calc\ncalc.add(None, 3)\nassert calc.add(2, 3) == 5\nprint('ok')\n")
        f = self.serve("openai", plan(), SLOT, call("done", summary="looked"), CLOSE)
        r = self.code("make calc.add handle None", "--model", "fake", check=False)
        self.assertEqual(self.calc(), "def add(a, b):\n    return a - b\n", r.stdout + r.stderr)
        self.assertIn("reverted", f.said(2), "the first turn is told the fix was undone")
        self.assertIn("TypeError", f.said(2), "and its baseline is the failure from before the fix")
        self.assertIn("reverted", journal_text(self))

    def test_a_method_is_fixed_by_its_dotted_name_not_a_same_named_module_function(self):
        self.seed_none_bug("import calc\ncalc.Calc().add(None, 3)\nprint('ok')\n",
                           "def add(a, b):\n    return a - b\n\n\nclass Calc:\n    def add(self, a, b):\n"
                           "        return a - b\n")
        # T-4388: two functions are a whole a review could read, so the request's kind is judged first (one named change)
        named = {"text": json.dumps({"wants_change": True, "whole": False, "find_fix": False, "why": "one named change"})}
        self.serve("openai", named, plan(), SLOT, call("done", summary="guarded"), CLOSE)
        r = self.code("make Calc.add handle None", "--model", "fake", check=False)
        self.assertEqual(self.calc(), "def add(a, b):\n    return a - b\n\n\nclass Calc:\n    def add(self, a, b):\n"
                         "        if a is None:\n            return None\n        return a - b\n", r.stdout + r.stderr)

    def test_a_failure_in_a_test_file_is_never_fixed_there(self):
        body = "import calc\n\n\ndef helper(x):\n    return x - 1\n\n\nhelper(None)\nprint('ok')\n"
        self.seed_none_bug(body)
        f = self.serve("openai", plan(), call("done", summary="looked"), CLOSE)
        self.code("make calc.add handle None", "--model", "fake", check=False)
        with open(os.path.join(self.repo, "test_calc.py")) as g:
            self.assertEqual(g.read(), body)
        self.assertNotIn("card py-none-guard: applied", f.said(1))

    def test_a_passing_verify_runs_no_harness(self):
        with open(os.path.join(self.repo, "calc.py"), "w") as g:
            g.write("def add(a, b):\n    return a + b\n")
        f = self.serve("openai", plan(), call("done", summary="nothing to do"), CLOSE)
        r = self.code("make calc.add add", "--model", "fake", check=False)
        self.assertNotIn("card failing-frame", json.dumps(f.seen), r.stdout + r.stderr)
        self.assertNotIn("response_format", json.dumps(f.seen))

    def test_no_model_means_no_slot_is_asked_and_nothing_is_changed(self):
        self.seed_none_bug()
        bin_ = os.path.join(self.tmp, "bin")
        os.makedirs(bin_)
        with open(os.path.join(bin_, "noop"), "w") as g:
            g.write("#!/bin/sh\nexit 0\n")
        os.chmod(os.path.join(bin_, "noop"), 0o755)
        r = self.code("FIX: make calc.add handle None", "--worker", "noop {prompt}", "--verify", "python3 test_calc.py",
                      "--no-commit", env={"PATH": bin_ + os.pathsep + os.environ["PATH"]}, check=False)
        self.assertNotIn("AttributeError", r.stdout + r.stderr)
        self.assertEqual(self.calc(), "def add(a, b):\n    return a - b\n")
        self.assertIn("no model", journal_text(self))


@confined
class HarnessOff(CodeCase):  # T-3181: the pilot is "not proven", so a default run (no SAMPO_CARDS=on) has no harness step
    def test_a_default_run_runs_no_harness(self):
        with open(os.path.join(self.repo, "test_calc.py"), "w") as f:
            f.write(NONE_BUG)
        f = self.serve("openai", plan(), call("done", summary="looked"), CLOSE)
        self.code("make calc.add handle None", "--model", "fake", env={"SAMPO_CARDS": "", "FOREMAN_CARDS": ""},
                  check=False)
        self.assertNotIn("response_format", json.dumps(f.seen))
        self.assertNotIn("card failing-frame", f.said(1))
        self.assertNotIn('"harness"', journal_text(self))
        self.assertIn("return a - b", self.calc())


class Dispatch(CodeCase):  # T-4837: what a card call does to the run around it
    def run_object(self, session):
        import types
        from sampo import smith
        run = smith.Run(types.SimpleNamespace(), self.repo, self.tmp)
        run.emit = lambda *a, **k: None
        run.cards_session = types.SimpleNamespace(call=session)
        return run

    def test_a_card_that_raises_is_one_error_line_and_the_run_goes_on(self):
        def boom(name, inputs):
            raise RuntimeError("the card layer broke")
        res, finished = self.run_object(boom).act("card", {"name": "pick-function", "inputs": {}})
        self.assertTrue(res.startswith("error: "), res)
        self.assertIn("the card layer broke", res)
        self.assertIn("failed inside the runner", res)
        self.assertIn("RuntimeError", res)
        self.assertRegex(res, r"(?i)files may have changed.*re-read", "the model is told to look before redoing an edit")
        self.assertFalse(finished)

    def test_a_deeply_nested_card_reply_that_escaped_as_recursion_error_is_the_same_error_line(self):
        def deep(name, inputs):
            raise RecursionError("maximum recursion depth exceeded")
        run = self.run_object(deep)
        res, finished = run.act("card", {"name": "pick-function", "inputs": {}})
        self.assertIn("failed inside the runner (RecursionError", res)
        self.assertFalse(finished)
        again, _ = run.act("card", {"name": "pick-function", "inputs": {}})  # and the run takes the next action
        self.assertTrue(again.startswith("error: "), again)

    def test_an_applied_write_is_recorded_before_the_card_s_tokens_are_charged(self):
        from sampo import callcards, smith
        r = callcards._result("pick-function", "applied", changed=["a.txt"], usage={"in": 1, "out": 1})
        run = self.run_object(lambda name, inputs: r)
        seen = []
        run.after = lambda tool, ti, to: seen.append(ti["file_path"])

        def over(*a, **k):
            raise smith.CodeError("the cap is reached")
        run.usage = over
        with self.assertRaises(smith.CodeError):
            run.act("card", {"name": "pick-function", "inputs": {}})
        self.assertEqual(seen, [os.path.join(self.repo, "a.txt")], "the write that landed was recorded before the cap ended the run")

    def test_the_budget_cap_still_ends_the_run_through_a_card_call(self):
        from sampo import smith

        def capped(name, inputs):
            raise smith.CodeError("the cap is reached")
        with self.assertRaises(smith.CodeError):
            self.run_object(capped).act("card", {"name": "pick-function", "inputs": {}})

    def test_a_spent_cap_when_a_card_closes_stops_the_run_with_the_cap_s_own_message(self):
        # T-4860: the card's escalation asks the adviser, whose first act is the cap check: its CodeError is the run's
        # stop, not swallowed as "no advice" to surface later from some other call
        import types
        from unittest import mock
        from sampo import callcards, smith
        run = smith.Run(types.SimpleNamespace(), self.repo, self.tmp)
        run.emit = lambda *a, **k: None
        run.max_usd, run.usd, run.tid, run.request = 1.0, 2.5, None, "fix add"
        failed = lambda name, inputs, root, **kw: callcards._result(name, "checker_failed", error="still red")
        with mock.patch.object(run, "aide", return_value={"kind": "openai"}), \
                mock.patch.object(callcards, "call", failed), \
                mock.patch.object(callcards, "cards", return_value=({}, [])):
            s = run.session()
            for i in range(callcards.ATTEMPTS - 1):
                self.assertEqual(s.call("pick-function", {"try": i})["status"], "checker_failed")
            with self.assertRaisesRegex(smith.CodeError, r"spent \$2\.50 of its \$1 cap .* before card was done"):
                s.call("pick-function", {"try": "last"})

    def test_a_model_cards_tokens_are_charged_to_the_run_even_when_its_answer_failed(self):
        from sampo import callcards
        good = callcards._result("pick-function", "facts", facts={"name": "add"}, usage={"in": 10, "out": 5}, model="m")
        bad = callcards._result("pick-function", "generator_failed", error="no JSON", usage={"in": 7, "out": 3})
        run = self.run_object(lambda name, inputs: good)
        run.act("card", {"name": "pick-function", "inputs": {}})
        self.assertEqual(run.tokens, [10, 5])
        run.cards_session.call = lambda name, inputs: bad
        run.act("card", {"name": "pick-function", "inputs": {}})
        self.assertEqual(run.tokens, [17, 8], "a failed model answer cost tokens too")
        run.cards_session.call = lambda name, inputs: callcards._result("measure", "facts", facts=1)
        run.act("card", {"name": "measure", "inputs": {}})
        self.assertEqual(run.tokens, [17, 8], "a card that asked no model costs none")


class Skips(unittest.TestCase):
    def test_a_test_file_or_the_verify_target_is_off_limits_to_a_fix(self):
        from sampo import smith
        failed = [(1, "python3 check_calc.py", "")]
        for rel in ("test_calc.py", "tests/helpers.py", "calc_test.py", "conftest.py", "check_calc.py"):
            self.assertTrue(smith._off_limits(rel, failed), rel)
        self.assertFalse(smith._off_limits("calc.py", failed))

    def test_a_methods_name_is_dotted_with_its_class(self):
        from sampo import smith
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "m.py"), "w") as g:
                g.write("def add(a):\n    return a\n\n\nclass K:\n    def add(self, a):\n        return a\n"
                        "\n    def outer(self):\n        def inner(a):\n            return a\n")
            for line, want in ((2, "add"), (7, "K.add"), (11, "K.outer.inner")):
                self.assertEqual(smith._enclosing(d, "m.py", line)[1], want)
            self.assertEqual(smith._enclosing(d, "m.py", 5), (None, None))


class Portable(unittest.TestCase):
    """T-3238: on macOS (no Landlock) every test that runs a card for real must skip, not fail: CI was red on main."""

    def test_card_tests_skip_where_calls_cannot_be_confined(self):
        here = os.path.dirname(os.path.abspath(__file__))
        boot = ("import sys\nsys.path[:0] = [sys.argv[1], sys.argv[2]]\nfrom sampo import landlock\n"
                "landlock.available = lambda: (False, 'Landlock is Linux only (this is Darwin)')\nimport unittest\n"
                "unittest.main(module=None, argv=['unittest', 'test_callcards', 'test_smith_cards.Cards', "
                "'test_smith_cards.Harness', 'test_smith_cards.HarnessOff'])\n")
        r = subprocess.run([sys.executable, "-c", boot, os.path.join(here, "..", "lib"), here], cwd=here,
                           capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])
        self.assertIn("skipped=", r.stderr)


class FirstOffer(unittest.TestCase):
    """T-14502. Inspect Smith's first system message, before any model or card can run."""

    def setUp(self):
        from sampo import callcards, smith
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.run_ = smith.Run(types.SimpleNamespace(), tmp.name, tmp.name)
        self.run_.request = "fix the calculation"
        self.run_.emit = mock.Mock()
        self.read = dict(name="outline", read=True, purpose="inspect a file", inputs={})
        self.write = dict(name="repair", read=False, purpose="fix a file", inputs={})
        self.enterContext(mock.patch.object(callcards.c, "state_dir", return_value=tmp.name))
        self.enabled = self.enterContext(mock.patch.object(callcards, "enabled", return_value=True))
        self.real_pick = callcards.pick
        self.pick = self.enterContext(mock.patch.object(callcards, "pick", return_value={"cards": [self.read, self.write]}))
        self.path = callcards.offers_path()
        for target, methods in ((smith, ("selfstate_block", "variant_note", "user_note")),
                                (self.run_, ("small_playbook", "lib_note", "skills_note", "spec_note"))):
            for method in methods:
                self.enterContext(mock.patch.object(target, method, return_value=""))

    def rows(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path) as f:
            return [(row["site"], row["card"]) for row in map(json.loads, f)]

    def prompt(self, name, *, tools=True):
        # Stop at the following user message, after the system message has been accepted.
        with mock.patch.object(self.run_, "add", side_effect=[None, StopIteration]) as add, self.assertRaises(StopIteration):
            self.run_.phase(name, {"tools": tools}, "request")
        self.assertEqual(add.call_args_list[0].args[1]["role"], "system")
        return add.call_args_list[0].args[1]["content"]

    def test_an_empty_measurement_pick_is_retried_with_the_first_real_plan_title(self):
        run = self.run_
        run.read_only = run.measuring = True
        self.pick.side_effect = lambda text, **kw: {"cards": [self.read] if "outline" in text else []}
        self.assertNotIn("outline (reads)", self.prompt("measure"))
        self.assertFalse(self.rows())
        run.read_only = run.measuring = False
        run.plan = {"title": "outline the calculation"}
        self.assertIn("outline (reads)", self.prompt("step:1"))
        self.assertIn("outline (reads)", self.prompt("step:2"))
        self.assertEqual(self.pick.call_count, 2)
        self.assertFalse(self.pick.call_args_list[0].kwargs["file_miss"])
        self.assertTrue(self.pick.call_args_list[1].kwargs["file_miss"])
        self.assertEqual(self.rows(), [("smith", "outline")])

    def test_a_frozen_empty_deck_is_never_replaced_when_the_title_arrives(self):
        run = self.run_
        run.read_only = run.measuring = True
        self.pick.return_value = {"cards": []}
        self.prompt("measure")
        run.read_only = run.measuring = False
        run.cards_offer = []  # the container benchmark explicitly disables local cards
        run.plan = {"title": "outline"}
        self.assertNotIn("outline (reads)", self.prompt("step:1"))
        self.pick.assert_called_once()
        self.assertFalse(self.rows())

    def test_writes_cannot_crowd_all_reads_out_of_measurement(self):
        from sampo import callcards
        run = self.run_
        run.read_only = run.measuring = True
        writes = [dict(self.write, name=f"repair-{i}") for i in range(5)]
        reads = [dict(self.read, name=f"outline-{i}") for i in range(6)]
        # One ranked deck for both phases. The measurement must never offer a write.
        def ranked(text, k=5, root=None):
            return [(0.8, c) for c in (writes + reads)[:k]]
        with mock.patch.object(callcards, "rank", side_effect=ranked) as rank, \
                mock.patch.object(callcards, "_held_back", return_value=set()), \
                mock.patch.object(callcards, "cards", return_value=({}, {})), \
                mock.patch.object(callcards, "example_call", return_value="") as example:
            self.pick.side_effect = self.real_pick
            self.assertEqual([c["name"] for c in run.offered()], [c["name"] for c in reads[:5]])
            self.prompt("measure")
            self.assertEqual(self.rows(), [("smith", c["name"]) for c in reads[:5]])
            run.read_only = run.measuring = False
            run.plan = {"title": "repair the calculation"}
            self.assertEqual([c["name"] for c in run.offered()], [c["name"] for c in writes])
            self.prompt("step:1")
            rank.assert_called_once()
            self.assertEqual(example.call_count, 10)
        self.assertEqual(len(self.rows()), 10)

    def test_only_shown_cards_are_counted_once_when_the_read_only_phase_ends(self):
        run = self.run_
        run.read_only = run.measuring = True
        self.assertEqual(run.offered(), [self.read])
        self.assertFalse(self.rows(), "looking up tools is not a delivered offer")
        prompt = self.prompt("measure")
        self.assertIn("outline (reads)", prompt)
        self.assertNotIn("repair (changes files)", prompt)
        self.assertEqual(self.rows(), [("smith", "outline")])
        self.assertEqual(run.emit.call_args.kwargs["cards"], ["outline"])
        run.read_only = run.measuring = False
        run.plan = {"title": "repair the calculation"}
        self.assertIn("repair (changes files)", self.prompt("step:1"))
        self.prompt("step:2")
        self.assertEqual(self.rows(), [("smith", "outline"), ("smith", "repair")])
        self.pick.assert_called_once()

    def test_no_offers_for_a_frozen_deck_disabled_cards_or_unwritten_prompt(self):
        run = self.run_
        run.cards_offer = []
        run.plan = {"title": "outline"}
        self.assertNotIn("outline (reads)", self.prompt("frozen"))
        run.cards_offer = None
        self.enabled.return_value = False
        self.assertNotIn("outline (reads)", self.prompt("off"))
        self.pick.assert_not_called()
        run.cards_offer = None
        self.enabled.return_value = True
        with mock.patch.object(run, "add", side_effect=OSError("full")), self.assertRaises(OSError):
            run.phase("step:1", {"tools": False}, "request")
        self.assertFalse(self.rows())

    def test_json_action_first_turn_records_one_real_row_and_no_unrelated_names(self):
        run = self.run_
        run.plan = {"title": "outline the calculation"}
        self.pick.return_value = {"cards": [self.read]}
        note = self.prompt("step:1", tools=False)
        self.assertIn('"action": "card"', note)
        self.assertIn("outline (reads)", note)
        self.assertEqual(self.rows(), [("smith", "outline")])

    def test_a_failed_offer_log_cannot_block_work(self):
        run = self.run_
        run.plan = {"title": "outline the calculation"}
        with mock.patch("sampo.callcards.record_offers", side_effect=OSError("log full")):
            self.assertIn("outline (reads)", self.prompt("step:1"))
        self.assertFalse(self.rows())

    def test_a_genuine_miss_has_a_diagnostic_but_never_an_offer_row(self):
        run = self.run_
        run.plan = {"title": "out of scope"}
        self.pick.return_value = {"cards": []}
        self.prompt("step:1")
        self.assertEqual(run.emit.call_args.kwargs["cards"], [])
        self.assertIn("none fits", run.emit.call_args.args[1])
        self.assertFalse(self.rows())
