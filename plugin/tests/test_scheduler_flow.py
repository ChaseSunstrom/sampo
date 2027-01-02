"""Scheduler boundary regressions, without model calls."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

import helpers  # noqa: F401  (put plugin/lib on the import path in isolated test children)
from sampo import serve as s


class SchedulerFlow(unittest.TestCase):
    def test_first_worker_checks_existing_commits_without_trusting_the_message(self):
        root = helpers.git_repo(self.enterContext(tempfile.TemporaryDirectory()))
        p = NS(root=root)
        b = NS(id="T-8261", type="FIX", title="lease cleanup", meta={"created": "2025-01-02T00:00:00Z"},
               acceptance=lambda: [], section=lambda name: "")
        def add(subject):
            result = s.c._git(root, "commit", "-q", "--allow-empty", "-m", subject, proc=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return s.c._git_head(root)
        prior = add("T-8261: untrusted subject")
        trailer = add("repair\n\nSampo-Task: T-8261")
        unrelated = [add("T-82610"), add("T-8261 with T-5"), add("T-8261\n\nSampo-Task: T-9"),
                     add("something else\n\nmentions T-8261 in the body")]
        with patch.object(s.c, "next_action", return_value="check"), patch.object(s.c, "last_change"), \
                patch.object(s, "_worker_target", return_value=""):
            text = s._prompt(p, b)
        self.assertIn(prior[:12], text)
        self.assertIn(trailer[:12], text)
        self.assertIn("verify each criterion", text)
        self.assertNotIn("untrusted subject", text)
        for sha in unrelated:
            self.assertNotIn(sha[:12], text)
        self.assertEqual(b.meta, {"created": "2025-01-02T00:00:00Z"})

    def test_history_hint_is_bounded_optional_and_rejects_incomplete_git_output(self):
        b = NS(id="T-8261", type="FIX", meta={"created": "2025-01-02T00:00:00Z"})
        def record(i):
            return f"{i:040x}\0{'b'*40}\0T-8261\0\0"
        raw = "".join(record(i << 152) for i in range(10))
        with patch.object(s.c, "_git", return_value=raw) as log:
            hint = s._prior_work_hint(".", b)
            self.assertEqual(log.call_count, 1)
            self.assertLessEqual(log.call_args.kwargs["timeout"], 1)
            self.assertLess(len(hint), 260)
            self.assertIn("000000000000", hint)
            self.assertNotIn("090000000000", hint)
            self.assertIn("7 left out", hint)
            for broken in ("", raw[:-1], raw + "truncated\0", raw.replace("0", "!", 1)):
                log.return_value = broken
                self.assertEqual(s._prior_work_hint(".", b), "")
        for flag in ("run_kept", "batch", "batched_in"):
            b.meta[flag] = True
            with patch.object(s.c, "_git") as log:
                self.assertEqual(s._prior_work_hint(".", b), "")
                log.assert_not_called()
            del b.meta[flag]

    def test_queue_does_not_charge_recoveries(self):
        candidates = [(NS(id=f"T-{i}", meta={}), "lane") for i in range(100)]
        with patch.object(s, "_kept_lanes", return_value=candidates), \
                patch.object(s, "_stamp_kept_returns", return_value={}), \
                patch.object(s, "_mark_resume") as charge, patch("sampo.pilotsig.held", return_value=False):
            for _ in range(3):
                self.assertEqual(s._queue_kept(None, set(), set(), set(), {}), candidates)
            charge.assert_not_called()

    def test_busy_recovery_preserves_siblings_and_cannot_be_picked_as_fresh_work(self):
        from sampo import lanes
        project = NS(slug="fixture", dir=self.enterContext(tempfile.TemporaryDirectory()))
        tasks = [NS(id=f"T-{i}", status="active", meta={}) for i in (1, 2, 3, 4)]
        # One busy take-back must not stop the scan before a later sibling's three-strike replan.
        Path(project.dir, "ledger.jsonl").write_text('{"event":"lane_recover","task":"T-4"}\n' * 3)
        def restore(p, b):
            if b is tasks[1]:
                raise s.c.LockTimeout("project busy")
            return b
        skip, resumed = {"T-9"}, {"T-8"}
        with patch.object(s.c, "state_dir", return_value=project.dir), patch.object(s.c, "load_briefs", return_value=[]), \
                patch.object(s, "replan_rework") as replan, \
                patch.object(s, "_recovery_candidates", return_value=[(b, ".") for b in tasks]), \
                patch.object(s, "_lane_has_work", return_value=True), patch.object(lanes, "resume_within_cap", return_value=True), \
                patch.object(s, "_resume_model", side_effect=restore) as pick, patch("sampo.pilotsig.held", return_value=False), \
                patch.object(s, "_stamp_kept_returns", return_value={}) as stamp, patch.object(s, "_mark_resume") as charge:
            queued = s._queue_kept(project, skip, resumed, {"T-7"}, {})
        replan.assert_called_once()
        self.assertIs(replan.call_args.args[1], tasks[3])
        self.assertIn("3 rework events", replan.call_args.args[2])
        self.assertNotIn(tasks[3], [call.args[1] for call in pick.call_args_list])
        self.assertEqual([b.id for b, lane in queued], ["T-1", "T-3"])
        self.assertEqual(skip, {"T-2", "T-4", "T-9"})
        self.assertEqual(resumed, {"T-1", "T-3", "T-8"})
        self.assertEqual(stamp.call_args.args[1], {"T-1", "T-2", "T-3", "T-4", "T-7", "T-8", "T-9"})
        self.assertLessEqual(sum(call.args[1] is tasks[1] for call in pick.call_args_list), 3)
        charge.assert_not_called()

    def test_discovery_does_not_publish_a_resume_it_could_not_return(self):
        resumed = {"T-0"}
        with patch.object(s, "_kept_lanes", return_value=[(NS(id="T-1"), ".")]), \
                patch("sampo.pilotsig.held", return_value=False), \
                patch.object(s, "_stamp_kept_returns", side_effect=s.c.LockTimeout("project busy")):
            with self.assertRaises(s.c.LockTimeout):
                s._queue_kept(None, set(), resumed, set(), {})
        self.assertEqual(resumed, {"T-0"})

    def test_elapsed_time_is_not_a_new_reason_to_park_the_same_lane(self):
        for clock, before, after in (
                ("its builder stopped with nothing running in its lane for {} h and never returned; check status", "5.0", "54.5"),
                ("its builder stopped with nothing new in its lane for {} min (the stall limit is 90 min)", "95", "125")):
            with self.subTest(clock=clock), patch.object(s, "_set_resume") as write:
                b = NS(status="active", id="T-1", meta=dict(lane="a", run_kept="a", resume_why=clock.format(before)))
                self.assertIs(s._park_once(None, b, clock.format(after)), b)
                write.assert_not_called()
                for why in (clock.format(after) + " (new finding)", clock.format("1"),
                            "reviewer has been waiting for 55 min"):
                    s._park_once(None, b, why)
                    write.assert_called_once_with(None, b.id, why)
                    write.reset_mock()
                b.meta["lane"] = "b"
                s._park_once(None, b, clock.format(after))
                write.assert_called_once()

    def test_park_idempotent(self):
        b = NS(status="active", id="T-1", meta=dict(lane="a", run_kept="a", resume_why="red"))
        with patch.object(s, "_set_resume") as write:
            for _ in range(34):
                self.assertIs(s._park_once(None, b, "red"), b)
            write.assert_not_called()
            s._park_once(None, b, "different")
            write.assert_called_once_with(None, b.id, "different")

    def test_pressure(self):
        stat = NS(f_files=1000, f_favail=10)
        with patch("os.statvfs", return_value=stat), patch("os.cpu_count", return_value=16), \
                patch("os.getloadavg", return_value=(83, 0, 0)) as load:
            self.assertEqual(s._pressure_width(8), 1)
            stat.f_favail = 100
            self.assertEqual(s._pressure_width(8), 2)
            self.assertEqual(s._pressure_width(1), 1)
            load.return_value = (12, 0, 0)
            self.assertEqual(s._pressure_width(8), 8)

    def test_three_refusals_survive_handoff(self):
        skip = s.Skip()
        task = NS(id="T-1", status="planned", meta={})
        with patch.object(s.c, "load_briefs", return_value=[task]), patch.object(s.c, "log_event") as log:
            for i in range(3):
                s._hold_out(None, skip, task.id, s.HOLD_REFUSED, now=0)
                skip = s.Skip(skip, skip.holds)
                self.assertEqual(s._readmit_held(None, skip, now=10**8), [task.id] if i < 2 else [])
            self.assertEqual(log.call_args.args[1], "run_escalated")
            self.assertIn(task.id, skip)

    def test_live_contract_and_context(self):
        b = s.c.Brief.new("T-1", "Fix queue", "FIX", "S", status="active")
        self.assertFalse(s._contract_ok(b, "worker"))
        b.acceptance = lambda: [NS(text="green\n" * 200)] * 10
        self.assertFalse(s._contract_ok(b, ""))
        self.assertTrue(s._contract_ok(b, "worker"))
        self.assertLess(len(s._criteria_summary(b)), 540)
        b.meta["status"] = "done"
        self.assertFalse(s._contract_ok(b, "worker"))

    def test_repeated_criteria_leave_space_for_distinct_worker_checks_and_keep_total(self):
        a = NS(text="read the queue — verify with `python3 read.py`")
        rows = [a] * 80 + [NS(text="reject stale owners — verify with `python3 stale.py`"),
                           NS(text="read the queue — verify with `python3 read.py -v`")]
        text = s._criteria_summary(NS(id="T-2", acceptance=lambda: rows))
        self.assertEqual(text.count("python3 read.py`"), 1)
        self.assertIn("python3 stale.py", text)
        self.assertIn("python3 read.py -v", text)
        self.assertIn("Read all 82 criteria with sampo task ac T-2 list", text)
        self.assertLess(len(text), 540)

    def test_first_worker_prompt_preserves_shell_text_and_omits_partial_checks(self):
        import json
        commands = ['python3 -m unittest test_owner.Pending -k "a  b"', "python3 test_queue.py",
                    "python3 test_other.py --case " + "z" * 500]
        rows = [NS(text="check ownership " * 10 + "— verify with `" + cmd + "`") for cmd in commands]
        brief = NS(id="T-1", acceptance=lambda: rows)
        text = s._criteria_summary(brief)
        shown, _ = json.JSONDecoder().raw_decode(text.split("): ", 1)[1])
        self.assertIn(commands[0], shown[0])
        self.assertIn(commands[1], shown[1])
        self.assertNotIn("python3 test_other", text)
        self.assertIn("sampo task ac T-1 list", text)
        self.assertLess(len(text), 540)

    def test_command_redaction_precedes_clipping_and_limits_json_expansion(self):
        secret = "v" * 160
        command = "check --password " + secret
        rows = [NS(text="check login — verify with `" + command + "`"), NS(text='"' * 400), NS(text="a" * 400)]
        text = s._criteria_summary(NS(id="T-2", acceptance=lambda: rows))
        self.assertNotIn("v" * 20, text)
        self.assertNotIn("check --password", text)
        self.assertIn("sampo task ac T-2 list", text)
        self.assertLess(len(text), 540)

    def test_short_escaped_goals_and_long_checks_have_a_fixed_budget(self):
        rows = [NS(text='" — verify with `' + 'x' * n + '`') for n in (100, 105, 106)]
        text = s._criteria_summary(NS(id="T-3", acceptance=lambda: rows))
        self.assertLess(len(text), 540)
        self.assertIn("sampo task ac T-3 list", text)

    def strict_project(self):
        project = NS(dir=self.enterContext(tempfile.TemporaryDirectory()))
        Path(project.dir, "run.require-proof").touch()
        return project

    def test_strict_proof(self):
        from sampo import cli
        p = self.strict_project()
        b = s.c.Brief.new("T-1", "Fix queue", "FIX", "S", status="active")
        b._append_line("Verification evidence", "- (ac 1) `unit` → exit 0")
        with self.assertRaises(s.c.PolicyError):
            cli._proof_required(p, b)
        b._append_line("Verification evidence", "- (ac 1) `unit` → exit 0 · OK [ran]")
        cli._proof_required(p, b)
        b._append_line("Verification evidence", "- `unit` → ✗ exit 1 [ran]")
        with self.assertRaises(s.c.PolicyError):
            cli._proof_required(p, b)

    def test_split_contract_and_proof_require_the_childs_own_check_on_this_tree(self):
        from sampo import cli
        p = self.strict_project()
        b = s.c.Brief.new("T-2", "Reject stale owners", "FIX", "S", status="active")
        b.path = str(Path(p.dir, "tasks", "T-2-owners.md"))
        b.meta["parent"] = "T-1"
        b.add_ac("the parent's check 1 still passes", "unit queue")
        b.add_evidence("unit queue", "exit 0", ac=1, ran=True, tree="abc1234")
        self.assertFalse(s._contract_ok(b, "worker"))
        with self.assertRaisesRegex(s.c.PolicyError, "child-specific"):
            cli._proof_required(p, b, tree="abc1234")

        b.add_ac("stale owners are rejected", "unit owners")
        self.assertTrue(s._contract_ok(b, "worker"))
        b.add_evidence("unit owners", "exit 0", ac=2, ran=True, tree="def5678")
        with self.assertRaisesRegex(s.c.PolicyError, "criterion 2"):
            cli._proof_required(p, b, tree="abc1234")
        b.add_evidence("unit owners", "exit 0", ac=2, ran=True, tree="abc1234")
        cli._proof_required(p, b, tree="abc1234")

    def test_empty_or_inconclusive_success_is_not_proof(self):
        from sampo import cli
        p = self.strict_project()
        for result in ("Ran 0 tests", "no tests ran", "collected 0 items", "OK [inconclusive]"):
            b = s.c.Brief.new("T-1", "Fix queue", "FIX", "S", status="active")
            b._append_line("Verification evidence", f"- `cmd` → exit 0 · {result} [ran]")
            with self.subTest(result=result), self.assertRaises(s.c.PolicyError):
                cli._proof_required(p, b)

    def test_adaptive_routing(self):
        b = NS(type="FIX", tier="S", meta={})
        self.assertEqual(s._adaptive_route(b, "haiku", "", True)[0], "haiku")
        b.meta["resume_timeout"] = True
        self.assertEqual(s._adaptive_route(b, "haiku", "", True)[0], "sonnet")
        self.assertEqual(s._adaptive_route(b, "opus", "", False)[0], "opus")

    def test_restore_only_waiting_recoveries(self):
        queued = [(NS(id=t), "path") for t in ("retry", "blocked")]
        hand = {"waiting_resumes": s._pending_resumes(queued)}
        skip = s.Skip(["retry", "blocked"], {"retry": [0, "", 1, s.HOLD_UNFINISHED],
                                            "blocked": [0, "", 2, s.HOLD_BLOCKED]})
        resumed = {"retry", "blocked", "started"}
        s._restore_pending(hand, skip, resumed)
        self.assertEqual(resumed, {"started"})
        self.assertEqual(skip, {"blocked"})

    def test_committed_lane_never_scans_worktree(self):
        ok = NS(returncode=0, stdout="abc")
        with patch("subprocess.run", side_effect=[ok, ok]) as git:
            self.assertTrue(s._lane_has_work(NS(root="."), "lane"))
            self.assertEqual(git.call_count, 2)
        empty = NS(returncode=0, stdout="")
        for status, expected in [(empty, False), (ok, True), (NS(returncode=1), True)]:
            with patch("subprocess.run", side_effect=[ok, empty, status, empty]):  # a clean tree asks for commits once more
                self.assertEqual(s._lane_has_work(NS(root="."), "lane"), expected)
        for again in (ok, NS(returncode=1, stdout="")):  # a commit made during the look, and a second read that failed
            with patch("subprocess.run", side_effect=[ok, empty, empty, again]):
                self.assertTrue(s._lane_has_work(NS(root="."), "lane"))

    def test_busy_exit_does_not_stop_siblings(self):
        b = NS(id="T-1", meta={}, status="active")
        with patch("sampo.cli.mutate", side_effect=s.c.LockTimeout("busy")):
            result = s._remember_exit(None, b, "lane", True)
        self.assertIs(result, b)
        self.assertEqual(result.meta, dict(run_kept="lane", resume_timeout=True))

    def test_builder_briefs_avoid_artificial_load(self):
        from pathlib import Path
        plugin = Path(__file__).resolve().parents[1]
        for relative in ("agents/builder.md", "agents/fixer.md", "lib/sampo/lanes.py"):
            self.assertIn("Never generate artificial CPU or memory load", (plugin / relative).read_text())


class DeliveryProof(unittest.TestCase):
    def setUp(self):
        from sampo import cli
        self.lines = []
        self.b = NS(id="T-0003", meta={}, evidence=lambda: self.lines, _verify_gapped=lambda cmd: False)
        self.check = lambda: cli._proof_required(NS(dir="."), self.b)
        found = patch.object(s.c, "find_brief", return_value=None)
        self.find = found.start()
        self.addCleanup(found.stop)
        strict = patch("os.path.isfile", return_value=True)
        strict.start()
        self.addCleanup(strict.stop)

    def test_hollow_or_masked_success_cannot_close(self):
        for cmd in ("true", ":", "echo ok", "printf OK", "unit || true", "unit; echo fine", "/usr/bin/true",
                    "pytest --collect-only", "python3 -m unittest --help"):
            with self.subTest(cmd=cmd), self.assertRaises(s.c.PolicyError):
                self.lines[:] = [f"- `{cmd}` → exit 0 [ran]"]
                self.check()
        for cmd in ("python3 -m unittest test_queue", "python3 -c 'assert \" || true\"'", "cd plugin && python3 tests/run.py Queue"):
            self.lines[:] = [f"- `{cmd}` → exit 0 [ran]"]
            self.check()

    def test_missing_checkout_identity_cannot_adopt_old_green(self):
        from sampo import cli
        brief = s.c.Brief({"id": self.b.id}, [], "", [])
        brief.add_ac("unit behavior", verify="unit")
        brief._append_line("Verification evidence", "- `unit` → exit 0 [ran] [tree abc1234]")
        for checkout in ("", "abc5678"):
            with self.subTest(checkout=checkout), self.assertRaises(s.c.PolicyError):
                cli._proof_required(NS(dir="."), brief, tree=checkout)
        cli._proof_required(NS(dir="."), brief, tree="abc1234")
        brief.add_ac("a second check", verify="another")
        with self.assertRaisesRegex(s.c.PolicyError, "criterion 2"):
            cli._proof_required(NS(dir="."), brief, tree="abc1234")

    def test_batch_needs_a_check_for_each_member(self):
        self.b.meta["batch"] = ["T-0001", "T-0002"]
        self.b.acceptance = lambda: [NS(n=1, text="T-0001: edit — verify with `unit first`"),
                                     NS(n=2, text="T-0002: resume")]
        self.lines.append("- `unit first` → exit 0 [ran]")
        with self.assertRaisesRegex(s.c.PolicyError, "T-0002"):
            self.check()
        self.lines.append("- (ac 2) `unit other` → exit 0 [ran]")
        self.check()
        self.lines.append("- `unit other` → ✗ exit 1 [ran]")
        with self.assertRaisesRegex(s.c.PolicyError, "T-0002"):
            self.check()

    def test_partial_batch_member_evidence_cannot_close_the_other_criteria(self):
        self.b.meta["batch"] = ["T-0001"]
        self.b.acceptance = lambda: [NS(n=1, text="T-0001: edit — verify with `unit edit`"),
                                     NS(n=2, text="T-0001: return after restart")]
        self.lines.append("- `unit edit` → exit 0 [ran]")
        with self.assertRaisesRegex(s.c.PolicyError, "T-0001"):
            self.check()
        self.lines.append("- (ac 2) `unit restart` → exit 0 [ran]")
        self.check()
        self.lines.append("- `unit edit` → ✗ exit 1 [ran]")
        with self.assertRaisesRegex(s.c.PolicyError, "T-0001"):
            self.check()

    def test_an_inbox_ask_joined_into_the_host_needs_its_own_proof(self):  # T-14529
        self.b.meta["swept_in"] = ["T-0001"]
        self.b.acceptance = lambda: [NS(n=1, text="T-0001: restart — verify with `unit restart`")]
        self.find.return_value = NS(id="T-0001", status="dropped", meta={"source": "user"})
        self.lines.append("- `unit elsewhere` → exit 0 [ran]")
        with self.assertRaisesRegex(s.c.PolicyError, "T-0001"):
            self.check()
        self.lines.append("- (ac 1) `unit restart` → exit 0 [ran]")
        self.check()

    def test_swept_user_request_still_needs_proof_in_its_own_batch(self):
        log = ["- 2026-12-14T07:25:00Z swept: joined T-0003 (the model's join)"]
        self.b.meta["batch"] = ["T-0001"]
        self.b.acceptance = lambda: [NS(n=1, text="T-0001: restart — verify with `unit restart`")]
        self.find.return_value = NS(id="T-0001", status="dropped", meta={"batched_in": "T-0003", "source": "user"},
                                    section=lambda name: "\n".join(log))
        self.lines.append("- `unit elsewhere` → exit 0 [ran]")
        with self.assertRaisesRegex(s.c.PolicyError, "T-0001"):
            self.check()
        log.append("- 2026-12-15T08:00:00Z dropped: requested cancellation")
        self.check()
        log.pop()
        self.lines.append("- `unit restart` → exit 0 [ran]")
        self.check()

    def test_shared_declared_check_can_cover_two_members(self):
        self.b.meta["batch"] = ["T-0001", "T-0002"]
        self.b.acceptance = lambda: [NS(n=i, text=f"T-{i:04}: case — verify with `unit both`") for i in (1, 2)]
        self.lines.append("- (ac 1) `unit both` → exit 0 [ran]")
        self.check()
        self.b.meta["batch"].append("T-0004")
        with self.assertRaisesRegex(s.c.PolicyError, "T-0004"):
            self.check()
        self.find.return_value = NS(status="dropped", meta={"batched_in": "T-0003"})
        self.check()
