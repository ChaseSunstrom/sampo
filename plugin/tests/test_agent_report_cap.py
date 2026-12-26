"""T-5598: a subagent's final report is capped at 1500 characters, and the rest of its work goes to a file the report
names. The reports averaged 3.8k characters (365 a day, ~0.9M input tokens a day re-read by the parent); the cap is
the agent files' report contract, because a SubagentStop hook is async and can't change the text the parent sees."""
import glob
import os
import re
import unittest

from helpers import PLUGIN, ForemanTestCase, read_text
from sampo import lanes as slanes

AGENTS = os.path.join(PLUGIN, "agents")
REPORT_LINE = re.compile(r"(?m)^(?:Report in|Output|Return)\b[^\n]*(?:(?:1500|3000) characters|\d+ words per line)")  # T-6162: the builder's is 3000; T-12160: scout and recon cap per line
WRITES_THE_REST = ("builder", "reproducer")  # the two agents that can write .fm-scratch/ and name it


def _body(path):
    return read_text(path).split("---", 2)[2]


def _report(body):
    """The report paragraph: from the line that caps it to the next blank line."""
    m = REPORT_LINE.search(body)
    if not m:
        return ""
    return body[m.start():].split("\n\n", 1)[0]


class RepoShapeScansRequired(ForemanTestCase):
    """T-7963: the Sampo builder reports each cheap scan. Its report never proves a check ran."""
    clean = "SCANS test_left_out=PASS test_docs=PASS test_run.EnvClassified=PASS"

    def test_omitted_duplicate_failed_or_unreported_results_are_flagged(self):
        self.assertIn(self.clean, slanes.repo_rules())
        self.assertFalse(slanes.scan_report_gaps(self.clean))
        for report in ("", "test_left_out test_docs test_run.EnvClassified",
                       self.clean.replace(" test_docs=PASS", ""), self.clean.replace("test_docs=PASS", "test_docs=FAIL"),
                       self.clean + "\n" + self.clean, self.clean.replace("test_docs", "test_docs_other")):
            self.assertIn("test_docs", " ".join(slanes.scan_report_gaps(report)), report)

    def test_only_a_sampo_builder_return_gets_the_flag_and_a_restart_clears_it(self):
        from unittest import mock
        from sampo import core as c, hooks
        self.fm("init")
        self.fm("task", "new", "Build", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "do it")
        p = c.find_project(self.repo)
        b = c.find_brief(p, "T-0001")
        b.meta["lane"] = os.path.join(self.tmp, "agent-a1b2c3")
        os.mkdir(b.meta["lane"])
        c.save_brief(p, b)
        pl = {"agent_type": "sampo:builder", "agent_id": "a1b2c3", "cwd": self.repo}
        with mock.patch.object(hooks, "_report_refusals", return_value=[]), mock.patch.object(slanes, "return_tip", return_value=""):
            for here, agent, report, flag in ((True, "builder", "", True), (True, "builder", self.clean, False),
                                               (False, "builder", "", False), (True, "fixer", "", False)):
                packet = dict(pl, agent_type="sampo:fm-" + agent, last_assistant_message=report)
                with mock.patch.object(slanes, "repo_here", return_value=here):
                    hooks._mark_builder(packet, True)
                meta = c.find_brief(p, b.id).meta
                self.assertEqual("test_docs" in " ".join(meta["report_refusals"]), flag, meta["report_refusals"])
                self.assertEqual("test_docs" in " ".join(meta["verify_gaps"]), flag)
                hooks._mark_builder(packet, False)
                self.assertNotIn("report_refusals", c.find_brief(p, b.id).meta)


