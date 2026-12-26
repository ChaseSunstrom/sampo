"""T-5130. Run the local Steward workflow on one fixture without changing authority."""
# map-links: plugin/lib/sampo/steward.py, plugin/lib/sampo/steward_exam.py, plugin/lib/sampo/steward_head.py, plugin/lib/sampo/cli.py, docs/steward.md
import argparse
import json
from pathlib import Path
from unittest import mock

from helpers import PLUGIN, cpu_scale
from test_hooks import HookCase
from sampo import cli, core as c, measure, models, steward_head as head


class LocalSteward(HookCase):
    def test_documented_actions_heads_and_measures_follow_the_cli_registries(self):
        doc = (Path(PLUGIN).parent / "docs/steward.md").read_text()
        subs = next(a for a in cli.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
        actions = next(a.choices for a in subs.choices["steward"]._actions if a.dest == "action")
        for action in actions:
            self.assertIn("sampo steward " + action, doc)
        for key in (*head.HEADS, *(name for name in measure.MEASURES if name.startswith("steward-"))):
            self.assertIn(key, doc)

    def test_train_exam_decide_audit_and_rank_keep_their_shadow_contract(self):
        self.fm("init")
        tid = self.task("Check parser grammar handling", scope=["parser.py"])
        p = self.project()
        Path(self.repo, "parser.py").write_text("def parse(word):\n    return word.strip()\n")
        before = self.fm_json("audit", "prep", tid)["lenses"]
        for day in range(1, 21):
            stamp = f"2026-01-{day:02d}T10:00:00Z"
            text, typ = ("repair broken grammar", "FIX") if day % 2 else ("add export option", "FEATURE")
            done = c.Brief.new(f"T-{800 + day:04d}", text, typ, "S", status="done")
            done.meta.update(finder="demo", created=stamp, updated=stamp)
            c.save_brief(p, done, touch=False)
            c.log_event(p, "task_done", task=done.id, ts=stamp, data=dict(type=typ, changed=day))
            drop = c.Brief.new(f"T-{900 + day:04d}", "orphan untested", "FIX", "S", status="dropped")
            drop.meta.update(finder="demo", created=stamp, updated=stamp)
            c.save_brief(p, drop, touch=False)
            c.log_event(p, "task_drop", task=drop.id, ts=stamp, data={"reason": "duplicate of " + done.id})
            for lens in c.AUDIT_LENSES:
                c.log_event(p, "audit", task=done.id, ts=stamp,
                            data=dict(lens=lens, result="fixed the parse" if day % 2 else "no issues found"))
        self.fm("steward", "train")
        exam = self.fm_json("steward", "exam")
        with mock.patch.object(models, "registry", side_effect=AssertionError), \
                mock.patch.object(models, "complete", side_effect=AssertionError):
            answer = models.decide("steward-intake-type", "repair broken grammar", head.HEADS["intake-type"],
                                   rule=lambda _: ("FEATURE", .7), p=p)
        self.assertEqual((answer["backend"], answer["choice"]), ("rule", "FEATURE"))
        self.assertEqual(self.fm_json("audit", "prep", tid)["lenses"], before)
        root = Path(self.tmp, "source")
        root.mkdir()
        (root / "app.py").write_text("def orphan(x):\n    return x\n")
        (root / "test_app.py").write_text("def test_example():\n    assert True\n")
        result = self.fm("find", str(root), "--rank", "--json", check=False)
        self.assertEqual(result.returncode, 1, result.stderr)
        lead, = json.loads(result.stdout)["findings"]
        self.assertEqual(lead["steward"]["choice"], "noise")
        status = self.fm_json("steward", "status")
        self.assertEqual(status["exam"], exam["run"])
        bound = 5 * cpu_scale()
        for name in head.HEADS:
            with self.subTest(head=name):
                self.assertIsNotNone(head.load(p, name))
                score = exam["heads"][name]
                self.assertGreater(score["test"], 0)
                self.assertLess(score["p50_ms"], bound)
                self.assertEqual(status["heads"][name]["p50_ms"], score["p50_ms"])
