"""T-10498 (T-4131 part 1): the session promise ledger. The Stop hook records a reply's closing "Next: X" line in a small
per-session file; the next UserPromptSubmit says "you said X next" while no tool has run since, once per reply."""
import glob
import json
import os

from helpers import ForemanTestCase

from test_hooks import parse

SID = "sess-promise"


class PromiseLedger(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def stop(self, msg, sid=SID):
        return self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": msg, "session_id": sid})

    def prompt(self, text="and then?", sid=SID):
        proc = self.hook("UserPromptSubmit", {"prompt": text, "session_id": sid})
        data = parse(proc) or {}
        return (data.get("hookSpecificOutput") or {}).get("additionalContext", "")

    def tool(self, sid=SID, ok=True):
        self.hook("PostToolUse" if ok else "PostToolUseFailure",
                  {"tool_name": "Read", "tool_input": {"file_path": "README.md"}, "tool_response": "", "session_id": sid})

    def files(self):
        return glob.glob(os.path.join(self.home, "state", "sessions", "*.promise"))

    def test_a_closing_next_line_is_recorded_and_the_next_prompt_names_it(self):
        self.stop("Scored the 24 fixtures.\n\nNext: re-score the held-out set")
        self.assertEqual(len(self.files()), 1)
        self.assertIn("you said re-score the held-out set next", self.prompt())

    def test_it_is_said_once_per_reply(self):
        self.stop("Done.\n\n**Next:** re-score the held-out set")
        self.assertIn("you said re-score the held-out set next", self.prompt())
        self.assertNotIn("you said", self.prompt("go on"))
        self.stop("Still nothing run.\n\nNext: re-score the held-out set")  # a new reply says it again
        self.assertIn("you said re-score the held-out set next", self.prompt("hm"))

    def test_a_tool_that_ran_after_the_reply_silences_it(self):
        for ok in (True, False):
            self.stop("Done.\n\nNext: wire the hook", sid=f"s-{ok}")
            self.tool(sid=f"s-{ok}", ok=ok)
            self.assertNotIn("you said", self.prompt(sid=f"s-{ok}"), f"a tool that {'passed' if ok else 'failed'}")

    def test_a_tool_of_another_session_does_not(self):
        self.stop("Done.\n\nNext: wire the hook")
        self.tool(sid="other-session")
        self.assertIn("you said wire the hook next", self.prompt())

    def test_a_reply_with_no_next_line_replaces_the_promise(self):
        self.stop("Done.\n\nNext: wire the hook")
        self.stop("Changed my mind, nothing more to do here.")
        self.assertEqual(self.files(), [])
        self.assertNotIn("you said", self.prompt())

    def test_only_a_closing_line_counts(self):
        for msg in ("Next: wire the hook\n\nand that was all.", "Then the next: step is hard.", "No promise here.",
                    "```\nNext: inside code\n```"):
            self.stop(msg)
            self.assertEqual(self.files(), [], msg)
            self.assertNotIn("you said", self.prompt(), msg)

    def test_the_record_and_the_note_are_bounded(self):
        self.stop("filler line\n" * 50000 + "Next: " + "word " * 2000)
        size = sum(os.path.getsize(f) for f in self.files())
        self.assertLess(size, 1000)
        said = self.prompt()
        self.assertIn("you said word word", said)
        self.assertLess(len(said), 400)  # hooks.PROMPT_BUDGET

    def test_a_compaction_keeps_the_promise(self):  # T-4131: the context that made it is gone; the file is the memory
        self.stop("Done.\n\nNext: wire the hook")
        self.hook("SessionStart", {"source": "compact", "session_id": SID})
        self.assertIn("you said wire the hook next", self.prompt())

    def test_another_session_is_told_nothing(self):
        self.stop("Done.\n\nNext: wire the hook")
        self.assertNotIn("you said", self.prompt(sid="someone-else"))

    def test_a_session_id_that_is_a_path_writes_no_file(self):
        self.stop("Done.\n\nNext: wire the hook", sid="../../escape")
        self.assertEqual(self.files(), [])
        self.assertFalse(os.path.exists(os.path.join(self.home, "escape.promise")))

    def test_a_secret_in_the_line_is_not_kept(self):
        token = "ghp_" + "abcdefghijklmnopqrstuvwxyz0123456789ab"  # built, so no scanner reads this file as a leak
        self.stop(f"Done.\n\nNext: curl with token {token}")
        self.assertEqual(len(self.files()), 1)
        for f in self.files():
            with open(f) as fh:
                self.assertNotIn(token, fh.read())

    def test_no_model_call_or_subprocess_on_the_path(self):
        import inspect
        from sampo import hooks
        src = inspect.getsource(hooks._promise_record) + inspect.getsource(hooks._promise_note)
        for bad in ("subprocess", "Popen", "claude", "model"):
            self.assertNotIn(bad, src)
