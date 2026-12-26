"""T-4380: scripted replies exercise both native tool calls and JSON actions. An unfinished
action consumes its turn without becoming an example on the next request."""
# map-links: plugin/lib/sampo/smith.py
import json
import os
import unittest

from helpers import read_text  # (puts plugin/lib on the import path)
from sampo import smith
from test_code import CodeCase, call, plan, text_action

CUT = {"text": '{"action": "read", "path": "calc.p'}  # what the exam's runs hold: 4 to 16 tokens, then the end
CUT_2 = {"text": '{"action":'}
EDIT = text_action("edit", file="calc.py", old="a - b", new="a + b")
DONE = text_action("done", summary="calc.add adds now")
BROKE = "ended before the action was complete"


def turns(f, i):
    return f.seen[i]["messages"]


class BrokeOff(unittest.TestCase):
    def test_an_incomplete_envelope_cannot_supply_a_nested_edit_or_vote(self):
        reply = {"text": '{"state":{"action":"edit","file":"calc.py","old":"a - b","new":"a + b"}'}
        self.assertTrue(smith.broke_off(reply["text"]))
        self.assertIsNone(smith.vote_key(reply))
        self.assertEqual(smith._edits(reply), [])
        full = {"text": '{"action":"edit","file":"calc.py","old":"a - b","new":"a + b"}'}
        self.assertTrue(smith._edits(full))
        self.assertIsNotNone(smith.vote_key(full))

    def test_cut_an_object_never_closed_an_open_string_an_open_fence_and_an_empty_reply_broke_off(self):
        for text in ('{"action": "read", "path": "app.rs', '{"action":', '{"action": "run",', '```json\n{"action": "read"',
                     "```json", "", "  \n", 'I will read it:\n{"action": "edit", "file": "a.py", "old": "x}", "new": "{',
                     # review: a cut that happens to end on a brace, inside a string
                     '{"action": "write", "file": "a.json", "content": "{}', '{"action": "edit", "file": "a.c", "old": "  }'):
            self.assertTrue(smith.broke_off(text), text)

    def test_cut_prose_a_whole_object_and_braces_inside_a_string_did_not_break_off(self):
        for text in ("I will read the file first.", '{"action": "read", "path": "calc.py"}', '{"note": "no action"}',
                     '{"action": "edit", "file": "a.c", "old": "if (x) {", "new": "if (y) {"}',
                     'Here:\n```json\n{"action": "done", "summary": "a \\" quote and a }"}\n```',
                     # written to its end with a quote left unescaped: bad JSON the model has to see, not a cut reply
                     '{"action": "write", "file": "a.py", "content": "print("hi {")"}',
                     '```json\n{"action": "write", "file": "a.py", "content": "print("hi {")"}\n```'):
            self.assertFalse(smith.broke_off(text), text)


