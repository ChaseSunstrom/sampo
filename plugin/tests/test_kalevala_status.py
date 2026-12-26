"""One short stack reminder after a depth run goes through compaction."""
from test_kalevala_inputs import GenerationCase
from test_hooks import parse
from sampo import hooks, kalevala, kalevala_journal as journal


class Status(GenerationCase):
    def start(self, source):
        result = parse(self.hook("SessionStart", {"source": source, "session_id": "fixture"})) or {}
        text = result["hookSpecificOutput"]["additionalContext"]
        self.assertLessEqual(len(text.encode()), hooks.CTX_BUDGET)
        return text

    def test_compaction_appends_exactly_one_bounded_next_tick(self):
        self.assertNotIn("next stack tick", self.start("compact"))
        kalevala.start(self.p, depth=3)
        kalevala.step(self.p, k=1, runner=lambda *a: 0)
        self.assertNotIn("next stack tick", self.start("startup"))
        self.hook("PreCompact", {"session_id": "fixture"})
        note = self.start("compact")
        self.assertEqual(note.count("next stack tick"), 1)
        self.assertIn("level 2", note)
        self.assertIn("round 3", note)
        self.assertEqual(journal.across(self.p)["compactions"], 1)
        text = self.fm("kalevala", "status").stdout
        self.assertIn("spent", text)
        self.assertIn("of $", text)
