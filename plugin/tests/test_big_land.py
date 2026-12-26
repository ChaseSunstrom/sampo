"""T-4224. One real wave from expansion through the integration train to a single verified parent merge."""
# map-links: plugin/lib/sampo/big.py plugin/lib/sampo/train.py plugin/lib/sampo/lanes.py
import argparse
import json
import os
from pathlib import Path
import subprocess
from unittest import mock

import test_big_close as close
import test_big_plan as plan
import test_lane_train as trains

from sampo import big, cli, core as c, lanes


class Wave(trains.AffectedBase):
    make = plan.Base.make
    plan = plan.Base.plan

    def wave(self, red=False):
        self.log = Path(self.tmp) / "integration"
        (Path(self.repo) / "pair.sh").write_text(
            f'git rev-parse HEAD >> "{self.log}"\ntest -f test_a.py && test -f test_b.py\n')
        (Path(self.repo) / "CHANGELOG.md").write_text("# Changes\n\n## Unreleased\n\n")
        self.git("add", "pair.sh", "CHANGELOG.md")
        self.git("commit", "-qm", "integration contract")
        self.head = self.git("rev-parse", "HEAD")
        self.tid = self.make(acs=2)
        blocks = [f"[{name}] Test {name}\ntier: S\nfiles: test_{name}.py\ncovers: {i}\n"
                  f"criterion: defines tests :: grep -q 'class ' test_{name}.py\nstep: add test_{name}.py\n"
                  for i, name in enumerate("ab", 1)]
        self.plan(self.tid, plan.breakdown(*blocks), integration="criterion: both actions work :: sh pair.sh\n")
        self.fm("big", "expand", self.tid)
        self.fm("lane", "max", "4")
        wave = json.loads(self.fm("big", "run", self.tid, "--json").stdout)
        self.assertEqual([row["key"] for row in wave["wave"]], ["a", "b"], wave)
        self.kids = [row["id"] for row in wave["wave"]]
        self.branch = f"big/{self.tid}"
        for name, kid in zip("ab", self.kids):
            folder = Path(self.tmp) / kid
            subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", f"foreman/{kid}",
                            folder, self.branch], check=True)
            self.fm("lane", "start", kid, cwd=str(folder))
            body = trains.OK.format(name.upper())
            if red and name == "b":
                body = body.replace("pass", "self.fail('b is red')")
            (folder / f"test_{name}.py").write_text(body)
            self.git("add", f"test_{name}.py", cwd=str(folder))
            self.git("commit", "-qm", f"exercise {name} ({kid})", cwd=str(folder))
            self._stamp_tip(kid, str(folder), reviewed=True, checked=True)  # T-4963: a hand train holds a kid with no check
        return self.fm("lane", "train", ",".join(self.kids), env={"FM_POSTMERGE_CMD": "sh suite.sh"}, check=False)

    def close(self):
        return self.fm("big", "close", self.tid, "--changelog", "Exercise both actions together",
                       env={"FM_POSTMERGE_CMD": "sh suite.sh"}, check=False)

    def test_wave_train_then_verified_close_once(self):
        result = self.wave()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        tip = self.git("rev-parse", self.branch)
        self.assertNotEqual(tip, self.head)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        self.assertEqual(self.gate_args(), ["test_doctor test_rename_aliases test_a test_b"])
        self.assertEqual(self.gate_runs(), 1)
        self.assertFalse(self.log.exists())
        self.assertFalse(lanes.pm_records(self.p))
        self.assertFalse((Path(self.p.dir) / "ship-last.json").exists())
        self.assertIn("nothing shipped", (result.stdout + result.stderr).lower())
        events = c.ledger_events(self.p, ("big_train",))
        self.assertEqual([e["data"]["children"] for e in events], [self.kids])
        for kid in self.kids:
            self.assertNotEqual(c.find_brief(self.p, kid).status, "done")
            self.assertEqual(self.meta(kid)["lane_cut"], self.head)
        result = self.close()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        merge = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("show", "-s", "--format=%P").split(), [self.head, tip])
        self.assertEqual(lanes.pm_records(self.p)[merge]["state"], "green")
        self.assertEqual(self.meta(self.tid)["big_closed"], merge)
        self.assertEqual(self.close().returncode, 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), merge)
        self.assertEqual(self.log.read_text().splitlines(), [tip])
        self.assertEqual(self.gate_runs(), 2)
        self.assertEqual([line.split()[1:] for line in Path(self.suite).read_text().splitlines()
                          if line.startswith("sampo-bigclose-")], [[]])
        self.assertEqual(self.git("show", "HEAD:CHANGELOG.md").count(f"({self.tid})"), 1)
        for kid in self.kids:
            self.assertIn(kid, self.git("show", "-s", "--format=%b"))

    def test_red_wave_names_the_child_and_keeps_the_parent_open(self):
        result = self.wave(red=True)
        self.assertIn(self.kids[1], result.stdout + result.stderr)
        self.assertEqual(self.git("ls-tree", "--name-only", self.branch, "test_b.py"), "")
        self.assertEqual(self.git("ls-tree", "--name-only", self.branch, "test_a.py"), "test_a.py")
        closed = self.close()
        self.assertNotEqual(closed.returncode, 0)
        self.assertIn(self.kids[1], closed.stdout + closed.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.head)
        self.assertNotIn("big_closed", self.meta(self.tid))
        self.assertFalse(self.log.exists())
        self.assertFalse(lanes.pm_records(self.p))


