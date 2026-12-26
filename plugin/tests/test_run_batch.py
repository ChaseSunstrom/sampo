"""T-13178: the headless pool can share a builder, never a member's proof."""
import json
import subprocess
import os
from types import SimpleNamespace
from unittest import mock
from pathlib import Path

from helpers import ForemanTestCase
from sampo import cli, core as c, serve


class BatchCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def task(self, name, scope="work.py", check=None, kind="FEATURE"):
        check = check or f"python3 -m unittest test_work.{name}"
        out = self.fm("task", "new", name, "--tier", "S", "--type", kind, "--scope", scope,
                      "--ac", f"{name} works :: {check}", "--step", f"test test_work.{name}", "--json")
        return json.loads(out.stdout)["id"]

    def brief(self, tid):
        return c.find_brief(self.p, tid)


class Group(BatchCase):
    repo_seed = ("shared files", (("work.py", "old"), ("other.py", "other")))

    def group(self, first, skip=(), slots=4, running=()):
        with mock.patch.dict(os.environ, SAMPO_RUN_BATCH="1"):
            return serve._group_run(self.p, self.brief(first), set(skip), list(running), (), slots, SimpleNamespace())

    def test_group_batch_cap_cannot_outrun_remaining_task_budget(self):
        from sampo import lanes
        ids = [self.task(f"Task{i}") for i in range(6)]
        with mock.patch.object(lanes, "recorded_batch_cap", return_value=1):
            self.assertEqual(self.group(ids[0], slots=6).id, ids[0])
        with mock.patch.object(lanes, "recorded_batch_cap", return_value=8) as read:
            host = self.group(ids[0], slots=5)
            read.assert_called_once()
        self.assertEqual(host.meta["batch"], ids[:5])
        self.assertNotIn("batched_in", self.brief(ids[-1]).meta)

    def test_group_pool_dispatches_one_host_instead_of_two_lanes(self):
        ids = [self.task("One"), self.task("Two")]
        started = []

        def refused(p, b, *rest):
            started.append(b)
            return SimpleNamespace(returncode=1, stderr="fixture refusal"), "", "", "", None

        with mock.patch.dict(os.environ, SAMPO_RUN_BATCH="1"), mock.patch.object(c, "code_changed", return_value=False), \
                mock.patch.object(serve, "_lane_start_work", side_effect=refused):
            serve._run_pool(self.p, SimpleNamespace(timeout=1), {}, os.path.join(self.tmp, "run.log"),
                            set(), set(), False, 2, 2)
        self.assertEqual(len(started), 1, [b.id for b in started])
        self.assertEqual(started[0].meta["batch"], ids)
        self.assertEqual(serve._run_units(started[0]), 2)
        self.assertEqual([self.brief(tid).status for tid in ids], ["planned", "planned"])

    def test_group_real_finish_saves_the_proven_host_before_crediting_planned_members(self):
        ids = [self.task(word, check=f"grep -qx {word} work.py", kind="CLEAN") for word in ("alpha", "beta")]
        host = self.group(ids[0])
        self.assertTrue(host.meta["run_batch"])
        self.assertEqual(host.meta["batch"], ids)
        self.fm("focus", host.id)
        path = Path(self.repo, "work.py")
        path.write_text("alpha\n")
        args = ("task", "finish", host.id, "--audit", "checked both markers")
        fail = self.fm(*args, check=False)
        self.assertNotEqual(fail.returncode, 0)
        self.assertIn("beta", fail.stdout + fail.stderr)
        self.assertEqual([self.brief(mid).status for mid in ids], ["planned", "planned"])
        self.assertFalse(c.ledger_events(self.p, ("task_done_in",)))
        path.write_text("alpha\nbeta\n")
        self.fm(*args)
        self.assertEqual(self.brief(host.id).status, "done")
        self.assertEqual([self.brief(mid).meta["done_in"] for mid in ids], [host.id, host.id])
        events = c.ledger_events(self.p, ("task_done", "task_done_in"))
        self.assertEqual([(e["event"], e["task"]) for e in events],
                         [("task_done", host.id), ("task_done_in", ids[0]), ("task_done_in", ids[1])])

    def test_group_uses_the_setting_after_cli_environment_normalization(self):
        with mock.patch.dict(os.environ, FOREMAN_RUN_BATCH="1"):
            os.environ.pop("SAMPO_RUN_BATCH", None)
            self.assertTrue(serve._batch_opt_in(self.p, SimpleNamespace()))
            self.assertFalse(serve._batch_opt_in(self.p, SimpleNamespace(task="T-0001")))

    def test_group_scans_stay_read_only_and_default_off(self):
        first, second = self.task("One"), self.task("Two")
        head = self.brief(first)
        for flag in ("", "0", "1"):
            with mock.patch.dict(os.environ, SAMPO_RUN_BATCH=flag):
                serve._batch(self.p, head, set(), 3, [])
                if flag != "1":
                    self.assertEqual(serve._group_run(self.p, head, set(), [], (), 3, SimpleNamespace()).id, first)
        self.assertNotIn("batched_in", self.brief(second).meta)
        self.assertEqual(len(c.load_briefs(self.p)), 2)

    def test_group_only_same_files_type_verified_and_free_up_to_four(self):
        first = self.task("Similar")
        excluded = [self.task("Similar", "other.py"), self.task("Similar", kind="FIX"),
                    self.task("Similar", check="true"), self.task("Skip")]
        eligible = [self.task(f"Unrelated{i}") for i in range(4)]
        h = self.group(first, [excluded[-1]])
        self.assertTrue(h.meta.get("run_batch"))
        self.assertEqual(h.meta["batch"], [first, *eligible[:3]])
        self.assertEqual(len(h.acceptance()), 4)
        self.assertTrue(serve._run_batch_held(self.p, h, set(), SimpleNamespace(), 3))
        self.assertTrue(serve._run_batch_held(self.p, h, set(), SimpleNamespace(skip=[first]), 4))
        self.assertFalse(serve._run_batch_held(self.p, h, set(), SimpleNamespace(), 4))
        for tid in [*excluded, eligible[3]]:
            self.assertNotIn("batched_in", self.brief(tid).meta)

    def test_group_partial_overlap_rechecks_new_files_and_preserves_the_union(self):
        a, b = self.task("One"), self.task("Two")
        second = self.brief(b)
        second.meta["scope"] = ["work.py", "other.py"]
        c.save_brief(self.p, second)
        busy = self.task("Busy", "other.py", kind="FIX")
        self.assertEqual(self.group(a, running=[self.brief(busy)]).id, a)
        self.assertEqual(len(c.load_briefs(self.p)), 3)
        h = self.group(a)
        self.assertEqual(h.meta.get("batch"), [a, b])
        self.assertEqual(set(h.meta["scope"]), {"work.py", "other.py"})
        self.assertFalse(serve._run_batch_held(self.p, h, set(), SimpleNamespace(), 2))
        second = self.brief(b)
        second.meta["scope"] = ["other.py"]  # union unchanged, no longer overlaps
        c.save_brief(self.p, second)
        self.assertTrue(serve._run_batch_held(self.p, h, set(), SimpleNamespace(), 2))
        second.meta["scope"] = ["work.py"]
        c.save_brief(self.p, second)
        self.assertTrue(serve._run_batch_held(self.p, h, set(), SimpleNamespace(), 2))

    def test_group_never_uses_a_shared_untracked_name_or_folder_as_overlap(self):
        a, b = self.task("One"), self.task("Two", "other.py")
        for path in ("new.py", "pkg/*", "."):
            for tid in (a, b):
                brief = self.brief(tid)
                brief.meta["scope"] = [("work.py" if tid == a else "other.py"), path]
                c.save_brief(self.p, brief)
            self.assertEqual(self.group(a).id, a)
        self.assertEqual(len(c.load_briefs(self.p)), 2)

    def test_group_preserves_caps_holds_and_ownership(self):
        from sampo import budget
        first, second = self.task("One"), self.task("Two")
        self.assertEqual(self.group(first, slots=1).id, first)
        with mock.patch.object(budget, "check_task", return_value="launches capped"):
            self.assertEqual(self.group(first).id, first)
        self.assertEqual(self.group(first, running=[self.brief(second)]).id, first)
        b = self.brief(second)
        for k, v in (("run_batch_returned", "T-1234"), ("builder", "other"), ("depends_on", [first]),
                     ("confirm", True), ("run_claim", "claimed")):
            with self.subTest(field=k):
                b.meta[k] = v
                c.save_brief(self.p, b)
                self.assertEqual(self.group(first).id, first)
                b.meta.pop(k)
        self.assertEqual(len(c.load_briefs(self.p)), 2)


