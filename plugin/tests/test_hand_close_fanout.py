"""T-10248: sampo next's hand-close line names the parallel route once 3 or more tasks wait for a hand close (one Agent
call per task in one message, then one sampo lane land --merged). For 1 or 2 waiting, the line is the same as before."""
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes

PROCEDURE = os.path.join(os.path.dirname(__file__), "..", "skills", "hand-close", "references", "procedure.md")

PREFIX = "Left active by a land, to close by hand once fixed: "
WHY = "the close fields are missing"


def waiting(*tids, why=WHY):
    """Briefs as a land leaves them: active, with its lane, and the 'left for a hand close' Log line."""
    out = []
    for tid in tids:
        meta = {"id": tid, "status": "active", "lane": f"/tmp/lane-{tid}"}
        log = f"- 2026-12-08T00:00:00Z left for a hand close {tid}: {why}\n"
        out.append(c.Brief(meta, [], f"# {tid}\n", [["Log", log]]))
    return out


class HandCloseFanout(ForemanTestCase):
    def test_three_waiting_names_the_parallel_route(self):
        line = lanes.hand_close_line(waiting("T-1", "T-2", "T-3"))
        self.assertTrue(line.startswith(PREFIX), line)
        self.assertIn("one Agent call per task in one message", line)
        self.assertIn("sampo lane land --merged", line)
        self.assertIn("sampo task finish T-N", line)  # T-10248 review: land --merged skips a lane-less hand close

    def test_four_or_more_waiting_still_names_the_route_and_the_count(self):
        line = lanes.hand_close_line(waiting("T-1", "T-2", "T-3", "T-4"))
        self.assertIn("one Agent call per task in one message", line)
        self.assertIn("and 1 more", line)

    def test_one_waiting_stays_unchanged(self):
        # T-10418: the Log line's timestamp adds an "; the oldest waits …" tail; compare the named part before it
        line = lanes.hand_close_line(waiting("T-1"))
        self.assertEqual(line.split("; the oldest waits")[0], f"{PREFIX}T-1 ({WHY})")
        self.assertNotIn("Agent call", line)

    def test_two_waiting_stays_unchanged(self):
        line = lanes.hand_close_line(waiting("T-1", "T-2"))
        self.assertEqual(line.split("; the oldest waits")[0], f"{PREFIX}T-1 ({WHY}), T-2 ({WHY})")
        self.assertNotIn("Agent call", line)

    def test_procedure_fanout_subagents_never_audit_their_own_fix(self):
        # T-10248 review (adversary): a fixing subagent must not record the audit that passes its own fix
        with open(PROCEDURE, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("recording its audits", text)
        self.assertIn("never recording an audit of its own fix", text)
        self.assertIn("step 2's `sampo:reviewer` pass", text)

    def test_procedure_rules_allow_the_parallel_route(self):
        # T-10248 review (intent): the Rules must not forbid the route step 3 describes
        with open(PROCEDURE, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("- One focus at a time; finish the task in hand", text)
        self.assertIn("Three or more waiting: step 3's parallel route", text)

    def test_no_waiting_is_empty(self):
        self.assertEqual(lanes.hand_close_line([]), "")

    def test_forty_waiting_stays_under_600_characters(self):
        tids = [f"T-{n}" for n in range(1, 41)]
        line = lanes.hand_close_line(waiting(*tids, why="x" * 200))
        self.assertLess(len(line), 600, line)
        self.assertIn("one Agent call per task in one message", line)
        self.assertIn("and 37 more", line)


if __name__ == "__main__":
    import unittest
    unittest.main()
