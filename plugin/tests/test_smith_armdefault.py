"""T-5071 (T-4313 c2): a local model's default thinking arm falls back to the A/B pick. think_arm answers the arm the exam
kept ("native" or "off"); when the exam kept none, it answers what armpick.pick_arm names over the state's local-runs rows,
and think_ran (the arm a run is stamped with) follows it. The exam's kept arm still wins, a tie or too few measured tasks
pick nothing (the local default, off, applies), and a missing or unreadable rows file is no error. Stub rows in a temp
state: no model is called."""
# map-links: plugin/lib/sampo/smith.py
import json
import os
import tempfile
import time
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)

from sampo import smith

M = "qwen-local"
LOCAL = {"name": M, "kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen"}
CLOUD = {"name": "big", "kind": "openai", "base_url": "https://api.example.com/v1", "model": "big"}


def row(task, arm, passed, model=M):
    return {"task": task, "model": f"{model}+{arm}", "criteria": 1, "commits": 1, "calls": 5, "stop": "done",
            "passed": passed, "ts": "2026-11-01T00:00:00Z"}


NATIVE_WINS = ([row(f"t{i}", "native", True) for i in range(3)] + [row(f"t{i}", "off", i == 0) for i in range(3)])
OFF_WINS = ([row(f"t{i}", "off", True) for i in range(3)] + [row(f"t{i}", "native", i == 0) for i in range(3)])


