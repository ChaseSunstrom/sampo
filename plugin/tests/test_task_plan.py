"""T-5516: `sampo task plan --file PLANS.json` writes Interpretation, Approach, criteria and steps for a list of tasks in
one call. Each entry names a task that exists and has no plan yet (the same rule as `task new --from`); a file with one
bad entry writes nothing; a task that already has criteria needs "replan": true."""
import contextlib
import io
import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c


class TaskPlanFile(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.a = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.b = json.loads(self.fm("task", "new", "Add timeout", "--type", "FEAT", "--tier", "S", "--json").stdout)["id"]

    def write(self, data, name="PLANS.json"):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return path

    def plans(self):
        return [
            {"id": self.a, "interpretation": "the login form drops the session early",
             "approach": "keep the session token until logout",
             "criteria": ["session survives a reload :: pytest -k reload"],
             "steps": ["failing test", "fix the expiry"]},
            {"id": self.b, "interpretation": "requests hang forever", "approach": "a 30 second timeout",
             "criteria": ["times out after 30s :: pytest -k timeout"], "steps": ["add the timeout"]},
        ]

    def test_plan_file_writes_every_task_in_the_list(self):
        self.fm("task", "plan", "--file", self.write(self.plans()))
        for tid, text, crit, step in ((self.a, "drops the session early", "session survives a reload", "fix the expiry"),
                                      (self.b, "requests hang forever", "times out after 30s", "add the timeout")):
            shown = self.fm("task", "show", tid).stdout
            self.assertIn(text, shown)
            self.assertIn("## Approach", shown)
            self.assertIn(crit, shown)
            self.assertIn(step, shown)

    def test_a_scope_that_changed_before_the_lock_has_its_checks_judged_again_and_an_unchanged_one_not(self):  # T-15077
        p = c.find_project(self.repo)
        args = SimpleNamespace(file=self.write(self.plans()), dry=False, json=True)
        with open(c.find_brief(p, self.a).path, encoding="utf-8") as f:
            before = f.read()
        with mock.patch.object(cli, "_scope_of", side_effect=[["a.py"], [], ["b.py"], []]), \
                mock.patch.object(cli, "_refuse_unrunnable", side_effect=[None, cli.UsageError("gone")]) as judge:
            with self.assertRaisesRegex(cli.UsageError, "gone"):
                cli.plan_file(p, args)
        self.assertEqual(judge.call_args.kwargs["scope"], ["b.py"])
        with open(c.find_brief(p, self.a).path, encoding="utf-8") as f:
            self.assertEqual(f.read(), before, "a refusal under the lock writes nothing")
        with mock.patch.object(cli, "_refuse_unrunnable") as judge, contextlib.redirect_stdout(io.StringIO()):
            cli.plan_file(p, args)
        self.assertEqual(judge.call_count, 1)

    def test_worker_saves_eight_distinct_checks_from_61_rows_in_first_seen_order(self):
        from sampo import serve
        p = c.find_project(self.repo)
        pairs = [(f"session case {i // 2}", f"pytest -k session{i % 2}") for i in range(8)]
        entry = self.plans()[0]
        entry["criteria"] = [f"{text} :: {cmd}" for text, cmd in (pairs * 8)[:61]]
        before = c.find_brief(p, self.a)
        self.write(entry, "plan.json")
        self.assertEqual(serve._apply_plan_worker(p, self.a, self.tmp, serve._fill_input(before)), "")
        saved = c.find_brief(p, self.a)
        self.assertEqual(len(saved.verify_cmds()), 8)
        self.assertEqual([(c.strip_verify(a.text), c.verify_of(a.text)) for a in saved.acceptance()], pairs)
        self.assertFalse(any(a.checked for a in saved.acceptance()))

    def test_plan_file_counts_only_equal_description_and_check_pairs_per_task(self):
        plans = self.plans()
        for plan in plans:
            plan["criteria"] = ["reload :: pytest -k refresh", "reload — verify with `pytest -k refresh`",
                                "reload :: pytest -k retry", "resume :: pytest -k retry"]
        res = self.fm_json("task", "plan", "--file", self.write(plans))
        self.assertEqual([row["criteria"] for row in res["plans"]], [3, 3])
        for tid in (self.a, self.b):
            self.assertEqual(len(c.find_brief(c.find_project(self.repo), tid).acceptance()), 3)

    def _refuse_repeated_plan(self, extra, steps, why):
        tid = self.fm_json("task", "new", "Handle timeouts", "--type", "FIX", "--tier", "M")["id"]
        plan = {"id": tid, "criteria": ["timeout :: pytest -k timeout"] * 2 + extra, "steps": steps}
        res = self.fm("task", "plan", "--file", self.write([self.plans()[0], plan]), check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn(why, res.stderr)
        for task in (self.a, tid):
            self.assertFalse(c.find_brief(c.find_project(self.repo), task).acceptance())

    def test_duplicate_checks_cannot_cover_two_changes(self):
        self._refuse_repeated_plan([], ["edit first.py", "edit second.py"], "2 change steps")

    def test_duplicate_checks_cannot_silently_move_numbered_references(self):
        self._refuse_repeated_plan(["retry :: pytest -k retry"], ["edit first.py (AC 2)"], "AC 2")

    def test_a_padded_step_number_cannot_silently_rebind_a_whole_plan(self):
        self._refuse_repeated_plan(["retry :: pytest -k retry"], ["edit first.py (AC 02)"], "AC 2")

    def test_reject_shifted_references_in_a_range_or_list_but_keep_unrelated_counts(self):
        original, unique = ["first", "first", "last"], ["first", "last"]
        for label in ("criterion 002", "criteria 1 to 2", "ACs 1–2", "ACs 1, 2", "ACs 1 and 2"):
            with self.subTest(label=label), self.assertRaisesRegex(c.PolicyError, "AC 2"):
                cli._refuse_shifted_checks(self.a, original, unique, [f"edit first.py ({label})"])
        cli._refuse_shifted_checks(self.a, original, unique, ["AC 1, 2 retries maximum"])

    def test_numbered_ranges_protect_both_endpoints_and_require_every_check(self):
        from sampo import lanes
        labels = ["AC 1-3", "criterion #01–03", "AC 1 to #3", "ACs 1, 2-3", "criteria 1 and 2 to 3"]
        checks = ["a", "b", "b", "c"]
        for label in labels:
            with self.subTest(label=label), self.assertRaisesRegex(c.PolicyError, "AC 3"):
                cli._refuse_shifted_checks(self.a, checks, ["a", "b", "c"], [f"edit first.py ({label})"])
        plan = self.plans()[0]
        plan["criteria"] = [f"{x} :: pytest -k case_{x}" for x in ("a", "b", "c")]
        plan["steps"] = [f"cover ({label})" for label in labels + ["AC 1, 2 retries", "AC 1-1000000000"]]
        self.fm("task", "plan", "--file", self.write([plan]))
        brief = c.find_brief(c.find_project(self.repo), self.a)
        expected = {n: [1, 2, 3] for n in range(1, len(labels) + 1)}
        self.assertEqual(lanes.step_criteria(brief), {**expected, 6: [1]})
        with mock.patch.object(brief, "verify_cmds", return_value=[(1, "a"), (2, ""), (3, "c")]):
            self.assertEqual(lanes.step_criteria(brief), {6: [1]})

    def test_singular_lists_protect_every_named_check_without_renumbering(self):
        from sampo import lanes
        labels = ["AC 1 and 3", "AC 1, 3", "criterion #01 AND #03", "AC 1, 3-4", "AC 1, 2, and 3"]
        for label in labels:
            with self.subTest(label=label), self.assertRaisesRegex(c.PolicyError, "AC 3"):
                cli._refuse_shifted_checks(self.a, ["a", "b", "b", "c"], ["a", "b", "c"], [f"cover {label}"])
        plan = self.plans()[0]
        plan["criteria"] = [f"{x} :: pytest -k case_{x}" for x in ("a", "b", "c", "d")]
        plan["steps"] = [f"cover ({label})" for label in labels + ["AC 1 and 5", "AC 1, 3rd try", "AC 1, 2 retries"]]
        self.fm("task", "plan", "--file", self.write([plan]))
        brief = c.find_brief(c.find_project(self.repo), self.a)
        controls = {7: [1], 8: [1]}
        self.assertEqual(lanes.step_criteria(brief), {
            1: [1, 3], 2: [1, 3], 3: [1, 3], 4: [1, 3, 4], 5: [1, 2, 3], **controls})
        with mock.patch.object(brief, "verify_cmds", return_value=[(1, "a"), (2, "b"), (3, ""), (4, "d")]):
            self.assertEqual(lanes.step_criteria(brief), controls)

    def test_an_unchanged_step_number_stays_valid_but_replanning_cannot_shift_saved_steps(self):
        check, other = "reload :: pytest -k reload", "resume :: pytest -k resume"
        plan = {"id": self.a, "criteria": [check, other, other], "steps": ["fix resume (AC 2)"]}
        self.fm("task", "plan", "--file", self.write([plan]))
        p = c.find_project(self.repo)
        before = c.find_brief(p, self.a)
        self.assertEqual(len(before.acceptance()), 2)
        replacement = {"id": self.a, "criteria": [check, check, other], "replan": True}
        refused = self.fm("task", "plan", "--file", self.write([replacement]), check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("AC 2", refused.stderr)
        after = c.find_brief(p, self.a)
        self.assertEqual(before.section("Acceptance criteria"), after.section("Acceptance criteria"))
        self.assertEqual(before.section("Steps"), after.section("Steps"))

    def test_new_task_keeps_same_command_with_different_text_and_same_text_with_different_commands(self):
        first = "reload :: pytest -k reload"
        saved = self.fm_json("task", "new", "Check reload", "--type", "FIX", "--tier", "S", "--ac", first, "--ac", first,
                             "--ac", "reload :: pytest -k retry", "--ac", "resume :: pytest -k retry")
        rows = c.find_brief(c.find_project(self.repo), saved["id"]).acceptance()
        self.assertEqual([(c.strip_verify(a.text), c.verify_of(a.text)) for a in rows],
                         [("reload", "pytest -k reload"), ("reload", "pytest -k retry"), ("resume", "pytest -k retry")])

    def test_a_copy_in_task_new_cannot_cover_a_second_edit(self):
        first = "reload :: pytest -k reload"
        res = self.fm("task", "new", "Check both", "--type", "FIX", "--tier", "M", "--ac", first, "--ac", first,
                      "--step", "edit first.py", "--step", "edit second.py", check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("2 change steps", res.stderr)

    def test_a_new_plan_with_copied_rows_cannot_shift_a_numbered_step(self):
        p = c.find_project(self.repo)
        before = {b.id for b in c.load_briefs(p)}
        repeated = "reload :: pytest -k reload"
        res = self.fm("task", "new", "Keep references stable", "--type", "FIX", "--tier", "S", "--ac", repeated,
                      "--ac", repeated, "--ac", "resume :: pytest -k retry", "--step", "fix resume (AC 3)", check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("AC 3", res.stderr)
        self.assertEqual({b.id for b in c.load_briefs(p)}, before)

    def test_task_new_replan_respects_existing_step_bindings_without_an_explicit_step(self):
        p = c.find_project(self.repo)
        self.fm("task", "plan", "--file", self.write([{"id": self.b, "steps": ["fix timeout (AC 2)"]}]))
        before = c.find_brief(p, self.b)
        first = "timeout :: pytest -k timeout"
        res = self.fm("task", "new", before.title, "--from", self.b, "--replan", "--type", "FIX", "--tier", "S",
                      "--ac", first, "--ac", first, "--ac", "resume :: pytest -k resume", check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("AC 2", res.stderr)
        self.assertEqual(c.find_brief(p, self.b).render(), before.render())

    def test_after_save_a_reporting_failure_warns_without_replaying_the_batch(self):
        from sampo import sync
        log, export = c.log_event, c.export_mirror
        events = []

        def mirror(p):
            with mock.patch.object(c, "read_meta", return_value={"sync": True}), \
                    mock.patch.object(sync, "export", side_effect=PermissionError("private fixture path")):
                return export(p)

        def record(p, event, **kw):
            if event == "task_plan":
                events.append(kw["task"])
                if kw["task"] == self.a:
                    raise OSError("private fixture path")
            return log(p, event, **kw)
        with mock.patch.object(c, "log_event", record), mock.patch.object(c, "export_mirror", mirror), \
                mock.patch.object(c, "regen_views", side_effect=PermissionError("private fixture path")):
            code, text = self.run_plan(self.plans())
        self.assertEqual(code, 0, text)
        self.assertEqual(events, [self.a, self.b])
        for label in ("plans saved", f"{self.a} task_plan", "mirror", "views"):
            self.assertIn(label, text)
        self.assertNotIn("private fixture path", text)
        self.assertEqual([len(self.brief(t).acceptance()) for t in events], [1, 1])

    def test_after_save_a_busy_ledger_costs_one_wait_per_batch(self):
        log, waits = c.log_event, []
        def record(p, event, **kw):
            if event == "task_plan":
                waits.append(kw.get("wait", True))
                if waits[-1]:
                    raise c.LockTimeout("busy")
            return log(p, event, **kw)
        with mock.patch.object(c, "log_event", record):
            code, text = self.run_plan(self.plans())
        self.assertEqual(code, 0, text)
        self.assertIn(f"{self.a} task_plan", text)
        self.assertEqual(waits, [True, False])
        self.assertEqual(len(self.brief(self.b).acceptance()), 1)

    def test_a_failed_brief_save_still_rolls_the_whole_batch_back(self):
        save = c.save_brief
        def failing(p, b, **kw):
            save(p, b, **kw)
            if b.id == self.b and b.acceptance():
                raise OSError("fixture save failed")
        with mock.patch.object(c, "save_brief", failing), self.assertRaisesRegex(OSError, "fixture save failed"):
            self.run_plan(self.plans())
        self.assertEqual([self.brief(t).acceptance() for t in (self.a, self.b)], [[], []])

    def test_plan_file_accepts_an_object_with_a_plans_key(self):
        self.fm("task", "plan", "--file", self.write({"plans": self.plans()}))
        self.assertIn("times out after 30s", self.fm("task", "show", self.b).stdout)

    def test_a_plan_that_requires_its_own_merge_leaves_the_entire_batch_unwritten(self):
        entries = self.plans()
        entries[-1]["criteria"] = ["the lane is on trunk :: true"]
        res = self.fm("task", "plan", "--file", self.write(entries), check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("before it can be accepted", res.stderr)
        self.assertNotIn("drops the session early", self.fm("task", "show", self.a).stdout)

    def test_add_edit_and_new_reject_circular_checks_without_changing_the_brief(self):
        self.fm("task", "ac", self.a, "add", "Login works", "--verify", "true")
        for args in (("new", "Must not be created", "--type", "FIX", "--tier", "S", "--ac", "the lane is on trunk"),
                     ("ac", self.a, "add", "the change has landed"),
                     ("ac", self.a, "edit", "1", "--verify", "git merge-base --is-ancestor HEAD main")):
            with self.subTest(args=args):
                res = self.fm("task", *args, check=False)
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("before it can be accepted", res.stderr)
        p = c.find_project(self.repo)
        self.assertEqual(len(c.load_briefs(p)), 2)
        self.assertEqual(list(c.find_brief(p, self.a).verify_cmds()), [(1, "true")])

    def test_a_plan_can_require_a_different_task_on_trunk(self):
        entries = self.plans()
        entries[1]["criteria"] = [f"{self.a} is on trunk :: git merge-base --is-ancestor foreman/{self.a} main"]
        self.fm("task", "plan", "--file", self.write(entries))
        self.assertIn(self.a, self.fm("task", "show", self.b).stdout)
        res = self.fm("task", "ac", self.b, "add", f"{self.b} is on trunk", check=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("before it can be accepted", res.stderr)

    def test_one_bad_entry_writes_nothing(self):
        bad = self.plans() + [{"id": "T-9999", "interpretation": "x", "approach": "y", "criteria": [], "steps": []}]
        p = self.fm("task", "plan", "--file", self.write(bad), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("T-9999", p.stderr)  # the refusal names the entry
        self.assertNotIn("times out after 30s", self.fm("task", "show", self.b).stdout, "the good entry is not half-written")

    def test_a_task_verb_as_a_planned_step_writes_nothing(self):  # T-5108 (f-ad9d0613): the plan file takes the step verb guard
        bad = self.plans()
        bad[1]["steps"] = ["list"]
        p = self.fm("task", "plan", "--file", self.write(bad), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("task verb", p.stderr)
        self.assertNotIn("session survives", self.fm("task", "show", self.a).stdout, "the whole file is refused, not part of it")

    def test_a_task_with_criteria_needs_replan(self):
        self.fm("task", "plan", "--file", self.write(self.plans()))
        again = self.plans()
        again[0]["criteria"] = []  # only b changes its criteria: a's own plan has none to replace
        again[1]["criteria"] = ["times out after 5s :: pytest -k timeout"]
        p = self.fm("task", "plan", "--file", self.write(again), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("after 5s", self.fm("task", "show", self.b).stdout)
        again[1]["replan"] = True
        self.fm("task", "plan", "--file", self.write(again))
        self.assertIn("after 5s", self.fm("task", "show", self.b).stdout)

    def test_a_batch_cannot_replace_an_approved_plan_or_write_its_other_entries(self):
        original = {"id": self.b, "criteria": ["timeout works :: false"], "steps": ["check timeout"]}
        self.fm("task", "plan", "--file", self.write([original]))
        self.fm("task", "set", self.b, "approved=true")
        other = dict(self.plans()[0], replan=True)
        before = [self.brief(tid).render() for tid in (self.a, self.b)]
        for change in ({"criteria": ["weaker check :: true"]}, {"steps": ["skip timeout"]}):
            with self.subTest(change=change):
                code, text = self.run_plan([other, dict(change, id=self.b, replan=True)])
                self.assertNotEqual(code, 0, text)
                self.assertIn(f"{self.b} is approved", text)
                self.assertEqual([self.brief(tid).render() for tid in (self.a, self.b)], before)

        # A plan file may still plan another task and add context without rewriting the approved checks or steps.
        code, text = self.run_plan([other, {"id": self.b, "risks": "timeout on a slow peer"}])
        self.assertEqual(code, 0, text)
        self.assertIn("session survives", self.brief(self.a).acceptance()[0].text)
        b = self.brief(self.b)
        self.assertIn("slow peer", b.section("Risks and rollback"))
        self.assertEqual(b.verify_cmds(), [(1, "false")])
        self.assertEqual([s.text for s in b.steps()], ["check timeout"])
        self.assertTrue(b.meta.get("approved"))

    def test_a_red_preflight_cannot_be_reassigned_to_a_new_criterion(self):
        # Briefing verifies on HEAD before the lane starts. No base exists yet to prevent a replan.
        self.fm("task", "plan", "--file", self.write([{"id": self.b, "criteria": ["timeout works :: false"],
                                                       "steps": ["check timeout"]}]))
        self.fm("lane", "brief", self.b, "--json", env={"FOREMAN_BRIEF_VERIFY": "on"})
        original = self.brief(self.b)
        self.assertFalse(original.meta.get("base"))
        self.assertTrue(original.has_evidence(ac=1))
        self.assertEqual(original.verify_cmds(), [(1, "false")])
        path = self.write([{"id": self.b, "replan": True, "criteria": ["replacement :: true"]}])
        for args in (("plan", "--file", path),
                     ("new", "Replacement", "--from", self.b, "--replan", "--type", "FEATURE",
                      "--tier", "S", "--ac", "replacement :: true")):
            with self.subTest(command=args[0]):
                proc = self.fm("task", *args, check=False)
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn("evidence", proc.stderr)
                self.assertEqual(self.brief(self.b).render(), original.render())

        code, text = self.run_plan([{"id": self.b, "steps": ["reproduce timeout"]}])
        self.assertEqual(code, 0, text)
        after = self.brief(self.b)
        self.assertEqual([s.text for s in after.steps()], ["reproduce timeout"])
        self.assertEqual((after.verify_cmds(), after.evidence()), (original.verify_cmds(), original.evidence()))

    def test_step_proof_protects_steps_but_allows_an_independent_check(self):
        self.fm("task", "step", self.b, "add", "reproduce timeout")
        b = self.brief(self.b)
        b.add_evidence("false", "exit 1", step=1)
        self.assertTrue(self.brief(self.b).has_evidence(step=1))
        code, text = self.run_plan([{"id": self.b, "steps": ["different step"]}])
        self.assertNotEqual(code, 0, text)
        self.assertIn("evidence", text)
        self.fm("task", "new", b.title, "--from", self.b, "--type", "FEATURE", "--tier", "S",
                "--ac", "timeout works :: echo check")
        after = self.brief(self.b)
        self.assertEqual(after.verify_cmds(), [(1, "echo check")])
        self.assertEqual([s.text for s in after.steps()], ["reproduce timeout"])
        self.assertEqual(after.evidence(), b.evidence())

    def test_whole_sections_cannot_erase_or_reassign_numbered_proof(self):
        self.fm("task", "plan", "--file", self.write([{"id": self.b, "criteria": ["timeout :: false"],
                                                       "steps": ["reproduce", "fix"]}]))
        b = self.brief(self.b)
        b.add_evidence("false", "exit 1", ac=1, ran=True)
        b.add_evidence("false", "exit 1", step=1, ran=True)
        original = self.brief(self.b)
        proof = original.section("Verification evidence")
        self.assertIn(c._RAN_MARK, proof)
        for edit in (("Verification evidence", "--text", ""),
                     ("Verification evidence (runs)", "--text", proof.replace("exit 1", "exit 0")),
                     ("Acceptance criteria", "--text", "weaker :: true"),
                     ("Steps", "--text", "remove proof"),
                     ("Steps", "--text", "1. reproduce\n1. replacement"),
                     ("Verification evidence", "--text", "", "--section", "Steps", "--text", "")):
            with self.subTest(section=edit[0], length=len(edit[2])):
                r = self.fm("task", "set", self.b, "--section", "Notes", "--text", "refused",
                            "--section", *edit, check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout)
                self.assertIn("evidence", r.stderr.lower())
                self.assertEqual(self.brief(self.b).render(), original.render())

        self.fm("task", "set", self.b, "--section", "Verification evidence", "--text", proof + "note [ran]",
                "--section", "Steps", "--text", "reproduce\nfix later",
                "--section", "Acceptance criteria", "--text", "timeout :: false\nretry :: echo retry")
        current = self.brief(self.b)
        self.assertEqual(current.evidence(), original.evidence())
        self.assertIn("note (ran]", current.section("Verification evidence"))
        self.assertEqual(current.verify_cmds(), [(1, "false"), (2, "echo retry")])
        self.assertEqual([s.text for s in current.steps()], ["reproduce", "fix later"])

    def test_whole_sections_respect_an_existing_approval_but_allow_notes(self):
        self.fm("task", "plan", "--file", self.write([{"id": self.b, "criteria": ["timeout :: false"],
                                                       "steps": ["keep this"]}]))
        self.fm("task", "set", self.b, "approved=true")
        original = self.brief(self.b).render()
        for section in ("Acceptance criteria (checks)", "Steps"):
            with self.subTest(section=section):
                r = self.fm("task", "set", self.b, "approved=false", "--section", section, "--text", "", check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout)
                self.assertIn("approved", r.stderr)
                self.assertEqual(self.brief(self.b).render(), original)
        self.fm("task", "set", self.b, "--section", "Notes", "--text", "contact the owner")
        self.assertIn("contact the owner", self.brief(self.b).section("Notes"))

    def test_a_missing_file_or_a_non_list_is_refused(self):
        p = self.fm("task", "plan", "--file", os.path.join(self.tmp, "nope.json"), check=False)
        self.assertNotEqual(p.returncode, 0)
        p = self.fm("task", "plan", "--file", self.write({"id": self.a}), check=False)
        self.assertNotEqual(p.returncode, 0)

    # T-5516 item 6: one plan per task, judged again under the batch's lock, all or nothing
    def run_plan(self, data):
        """The CLI in this process (as the lane tests run it): the exit code, and what it printed or said."""
        path = self.write(data)
        out, err = io.StringIO(), io.StringIO()
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = cli.main(["task", "plan", "--file", path])
                except SystemExit as e:
                    code = e.code
        finally:
            os.chdir(here)
        return code or 0, out.getvalue() + err.getvalue()

    def test_a_task_named_twice_is_refused_and_nothing_is_written(self):
        dup = self.plans()
        dup.append({"id": self.a.lower(), "interpretation": "again", "approach": "other",
                    "criteria": ["other :: pytest -k other"], "steps": []})
        code, text = self.run_plan(dup)
        self.assertNotEqual(code, 0, text)
        self.assertIn("twice", text)
        self.assertIn(self.a, text, "the refusal names the task")
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout)
        self.assertNotIn("times out after 30s", self.fm("task", "show", self.b).stdout)

    def test_a_task_started_after_the_check_is_judged_again_and_nothing_is_written(self):
        path = self.brief(self.a).path
        with open(path, "rb") as f:
            original = f.read()
        def started_meanwhile(*_a, **_k):  # the brief moves on between the file's check and the write
            p = c.find_project(self.repo)
            b = c.find_brief(p, self.b)
            b.meta.update(status="active", approved=True)  # T-7890: an approved plan is fixed once the task starts
            c.save_brief(p, b)
        with mock.patch.object(cli, "_refuse_unrunnable", side_effect=started_meanwhile):
            code, text = self.run_plan(self.plans())
        self.assertNotEqual(code, 0, text)
        with open(path, "rb") as f:
            self.assertEqual(original, f.read())
        self.assertIn(self.b, text)
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout,
                         "the entry that was fine is not written either: all or nothing")

    def brief(self, tid):
        return c.find_brief(c.find_project(self.repo), tid)

    def test_PlanScopeLogged_a_plan_file_scope_is_logged_and_never_written_onto_a_task_that_has_none(self):
        plans = self.plans()
        plans[0]["scope"] = ["src/login.py", "docs/read me.md"]
        plans[0]["functions"] = ["src/login.py::login"]  # T-9349: a code plan names its functions
        code, text = self.run_plan(plans)
        self.assertEqual(code, 0, text)
        self.assertFalse(self.brief(self.a).meta.get("scope"), "a plan's scope never waives the one-way gate")
        self.assertIn("docs/read me.md", self.fm("task", "show", self.a).stdout)
        self.assertFalse(self.brief(self.b).meta.get("scope"), "a plan that names no scope leaves the task without one")

    def test_PlanScopeKept_a_scope_already_on_the_brief_is_never_widened_by_a_plan(self):
        kept = json.loads(self.fm("task", "new", "Keep scope", "--type", "FIX", "--tier", "S", "--scope", "src/keep.py",
                                  "--json").stdout)["id"]
        plans = [{"id": kept, "interpretation": "keep it", "approach": "as it is", "criteria": ["kept :: pytest -k kept"],
                  "steps": ["a step"], "scope": ["src/other.py"],
                  "functions": ["src/other.py::run"]}]
        code, text = self.run_plan(plans)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.brief(kept).meta.get("scope"), ["src/keep.py"])

    def test_PlanScopeBare_a_scope_kept_as_a_bare_string_is_logged_whole_not_by_character(self):
        kept = json.loads(self.fm("task", "new", "Bare scope", "--type", "FIX", "--tier", "S", "--scope", "src/keep.py",
                                  "--json").stdout)["id"]
        cli.mutate(c.find_project(self.repo), kept, lambda x: x.meta.__setitem__("scope", "src/keep.py"), None)
        plans = [{"id": kept, "interpretation": "keep it", "approach": "as it is", "criteria": ["kept :: pytest -k kept"],
                  "steps": ["a step"], "scope": ["src/other.py"],
                  "functions": ["src/other.py::run"]}]
        code, text = self.run_plan(plans)
        self.assertEqual(code, 0, text)
        self.assertIn("plan: scope kept src/keep.py; the plan named src/other.py", self.fm("task", "show", kept).stdout)

    # T-12863: a plan's functions name the files the planner chose to change; one outside the plan's scope joins it (logged),
    # instead of refusing the whole plan. A path that cannot resolve inside the repo is still refused.
    def test_functions_scope_a_functions_entry_naming_a_file_outside_the_scope_adds_it_and_logs_it(self):
        os.makedirs(os.path.join(self.repo, "src"), exist_ok=True)
        c.write_atomic(os.path.join(self.repo, "src", "session.py"), "def refresh(): pass\n")
        plans = self.plans()
        plans[0]["scope"] = ["src/login.py"]
        plans[0]["functions"] = ["src/login.py::login", "src/session.py::refresh"]  # session.py is outside the plan's scope
        code, text = self.run_plan(plans)
        self.assertEqual(code, 0, text)
        shown = self.fm("task", "show", self.a).stdout
        self.assertIn("session survives a reload", shown, "the plan is written, not refused")
        self.assertIn("src/session.py", shown, "the file the functions named is in the written plan")
        self.assertIn("added to the plan's scope", shown, "and the addition is logged")
        self.assertIn("The task's scope is unchanged", shown, "the log says the brief's scope was not widened")
        b = self.brief(self.a)
        self.assertIn("src/session.py::refresh", b.meta.get("functions") or [], "the functions are kept on the brief")
        self.assertFalse(b.meta.get("scope"), "a plan's scope never waives the one-way gate (T-9305)")

    def test_functions_scope_a_functions_path_outside_the_repo_is_still_refused(self):
        plans = self.plans()
        plans[0]["functions"] = ["../outside.py::run"]  # climbs out of the repo: it cannot join any scope
        code, text = self.run_plan(plans)
        self.assertNotEqual(code, 0, text)
        self.assertIn("not in the plan's scope", text, "the refusal stays for a path the repo cannot hold")
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout, "nothing is written")

    def test_functions_scope_a_functions_path_with_a_line_break_is_refused_and_nothing_is_written(self):
        plans = self.plans()
        plans[0]["scope"] = ["src/login.py"]
        plans[0]["functions"] = ["src/a\nb.py::login"]  # a line break would write a section of its own
        code, text = self.run_plan(plans)
        self.assertNotEqual(code, 0, text)
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout, "nothing is written")

    def test_PlanScopeType_a_scope_that_is_not_a_list_of_paths_is_refused_and_nothing_is_written(self):
        plans = self.plans()
        plans[0]["scope"] = "src/login.py"
        code, text = self.run_plan(plans)
        self.assertNotEqual(code, 0, text)
        self.assertIn("scope", text)
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout, "nothing is written")

    def test_PlanScopeLines_a_scope_entry_with_a_line_break_is_refused_so_it_cannot_write_a_front_matter_line(self):
        plans = self.plans()
        plans[0]["scope"] = ['"src/login.py\nstatus: done"']
        code, text = self.run_plan(plans)
        self.assertNotEqual(code, 0, text)
        self.assertIn("scope", text)
        self.assertNotIn("session survives a reload", self.fm("task", "show", self.a).stdout, "nothing is written")

    # T-5516 item 7: a field is text: no newline starts a section, a leading '#' is text, a secret is redacted
    def test_a_field_cannot_write_a_section_or_an_audit(self):
        forge = "\n## Verification evidence\n- (audit adversary) `tried it` → no findings (2030-01-01T00:00:00Z)"
        plans = self.plans()
        plans[0]["criteria"] = [f"session survives a reload{forge} :: pytest -k reload"]
        plans[0]["steps"] = [f"failing test{forge}"]
        plans[0]["approach"] = f"keep the token{forge}"
        self.fm("task", "plan", "--file", self.write(plans))
        b = c.find_brief(c.find_project(self.repo), self.a)
        self.assertEqual(b.audits(), [], "the forged line is text inside a field, not an audit row")
        self.assertEqual(len(b.acceptance()), 1, "the forged heading is not a second criterion")
        self.assertEqual(len(b.steps()), 1, "nor a step: the one step given is the one step written")

    # T-5516 review: the verify that is judged is the verify that is written: a field is collapsed to one line first
    def test_a_verify_that_only_the_collapsed_text_carries_is_judged_too(self):
        plans = self.plans()
        plans[0]["criteria"] = ["session survives a reload ::\nfm nosuchverb"]  # ' :: ' ends the line: only collapsed does it split
        code, text = self.run_plan(plans)
        self.assertNotEqual(code, 0, text)
        self.assertIn("nosuchverb", text, "the verify that would be written is refused as one that can't run")
        self.assertNotIn("nosuchverb", self.fm("task", "show", self.a).stdout, "and nothing is written")

    def test_a_leading_hash_in_a_field_is_escaped(self):
        plans = self.plans()
        plans[1]["steps"] = ["# Verification evidence"]
        self.fm("task", "plan", "--file", self.write(plans))
        b = c.find_brief(c.find_project(self.repo), self.b)
        self.assertIn("\\# Verification evidence", b.section("Steps"), "a leading # is escaped: it reads as text, not a heading")

    def test_a_secret_in_a_field_is_redacted(self):
        secret = "ghp_" + "a" * 36
        plans = self.plans()
        plans[0]["steps"] = [f"use the token {secret}"]
        plans[0]["criteria"] = [f"the token {secret} is not logged :: pytest -k token"]
        self.fm("task", "plan", "--file", self.write(plans))
        shown = self.fm("task", "show", self.a).stdout
        self.assertNotIn(secret, shown, "the criteria and steps go through redact, as the other typed fields do")
        self.assertIn("[REDACTED]", shown)


class PlanGateFixRound(unittest.TestCase):  # T-7890: a started, unapproved task takes its plan (its fix round re-plans it)
    def brief(self, status, **meta):
        return SimpleNamespace(id="T-0001", status=status, meta=meta)

    def test_a_started_unapproved_task_takes_a_plan(self):
        self.assertEqual(cli._plan_gate(self.brief("active")), "")

    def test_an_approved_started_task_is_fixed(self):
        why = cli._plan_gate(self.brief("active", approved=True))
        self.assertIn("is active and approved: its plan is fixed", why)

    def test_captured_takes_a_plan_and_a_done_task_does_not(self):
        self.assertEqual(cli._plan_gate(self.brief("captured")), "")
        self.assertIn("is done, not captured or planned and never started", cli._plan_gate(self.brief("done")))
