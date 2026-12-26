"""T-10710: sampo usage counts the skills the lead and its subagents loaded, and the cards they called, from their
transcripts, by role: the lead (the main folder's own transcript), a lane's session (a lane folder's top file), a
subagent (its agentType from its .meta.json). A line outside the window, or a file not written in it, counts for nothing."""
import json
import os
import shutil
import tempfile
import types

from helpers import ForemanTestCase, SampoTestCase

from sampo import callcards, cost
from sampo import core as c

SINCE = "2026-12-01T00:00:00"
OLD = 1_000_000_000  # an mtime far before the window


def entry(ts, sid, *blocks):
    return json.dumps({"type": "assistant", "sessionId": sid, "timestamp": ts, "message": {"content": list(blocks)}})


def skill(name):
    return {"type": "tool_use", "name": "Skill", "input": {"skill": name}}


def card(name):
    return {"type": "tool_use", "name": "Bash", "input": {"command": f"sampo card call {name} --json"}}


def other_bash():
    return {"type": "tool_use", "name": "Bash", "input": {"command": "sampo task show T-1"}}


class TranscriptUses(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.cfg = tempfile.mkdtemp(prefix="usage-cfg-")
        self.addCleanup(shutil.rmtree, self.cfg, True)
        self.repo = os.path.join(tempfile.mkdtemp(prefix="usage-repo-"), "repo")
        os.makedirs(self.repo)
        self.addCleanup(shutil.rmtree, os.path.dirname(self.repo), True)
        old = os.environ.get("CLAUDE_CONFIG_DIR")
        os.environ["CLAUDE_CONFIG_DIR"] = self.cfg
        self.addCleanup(lambda: os.environ.__setitem__("CLAUDE_CONFIG_DIR", old) if old is not None
                        else os.environ.pop("CLAUDE_CONFIG_DIR", None))
        self.p = types.SimpleNamespace(root=self.repo, slug="repo")
        self.lead = cost.transcripts_dir(self.repo)
        os.makedirs(self.lead)

    def write(self, path, *lines):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        return path

    def subagent(self, sid, agent, *lines):
        path = self.write(os.path.join(self.lead, sid, "subagents", f"agent-{agent}.jsonl"), *lines)
        with open(path[:-len(".jsonl")] + ".meta.json", "w", encoding="utf-8") as f:
            json.dump({"agentType": agent}, f)
        return path

    def test_lead_and_subagent_loads_and_cards_count_by_role(self):
        self.write(os.path.join(self.lead, "lead.jsonl"),
                   entry("2026-12-04T10:00:00.000Z", "lead", skill("sampo:brainstorm"), card("json-set-key")),
                   entry("2026-12-04T10:01:00.000Z", "lead", skill("hand-close"), other_bash()))
        self.subagent("builder", "sampo:builder",
                      entry("2026-12-04T11:00:00.000Z", "builder", skill("debug-test"), skill("debug-test"),
                            card("json-set-key")))
        got = cost.transcript_uses(self.p, SINCE)
        by = got["by_role"]
        self.assertEqual(by["lead"]["skills"], {"brainstorm": 1, "hand-close": 1})
        self.assertEqual(by["lead"]["cards"], {"json-set-key": 1})
        self.assertEqual(by["sampo:builder"]["skills"], {"debug-test": 2}, "a subagent's role is its agentType")
        self.assertEqual(by["sampo:builder"]["cards"], {"json-set-key": 1})

    def test_a_lane_session_is_its_own_role(self):
        self.write(os.path.join(self.lead + "-lanes-T-1", "lane.jsonl"),
                   entry("2026-12-04T10:00:00.000Z", "lane", skill("sampo:review")))
        self.assertEqual(cost.transcript_uses(self.p, SINCE)["by_role"]["lane"]["skills"], {"review": 1})

    def test_only_the_window_counts(self):
        self.write(os.path.join(self.lead, "lead.jsonl"),
                   entry("2026-11-01T10:00:00.000Z", "lead", skill("old-skill")),
                   entry("2026-12-04T10:00:00.000Z", "lead", skill("new-skill")))
        stale = self.write(os.path.join(self.lead, "stale.jsonl"),
                           entry("2026-12-04T10:00:00.000Z", "stale", skill("stale-file")))
        os.utime(stale, (OLD, OLD))  # a file not written since the window opened is not read
        got = cost.transcript_uses(self.p, SINCE)
        self.assertEqual(got["by_role"]["lead"]["skills"], {"new-skill": 1})

    def test_loads_are_kept_per_session_for_the_named_not_loaded_check(self):
        self.write(os.path.join(self.lead, "lead.jsonl"),
                   entry("2026-12-04T10:00:00.000Z", "s-1", skill("sampo:brainstorm")))
        self.assertEqual(cost.transcript_uses(self.p, SINCE)["loaded"], {"s-1": {"brainstorm"}})

    def test_counts_reads_the_transcripts_into_the_usage_figures(self):
        self.write(os.path.join(self.lead, "lead.jsonl"),
                   entry("2026-12-04T10:00:00.000Z", "lead", skill("sampo:hand-close"), card("json-set-key")))
        self.subagent("b", "sampo:builder", entry("2026-12-04T11:00:00.000Z", "b", card("json-set-key")))
        n = cost.counts(self.p, SINCE)
        self.assertEqual(n["skills"]["hand-close"], 1)
        self.assertEqual(n["cards"]["json-set-key"], 2)
        self.assertEqual(n["by_role"]["sampo:builder"]["cards"]["json-set-key"], 1)
        self.assertNotIn("hand-close", n["unused"]["skills"], "a load the transcripts show is not unused")


class DebugCoreEffect(ForemanTestCase):
    """T-10710: whether the debugging core helped, from the red counts its own files keep."""

    def test_a_red_after_the_core_counts_against_it_and_an_old_session_does_not_count(self):
        from sampo import debugcore
        self.assertEqual(debugcore.effect(7), {"told": 0, "again": 0})

        def red(session, times):
            for _ in range(times):
                debugcore.note(session, "pytest tests/test_a.py", f"FAILED tests/test_a.py::test_{session}")
        red("once", 1)  # never told
        red("fixed", 2)
        red("again", 4)
        red("old", 3)
        os.utime(debugcore._path("old"), (OLD, OLD))
        self.assertEqual(debugcore.effect(7), {"told": 2, "again": 1})
