"""T-5111. A post's tool response is parsed once. Keep its protocol, telemetry and side effects."""
import contextlib
import io
import json
from pathlib import Path
from unittest import mock

from helpers import SampoTestCase
from sampo import core as c, hooks, proccpu


class ReadOnlyPost(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def post(self, tool, event="PostToolUse"):
        raw = json.dumps({"session_id": "s1", "tool_use_id": "real", "cwd": self.repo, "tool_name": tool,
                          "tool_input": {"file_path": "example.txt"} if tool == "Read" else {"pattern": "sample"},
                          "tool_response": {"tool_use_id": "nested", "data": "x" * 200000}})
        out = io.StringIO()
        with mock.patch.object(json, "loads", wraps=json.loads) as loads, mock.patch.object(c, "call_done") as done, \
                contextlib.redirect_stdout(out):
            self.assertEqual(hooks.run(event, raw), 0)
            done.assert_called_once_with("real")
            self.assertEqual(sum(call.args[0] == raw for call in loads.call_args_list), 1)
        return out.getvalue()

    def test_one_decode_preserves_events_seen_and_cpu(self):
        for tool in ("Read", "Grep", "Glob"):
            self.post(tool)
        rows = [json.loads(s) for s in Path(c.state_dir(), "events.jsonl").read_text().splitlines()]
        self.assertEqual([(r["tool"], r["target"]) for r in rows if r.get("kind") == "tool"],
                         [("Read", "example.txt"), ("Grep", "sample"), ("Glob", "sample")])
        self.assertTrue(Path(c.state_dir(), "sessions", "s1.seen").is_file())
        self.assertEqual([r["tool"] for r in proccpu.rows() if r.get("event") == "PostToolUse"], ["Read", "Grep", "Glob"])

    def test_failure_still_finishes_the_right_call(self):
        self.post("Grep", "PostToolUseFailure")
        row = next(r for r in proccpu.rows() if r.get("event") == "PostToolUseFailure")
        self.assertEqual(row["tool"], "Grep")

    def test_urge_is_spent_once(self):
        with mock.patch.object(c, "take_urge", side_effect=["carry on", ""]) as take:
            self.assertIn("carry on", self.post("Glob"))
            self.assertNotIn("carry on", self.post("Glob"))
            self.assertEqual(take.call_count, 2)
