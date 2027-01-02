"""A strict landing needs a whole proof, with a finite cost when a batch cannot complete."""
# map-links: plugin/lib/sampo/lanes.py
import os
from unittest import mock

from test_postmerge import PmCase

from sampo import core as c
from sampo import lanes


class StrictBatch(PmCase):
    def setUp(self):
        super().setUp()
        self.env(FM_POSTMERGE_CMD="whole", FM_POSTMERGE_RERUN="again")
        for name, value in [("run.require-proof", ""), ("run.integration-branch", self.trunk)]:
            c.write_atomic(os.path.join(self.p.dir, name), value)
        self.one = self.add_merge("first")
        lanes._pm_uncached_due(self.p)  # even the attempts that were cut consume the countdown
        lanes._pm_sweep_reset(self.p)

    def add_merge(self, name):
        self.lane(name)
        return self.merge(name, self.task(name))

    def linked_probe(self, *, mixed=False, extra=False, change=None, record=None,
                     complete=True, defer_close=True, edit=None, batch=None):
        from sampo import ledger
        tid = self.rec(self.one)["task"]
        with c.lock(self.p.dir):
            b = c.find_brief(self.p, tid)
            b.meta["status"] = "done"
            c.save_brief(self.p, b)
        data = dict(deferred="next full gate", exit=0, linked=["test_one"], linked_mods=["sampo-ui"] if mixed else [])
        def defer():
            c.log_event(self.p, "close_affected", task=tid, data=data)
        if defer_close:
            defer()
        def run(wt, cmd, *a, **kw):
            if cmd == suite and edit:
                edit(wt)
            if cmd == suite and change:
                change(defer)
            return 0, "Ran 2 tests across 1 file." if cmd in checks else "OK"
        def read(wt, cmd, run_id):
            if record is False:
                return None
            return dict(dict(run_id=run_id, origin="verify", ok=True, whole=True, ran=3, classes=1,
                             n_failed=0, cached=0, joined=0, n_not_run=0, n_admission_stop=0), **(record or {}))
        suite = "python3 plugin/tests/run.py"
        checks = ["claude plugin test mods/foreman-ui"] if extra else []
        if checks:
            c.update_meta(self.p, checks=checks)
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "", "FM_POSTMERGE_SHAPE": ""}), \
                mock.patch.object(lanes, "pm_cmd", return_value=suite), \
                mock.patch.object(c, "run_command", side_effect=run), mock.patch.object(c, "run_record", side_effect=read):
            before = lanes.pm_full_passes(self.p)
            self.assertEqual(lanes._pm_green_at(self.p, self.repo, self.one, behind=checks, share=False,
                                                batch=batch), complete)
            if not complete:
                self.assertEqual(lanes.pm_full_passes(self.p), before)
        return ledger.pending_for(ledger._window(self.p), tid)

    def test_plain_strict_merges_keep_their_original_proof_only_after_all_deliveries(self):
        from sampo import cli
        head = self.add_merge("second")
        suite = "python3 plugin/tests/run.py"
        c.update_meta(self.p, checks=[suite, "true"], affected=suite + " {names}")
        lanes.pm_set(self.p, self.one, behind=["true"])
        self.assertTrue(lanes._pm_can_share(lanes.pm_records(self.p).values()))
        tid = self.rec(self.one)["task"]
        observed = {}

        def run(wt, cmd, *args, **kwargs):
            if cmd == suite:
                observed.update(run_id=kwargs["run_id"], origin="verify", ok=True, whole=True, ran=2,
                                classes=1, n_failed=0, cached=0, joined=0, n_not_run=0, n_admission_stop=0,
                                verified_modules=["test_one"])
            return 0, "Ran 2 tests in 0.1s\nOK"

        def covered():
            return cli._gates_cover(self.p, ["plugin/tests/test_one.py"], [], {"task": tid, "files": set()})

        with (mock.patch.dict(os.environ, FM_POSTMERGE_CMD="", FM_POSTMERGE_SHAPE=""),
              mock.patch.object(lanes, "pm_cmd", return_value=suite),
              mock.patch.object(c, "run_command", side_effect=run) as called,
              mock.patch.object(c, "run_record", side_effect=lambda *a: dict(observed))):
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in called.call_args_list], [suite, "true"])
            row, = lanes.pm_full_passes(self.p)
            self.assertEqual(row.get("module_proof"), lanes._pm_module_proof(observed))
            self.assertEqual(row["batch"]["members"], [self.one, head])
            self.assertIn(head[:12], covered() or "")
            mixed = {"task": tid, "files": set()}
            paths = ["plugin/tests/test_one.py", "plugin/tests/test_unverified.py"]
            self.assertIsNone(cli._gates_cover(self.p, paths, [], mixed))
            names, source = mixed["batch_selection"]
            self.assertEqual(names, {"test_one"})
            self.assertIn(head[:12], source)
            self.assertEqual(mixed["batch_tree"], row["tree"])
            self.assertIsNone(cli._full_pass(self.p))
            for change in ({"receipt_pending": {"token": "deferred"}}, {"attempt": "reclaimed"},
                           {"state": "pending"}, {"behind": []}):
                records = lanes.pm_records(self.p)
                records[self.one].update(change)
                with self.subTest(change=change), mock.patch.object(lanes, "pm_records", return_value=records):
                    self.assertIsNone(covered())
            observed["ran"] += 1
            self.assertIsNone(covered())

    def test_strict_postmerge_pass_covers_existing_linked_debt_without_a_fake_gate(self):
        self.assertFalse(self.linked_probe())
        self.assertFalse(c.ledger_events(self.p, ("check_run",)))

    def test_plugin_check_must_execute_tests_before_covering_a_deferral(self):
        cmd = "claude plugin test mods/foreman-ui"
        c.update_meta(self.p, checks=[cmd])
        for output in ("", "OK", "Ran 0 tests across 0 files.", "1 fail\nRan 2 tests across 1 file.",
                       "run.py: no test matches x; Ran 1 test across 1 file."):
            with self.subTest(output=output), mock.patch.object(c, "run_command", return_value=(0, output)):
                passed, failure = lanes._pm_behind_run(self.p, self.repo, [cmd])
                self.assertEqual(passed, [])
                self.assertEqual(failure[:2], (cmd, 124))
        with mock.patch.object(c, "run_command", return_value=(0, "282 pass\n0 fail\nRan 282 tests across 14 files.")):
            self.assertEqual(lanes._pm_behind_run(self.p, self.repo, [cmd]), ([cmd], None))


    def test_strict_postmerge_requires_both_commands_for_mixed_debt(self):
        self.assertTrue(self.linked_probe(mixed=True))
        self.assertFalse(self.linked_probe(mixed=True, extra=True))

    def test_strict_postmerge_cannot_cover_a_repeated_deferral_during_the_run(self):
        self.assertTrue(self.linked_probe(change=lambda defer: defer()))

    def test_strict_postmerge_cannot_cover_a_dirty_checkout(self):
        def dirty(_):
            with open(os.path.join(self.repo, "first"), "a") as f:
                f.write("changed during verification")
        self.assertTrue(self.linked_probe(change=dirty))

    def test_strict_postmerge_never_shares_unfinished_or_cached_work_with_closes(self):
        for field, value in (("n_not_run", 1), ("cached", 1), ("joined", 1), ("whole", False), ("ran", 0),
                             ("n_admission_stop", 1), ("n_failed", 1), ("run_id", "other")):
            with self.subTest(field=field):
                self.assertTrue(self.linked_probe(record={field: value}, complete=False))

    def test_native_strict_batch_needs_its_own_receipt_even_without_linked_debt(self):
        self.assertFalse(self.linked_probe(record=False, complete=False, defer_close=False))
        self.assertFalse(self.linked_probe(record={"origin": "ship"}, complete=False, defer_close=False))
        self.assertFalse(self.linked_probe(defer_close=False))

    def test_original_module_evidence_is_available_even_without_prior_deferrals(self):
        batch = lanes._pm_batch_proof(self.repo, [self.rec(self.one)])
        for modules, usable in (([], False), (["test_a", "test_a"], False), (["test_ok"], True)):
            with self.subTest(modules=modules):
                self.assertFalse(self.linked_probe(record={"verified_modules": modules},
                                                   defer_close=False, batch=batch))
                row = lanes.pm_full_passes(self.p)[-1]
                self.assertEqual("module_proof" in row, usable)
                self.assertNotIn("verified_modules", row)

    def test_native_strict_probe_rejects_a_checkout_changed_by_the_suite(self):
        from pathlib import Path
        for staged in (False, True):
            with self.subTest(staged=staged):
                def edit(wt):
                    Path(wt, "first").write_text("changed by the test")
                    if staged:
                        self.assertEqual(lanes._git(wt, "add", "first").returncode, 0)
                self.assertTrue(self.linked_probe(edit=edit, complete=False))


    def test_native_strict_probe_needs_the_original_tree_even_after_a_green_shape_check(self):
        from pathlib import Path
        calls = []
        def run(wt, cmd, *args, **kwargs):
            calls.append(cmd)
            Path(wt, "first").write_text("staged change from shape")
            self.assertEqual(lanes._git(wt, "add", "first").returncode, 0)
            return 0, "OK"
        with mock.patch.dict(os.environ, {"FM_POSTMERGE_CMD": "", "FM_POSTMERGE_SHAPE": "shape"}), \
                mock.patch.object(lanes, "pm_cmd", return_value="python3 plugin/tests/run.py"), \
                mock.patch.object(c, "run_command", side_effect=run):
            self.assertFalse(lanes._pm_green_at(self.p, self.repo, self.one, share=False))
            self.assertEqual(calls, ["shape"])
            self.assertFalse(lanes.pm_full_passes(self.p))

    def test_refresh_at_shape_reclaims_the_batch_and_yields_before_testing_the_new_head(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        order, revisions = [], []

        def command(wt, cmd, *args, **kw):
            order.append(cmd)
            revisions.append(c._git_head(wt))
            if len(revisions) == 1:
                self.add_merge("late")
                return 1, "FAIL: t (test_demo.C.t)\n"
            return 0, "OK"

        with mock.patch.object(c, "run_command", side_effect=command), \
                mock.patch.object(lanes, "ship_yield", side_effect=lambda *a, **kw: order.append("yield")):
            lanes.pm_run(self.p, self.repo)
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(order, ["yield", "shape", "yield", "shape", "whole"])
        self.assertEqual(revisions, [self.one, head, head])
        self.assertEqual(set(lanes.pm_strict_passes(self.p, self.repo)), {head})
        for sha in (self.one, head):
            self.assertEqual(self.rec(sha)["covered_by"], head)
        self.assertEqual(len(c.ledger_events(self.p, ["postmerge_probe_advanced"])), 1)

    def test_refresh_at_full_failure_never_transfers_a_stale_verdict(self):
        calls = []

        def command(wt, cmd, *args, **kw):
            calls.append((cmd, c._git_head(wt)))
            if len(calls) == 1:
                self.git("commit", "--allow-empty", "-qm", "fix the red")
                return 1, "FAIL: t (test_demo.C.t)\n"
            return 1, "INCOMPLETE (1 left)"

        with mock.patch.object(c, "run_command", side_effect=command):
            lanes.pm_run(self.p, self.repo)
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(calls, [("whole", self.one), ("whole", head)])
        row = self.rec(self.one)
        self.assertEqual(row["state"], "pending")
        self.assertEqual((row["probe_hold"]["head"], row["probe_hold"]["attempts"]), (head, 1))
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_refresh_only_once_under_continuous_merges_and_keep_green_at_its_real_commit(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        calls = []

        def command(wt, cmd, *args, **kw):
            calls.append((cmd, c._git_head(wt)))
            if cmd == "shape" and len(calls) < 4:
                self.git("commit", "--allow-empty", "-qm", "build moving")
            return 0, "OK"

        with mock.patch.object(c, "run_command", side_effect=command):
            lanes.pm_run(self.p, self.repo)
        tested = self.git("rev-parse", "HEAD^")
        self.assertEqual(calls, [("shape", self.one), ("shape", tested), ("whole", tested)])
        self.assertEqual(set(lanes.pm_strict_passes(self.p, self.repo)), {tested})
        self.assertEqual(self.rec(self.one)["covered_by"], tested)

    def test_refresh_cannot_take_a_record_back_after_another_owner_settled_it(self):
        self.env(FM_POSTMERGE_SHAPE="shape")

        def command(*args, **kw):
            lanes.pm_set(self.p, self.one, state="unverified", note="concurrent decision")
            self.git("commit", "--allow-empty", "-qm", "new head")
            return 0, "OK"

        with mock.patch.object(c, "run_command", side_effect=command) as run:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(self.rec(self.one)["state"], "unverified")
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_refresh_never_masks_a_ship_interruption(self):
        self.env(FM_POSTMERGE_SHAPE="shape")

        def command(*args, **kw):
            self.git("commit", "--allow-empty", "-qm", "new head")
            return 143, ""

        with mock.patch.object(c, "run_command", side_effect=command) as run:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(self.rec(self.one)["probe_interrupt"]["head"], self.one)
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_refresh_stops_if_the_checkout_switches_branches_between_claims(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        release = lanes._pm_release

        def command(*args, **kw):
            self.git("commit", "--allow-empty", "-qm", "new head")
            return 0, "OK"

        def switch(*args, **kw):
            released = release(*args, **kw)
            self.git("checkout", "-qb", "unrelated")
            return released

        with mock.patch.object(c, "run_command", side_effect=command) as run, \
                mock.patch.object(lanes, "_pm_release", side_effect=switch):
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(self.rec(self.one)["state"], "pending")
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_refresh_needs_positive_ancestry_even_for_the_configured_branch(self):
        self.git("commit", "--allow-empty", "-qm", "new head")
        for result in (False, None):
            with self.subTest(result=result), mock.patch.object(lanes, "_pm_anc", return_value=result):
                self.assertIsNone(lanes._pm_advanced_head(self.p, self.repo, self.one))

    def test_ship_success_without_a_matching_whole_receipt_stays_pending(self):
        self.assertEqual(lanes.pm_ship_settle(self.p, self.repo, self.one, 0, "OK"), [])
        self.assertEqual(self.rec(self.one)["state"], "pending")
        lanes.pm_full_pass(self.p, self.repo, self.one, "whole")
        self.assertEqual(lanes.pm_ship_settle(self.p, self.repo, self.one, 0, "OK"), [self.one])

    def check_red_prefix(self, ship):
        head = self.add_merge("second")
        failure = "FAIL: t (test_demo.C.t)\n"
        if ship:
            lanes.pm_ship_settle(self.p, self.repo, head, 1, failure)
        def run(wt, cmd, *args, **kwargs):
            if os.path.exists(os.path.join(wt, "second")):
                return 1, failure
            return 0, "OK"
        with mock.patch.object(c, "run_command", side_effect=run), \
                mock.patch.object(lanes, "pm_verify", return_value=False):
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(head)["state"], "pending")
        self.assertEqual(self.rec(self.one)["state"], "green")
        self.assertFalse(self.rec(self.one).get("narrowed"))
        self.assertTrue(lanes.pm_standing_pass(self.repo, self.one, lanes.pm_strict_passes(self.p, self.repo)))

    def test_red_head_proves_the_bisected_prefix_with_one_whole_run(self):
        self.check_red_prefix(False)

    def test_ship_red_cannot_cover_the_prefix_on_a_rerun_of_one_class(self):
        self.check_red_prefix(True)

    def test_preempted_prefix_yields_the_slot_without_another_head_run(self):
        head = self.add_merge("second")
        lanes.pm_ship_settle(self.p, self.repo, head, 1, "FAIL: t (test_demo.C.t)\n")
        with mock.patch.object(lanes, "_pm_first_red", return_value=1), \
                mock.patch.object(lanes, "_pm_green_at", side_effect=lanes._PmEnded) as attempted:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(attempted.call_count, 1)
        self.assertEqual(self.rec(self.one)["state"], "pending")
        self.assertEqual(self.rec(head)["state"], "pending")

    def test_individual_fallback_cannot_credit_an_empty_affected_run(self):
        with mock.patch.object(lanes, "_pm_partial", return_value=("", [])), \
                mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            lanes.pm_verify(self.p, self.repo, self.one)
        self.assertEqual(run.call_count, 1)
        self.assertTrue(lanes.pm_standing_pass(self.repo, self.one, lanes.pm_strict_passes(self.p, self.repo)))

    def test_individual_flake_cannot_be_settled_as_fully_verified(self):
        def run(wt, cmd, *args, **kwargs):
            return (1, "FAIL: t (test_demo.C.t)\n") if cmd == "whole" else (0, "OK")
        with mock.patch.object(c, "run_command", side_effect=run) as calls:
            lanes.pm_verify(self.p, self.repo, self.one)
            lanes.pm_verify(self.p, self.repo, self.one)
        self.assertEqual(self.rec(self.one)["state"], "pending")
        self.assertEqual(self.rec(self.one)["probe_hold"]["attempts"], 1)
        self.assertEqual(calls.call_count, 2)

    def test_individual_success_without_durable_proof_is_retried(self):
        with mock.patch.object(c, "run_command", return_value=(0, "OK")), mock.patch.object(lanes, "pm_full_pass"):
            lanes.pm_verify(self.p, self.repo, self.one)
        self.assertEqual(self.rec(self.one)["state"], "pending")
        self.assertIn("proof", self.rec(self.one)["probe_hold"]["reason"])

    def test_single_merge_cannot_finish_on_empty_selection_when_close_needs_a_full_pass(self):
        with mock.patch.object(lanes, "_pm_partial", return_value=("", [])), \
                mock.patch.object(c, "run_command", return_value=(0, "")) as called:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(called.call_count, 1)
        self.assertEqual(lanes._pm_anchor(self.p, self.repo, lanes.pm_records(self.p)), self.one)
        self.assertEqual(self.rec(self.one)["state"], "green")

    def test_one_pass_covers_a_requeued_batch_even_when_uncached_was_recently_attempted(self):
        head = self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        with mock.patch.object(c, "run_command", return_value=(0, "")) as called:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(called.call_count, 1)
        self.assertEqual(lanes._pm_anchor(self.p, self.repo, lanes.pm_records(self.p)), head)
        for sha in (self.one, head):
            self.assertEqual(self.rec(sha)["state"], "green")

    def test_an_inherited_failure_at_a_requeued_front_needs_only_its_own_parent(self):
        head = self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        failure = "FAIL: t (test_demo.C.t)\n"
        with mock.patch.object(c, "run_command", return_value=(1, failure)), \
                mock.patch.object(lanes, "_pm_excused", side_effect=lambda p, m, r, sha, reds, *a: set(reds)) as judge, \
                mock.patch.object(lanes, "_pm_trunk_red") as report, mock.patch.object(lanes, "pm_verify") as individual:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([call.args[3] for call in judge.call_args_list], [self.one])
        individual.assert_not_called()
        self.assertEqual(report.call_count, 1)
        self.assertEqual(report.call_args.args[2], self.one)
        self.assertEqual(self.rec(self.one)["probe_hold"]["attempts"], 1)
        self.assertEqual([self.rec(s)["state"] for s in (self.one, head)], ["pending", "pending"])
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_red_after_a_plain_prefix_still_requires_whole_proof_on_that_prefix(self):
        head = self.add_merge("second")
        lanes.pm_set(self.p, head, requeued=True, after_reverts=[self.base])

        def run(wt, cmd, *args, **kwargs):
            if os.path.exists(os.path.join(wt, "second")):
                return 1, "FAIL: t (test_demo.C.t)\n"
            return 0, "OK"

        with mock.patch.object(c, "run_command", side_effect=run), \
                mock.patch.object(lanes, "_pm_excused", return_value=set()) as judge, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.rec(self.one)["state"], "green")
        self.assertTrue(lanes.pm_standing_pass(self.repo, self.one, lanes.pm_strict_passes(self.p, self.repo)))
        self.assertEqual(self.rec(head)["state"], "pending")
        judge.assert_not_called()  # the same HEAD already ran, so the next merge gets its own verify
        self.assertEqual(individual.call_args.args[2], head)

    def test_a_requeued_front_with_its_own_failure_still_gets_individual_diagnosis(self):
        head = self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        with mock.patch.object(c, "run_command", return_value=(1, "FAIL: t (test_demo.C.t)\n")), \
                mock.patch.object(lanes, "_pm_excused", return_value=set()) as judge, \
                mock.patch.object(lanes, "_pm_trunk_red") as report, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([call.args[3] for call in judge.call_args_list], [self.one])
        self.assertEqual(individual.call_args.args[2], self.one)
        report.assert_not_called()
        self.assertEqual([self.rec(s)["state"] for s in (self.one, head)], ["pending", "pending"])

    def test_shape_retry_compares_named_jobs_even_when_only_the_footer_survives(self):
        original = "  failed class: test_x.C.test_first\n  failed class: test_y.C\n"
        retry = "  failed class: test_x.C.test_else\n  failed class: test_y.C\n"
        self.assertEqual(lanes._pm_repeated_shape(["test_x.C", "test_y.C"], original, 1, retry),
                         ["test_y.C"])
        other = "FAIL: test_first (test_x.C.test_first)\n"
        self.assertEqual(lanes._pm_repeated_shape(["test_x.C"], original, 1, other), ["test_x.C"])

    def test_only_repeated_shape_failures_reach_the_rebuilt_merge(self):
        self.env(FM_POSTMERGE_SHAPE="shape", FM_POSTMERGE_RERUN="again {classes}")
        self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        initial = ("FAIL: test_repeat (test_x.C.test_repeat)\n"
                   "FAIL: test_once (test_y.C.test_once)\n"
                   "ERROR: test_gone (test_z.C.test_gone)\n")
        retry = "FAIL: test_repeat (test_x.C.test_repeat)\nFAIL: test_other (test_y.C.test_other)\n"
        with mock.patch.object(c, "run_command", side_effect=[(1, initial), (1, retry)]) as run, \
                mock.patch.object(lanes, "_pm_failed_at", return_value=set()) as rebuilt, \
                mock.patch.object(lanes, "pm_verify") as individual:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([a.args[1] for a in run.call_args_list], ["shape", "again test_x.C test_y.C test_z.C"])
        rebuilt.assert_called_once_with(self.repo, self.one, "again test_x.C", gone=[self.base])
        individual.assert_not_called()
        self.assertEqual(self.rec(self.one)["state"], "pending")
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_unrelated_or_unreadable_shape_retry_cannot_bisect_or_blame_history(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        head = self.add_merge("second")
        initial = "FAIL: test_once (test_x.C.test_once)\n"
        with mock.patch.object(lanes, "_pm_first_red", return_value=0) as bisect, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual, \
                mock.patch.object(lanes, "_pm_failed_at", return_value=set()) as rebuilt:
            for attempt, retry in enumerate(((1, "FAIL: test_else (test_x.C.test_else)\n"),
                                             (1, "no test matches"), (2, initial)), 1):
                if attempt == 2:
                    lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
                with mock.patch.object(c, "run_command", side_effect=[(1, initial), retry]):
                    lanes.pm_run(self.p, self.repo)
                    lanes.pm_run(self.p, self.repo)  # cooling down or stopped
                bisect.assert_not_called()
                individual.assert_not_called()
                rebuilt.assert_not_called()
                held = self.rec(self.one)["probe_hold"]
                self.assertEqual(held["attempts"], attempt)
                self.assertIn("did not repeat", held["reason"])
                if attempt < 3:
                    lanes.pm_set(self.p, self.one, probe_hold=dict(held, retry_at=0))
        self.assertEqual(len(c.ledger_events(self.p, ["postmerge_probe_stalled"])), 1)
        for row in c.ledger_events(self.p, ["postmerge_probe_stalled", "postmerge_probe_retry"]):  # T-16030
            self.assertEqual((row["data"]["result"], row["data"]["why"]), ("no_verdict", row["data"]["reason"]))
            self.assertIsInstance(row["data"]["ran_s"], int)
        self.assertEqual([self.rec(s)["state"] for s in (self.one, head)], ["pending", "pending"])
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_requeued_shape_red_does_not_replay_the_backlog(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        head = self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        failure = "FAIL: t (test_demo.C.t)\n"
        with mock.patch.object(c, "run_command", return_value=(1, failure)) as run, \
                mock.patch.object(lanes, "_pm_failed_at", side_effect=[set(), None, {"other.C"}]) as rebuilt, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            for attempt in (1, 2, 3):
                lanes.pm_run(self.p, self.repo)
                lanes.pm_run(self.p, self.repo)
                individual.assert_not_called()
                rebuilt.assert_called_with(self.repo, self.one, "again", gone=[self.base])
                held = self.rec(self.one)["probe_hold"]
                self.assertEqual(held["attempts"], attempt)
                if attempt < 3:
                    lanes.pm_set(self.p, self.one, probe_hold=dict(held, retry_at=0))
            self.assertEqual([a.args[1] for a in run.call_args_list], ["shape", "again"] * 3)
            self.assertEqual(len(c.ledger_events(self.p, ["postmerge_probe_stalled"])), 1)
            self.assertEqual([self.rec(s)["state"] for s in (self.one, head)], ["pending", "pending"])
            self.assertFalse(lanes.pm_full_passes(self.p))
            self.git("commit", "--allow-empty", "-qm", "fixed head")
            run.return_value = (0, "")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([self.rec(s)["state"] for s in (self.one, head)], ["green", "green"])
            self.assertEqual([a.args[1] for a in run.call_args_list[-2:]], ["shape", "whole"])

    def test_inherited_shape_failure_checks_only_the_rebuilt_front_and_its_rebuilt_parent(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        lanes.pm_set(self.p, self.one, state="green")
        second = self.add_merge("second")
        lanes.pm_set(self.p, second, requeued=True, after_reverts=[self.one])
        self.add_merge("third")
        trees = []

        def command(wt, cmd, *args, **kwargs):
            trees.append((cmd, sorted(n for n in ("first", "second", "third") if os.path.exists(os.path.join(wt, n)))))
            return 1, "FAIL: t (test_demo.C.t)\n"

        with mock.patch.object(c, "run_command", side_effect=command), \
                mock.patch.object(lanes, "_pm_trunk_red") as report, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        individual.assert_not_called()
        head = ["first", "second", "third"]
        self.assertEqual(trees, [("shape", head), ("again", head), ("again", ["second"]), ("again", [])])
        self.assertEqual(report.call_args.args[2:], (second, ["test_demo.C"]))
        self.assertEqual(self.rec(second)["probe_hold"]["attempts"], 1)

    def test_requeued_shape_red_on_the_merge_still_gets_its_own_diagnosis(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        with mock.patch.object(c, "run_command", return_value=(1, "FAIL: t (test_demo.C.t)\n")) as run, \
                mock.patch.object(lanes, "_pm_failed_at", return_value={"test_demo.C"}) as rebuilt, \
                mock.patch.object(lanes, "_pm_excused", return_value=set()), \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([a.args[1] for a in run.call_args_list], ["shape", "again"])
        rebuilt.assert_called_once_with(self.repo, self.one, "again", gone=[self.base])
        self.assertEqual(individual.call_args.args[2], self.one)
        self.assertFalse(self.rec(self.one).get("probe_hold"))

    def test_an_owned_shape_failure_needs_no_probe_of_the_parent(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        with mock.patch.object(c, "run_command", return_value=(1, "FAIL: t (test_demo.C.t)\n")), \
                mock.patch.object(lanes, "_pm_own_mods", return_value=["test_demo"]), \
                mock.patch.object(lanes, "_pm_failed_at", return_value={"test_demo.C"}) as rebuilt, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        rebuilt.assert_called_once_with(self.repo, self.one, "again", gone=[self.base])
        self.assertEqual(individual.call_args.args[2], self.one)
        self.assertEqual(self.rec(self.one)["state"], "pending")
        self.assertFalse(self.rec(self.one).get("probe_hold"))

    def test_requeued_shape_red_proves_plain_prefix_then_holds_without_repeating_head(self):
        self.env(FM_POSTMERGE_SHAPE="shape")
        head = self.add_merge("second")
        lanes.pm_set(self.p, head, requeued=True, after_reverts=[self.base])

        def command(wt, cmd, *args, **kwargs):
            return (1, "FAIL: t (test_demo.C.t)\n") if os.path.exists(os.path.join(wt, "second")) else (0, "OK")

        with mock.patch.object(c, "run_command", side_effect=command) as run, \
                mock.patch.object(lanes, "_pm_failed_at", return_value=set()) as rebuilt, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        individual.assert_not_called()
        rebuilt.assert_called_once_with(self.repo, head, "again", gone=[self.base])
        self.assertEqual([a.args[1] for a in run.call_args_list], ["shape", "again", "again", "shape", "whole"])
        self.assertEqual(self.rec(self.one)["state"], "green")
        self.assertTrue(lanes.pm_standing_pass(self.repo, self.one, lanes.pm_strict_passes(self.p, self.repo)))
        self.assertEqual(self.rec(head)["state"], "pending")
        self.assertEqual(self.rec(head)["probe_hold"]["attempts"], 1)

    def test_strict_interruptions_stop_at_three_until_the_inputs_change(self):
        head = self.add_merge("second")
        with mock.patch.object(c, "run_command", return_value=(143, "")) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)  # the first interruption still gets its ordinary retry
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 2)
            for count in (2, 3):
                row = self.rec(self.one)
                self.assertEqual((row["state"], row.get("tries", 0)), ("pending", 0))
                self.assertEqual(self.rec(head)["state"], "pending")
                self.assertFalse(row.get("probe_hold"))
                self.assertFalse(lanes.pm_full_passes(self.p))
                delay = row["probe_interrupt"]
                self.assertEqual((delay["head"], delay["count"]), (head, count))
                if count == 2:
                    self.assertGreater(delay["retry_at"], 0)
                with mock.patch.dict(os.environ), mock.patch.object(lanes, "pm_spawn") as spawn:
                    os.environ.pop("FOREMAN_NO_BACKGROUND", None)
                    lanes.pm_set(self.p, self.one, at="2020-01-01T00:00:00Z")
                    self.assertFalse(lanes.pm_ensure(self.p, self.repo))
                    spawn.assert_not_called()
                lanes.pm_set(self.p, self.one, probe_interrupt=dict(delay, retry_at=0))
                if count == 2:
                    run.return_value = (130, "")
                    lanes.pm_run(self.p, self.repo)
                    lanes.pm_run(self.p, self.repo)
                    self.assertEqual(run.call_count, 3)
            self.assertEqual(len(c.ledger_events(self.p, ["postmerge_ended"])), 3)
            stalled = c.ledger_events(self.p, ["postmerge_probe_stalled"])
            self.assertEqual(len(stalled), 1)
            self.assertEqual(stalled[0]["data"]["head"], head)
            self.assertIn("interrupt", stalled[0]["data"]["reason"])
            for row in (*stalled, *c.ledger_events(self.p, ["postmerge_ended"])):  # T-16030: each row tells why, and how long it ran
                self.assertEqual(row["data"]["result"], "no_verdict")
                self.assertIn("ended from outside", row["data"]["why"])
                self.assertIsInstance(row["data"]["ran_s"], int)
            run.return_value = (0, "OK")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 3, "elapsed time alone cannot restart a stalled probe")
            self.git("commit", "--allow-empty", "-qm", "new HEAD")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 4)
            self.assertEqual([self.rec(s)["state"] for s in (self.one, head)], ["green", "green"])
            self.assertFalse(self.rec(self.one).get("probe_interrupt"))

    def test_interruptions_are_specific_to_the_probed_revision_and_command(self):
        with mock.patch.object(c, "run_command", return_value=(143, "")) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            self.git("commit", "--allow-empty", "-qm", "new HEAD")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(self.rec(self.one)["probe_interrupt"]["count"], 1)
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 4)
            with mock.patch.dict(os.environ, FM_POSTMERGE_CMD="different"):
                run.return_value = (0, "OK")
                lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 5)
            self.assertEqual(self.rec(self.one)["state"], "green")
            self.assertFalse(c.ledger_events(self.p, ["postmerge_probe_stalled"]))

    def test_a_noninterrupted_probe_breaks_the_streak_without_losing_its_own_hold(self):
        with mock.patch.object(c, "run_command", side_effect=[(143, ""), (1, "INCOMPLETE (10 left)"), (143, "")]):
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            row = self.rec(self.one)
            self.assertFalse(row.get("probe_interrupt"))
            hold = dict(row["probe_hold"], retry_at=0)
            lanes.pm_set(self.p, self.one, probe_hold=hold)
            lanes.pm_run(self.p, self.repo)
            row = self.rec(self.one)
            self.assertEqual(row["probe_hold"], hold)
            self.assertEqual(row["probe_interrupt"]["count"], 1)

    def test_a_prefix_interruption_never_counts_as_another_head_interruption(self):
        second = self.add_merge("second")
        with mock.patch.object(c, "run_command", return_value=(143, "")) as run:
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(self.rec(self.one)["probe_interrupt"]["count"], 1)
            run.return_value = (1, "FAIL: x (test_demo.C.x)\n")
            with mock.patch.object(c, "wait_for_load"), mock.patch.object(lanes, "_pm_pin_boundary", return_value=1), \
                    mock.patch.object(lanes, "_pm_prove_prefix", side_effect=lanes._PmEnded("prefix")) as prefix:
                lanes.pm_run(self.p, self.repo)
            prefix.assert_called_once_with(self.p, self.repo, self.one)
            self.assertFalse(self.rec(self.one).get("probe_interrupt"))
            self.assertEqual(self.rec(second)["state"], "pending")

    def test_a_matching_full_pass_can_resolve_an_interruption_delay(self):
        with mock.patch.object(c, "run_command", return_value=(143, "")) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            lanes.pm_full_pass(self.p, self.repo, self.one, "whole")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 2)
        self.assertEqual(self.rec(self.one)["state"], "green")
        self.assertFalse(self.rec(self.one).get("probe_interrupt"))

    def test_a_changed_preliminary_check_starts_a_new_interruption_streak(self):
        with mock.patch.object(c, "run_command", return_value=(143, "")) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            with mock.patch.dict(os.environ, FM_POSTMERGE_SHAPE="changed"):
                lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in run.call_args_list], ["whole", "whole", "changed"])
            self.assertEqual(self.rec(self.one)["probe_interrupt"]["count"], 1)

    def test_complete_extra_checks_can_resolve_an_interruption_delay(self):
        head = self.add_merge("second")
        c.update_meta(self.p, checks=["true"])
        lanes.pm_set(self.p, head, behind=["true"])
        with mock.patch.object(c, "run_command", return_value=(143, "")) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            lanes.pm_full_pass(self.p, self.repo, head, "whole")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 2)
            self.assertEqual(self.rec(head)["state"], "pending")
            lanes.pm_full_pass(self.p, self.repo, head, "whole", checks=["true"])
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 2)
        self.assertEqual([self.rec(s)["state"] for s in (self.one, head)], ["green", "green"])

    def test_a_head_pass_cannot_move_to_a_different_task_during_the_run(self):
        second = self.add_merge("second")
        replacement = self.task("replacement")

        def command(*args, **kwargs):
            lanes.pm_set(self.p, second, task=replacement)
            return 0, "OK"

        with mock.patch.object(c, "run_command", side_effect=command) as run:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(self.rec(self.one)["state"], "green")
        self.assertEqual(self.rec(second)["state"], "pending")
        self.assertEqual(self.rec(second)["task"], replacement)
        self.assertEqual([e["task"] for e in c.ledger_events(self.p, ["lane_verified"])], [self.rec(self.one)["task"]])

    def test_extra_check_timeout_never_repeats_the_suite_once_per_older_merge(self):
        second = self.add_merge("second")
        head = self.add_merge("third")
        c.update_meta(self.p, checks=["check", "changed"])
        lanes.pm_set(self.p, head, behind=["check"])

        def command(wt, cmd, *args, **kwargs):
            return (124, "timeout") if cmd in ("check", "changed") else (0, "OK")

        with mock.patch.object(c, "run_command", side_effect=command) as run, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            for attempt in range(1, 4):
                lanes.pm_run(self.p, self.repo)
                lanes.pm_run(self.p, self.repo)
                individual.assert_not_called()
                self.assertEqual([call.args[1] for call in run.call_args_list], ["whole", "check"] * attempt)
                hold = self.rec(self.one)["probe_hold"]
                self.assertEqual(hold["attempts"], attempt)
                self.assertIn("check", hold["reason"])
                if attempt < 3:
                    lanes.pm_set(self.p, self.one, probe_hold=dict(hold, retry_at=0))
            self.assertEqual(len(c.ledger_events(self.p, ["postmerge_probe_stalled"])), 1)
            # More records owing the same command must not restart the cycle.
            lanes.pm_set(self.p, second, behind=["check"])
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 6)
            for sha in (second, head):
                lanes.pm_set(self.p, sha, behind=["changed"])
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 8)
            self.assertEqual(self.rec(self.one)["probe_hold"]["attempts"], 1)
            self.assertFalse(lanes.pm_full_passes(self.p))
            self.assertFalse(c.ledger_events(self.p, ["lane_verified"]))
            self.assertEqual([self.rec(s)["state"] for s in (self.one, second, head)], ["pending"] * 3)

    def test_failed_extra_check_proves_the_older_suite_only_prefix_once(self):
        middle = self.add_merge("middle")
        last = self.add_merge("end")
        head = self.add_merge("owner")
        c.update_meta(self.p, checks=["lint"])
        lanes.pm_set(self.p, head, behind=["lint"])
        order = []

        def command(wt, cmd, *args, **kwargs):
            order.append((cmd, c._git_head(wt)))
            return (1, "failed") if cmd == "lint" else (0, "OK")

        with mock.patch.object(c, "run_command", side_effect=command), \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(order, [("whole", head), ("lint", head), ("whole", last)])
        self.assertEqual([call.args[2] for call in individual.call_args_list], [head])
        self.assertEqual([self.rec(s).get("covered_by") for s in (self.one, middle, last)], [last] * 3)
        self.assertEqual(self.rec(head)["state"], "pending")
        self.assertEqual(set(lanes.pm_strict_passes(self.p, self.repo)), {last})

    def test_failed_extra_check_needs_clean_proof_at_a_revert_safe_boundary(self):
        middle = self.add_merge("middle")
        head = self.add_merge("owner")
        c.update_meta(self.p, checks=["lint"])
        lanes.pm_set(self.p, head, behind=["lint"])
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])

        def command(wt, cmd, *args, **kwargs):
            if cmd == "lint":
                return 1, "failed"
            if c._git_head(wt) == middle:
                return 1, "INCOMPLETE (one test left)"
            return 0, "OK"

        with mock.patch.object(c, "run_command", side_effect=command) as run, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in run.call_args_list], ["whole", "lint"])
            self.assertIn("prefix", self.rec(self.one)["probe_hold"]["reason"])
            lanes.pm_set(self.p, self.one, requeued=False, after_reverts=[], probe_hold=None)
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 5)
            individual.assert_not_called()
            self.assertFalse(lanes.pm_full_passes(self.p))
            self.assertFalse(c.ledger_events(self.p, ["lane_verified"]))
            self.assertEqual([self.rec(s)["state"] for s in (self.one, middle, head)], ["pending"] * 3)

    def test_extra_failure_uses_a_new_whole_run_after_the_actual_revert(self):
        middle = self.add_merge("middle")
        self.git("revert", "--no-edit", "-m", "1", self.one)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "first")))
        lanes.pm_set(self.p, self.one, state="reverted")
        lanes.pm_set(self.p, middle, requeued=True, after_reverts=[self.one])
        last = self.add_merge("end")
        head = self.add_merge("owner")
        c.update_meta(self.p, checks=["lint"])
        lanes.pm_set(self.p, head, behind=["lint"])

        def command(wt, cmd, *args, **kwargs):
            self.assertFalse(os.path.exists(os.path.join(wt, "first")))
            return (1, "failed") if cmd == "lint" else (0, "OK")

        # An earlier receipt is no proof of this reconstruction.
        lanes.pm_full_pass(self.p, self.repo, last, "whole")
        with mock.patch.object(c, "run_command", side_effect=command) as calls, \
                mock.patch.object(lanes, "pm_verify", return_value=False) as individual:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([call.args[1] for call in calls.call_args_list], ["whole", "lint", "whole"])
        self.assertEqual([call.args[2] for call in individual.call_args_list], [head])
        self.assertEqual([self.rec(s).get("covered_by") for s in (middle, last)], [last] * 2)
        self.assertEqual(self.rec(head)["state"], "pending")

    def test_interrupted_rebuilt_batch_resumes_after_some_receipts_were_delivered(self):
        second = self.add_merge("second")
        third = self.add_merge("third")
        c.update_meta(self.p, checks=["true"])
        lanes.pm_set(self.p, self.one, behind=["true"])
        lanes.pm_set(self.p, second, requeued=True, after_reverts=[self.base])
        from sampo import cli
        mutate = cli.mutate

        def crash(p, task, fn, event, *args, **kwargs):
            if event == "lane_verified" and task == self.rec(second)["task"]:
                raise OSError("stopped before delivery")
            return mutate(p, task, fn, event, *args, **kwargs)

        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            with mock.patch.object(cli, "mutate", side_effect=crash), self.assertRaises(OSError):
                lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in run.call_args_list], ["whole", "true"])
            original = lanes.pm_full_passes(self.p)
            self.assertEqual(self.rec(self.one)["state"], "green")
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in run.call_args_list], ["whole", "true"])
        self.assertEqual(lanes.pm_full_passes(self.p), original)
        self.assertEqual([self.rec(s)["covered_by"] for s in (self.one, second, third)], [third] * 3)
        self.assertCountEqual([e["task"] for e in c.ledger_events(self.p, ["lane_verified"])],
                              [self.rec(s)["task"] for s in (self.one, second, third)])

    def test_recovery_only_finishes_the_proven_prefix_when_extra_work_appears(self):
        second = self.add_merge("second")
        head = self.add_merge("later")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        c.update_meta(self.p, checks=["lint"])
        lanes.pm_set(self.p, head, state="unverified", behind=["lint"])
        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            with mock.patch.object(lanes, "_pm_cover", side_effect=OSError("stop")), self.assertRaises(OSError):
                lanes.pm_run(self.p, self.repo)
            original, = lanes.pm_full_passes(self.p)
            self.assertEqual(original["batch"]["members"], [self.one, second])
            lanes.pm_set(self.p, head, state="pending")
            pending = self.rec(head)
            rows = lanes.pm_records(self.p)
            # A new oldest task or an interleaved debt must not be jumped over.
            for order in ([head, self.one, second], [self.one, head, second], [head]):
                self.assertFalse(lanes._pm_resume_batch(self.p, self.repo, head, rows, order))
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in run.call_args_list], ["whole"])
            self.assertEqual(self.rec(head), pending)
            self.assertEqual([self.rec(s).get("covered_by") for s in (self.one, second)], [head, head])
            self.assertEqual(lanes.pm_full_passes(self.p), [original])
            self.assertEqual(len(c.ledger_events(self.p, ["lane_verified"])), 2)
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in run.call_args_list], ["whole", "lint"])
            self.assertEqual(self.rec(head)["state"], "green")
            original, combined = lanes.pm_full_passes(self.p)
            self.assertEqual(combined["at"], original["at"])
            self.assertEqual(combined["checks"], ["whole", "lint"])
            self.assertEqual(combined["suite_batch"], original["batch"]["digest"])
            self.assertNotIn("batch", combined)

    def delayed_checks(self):
        head = self.add_merge("later")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        c.update_meta(self.p, checks=["lint", "types"])
        lanes.pm_set(self.p, head, state="unverified", behind=["lint", "types"])
        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([call.args[1] for call in run.call_args_list], ["whole"])
        self.assertEqual(self.rec(self.one)["state"], "green")
        lanes.pm_set(self.p, head, state="pending")
        return head

    def test_delayed_checks_timeout_keeps_the_full_debt_and_the_original_suite_age(self):
        head = self.delayed_checks()
        original, = lanes.pm_full_passes(self.p)
        def run(wt, cmd, *args, **kwargs):
            return (124, "timeout") if cmd == "types" else (0, "OK")
        with mock.patch.object(c, "run_command", side_effect=run) as call:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in call.call_args_list], ["lint", "types"])
        self.assertEqual(self.rec(head)["state"], "pending")
        self.assertEqual(self.rec(head)["probe_hold"]["attempts"], 1)
        self.assertEqual(lanes.pm_full_passes(self.p), [original])
        self.assertIsNone(lanes._pm_shared_pass(self.p, self.repo, head, behind=["lint", "types"]))
        lanes.pm_set(self.p, head, probe_hold=None)
        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as call:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in call.call_args_list], ["lint", "types"])
        self.assertEqual(self.rec(head)["state"], "green")
        self.assertEqual(lanes.pm_full_passes(self.p)[-1]["at"], original["at"])

    def test_delayed_checks_revalidate_the_source_after_the_last_command(self):
        head = self.delayed_checks()
        original, = lanes.pm_full_passes(self.p)
        def run(wt, cmd, *args, **kwargs):
            if cmd == "types":
                lanes.pm_set(self.p, self.one, receipt_pending=True)
            return 0, "OK"
        with mock.patch.object(c, "run_command", side_effect=run) as call:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in call.call_args_list], ["lint", "types"])
        self.assertEqual(lanes.pm_full_passes(self.p), [original])
        self.assertEqual(self.rec(head)["state"], "pending")

    def test_delayed_checks_cannot_build_on_an_incomplete_or_moved_source(self):
        head = self.delayed_checks()
        row, = lanes.pm_full_passes(self.p)
        self.assertEqual(lanes._pm_delivered_suite(self.p, self.repo, head), row)
        original = self.rec(self.one)
        for change in (dict(task="T-9999"), dict(attempt="changed"), dict(partial=True),
                       dict(narrowed=True), dict(receipt_pending=True), dict(state="pending"),
                       dict(behind=["lint"]), dict(covered_by=self.base)):
            with self.subTest(change=change), mock.patch.object(lanes, "pm_records",
                    return_value={self.one: dict(original, **change)}):
                self.assertIsNone(lanes._pm_delivered_suite(self.p, self.repo, head))
        for change in (dict(at="2000-01-01T00:00:00Z"), dict(env="other"), dict(checks=["whole", "lint"]),
                       dict(batch={}), dict(cached=True), dict(complete=False), dict(reused_from=self.base)):
            with self.subTest(change=change), mock.patch.object(lanes, "pm_full_passes", return_value=[dict(row, **change)]):
                self.assertIsNone(lanes._pm_delivered_suite(self.p, self.repo, head))
        self.git("commit", "--allow-empty", "-qm", "same tree")
        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as call:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in call.call_args_list], ["whole", "lint", "types"])

    def test_delayed_checks_for_a_rebuilt_tail_require_their_own_whole_run(self):
        head = self.delayed_checks()
        lanes.pm_set(self.p, head, requeued=True, after_reverts=[self.base])
        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as call:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in call.call_args_list], ["whole", "lint", "types"])
        self.assertEqual(self.rec(head)["state"], "green")

    def aged_merge_group(self):
        middle = self.add_merge("middle")
        self.git("revert", "--no-edit", "-m", "1", self.one)
        lanes.pm_set(self.p, self.one, state="reverted")
        old = "2000-01-01T00:00:00Z"
        lanes.pm_set(self.p, middle, requeued=True, after_reverts=[self.one], at=old)
        last = self.add_merge("end")
        lanes.pm_set(self.p, last, at=old)
        owner = self.add_merge("owner")
        head = self.add_merge("second-owner")
        c.update_meta(self.p, checks=["lint", "types"])
        lanes.pm_set(self.p, owner, behind=["lint"])
        lanes.pm_set(self.p, head, behind=["lint", "types"])
        return middle, last, owner, head

    def test_aged_merge_group_settles_before_a_later_extra_timeout_and_never_repeats_the_suite(self):
        middle, last, owner, head = self.aged_merge_group()
        def command(wt, cmd, *args, **kwargs):
            self.assertEqual(c._git_head(wt), head)
            self.assertFalse(os.path.exists(os.path.join(wt, "first")))
            return (124, "timeout") if cmd == "types" else (0, "OK")
        with mock.patch.object(c, "run_command", side_effect=command) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in run.call_args_list], ["whole", "lint", "types"])
        self.assertEqual([self.rec(s)["state"] for s in (middle, last, owner, head)],
                         ["green", "green", "pending", "pending"])
        self.assertEqual(self.rec(owner)["probe_hold"]["attempts"], 1)
        self.assertEqual([self.rec(s)["covered_by"] for s in (middle, last)], [head, head])
        original, = lanes.pm_full_passes(self.p)
        self.assertEqual(original["batch"]["members"], [middle, last])
        self.assertEqual(original["checks"], ["whole"])
        self.assertEqual(len(c.ledger_events(self.p, ["lane_verified"])), 2)
        lanes.pm_set(self.p, owner, probe_hold=None)
        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in run.call_args_list], ["lint", "types"])
        self.assertTrue(all(self.rec(s)["state"] == "green" for s in (middle, last, owner, head)))
        self.assertEqual(len(c.ledger_events(self.p, ["lane_verified"])), 4)

    def test_aged_merge_group_keeps_a_single_probe_when_obligations_are_interleaved(self):
        middle, last, owner, head = self.aged_merge_group()
        lanes.pm_set(self.p, head, behind=[])
        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in run.call_args_list], ["whole", "lint"])
        original, = lanes.pm_full_passes(self.p)
        self.assertEqual(original["batch"]["members"], [middle, last, owner, head])

    def test_aged_merge_group_incomplete_whole_run_proves_neither_group(self):
        rows = self.aged_merge_group()
        with mock.patch.object(c, "run_command", return_value=(124, "timeout")) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
        self.assertEqual([c.args[1] for c in run.call_args_list], ["whole"])
        self.assertTrue(all(self.rec(s)["state"] == "pending" for s in rows))
        self.assertFalse(lanes.pm_full_passes(self.p))
        self.assertFalse(c.ledger_events(self.p, ["lane_verified"]))

    def test_rebuilt_batch_cannot_resume_after_inputs_change(self):
        second = self.add_merge("second")
        c.update_meta(self.p, checks=["true", "false"])
        lanes.pm_set(self.p, self.one, behind=["true"])
        lanes.pm_set(self.p, second, requeued=True, after_reverts=[self.base])
        replacement = self.task("replacement")
        changes = [(second, dict(task=replacement)), (second, dict(after_reverts=[self.one])),
                   (second, dict(attempt="new")), (self.one, dict(behind=["false"]))]
        for i, (target, fields) in enumerate(changes):
            lanes.pm_set(self.p, second, attempt=str(i))
            with self.subTest(fields=fields), mock.patch.object(c, "run_command", return_value=(0, "OK")) as run:
                with mock.patch.object(lanes, "_pm_cover", side_effect=OSError("stop")), self.assertRaises(OSError):
                    lanes.pm_run(self.p, self.repo)
                lanes.pm_set(self.p, target, **fields)
                with mock.patch.object(lanes, "_pm_cover", side_effect=OSError("stop")), self.assertRaises(OSError):
                    lanes.pm_run(self.p, self.repo)
                self.assertEqual(sum(call.args[1] == "whole" for call in run.call_args_list), 2)
                self.assertFalse(c.ledger_events(self.p, ["lane_verified"]))

    def test_rebuilt_resume_requires_the_original_complete_receipt_and_setup(self):
        head = self.add_merge("second")
        lanes.pm_set(self.p, self.one, requeued=True, after_reverts=[self.base])
        c.update_meta(self.p, checks=["true"])
        lanes.pm_set(self.p, head, behind=["true"])
        with mock.patch.object(c, "run_command", return_value=(0, "OK")), \
                mock.patch.object(lanes, "_pm_cover", side_effect=OSError("stop")), self.assertRaises(OSError):
            lanes.pm_run(self.p, self.repo)
        rows = lanes.pm_records(self.p)
        original, = lanes.pm_full_passes(self.p)
        proof = original["batch"]

        def resume():
            return lanes._pm_resume_batch(self.p, self.repo, head, rows, list(rows))

        with mock.patch.object(lanes, "_pm_cover") as publish:
            for edit in (dict(complete=False), dict(cached=True), dict(tree=self.one), dict(env="other"),
                         dict(checks=["whole"]), dict(reused_from=head), dict(sha=self.one), dict(batch={}),
                         dict(batch=dict(proof, members=[self.one, self.one])), dict(batch=dict(proof, digest="bad"))):
                with self.subTest(fields=edit), mock.patch.object(lanes, "pm_full_passes", return_value=[dict(original, **edit)]):
                    self.assertFalse(resume())
            with mock.patch.dict(os.environ, FM_POSTMERGE_SHAPE="changed"):
                self.assertFalse(resume())
            c.update_meta(self.p, checks=[])
            self.assertFalse(resume())
            publish.assert_not_called()
            c.update_meta(self.p, checks=["true"])
            self.assertTrue(resume())
            publish.assert_called_once()

    def test_a_new_rebuild_after_the_first_verdict_does_not_inherit_the_pass(self):
        second = self.add_merge("second")
        third = self.add_merge("third")
        publish = lanes._pm_publish

        def changed(p, row, *args, **kwargs):
            result = publish(p, row, *args, **kwargs)
            if row["sha"] == self.one:
                lanes.pm_set(p, second, requeued=True, after_reverts=[self.base])
            return result

        with mock.patch.object(c, "run_command", return_value=(0, "OK")) as run, \
                mock.patch.object(lanes, "_pm_publish", side_effect=changed):
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 1)
            self.assertEqual([self.rec(s)["state"] for s in (self.one, second, third)], ["green", "pending", "green"])
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 2)
        self.assertEqual(self.rec(second)["state"], "green")
        self.assertEqual(len(c.ledger_events(self.p, ["lane_verified"])), 3)

    def test_a_stalled_probe_needs_a_usable_pass_for_every_member(self):
        head = self.add_merge("second")
        held = dict(key=lanes._pm_probe_key(self.p, self.repo, head), attempts=3, retry_at=None)
        lanes.pm_set(self.p, self.one, probe_hold=held)
        lanes.pm_full_pass(self.p, self.repo, head, "whole")

        def waiting():
            return lanes._pm_probe_wait(self.p, self.repo, self.rec(self.one), head, batch=lanes.pm_records(self.p))

        for key in ("requeued", "after_reverts", "ship_red"):
            with self.subTest(key=key):
                lanes.pm_set(self.p, head, **{key: True})
                self.assertTrue(waiting())
            lanes.pm_set(self.p, head, **{key: False})
        for checks in ("true", [None], [" "], ["true"]):
            with self.subTest(checks=checks):
                lanes.pm_set(self.p, head, behind=checks)
                self.assertTrue(waiting())
        lanes.pm_full_pass(self.p, self.repo, head, "whole", checks=["true"])
        self.assertFalse(waiting())

    def test_an_unusable_receipt_does_not_restart_an_interrupted_batch(self):
        head = self.add_merge("second")
        lanes.pm_set(self.p, head, requeued=True, after_reverts=[self.base])
        with mock.patch.object(c, "run_command", return_value=(143, "")) as run:
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
            lanes.pm_full_pass(self.p, self.repo, head, "whole")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(run.call_count, 2)
        self.assertEqual(self.rec(head)["state"], "pending")

    def test_cut_batch_never_fans_out_and_its_three_try_budget_survives_respawn(self):
        head = self.add_merge("second")
        with mock.patch.object(c, "run_command", return_value=(1, "INCOMPLETE (10 left)")) as called:
            for n in range(1, 4):
                lanes.pm_run(self.p, self.repo)
                lanes.pm_run(self.p, self.repo)
                self.assertEqual(called.call_count, n)
                row = self.rec(self.one)
                self.assertEqual((row["state"], self.rec(head)["state"]), ("pending", "pending"))
                held = row["probe_hold"]
                self.assertEqual(held["attempts"], n)
                if n < 3:
                    self.assertGreater(held["retry_at"], 0)
                    lanes.pm_set(self.p, self.one, probe_hold=dict(held, retry_at=0))
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(called.call_count, 3)
            self.assertEqual(len(c.ledger_events(self.p, ["postmerge_probe_stalled"])), 1)
            self.assertFalse(lanes.pm_full_passes(self.p))
            self.git("commit", "--allow-empty", "-qm", "a new head")
            called.return_value = (0, "")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(called.call_count, 4)
            self.assertEqual(self.rec(head)["state"], "green")
            self.assertFalse(self.rec(self.one).get("probe_hold"))

    def test_green_alone_never_consumes_a_strict_batch_without_whole_proof(self):
        head = self.add_merge("second")
        def command(wt, cmd, *args, **kw):
            return (1, "FAIL: x (test_demo.C.x)\n") if cmd == "whole" else (0, "")
        with mock.patch.object(c, "run_command", side_effect=command) as called:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(called.call_count, 2)
        self.assertEqual(self.rec(head)["state"], "pending")
        self.assertTrue(self.rec(self.one)["probe_hold"])
        self.assertFalse(lanes.pm_full_passes(self.p))

    def test_known_red_is_escalated_after_three_instead_of_polled_for_hours(self):
        with mock.patch.object(lanes, "_pm_known_red", return_value=["m.K"]), \
                mock.patch.object(c, "run_command", return_value=(1, "FAIL: t (m.K.t)\n")) as called:
            for n in range(3):
                lanes.pm_run(self.p, self.repo)
                row = self.rec(self.one)
                self.assertEqual(row["state"], "pending")
                if n < 2:
                    lanes.pm_set(self.p, self.one, probe_hold=dict(row["probe_hold"], retry_at=0))
            with mock.patch.dict(os.environ), mock.patch.object(lanes, "pm_spawn") as spawn:
                os.environ.pop("FOREMAN_NO_BACKGROUND", None)
                lanes.pm_set(self.p, self.one, at="2020-01-01T00:00:00Z")
                self.assertFalse(lanes.pm_ensure(self.p, self.repo))
                spawn.assert_not_called()
            lanes.pm_run(self.p, self.repo)
            self.assertEqual([a.args[1] for a in called.call_args_list], ["again"] * 3)
            self.assertEqual(len(c.ledger_events(self.p, ["postmerge_probe_stalled"])), 1)
            lanes.pm_full_pass(self.p, self.repo, self.one, "whole")
            lanes.pm_run(self.p, self.repo)
            self.assertEqual(self.rec(self.one)["state"], "green")
            self.assertEqual(called.call_count, 3)

    def test_high_load_does_not_turn_each_rerun_into_a_ten_hour_queue_lock(self):
        with mock.patch.object(c, "load_scaled", side_effect=lambda s: 40 * s), \
                mock.patch.object(c, "wait_for_load"), mock.patch.object(c, "run_command", return_value=(0, "")) as ran:
            self.assertTrue(lanes._pm_cmd_green_at(self.repo, self.one, "check"))
            self.assertEqual(lanes._pm_failed_at(self.repo, self.one, "check"), set())
            self.assertTrue(lanes._pm_green_at(self.p, self.repo, self.one))
            self.assertEqual([call.args[2] for call in ran.call_args_list], [2700, 2700, 10800])
