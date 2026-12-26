"""T-5741. Two ordered Smith tasks, scripted model replies without a server."""
import contextlib
import io
import json
import os
import sys
from unittest import mock

from helpers import read_text
import test_code
from sampo import cli, core, models, serve, smith


def _scripted_child():
    """Answer the wire adapter in memory. Smith still loads, edits, runs checks and closes normally."""
    if sys.argv[1:2] != ["code"]:  # the lane's own verbs (lane new, lane start, lane rm): no model in them
        return cli.main()
    tid = os.environ["FOREMAN_DRIVE_TASK"]
    name = core.find_brief(core.find_project(os.getcwd()), tid).title.split()[1].split(".")[0]
    assert name in ("calc", "total")
    script = [test_code.call("edit", file=name + ".py", old="a - b", new="a + b"),
              test_code.call("done", summary=name + " adds"), test_code.CLOSE]
    wire = object.__new__(test_code.Fake)
    wire.kind, wire.seen = "openai", []

    def post(url, body, *_):
        assert url == "http://127.0.0.1:8101/v1/chat/completions"
        marker = test_code.judge_prompt(body)
        if marker in test_code.ASIDES:
            return wire.reply({"text": test_code.ASIDES[marker]})
        if marker == test_code.JUDGE:
            return wire.reply({"text": test_code.JUDGE_DEFAULT})
        wire.seen.append(None)
        return wire.reply(script.pop(0))

    with mock.patch.object(models, "_post", post), mock.patch.object(models, "served_context", return_value=None), \
            mock.patch.object(models, "_tags", return_value=[]), \
            mock.patch("socket.socket.connect", side_effect=OSError("offline fixture")):
        return cli.main()


