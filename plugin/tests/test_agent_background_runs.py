"""T-14536: a Sampo evidence receipt must remain observable after an agent turn ends."""
import shlex
from pathlib import Path

from helpers import ForemanTestCase
from test_evidence_background import BG, GATED


class AgentBackgroundRuns(ForemanTestCase):
    def through_return(self, tail):
        self.fm("init")
        tid = self.fm_json("task", "new", "Retain the outcome", "--type", "FIX", "--tier", "S",
                           "--ac", "confirm the result :: true", "--step", "run the check")["id"]
        self.fm("focus", tid)
        agent = {"agent_id": "owner-14536", "agent_type": "sampo:reproducer"}
        self.assertEqual(self.hook("SubagentStart", agent).returncode, 0)
        release = Path(self.tmp, "release")
        cmd = GATED.format(go=shlex.quote(str(release)), word="after-return") + tail
        run = self.fm_json("task", "evidence", tid, "--step", "1", "--run", cmd, "--background", env=BG)
        try:
            self.assertEqual(run["wait"], f"sampo task wait {tid}")
            self.assertEqual(self.hook("SubagentStop", agent).returncode, 0)
            held = self.fm("task", "wait", tid, "--timeout", "0.2", check=False)
            self.assertEqual(held.returncode, 124, held.stdout + held.stderr)
            self.assertTrue(Path(run["log"]).with_suffix(".json").exists())
        finally:
            release.touch()
            result = self.fm("task", "wait", tid, "--timeout", "60", timeout=90, check=False)
        self.assertIn("after-return", result.stdout.splitlines()[-1])
        self.assertIn("no background evidence runs", self.fm("task", "wait", tid).stdout)
        return result

    def test_detached_evidence_survives_the_agent_stop_and_is_reported_once(self):
        result = self.through_return("")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("evidence recorded (exit 0", result.stdout)

    def test_failure_after_the_agent_returns_remains_visible_to_the_lead(self):
        result = self.through_return(" && exit 7")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("evidence recorded (✗ exit 7", result.stdout)