class CutReply(CodeCase):
    def go(self, *script):
        f = self.serve("openai", plan(), *script, tools=False)
        r = self.code("make calc.add add instead of subtract", "--model", "fake", "--no-commit", "--json", check=False)
        return f, r

    def journal(self):
        path = os.path.join(os.path.dirname(os.path.dirname(self.task()["path"])), "code", "T-0001.jsonl")
        return [json.loads(line) for line in read_text(path).splitlines()]

    def test_a_cut_reply_is_not_kept_and_the_next_request_says_one_broke_off(self):
        f, r = self.go(CUT, EDIT, DONE)
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)
        self.assertIn("return a + b", self.calc())
        asked, again = turns(f, 1), turns(f, 2)  # the request the cut reply answered, and the one after it
        self.assertEqual([t["role"] for t in again], [t["role"] for t in asked], "no turn was added for the cut reply")
        self.assertNotIn("calc.p\"", json.dumps([t for t in again if t["role"] == "assistant"]))
        self.assertNotIn("No action found", json.dumps(again))
        self.assertIn(f"Your last reply {BROKE}, so nothing ran. Send one whole action as a single JSON object.",
                      again[-1]["content"])
        self.assertTrue(again[-1]["content"].startswith(asked[-1]["content"][:200]), "the note joins the last user turn")

    def test_a_streak_of_cut_replies_is_counted_and_the_note_goes_after_a_whole_action(self):
        f, r = self.go(CUT, CUT_2, EDIT, DONE)
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)
        self.assertIn(f"Your last reply {BROKE}", turns(f, 2)[-1]["content"])
        self.assertIn(f"Your last 2 replies {BROKE}", turns(f, 3)[-1]["content"])
        after = json.dumps(turns(f, 4))  # the edit ran: its result is the last turn, and no note rides it
        self.assertIn("Result of edit", after)
        self.assertNotIn(BROKE, after)
        self.assertEqual([t for t in turns(f, 4) if t["role"] == "assistant" and t["content"] in (CUT["text"], CUT_2["text"])],
                         [], "neither cut reply is in the conversation")

    def test_a_cut_reply_of_a_model_with_tools_is_not_kept_and_is_told_to_call_one_tool(self):
        # review: a profile with native tools that answers in text, cut: the tool result before it stays the last turn
        f = self.serve("openai", plan(), call("read", path="calc.py"), CUT,
                       call("edit", file="calc.py", old="a - b", new="a + b"), call("done", summary="adds now"))
        r = self.code("make calc.add add instead of subtract", "--model", "fake", "--no-commit", "--json", check=False)
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)
        asked, again = turns(f, 2), turns(f, 3)
        self.assertEqual([t["role"] for t in again][:len(asked)], [t["role"] for t in asked])
        self.assertEqual(again[len(asked):], [{"role": "user", "content": f"Your last reply {BROKE}, so nothing ran. "
                                                                           "Send one whole action: call one tool."}],
                         "after a tool result the note is its own user turn, and the cut text is nowhere")
        self.assertNotIn(BROKE, json.dumps(turns(f, 4)))

    def test_a_reply_of_prose_with_no_action_keeps_its_turn_and_the_no_action_answer(self):
        f, r = self.go({"text": "I will look at the file first."}, EDIT, DONE)
        self.assertEqual(self.task()["status"], "done", r.stdout + r.stderr)
        again = turns(f, 2)
        self.assertIn({"role": "assistant", "content": "I will look at the file first."}, again)
        self.assertIn("No action found.", again[-1]["content"])
        self.assertNotIn(BROKE, json.dumps(again))

    def test_retries_spend_the_existing_turn_budget_and_store_no_partial_action(self):
        fragment = "do_not_replay_incomplete_fragment"
        cut = {"text": '{"action":"read","path":"' + fragment}
        f = self.serve("openai", plan(), cut, cut, cut, cut, EDIT, DONE, tools=False)
        r = self.code("make calc.add add instead of subtract", "--model", "fake", "--max-steps", "3",
                      "--no-commit", "--json", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertLessEqual(len(f.seen), 4, r.stdout + r.stderr)
        self.assertIn("return a - b", self.calc())
        self.assertNotIn(fragment, json.dumps(f.seen))
        self.assertNotIn(fragment, json.dumps(self.journal()))
        self.assertNotIn(fragment, r.stdout)
        self.assertEqual(sum(e.get("kind") == "cut_reply" for e in self.journal()), len(f.seen) - 1)

    def test_the_journal_has_a_line_per_cut_reply_and_the_stats_count_them(self):
        f, r = self.go(CUT, CUT_2, EDIT, DONE)
        cuts = [e for e in self.journal() if e.get("kind") == "cut_reply"]
        self.assertEqual([e["n"] for e in cuts], [1, 2])
        self.assertEqual(cuts[0]["chars"], len(CUT["text"]))
        stats = [json.loads(line) for line in r.stdout.splitlines() if line.startswith("{")]
        stats = [e for e in stats if e.get("event") == "stats"]
        self.assertEqual(stats[0]["cut_replies"], 2, r.stdout)
