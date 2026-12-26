"""T-14634. Lead-facing previews retain the complete step in the task."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/core.py plugin/lib/sampo/hooks.py
import contextlib
import io
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c, mandate


STEP = "Start here " + "a" * (32768 - len("Start here END")) + "END"
LOOKUP = "sampo task show T-0001 --section Steps"
STAMP = "2000-01-02T03:04:05Z"


class LeadViews(ForemanTestCase):
    def test_preview_and_lossless_step_lookup(self):
        self.fm("task", "new", "Sample", "--type", "FEATURE", "--tier", "S",
                "--step", "first", "--step", STEP, "--ac", "ready", "--focus")
        done = self.fm("task", "step", "T-0001", "done", "1", "--evidence", "fixture", "recorded").stdout
        self.fm("checkpoint", "--note", "Keep this human note")
        resume = self.fm("resume", "--no-check").stdout
        brief = self.fm("state", "--brief").stdout
        for label, text in (("done", done), ("resume", resume), ("brief", brief)):
            with self.subTest(view=label):
                self.assertLess(len(text.encode()), 1600)
                self.assertIn("2/2", text)
                self.assertIn("Start here", text)
                self.assertIn(LOOKUP, text)
        self.assertIn("Keep this human note", resume)
        raw = self.fm_json("resume", "--no-check")
        self.assertEqual(raw["step"]["text"], STEP)
        self.assertIn(STEP, raw["resume"])
        self.assertIn(STEP, self.fm("task", "show", "T-0001", "--section", "Steps").stdout)
        self.assertIn(STEP, self.fm("state").stdout)


class CheckpointText(unittest.TestCase):
    def display(self, text, body):
        info = {"id": "T-0001", "title": "Sample", "type": "FEATURE", "tier": "S", "path": "fixture.md",
                "step": {"n": 1, "of": 2, "text": text}, "resume": body, "stale": []}
        output = io.StringIO()
        with mock.patch.object(cli, "resolve"), mock.patch.object(c, "resume_info", return_value=info), \
                mock.patch.object(c, "find_brief") as find, mock.patch.object(cli, "_tried", return_value=(1, [])), \
                mock.patch.object(mandate, "goal_line", return_value="Goal: keep it"), contextlib.redirect_stdout(output):
            find.return_value.section.return_value = "A note"
            cli.cmd_resume(SimpleNamespace(no_check=True))
        return output.getvalue()

    def test_only_identical_automatic_step_text_is_redundant(self):
        row = f"- {STAMP} step 1/2: short step"
        out = self.display("short step", f"{row}\n<!-- auto -->\n{row}\n- git: fixture")
        self.assertIn("Resume T-0001 [FEATURE S] Sample — step 1/2: short step", out)
        self.assertEqual(out.count(row), 1)  # the user's copy survives
        self.assertEqual(out.count(STAMP), 2)
        for item in ("- git: fixture", "Goal: keep it", "A note"):
            self.assertIn(item, out)

    def test_different_checkpoint_step_or_unmarked_row_stays(self):
        for row in (f"- {STAMP} step 1/2: earlier", f"- {STAMP} step 2/2: current",
                    f"- {STAMP} step 1/3: current", "human step 1/2: current"):
            self.assertIn(row, self.display("current", f"<!-- auto -->\n{row}"))
        row = f"- {STAMP} step 1/2: current"
        self.assertIn(row, self.display("current", row))

    def test_limit_includes_the_lookup(self):
        for tid in ("T-0001", "T-" + "1" * 300):
            for text in (STEP, "🚲" * 230):
                self.assertLessEqual(len(c.step_preview(tid, {"text": text}).encode()), 240)
        short = "🚲" * 60
        self.assertEqual(c.step_preview("T-0001", {"text": short}), short)

    def test_multibyte_preview_is_bounded_and_whole(self):
        out = self.display("🚲" * 230, "")
        self.assertLess(len(out.encode()), 450)
        self.assertIn("🚲", out)
        self.assertIn(LOOKUP, out)
        self.assertNotIn("�", out)


class SessionPreview(unittest.TestCase):
    def context(self, text, checkpoint=None, budget=1500, resume_id="T-0001"):
        from sampo import cost, foresight, hooks, map as smap, risk
        p = SimpleNamespace(slug="fixture", root="/fixture")
        active = {"id": "T-0001", "type": "FEATURE", "tier": "S", "title": "Sample", "path": "fixture.md",
                  "step": {"n": 1, "of": 2, "text": text}}
        sd = {"active": active, "queue": [], "inbox": [], "cycles": [], "sensitive": False, "drive": False,
              "paused": False}
        prior = text if checkpoint is None else checkpoint
        resume = f"Keep the handoff\n<!-- auto -->\n- {STAMP} step 1/2: {prior}\n- git: fixture\n- Goal: keep it"
        info = {"id": resume_id, "resume": resume}
        with mock.patch.multiple(c, read_meta=lambda p: {}, fallback_marker=lambda: False,
                                 resume_info=lambda p: info, skill_for=lambda *_: "",
                                 next_for=lambda *a, **kw: (None, "executing", "verify the result")), \
                mock.patch.object(hooks.os.path, "lexists", return_value=True), \
                mock.patch.multiple(foresight, lines=lambda p: [], pile_lines=lambda sd: []), \
                mock.patch.object(cost, "burn_line", return_value=""), \
                mock.patch.object(risk, "collision_line", return_value=""), \
                mock.patch.object(smap, "compact", return_value=""):
            return hooks.session_context(p, sd, budget=budget)

    def test_long_step_keeps_the_action_and_handoff(self):
        out = self.context(STEP)
        self.assertLess(len(out.encode()), 600)
        for text in ("T-0001", "step 1/2: Start here", LOOKUP, "Brief: fixture.md", "Next: verify the result",
                     "Keep the handoff", "git: fixture", "Goal: keep it", STAMP):
            self.assertIn(text, out)
        self.assertEqual(out.count("Start here"), 1)

    def test_only_remove_matching_checkpoint_text(self):
        self.assertEqual(self.context("short step").count("short step"), 1)
        self.assertIn("earlier step", self.context("short step", checkpoint="earlier step"))
        self.assertEqual(self.context("short step", resume_id="T-0002").count("short step"), 2)

    def test_unicode_stays_within_the_existing_byte_budget(self):
        out = self.context("🚲" * 900, budget=500)
        self.assertLessEqual(len(out.encode()), 500)
        self.assertIn("Next: verify the result", out)
        self.assertIn(LOOKUP, out)
        self.assertNotIn("�", out)