class BatchMeasurement(BatchCase):
    def test_batch_trial_counts_eight_member_hosts_only_with_individual_proof(self):
        from sampo import lanes
        members = [f"T-{i}" for i in range(2, 10)]
        rows = [{"event": "run_lane", "task": "T-1", "data": {"batch_trial": members}},
                {"event": "lane_landed", "task": "T-1", "data": {"tasks": ["T-1"]}},
                {"event": "task_done_in", "task": "T-2", "data": {"host": "T-1", "reason": "batch"}}]
        self.assertEqual(lanes._batch_trial(rows)["batch"]["landed_tasks"], 1)

    @mock.patch.dict(os.environ, SAMPO_RUN_BATCH="1")
    def test_metrics_only_count_landed_members_with_real_credit_and_include_retries(self):
        from sampo import lanes
        def record(kind, task, **data):
            c.log_event(self.p, kind, task=task, data=data)

        for tid, members in [("T-1", []), ("T-2", ["T-3", "T-4", "T-5"]), ("T-6", [])]:
            for i in range(2 if members else 1):
                record("run_lane", tid, batch_trial=members, resume=i > 0)
                record("run_session", tid, lane="lane", minutes=4, tokens=100)
        record("lane_landed", "T-1,T-2", tasks=["T-1", "T-2"])
        record("lane_landed", "T-6", tasks=["T-6"], unverified=True)
        for tid in ("T-3", "T-4", "T-4"):
            record("task_done_in", tid, host="T-2", reason="batch")
        stats = lanes.throughput(self.p)["run_batch"]
        self.assertEqual(stats["default"], "off")
        self.assertEqual(stats["single"]["landed_tasks"], 1)
        self.assertEqual(stats["single"]["one_launch_lanes"], 1)
        self.assertEqual(stats["batch"]["landed_tasks"], 2)
        self.assertEqual(stats["batch"]["one_launch_lanes"], 0)
        self.assertEqual(stats["batch"]["tokens_per_task"], 100)
        self.assertEqual(stats["batch"]["minutes_per_task"], 4)
        self.assertEqual(json.loads(self.fm("lane", "throughput", "--json", env={"SAMPO_RUN_BATCH": "1"}).stdout)["run_batch"], stats)


