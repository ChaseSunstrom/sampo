"""T-1258: the context tax ratchet. A scripted session (start, a prompt, edits across three tasks, test runs, a
compaction, stop) is replayed through the hooks, and what each event injects is held under a byte budget, read from
the inject events the hooks log (T-0499). A one-line note isn't said twice while it's still in the context."""
import json
import os
import re

from test_edit_cards import _CardCase, card

from sampo import core as c

# bytes each hook event may inject over the whole replay: measured, then about a quarter of headroom
# (2026-10-20: SessionStart 814, UserPromptSubmit 397 under its own 400 cap, PreToolUse 1538, PostToolUse 0;
# 2026-10-22, T-1697's skill hint once a stage instead of the procedure on every step: SessionStart 852, UserPromptSubmit 321;
# 2026-11-25, T-6125's compaction resume line (sampo next after a cut window): SessionStart 1078, so the cap is 1200;
# 2026-11-30, T-8892: the routines' line (T-3923) and the calling cards' line (T-5611) at the startup, and both again in
# short forms at the compaction's start, which the cut window lost: SessionStart 1287 with the two cards the live deck
# fits here; the cards line is held to CARDS_LINE (300) and CARDS_LINE_N (3) cards, so a growing deck adds at most 136
# at the startup and one name at the compaction: the cap is 1450, the measured bytes plus that bound;
# 2026-12-10, T-11379: a card's Avoid note goes once per task, so each new task in a session re-reads it in full:
# PreToolUse 3268 over this replay (the 1900 cap was the old once-per-session pointer), so the cap is 3400;
# 2026-12-22: T-12136 names the playbook run before the skill in a FIX step's hint, at both starts: SessionStart 1540, cap 1600;
# T-4169's own question at a request ("Think it through. …", 300 characters at most) rides on the prompt: UserPromptSubmit 564,
# cap 700: its 400 and that line's bound)
BUDGET = {"SessionStart": 1600, "UserPromptSubmit": 700, "PreToolUse": 3400, "PostToolUse": 200}


