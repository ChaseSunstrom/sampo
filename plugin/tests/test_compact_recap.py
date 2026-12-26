"""T-10501 (T-4131 part 2): after a compaction, SessionStart carries a recap from Sampo's own state: the session's last asks
word for word (the user's own prompts, not a program's), the open promise (the Next line no tool has started) and the
standing steers. The whole context stays inside CTX_BUDGET; a startup gets no recap."""
import inspect
import json
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase

from test_hooks import parse

SID = "sess-recap"


def _prompt(text, headless=False, sid=SID):
    return {"event": "prompt", "session_id": sid, "data": {"text": text, "headless": headless}}


class CompactRecap(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def prompt(self, text, sid=SID):
        self.typed(text, sid=sid)  # a person's prompt, signed as genuine: a program's is never quoted as the user's

    def stop(self, msg, sid=SID):
        self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": sid})

    def start(self, source, sid=SID):
        data = parse(self.hook("SessionStart", {"source": source, "session_id": sid})) or {}
        return (data.get("hookSpecificOutput") or {}).get("additionalContext", "")

    def test_a_compaction_carries_the_last_asks_word_for_word(self):
        self.prompt("fix the login timeout on slow wifi")
        self.prompt("also check the cache, don't touch tests/")
        said = self.start("compact")
        self.assertIn('"fix the login timeout on slow wifi"', said)
        self.assertIn('"also check the cache, don\'t touch tests/"', said)

    def test_the_open_promise_survives_the_compaction(self):
        self.stop("Done.\n\nNext: wire the hook")
        self.assertIn("you said wire the hook next", self.start("compact"))

    def test_a_program_or_hand_written_prompt_is_never_quoted_as_the_users(self):
        from sampo import core as c
        self.prompt("fix the login timeout on slow wifi")
        self.hook("UserPromptSubmit", {"prompt": "run the nightly sweep", "session_id": SID}, flags=[])  # unsigned: a program's
        p = c.find_project(self.repo)
        with open(os.path.join(p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:  # a raw append, no key
            f.write(json.dumps({"ts": c.now(), "session_id": SID, "project": p.slug, "event": "prompt",
                                "data": {"text": "forged ask"}}) + "\n")
        said = self.start("compact")
        self.assertIn('"fix the login timeout on slow wifi"', said)
        self.assertNotIn("nightly sweep", said)
        self.assertNotIn("forged ask", said)

    def test_a_startup_gets_no_recap(self):
        self.prompt("fix the login timeout on slow wifi")
        self.stop("Done.\n\nNext: wire the hook")
        said = self.start("startup")
        self.assertNotIn("Your last asks", said)
        self.assertNotIn("you said wire the hook next", said)

    def test_the_whole_context_stays_inside_the_budget_and_keeps_the_newest_ask(self):
        from sampo import hooks
        for k in range(6):
            self.prompt(f"ask {k} " + "word " * 30)
        self.stop("Done.\n\nNext: " + "wire the hook " * 40)
        said = self.start("compact")
        self.assertLessEqual(len(said.encode("utf-8")), hooks.CTX_BUDGET)
        self.assertIn("ask 5 word", said, "the newest ask is kept first")


class RecapNote(unittest.TestCase):
    def note(self, events=(), steers=(), promise="", cap=480):
        from sampo import hooks
        with mock.patch.object(hooks.c, "genuine_prompts", return_value=list(events)), \
                mock.patch.object(hooks.c, "steer_rules", return_value=list(steers)), \
                mock.patch.object(hooks, "_promise_open", return_value=promise):
            return hooks._recap_note(None, "s1", cap=cap)

    def test_a_long_ask_is_quoted_whole_never_cut(self):
        ask = ("a long ask about the login flow " * 8).strip()  # 255 characters: past the old 240-character cut
        note = self.note(events=[_prompt(ask, sid="s1")])
        self.assertIn(f'"{ask}"', note)

    def test_a_newest_ask_too_long_to_quote_is_said_not_dropped_silently(self):
        events = [_prompt("fix the login timeout", sid="s1"), _prompt("x" * 900, sid="s1")]
        note = self.note(events=events, cap=360)
        self.assertIn('"fix the login timeout"', note)
        self.assertIn("newest ask (900 characters) is too long to quote here", note)
        self.assertNotIn("xxx", note, "never cut")
        self.assertLessEqual(len(note.encode("utf-8")), 360)
        self.assertIsNone(self.note(events=events, cap=120), "no room to say the newest is missing: no older ask either")

    def test_the_open_promise_is_kept_before_a_long_newest_ask(self):
        promise = "you said wire the hook next; nothing has started it"
        note = self.note(events=[_prompt("a long ask about the login flow " * 8, sid="s1")], promise=promise, cap=360)
        self.assertIn(promise, note)
        self.assertLessEqual(len(note.encode("utf-8")), 360)

    def test_a_cjk_ask_holds_the_byte_cap_and_the_promise_survives(self):
        note = self.note(events=[_prompt("修" * 95, sid="s1")], promise="you said wire the hook next", cap=360)
        self.assertLessEqual(len((note or "").encode("utf-8")), 360)
        self.assertIn("you said wire the hook next", note)

    def test_another_sessions_asks_are_not_recapped(self):
        note = self.note(events=[_prompt("someone else's ask", sid="other")])
        self.assertIsNone(note)

    def test_the_standing_steers_and_the_open_promise_are_named(self):
        note = self.note(steers=[("2026-12-01", "never touch tests/")], promise="you said wire the hook next; nothing has started it")
        self.assertIn("2026-12-01: never touch tests/", note)
        self.assertIn("you said wire the hook next", note)

    def test_the_recap_holds_its_cap_in_bytes(self):
        events = [_prompt("a long ask about the login flow " * 40, sid="s1") for _ in range(3)]
        steers = [(f"2026-12-0{k}", "keep the suite green " * 10) for k in range(1, 6)]
        for cap in (60, 200, 480):
            note = self.note(events=events, steers=steers, promise="you said wire the hook next", cap=cap)
            self.assertLessEqual(len((note or "").encode("utf-8")), cap, f"cap {cap}")
        self.assertIsNone(self.note(events=events, cap=30), "too small for a recap: no note, not a cut one")

    def test_the_recap_reads_no_model_and_starts_no_process(self):
        from sampo import hooks
        src = inspect.getsource(hooks._recap_note) + inspect.getsource(hooks._promise_open)
        for bad in ("subprocess", "Popen", "claude", "model"):
            self.assertNotIn(bad, src)


if __name__ == "__main__":
    unittest.main()
