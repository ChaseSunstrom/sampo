"""The compact depth record survives process boundaries and torn writes."""
import os
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import core as c, kalevala, kalevala_journal as journal


class Journal(GenerationCase):
    def test_replay_torn_line_sessions_and_marks(self):
        kalevala.start(self.p, depth=3)
        first = {"level": 1, "round": 3, "session": "one", "spent": .04, "budget": 5, "chosen": "one"}
        self.assertTrue(journal.append(self.p, first))
        self.assertFalse(journal.append(self.p, first))
        journal.mark_compaction(self.p, "one")
        with open(journal.path(self.p), "a") as out:
            out.write('{"round": 99')
        self.assertEqual(journal.resume_point(self.p), {1: 3})
        self.assertTrue(journal.append(self.p, dict(first, level=2, session="two")))
        self.assertEqual(journal.resume_point(self.p), {1: 3, 2: 3})
        self.assertEqual(journal.across(self.p), {"sessions": 2, "compactions": 1, "rounds": 3})
        raw = self.fm_json("kalevala", "status")
        self.assertEqual(raw["across"], journal.across(self.p))
        self.assertIn("level 2", journal.note(self.p))
        self.assertIn("round 6", journal.note(self.p))
        self.assertEqual(len(journal.lines(self.p)), 3)

    def test_absent_journal_needs_no_manifest_and_is_never_created_by_hooks(self):
        with mock.patch.object(kalevala, "load", side_effect=AssertionError), \
                mock.patch.object(os.path, "isfile", return_value=False) as exists:
            journal.mark_compaction(self.p, "anonymous")
            self.assertEqual(exists.call_count, 1)
            self.assertFalse(journal.note(self.p))
        self.assertFalse(os.path.exists(journal.path(self.p)))
