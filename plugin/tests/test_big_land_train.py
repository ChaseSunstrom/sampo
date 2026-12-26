"""T-5007: only an explicit train may publish big children to the parent integration branch."""
# map-links: plugin/lib/sampo/train.py plugin/lib/sampo/big.py plugin/lib/sampo/lanes.py plugin/lib/sampo/fastmerge.py
import os
import subprocess
from unittest import mock

import test_lane_train as tlt
from test_lane_train import OK, first

from sampo import big
from sampo import core as c
from sampo import lanes
from sampo import train


class Kids:
    """A big parent (an S task whose tier is set to XL, as test_big_plan does) with its integration branch, and child lanes
    that are real worktrees cut from it, each on a task whose parent is the big one."""

    def proj(self):
        return c.find_project(self.repo)

    def parent(self, title="Rework everything"):
        tid = first(self.fm("task", "new", title, "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                            "--step", "s", "--json").stdout)["id"]
        p = self.proj()
        b = c.find_brief(p, tid)
        b.meta["tier"] = "XL"
        c.save_brief(p, b)
        big.branch(p, c.find_brief(p, tid))
        return tid

    def kid(self, n, tid, name, text=None, ac="true"):
        """A child lane: a worktree on foreman/lane<n> cut from big/<tid>, one commit writing `name`."""
        path = os.path.join(self.tmp, f"lane{n}")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", f"foreman/lane{n}", path, f"big/{tid}"],
                       check=True)
        kid = first(self.fm("task", "new", f"Kid {n}", "--type", "FEATURE", "--tier", "S", "--ac", f"ok :: {ac}",
                            "--step", "s", "--json", "--focus", cwd=path).stdout)["id"]
        p = self.proj()
        b = c.find_brief(p, kid)
        b.meta["parent"] = tid
        c.save_brief(p, b)
        with open(os.path.join(path, name), "w") as f:
            f.write(text or f"{n}\n")
        self.git("add", name, cwd=path)
        subprocess.run(["git", "-C", path, "commit", "-qm", f"kid {n}"], check=True, capture_output=True)
        self._stamp_tip(kid, path, reviewed=True, checked=True)  # T-4963: a hand train holds a kid with no check of its own
        return kid

    def subjects(self, ref):
        return self.git("log", "--format=%s", ref).splitlines()

    def has(self, ref, name):
        return bool(self.git("ls-tree", "--name-only", ref, name))

    def landed(self, tid, kid):
        return any(s.startswith(f"Merge {kid}:") for s in self.subjects(f"big/{tid}"))


class OnTheBranch(Kids, tlt.AffectedBase):
    def test_a_lane_with_no_big_parent_lands_on_trunk_as_today(self):
        tid = self.parent()
        plain = self.lane(9, "plain.txt")
        before = self.git("rev-parse", f"big/{tid}")
        r = self.train(plain)
        self.assertTrue(os.path.exists(os.path.join(self.repo, "plain.txt")), r.stdout)
        self.assertEqual(self.git("rev-parse", f"big/{tid}"), before, "the integration branch is not touched")
        self.assertTrue(self.meta(plain)["lane_stop"].startswith("merged"))

    def test_a_trunk_landing_still_owes_its_background_verify(self):
        """T-5007: the big-branch carve-out (no post-merge record) is only for a child's merge; trunk's own landed merge
        still records the post-merge run its background verify is started from."""
        self.parent()
        plain = self.lane(9, "plain.txt")
        r = self.train(plain, env={"FM_POSTMERGE_CMD": "sh suite.sh", "FOREMAN_NO_BACKGROUND": "1"})
        self.assertTrue(self.meta(plain)["lane_stop"].startswith("merged"), r.stdout + r.stderr)
        self.assertEqual([x["task"] for x in lanes.pm_records(self.proj()).values()], [plain], r.stdout + r.stderr)

    def test_a_mix_of_a_child_and_a_trunk_lane_is_refused_and_moves_nothing(self):
        tid = self.parent()
        a, plain = self.kid(1, tid, "a.txt"), self.lane(9, "plain.txt")
        trunk, cut = self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")
        r = self.train(a, plain, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(f"big/{tid}", r.stdout + r.stderr)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")), (trunk, cut))

    def test_a_child_of_a_closed_big_task_is_refused_and_moves_nothing(self):
        """Its branch is on trunk already: a child trained onto it now would land where no trunk merge reaches."""
        tid = self.parent()
        a = self.kid(1, tid, "test_a.py", OK.format("A"))
        p = self.proj()
        b = c.find_brief(p, tid)
        b.meta.update(status="done", big_closed="0" * 40)
        c.save_brief(p, b)
        cut = self.git("rev-parse", f"big/{tid}")
        r = self.train(a, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("is closed", r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", f"big/{tid}"), cut)
        self.assertFalse(self.landed(tid, a))

    def test_a_child_of_a_big_task_tidy_archived_is_refused_and_moves_nothing(self):
        """tidy moves a done big parent into archive/: its children must still find it, or they would land on trunk."""
        tid = self.parent()
        a = self.kid(1, tid, "test_a.py", OK.format("A"))
        p = self.proj()
        b = c.find_brief(p, tid)
        b.meta.update(status="done", big_closed="0" * 40)
        c.save_brief(p, b)
        dest = os.path.join(p.dir, "archive", "2026-01")
        os.makedirs(dest, exist_ok=True)
        os.rename(b.path, os.path.join(dest, os.path.basename(b.path)))
        trunk, cut = self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")
        r = self.train(a, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("is closed", r.stdout + r.stderr)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")), (trunk, cut))
        self.assertFalse(self.landed(tid, a))

    def test_a_child_of_a_dropped_big_task_is_refused_and_moves_nothing(self):
        """T-5007 review: dropped is closed too: its branch never ships, so a child trained onto it would be reported as
        landed with nothing shipped, and tidy's archive would then break its close."""
        tid = self.parent()
        a = self.kid(1, tid, "test_a.py", OK.format("A"))
        p = self.proj()
        b = c.find_brief(p, tid)
        b.meta.update(status="dropped")
        c.save_brief(p, b)
        cut = self.git("rev-parse", f"big/{tid}")
        r = self.train(a, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("is closed", r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", f"big/{tid}"), cut)
        self.assertFalse(self.landed(tid, a))

    def test_a_child_merged_in_a_project_with_no_checks_is_refused_and_never_lands_on_trunk(self):
        """`lane merge` of a child with no project checks: merge() must not take the trunk path for a big child. The
        train refuses it for want of a gate, and neither trunk nor the integration branch moves."""
        self.fm("check", "rm", "1")  # TrainCase's echo check
        self.fm("check", "rm", "1")  # AffectedBase's sh suite.sh
        tid = self.parent()
        a = self.kid(1, tid, "test_a.py", OK.format("A"))
        self.stamp_accepted(a)
        trunk, cut = self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")
        r = self.fm("lane", "merge", a, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"big/{tid}", r.stdout + r.stderr)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")), (trunk, cut))
        self.assertFalse(self.landed(tid, a))

    def test_a_trunk_land_sweep_parks_a_big_child_and_lands_it_on_nothing(self):
        """`sampo lane land` with no ids sweeps every finished lane onto trunk: a big child is left for its own train."""
        tid = self.parent()
        child = self.kid(1, tid, "test_a.py", OK.format("A"))
        subprocess.run(["git", "-C", os.path.join(self.tmp, "lane1"), "commit", "-q", "--amend", "--no-edit"], check=True,
                       env=dict(os.environ, GIT_AUTHOR_DATE=tlt.OLD, GIT_COMMITTER_DATE=tlt.OLD))  # quiet: finished
        self.stamp_accepted(child)
        trunk, cut = self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")
        r = self.fm("lane", "land", check=False)
        out = r.stdout + r.stderr
        self.assertIn(f"sampo lane train {child}", out, out)
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")), (trunk, cut), out)
        self.assertFalse(self.landed(tid, child))

    def test_quick_land_cannot_publish_a_big_child_to_trunk(self):
        from sampo import fastmerge
        tid = self.parent()
        a = self.kid(1, tid, "a.txt")
        trunk = self.git("rev-parse", "HEAD")
        got = fastmerge.merge_now(self.proj(), [a], "test", default=True)
        self.assertEqual(got["merged"], [])
        self.assertIn(f"big/{tid}", got["refused"][a])
        self.assertEqual(self.git("rev-parse", "HEAD"), trunk)

    def test_missing_parent_never_redirects_a_child_to_trunk(self):
        tid = self.parent()
        a = self.kid(1, tid, "a.txt")
        p = self.proj()
        b = c.find_brief(p, a)
        b.meta["parent"] = "T-9999"
        c.save_brief(p, b)
        self.assertNotEqual(self.train(a, check=False).returncode, 0)
        self.assertFalse(self.has("HEAD", "a.txt"))

    def test_a_waves_children_land_on_the_integration_branch_in_one_train(self):
        tid = self.parent()
        a, b = self.kid(1, tid, "test_a.py", OK.format("A")), self.kid(2, tid, "test_b.py", OK.format("B"))
        trunk, cut = self.git("rev-parse", "HEAD"), self.git("rev-parse", f"big/{tid}")
        r = self.train(a, b)
        self.assertEqual(self.git("rev-parse", "HEAD"), trunk, "trunk did not move: " + r.stdout)
        self.assertNotEqual(self.git("rev-parse", f"big/{tid}"), cut, r.stdout)
        self.assertTrue(self.landed(tid, a) and self.landed(tid, b), self.subjects(f"big/{tid}"))
        self.assertTrue(self.has(f"big/{tid}", "test_a.py") and self.has(f"big/{tid}", "test_b.py"))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "test_a.py")), "the main checkout is untouched")
        for k in (a, b):
            self.assertTrue(self.meta(k)["lane_stop"].startswith("integrated "), self.meta(k))
        self.assertEqual(self.gate_args(), ["test_doctor test_rename_aliases test_a test_b"],
                         "one train, one affected run over both children's names")
        self.assertEqual(self.gate_runs(), 1)
        self.assertNotIn("train", self.git("worktree", "list"), "the scratch tree is gone")

    def test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass(self):
        tid = self.parent()
        a = self.kid(1, tid, "test_a.py", OK.format("A"))
        r = self.train(a, env={"FM_POSTMERGE_CMD": "sh suite.sh"})
        self.assertTrue(self.landed(tid, a), r.stdout + r.stderr)
        self.assertEqual(lanes.pm_records(self.proj()), {}, "no post-merge verify is owed for the integration branch")
        self.assertFalse(os.path.exists(os.path.join(self.proj().dir, "train_green_env.json")), "no trunk pass recorded")
        self.assertFalse(os.path.exists(os.path.join(self.proj().dir, "ship-last.json")))
        self.assertNotRegex((r.stdout + r.stderr).lower(), r"ship (started|joined|not started)|pushed|nothing to ship")
        self.assertIn("nothing shipped", (r.stdout + r.stderr).lower())
        self.assertEqual(self.gate_args(), ["test_doctor test_rename_aliases test_a"])

    def test_a_big_child_with_a_non_code_change_runs_its_affected_tests_never_the_bare_suite(self):
        """T-5007 (audit): a big child's gate is its affected tests, never the bare suite a trunk train's fallback runs."""
        tid = self.parent()
        a = self.kid(1, tid, "notes.txt", "a note\n")
        r = self.train(a)
        self.assertTrue(self.landed(tid, a), r.stdout + r.stderr)
        self.assertEqual(self.gate_args(), ["test_doctor test_rename_aliases"], r.stdout + r.stderr)

    def test_a_red_child_is_named_and_left_out_while_the_other_lands(self):
        tid = self.parent()
        a, bad = self.kid(1, tid, "test_a.py", OK.format("A")), self.kid(2, tid, "BREAK")
        trunk = self.git("rev-parse", "HEAD")
        r = self.train(a, bad)
        self.assertEqual(self.git("rev-parse", "HEAD"), trunk)
        self.assertIn(bad, r.stdout)
        self.assertRegex(r.stdout, rf"left out {bad}")
        self.assertTrue(self.landed(tid, a), r.stdout)
        self.assertFalse(self.landed(tid, bad))
        self.assertFalse(self.has(f"big/{tid}", "BREAK"))
        self.assertFalse(self.meta(bad).get("lane_stop", "").startswith("merged"))

    def test_an_integration_branch_checked_out_somewhere_is_refused(self):
        tid = self.parent()
        a = self.kid(1, tid, "a.txt")
        self.git("worktree", "add", "-q", os.path.join(self.tmp, "on-big"), f"big/{tid}")
        cut = self.git("rev-parse", f"big/{tid}")
        r = self.train(a, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("checked out", r.stdout + r.stderr)
        self.assertEqual(self.git("rev-parse", f"big/{tid}"), cut)

    def test_live_mode_still_runs_the_gate_and_does_not_claim_a_close(self):
        tid = self.parent()
        child = self.kid(1, tid, "test_a.py", OK.format("A"))
        self.fm("lane", "mode", "live")
        self.train(child)
        self.assertIn("test_a", self.gate_args()[0])
        self.assertNotEqual(self.meta(child)["status"], "done")
        self.assertIn(child, c.find_brief(self.proj(), tid).section("Log"))
        self.assertFalse(c.ledger_events(self.proj(), ["lane_landed", "task_done", "check_run"]))

    def test_full_gate_switch_still_runs_the_configured_suite(self):
        tid = self.parent()
        child = self.kid(1, tid, "test_a.py", OK.format("A"))
        self.train(child, env={"FOREMAN_FULL_GATE": "1"})
        self.assertTrue(self.landed(tid, child))
        self.assertEqual(self.gate_args(), [""])

    def test_red_criterion_stays_open_and_off_the_branch(self):
        tid = self.parent()
        child = self.kid(1, tid, "a.txt", ac="false")
        r = self.train(child, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.landed(tid, child))
        self.assertNotEqual(self.meta(child)["status"], "done")

    def test_an_empty_selection_still_runs_covered_tests_and_stamps_only_the_branch_tree(self):
        from sampo import cli
        tid = self.parent()
        child = self.kid(1, tid, "a.txt", ac="sh suite.sh test_other")
        with mock.patch.object(cli, "affected", return_value=(None, [], None)):
            train.train(self.proj(), self.repo, [child], wave=True)
        self.assertEqual(self.gate_args(), ["test_other"])
        tree = self.git("rev-parse", f"big/{tid}^{{tree}}")
        self.assertTrue(any("covered by the train" in row and tree[:12] in row
                            for row in c.find_brief(self.proj(), child).evidence()))
        self.assertFalse(c.ledger_events(self.proj(), ["check_run", "task_done"]))

    def test_a_missing_affected_selection_never_publishes(self):
        from sampo import cli
        tid = self.parent()
        child = self.kid(1, tid, "a.txt", ac="sh suite.sh test_other")
        with mock.patch.object(cli, "affected", side_effect=RuntimeError("unavailable")), \
                self.assertRaisesRegex(c.PolicyError, "affected gate"):
            train.train(self.proj(), self.repo, [child], wave=True)
        self.assertFalse(self.landed(tid, child))
        self.assertFalse(self.has("HEAD", "a.txt"))

    def test_the_branch_moving_after_the_gate_cannot_be_overwritten(self):
        tid = self.parent()
        target = f"big/{tid}"
        child = self.kid(1, tid, "a.txt")
        self.git("commit", "--allow-empty", "-qm", "later")
        later = self.git("rev-parse", "HEAD")
        publish = train._publish_wave

        def moved(*args):
            self.git("update-ref", "refs/heads/" + target, later)
            publish(*args)

        with mock.patch.object(train, "_publish_wave", side_effect=moved), self.assertRaisesRegex(c.PolicyError, "moved"):
            train.train(self.proj(), self.repo, [child], wave=True)
        self.assertEqual(self.git("rev-parse", target), later)
        self.assertFalse(self.meta(child).get("lane_stop", "").startswith("integrated "))
        self.assertFalse(c.ledger_events(self.proj(), ["big_train"]))

    def test_an_unreadable_checkout_list_refuses_the_branch(self):
        tid = self.parent()
        with mock.patch.object(train, "_git", return_value=subprocess.CompletedProcess([], 1, "", "failed")), \
                self.assertRaisesRegex(c.PolicyError, "unreadable"):
            train._integration_base(self.repo, f"big/{tid}")

    def test_holds_use_the_integration_tip_and_a_second_wave_keeps_the_first(self):
        tid = self.parent()
        a = self.kid(1, tid, "first.txt")
        self.train(a)
        base = self.git("rev-parse", f"big/{tid}")
        b = self.kid(2, tid, "test_second.py", OK.format("Second"))
        with mock.patch.object(lanes, "land_holds", wraps=lanes.land_holds) as held:
            train.train(self.proj(), self.repo, [b], wave=True)
        self.assertEqual(held.call_args.kwargs.get("base"), base)
        self.assertTrue(self.has(f"big/{tid}", "first.txt"))
        self.assertTrue(self.has(f"big/{tid}", "test_second.py"))
        self.assertFalse(self.has("HEAD", "first.txt"))
        self.assertFalse(self.has("HEAD", "test_second.py"))

    def test_a_withdrawn_review_after_the_gate_cannot_publish(self):
        tid = self.parent()
        child = self.kid(1, tid, "x.txt")
        p = self.proj()
        publish = train._publish_wave

        def withdrew(*args):
            b = c.find_brief(p, child)
            b.meta.pop("accepted_tip")
            c.save_brief(p, b)
            publish(*args)

        with mock.patch.object(train, "_publish_wave", side_effect=withdrew), self.assertRaises(c.PolicyError):
            train.train(p, self.repo, [child], wave=True)
        self.assertFalse(self.landed(tid, child))
        self.assertFalse(self.meta(child).get("lane_stop", "").startswith("integrated "))

    def test_a_symbolic_parent_ref_never_moves_trunk(self):
        tid = self.parent()
        child = self.kid(1, tid, "x.txt")
        before = self.git("rev-parse", "HEAD")
        self.git("symbolic-ref", f"refs/heads/big/{tid}", self.git("symbolic-ref", "HEAD"))
        self.assertNotEqual(self.train(child, check=False).returncode, 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertFalse(self.has("HEAD", "x.txt"))

    def test_a_sibling_replacing_the_class_a_criterion_names_cannot_earn_coverage(self):
        tid = self.parent()
        child = self.kid(1, tid, "a.txt", ac="sh suite.sh test_other.Other")
        sibling = self.kid(2, tid, "test_other.py", OK.format("Replacement"))
        brief = c.find_brief(self.proj(), sibling)
        brief.preamble += "\nremoves: Other\n"
        c.save_brief(self.proj(), brief)
        with self.assertRaisesRegex(c.PolicyError, child + ".*covered criterion"):
            train.train(self.proj(), self.repo, [child, sibling], wave=True)
        self.assertFalse(self.landed(tid, child))
        self.assertFalse(any("covered by the train" in row for row in c.find_brief(self.proj(), child).evidence()))

    def test_integration_is_not_trunk_proof_or_a_candidate_for_runner_recovery(self):
        from sampo import fastmerge, serve
        tid = self.parent()
        child = self.kid(1, tid, "a.txt")
        p = self.proj()
        brief = c.find_brief(p, child)
        brief.meta.update(big_key="one", builder=c.now())
        c.save_brief(p, brief)
        self.train(child)
        b = c.find_brief(p, child)
        parent = c.find_brief(p, tid)
        self.assertEqual([r["id"] for r in big.wave_state(p, parent)["landed"]], [child])
        self.assertEqual(big._open_children(p, parent), [])
        self.assertFalse(lanes.landed(self.repo, b))
        self.assertFalse(serve._on_trunk(p, b))
        self.assertFalse(train._laneless_on_trunk(self.repo, b))
        self.assertEqual(list(serve._recovery_candidates(p, [b], {})), [])
        self.assertEqual(lanes._slots(p, [b]), ([], [], []))
        self.assertEqual(lanes._stop(b)[0], "integrated")
        self.assertNotIn(child, lanes.stop_causes(p, [b]))
        self.assertEqual(fastmerge.merge_now(p, [child], "test", default=True)["merged"], [])
        self.assertNotIn(c.find_brief(p, child).status, c.CLOSED)
        b.meta["lane_branch"] = "foreman/missing"
        self.assertFalse(train._laneless_on_trunk(self.repo, b))

    def test_write_failure_after_publication_names_the_landing_without_trunk_credit(self):
        tid = self.parent()
        child = self.kid(1, tid, "a.txt")
        p = self.proj()
        save = c.save_brief

        def fail_child(project, brief, *args, **kwargs):
            if brief.id == child and lanes._stop(brief)[0] == "integrated":
                raise OSError("write failed")
            return save(project, brief, *args, **kwargs)

        with mock.patch.object(c, "save_brief", side_effect=fail_child), self.assertRaises(c.PolicyError) as raised:
            train.train(p, self.repo, [child], wave=True)
        self.assertIn(f"big/{tid} advanced to " + self.git("rev-parse", f"big/{tid}"), str(raised.exception))
        self.assertIn(child, str(raised.exception))
        self.assertTrue(self.landed(tid, child))
        self.assertFalse(self.has("HEAD", "a.txt"))
        self.assertNotIn(c.find_brief(p, child).status, c.CLOSED)
        self.assertFalse(c.ledger_events(p, ["check_run", "task_done"]))
