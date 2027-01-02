"""T-4915: the small-model-brief skill teaches how to write a calling card's model step, or any prompt a 7-30B local model
follows. Its worked card is real: this test pulls the card's files out of the skill, loads them with callcards and runs
them with a stand-in model, so the example can't drift from the card format."""
import json
import os
import re
import sys
import unittest
from unittest import mock

from helpers import PLUGIN, SampoTestCase, read_text

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from sampo import callcards  # noqa: E402

from test_docs import frontmatter, sampo_mention_problems  # noqa: E402

SKILL = os.path.join(PLUGIN, "skills", "small-model-brief", "SKILL.md")
PROCEDURE = os.path.join(PLUGIN, "skills", "small-model-brief", "references", "procedure.md")  # T-6342: the stub keeps the core, the card is here
CORE = 3000  # the core is read first: the rest is the card and its checks

confined = unittest.skipUnless(callcards.confinement()[0], "no confinement on this machine: calls refuse")


def skill_files():
    """{file name: text} of the card the skill shows: each fenced block whose info string is `LANG FILE`."""
    text = read_text(PROCEDURE)
    return {m.group(1): m.group(2) + "\n" for m in re.finditer(r"(?ms)^```\w+ (\S+)\n(.*?)\n```$", text)}


class Shape(unittest.TestCase):
    def test_frontmatter_size_and_the_five_ideas_in_the_first_3000_characters(self):
        meta, body = frontmatter(SKILL)
        self.assertEqual(meta.get("name"), "small-model-brief")
        self.assertTrue(20 < len(meta.get("description", "")) <= 100, meta.get("description"))
        self.assertNotEqual(meta.get("disable-model-invocation"), "true", "Claude loads it itself when it writes a prompt")
        text = read_text(SKILL)
        self.assertLess(len(text), 6000)
        self.assertLess(len(text.encode()), 2600, "T-6342: the body is a stub; the card lives in references/procedure.md")
        self.assertLess(len(read_text(PROCEDURE)), 6000)
        self.assertIn("references/procedure.md", text)
        head = text[:CORE].lower()
        for word in ("one job", "schema", "example", "verifier", "retry", "escalat"):
            with self.subTest(word=word):
                self.assertIn(word, head, f"{word!r} belongs in the first {CORE} characters")
        self.assertRegex(head, r"two worked examples[^\n]*procedure\.md", "the core must say where the two examples are shown")

    def test_it_names_only_sampo_verbs_that_exist_and_the_card_files_it_shows(self):
        text = read_text(SKILL) + read_text(PROCEDURE)
        self.assertEqual(sampo_mention_problems(text), [])
        self.assertIn("`sampo card test", text)
        self.assertEqual(sorted(skill_files()), ["card.json", "check.py", "prompt.txt"])

    def test_the_retry_rules_say_what_callcards_does_and_do_not_contradict(self):
        # T-4915 review: rule 4 said one retry, rule 5 said three failed calls; callcards allows ATTEMPTS hinted calls
        n = str(callcards.ATTEMPTS)
        for path in (SKILL, PROCEDURE):
            text = read_text(path)
            with self.subTest(path=os.path.basename(path)):
                self.assertIn(f"{n} failed calls", text, "the attempt bound is the code's ATTEMPTS")
                self.assertIn("escalate", text)
                for stale in ("retry once", "one retry", "one hinted retry"):
                    self.assertTrue(stale not in text.lower(), f"{stale!r} contradicts the {n}-attempt rule")

    def test_the_shown_prompt_holds_two_worked_examples(self):
        prompt = skill_files()["prompt.txt"]
        self.assertEqual(len(re.findall(r"(?m)^Example \d", prompt)), 2, prompt)


