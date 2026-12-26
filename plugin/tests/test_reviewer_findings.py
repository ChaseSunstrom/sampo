"""T-1181: a stopped reviewer's findings are logged as `finding` events, one per finding, verdict 'reported'."""
import json
import os
import unittest

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes

MSG = """**Verdict** — changes needed.

## lens: adversary
**Findings**
- HIGH — `plugin/lib/fmhooks.py:2950` — trusts the payload text — cap it — high
- **MEDIUM** — plugin/lib/fmcli.py:12 — a second run double counts a retry loop — dedupe — medium

## lens: edge
1. LOW — `plugin/tests/x.py:3` — a mid-way abort leaves partial state — roll back — low

**Acceptance criteria** — met.
**Noticed:** none
"""


# T-8605: the broken shapes the ledger holds, one reviewer line each: a line range read as the location's dash split
# ('a.py:2252-2256' gave the file 'a.py:2252' and the body '2256'), a path with a range or a list of lines, a bare
# number that is no body, and prose that names no severity. Each parses to (severity, file, whole body).
CORPUS = [
    ("- HIGH — fmguard.py:2252-2256 — the guard lets a redirect through", ("HIGH", "fmguard.py:2252-2256", "the guard lets a redirect through")),
    ("- LOW — `fmmoonshot.py:129-133` — a cached value outlives its key", ("LOW", "fmmoonshot.py:129-133", "a cached value outlives its key")),
    ("1. MEDIUM — moons.py:223-226,232,236 — the easing table is read twice", ("MEDIUM", "moons.py:223-226,232,236", "the easing table is read twice")),
    ("- HIGH — plugin/lib/x/icon16.svg:4-6 — the mark clips at 16 px", ("HIGH", "plugin/lib/x/icon16.svg:4-6", "the mark clips at 16 px")),
    ("- MEDIUM — a.py:3 — 42 rows are skipped", ("MEDIUM", "a.py:3", "42 rows are skipped")),
    ("- HIGH — a.py:3 — 42", ("HIGH", "a.py:3", "a.py:3 — 42")),  # a bare number is no body: the line's rest is kept
    ("- HIGH — a.py:3-9 - the lock is held across the await", ("HIGH", "a.py:3-9", "the lock is held across the await")),
]


class FindingCorpus(unittest.TestCase):
    def test_each_broken_shape_parses_to_its_whole_body(self):
        for line, want in CORPUS:
            with self.subTest(line=line):
                rows = lanes.reviewer_findings("## lens: edge\n" + line + "\n")
                self.assertEqual([(sev, file, text) for _, sev, file, text in rows], [want])

    def test_review_with_a_second_location_keeps_issue_and_fix_separate(self):
        for cite in ("a.py:13 and b.py:27-30", "a.py:13 (from call at 52)", "src/file name.py:4-5"):
            msg = f"## intent\n- HIGH — {cite} — stale evidence credits a revert — invalidate the pass — high"
            self.assertEqual(lanes.reviewer_findings(msg, fixes=True),
                             [("intent", "HIGH", cite, "stale evidence credits a revert", "invalidate the pass")])

    def test_issue_without_a_location_is_preserved(self):
        msg = "- HIGH — the worker loses its state — persist the claim — high"
        self.assertEqual(lanes.reviewer_findings(msg, fixes=True),
                         [("self", "HIGH", "", "the worker loses its state", "persist the claim")])

    def test_prose_that_names_a_severity_is_no_finding(self):
        msg = "## lens: intent\nNo finding here is HIGH — a.py:3 — x\nNone found at HIGH or above\n"
        self.assertEqual(lanes.reviewer_findings(msg), [])

    def test_a_long_body_is_kept_whole_not_cut_mid_sentence(self):  # T-8517: no 200/300 cut
        body = "the retry loop keeps the old lease " * 12 + "and so the second writer wins."
        self.assertGreater(len(body), 300)
        rows = lanes.reviewer_findings(f"## lens: edge\n- HIGH — a.py:3 — {body}\n")
        self.assertEqual(rows[0][3], body)

    def test_a_local_finding_keeps_its_whole_text(self):  # T-8619: the pilot's local finding is cut at no length either
        from sampo import lanepilot
        body = "the retry loop keeps the old lease " * 12 + "and so the second writer wins."
        self.assertEqual(lanepilot._finding_data("edge", "HIGH", "a.py:3", body)["text"], f"HIGH a.py:3 {body}")

    def test_a_long_fix_is_kept_whole(self):  # T-8517: _fix_of is cut at no length either
        fix = "split the writer into two steps and check the lease before each " * 8 + "end."
        rows = lanes.reviewer_findings(f"## lens: edge\n- HIGH — a.py:3 — the lease is stale — {fix} — high\n", fixes=True)
        self.assertEqual(rows[0][4], fix)


