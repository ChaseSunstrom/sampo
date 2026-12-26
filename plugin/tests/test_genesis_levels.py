"""T-5335. Export the compact journal without session identities, stale values or incomplete ticks."""
# map-links: plugin/lib/sampo/rune.py plugin/lib/sampo/kalevala_journal.py
import json
from pathlib import Path
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import kalevala, kalevala_journal as journal, rune


class JournalExport(GenerationCase):
    def export(self):
        out = Path(self.tmp) / "site"
        rune.export(self.p, str(out))
        return json.loads((out / "genesis.json").read_text())["kalevala"]

    def test_durable_sessions_and_latest_complete_ticks_without_private_fields(self):
        kalevala.start(self.p, depth=3)
        first = dict(level=1, round=6, session="private-one", spent=.3, budget=8, chosen="tower round")
        journal.append(self.p, first)
        journal.append(self.p, dict(first, level=2, chosen="abcdef123456", session="private-two", spent=.1, budget=2))
        journal.mark_compaction(self.p, "private-two")
        with open(journal.path(self.p), "a") as f:
            f.write(json.dumps(dict(first, level=2, round=3)) + '\n')
            f.write('{"round":12,"level":2}')
        got = self.export()
        self.assertEqual(got["across"], {"sessions": 2, "rounds": 6, "compactions": 1})
        self.assertNotIn("private-", str(got))
        base, second, third = got["levels"]
        self.assertEqual((base["round"], base["spend"], base["budget"]), (6, .3, 8))
        self.assertEqual((second["round"], second["chosen"], second["spend"], second["budget"]),
                         (6, "abcdef123456", .1, 2))
        self.assertEqual(third["chosen"], "not enough signal")

    def test_depth_two_keeps_the_stack_view_and_never_reads_depth_progress(self):
        with mock.patch.object(journal, "rows", side_effect=AssertionError("no depth run")):
            got = self.export()
        self.assertNotIn("across", got)
        self.assertEqual(len(got["levels"]), 2)
        self.assertNotIn("budget", got["levels"][0])

    def test_malformed_numbers_choice_and_json_are_not_exported(self):
        kalevala.start(self.p, depth=3)
        path = Path(journal.path(self.p))
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text("[" * 3000 + "\n" + json.dumps(dict(level=2, round=3, spent=float("inf"),
                                                          budget=-4, chosen="private-command")) + "\n")
        got = self.export()["levels"][1]
        self.assertEqual(got["round"], 3)
        self.assertIsNone(got["spend"])
        self.assertIsNone(got["budget"])
        self.assertEqual(got["chosen"], "not enough signal")