class Close(close.Base):
    def ready(self, **kwargs):
        tid, kids = self.parent(**kwargs)
        self.finish(tid, kids)
        return tid

    def test_red_close_without_a_suite_or_checks_is_not_verified(self):
        tid = self.ready()
        before = self.snapshot(tid)
        result = self.close(tid, env={"FM_POSTMERGE_CMD": ""})
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("check add", result.stderr + result.stdout)
        self.assertEqual(self.snapshot(tid), before)

    def test_close_honours_the_guard_on_stored_integration_commands(self):
        tid = self.ready()
        before = self.snapshot(tid)
        with mock.patch.object(cli, "guard_stored", side_effect=c.PolicyError("refused")) as guard, \
                mock.patch.object(c, "run_command", return_value=(0, "")) as run, \
                mock.patch.dict(os.environ, close.GATES_OK):
            with self.assertRaisesRegex(c.PolicyError, "refused"):
                big.task_close(self.p, argparse.Namespace(id=tid))
        self.assertEqual(guard.call_args.args[-1], "grep -q together runner.py")
        self.assertNotEqual(guard.call_args.kwargs["root"], self.p.root, "judged on the candidate, not on trunk's files")
        run.assert_not_called()
        self.assertEqual(self.snapshot(tid), before)

    def test_red_close_refuses_a_criterion_edited_during_the_gate(self):
        tid = self.ready()
        head = self.git("rev-parse", "HEAD")

        def run(p, tip, cmd, timeout, b=None):
            if cmd == "true":
                x = c.find_brief(p, tid)
                x.set_section("Integration", close.CLOSE_RED)
                c.save_brief(p, x)
            return 0, ""

        with mock.patch.object(big, "_in_scratch", side_effect=run), mock.patch.dict(os.environ, close.GATES_OK):
            with self.assertRaisesRegex(c.PolicyError, "changed"):
                big.task_close(self.p, argparse.Namespace(id=tid))
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertNotIn("big_closed", self.meta(tid))
        self.assertIn("missing", c.find_brief(self.p, tid).section("Integration"))

    def test_red_close_rechecks_the_plan_rule_against_an_edited_noop(self):
        tid = self.ready()
        task = c.find_brief(self.p, tid)
        task.set_section("Integration", "criterion: still required :: false || true\n")
        c.save_brief(self.p, task)
        before = self.snapshot(tid)
        result = self.close(tid)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("can't fail", result.stdout + result.stderr)
        self.assertEqual(self.snapshot(tid), before)

    def test_red_close_cannot_skip_a_malformed_integration_condition(self):
        tid = self.ready()
        task = c.find_brief(self.p, tid)
        task.set_section("Integration", close.CLOSE_OK + "criteron: missing test :: false\n")
        c.save_brief(self.p, task)
        before = self.snapshot(tid)
        result = self.close(tid)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Integration", result.stdout + result.stderr)
        self.assertEqual(self.snapshot(tid), before)

    def test_red_close_cannot_lose_a_child_review_while_waiting_for_verification(self):
        tid = self.ready()
        kid = next(iter(big._children(c.find_brief(self.p, tid)).values()))[0]
        child = c.find_brief(self.p, kid)
        child.meta["accepted_tip"] = self.tip(tid)
        c.save_brief(self.p, child)
        before = self.snapshot(tid)

        def withdraw(*args):
            x = c.find_brief(self.p, kid)
            x.meta.pop("accepted_tip")
            c.save_brief(self.p, x)

        with mock.patch.object(lanes, "pm_wait", side_effect=withdraw), mock.patch.dict(os.environ, close.GATES_OK):
            with self.assertRaisesRegex(c.PolicyError, "changed"):
                big.task_close(self.p, argparse.Namespace(id=tid))
        self.assertEqual(self.snapshot(tid), before)

    def test_red_close_after_build_progress_publishes_neither_sync_nor_merge(self):
        tid = self.ready()
        self.commit("arrived.txt")
        before = self.snapshot(tid)
        result = self.close(tid, env=close.GATES_RED)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("full gates are red", result.stderr + result.stdout)
        self.assertEqual(self.snapshot(tid), before)
        self.assertEqual(self.close(tid).returncode, 0)
        self.assertEqual(self.git("show", "-s", "--format=%P").split(), [before["head"], self.tip(tid)])
        self.assertEqual(self.git("show", f"big/{tid}:arrived.txt"), "x")

    def test_red_close_does_not_follow_a_symbolic_integration_branch(self):
        tid = self.ready()
        self.git("branch", "other", f"big/{tid}")
        self.git("symbolic-ref", f"refs/heads/big/{tid}", "refs/heads/other")
        self.commit("build.txt")
        other = self.git("rev-parse", "other")
        result = self.close(tid)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.git("rev-parse", "other"), other)
        self.assertEqual(self.git("symbolic-ref", f"refs/heads/big/{tid}"), "refs/heads/other")

    def test_red_close_does_not_create_a_missing_integration_branch(self):
        tid, _ = self.parent()
        before = self.meta(tid)
        result = self.close(tid)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.meta(tid), before)
        self.assertFalse(self.git("rev-parse", "-q", "--verify", f"refs/heads/big/{tid}", check=False))

    def test_close_never_credits_a_matching_subject_or_unrelated_merge(self):
        tid = self.ready(integration=close.CLOSE_RED)
        self.git("merge", "--no-ff", "-qm", f"Merge {tid}: lookalike", f"big/{tid}")
        before = self.snapshot(tid)
        result = self.close(tid)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(tid), before)
        self.assertFalse(lanes.pm_records(self.p))

    def test_red_close_never_commits_unverified_staged_content_from_a_paused_merge(self):
        tid = self.ready()
        self.git("merge", "--no-ff", "--no-commit", f"big/{tid}")
        (Path(self.repo) / "extra").write_text("unreviewed\n")
        self.git("add", "extra")
        before = self.snapshot(tid)
        self.assertNotEqual(self.close(tid).returncode, 0)
        self.assertEqual(self.snapshot(tid), before)
        self.assertEqual(self.git("show", ":extra"), "unreviewed")
        self.assertEqual(self.git("rev-parse", "MERGE_HEAD"), before["tip"])

    def test_close_after_a_revert_is_not_a_successful_replay(self):
        tid = self.ready()
        self.assertEqual(self.close(tid).returncode, 0)
        sha = self.git("rev-parse", "HEAD")
        self.git("revert", "-m", "1", "--no-edit", sha)
        before = self.snapshot(tid)
        result = self.close(tid)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.snapshot(tid), before)

    def test_close_can_resume_the_exact_staged_tree_after_a_failed_commit(self):
        tid = self.ready()
        initial = self.git("rev-parse", "HEAD")
        git = big._g

        def interrupt(p, *args):
            if args[:1] == ("commit",):
                return subprocess.CompletedProcess(args, 1, "", "interrupted")
            return git(p, *args)

        args = argparse.Namespace(id=tid, changelog="Exercise an interrupted merge")
        with mock.patch.object(big, "_g", side_effect=interrupt), mock.patch.dict(os.environ, close.GATES_OK):
            with self.assertRaisesRegex(c.PolicyError, "interrupted"):
                big.task_close(self.p, args)
        self.assertEqual(self.git("rev-parse", "HEAD"), initial)
        staged = self.git("write-tree")
        self.assertEqual(self.meta(tid)[big.CLOSE_MARK], ["merging", initial, self.tip(tid), staged])
        for requested in ("none: keep internal", "Replace the earlier line"):
            refused = self.close(tid, changelog=requested)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("changelog", refused.stderr.lower())
            self.assertEqual(self.git("rev-parse", "HEAD"), initial)
            self.assertEqual(self.git("write-tree"), staged)
            self.assertEqual(self.git("rev-parse", "MERGE_HEAD"), self.tip(tid))
        result = self.close(tid, changelog=args.changelog)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), staged)
        self.assertEqual(self.git("show", "HEAD:CHANGELOG.md").count(f"({tid})"), 1)
        self.assertEqual(len(self.merges_since(initial)), 1)

    def test_close_leaves_an_untracked_local_changelog_alone(self):
        self.git("rm", "-q", "CHANGELOG.md")
        self.git("commit", "-qm", "no project changelog")
        tid = self.ready()
        path = Path(self.repo) / "CHANGELOG.md"
        path.write_text("## Unreleased\n\nlocal notes\n")
        result = self.close(tid)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(path.read_text(), "## Unreleased\n\nlocal notes\n")
        self.assertEqual(self.git("ls-tree", "--name-only", "HEAD", "CHANGELOG.md"), "")