class ReviewerFindings(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", self.tid, "add", "fix")
        self.fm("task", "ac", self.tid, "add", "works", "--verify", "pytest")
        self.fm("focus", self.tid)

    def stop(self, msg=MSG, agent="sampo:reviewer"):
        # T-5516 item 1: the task is the one the reviewer's prompt names: its transcript's first user turn carries it
        path = os.path.join(self.tmp, "a1.jsonl")
        prompt = f"Read {os.path.join(self.tmp, 'audits', f'{self.tid}.review.md')} and do the review it describes."
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "message": {"role": "user", "content": prompt}}) + "\n")
        self.hook("SubagentStop", {"agent_id": "a1", "agent_type": agent, "last_assistant_message": msg,
                                   "agent_transcript_path": path})

    def found(self):  # a reviewer's finding carries its lens; the tripwire's hollow-return flag is another 'finding' event
        return [e for e in c.ledger_tail(c.find_project(self.repo), 200)
                if e["event"] == "finding" and "lens" in (e.get("data") or {})]

    def test_one_event_per_finding_with_lens_severity_file(self):
        self.stop()
        got = [(e["data"]["lens"], e["data"]["severity"], e["data"]["file"], e["data"]["verdict"], e["task"])
               for e in self.found()]
        self.assertEqual(got, [("adversary", "HIGH", "plugin/lib/fmhooks.py:2950", "reported", self.tid),
                               ("adversary", "MEDIUM", "plugin/lib/fmcli.py:12", "reported", self.tid),
                               ("edge", "LOW", "plugin/tests/x.py:3", "reported", self.tid)])

    def test_non_reviewer_logs_nothing(self):
        self.stop(agent="sampo:recon")
        self.assertEqual(self.found(), [])

    def test_a_report_that_names_no_task_logs_no_finding(self):  # T-8605: no task-less findings (601 in the ledger)
        path = os.path.join(self.tmp, "a2.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "message": {"role": "user", "content": "Review the diff."}}) + "\n")
        self.hook("SubagentStop", {"agent_id": "a2", "agent_type": "sampo:reviewer", "agent_transcript_path": path,
                                   "last_assistant_message": "## lens: edge\n- HIGH — a.py:3 — a stale lease — fix — high\n"})
        self.assertEqual(self.found(), [])
        unbound = [e for e in c.ledger_tail(c.find_project(self.repo), 200) if e["event"] == "reviewer_unbound"]
        self.assertEqual(len(unbound), 1)

    def test_cap_at_30(self):
        self.stop("\n".join(f"- LOW — a.py:{i} — issue {i} — fix — low" for i in range(50)))
        self.assertEqual(len(self.found()), 30)

    def test_rejected_is_not_a_defect_class_but_reported_is(self):
        self.stop("- HIGH — a.py:1 — a retry abort leaves partial state — fix — high\n"
                  "- HIGH — b.py:2 — wrong signal from stale state — fix — high")
        p = c.find_project(self.repo)
        lanes._classes_save(p, {lanes._finding_key("a retry abort leaves partial state"): "failopen",
                                lanes._finding_key("wrong signal from stale state"): "race"}, 0)
        self.assertEqual(len(lanes.defect_classes(p, ["a.py", "b.py"])), 2)
        self.fm("task", "finding", self.tid, "edge", "rejected", "a retry abort leaves partial state")
        out = "\n".join(lanes.defect_classes(p, ["a.py", "b.py"]))
        self.assertNotIn("fail-open", out)
        self.assertIn("race or stale capture", out)



class OneFindingReading(unittest.TestCase):  # T-5966: the verdict, the lane's rows and the past findings read a line alike
    FORMS = ("### HIGH — a.py:3 — x", "## high a.py:3 x", "**Finding 1 (HIGH)** a.py:3 x", "Finding 2 (MEDIUM): a.py:3 x",
             "Finding 3: HIGH — a.py:3 — x", "- **Finding 1 (HIGH)** — a.py:3 — x", "- a.py:3 — HIGH — x")

    def _research(self, lines):
        """A project folder whose research file for the edge lens says these lines: past findings read it."""
        import shutil
        import tempfile
        from types import SimpleNamespace
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        os.mkdir(os.path.join(tmp, "research"))
        with open(os.path.join(tmp, "research", "t0001-edge.md"), "w", encoding="utf-8") as f:
            f.write("## edge: ok\n" + "\n".join(lines) + "\n")
        return SimpleNamespace(dir=tmp, root=tmp)

    def test_the_three_readers_name_the_same_severity_and_place(self):
        import re
        from sampo import auditrun, cli
        for line in self.FORMS:
            with self.subTest(line=line):
                v, found = auditrun.parse("edge", f"## edge: ok\n{line}\n")
                self.assertEqual(v, "changes needed", line)
                sev = found[0][0]
                self.assertEqual([(s, w) for s, w, _ in found], [(sev, "a.py:3")], line)
                word, where, _ = lanes._finding(re.sub(r"[`*\[\]]", "", line))
                self.assertEqual((lanes._severity(word), where), (sev, "a.py:3"), line)
                self.assertEqual(cli._past_findings(self._research([line]), "edge"), ["a.py:3 x"], line)

    def test_count_lines_and_prose_are_no_finding_for_any_reader(self):
        from sampo import auditrun
        for line in ("- HIGH: 0", "- MEDIUM: none", "the HIGH-risk paths were not run", "a high cost to pay"):
            with self.subTest(line=line):
                self.assertIsNone(c.finding_reading(line), line)
                self.assertIsNone(lanes._finding(line), line)
                self.assertEqual(auditrun.parse("edge", f"## edge: ok\n{line}\n"), ("ok", []), line)

    def test_a_low_finding_is_no_past_finding(self):  # the reader reads LOW; the past findings keep HIGH only
        from sampo import cli
        self.assertEqual(c.finding_reading("- LOW — a.py:1 — nit")[0], "LOW")
        got = cli._past_findings(self._research(["- LOW — a.py:1 — nit", "- HIGH — a.py:2 — real"]), "edge")
        self.assertEqual(got, ["a.py:2 real"])


if __name__ == "__main__":
    unittest.main()
