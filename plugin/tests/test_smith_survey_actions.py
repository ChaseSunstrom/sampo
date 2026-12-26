"""T-9206: a survey or a question's answer is told only the actions it can take. Exam s8-063 (jarvis): 10 of 12 goal runs
had their first survey action refused ("this run answers a question and changes nothing"): the survey's system prompt
named every action, `run` included, and the model ran `ls -la`. The guard was right; the prompt was wrong. A change run
still names them all, and a measure still names run."""
import unittest

from test_code import plan
from test_smith_look import FIRST, MUL_STEPS, TWO, Goal, reply

from sampo import smith

CHANGES = ("edit", "write", "unprovable")


class ReadOnlyActions(unittest.TestCase):
    def test_a_read_only_prompt_names_no_action_the_guard_refuses(self):
        p = smith.act_prompt(read_only=True)
        for action in ("run",) + CHANGES:
            self.assertNotIn(f'{action} {{', p, f"{action} is refused in a survey, so it is not named")
        for action in ("read", "search", "done"):
            self.assertIn(f'{action} {{', p)

    def test_a_read_only_text_hint_names_no_refused_action(self):
        p = smith.act_prompt(read_only=True)
        for action in ("run", "unprovable", "edit", "write"):
            self.assertNotIn(f'"action": "{action}"', p + smith.TEXT_ACTIONS_READ_ONLY)

    def test_a_measure_names_run_and_still_no_change(self):
        p = smith.act_prompt(read_only=True, measuring=True)
        self.assertIn('run {', p)
        for action in CHANGES:
            self.assertNotIn(f'{action} {{', p)

    def test_a_change_run_names_every_action_as_before(self):
        p = smith.act_prompt(read_only=False)
        self.assertEqual(p, smith.ACT_PROMPT)
        for action in ("read", "search", "edit", "write", "run", "unprovable", "done"):
            self.assertIn(f'{action} {{', p)


class WrapUpTold(unittest.TestCase):  # T-14896: a wrap-up round offers done alone, and its prompt says so
    def test_the_wrap_up_prompt_names_done_and_no_other_action(self):
        sent = [{"role": "system", "content": smith.act_prompt(read_only=True, measuring=True) + "\nlib and skill notes"},
                {"role": "user", "content": "Nothing else can be read."}]
        out = smith._done_only(sent)
        text = out[0]["content"]
        for action in ("read", "search", "run", "edit", "write", "unprovable", "card", "skill", "lib"):
            self.assertNotIn(f'{action} {{', text)
            self.assertNotIn(f'"action": "{action}"', text)
        self.assertIn('"action": "done"', text)
        self.assertEqual(out[1], sent[1])
        self.assertIn("read {", sent[0]["content"])  # the stored prompt is not changed


class SurveyTold(Goal):
    def test_the_survey_request_is_told_read_search_and_done_only(self):
        """The survey's own request (the one whose user turn opens 'Before any plan, survey') carries the read-only list."""
        f, r = self.run_goal(plan(TWO), *FIRST, reply(), *MUL_STEPS)
        surveys = [b for b in f.seen if "Before any plan, survey" in str(b["messages"][-1].get("content", ""))
                   or any("Before any plan, survey" in str(m.get("content", "")) for m in b["messages"])]
        self.assertTrue(surveys, "the survey asked the model")
        system = str(surveys[0]["messages"][0]["content"])
        self.assertNotIn('run {"cmd"}', system, "a survey is never told it may run a command")
        self.assertNotIn('edit {"file"', system)
        self.assertIn('read {"path"', system)