class Warm(BatchCase):
    repo_seed = ("shared files", (("work.py", "old"), ("other.py", "other")))

    def run_serial(self, scopes, tokens=10, enabled="1", account=None):
        calls = []
        for i, scope in enumerate(scopes):
            self.task(f"Test{i}", scope)
        args = SimpleNamespace(all_projects=False, task=None, sandbox=False, no_sandbox=False, project=self.p.slug,
                               runner=None, wait=1.0, stall_usd=None, max_usd=None, parallel=1, max=len(scopes), timeout=1,
                               stall=20, models="S=sonnet", save=False, fit=False, once=False, serve=False, permission_mode=None)

        def launch(p, tid, cmd, *, locked, **opts):
            self.assertTrue(locked)
            calls.append(cmd)
            sid = opts["env"]["FOREMAN_SESSION_ID"]
            b = self.brief(tid)
            b.add_evidence(c.verify_of(b.acceptance()[0].text), "exit 0", ac=1, tree=c.worktree_id(p.root), ran=True)
            b.meta["status"] = "done"
            c.save_brief(p, b)
            usage = dict(input_tokens=tokens, output_tokens=1, cache_read_input_tokens=0, cache_creation_input_tokens=0)
            opts["stdout"].write(json.dumps(dict(type="result", subtype="success", session_id=sid,
                                                 is_error=False, usage=usage, result="ok")))
            opts["stdout"].flush()
            # The fake builder has already saved its result. Reap it before
            # _launch_serial can stamp the pre-launch brief over that result.
            child = subprocess.Popen(["/bin/true"], **opts)
            child.wait()
            return child

        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(serve, "_inhibit"), \
                mock.patch.object(c, "code_changed", return_value=False), mock.patch.dict(os.environ, SAMPO_RUN_BATCH=enabled), \
                mock.patch.object(serve.accounts, "env_for", return_value=account or {}), \
                mock.patch.object(serve, "_launch_session", side_effect=launch):
            serve._cmd_run(args)
        self.assertEqual(len(calls), len(scopes))
        return calls

    def test_warm_same_files_resume_then_rotate_after_three_tasks(self):
        from sampo import budget
        with mock.patch.dict(os.environ, SAMPO_SPAWN_TABLE="on", FOREMAN_SPAWN_TABLE="on"), \
                mock.patch.object(budget, "record", wraps=budget.record) as charges:
            first, second, third, fourth = self.run_serial(["work.py"] * 4)
        launches = [a for a in charges.call_args_list if a.args[:1] == ("spawn:builder",)]
        self.assertEqual(len(launches), 4)
        self.assertTrue(all(a.kwargs["detail"] == "model=sonnet filled=0" for a in launches))
        sid = first[first.index("--session-id") + 1]
        for cmd in (second, third):
            self.assertNotIn("--session-id", cmd)
            self.assertEqual(cmd[cmd.index("--resume") + 1], sid)
        self.assertNotIn("--resume", fourth)
        self.assertNotEqual(fourth[fourth.index("--session-id") + 1], sid)

    def test_warm_over_context_limit_starts_fresh(self):
        self.assertNotIn("--resume", self.run_serial(["work.py"] * 2, tokens=399999)[1])

    def test_warm_cumulative_usage_resets_before_a_third_launch(self):
        _, second, third = self.run_serial(["work.py"] * 3, tokens=199999)
        self.assertIn("--resume", second)
        self.assertNotIn("--resume", third)

    def test_warm_incomplete_or_unproven_results_are_not_reused(self):
        b = self.brief(self.task("First"))
        usage = dict(input_tokens=20, output_tokens=1, cache_read_input_tokens=10, cache_creation_input_tokens=0)
        result = dict(type="result", subtype="success", session_id="own", is_error=False, usage=usage)
        self.assertIsNone(serve._warm_after(self.p, b, "own", "scope", None, json.dumps(result)))
        b.meta["status"] = "done"
        b.add_evidence(c.verify_of(b.acceptance()[0].text), "exit 0", ac=1, tree=c.worktree_id(self.p.root), ran=True)
        for fields in (dict(session_id="other"), dict(is_error=True), dict(usage={}),
                       dict(usage=dict(usage, cache_read_input_tokens=None))):
            self.assertIsNone(serve._warm_after(self.p, b, "own", "scope", None, json.dumps(dict(result, **fields))))

    def test_warm_unrelated_scope_starts_fresh(self):
        self.assertNotIn("--resume", self.run_serial(["work.py", "other.py"])[1])

    def test_warm_disabled_by_default(self):
        self.assertNotIn("--resume", self.run_serial(["work.py"] * 2, enabled="")[1])


