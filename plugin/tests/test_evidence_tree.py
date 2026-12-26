"""T-4966 / T-9897: an evidence child's tree comes from its launch, never a caller's environment."""
# map-links: plugin/lib/sampo/cli.py
import json
import os
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase
from sampo import cli, core as c

CALLER_TREE = "feedfacecafe"  # a caller-supplied value, never proof
BG = {"FOREMAN_NO_BACKGROUND": "", "FOREMAN_EVIDENCE_TREE": CALLER_TREE}


class EvidenceTree(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Tree check", "--type", "FIX", "--tier", "S",
                                      "--ac", "it holds :: true", "--step", "do it", "--json").stdout)["id"]
        self.fm("focus", self.tid)

    def evidence(self):
        return self.fm("task", "show", self.tid).stdout.split("## Verification evidence", 1)[1].split("\n## ", 1)[0]

    def test_python_imports_leave_no_new_inputs_to_invalidate_a_check(self):
        with open(os.path.join(self.repo, "app.py"), "w") as f:
            f.write("value = 42\n")
        before = c.worktree_id(self.repo)
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "python3 -c 'import app; assert app.value == 42'")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "__pycache__")))
        self.assertEqual(c.worktree_id(self.repo), before)
        self.assertTrue(c.find_brief(c.find_project(self.repo), self.tid).has_evidence(step=1))

    def test_evidence_and_the_close_give_a_check_the_time_it_took_and_cap_the_loads_part(self):  # T-1536
        project, seen = c.find_project(self.repo), {}
        c.log_event(project, "evidence", task=self.tid, data={"cmd": "true", "result": "exit 0 · ok", "s": 1100.0})

        def run(root, cmd, timeout=None, **kw):
            seen.setdefault(cmd, timeout)
            return 0, "ok"

        def repeat(root, cmd, n, timeout, *rest):
            seen["evidence"] = timeout
            return 0, "ok", None
        for argv, load, limit in (([], 1, 1650), ([], 3, 3600), (["--timeout", "700"], 1, 700), (["--timeout", "2000"], 3, 6000)):
            seen.clear()
            args = cli.build_parser().parse_args(["task", "evidence", self.tid, "--ac", "1", *argv])
            with self.subTest(evidence=argv, load=load), mock.patch.object(cli, "resolve", return_value=project), \
                    mock.patch.object(c, "load_scaled", side_effect=lambda n: n * load), mock.patch.object(cli, "_repeat_runs", side_effect=repeat):
                self.assertEqual(cli.cmd_task(args), 0)
                self.assertEqual(seen["evidence"], limit)
            tid = json.loads(self.fm("task", "new", f"Check of {limit} seconds", "--type", "FEATURE", "--tier", "S",
                                     "--ac", "it holds :: true", "--step", "do it", "--focus", "--json").stdout)["id"]
            args = cli.build_parser().parse_args(["task", "finish", tid, "--audit", "self", *argv])
            with self.subTest(close=argv, load=load), mock.patch.object(cli, "resolve", return_value=project), \
                    mock.patch.object(c, "load_scaled", side_effect=lambda n: n * load), mock.patch.object(c, "run_command", side_effect=run), \
                    mock.patch.object(c.Brief, "passed_here", return_value=None):
                try:
                    cli.cmd_task(args)
                except c.PolicyError:
                    pass  # what the close asks for next is not this test's
                self.assertEqual(seen.get("true"), limit)

    def test_foreground_evidence_uses_the_files_and_world_at_launch(self):
        project = c.find_project(self.repo)
        for index, argv in enumerate((("--run", "true"), ("--ac", "1"), ("--bench", "true"))):
            with self.subTest(argv=argv):
                before, world = c.worktree_id(self.repo), c.world(self.repo)[0]

                def edit(*args):
                    with open(os.path.join(self.repo, "requirements.txt"), "w") as f:
                        f.write(f"package=={index}\n")
                    return (0, "", "exit 0 · bench", "") if "--bench" in argv else (0, "", None)

                args = cli.build_parser().parse_args(["task", "evidence", self.tid, *argv])
                runner = "_bench" if "--bench" in argv else "_repeat_runs"
                with mock.patch.object(cli, "resolve", return_value=project), mock.patch.object(cli, runner, side_effect=edit):
                    self.assertEqual(cli.cmd_task(args), 0)
                b = c.find_brief(project, self.tid)
                line = b.section("Verification evidence").splitlines()[-1]
                self.assertNotEqual(before, c.worktree_id(self.repo))
                self.assertIn(f"[tree {before}] [world {world}]", line)
                self.assertIn("files changed during the run", line)
                self.assertIn("[inconclusive]", line)
                self.assertIsNone(b.passed_here("true", before, world), "restoring the inputs cannot restore this proof")
                self.assertFalse(b.has_evidence())
                self.assertIsNone(b.passed_here("true", c.worktree_id(self.repo), c.world(self.repo)[0]))

    def test_affected_and_lock_do_not_publish_a_clean_pass_over_a_mid_run_edit(self):
        p = c.find_project(self.repo)
        lane = c.Project(p.slug, p.root, p.dir, "lane")
        args = SimpleNamespace(evidence=self.tid, step=1, ac=None, json=False, timeout=60)
        for project, check in ((p, cli._check_affected), (lane, cli._check_lock)):
            with self.subTest(check=check.__name__):
                def select(*a, **kw):
                    if "lock" in kw:
                        kw["lock"].update(linked=1)
                    return "true", ["test_value.py"], ["value.py"]

                def edit(*a, **kw):
                    with open(os.path.join(self.repo, "value.py"), "a") as f:
                        f.write("value = 1\n")
                    return 0, "Ran 1 test in 0.1s\nOK"

                with (mock.patch.object(cli, "_scope_files", return_value=["value.py"]),
                      mock.patch.object(cli, "affected", side_effect=select),
                      mock.patch.object(c, "wait_for_load"),
                      mock.patch.object(c, "run_command", side_effect=edit) as runner,
                      self.assertRaisesRegex(c.PolicyError, "changed during")):
                    check(project, args)
                runner.assert_called_once()
                self.assertFalse(c.find_brief(p, self.tid).evidence())

    def test_background_launch_detects_restored_inputs_and_uses_the_original_world(self):
        p = c.find_project(self.repo)
        tree, world = c.worktree_id(self.repo), c.world(self.repo)[0]
        args = cli.build_parser().parse_args(["task", "evidence", self.tid, "--run", "true", "--bg-launch", "123"])
        path = os.path.join(cli._bg_dir(p, self.tid), "123.json")
        receipt = dict(pid=os.getppid(), start="ticks", id=self.tid, tree=tree, world=world, step=None, ac=None,
                       binding=cli._bg_binding(self.repo, "true"))
        c.write_atomic(path, json.dumps(receipt), mode=0o600)
        changed = os.path.join(self.repo, "requirements.txt")
        with open(changed, "w") as f:
            f.write("different\n")

        def restore(*a):
            os.unlink(changed)
            return 0, "", None

        with (mock.patch.object(cli, "resolve", return_value=p),
              mock.patch.object(cli, "_bg_start", return_value="ticks"),
              mock.patch("os.getsid", return_value=os.getppid()),
              mock.patch.object(cli, "_repeat_runs", side_effect=restore)):
            cli.cmd_task(args)
        b = c.find_brief(p, self.tid)
        self.assertEqual(tree, c.worktree_id(self.repo))
        self.assertIsNone(b.passed_here("true", tree, world))
        self.assertIn(f"[tree {tree}] [world {world}]", b.inconclusive()[0])

    def test_world_drift_cannot_issue_a_successful_smith_receipt_or_fall_back_to_the_callers_world(self):
        p = c.find_project(self.repo)
        args = cli.build_parser().parse_args(["task", "evidence", self.tid, "--ac", "1", "--run", "true", "--smith-receipt"])
        with (mock.patch.object(cli, "resolve", return_value=p),
              mock.patch.object(c, "world_here", side_effect=lambda *root: None if root else "caller"),
              mock.patch.object(cli, "_repeat_runs", return_value=(0, "", None))):
            cli.cmd_task(args)
        self.assertNotIn("[world caller]", c.find_brief(p, self.tid).evidence()[-1])
        with (mock.patch.object(cli, "resolve", return_value=p),
              mock.patch.object(c, "world_here", side_effect=["a" * 10, "b" * 10]),
              mock.patch.object(cli, "_repeat_runs", return_value=(0, "", None)),
              self.assertRaisesRegex(c.PolicyError, "inconclusive")):
            cli.cmd_task(args)
        self.assertIn("[world aaaaaaaaaa]", c.find_brief(p, self.tid).inconclusive()[-1])

    def test_caller_set_tree_env_is_never_the_recorded_tree(self):  # T-9897: a builder's env var names no tree
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true", "--background", env=BG)
        self.fm("task", "wait", self.tid, "--timeout", "60", timeout=90)
        line = next(l for l in self.evidence().splitlines() if "true" in l)
        self.assertNotIn(CALLER_TREE, line, "a forged FOREMAN_EVIDENCE_TREE must not stamp the run")
        self.assertIn(f"[tree {c.worktree_id(self.repo)}]", line)

    def test_caller_set_env_does_not_replace_stored_and_script_commands_start_trees(self):
        with open(os.path.join(self.repo, "check.sh"), "w") as f:
            f.write("echo checked\n")
        tree = c.worktree_id(self.repo)
        for args in (("--ac", "1"), ("--step", "1", "--run-file", "check.sh")):
            self.fm("task", "evidence", self.tid, *args, "--background", env=BG)
            self.fm("task", "wait", self.tid, "--timeout", "60", timeout=90)
        self.assertEqual(self.evidence().count(f"[tree {tree}]"), 2)
        self.assertNotIn(CALLER_TREE, self.evidence())

    def test_caller_set_env_cannot_stamp_foreground_evidence(self):
        for name in ("FOREMAN_EVIDENCE_TREE", "SAMPO_EVIDENCE_TREE"):
            with self.subTest(name=name):
                self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true", env={name: CALLER_TREE})
                self.assertNotIn(CALLER_TREE, self.evidence())
                self.assertIn(f"[tree {c.worktree_id(self.repo)}]", self.evidence())

    def test_caller_set_record_must_match_the_live_wrapper_task_tree_and_whole_command(self):
        p = c.find_project(self.repo)
        cmd = "echo " + "z" * 400
        args = SimpleNamespace(id=self.tid, run=cmd, step=1, ac=None, bg_launch="123")
        path = os.path.join(cli._bg_dir(p, self.tid), "123.json")
        record = dict(pid=os.getppid(), start="ticks", id=self.tid, tree=CALLER_TREE, step=1, ac=None,
                      binding=cli._bg_binding(self.repo, cmd))
        def read():
            return cli._bg_start_tree(p, args, self.repo)
        with mock.patch.object(cli, "_bg_start", return_value="ticks"), mock.patch("os.getsid", return_value=os.getppid()):
            for bad in (dict(pid=0), dict(start="different"), dict(id="T-9999"), dict(step=2),
                        dict(tree="not-a-tree"), dict(binding=cli._bg_binding(self.repo, cmd + " changed")),
                        dict(binding=cli._bg_binding(self.tmp, cmd))):
                with self.subTest(bad=bad), self.assertRaises(c.PolicyError):
                    c.write_atomic(path, json.dumps(dict(record, **bad)), mode=0o600)
                    read()
            c.write_atomic(path, json.dumps(record), mode=0o600)
            self.assertEqual(read(), CALLER_TREE)
            os.chmod(path, 0o666)
            with self.assertRaises(c.PolicyError):
                read()
            args.bg_launch = "../other"
            with self.assertRaises(c.PolicyError):
                read()
