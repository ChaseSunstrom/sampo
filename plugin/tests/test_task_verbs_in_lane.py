"""T-4606: a task verb run with a lane worktree as the working directory either writes to the task or refuses loudly,
never exits 0 having written nothing. Seen on a real project: `sampo task audit ID intent HOW RESULT` from inside a lane
printed only `Next: sampo next` and recorded nothing, while the same command from the main checkout recorded it. Cause:
the task was a builder's (sampo lane brief marks it), which a verb that closes or audits it refuses from a lane; the
refusal's last line, the one a `| tail` or a skimmer keeps, was the generic `Next: sampo next`. The refusal now ends in
the command that works (from the main checkout) and says nothing was written. The fixture is a project with a lane
worktree and a task made in the lane; each verb runs with cwd inside that lane, on a plain task and on a builder's."""
# map-links: plugin/lib/sampo/cli.py
import json
import os

from test_lane_train import TrainCase

from sampo import core as c


class VerbsInLane(TrainCase):
    builder = False

    def setUp(self):
        super().setUp()
        self.tid = self.lane(1, "a.txt")
        self.path = os.path.join(self.tmp, "lane1")
        if self.builder:
            p = c.find_project(self.repo)
            b = c.find_brief(p, self.tid)
            b.meta["builder"] = c.now()
            c.save_brief(p, b)

    def brief(self):
        return c.find_brief(c.find_project(self.repo), self.tid)

    def run_in_lane(self, *argv):
        return self.fm("task", *argv, cwd=self.path, check=False)

    def written_or_refused(self, r, wrote):
        """exit 0 means it wrote; a refusal exits non-zero, says why, and the last line names the command that works."""
        if r.returncode == 0:
            self.assertTrue(wrote(), f"exit 0 and nothing written:\n{r.stdout}\n{r.stderr}")
            return
        self.assertFalse(wrote(), "a refusal wrote nothing")
        self.assertIn("sampo: refused:", r.stderr)
        last = r.stderr.strip().splitlines()[-1]
        self.assertNotEqual(last, "Next: sampo next", "the last line names the real next step")
        self.assertRegex(last, r"^Next: .*sampo task ")

    def test_audit_from_the_lane(self):
        r = self.run_in_lane("audit", self.tid, "intent", "read the diff", "matches the request")
        self.written_or_refused(r, lambda: bool(self.brief().audits()))
        if r.returncode == 0:
            self.assertIn("audit (intent) recorded", r.stdout)
        else:
            self.assertIn("Nothing was written", r.stderr)
            self.assertIn(f"sampo task audit {self.tid} intent", r.stderr.strip().splitlines()[-1])

    def test_done_finish_and_drop_from_the_lane(self):
        for verb in ("done", "finish", "drop"):
            r = self.run_in_lane(verb, self.tid)
            self.assertTrue(r.returncode != 0 or self.brief().status in ("done", "dropped"), (verb, r.stdout, r.stderr))
            if self.builder:
                self.assertEqual(r.returncode, 2, (verb, r.stdout, r.stderr))
                # T-7095: a close stays refused until the lane's work has landed, so the way on is the lane step
                step = "sampo task drop" if verb == "drop" else "sampo lane land"
                self.assertIn(f"{step} {self.tid}", r.stderr.strip().splitlines()[-1])

    def test_log_from_the_lane(self):
        r = self.run_in_lane("log", self.tid, "steer: a note from the lane")
        self.written_or_refused(r, lambda: "a note from the lane" in self.brief().section("Log"))
        self.assertEqual(r.returncode, 0, "builders log from their lane: it must work")

    def test_set_from_the_lane(self):
        r = self.run_in_lane("set", self.tid, "--section", "Non-goals", "--text", "nothing else from the lane")
        self.written_or_refused(r, lambda: "nothing else from the lane" in self.brief().section("Non-goals"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_ac_add_from_the_lane(self):
        r = self.run_in_lane("ac", self.tid, "add", "a second criterion", "--verify", "true")
        self.written_or_refused(r, lambda: "a second criterion" in self.brief().section("Acceptance criteria"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_step_add_from_the_lane(self):
        r = self.run_in_lane("step", self.tid, "add", "a second step from the lane")
        self.written_or_refused(r, lambda: "a second step from the lane" in self.brief().section("Steps"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def finding_rows(self):
        rows = [e.get("data") or {} for e in c.ledger_events(c.find_project(self.repo), kinds=["finding"])]
        return [d for d in rows if d.get("text") == "a finding from the lane"]

    def test_finding_from_the_lane(self):
        # a plain task takes its finding from its lane, as the main checkout does; a builder's lane refuses it (T-11749: it
        # could reopen the builder's own lane), naming the main checkout, and no lane is removed for a finding
        r = self.run_in_lane("finding", self.tid, "edge", "confirmed", "a finding from the lane", "--run", "false")  # T-12185
        if not self.builder:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("edge finding confirmed", r.stdout)
            self.assertTrue(self.finding_rows())
            return
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("builder's task", r.stderr)
        self.assertIn("Nothing was written", r.stderr)
        self.assertIn(f"sampo task finding {self.tid}", r.stderr.strip().splitlines()[-1])
        self.assertNotIn("sampo lane rm", r.stderr, "a finding is no close: no lane is removed for it")
        self.assertFalse(self.finding_rows(), "no finding row was written")

    def test_the_same_verbs_from_the_main_checkout_write(self):
        self.fm("task", "audit", self.tid, "intent", "read the diff", "matches the request")
        self.assertTrue(self.brief().audits())
        self.fm("task", "log", self.tid, "steer: a note from main")
        self.assertIn("a note from main", self.brief().section("Log"))
        self.assertTrue(json.loads(self.fm("task", "show", self.tid, "--json").stdout))


class BuilderTaskInLane(VerbsInLane):
    """reruns: VerbsInLane with the task marked a builder's: the refusal rule keys on that mark, so each verb
    from the lane is refused and names the command to run from the main checkout instead."""
    builder = True

    def test_finding_from_a_nested_git_folder_in_the_lane_is_refused(self):
        # T-11749 adversary review: a nested `.git` folder inside the lane makes cwd's project None, so in_lane was False
        # and -p SLUG (which reaches the main project) recorded the finding; the refusal keys on the cwd being in the
        # task's own lane too
        nested = os.path.join(self.path, "nested")
        os.makedirs(os.path.join(nested, ".git"))
        slug = c.find_project(self.repo).slug
        r = self.fm("-p", slug, "task", "finding", self.tid, "edge", "confirmed", "a finding from the lane",
                    cwd=nested, check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("builder's task", r.stderr)
        self.assertFalse(self.finding_rows(), "no finding row was written from a nested folder in a builder's lane")

    def test_the_same_verbs_from_the_main_checkout_write(self):
        # T-10583: a builder's task with its lane still live is refused from the main checkout too (T-7934 review: the
        # refusal keys on the task's own live lane) for a close; T-10300 (merged later) records an audit there, which is
        # no close. 2026-12-04: so the close verb is the one checked here; an unlanded lane's finish is still refused
        r = self.fm("task", "finish", self.tid, "--audit", "self: checked", check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("builder's task", r.stderr)
        self.assertNotEqual(self.brief().status, "done")
        self.fm("lane", "rm", self.tid)
        super().test_the_same_verbs_from_the_main_checkout_write()

    def test_audit_refusal_names_the_main_checkout(self):
        r = self.run_in_lane("audit", self.tid, "intent", "read the diff", "matches the request")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.brief().audits(), [])
        self.assertIn("builder's task", r.stderr)
        self.assertIn("cd ", r.stderr.strip().splitlines()[-1])
        self.assertNotIn(self.path, r.stderr.strip().splitlines()[-1], "the main checkout, not the lane")
        self.assertTrue(self.brief().meta.get("builder"))

    def test_auto_from_the_lane_is_refused_before_any_step_runs(self):  # T-7934: the routine closes too, so it refuses too
        r = self.run_in_lane("auto", self.tid, "--step", "1", "--run", "true", "--audit", "self: checked")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("Nothing was written", r.stderr)
        self.assertEqual(self.brief().audits(), [])
        self.assertNotEqual(self.brief().status, "done")
        self.assertIn(f"sampo lane land {self.tid}", r.stderr.strip().splitlines()[-1])  # T-7095: as for done and finish

    def test_auto_with_project_flag_from_the_lane_is_still_refused(self):  # T-7934 review: -p SLUG's project has no lane
        slug = c.find_project(self.repo).slug
        r = self.fm("-p", slug, "task", "auto", self.tid, "--step", "1", "--run", "true", "--audit", "self: checked",
                    cwd=self.path, check=False)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("Nothing was written", r.stderr)
        self.assertEqual(self.brief().audits(), [])
        self.assertNotEqual(self.brief().status, "done")


class BuiltThenDone(TrainCase):  # T-10339: a finish inside a lane never reads done; only the land that merges it does
    def test_finish_in_lane_waits_verifying_and_the_land_sets_done(self):
        from sampo import outcomes
        tid = self.lane(1, "a.txt")
        p = c.find_project(self.repo)
        outs = {tid: dict(type="FEATURE", tier="S", window_done=True, fate="held")}
        r = self.fm("task", "finish", tid, "--run", "true", "--audit", "self review of the diff", "--commit", "work",
                    cwd=os.path.join(self.tmp, "lane1"), check=False, env={"FOREMAN_HARNESS": "fm-code"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # "built" is trunk's "verifying" (T-9670): closed in its lane, its commit not on trunk yet
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "verifying", r.stdout + r.stderr)
        self.assertIn("built in lane", r.stdout)
        self.assertIn("verifying", r.stdout)
        def events():
            return [e["event"] for e in c.ledger_events(c.find_project(self.repo), kinds=["task_done", "task_verifying"])
                    if e.get("task") == tid]
        self.assertEqual(events(), ["task_verifying"])
        self.assertEqual(outcomes.harness_record(p, "fm-code", "FEATURE", "S", outs), (0, 0))
        self.assertFalse(self.git("show", "HEAD:a.txt"))
        self.train(tid)  # the merge puts its commit on trunk
        landed = self.fm("lane", "land", check=False, env={"FOREMAN_HARNESS": "fixture-land"})
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "done", landed.stdout + landed.stderr)
        self.assertEqual(events(), ["task_verifying", "task_done"])
        self.assertEqual(self.git("show", "HEAD:a.txt"), "1", "done means its file is on trunk")
        rows = [e["data"] for e in c.ledger_events(p, ("task_verifying", "task_done"), task=tid)]
        self.assertEqual([r["harness"] for r in rows], ["fm-code", "fixture-land"])
        self.assertEqual(outcomes.harness_record(p, "fm-code", "FEATURE", "S", outs), (1, 0), rows)
        self.assertEqual(outcomes.harness_record(p, "fixture-land", "FEATURE", "S", outs), (0, 0))


class DoneNotLandedMetric(TrainCase):  # T-10339
    def done_lane(self, n=1, name="a.txt", status="done"):
        """Simulate a historical close from before the landing gate."""
        tid = self.lane(n, name)
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["status"] = status
        c.save_brief(p, b)
        return tid

    def report(self):
        from sampo import lanes
        p = c.find_project(self.repo)
        return lanes.done_not_landed(p, c.load_briefs(p))

    def rows(self):
        return [e["data"] for e in c.ledger_events(c.find_project(self.repo), kinds=["done_not_landed"])]

    def test_branch_examples_count_even_tasks_outside_the_report_sample(self):
        from sampo import cli
        ids = [f"T-{i}" for i in range(1, 21)]
        self.assertEqual(cli._branch_examples(ids, 27), "T-1, T-2, T-3 and 24 more")
        self.assertEqual(cli._branch_examples(ids[:3], 3), "T-1, T-2, T-3")

    def test_next_reports_unique_tasks_and_a_weekly_count_that_returns_to_zero(self):
        from unittest import mock
        from sampo import lanes
        tid = self.done_lane()
        self.git("branch", "foreman/" + tid, "foreman/lane1")
        self.assertIn(f"1 done but not on trunk ({tid})", self.fm("next").stdout)
        data = json.loads(self.fm("next", "--json").stdout)["done_not_landed"]
        self.assertEqual((data["count"], data["unknown"], data["tasks"]), (1, 0, [tid]))
        self.assertEqual([(x["count"], x["tasks"]) for x in self.rows()], [(1, [tid])])
        self.assertRegex(self.rows()[0]["week"], r"^\d{4}-W\d\d$")
        with mock.patch.object(lanes, "_branch_delta", side_effect=AssertionError("already checked")):
            self.assertEqual(self.report()["tasks"], [tid])
            self.assertEqual(len(self.rows()), 1, "same week and count")
            with mock.patch.object(lanes.time, "gmtime", return_value=lanes.time.gmtime(0)):
                self.report()
        self.assertEqual([r["count"] for r in self.rows()], [1, 1])
        self.git("merge", "-q", "--no-ff", "-m", "land", "foreman/lane1")
        self.assertNotIn("done but not on trunk", self.fm("next").stdout)
        self.assertEqual([x["count"] for x in self.rows()], [1, 1, 0])

    def test_archived_task_and_removed_lane_still_have_a_kept_branch(self):
        tid = self.done_lane()
        self.git("branch", "foreman/" + tid, "foreman/lane1")
        self.git("worktree", "remove", "--force", os.path.join(self.tmp, "lane1"))
        self.git("branch", "-D", "foreman/lane1")
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        folder = os.path.join(p.dir, "archive", "week")
        os.makedirs(folder)
        os.rename(b.path, os.path.join(folder, os.path.basename(b.path)))
        self.assertEqual(self.report()["tasks"], [tid])
        self.git("branch", "-D", "foreman/" + tid)
        self.assertEqual(self.report()["count"], 0)

    def test_archiving_a_custom_lane_or_losing_its_brief_cannot_claim_zero(self):
        tid = self.done_lane()
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        b.meta["lane_branch"] = "worktree-agent-kept"
        c.save_brief(p, b)
        self.git("branch", b.meta["lane_branch"], "foreman/lane1")
        self.git("branch", "personal-note", "foreman/lane1")
        self.assertEqual(self.report()["tasks"], [tid])
        folder = os.path.join(p.dir, "archive", "week")
        os.makedirs(folder)
        archived = os.path.join(folder, os.path.basename(b.path))
        os.rename(b.path, archived)
        view = self.report()
        self.assertEqual((view["count"], view["unknown"], view.get("unowned")), (0, 1, 1))
        line = self.fm("next").stdout
        self.assertIn("1 unowned lane branch", line)
        self.assertNotIn("done task(s) need", line)
        self.git("branch", "foreman/" + tid, "foreman/lane1")
        self.assertEqual(self.report()["unknown"], 0, "the canonical ref finds the archived custom owner too")
        os.rename(archived, archived + ".unreadable")
        view = self.report()
        self.assertEqual((view["count"], view["unknown"], view.get("unowned")), (0, 2, 2))
        self.assertEqual([row["count"] for row in self.rows()], [1])

    def test_a_cherry_pick_and_a_later_revert_each_invalidate_the_content_check(self):
        tid = self.done_lane()
        self.assertEqual(self.report()["tasks"], [tid])
        self.git("cherry-pick", "-x", "foreman/lane1")
        self.assertEqual(self.report()["count"], 0)
        self.git("revert", "--no-edit", "HEAD")
        self.assertEqual(self.report()["tasks"], [tid])

    def test_the_configured_integration_branch_is_the_trunk(self):
        tid = self.done_lane()
        self.assertEqual(self.report()["tasks"], [tid])
        self.git("branch", "build", "foreman/lane1")
        setting = os.path.join(c.find_project(self.repo).dir, "run.integration-branch")
        c.write_atomic(setting, "build\n")
        self.assertEqual(self.report()["count"], 0)
        c.write_atomic(setting, "no such branch\n")
        self.assertIsNone(self.report())
        self.assertEqual([x["count"] for x in self.rows()], [1, 0])

    def test_check_budget_and_ambiguous_changes_never_publish_a_partial_count(self):
        from unittest import mock
        from sampo import lanes
        first = self.done_lane()
        self.done_lane(2, "b.txt")
        self.done_lane(3, "c.txt", status="verifying")
        with mock.patch.object(lanes, "_DONE_CHECKS", 1):
            view = self.report()
        self.assertEqual((view["tasks"], view["unknown"]), ([first], 1))
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.report()["count"], 2)
        with open(os.path.join(self.repo, "a.txt"), "w") as f:
            f.write("conflicting content\n")
        self.git("add", "a.txt")
        self.git("commit", "-qm", "a different fix")
        view = self.report()
        self.assertEqual((view["count"], view["unknown"]), (1, 1))
        self.assertEqual([x["count"] for x in self.rows()], [2])

    def test_incomplete_weeks_record_one_separate_lower_bound_even_if_trunk_moves(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes
        p = c.find_project(self.repo)
        briefs = [SimpleNamespace(id=f"T-{i:04d}", status="done", meta={}) for i in (1, 2)]
        refs = {"foreman/" + b.id: f"{i:040x}" for i, b in enumerate(briefs, 1)}
        def partials():
            return [e["data"] for e in c.ledger_events(p, kinds=["done_not_landed_partial"])]
        with mock.patch.object(lanes, "_done_refs") as inventory, \
                mock.patch.object(lanes, "_branch_delta", return_value="finished"), \
                mock.patch.object(lanes, "_DONE_CHECKS", 1):
            inventory.return_value = ("main", "a" * 40, refs)
            with mock.patch.object(c, "log_event", return_value=None) as busy:
                lanes.done_not_landed(p, briefs)
                busy.assert_called_once()
                self.assertFalse(busy.call_args.kwargs["wait"])
            self.assertEqual(partials(), [])
            for head in "bc":
                inventory.return_value = ("main", head * 40, refs)
                view = lanes.done_not_landed(p, briefs)
                self.assertEqual((view["count"], view["unknown"]), (1, 1))
            row, = partials()
            self.assertEqual((row["count"], row["unknown"], row["partial"], row["head"]), (1, 1, True, "b" * 40))
            self.assertEqual(self.rows(), [], "lower bounds cannot enter the complete series")
            inventory.return_value = ("main", "d" * 40, refs)
            with mock.patch.object(lanes.time, "gmtime", return_value=lanes.time.gmtime(0)):
                lanes.done_not_landed(p, briefs)
                lanes.done_not_landed(p, briefs)
            self.assertEqual(len({row["week"] for row in partials()}), 2)
            self.assertEqual([(x["count"], x["unknown"]) for x in self.rows()], [(2, 0)])

    def test_large_backlog_bounds_new_checks_and_shares_one_progress_record(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes
        p = c.find_project(self.repo)
        briefs = [SimpleNamespace(id=f"T-{i:04d}", status="done", meta={}) for i in range(1, 1001)]
        refs = {"foreman/" + b.id: f"{i:040x}" for i, b in enumerate(briefs, 1)}
        held = c.lock_hold(os.path.join(p.dir, "done-unlanded.json.lock"))
        with mock.patch.object(lanes, "_done_refs", return_value=("main", "a" * 40, refs)) as inventory, \
                mock.patch.object(lanes, "_branch_delta", return_value="finished") as check:
            with held:
                self.assertIsNone(lanes.done_not_landed(p, briefs))
                inventory.assert_not_called()
            for step in (1, 2):
                view = lanes.done_not_landed(p, briefs)
                self.assertEqual(inventory.call_count, step)
                self.assertEqual(check.call_count, 8 * step)
                self.assertEqual((view["count"], view["unknown"]), (8 * step, 1000 - 8 * step))
            self.assertEqual(len({call.args[2] for call in check.call_args_list}), 16)
        self.assertEqual(self.rows(), [], "only complete observations enter the ledger")

    def test_ambiguous_ownership_and_busy_ledger_never_confirm_a_missing_branch(self):
        from unittest import mock
        from sampo import lanes
        tid = self.done_lane()
        p = c.find_project(self.repo)
        b = c.find_brief(p, tid)
        other = c.Brief.parse("---\nid: T-9999\nstatus: active\nlane_branch: foreman/lane1\n---\n", "T-9999.md")
        with mock.patch.object(lanes, "_branch_delta", side_effect=AssertionError("ambiguous holder")):
            view = lanes.done_not_landed(p, [b, other])
        self.assertEqual((view["count"], view["unknown"]), (0, 1))
        with mock.patch.object(c, "log_event", return_value=None) as busy:
            self.assertEqual(self.report()["tasks"], [tid])
            self.assertFalse(busy.call_args.kwargs["wait"])
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.report()["tasks"], [tid])
        self.assertEqual([x["count"] for x in self.rows()], [1])

    def test_unknown_tips_back_off_leave_room_for_fresh_work_then_recover_or_escalate(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes
        p = c.find_project(self.repo)
        briefs = [SimpleNamespace(id=f"T-{i:04d}", status="done", meta={}) for i in (1, 2, 3)]
        refs = {"foreman/" + b.id: f"{i:040x}" for i, b in enumerate(briefs, 1)}
        reads = iter(["unknown", "finished", "unknown", "equivalent", "unknown", "unknown"])
        with mock.patch.object(lanes, "_done_refs", return_value=("main", "a" * 40, refs)), \
                mock.patch.object(lanes, "_branch_delta", side_effect=reads) as check, \
                mock.patch.object(lanes, "_DONE_CHECKS", 1), mock.patch.object(lanes.time, "time", return_value=1000) as now:
            self.assertEqual(lanes.done_not_landed(p, briefs)["unknown"], 3)
            now.return_value = 1060  # the retry is due, but unseen tips get their turn first
            self.assertEqual(lanes.done_not_landed(p, briefs)["tasks"], ["T-0002"])
            self.assertEqual(lanes.done_not_landed(p, briefs)["unknown"], 2)
            self.assertEqual(lanes.done_not_landed(p, briefs)["unknown"], 1)
            self.assertEqual(lanes.done_not_landed(p, briefs)["unknown"], 1)
            self.assertEqual(check.call_count, 4)
            now.return_value = 1120
            self.assertEqual(lanes.done_not_landed(p, briefs)["unknown"], 1)
            now.return_value = 1239
            self.assertEqual(lanes.done_not_landed(p, briefs)["unknown"], 1)
            self.assertEqual(check.call_count, 5)
            for now.return_value in (1240, 9000):
                view = lanes.done_not_landed(p, briefs)
                self.assertEqual(view["review"], ["T-0003"])
                self.assertEqual(view["review_count"], 1)
            self.assertEqual(check.call_count, 6)
        self.assertEqual(self.rows(), [])

    def test_slow_git_checks_defer_without_spending_branch_review_attempts(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import lanes
        p = c.find_project(self.repo)
        b = SimpleNamespace(id="T-0001", status="done", meta={})
        refs = {"foreman/" + b.id: "b" * 40}
        slow = SimpleNamespace(returncode=124)
        files = SimpleNamespace(returncode=0, stdout="a.txt\0")
        changed = SimpleNamespace(returncode=1)
        with mock.patch.object(lanes, "_done_refs", return_value=("main", "a" * 40, refs)), \
                mock.patch.object(c, "_git") as git, mock.patch.object(lanes.time, "time", return_value=1000) as now:
            for prefix in ([], [files], [files, changed]):
                git.side_effect = [*prefix, slow]
                for _ in range(2):  # a quick repeat respects the cooldown
                    view = lanes.done_not_landed(p, [b])
                    self.assertEqual((view["count"], view["unknown"], view["review"]), (0, 1, []))
                now.return_value += 60
            self.assertEqual(git.call_count, 6)
            git.side_effect = [files, changed, SimpleNamespace(returncode=0)]
            self.assertEqual(lanes.done_not_landed(p, [b])["tasks"], [b.id])
            self.assertIsNone(lanes._branch_delta(self.repo, "a" * 40, "b" * 40, 0))
            self.assertEqual(git.call_count, 9)

    def test_expired_scan_never_passes_a_negative_timeout_to_git(self):
        from unittest import mock
        from sampo import lanes
        p = c.find_project(self.repo)
        with mock.patch.object(lanes, "_git") as git, self.assertRaises(OSError):
            lanes._done_refs(p, p.root, 0)
        git.assert_not_called()
