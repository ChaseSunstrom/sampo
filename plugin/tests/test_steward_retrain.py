"""T-5125. Only verified closes trigger one bounded, project-local steward update."""
# map-links: plugin/lib/sampo/steward_retrain.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/cli.py
import contextlib
import io
import json
import os
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c, steward, steward_head as head, steward_retrain as rt


class Retrain(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.env = self.enterContext(mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="",
                                                     FOREMAN_STEWARD_RETRAIN="", FOREMAN_STEWARD_CLOSES="20"))
        self.strain = self.enterContext(mock.patch.object(c, "host_strain", return_value=None))

    def close(self, i):
        tid = f"T-{i:04d}"
        b = c.Brief.new(tid, f"Fix parser row {i}", "FIX", "S", status="done")
        Path(self.p.dir, "tasks", tid + ".md").write_text(b.render())
        c.log_event(self.p, "task_done", task=tid, data={"changed": 1, "type": "FIX"})

    def test_nineteen_closes_only_count_and_nonfinished_work_never_counts(self):
        c.log_event(self.p, "steward_train")
        for i in range(1, 20):
            self.close(i)
        for event in ("task_drop", "task_verifying", "task_block", "task_done_in"):
            c.log_event(self.p, event, task="T-0099")
        with mock.patch.object(c, "load_briefs", side_effect=AssertionError("no brief reads")), \
                mock.patch.object(rt, "_spawn") as launch:
            self.assertFalse(rt.maybe(self.p))
            launch.assert_not_called()
        self.strain.assert_not_called()
        self.assertEqual(rt.run(self.p)["closes"], 19)

    def test_kth_close_detaches_low_priority_bounded_train_without_touching_the_checkout(self):
        for i in range(1, 21):
            self.close(i)
        before = self.fm("steward", "retrain", "--json", env={"FOREMAN_NO_BACKGROUND": "1"})
        self.assertTrue(json.loads(before.stdout)["due"])
        proc = rt.maybe(self.p)
        self.assertIsNotNone(proc)
        self.assertEqual(proc.wait(timeout=25), 0)
        events = c.ledger_events(self.p, ["steward_train"])
        self.assertEqual(len(events), 1)
        data = events[0]["data"]
        self.assertEqual(data["nice"], 19)
        self.assertEqual(data["timeout_s"], rt.TIMEOUT_S)
        self.assertTrue(data["detached"])
        self.assertEqual(set(data["heads"]), set(head.HEADS))
        self.assertEqual(data["heads"]["intake-type"], 20)
        self.assertFalse(Path(self.repo, "research").exists())
        self.assertEqual(steward.classify(self.p, "Fix parser row")["trained_on"], 20)
        self.assertFalse(rt.due(self.p))
        self.assertEqual(rt.run(self.p)["closes"], 0)
        for name in head.HEADS:
            self.assertIsNotNone(head.load(self.p, name), name)

    def test_close_while_worker_is_starting_does_not_unlock_the_inherited_lease(self):
        self.env["FOREMAN_STEWARD_CLOSES"] = "1"
        self.close(1)
        held = []
        def spawn(p, fd):
            held.append(os.dup(fd))
            return "detached"
        with mock.patch.object(rt, "_spawn", side_effect=spawn) as run:
            try:
                self.assertEqual(rt.maybe(self.p), "detached")
                self.close(2)
                self.assertFalse(rt.maybe(self.p))
                self.assertEqual(run.call_count, 1)
            finally:
                for fd in held:
                    os.close(fd)
            with mock.patch.object(rt, "_spawn", side_effect=OSError("spawn failed")):
                self.assertFalse(rt.maybe(self.p))
        self.assertEqual(rt.run(self.p)["closes"], 2)

    def test_no_background_pause_and_resource_pressure_never_spawn(self):
        self.env["FOREMAN_STEWARD_CLOSES"] = "1"
        self.close(1)
        with mock.patch.object(rt, "_spawn") as spawn:
            with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND="1"):
                self.assertFalse(rt.maybe(self.p))
            with mock.patch.dict(os.environ, FOREMAN_STEWARD_RETRAIN="off"):
                self.assertFalse(rt.maybe(self.p))
            with mock.patch.object(c, "panicked", return_value=True):
                self.assertFalse(rt.maybe(self.p))
            self.strain.return_value = "under memory floor"
            self.assertFalse(rt.maybe(self.p))
            spawn.assert_not_called()

    def test_manual_train_updates_every_head_with_one_snapshot_and_preserves_legacy_output(self):
        self.close(1)
        c.log_event(self.p, "audit", task="T-0001", data=dict(lens="edge", result="fixed an index"))
        with mock.patch.object(c, "load_briefs", wraps=c.load_briefs) as read:
            result = rt.train_all(self.p)
        self.assertEqual(read.call_count, 1)
        self.assertEqual(result["heads"]["audit-edge"], 1)
        proc = self.fm("steward", "train", "--json", env={"FOREMAN_NO_BACKGROUND": "1"})
        obj = json.loads(proc.stdout)
        self.assertEqual(set(obj["heads"]), set(head.HEADS))
        self.assertEqual(obj["trained_on"], 1)
        self.assertTrue(Path(steward.model_path(self.p)).exists())

    def test_close_arriving_after_snapshot_is_not_lost_and_failed_run_does_not_reset_count(self):
        self.close(1)
        save = head.save
        def update(p, name, model):
            if name == "intake-type":
                self.close(2)
            return save(p, name, model)
        with mock.patch.object(head, "save", side_effect=update):
            result = rt.train_all(self.p)
        self.assertEqual(result["heads"]["intake-type"], 1)
        self.assertEqual(rt.run(self.p)["closes"], 1)
        with mock.patch.object(head, "save", side_effect=OSError("full")):
            with self.assertRaises(OSError):
                rt.train_all(self.p)
        self.assertEqual(rt.run(self.p)["closes"], 1)
        self.assertEqual(len(c.ledger_events(self.p, ["steward_train"])), 1)

    def test_three_failed_attempts_hold_automatic_work_until_manual_success(self):
        self.env["FOREMAN_STEWARD_CLOSES"] = "1"
        self.close(1)
        with mock.patch.object(head, "save", side_effect=OSError("read-only")):
            for _ in range(3):
                with self.assertRaises(OSError):
                    rt.train_all(self.p)
        with mock.patch.object(rt, "_spawn") as spawn:
            self.assertFalse(rt.maybe(self.p))
            spawn.assert_not_called()
        self.assertTrue(rt.run(self.p)["held"])
        rt.train_all(self.p)
        self.assertFalse(rt.run(self.p)["held"])

    def test_partial_refresh_cannot_publish_mixed_intake_models(self):
        self.close(1)
        rt._train(self.p, detached=True)
        self.close(2)
        save = head.save
        def fail(p, name, model):
            if name == "intake-tier":
                raise OSError("disk full")
            return save(p, name, model)
        with mock.patch.object(head, "save", side_effect=fail), self.assertRaises(OSError):
            rt._train(self.p, detached=True)
        self.assertEqual(steward.classify(self.p, "Fix parser row")["trained_on"], 1)

    def test_the_real_close_calls_maybe_only_after_completion_and_cannot_be_failed_by_it(self):
        self.env["FOREMAN_NO_BACKGROUND"] = "1"
        self.fm("task", "new", "Fix parser row", "--type", "FIX", "--tier", "S", "--scope", "src/parser/**")
        tid = "T-0001"
        self.fm("task", "set", tid, "--section", "Regression test", "--text", "none: tested elsewhere")
        self.fm("task", "step", tid, "add", "test")
        self.fm("task", "ac", tid, "add", "reads schema", "--verify", "pytest")
        self.fm("task", "step", tid, "done", "1", "--evidence", "pytest", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "pytest", "1 passed")
        self.fm("task", "audit", tid, "self", "lens checklist", "no findings")
        args = cli._build_parser(only="task").parse_args(["task", "done", tid])
        seen = []
        def check(p):
            seen.append(rt.run(p)["closes"])
            raise RuntimeError("retry later")
        with mock.patch.object(rt, "maybe", side_effect=check), mock.patch.object(cli, "resolve", return_value=self.p), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            cli.cmd_task(args)
        self.assertEqual(seen, [1])
        self.assertEqual(c.find_brief(self.p, tid).status, "done")
