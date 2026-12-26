import json
import unittest
from unittest.mock import patch

import sampo_exploration as ex


def reply(mid, when, tool=None, cmd="", value=10):
    items = [{"type": "tool_use", "name": tool, "input": {"command": cmd}}] if tool else []
    m = {"id": mid, "content": items}
    if value is not None:
        m["usage"] = {"input_tokens": value, "output_tokens": 2,
                      "cache_read_input_tokens": 30, "cache_creation_input_tokens": 4}
    return {"type": "assistant", "timestamp": f"2026-12-18T10:00:{when:02d}Z", "message": m}


class FirstEdit(unittest.TestCase):
    def test_ambiguous_and_unbound_jobs_are_not_attributed_by_focus(self):
        when = (ex.datetime.now(ex.timezone.utc) - ex.timedelta(hours=2)).isoformat()
        events = [{"event": "builder_mark", "task": t, "ts": when, "data": {"agent": a}}
                  for t, a in (("T-1", "a"), ("T-2", "a"), ("T-3", "b"))]
        events += [{"event": "subagent", "task": "T-4", "ts": when, "data": {
            "agent_type": "sampo:builder", "agent_id": a, "transcript": a}} for a in "abc"]
        with patch.object(ex.core, "ledger_events", return_value=events), \
                patch.object(ex.cost, "project_folders", return_value=[]), \
                patch.object(ex.cost, "_safe", return_value=None) as resolve:
            result = ex.measure(None, 1)
        self.assertEqual((result["builder_runs"], result["unmatched_runs"], result["incomplete"]), (3, 2, 1))
        resolve.assert_called_once_with("b", set())

    def test_repeated_blocks_pre_edit_tools_and_late_reads(self):
        trace = [reply("r", 1, "Read"), reply("r", 1, "Grep"), reply("g", 2, "Bash", "rg secret"),
                 reply("o", 3, "Bash", "sampo outline x.py"), reply("t", 4),
                 reply("w", 5, "Write"), reply("late", 6, "Read")]
        result = ex.summarize([("T-1", trace), ("T-1", trace), ("T-2", [reply("n", 1, "Read")])])
        self.assertEqual((result["measured"], result["no_edit"]), (1, 1))
        lane = result["lanes"]["T-1"]
        self.assertEqual(lane["explore"], {"input": 30, "output": 6, "cache_read": 90, "cache_write": 12})
        self.assertEqual(lane["pre_edit"]["input"], 40)
        self.assertEqual(lane["total"]["input"], 60)
        self.assertEqual(result["median_explore_tokens"], 138)
        self.assertEqual(result["median_explore_pct"], 50)
        self.assertNotIn("secret", json.dumps(result))

    def test_one_edit_block_excludes_the_whole_reply_even_without_usage_on_that_block(self):
        r = ex.summarize([("T-1", [reply("r", 1, "Read"), reply("r", 1, "Edit", value=None)])])
        self.assertEqual(r["median_explore_pct"], 0)

    def test_partial_or_conflicting_assignments_are_unknown(self):
        report = ex.summarize([("T-1", [reply("r", 1), reply("z", 2, "Edit")]),
                               ("T-2", [reply("r", 1)]), ("T-3", [reply(None, 1)]),
                               ("T-4", [reply("bad", 2, "Read", value=None)])])
        self.assertEqual(report["incomplete"], 4)
        self.assertIsNone(report["median_explore_pct"])