class ContextTax(_CardCase):
    def setUp(self):
        super().setUp()
        # a set-up install: without ~/.claude/rules/foreman.md every start adds a one-time setup note (CI's bare HOME)
        home = os.path.join(self.tmp, "userhome")
        os.makedirs(os.path.join(home, ".claude", "rules"))
        open(os.path.join(home, ".claude", "rules", "foreman.md"), "w").close()
        self.addCleanup(os.environ.__setitem__, "HOME", os.environ["HOME"])
        os.environ["HOME"] = home
        self.long_paths = 0
        self.said = []  # each start's text, shown when the budget is over

    def injects(self):
        path = os.path.join(c.state_dir(), "events.jsonl")
        with open(path, encoding="utf-8") as f:
            return [e for e in map(json.loads, f) if e.get("kind") == "inject"]

    def ran_tests(self):
        self.hook("PostToolUse", {"tool_name": "Bash", "tool_input": {"command": "python3 -m unittest"},
                                  "tool_response": {"stdout": "Ran 3 tests in 0.1s\n\nOK", "stderr": ""}})

    def start(self, source):
        """T-1284: a SessionStart, counting what its notes owe to this machine's temp folder: the project and brief
        paths are measured as if under Linux's /tmp/tmpXXXXXXXX, so macOS's /private/var/folders/… costs nothing."""
        out = self.hook("SessionStart", {"source": source}).stdout
        text = json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else ""
        self.said.append(text)
        real = os.path.realpath(self.tmp)  # macOS writes either form: /var/folders/… or /private/var/folders/…
        n_real = text.count(real) if real != self.tmp else 0
        n_raw = text.count(self.tmp) - (n_real if self.tmp in real else 0)
        self.long_paths += n_raw * (len(self.tmp) - 16) + n_real * (len(real) - 16)  # 16: len("/tmp/tmpXXXXXXXX")

    def new_task(self, title):
        self.fm("task", "new", title, "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s", "--focus")

    def test_a_replayed_session_stays_under_its_budget_and_says_a_one_liner_once(self):
        self.map([card("python", "lang", 5, "ext:.py")])
        self.start("startup")
        self.hook("UserPromptSubmit", {"prompt": "make the parser accept tabs"})
        notes = [self.edit("app.py") for _ in range(3)]
        self.ran_tests()
        self.new_task("Second")
        notes += [self.edit("app.py") for _ in range(3)]
        self.new_task("Third")
        notes += [self.edit("app.py") for _ in range(2)]
        self.assertEqual(sum(bool(n) for n in notes), 3, "T-11379: a card's note comes once per task, one per new task")
        self.start("compact")
        self.new_task("Fourth")
        self.assertTrue(self.edit("app.py"), "T-11379: a task after a compaction gets the note again, no pointer")
        self.ran_tests()
        self.hook("Stop", {"stop_hook_active": False, "last_assistant_message": "Done."})
        used = {"SessionStart": -self.long_paths}
        for e in self.injects():
            used[e["event"]] = used.get(e["event"], 0) + e["chars"]
        for event, cap in BUDGET.items():
            self.assertLessEqual(used.get(event, 0), cap, f"{event} injected {used.get(event, 0)} bytes: {used}; "
                                 f"the starts said: {self.said}")

    def test_replay_keeps_a_missed_import_even_with_a_language_note_and_an_explicit_read(self):
        # Both fixture tasks target the same pytest import. Decide relevance before inspecting any hook output.
        c.write_atomic(os.path.join(self.repo, "test_cart.py"), "import pytest\n")
        language = card("python", "lang", 5, "ext:.py")
        self.map([language, card("pytest", "python", 4, "dep:pytest")])
        call = {"tool_name": "Bash", "tool_input": {"command": "pytest test_cart.py"}}

        def replay():
            result = self.hook("PreToolUse", call)
            self.assertEqual(result.returncode, 0, result.stderr)
            first = self.ctx_of(result)
            self.assertIn("Sampo: stack card python,", first)
            self.assertEqual(self.edit("test_cart.py", sid="sess-2"), "", "a new session is still the same task")
            return first.count("Sampo: stack card pytest,") == 1 and "pytest --collect-only" in first

        served = replay()
        self.new_task("Recheck cart")
        second = c.active_brief_fast(self.project()).id
        self.map([language])  # a stale map can still offer Python, while omitting the imported library
        self.fm("lib", "show", "pytest", "--section", "verify")
        missed = replay()
        self.assertEqual([served, missed], [True, False])
        by_card = {row["card"]: row["tasks"] for row in self.fm_json("lib", "stats")}
        self.assertEqual(by_card["pytest"], {self.tid: {"reads": 0, "injected": 1},
                                            second: {"reads": 1, "injected": 0}})
        self.assertEqual(by_card["python"], {tid: {"reads": 0, "injected": 1} for tid in (self.tid, second)})

    def test_a_compaction_start_still_names_the_cards_a_startup_names(self):  # T-8892 review: compaction drops no addon
        self.map([card("python", "lang", 5, "ext:.py")])

        def said(source):
            out = self.hook("SessionStart", {"source": source}).stdout
            text = json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else ""
            return [x for x in text.splitlines() if x.startswith("Cards: ")], text

        (startup, first), (compact, again) = said("startup"), said("compact")
        self.assertEqual(len(startup), 1, first)
        names = re.findall(r"(?:^Cards: |; )([\w.-]+) \(", startup[0])
        self.assertTrue(names, startup)
        self.assertEqual(compact, ["Cards: " + ", ".join(names) + " (sampo card show NAME)"], again)
        self.assertIn("Sampo routines: ", again, "the routines' count stays too")


if __name__ == "__main__":
    import unittest
    unittest.main()