class ReportCap(unittest.TestCase):
    def test_every_agent_caps_its_report(self):
        paths = sorted(glob.glob(os.path.join(AGENTS, "*.md")))
        self.assertGreaterEqual(len(paths), 6, paths)
        for path in paths:
            with self.subTest(agent=os.path.basename(path)):
                body = _body(path)
                self.assertRegex(body, REPORT_LINE, "the report line must cap the report at 1500 characters")
                self.assertNotIn("400 words", body, "the old word cap is replaced, not kept beside the new one")

    def test_builder_and_reproducer_return_one_shape_and_write_no_report_file(self):
        # T-5963: Claude Code refuses a subagent's Write to report.md ("return findings as text"); no rename gets past
        # it. T-6162: the message is one shape at most 3000 characters, evidence lives in state, close lines are trailers.
        # T-6162 review: only the builder has the 3000 shape; the reproducer keeps its own 1500 cap
        for name, cap in (("builder", "3000"), ("reproducer", "1500")):
            with self.subTest(agent=name):
                body = _body(os.path.join(AGENTS, f"{name}.md"))
                report = _report(body)
                self.assertRegex(report, f"at most {cap} characters", "the message is capped at its agent's cap")
                self.assertNotIn(".fm-scratch/report", body, "no report file: the harness refuses the write")
        builder = _body(os.path.join(AGENTS, "builder.md"))
        self.assertIn("trailer", builder.split("\n\nReport in")[0], "the close lines go on the tip commit")
        self.assertIn("Evidence already lives in state", builder, "the evidence lives in state")  # T-6158: Sampo records it
        self.assertIn("one compact ✓/✗ line", _report(builder), "each evidence line is compact: one line per criterion")

    def test_the_brief_the_builder_reads_asks_for_the_same_compact_evidence_lines(self):  # T-7491
        from sampo import core as c
        self.assertIn("one compact ✓/✗ line per criterion", c.REPORT_SHAPE)

    def test_the_builder_report_paragraph_still_splits_the_contract(self):
        # lanes.contract and the contract tests cut the rules at "\n\nReport in": the cap line must keep that opening
        body = _body(os.path.join(AGENTS, "builder.md"))
        self.assertEqual(body.count("\n\nReport in"), 1)
        self.assertTrue(_report(body).startswith("Report in"))

    def test_the_reviewer_marks_every_lens_it_cut_short(self):
        # the cap may drop finding lines: the finding lines are never cut, and a lens that leaves any out says so
        body = _body(os.path.join(AGENTS, "reviewer.md"))
        self.assertIn("+N more omitted", body)
        self.assertIn("finding lines are never cut", body)


class ScoutMeasurement(unittest.TestCase):
    MEASURE = os.path.join(PLUGIN, "measurements", "T-12160.txt")

    def test_every_lookup_has_a_before_and_an_after_reply_size(self):
        # T-12160 review: subagent_tokens counts the prompt too, so the record holds the reply's bytes per lookup and arm
        text = read_text(self.MEASURE)
        records = re.findall(r"(?m)^lookup (\d) (before|after) reply_bytes=(\d+)", text)
        self.assertEqual(sorted((n, arm) for n, arm, _ in records),
                         [(n, arm) for n in "123" for arm in ("after", "before")], text)
        self.assertTrue(all(int(size) > 0 for _, _, size in records), records)


class ReviewerOmitted(unittest.TestCase):
    PROSE = "Context for this lens, said once. " * 40  # a reviewer's prose that fills the cap

    def test_a_report_cut_at_the_cap_with_an_omitted_high_is_not_clean(self):
        # the HIGH was cut at the cap and the lens says so: it must not be recorded as "approve, 0 findings"
        msg = ("**Verdict** — changes needed.\n\n## lens: intent\n- LOW — `f.py:1` — a name — rename — low\n\n"
               f"## lens: adversary\n{self.PROSE}\n+1 more omitted\n")
        self.assertLessEqual(len(self.PROSE), 1500)
        self.assertEqual(slanes.reviewer_findings(msg), [("intent", "LOW", "f.py:1", "a name")])
        self.assertEqual(slanes.reviewer_lenses(msg), {"intent": 1}, "adversary lost a HIGH: left out, not clean")

    def test_every_spelling_of_the_omitted_line_marks_its_lens(self):
        for line in ("- +1 more omitted", "**+2 more omitted**", "+3 more omitted — the rest are LOW"):
            with self.subTest(line=line):
                msg = f"**Verdict** — approve.\n\n## lens: adversary\n{self.PROSE}\n{line}\n\n## lens: intent\nNo findings.\n"
                self.assertEqual(slanes.reviewer_lenses(msg), {"intent": 0})

    def test_a_lens_with_nothing_omitted_is_still_recorded(self):
        msg = f"**Verdict** — approve.\n\n## lens: adversary\n{self.PROSE}\n\n## lens: intent\nNo findings.\n"
        self.assertEqual(slanes.reviewer_lenses(msg), {"adversary": 0, "intent": 0})
