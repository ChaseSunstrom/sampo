"""T-5123. The steward can add an audit lens after its own opt-in. It cannot relax a review floor."""
# map-links: plugin/lib/sampo/steward_gate.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/steward_head.py
import json
from pathlib import Path
from unittest import mock

import helpers
from test_hooks import HookCase
from sampo import core as c, models


class StewardGate(HookCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.module = "parser/grammar.py"
        self.tid = self.task("Check parser grammar handling", scope=[self.module])
        self.p = self.project()
        path = Path(self.repo, self.module)
        path.parent.mkdir()
        path.write_text("def parse(word):\n    return word.strip()\n")

    def record(self, lens, action="live", exam="s21-009"):
        if exam != "none":
            helpers.recorded_run(self.p, exam)
        with Path(self.p.dir, "decisions.md").open("a") as f:
            f.write(f"| 2026-12-01 | model-{action}: steward-audit-{lens}: exam {exam} | local fixture | |\n")

    def plant(self, *, lenses=("adversary", "operator"), n=10, repeated=False, reverse=False):
        for i in range(n):
            hit = bool(i % 2)
            tid = "T-0800" if repeated else f"T-{800 + i:04d}"
            b = c.Brief.new(tid, "Check parser grammar handling" if hit else "Write launch notes", "FIX", "S", status="done")
            b.meta["scope"] = [self.module if hit else "notes/launch.txt"]
            b.set_section("Raw request", "> sample private input")
            Path(self.p.dir, "tasks", tid + ".md").write_text(b.render())
            found = not hit if reverse and i >= n * .8 else hit
            for lens in lenses:
                c.log_event(self.p, "audit", task=tid, data=dict(lens=lens, result="fixed the parse" if found else "no issues found"))

    def prep(self, *args, **env):
        proc = self.fm("audit", "prep", self.tid, "--json", *args, env=env)
        return json.loads(proc.stdout)

    def test_shadow_keeps_the_rule_list_and_records_no_private_text(self):
        baseline = self.prep()
        self.plant()
        after = self.prep()
        self.assertEqual(after["lenses"], baseline["lenses"])
        self.assertEqual(after["depth_why"], baseline["depth_why"])
        rows = [json.loads(line) for line in Path(self.p.dir, models.SHADOW).read_text().splitlines()]
        rows = [r for r in rows if r["use"].startswith("steward-audit-")]
        self.assertEqual({r["use"] for r in rows}, {"steward-audit-adversary", "steward-audit-operator"})
        self.assertTrue(all(r["task"] == self.tid and "hit" in r["input"] for r in rows))
        self.assertNotIn("sample private input", json.dumps(rows))

    def test_only_a_held_out_per_lens_promotion_adds_review_and_keeps_every_floor(self):
        baseline = self.prep()["lenses"]
        self.assertNotIn("operator", baseline)
        self.plant()
        self.record("adversary")
        self.record("operator", exam="none")
        first = self.prep()
        self.assertEqual(first["lenses"].count("adversary"), 1)
        self.assertIn("adversary", " ".join(first["depth_why"]))
        self.assertNotIn("operator", first["lenses"])
        self.record("operator")
        live = self.prep()
        self.assertEqual(live["lenses"], baseline + ["operator"])
        self.assertIn("operator", " ".join(live["depth_why"]))
        self.assertIn("operator", Path(live["brief"]).read_text().lower())
        text = self.fm("audit", "prep", self.tid).stdout
        self.assertIn("Steward", text)
        self.assertIn("held-out", text)
        full = self.prep(FOREMAN_REVIEW_DEPTH="full")
        self.assertTrue(set(c.DEFAULT_LENSES) <= set(full["lenses"]))
        self.assertEqual(full["lenses"].count("operator"), 1)
        self.record("operator", action="shadow")
        self.assertEqual(self.prep()["lenses"], baseline)

    def test_no_history_duplicate_rows_or_losing_holdout_cannot_add_a_lens(self):
        self.record("operator")
        baseline = self.prep()["lenses"]
        self.assertNotIn("operator", baseline)
        self.plant(lenses=["operator"], repeated=True)
        self.assertEqual(self.prep()["lenses"], baseline)
        self.plant(lenses=["operator"], reverse=True)
        self.assertEqual(self.prep()["lenses"], baseline)

    def test_repeated_findings_for_one_small_module_cite_the_adversary_once(self):
        from sampo import steward_gate
        self.record("adversary")
        for i in range(6):
            tid = f"T-{900 + i:04d}"
            b = c.Brief.new(tid, "Tighten parser grammar", "FIX", "S", status="done")
            Path(self.p.dir, "tasks", tid + ".md").write_text(b.render())
            c.log_event(self.p, "audit", task=tid, data=dict(lens="adversary", files=[self.module], result="fixed edge case"))
        b = c.find_brief(self.p, self.tid)
        diff = f"diff --git a/{self.module} b/{self.module}\n"
        self.assertIn("adversary", steward_gate.pick(self.p, b, [], diff))
        data = self.prep()
        self.assertEqual(data["lenses"].count("adversary"), 1)
        self.assertIn("6 of 6", " ".join(data["depth_why"]))

    def test_project_only_local_pick_respects_scope_and_explicit_lens_filter(self):
        from sampo import steward_gate
        self.plant()
        self.record("operator")
        b = c.find_brief(self.p, self.tid)
        with mock.patch.object(models, "decide", side_effect=AssertionError("no backend")), \
                mock.patch.object(c, "load_briefs", side_effect=AssertionError("no full brief scan")):
            self.assertIn("operator", steward_gate.pick(self.p, b, [self.module], ""))
            self.assertEqual(steward_gate.pick(self.p, b, ["other/grammar.py"], ""), {})
        data = json.loads(self.fm("steward", "gate", self.tid, "--json").stdout)
        self.assertIn("operator", data["picks"])
        self.assertEqual(self.prep("--lens", "adversary")["lenses"], ["adversary"])
