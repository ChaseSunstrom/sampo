"""T-12842 review fix: fit_output counts a CJK or emoji character as about one token (not a quarter), and when the prompt
leaves less than OUTPUT_FLOOR it sends OUTPUT_FLOOR at most, never the asked max_tokens. Pure function, no server."""
import unittest

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m


def prof(ctx):
    return {"name": "t", "context": ctx}


def msgs(text):
    return [{"role": "user", "content": text}]


class FitOutput(unittest.TestCase):
    def test_an_earlier_write_uses_room_in_both_call_formats(self):
        calls = [{"id": "one", "name": "write", "args": {"file": "calc.py", "content": "t" * 18000}}]
        history = msgs("x" * 2048) + [{"role": "assistant", "content": None, "tool_calls": calls},
                                      {"role": "tool", "tool_call_id": "one", "content": "written"}]
        for sent in (history, m.to_openai(history)):
            cap = m.fit_output({"served": 8192, "context": 32000}, sent, None, 8192)
            self.assertLessEqual(cap + 4500 + 512 + m.OUTPUT_MARGIN, 8192)
            self.assertGreater(cap, 2500, "the same input must not be counted twice")
        self.assertEqual(history[1]["tool_calls"], calls)

    def test_parallel_calls_include_every_argument_even_without_reply_text(self):
        history = [{"role": "assistant", "tool_calls": [
            {"id": str(i), "name": "edit", "args": {"new": "漢" * 1000}} for i in range(3)]}]
        cap = m.fit_output(prof(4096), history, None, 4096)
        self.assertLessEqual(cap, 4096 - 3000 - m.OUTPUT_MARGIN)
        self.assertGreater(cap, 350)

    def test_a_cjk_prompt_is_counted_about_one_token_per_char(self):
        # 240,000 CJK chars are about 240,000 tokens: the room is ~21,000, not the ~201,000 a chars/4 count leaves
        out = m.fit_output(prof(262144), msgs("漢" * 240000), None, 32000)
        self.assertEqual(out, 262144 - 240000 - max(m.OUTPUT_MARGIN, 262144 // 256))

    def test_an_ascii_prompt_is_still_counted_at_four_chars_per_token(self):
        out = m.fit_output(prof(110000), msgs("a" * 400000), None, 32000)
        self.assertEqual(out, 110000 - 100000 - m.OUTPUT_MARGIN)

    def test_a_prompt_leaving_under_the_floor_never_asks_for_the_full_max_tokens(self):
        out = m.fit_output(prof(262144), msgs("a" * (4 * 261900)), None, 32000)
        self.assertLessEqual(out, m.OUTPUT_FLOOR)

    def test_the_floor_cap_never_pushes_the_call_past_the_window(self):
        # review fix: 261,900 est + the 256 floor = 262,156 of 262,144 — the floor cap still overflowed the window
        out = m.fit_output(prof(262144), msgs("a" * (4 * 261900)), None, 32000)
        self.assertLessEqual(261900 + out, 262144, "prompt + cap must stay inside the served context")

    def test_a_small_ask_under_the_floor_is_kept_as_asked(self):
        self.assertEqual(m.fit_output(prof(262144), msgs("a" * (4 * 261900)), None, 100), 100)

    def test_a_prompt_that_fits_keeps_the_asked_max_tokens(self):
        self.assertEqual(m.fit_output(prof(32768), msgs("hi"), None, 2048), 2048)

    def test_an_unknown_context_keeps_the_asked_max_tokens(self):
        self.assertEqual(m.fit_output(prof(0), msgs("漢" * 999999), None, 32000), 32000)

    def test_a_prompt_that_alone_fills_the_window_raises_and_does_not_ask_for_one_token(self):  # T-13104
        with self.assertRaises(m.ModelError):
            m.fit_output(prof(262144), msgs("a" * (4 * 262144)), None, 32000)

    def test_a_prompt_one_token_short_of_the_window_gets_one_token_at_the_boundary(self):  # T-13104
        self.assertEqual(m.fit_output(prof(262144), msgs("a" * (4 * 262143)), None, 32000), 1)

    def test_output_room_is_zero_when_the_prompt_alone_fills_the_window(self):  # T-13104: callers' refusals still hold
        self.assertEqual(m.output_room(prof(262144), msgs("a" * (4 * 262144)), None, 32000), 0)
        self.assertEqual(m.output_room(prof(262144), msgs("hi"), None, 2048), 2048)


if __name__ == "__main__":
    unittest.main()