class Sequence(test_code.CodeCase):
    worktree = False  # started where a user starts it, in the main checkout: Sampo makes each step's lane, no test does
    repo_seed = ("two bugs", tuple((path.replace("calc", name), data.replace("calc", name))
                                  for name in ("calc", "total") for path, data in test_code.CodeCase.repo_seed[1]))

    def setUp(self):
        super().setUp()
        self.ids = []
        for name in ("calc", "total"):
            task = self.fm_json("task", "new", f"make {name}.add add", "--type", "FIX", "--tier", "S",
                                "--step", f"fix {name}.add", "--ac", f"{name}.add adds :: python3 test_{name}.py")
            self.ids.append(task["id"])
        self.p = core.find_project(self.repo)
        with open(os.path.join(self.home, "models.json"), "w") as f:
            json.dump({"profiles": {"mine": {"kind": "openai", "base_url": "http://127.0.0.1:8101/v1",
                                             "model": "tiny", "tools": True}}}, f)

    def sequence(self, *options, ids=None):
        argv = ["code", "--sequence", *(ids or self.ids), "--model", "mine", "--deadline", "120", "--json", *options]
        args = cli._parser_for(argv).parse_args(argv)
        args.project = self.p.slug
        out = io.StringIO()
        with mock.patch.dict(os.environ, dict(self.env(), FOREMAN_NO_LOCAL_MODELS="")), \
                contextlib.redirect_stdout(out), mock.patch.object(serve, "FM_BIN", os.path.abspath(__file__)):
            with mock.patch.object(smith.signal, "signal"):
                status = smith.cmd_code(args)
        return status, json.loads(out.getvalue())

    def lane_text(self, tid, name):
        return read_text(os.path.join(core.find_brief(self.p, tid).meta["lane"], name))

    def untouched(self, tid):
        """The task as it was before the sequence, and no lane of it left."""
        b = core.find_brief(self.p, tid)
        self.assertEqual((b.status, b.meta.get("lane")), ("planned", None))
        self.assertFalse(os.path.exists(os.path.join(self.repo + ".lanes", tid)))

    def test_each_step_builds_in_its_own_lane_on_the_step_before(self):
        b = core.find_brief(self.p, self.ids[1])
        b.meta["depends_on"] = self.ids[:1]
        core.save_brief(self.p, b)
        with mock.patch.object(smith, "_sequence_child", wraps=smith._sequence_child) as launch:
            status, result = self.sequence()
        self.assertEqual(status, 0, result)
        self.assertEqual([c.args[1] for c in launch.call_args_list], self.ids)
        self.assertEqual(len({c.args[5] for c in launch.call_args_list}), 1)
        self.assertEqual(result["verified"], self.ids)
        self.assertEqual(len({c.args[4] for c in launch.call_args_list}), 2, "a session of its own for each step")
        self.assertEqual(core.ledger_tail(self.p, 500, kinds=("task_done",)), [], "the land closes them, not the sequence")
        first, second = self.ids
        self.assertIn("a - b", self.lane_text(first, "total.py"))
        for name in ("calc.py", "total.py"):  # the later step has the earlier one's work, which has not landed
            self.assertIn("a + b", self.lane_text(second, name))
            self.assertIn("a - b", read_text(os.path.join(self.repo, name)), "the main checkout is not written")
        from sampo import train
        on = core.find_brief(self.p, second)
        self.assertEqual(on.meta["stacked_on"], first)
        self.assertIn(f"built on {first}", train._dep_hold(self.p, on, self.repo), "the land takes them in order")
        self.assertEqual(on.meta["base"], core._git(core.find_brief(self.p, first).meta["lane"], "rev-parse", "HEAD").strip(),
                         "its review reads its own change alone")

    def test_a_failed_step_gives_its_task_back_and_keeps_its_unfinished_work_on_a_branch(self):
        child = smith._sequence_child

        def half(*args):
            if args[1] == self.ids[0]:
                return child(*args)
            with open(os.path.join(args[7], "half.py"), "w") as f:
                f.write("x = 1\n")
            return 1, None

        with mock.patch.object(smith, "_sequence_child", side_effect=half):
            status, result = self.sequence()
        self.assertEqual((status, result["verified"], result["stopped_at"]), (1, self.ids[:1], self.ids[1]))
        self.assertIn("a + b", self.lane_text(self.ids[0], "calc.py"), "the step built before it keeps its lane")
        self.untouched(self.ids[1])
        branch = "foreman/" + self.ids[1]
        self.assertIn(f"its unfinished work is on branch {branch}", result["reason"])
        self.assertEqual(core._git(self.repo, "show", f"{branch}:half.py").strip(), "x = 1")

    def test_changed_second_task_is_held_after_the_first_is_built(self):
        child = smith._sequence_child

        def change(*args):
            result = child(*args)
            b = core.find_brief(self.p, self.ids[1])
            b.meta["scope"] = ["extra.py"]
            core.save_brief(self.p, b)
            return result

        with mock.patch.object(smith, "_sequence_child", side_effect=change) as launch:
            status, result = self.sequence()
        self.assertNotEqual(status, 0)
        self.assertEqual(launch.call_count, 1)
        self.assertEqual(result["verified"], self.ids[:1])
        self.assertIn("changed", result["reason"])
        self.assertEqual(core.find_brief(self.p, self.ids[1]).status, "planned")

    def test_failed_child_cannot_leave_stale_credit_for_its_predecessor(self):
        child = smith._sequence_child

        def fail_second(*args):
            if args[1] == self.ids[0]:
                return child(*args)
            with open(os.path.join(core.find_brief(self.p, self.ids[0]).meta["lane"], "calc.py"), "a") as f:
                f.write("# changed after its check\n")
            return 1, None

        with mock.patch.object(smith, "_sequence_child", side_effect=fail_second):
            status, result = self.sequence()
        self.assertNotEqual(status, 0)
        self.assertEqual(result["stopped_at"], self.ids[1])
        self.assertFalse(result["verified"])

    def test_a_step_its_lanes_start_refuses_runs_no_child(self):
        b = core.find_brief(self.p, self.ids[0])
        b.meta["tier"] = "M"  # an M task with no reading and no approach on record
        core.save_brief(self.p, b)
        with mock.patch.object(smith, "_sequence_child") as launch:
            status, result = self.sequence()
        self.assertEqual((status, result["verified"], result["stopped_at"]), (1, [], self.ids[0]))
        self.assertIn("did not start", result["reason"])
        launch.assert_not_called()
        self.untouched(self.ids[0])

    def test_timeout_and_failure_never_advance(self):
        for outcome in ((None, "timeout"), (1, None)):
            with mock.patch.object(smith, "_sequence_child", return_value=outcome) as launch:
                status, result = self.sequence()
            self.assertNotEqual(status, 0)
            self.assertEqual(launch.call_count, 1)
            self.assertEqual(result["stopped_at"], self.ids[0])
            self.assertFalse(result["verified"])
            self.untouched(self.ids[0])

    def test_zero_exit_without_proof_stops(self):
        with mock.patch.object(smith, "_sequence_child", return_value=(0, None)) as launch:
            status, result = self.sequence()
            self.assertNotEqual(status, 0)
            self.assertFalse(result["verified"])
            self.assertEqual(launch.call_count, 1)
            self.assertEqual(core.find_brief(self.p, self.ids[1]).status, "planned")

    def test_preflight_before_first_child(self):
        with mock.patch.object(smith, "_sequence_child") as launch:
            for args in (["--worker", "cli"], ["--escalate", "other"], ["--no-review"], ["--deadline", "nan"]):
                with self.assertRaises(cli.UsageError):
                    self.sequence(*args)
            with self.assertRaises(cli.UsageError):
                self.sequence(ids=self.ids[:1] * 2)
            with mock.patch.object(serve, "_sandbox_wanted", return_value=True), self.assertRaises(cli.UsageError):
                self.sequence()
            with mock.patch.object(models, "local_off", return_value=True), self.assertRaises(cli.UsageError):
                self.sequence()
            for change in ({"price": {"out": 1}}, {"key_env": "KEY"}, {"base_url": "https://example.invalid"}):
                with mock.patch.object(models, "_config", return_value=(None, {"mine": dict(
                        name="mine", kind="openai", model="tiny", **{"base_url": "http://localhost", **change})})), \
                        self.assertRaises(cli.UsageError):
                    self.sequence()
            with core.lock_hold(os.path.join(self.p.dir, "run.lock")), self.assertRaises(cli.UsageError):
                self.sequence()
            b = core.find_brief(self.p, self.ids[1])
            for key, value in (("depends_on", self.ids[:1]), ("tier", "L")):
                b.meta[key] = value
                core.save_brief(self.p, b)
                with self.assertRaises(cli.UsageError):
                    self.sequence(ids=self.ids[::-1] if key == "depends_on" else None)
            launch.assert_not_called()


if __name__ == "__main__":
    sys.exit(_scripted_child())