class ArmDefault(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = os.path.join(tmp.name, "state")
        os.makedirs(self.state)
        patch = mock.patch.dict(os.environ, {"FOREMAN_STATE": self.state})
        patch.start()
        self.addCleanup(patch.stop)

    def rows(self, rows, text=None):
        with open(os.path.join(self.state, "local-runs.jsonl"), "w", encoding="utf-8") as f:
            f.write(text if text is not None else "".join(json.dumps(r) + "\n" for r in rows))

    def kept(self, arm, model=M):
        with open(os.path.join(self.state, smith.THINK_FILE), "w", encoding="utf-8") as f:
            json.dump({model: {"arm": arm, "run": "s1-001", "native": 4, "off": 3, "ts": time.time()}}, f)

    def test_with_no_kept_arm_and_no_rows_the_arm_is_none(self):
        self.assertEqual(smith.think_arm(M), "")
        self.assertEqual(smith.think_ran(LOCAL, None), "off", "the local default stays off")

    def test_the_picked_arm_is_used_when_the_exam_kept_none(self):
        self.rows(NATIVE_WINS)
        self.assertEqual(smith.think_arm(M), "native")
        self.assertEqual(smith.think_ran(LOCAL, None), "native")
        self.rows(OFF_WINS)
        self.assertEqual(smith.think_arm(M), "off")
        self.assertEqual(smith.think_ran(LOCAL, None), "off")

    def test_the_exams_kept_arm_still_wins_over_the_pick(self):
        self.rows(NATIVE_WINS)
        self.kept("off")
        self.assertEqual(smith.think_arm(M), "off")
        self.assertEqual(smith.think_ran(LOCAL, None), "off")
        self.rows(OFF_WINS)
        self.kept("native")
        self.assertEqual(smith.think_arm(M), "native")
        self.assertEqual(smith.think_ran(LOCAL, None), "native")

    def test_a_reason_given_still_wins_and_a_cloud_profile_is_as_given(self):
        self.rows(NATIVE_WINS)
        self.assertEqual(smith.think_ran(LOCAL, "off"), "off")
        self.assertEqual(smith.think_ran(CLOUD, None), "native")

    def test_a_tie_or_too_few_tasks_pick_nothing(self):
        self.rows([row("a", "native", True), row("a", "off", True), row("b", "native", False), row("b", "off", False)])
        self.assertEqual(smith.think_arm(M), "", "a tie")
        self.rows([row("a", "native", True), row("a", "off", False)])
        self.assertEqual(smith.think_arm(M), "", "one measured task an arm is short of the minimum")

    def test_unpaired_results_cannot_choose_the_default(self):
        self.rows([row(f"t{i}", "native", True) for i in range(4)] +
                  [row(f"u{i}", "off", False) for i in range(4)])
        self.assertEqual(smith.think_arm(M), "")
        self.rows(NATIVE_WINS + [row(f"extra{i}", "off", True) for i in range(10)])
        self.assertEqual(smith.think_arm(M), "native")

    def test_unchanged_rows_are_read_once_and_a_replacement_invalidates_the_cache(self):
        from sampo import localruns
        self.rows(NATIVE_WINS)
        with mock.patch.object(localruns, "read_rows", wraps=localruns.read_rows) as read:
            self.assertEqual(smith.think_arm(M), "native")
            self.assertEqual(smith.think_ran(LOCAL, None), "native")
            self.assertEqual(read.call_count, 1)
            old = os.path.join(self.state, "local-runs.jsonl")
            os.rename(old, old + ".previous")
            self.rows(OFF_WINS)
            self.assertEqual(smith.think_arm(M), "off")
            self.assertEqual(read.call_count, 2)

    def test_oversized_rows_do_not_trigger_a_scan(self):
        from sampo import localruns
        self.rows(NATIVE_WINS)
        with mock.patch.object(localruns, "MAX_CHARS", 30), mock.patch.object(localruns, "read_rows") as read:
            self.assertEqual(smith.think_arm(M), "")
            read.assert_not_called()

    def test_redirected_files_cannot_override_the_default(self):
        self.rows(NATIVE_WINS)
        self.assertEqual(smith.think_arm(M), "native")
        path = os.path.join(self.state, "local-runs.jsonl")
        os.rename(path, path + ".previous")
        os.symlink(path + ".previous", path)
        self.assertEqual(smith.think_arm(M), "")

    def test_rows_of_another_model_pick_nothing_for_this_one(self):
        self.rows([r | {"model": r["model"].replace(M, "other")} for r in NATIVE_WINS])
        self.assertEqual(smith.think_arm(M), "")

    def test_an_unreadable_rows_file_is_no_error(self):
        self.rows(None, text="not json\n\x00\n[1, 2]\n{\n")
        self.assertEqual(smith.think_arm(M), "")
        os.remove(os.path.join(self.state, "local-runs.jsonl"))
        os.mkdir(os.path.join(self.state, "local-runs.jsonl"))
        self.assertEqual(smith.think_arm(M), "")

    def test_a_lapsed_budget_arm_hands_back_to_the_pick_when_the_displaced_arm_was_none(self):
        old = time.time() - (smith.THINK_LAPSE_DAYS + 1) * 86400
        with open(os.path.join(self.state, smith.THINK_FILE), "w", encoding="utf-8") as f:
            json.dump({M: {"arm": "off", "run": "budget", "budget": {"was": "", "ts": old}}}, f)
        self.rows(NATIVE_WINS)
        self.assertEqual(smith.think_arm(M), "native")

    def test_a_call_starts_thinking_when_the_pick_is_native_and_off_by_default_otherwise(self):
        import types
        run = types.SimpleNamespace(reason=None, think_noted=False, budget_off=(), think_floor={},
                                    emit=lambda *a, **k: None)
        kw = {"max_tokens": 8192}
        self.assertEqual(smith.think_start(run, LOCAL, dict(kw))[1], "local default", "no rows: the default")
        self.rows(NATIVE_WINS)
        got, why = smith.think_start(run, LOCAL, dict(kw))
        self.assertEqual((why, "think" in got), ("", False), "the picked native arm leaves the call as given")
        self.rows(OFF_WINS)
        self.assertEqual(smith.think_start(run, LOCAL, dict(kw))[1], "local default")


if __name__ == "__main__":
    unittest.main()