@confined
class ExampleRuns(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.cards = os.path.join(self.tmp, "cards")
        d = os.path.join(self.cards, "pick-def")
        os.makedirs(d)
        for name, text in skill_files().items():
            with open(os.path.join(d, name), "w") as f:
                f.write(text)
        env = mock.patch.dict(os.environ, {"SAMPO_CALLCARDS": self.cards, "FOREMAN_NO_LOCAL_MODELS": "1"})
        env.start()
        self.addCleanup(env.stop)
        with open(os.path.join(self.repo, "app.py"), "w") as f:
            f.write("class Bill:\n    def total(self):\n        return 1\n\n\ndef label(x):\n    return str(x)\n")

    def say(self, *replies):
        """The stand-in for the local model: each ask answers the next reply; returns the prompts it was asked."""
        asked, it = [], iter(replies)

        def ask(card, prompt, budget=None, *, pinned=None, project=None, correction=None, sources=None):  # callcards._ask's
            self.assertGreaterEqual(budget, 1)
            self.assertIsNone(pinned)
            asked.append(prompt)
            return {"text": json.dumps(next(it)), "model": "stand-in", "usage": {"in": 1, "out": 1}}
        p = mock.patch.object(callcards, "_ask", side_effect=ask)
        p.start()
        self.addCleanup(p.stop)
        return asked

    def test_the_card_in_the_skill_loads_and_a_right_answer_comes_back_as_checked_facts(self):
        found, broken = callcards.cards(self.repo)
        self.assertEqual(broken, {})
        self.assertEqual((found["pick-def"]["kind"], found["pick-def"]["read"]), ("model", True))
        asked = self.say({"name": "Bill.total"})
        r = callcards.call("pick-def", {"path": "app.py", "description": "the bill's total"}, self.repo)
        self.assertEqual((r["status"], r["facts"]), ("facts", {"name": "Bill.total"}), r)
        self.assertEqual(len(asked), 1)
        self.assertEqual(len(re.findall(r"(?m)^Example \d", asked[0])), 2, "both worked examples reach the model")
        self.assertIn("the bill's total", asked[0])
        self.assertIn("class Bill", asked[0], "the file is shown as data")

    def test_a_wrong_name_fails_with_a_message_that_drives_one_retry(self):
        self.say({"name": "total"}, {"name": "Bill.total"})
        s = callcards.Session(self.repo)
        first = s.call("pick-def", {"path": "app.py", "description": "the bill's total"})
        self.assertEqual(first["status"], "checker_failed", first)
        self.assertIn("defines no 'total'", first["error"])
        self.assertIn("'Bill.total'", first["error"], "the verifier names what the file does hold")
        again = s.call("pick-def", {"path": "app.py", "description": "the bill's total", "hint": first["error"]})
        self.assertEqual((again["status"], again["facts"]), ("facts", {"name": "Bill.total"}), again)

    def test_a_big_file_gives_a_message_short_enough_to_be_the_retry_hint(self):
        with open(os.path.join(self.repo, "app.py"), "w") as f:
            f.write("".join(f"def function_number_{i}():\n    return {i}\n\n\n" for i in range(60)))
        self.say({"name": "nope"}, {"name": "function_number_7"})
        s = callcards.Session(self.repo)
        first = s.call("pick-def", {"path": "app.py", "description": "seven"})
        self.assertEqual(first["status"], "checker_failed", first)
        self.assertLessEqual(len(first["error"]), 400, "the message must fit the hint input")
        again = s.call("pick-def", {"path": "app.py", "description": "seven", "hint": first["error"]})
        self.assertEqual((again["status"], again["facts"]), ("facts", {"name": "function_number_7"}), again)

    def test_a_file_that_does_not_parse_gives_a_one_line_reason_not_a_traceback(self):
        with open(os.path.join(self.repo, "app.py"), "w") as f:
            f.write("def broken(:\n")
        self.say({"name": "broken"})
        r = callcards.call("pick-def", {"path": "app.py", "description": "d"}, self.repo, record=False)
        self.assertEqual(r["status"], "checker_failed", r)
        self.assertNotIn("Traceback", r["error"])
        self.assertEqual(len(r["error"].strip().splitlines()), 1, r["error"])
        self.assertIn("line 1", r["error"])

    def test_the_same_call_again_is_refused_and_closes_the_card(self):
        self.say({"name": "nope"}, {"name": "Bill.total"})
        s = callcards.Session(self.repo)
        s.call("pick-def", {"path": "app.py", "description": "d"})
        self.assertEqual(s.call("pick-def", {"path": "app.py", "description": "d"})["status"], "repeat")
        self.assertEqual(s.call("pick-def", {"path": "app.py", "description": "d", "hint": "x"})["status"], "closed")

    def test_each_hinted_retry_counts_and_the_third_failure_closes_and_escalates_once(self):
        self.say({"name": "a"}, {"name": "b"}, {"name": "c"})
        advice = []
        s = callcards.Session(self.repo, escalate=lambda r: advice.append(r) or "the frontier model's advice")
        rs, hint = [], ""
        for _ in range(3):  # each retry carries the verifier's own message, as the skill teaches
            rs.append(s.call("pick-def", {"path": "app.py", "description": "d", "hint": hint}))
            hint = rs[-1]["error"]
        rs.append(s.call("pick-def", {"path": "app.py", "description": "d", "hint": hint}))
        self.assertEqual([r["status"] for r in rs], ["checker_failed"] * 3 + ["closed"])
        self.assertEqual([r["attempt"] for r in rs[:3]], [1, 2, 3], "a hinted retry is an attempt")
        self.assertEqual(len(advice), 1)
        self.assertTrue(rs[2]["escalated"])

    def test_the_message_the_skill_quotes_is_the_one_the_checker_prints(self):
        self.say({"name": "total"})
        r = callcards.call("pick-def", {"path": "app.py", "description": "d"}, self.repo, record=False)
        self.assertEqual(r["error"], "app.py defines no 'total': it has 'Bill.total', 'Bill', 'label'")
        self.assertIn(r["error"], read_text(PROCEDURE))

    def test_a_deep_path_and_long_qualified_names_still_give_a_hint_that_fits(self):
        deep = os.path.join(*["d" * 40] * 4)
        os.makedirs(os.path.join(self.repo, deep))
        path = os.path.join(deep, "app.py")
        with open(os.path.join(self.repo, path), "w") as f:
            f.write("".join(f"class C{'x' * 90}{i}:\n    def m{'y' * 90}{i}(self):\n        return {i}\n\n\n" for i in range(8)))
        self.say({"name": "nope"}, {"name": "C" + "x" * 90 + "3"})
        s = callcards.Session(self.repo)
        first = s.call("pick-def", {"path": path, "description": "three"})
        self.assertEqual(first["status"], "checker_failed", first)
        self.assertLessEqual(len(first["error"]), 400)
        self.assertTrue(first["error"].startswith(path), "the cut keeps the front: the path and the answer")
        again = s.call("pick-def", {"path": path, "description": "three", "hint": first["error"]})
        self.assertEqual(again["status"], "facts", again)

    def test_the_real_pick_function_cases_also_pass_against_the_skills_copy_of_the_card(self):
        self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "cards", "pick-function", "tests.json")),
                        "the real card this one is cut from")
        for case in json.loads(read_text(os.path.join(PLUGIN, "cards", "pick-function", "tests.json"))):
            if case.get("expect") not in ("facts", "checker_failed"):
                continue
            with self.subTest(case=case["name"]):
                with open(os.path.join(self.repo, "app.py"), "w") as f:
                    f.write(case["files"]["app.py"])
                r = callcards.call("pick-def", case["inputs"], self.repo, inject_model=case["model_reply"], record=False)
                self.assertEqual(r["status"], case["expect"], r)


class Routing(unittest.TestCase):
    def test_three_requests_rank_it_first_and_fix_the_login_does_not(self):
        # the real router: sampo which's rank over the plugin's own skills (its loader and word scorer), not a home-made one
        from sampo import which
        found = {"skills": which.skills(os.path.join(PLUGIN, "skills"))}
        corpus = json.loads(read_text(os.path.join(os.path.dirname(__file__), "fixtures", "skill_requests.json")))
        requests = corpus.get("small-model-brief", [])
        self.assertGreaterEqual(len(requests), 3)
        for req in requests:
            with self.subTest(request=req):
                top = which.rank(req, found=found)["skills"]
                self.assertTrue(top, f"{req!r} ranks nothing")
                self.assertEqual(top[0]["name"], "small-model-brief", f"{req!r} ranks {[(x['name'], x['score']) for x in top[:3]]}")
                if len(top) > 1:
                    self.assertGreater(top[0]["score"], top[1]["score"], f"{req!r} ties {[(x['name'], x['score']) for x in top[:3]]}")
        login = [x["name"] for x in which.rank("fix the login", found=found)["skills"]]
        self.assertNotIn("small-model-brief", login, "a login fix is not a small-model brief")


if __name__ == "__main__":
    unittest.main()
