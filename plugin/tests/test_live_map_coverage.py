"""T-7193: exercise the real dispatcher and append paths in a private home. No verb bodies or inference."""
# map-links: plugin/lib/sampo/watch.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/proccpu.py, plugin/lib/sampo/models.py, plugin/lib/sampo/hooks.py
import argparse
import contextlib
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase, PLUGIN
from sampo import cli, core as c, hooks, models, recover, watch


class LiveMap(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.state = Path(c.state_dir())

    def test_each_metered_verb_reaches_a_node_exactly_once(self):
        baseline = sum(r["stage"] == "cli" for r in watch.timeline(self.p))  # setUp ran init
        parser = cli.build_parser()
        verbs = next(a.choices for a in parser._actions if isinstance(a, argparse._SubParsersAction))
        # T-1669, T-3836. Keep this list independent of the dispatcher so either
        # a missing measurement or an observer writing to its caller fails here.
        hidden = {"complete", "demo", "release-check", "oversee"}
        self.assertLessEqual(hidden, set(verbs))
        with (mock.patch.object(parser, "parse_args") as parse, mock.patch.object(cli, "_sync_in"),
              mock.patch.object(cli, "_fold_trunk_red"), mock.patch.object(cli, "_stack_dumps"),
              mock.patch.object(cli, "_alias", side_effect=lambda argv: (argv, None)),
              mock.patch.object(cli, "_parser_for", return_value=parser), mock.patch.object(c, "find_project", return_value=self.p),
              mock.patch.object(recover, "around", side_effect=lambda *args: contextlib.nullcontext())):
            for verb in verbs:
                parse.return_value = SimpleNamespace(cmd=verb, task_cmd="", fn=lambda _: 1, mode="no-lead", action="", words=[], dry_run=True,
                                                     dry=verbs[verb].get_default("dry"),
                                                     gating=verbs[verb].get_default("gating"))
                with mock.patch.object(sys, "argv", ["sampo", verb]):
                    self.assertEqual(cli.main(), 1)
        rows = [r for r in watch.timeline(self.p) if r["stage"] == "cli"][baseline:]
        self.assertCountEqual([r["step"] for r in rows], set(verbs) - hidden)
        self.assertTrue(all(r["outcome"] == "failed" and r["ms"] >= 0 for r in rows))

    def test_each_metered_hook_reaches_a_node_exactly_once(self):
        registered = json.loads((Path(PLUGIN) / "hooks/hooks.json").read_text())["hooks"]
        with (mock.patch.dict(hooks.HANDLERS, {name: lambda _: None for name in hooks.HANDLERS}),
              mock.patch.object(hooks, "_watch_hook"), mock.patch.object(hooks, "_pre_typed", return_value=0),
              mock.patch.object(hooks, "_lite", return_value=False), mock.patch.object(hooks, "_quiet", return_value=False)):
            for name in registered:
                self.assertEqual(hooks.run(name, '{"tool_name":"Read"}'), 0, name)
        rows = [r for r in watch.timeline(self.p) if r["stage"] == "hook"]
        # The display redactor runs on text fragments. It deliberately emits no per-fragment records.
        self.assertCountEqual([r["step"] for r in rows], set(registered) - {"MessageDisplay"})

    def test_a_wake_of_the_wait_timer_reaches_the_map(self):  # T-10063: a hook that never passes hooks.run
        hooks._wake_row("s-1", "stuck", ["job"])
        rows = [r for r in watch.timeline(self.p) if r["step"] == "WaitTimer"]
        self.assertEqual([r["stage"] for r in rows], ["hook"])

    def test_project_and_unattributed_machine_events_are_distinct(self):
        task = "T-2468"
        for name, fields in (("run_lane", {}), ("run_session", {"exit": 1, "elapsed_ms": 447, "lane": "/private"}),
                             ("pilot_review", {}), ("lane_train_step", {"step": "build", "seconds": 0.2}),
                             ("check_run", {"results": [{"gate": "lint", "s": .03, "exit": 0, "cmd": "private"},
                                                         {"gate": "old", "s": 0, "exit": 0, "since": "yesterday"},
                                                         {"gate": "dirty", "unstable": True, "exit": 0},
                                                         {"gate": "suite", "s": 3.1, "exit": 1, "cmd": "private"}]})):
            c.log_event(self.p, name, task=task, data=fields)
        with mock.patch.dict(os.environ, FOREMAN_CALLS=str(self.state / "calls.jsonl")):
            with models.timed_call({"name": "mock", "model": "fake"}):
                pass
        rows = watch.timeline(self.p)
        self.assertIn(("model", None, "ok"), [(r["stage"], r["project"], r["outcome"]) for r in rows])
        by_step = {r["step"]: r for r in rows if r["task"] == task}
        self.assertEqual({r["stage"] for r in by_step.values()}, {"runner", "pilot", "train", "gate"})
        self.assertEqual(by_step["run_session"]["ms"], 447)
        self.assertEqual(by_step["run_session"]["outcome"], "failed")
        self.assertEqual(by_step["build"]["ms"], 200)
        self.assertEqual(by_step["lint"]["outcome"], "ok")
        self.assertEqual(by_step["old"]["outcome"], "reused")
        self.assertEqual(by_step["dirty"]["outcome"], "unstable")
        self.assertEqual(by_step["suite"]["outcome"], "failed")
        self.assertEqual(by_step["suite"]["ms"], 3100)
        self.assertNotIn("private", json.dumps(rows))

    def test_replay_stops_at_utc_boundary_and_ignores_damaged_or_cross_project_rows(self):
        early, late = "2026-01-01T00:00:01Z", "2026-01-01T00:00:02Z"
        def line(**fields):
            return json.dumps(dict(ts=early, kind="tool", tool="Read", project=self.p.slug) | fields)
        (self.state / "events.jsonl").write_text("\n".join([
            line(tool="Bash", text="private"), line(project="foreign"), "[]", "{", line(ts={}),
            line(ts=late), line(tool="Edit")]))  # last line still being written
        (self.state / "cpu.jsonl.1").write_text(line(kind="verb_cpu", verb="next", t=early, ms=float("nan")) + "\n")
        (self.state / "spend.jsonl").write_text(line(usd=.03, task="T-0031", detail="private") + "\n")
        args = ["watch", "--timeline", "--until", early, "--json"]
        view = json.loads(self.fm(*args).stdout)
        self.assertEqual([r["tool"] for r in view["rows"] if r["tool"]], ["Bash"])
        self.assertEqual([r["usd"] for r in view["rows"] if r["usd"]], [.03])
        self.assertEqual(next(r for r in view["rows"] if r["step"] == "next")["ms"], None)
        self.assertNotIn("private", json.dumps(view))
        for level in ("fleet", "project", "stage", "lane", "step"):
            groups = json.loads(self.fm(*args, "--zoom", level).stdout)["rows"]
            self.assertEqual(sum(g["count"] for g in groups), len(view["rows"]))
            self.assertTrue(all("tool" not in g for g in groups))
        for stamp in ("yesterday", "", "2026-01-01t00:00:01z"):
            self.assertNotEqual(self.fm("watch", "--timeline", "--until", stamp, check=False).returncode, 0)
        self.assertNotEqual(self.fm("watch", "--zoom", "step", check=False).returncode, 0)

    def test_a_real_command_refusal_preserves_only_its_verb_and_nonzero_exit(self):
        self.assertNotEqual(self.fm("task", "show", "private-value", check=False).returncode, 0)
        rows = watch.timeline(self.p)
        self.assertEqual(next(r["outcome"] for r in rows if r["step"] == "task show"), "failed")
        self.assertNotIn("private-value", json.dumps(rows))

    def test_the_projection_never_follows_a_link_or_blocks_on_a_pipe(self):
        target = self.state / "private"
        target.write_text(json.dumps({"ts": c.now(), "kind": "tool", "tool": "Bash"}) + "\n")
        (self.state / "events.jsonl").symlink_to(target)
        os.mkfifo(self.state / "calls.jsonl")
        self.assertFalse([r for r in watch.timeline(self.p) if r["stage"] in ("tool", "model")])