class Drop(BatchCase):
    repo_seed = ("related", (("work.py", "common"), ("one.py", "before"), ("two.py", "before")))

    def setUp(self):
        super().setUp()
        self.ids = [self.task("First"), self.task("Second")]
        for tid, path in zip(self.ids, ["one.py", "two.py"]):
            b = self.brief(tid)
            b.meta["scope"] = ["work.py", path]
            c.save_brief(self.p, b)
        h, _ = cli._make_batch(self.p, self.ids, None, tier="S", run_batch=True)
        self.host = h.id

    def partial_return(self):
        from sampo import bus
        path = json.loads(self.fm("lane", "new", self.host, "--json").stdout)["path"]
        Path(path, "one.py").write_text("first change")
        subprocess.run(["git", "commit", "-qm", "first member", "--", "one.py"], cwd=path, check=True)
        tip = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()
        h = self.brief(self.host)
        h.meta.update(status="active", builder="2026-01-01T00:00:01Z", builder_returned="2026-01-01T00:00:05Z",
                      builder_proc=f"{bus.host_id()}|999999999|1", returned_tip=tip)
        h._write_steps([c.Step(1, True, h.steps()[0].text, False)])
        return h, path

    def test_only_a_partial_return_names_untouched_members_at_the_idle_clean_tip(self):
        from sampo import lanes
        h, path = self.partial_return()
        reason = lanes.resume_cause(self.p, h, set())
        self.assertIn(self.ids[1], reason)
        self.assertNotIn(self.ids[0], reason)
        self.assertFalse(lanes.resume_cause(self.p, h, {os.path.realpath(path)}))
        self.assertFalse(lanes.resume_cause(self.p, h, None))
        for key, value in (("builder", h.meta["builder_returned"]), ("reviewed_tip", h.meta["returned_tip"]),
                           ("accepted_at", c.now()), ("returned_tip", "1" * 40), ("status", "verifying"),
                           ("run_contracts", ["wrong", "wrong"]), ("builder_proc", "foreign|host|1234|1")):
            with self.subTest(key=key), mock.patch.dict(h.meta, {key: value}):
                self.assertFalse(lanes.resume_cause(self.p, h, set()))
        Path(path, "ANDON.md").write_text("blocked")
        self.assertFalse(lanes.resume_cause(self.p, h, set()))
        Path(path, "ANDON.md").unlink()
        Path(path, "two.py").write_text("work in progress")
        self.assertFalse(lanes.resume_cause(self.p, h, set()))

    def test_the_runner_starts_the_half_done_batch_again_and_its_prompt_names_the_open_member(self):  # T-13913 (T-8373)
        h, path = self.partial_return()
        c.save_brief(self.p, h)
        self.assertEqual([(b.id, lane) for b, lane in serve._kept_lanes(self.p, set())], [(self.host, path)])
        taken = self.brief(self.host)  # what the runner's launch reads
        said = serve._recovery_message(taken)
        self.assertIn(self.ids[1], said)
        self.assertNotIn(self.ids[0], said)
        self.assertIn(said, serve._prompt(self.p, taken))

    def test_misleading_step_text_and_completed_steps_never_resume_a_batch(self):
        from sampo import lanes
        h, _ = self.partial_return()
        text = h.steps()[1].text
        h._write_steps([c.Step(2, False, "inspect " + text, True)])
        self.assertFalse(lanes.resume_cause(self.p, h, set()))
        h._write_steps([c.Step(2, True, text, False)])
        self.assertFalse(lanes.resume_cause(self.p, h, set()))

    def test_drop_from_clean_lane_returns_one_member_and_only_credits_proven_survivor(self):
        path = json.loads(self.fm("lane", "new", self.host, "--json").stdout)["path"]
        self.fm("focus", self.host, cwd=path)
        self.fm("batch", self.host, "--drop", self.ids[1], cwd=path)
        h = self.brief(self.host)
        self.assertEqual(h.meta["batch"], self.ids[:1])
        self.assertEqual([a.text.split(":")[0] for a in h.acceptance()], self.ids[:1])
        self.assertNotIn("batched_in", self.brief(self.ids[1]).meta)
        h.add_evidence(c.verify_of(h.acceptance()[0].text), "exit 0", ac=1, tree="abc", ran=True)
        cli._proof_required(self.p, h, tree="abc")
        h.meta["status"] = "verifying"
        cli._settle_batch(self.p, h, True)
        self.assertEqual(self.brief(self.ids[0]).status, "planned")
        h.meta["status"] = "done"
        c.save_brief(self.p, h)
        cli._settle_batch(self.p, h, True)
        self.assertEqual(self.brief(self.ids[0]).meta["done_in"], h.id)
        self.assertEqual(self.brief(self.ids[1]).status, "planned")

    def test_drop_refused_outside_the_lane_or_after_edits(self):
        path = json.loads(self.fm("lane", "new", self.host, "--json").stdout)["path"]
        self.assertNotEqual(self.fm("batch", self.host, "--drop", self.ids[1], check=False).returncode, 0)
        Path(path, "work.py").write_text("pending")
        self.assertNotEqual(self.fm("batch", self.host, "--drop", self.ids[1], cwd=path, check=False).returncode, 0)
        self.assertEqual(self.brief(self.host).meta["batch"], self.ids)

    def test_drop_an_unedited_member_keeps_survivors_index_and_working_files(self):
        path = json.loads(self.fm("lane", "new", self.host, "--json").stdout)["path"]
        self.fm("focus", self.host, cwd=path)
        Path(path, "one.py").write_text("stage")
        subprocess.run(["git", "add", "one.py"], cwd=path, check=True)
        Path(path, "one.py").write_text("unstaged")
        self.fm("batch", self.host, "--drop", self.ids[1], cwd=path)
        self.assertEqual(c._git(path, "show", ":one.py"), "stage")
        self.assertEqual(Path(path, "one.py").read_text(), "unstaged")
        self.assertEqual(set(self.brief(self.host).meta["scope"]), {"one.py", "work.py"})
        self.assertNotIn("batched_in", self.brief(self.ids[1]).meta)

    def test_drop_cannot_relabel_mixed_edits_or_a_changed_scope(self):
        path = json.loads(self.fm("lane", "new", self.host, "--json").stdout)["path"]
        Path(path, "two.py").write_text("failed attempt")
        for change in (False, True):
            if change:
                gone = self.brief(self.ids[1])
                gone.meta["scope"] = ["work.py"]
                keep = self.brief(self.ids[0])
                keep.meta["scope"].append("two.py")
                c.save_brief(self.p, keep)
                c.save_brief(self.p, gone)
            self.assertNotEqual(self.fm("batch", self.host, "--drop", self.ids[1], cwd=path, check=False).returncode, 0)
            self.assertEqual(Path(path, "two.py").read_text(), "failed attempt")
            self.assertEqual(self.brief(self.host).meta["batch"], self.ids)

    def test_drop_missing_red_stale_or_changed_member_proof_never_earns_credit(self):
        h = self.brief(self.host)
        first, second = (c.verify_of(a.text) for a in h.acceptance())
        h.add_evidence(first, "exit 0", ac=1, tree="abc", ran=True)
        for result, tree in (("exit 0", "old"), ("exit 1", "abc")):
            h.add_evidence(second, result, ac=2, tree=tree, ran=True)
            with self.assertRaises(c.PolicyError):
                cli._proof_required(self.p, h, tree="abc")
        h.add_evidence(second, "exit 0", ac=2, tree="abc", ran=True)
        cli._proof_required(self.p, h, tree="abc")
        member = self.brief(self.ids[0])
        member.add_ac("added since dispatch", "python3 -m unittest test_more")
        c.save_brief(self.p, member)
        with self.assertRaises(c.PolicyError):
            cli._proof_required(self.p, h, tree="abc")
