"""T-5070 and T-4380. Exercise the actual Smith action loop with scripted blank completions."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/localruns.py
from collections import Counter
import unittest
from unittest import mock

import helpers  # noqa: F401 - sets up plugin/lib
from sampo import keeper, smith


class EmptyReply(unittest.TestCase):
    def blank_turns(self, tools, turns):
        phase = "edit"
        original = [{"role": "user", "content": "Check the example"}]
        run = mock.Mock(done=set(), msgs={phase: original}, read_only=False, reason=None, tid="T-0001",
                        turns=0, turn_base=0, max_steps=turns, ends=None, carries=0, stop_why="", count=Counter(),
                        root="/")  # no lane: a lane is offered no routines (T-3923)
        run.sight.side_effect = lambda name, msgs, profile: msgs
        run.shrunk.side_effect = lambda profile, msgs: (msgs, False)  # T-6123
        run.mode.return_value = ""
        run.reason_kw.return_value = ({}, 256)
        run.lib_on.return_value = run.skills_all.return_value = run.offered.return_value = False
        run.carry_on.return_value = False
        run._turn_mail.return_value = ("", [])
        blanks = [{"text": text, "stop": "end", "tool_calls": [], "usage": {}} for text in ("", "  \n")]
        with mock.patch.object(keeper, "code_tick"), mock.patch.object(smith, "with_macros", side_effect=lambda t, *_: t), \
                mock.patch.object(smith, "complete_retrying", side_effect=blanks) as send:
            with self.assertRaisesRegex(smith.CodeError, "used all .* turns"):
                smith.Run.phase(run, phase, {"tools": tools}, "")
        self.assertEqual((send.call_count, run.usage.call_count, run.check_cap.call_count), (turns,) * 3)
        self.assertEqual(run.count["cut_replies"], turns)
        run.step.assert_not_called()
        run.add.assert_not_called()
        self.assertEqual(original, [{"role": "user", "content": "Check the example"}])
        return send.call_args

    def test_native_tools_retry_with_the_offered_tools(self):
        second = self.blank_turns(True, 2)
        self.assertIn("call one tool", second.args[2][-1]["content"])
        self.assertEqual(second.kwargs["tools"], smith.TOOLS)

    def test_text_retry_requests_json_and_an_exhausted_budget_never_retries(self):
        second = self.blank_turns(False, 2)
        self.assertIn("single JSON object", second.args[2][-1]["content"])
        self.assertIsNone(second.kwargs["tools"])
        self.blank_turns(False, 1)
