"""T-10708: the prompt autopsy miner. A subagent's errored tool result is paired with the prompt it was launched with
(the parent's Agent call, linked by the subagent's meta toolUseId) and its actions around the failure; a stub model
answers in place of the cheap tier, and the run is capped in model calls."""
import json
import os
import re
import tempfile
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo import autopsy

LAUNCH_ID = "toolu_seed1"
PROMPT = "Build T-1 fixtures as toy repos with a {tests} template."


def _write(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def _session(root, sid, agents):
    """One parent transcript with an Agent call per agent, and each agent's subagent transcript (agents: list of
    (tool_use id, rows of its actions))."""
    parent = [{"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": uid, "name": "Agent", "input": {"prompt": PROMPT if uid == LAUNCH_ID else "p",
                                                                    "description": "Build T-1",
                                                                    "subagent_type": "sampo:builder"}}]}}
        for uid, _ in agents]
    proj = os.path.join(root, "-home-u-proj")  # Claude Code keeps each session under its project folder
    _write(os.path.join(proj, sid + ".jsonl"), parent)
    for n, (uid, rows) in enumerate(agents):
        agent = os.path.join(proj, sid, "subagents", f"agent-a{n}")
        _write(agent + ".jsonl", rows)
        with open(agent + ".meta.json", "w", encoding="utf-8") as f:
            json.dump({"agentType": "sampo:builder", "toolUseId": uid}, f)


SEED_ACTIONS = [
    {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Write",
                                                    "input": {"file_path": "toy/app.py"}}]}},
    {"type": "user", "message": {"content": [{"type": "tool_result", "is_error": True,
                                              "content": "tests: {names} not defined"}]}},
]


class Autopsy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="autopsy-")
        self.root = os.path.join(self.tmp, "projects")
        self.out = os.path.join(self.tmp, "findings.jsonl")
        _session(self.root, "s1", [(LAUNCH_ID, SEED_ACTIONS)])

    def answer(self, rec):
        return {"divergence_step": "Write toy/app.py", "missing_fact": "the real {names} runner",
                "smallest_edit": "carry one real sample of the data", "general": True}

    def test_a_failure_pairs_with_the_prompt_its_agent_got(self):
        fails = autopsy.failures(self.root)
        self.assertEqual(len(fails), 1)
        rec = autopsy.record(fails[0])
        self.assertEqual(rec["prompt"], PROMPT)
        self.assertIn("tests: {names} not defined", rec["error"])
        self.assertIn("Write", rec["actions"])

    def test_a_failure_with_no_launch_prompt_is_unpaired_not_guessed(self):
        _session(self.root, "s2", [("toolu_missing", SEED_ACTIONS)])
        _write(os.path.join(self.root, "-home-u-proj", "s2.jsonl"), [])  # the parent's Agent call is not on disk
        stats = autopsy.mine(self.root, self.out, ask=self.answer)
        self.assertEqual(stats["failures"], 2)
        self.assertEqual(stats["unpaired"], 1)
        self.assertEqual(stats["asked"], 1)

    def test_the_model_answer_becomes_one_finding_with_its_four_keys(self):
        stats = autopsy.mine(self.root, self.out, ask=self.answer)
        self.assertEqual(stats["parsed"], 1)
        with open(self.out, encoding="utf-8") as f:
            row = json.loads(f.readline())
        self.assertEqual(sorted(row), ["agent", "agent_type", "at", "divergence_step", "error", "general",
                                       "missing_fact", "session", "smallest_edit"])

    def test_the_dated_check_counts_each_class_either_side_of_the_edit_names_the_ones_that_rose(self):  # T-10708 step 4
        runner = {"missing_fact": "The real {names} runner", "smallest_edit": "carry one real sample"}
        _write(self.out, [{**runner, "at": "2026-12-01"}, {**runner, "at": "2026-12-05"},
                          {"missing_fact": "base reds", "smallest_edit": "list the reds", "at": "2026-12-06"},
                          {"missing_fact": "none", "at": "2026-12-06"}, {**runner, "at": ""}])
        got = autopsy.window(self.out, "2026-12-04")
        self.assertEqual(got["classes"]["the real {names} runner"],
                         {"before": 2, "after": 1, "edit": "carry one real sample"})
        self.assertEqual(got["classes"]["base reds"], {"before": 0, "after": 1, "edit": "list the reds"})
        self.assertNotIn("none", got["classes"])
        self.assertEqual(got["revert"], ["list the reds"], "only a class that rose after the edit names its edit")

    def test_the_run_is_capped_in_model_calls(self):
        _session(self.root, "s3", [(LAUNCH_ID, SEED_ACTIONS)])
        calls = []
        stats = autopsy.mine(self.root, self.out, ask=lambda r: calls.append(r) or self.answer(r), cap=1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(stats["asked"], 1)
        self.assertEqual(stats["failures"], 2)

    def test_a_reply_that_is_not_the_schema_is_dropped(self):
        self.assertIsNone(autopsy.parse("no json here"))
        self.assertIsNone(autopsy.parse('{"divergence_step": "x"}'))
        self.assertIsNone(autopsy.parse('{"divergence_step": "x", "missing_fact": "y", "smallest_edit": "z", '
                                        '"general": "yes"}'))
        got = autopsy.parse('sure: {"divergence_step": "a", "missing_fact": "b", "smallest_edit": "c", '
                            '"general": false} thanks')
        self.assertEqual(got["general"], False)
        self.assertEqual(autopsy.mine(self.root, self.out, ask=lambda r: None)["parsed"], 0)

    def test_the_six_seed_autopsies_are_fixtures_in_notes(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "..", "..", "notes", "autopsy-seeds.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(len(re.findall(r"^## \d\. ", text, re.M)), 6)


if __name__ == "__main__":
    unittest.main()
