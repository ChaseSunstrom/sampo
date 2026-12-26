"""T-4312. A read-only tool and context refresh share refs with CLI views without dropping hook work."""
# map-links: plugin/lib/sampo/core.py plugin/lib/sampo/hooks.py
import json
from pathlib import Path
import subprocess

from test_git_kept import GitProbe
from sampo import core as c


class ReadOnlyFlow(GitProbe):
    def event(self, name, **payload):
        r = self.hook(name, payload, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout) if r.stdout.strip() else {}

    def next_shares_them(self):
        first = self.run_verb("next")  # T-10339: next alone asks for the trunk's tip, once per ref state
        self.assertEqual([x for x in first if "refs/heads/main^{commit}" not in x], [], "the start's answers are shared")
        self.assertEqual(self.run_verb("next"), [])

    def test_cli_status_and_context_share_ref_answers_until_head_moves(self):
        self.event("SessionStart", source="startup")
        self.assertTrue(self.asked(), "the cold context must really ask git")
        self.next_shares_them()
        self.assertEqual(self.event("UserPromptSubmit", prompt="status")["decision"], "block")
        self.assertEqual(self.asked(), [])
        self.assertEqual(self.run_verb("state"), [])
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=fixture", "-c", "user.email=f@example.com",
                        "commit", "-q", "--allow-empty", "-m", "next head"], check=True)
        # A status question alone reads state, it needs no ref questions even with a new HEAD.
        self.assertEqual(self.event("UserPromptSubmit", prompt="status")["decision"], "block")
        self.assertEqual(self.asked(), [])
        self.event("SessionStart", session_id="moved", source="startup")
        self.assertTrue(self.asked(), "the context must refresh after HEAD moves")
        self.next_shares_them()

    def test_bookkeeping_for_a_read_does_not_repeat_ref_queries_or_evict_the_view(self):
        self.event("SessionStart", source="startup")
        self.asked()
        self.event("PostToolUse", tool_name="Read", tool_input={"file_path": "README.md"},
                   tool_response={"content": "private-body"})
        records = [json.loads(line) for line in (Path(c.state_dir()) / "events.jsonl").read_text().splitlines()]
        reads = [r for r in records if r.get("kind") == "tool" and r.get("tool") == "Read"]
        self.assertEqual(len(reads), 1)
        self.assertNotIn("private-body", str(reads))
        self.assertEqual(self.asked(), [])
        self.event("SessionStart", session_id="another", source="startup")
        self.assertEqual(self.asked(), [])
