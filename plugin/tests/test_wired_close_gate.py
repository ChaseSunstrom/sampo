"""T-6731 #17. A close must account for every new API, even when several have the same short name."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/wired.py
import os
from unittest import mock

from test_close_one_view import Base, MASTER
from test_wired import VERB_FILES, build
from sampo import core as c, triggers, wired


class MultiModule(Base):
    def setUp(self):
        super().setUp()
        build(os.path.join(self.repo, "plugin"), VERB_FILES)
        self.put({"MASTER.md": MASTER.replace("## 4.", "| \x60plugin/lib/\x60 | code |\n## 4.")})
        self.put({"plugin/lib/sampo/night.py": "def jobs(p): return []\n"})
        self.git("add", "-A")
        self.git("commit", "-qm", "entry points")
        self.tid, _ = self.task("plugin/lib/sampo")
        self.put({f"plugin/lib/sampo/{name}.py": "def export(): return 1\n" for name in ("left", "right")})

    def test_short_opt_in_never_waives_two_modules(self):
        task = self.brief(self.tid)
        task.set_section("Approach", "opt-in: export — a third party loads this explicitly")
        c.save_brief(self.p, task)
        for verb in (("done",), ("finish", "--dry", "--audit", "self", "--run", "true")):
            result = self.fm("task", verb[0], self.tid, *verb[1:], check=False)
            text = result.stdout + result.stderr
            self.assertIn("left.export", text)
            self.assertIn("right.export", text)
            self.assertIn("unwired waived:", text)
        self.assertFalse(c.ledger_events(self.p, ("run", "task_done")))
        task.set_section("Approach", "opt-in: left.export — a third party loads this explicitly")
        gap, = wired.safe_gaps(self.p, task)
        self.assertIn("right.export", gap)
        self.assertNotIn("left.export", gap)

    def test_waiver_handoff_is_atomic_per_target_across_an_interrupted_close(self):
        target = self.fm_json("task", "new", "Connect both APIs", "--type", "FEATURE", "--tier", "S",
                              "--ac", "reachable :: true", "--step", "connect")["id"]
        self.fm("task", "log", self.tid, f"unwired waived: callers will land together in {target}")
        source = self.brief(self.tid)
        review = wired._close_rows(self.p, source)
        self.assertEqual(len(review), 2)
        with c.lock(self.p.dir), mock.patch.object(c, "save_brief", wraps=c.save_brief) as saves:
            for _ in range(2):
                self.assertEqual(wired.safe_gaps(self.p, source, review=review, apply=True), [])
            saves.assert_called_once()
        host = self.brief(target)
        items = triggers.follow_items(host)
        self.assertEqual(len({i["key"] for i in items}), 2)
        self.assertTrue(all(i["mark"] == " " for i in items))
        self.assertTrue(triggers.follow_gaps(self.p, host))

    def test_new_verb_hidden_in_a_multiline_call_must_be_reached_by_an_actual_job(self):
        path = "plugin/lib/sampo/cli.py"
        self.put({path: VERB_FILES["lib/sampo/cli.py"] + "    add(\n        'hourly', lazy('sampo.left', 'export'))\n"})
        source = self.brief(self.tid)
        names = [r["name"] for r in wired._close_rows(self.p, source)]
        self.assertCountEqual(names, ["export", "export", "hourly"])
        self.put({"plugin/lib/sampo/night.py": "def jobs(p): return [('hourly', ['hourly', '--check'], 0)]\n"})
        gaps = wired.safe_gaps(self.p, source)
        self.assertEqual(len(gaps), 1)
        self.assertIn("right.export", gaps[0])
