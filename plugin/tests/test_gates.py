"""T-6747 batch: the gate ledger's fixes, one module for the batch (run as test_gates -k <criterion>).
T-6215: a finding still 'reported' when its task closes is settled (one 'settled' verdict, logged at done), so no reported
finding stays unjudged forever; a settled finding is no run, no catch and no refusal. T-6448: a passing gate is a run.
T-6450: an unjudged reported finding blocks its audit row's skip flag. T-6491: a covered close is no run."""
import json

from helpers import ForemanTestCase

from sampo import core as c
from sampo import gatemap
from sampo import outcomes


class SettleReportedFindings(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("task", "new", "Add session cache", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                "--step", "s")
        self.tid = c.load_briefs(self.p)[-1].id

    def finding_rows(self):
        return [e["data"] for e in c.ledger_events(self.p, ["finding"]) if e.get("task") == self.tid]

    def test_triage_settles_a_reported_finding_once_when_its_task_settles(self):  # T-6215
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "adversary", "verdict": "reported", "text": "maybe"})
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 1)
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 0, "a second settle adds nothing")
        rows = self.finding_rows()
        self.assertEqual([d["verdict"] for d in rows], ["reported", "settled"])
        self.assertEqual((rows[1]["lens"], rows[1]["text"]), ("adversary", "maybe"))

    def test_two_closes_cannot_settle_the_same_open_finding_twice(self):
        # T-13884: force both snapshots before either append on an unguarded implementation.
        # With the lock, release the first reader when the second tries to acquire it.
        import concurrent.futures
        import threading
        from unittest import mock

        c.log_event(self.p, "finding", task=self.tid, data={"lens": "edge", "verdict": "reported", "text": "race"})
        first, competing = threading.Event(), threading.Event()
        lock, read = c.lock, c.ledger_events
        participant = threading.local()

        def claim(*a, **kw):
            if participant.second:
                competing.set()
            return lock(*a, **kw)

        def snapshot(p, kinds):
            # A slow finding history must not block unrelated project mutations.
            with lock(p.dir, timeout=0):
                pass
            events = read(p, kinds)
            if participant.second:
                competing.set()
            else:
                first.set()
                self.assertTrue(competing.wait(10))
            return events

        def run(second):
            participant.second = second
            return outcomes.settle_findings(self.p, self.tid)

        with (mock.patch.object(c, "lock", claim), mock.patch.object(c, "ledger_events", snapshot),
              concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool):
            one = pool.submit(run, False)
            self.assertTrue(first.wait(10))
            two = pool.submit(run, True)
            results = [one.result(), two.result()]
        self.assertEqual(sorted(results), [0, 1])
        self.assertEqual([r["verdict"] for r in self.finding_rows()], ["reported", "settled"])

    def test_partial_settlement_can_resume_after_an_interrupted_append(self):
        from unittest import mock

        for text in ("first", "second"):
            c.log_event(self.p, "finding", task=self.tid, data={"lens": "edge", "verdict": "reported", "text": text})
        append = c.log_event

        def fail_second(*a, **kw):
            if kw["data"]["text"] == "second":
                raise OSError("interrupted")
            return append(*a, **kw)

        with mock.patch.object(c, "log_event", fail_second), self.assertRaises(OSError):
            outcomes.settle_findings(self.p, self.tid)
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 1)
        self.assertEqual([d["text"] for d in self.finding_rows() if d["verdict"] == "settled"], ["first", "second"])

    def test_settle_a_fresh_report_after_an_earlier_round_settled_the_same_text(self):
        report = {"lens": "edge", "verdict": "reported", "text": "retry leaks a handle"}
        for _ in range(2):
            c.log_event(self.p, "finding", task=self.tid, data=report)
            c.log_event(self.p, "finding", task=self.tid, data=report)
            self.assertEqual(outcomes.settle_findings(self.p, self.tid), 1)
            self.assertEqual(outcomes.settle_findings(self.p, self.tid), 0)
        self.assertEqual([d["verdict"] for d in self.finding_rows()], ["reported", "reported", "settled"] * 2)

    def test_a_taskless_tripwire_report_is_settled_once_by_the_next_close(self):  # T-6215
        c.log_event(self.p, "finding", data={"kind": "tripwire", "flag": "stray", "verdict": "reported"})
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 1)
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 0, "a second close adds nothing")
        self.assertEqual([d["verdict"] for d in self.finding_rows()], ["settled"])

    def test_two_tasks_closing_take_one_settle_lock_so_a_taskless_finding_settles_once(self):  # T-6215 review
        import contextlib
        from unittest import mock
        taken, real = [], c.lock

        @contextlib.contextmanager
        def record(path, *a, **kw):
            taken.append(path)
            with real(path, *a, **kw):
                yield
        with mock.patch.object(c, "lock", record):
            outcomes.settle_findings(self.p, "T-0001")
            outcomes.settle_findings(self.p, "T-0002")
        self.assertEqual(len(set(taken)), 1, taken)

    def test_a_dropped_task_settles_its_reported_finding(self):  # T-6215
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "edge", "verdict": "reported", "text": "dropme"})
        self.fm("task", "drop", self.tid, "--reason", "not needed")
        self.assertEqual([d["verdict"] for d in self.finding_rows()], ["reported", "settled"])

    def test_every_tripwire_report_on_a_task_is_settled_not_only_the_first(self):  # T-6215: tripwire has no lens or text
        for flag in ("reads the plan late", "no test file"):
            c.log_event(self.p, "finding", task=self.tid, data={"kind": "tripwire", "flag": flag, "verdict": "reported"})
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 2)
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 0, "a second settle adds nothing")
        self.assertEqual(sorted(d["flag"] for d in self.finding_rows() if d["verdict"] == "settled"),
                         ["no test file", "reads the plan late"])

    def test_a_tripwire_settlement_targets_its_reference_even_beside_a_fresh_report(self):
        earlier, later = "2026-01-01T00:00:00Z", "2026-01-01T00:00:01Z"
        report = {"kind": "tripwire", "flag": "missing test file", "verdict": "reported"}
        for stamp in (earlier, later):
            c.log_event(self.p, "finding", task=self.tid, data=report, ts=stamp)
        c.log_event(self.p, "finding", task=self.tid, data=dict(report, verdict="settled", ref=earlier), ts=later)
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 1)
        self.assertEqual(self.finding_rows()[-1]["ref"], later)
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 0)

    def test_a_judged_finding_is_left_alone(self):  # T-6215: confirmed or rejected is a verdict already
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "edge", "verdict": "reported", "text": "y"})
        self.fm("task", "finding", self.tid, "edge", "rejected", "y")
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "intent", "verdict": "reported", "text": "z"})
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 1, "only the unjudged 'z' is settled")
        self.assertEqual([d["verdict"] for d in self.finding_rows()], ["reported", "rejected", "reported", "settled"])

    def test_a_settled_finding_is_no_run_no_catch_and_no_refusal(self):  # T-6215: settled judges nothing
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "adversary", "verdict": "reported", "text": "maybe"})
        outcomes.settle_findings(self.p, self.tid)
        rows = {(r["gate"], r["ptier"]): r for r in outcomes.gate_report(self.p)["rows"]}
        pt = c.ptier_now(c.find_brief(self.p, self.tid))[0]
        self.assertNotIn(("audit", pt), rows, "a settled finding must not open an audit row")
        settled = next(e for e in c.ledger_events(self.p, ["finding"]) if (e.get("data") or {}).get("verdict") == "settled")
        self.assertEqual(gatemap._refusals(settled), [], "settled is not a refusal; only reported is")

    def test_task_finish_settles_the_reported_findings(self):  # T-6215: the wiring, through the sanctioned close
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "adversary", "verdict": "reported", "text": "maybe"})
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true")
        r = self.fm("task", "finish", self.tid, "--audit", "self", "--lens", "intent: ok", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([d["verdict"] for d in self.finding_rows()], ["reported", "settled"])


class GatePassedIsARun(ForemanTestCase):  # T-6448: a gate that passed is a run too, so a gate that never refuses is counted
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("task", "new", "Add session cache", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                "--step", "s")
        self.tid = c.load_briefs(self.p)[-1].id

    def rows(self):
        return {(r["gate"], r["ptier"]): r for r in outcomes.gate_report(self.p)["rows"]}

    def pt(self):
        return c.ptier_now(c.find_brief(self.p, self.tid))[0]

    def test_passing_runs_are_runs_with_a_known_zero_catch(self):  # T-6448
        c.log_gate_passed(self.p, ["plan"], task=self.tid, where="focus")
        c.log_gate_passed(self.p, ["plan"], task=self.tid, where="focus")
        r = self.rows()[("plan", self.pt())]
        self.assertEqual((r["runs"], r["catches"]), (2, 0))

    def test_five_passes_and_no_catch_make_a_skip_candidate_and_nothing_is_skipped(self):  # T-6448
        for _ in range(5):
            c.log_gate_passed(self.p, ["close:lesson"], task=self.tid, where="finish")
        r = self.rows()[("close:lesson", self.pt())]
        self.assertTrue(r["skip"])
        self.assertEqual((r["runs"], r["catches"]), (5, 0))

    def test_a_focus_that_passes_the_plan_gate_logs_one_pass(self):  # T-6448: the locked pass, once per focus
        self.fm("focus", self.tid)
        passes = [e["data"] for e in c.ledger_events(self.p, ["gate_passed"]) if e.get("task") == self.tid]
        self.assertEqual([(d["gates"], d["where"]) for d in passes], [(["plan"], "focus")])

    def test_unreadable_checks_do_not_count_as_passes_or_allow_a_close(self):
        """T-7610: a reader's logged error cannot stand in for an empty set of problems."""
        import contextlib
        import io
        import os
        from unittest import mock
        from sampo import cli
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true")
        env = {"FOREMAN_HOME": self.home, "FOREMAN_INHIBITED": "1", "FOREMAN_SENTINEL": "off"}
        readers = ("toolproof.gaps", "miss.gaps", "incident.gaps", "grants.secret_gaps",
                   "triggers.follow_gaps", "concerns.surface_gaps")
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        for reader in readers:
            for verb, flags in (("finish", ["--audit", "self", "--lens", "intent: ok"]), ("done", [])):
                output = io.StringIO()
                with self.subTest(reader=reader, verb=verb), mock.patch.dict(os.environ, env), \
                        mock.patch("sampo." + reader, side_effect=OSError("private detail")), \
                        contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    code = cli.main(["task", verb, self.tid] + flags)
                    self.assertNotEqual(code, 0, output.getvalue())
                    self.assertIn(reader.split(".")[0] + " check incomplete", output.getvalue())
                    self.assertNotIn("private detail", output.getvalue())
                    self.assertNotIn(c.find_brief(self.p, self.tid).status, c.CLOSED)
                    passed = {g for e in c.ledger_events(self.p, ["gate_passed"])
                              if e.get("task") == self.tid and e["data"]["where"] == "finish" for g in e["data"]["gates"]}
                    self.assertNotIn("close:other", passed)  # T-11652: the others passed; the unread one is no pass

    def test_the_train_holds_an_unreadable_close_check_before_landing(self):
        from unittest import mock
        from sampo import train
        b = c.find_brief(self.p, self.tid)
        for reader in ("miss.gaps", "triggers.follow_gaps", "grants.secret_gaps", "toolproof.gaps", "incident.gaps",
                       "concerns.surface_gaps"):  # T-12226: every reader the finish asks
            with self.subTest(reader=reader), mock.patch("sampo." + reader, side_effect=OSError("private detail")):
                reasons = train._close_refusals(self.p, b, self.repo)
                self.assertIn(reader.split(".")[0] + " check incomplete", " ".join(reasons))

    def test_the_land_asks_what_the_close_asks_but_leaves_it_the_page_nobody_looked_at(self):  # T-12226
        from unittest import mock
        from sampo import handclose, train
        b = c.find_brief(self.p, self.tid)
        page = f"{self.tid} {handclose.SURFACE} (a.html) and has no run on the real surface"
        with mock.patch("sampo.toolproof.gaps", return_value=["tool x: never run"]) as tool, \
                mock.patch("sampo.incident.gaps", return_value=["the signal must be green twice"]) as incident, \
                mock.patch("sampo.concerns.surface_gaps", return_value=[page, "step 2 (K-1) has no run"]):
            reasons = train._close_refusals(self.p, b, self.repo)
        for line in ("tool x: never run", "the signal must be green twice", "step 2 (K-1) has no run"):
            self.assertIn(line, reasons)
        self.assertNotIn(page, reasons, "the hand close shoots the page on the trunk")
        self.assertIs(tool.call_args.args[2], False, "read only: no proof is logged")
        self.assertIs(incident.call_args.args[2], True, "the close runs criterion 1 again")

    def test_a_refused_close_logs_the_gates_that_found_no_gap_as_passed(self):  # T-11652: the refusal's gate is no pass
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true")
        r = self.fm("task", "finish", self.tid, check=False)  # no --audit: the audit gate refuses, the rest pass
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        refused = [e["data"]["gate"] for e in c.ledger_events(self.p, ["gate_refused"]) if e.get("task") == self.tid]
        self.assertIn("close:audit", refused, "the missing audit is the refusal")
        passes = [e["data"] for e in c.ledger_events(self.p, ["gate_passed"])
                  if e.get("task") == self.tid and e["data"]["where"] == "finish"]
        self.assertEqual(len(passes), 1)
        self.assertIn("close:lesson", passes[0]["gates"], "a gate with no gap passed on the refused close too")
        self.assertNotIn("close:audit", passes[0]["gates"])

    def test_a_close_that_passes_its_gap_checks_logs_each_close_gate_it_checked(self):  # T-6448
        self.fm("task", "evidence", self.tid, "--step", "1", "--run", "true")
        self.fm("task", "finish", self.tid, "--audit", "self", "--lens", "intent: ok")
        passes = [e["data"] for e in c.ledger_events(self.p, ["gate_passed"]) if e.get("task") == self.tid]
        self.assertEqual(len(passes), 1)
        self.assertEqual(passes[0]["where"], "finish")
        self.assertIn("close:other", passes[0]["gates"])
        self.assertIn("close:lesson", passes[0]["gates"])
        self.assertEqual(self.rows()[("close:lesson", self.pt())]["runs"], 1)


class UnjudgedReportBlocksSkip(ForemanTestCase):  # T-6450: an audit gate with an unjudged reported finding is no skip candidate
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("task", "new", "Add session cache", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                "--step", "s")
        self.tid = c.load_briefs(self.p)[-1].id
        for _ in range(outcomes.SKIP_RUNS):  # five clean audit lenses: runs with no catch
            c.log_event(self.p, "audit", task=self.tid, data={"lens": "edge", "result": "ok"})

    def audit_row(self):
        pt = c.ptier_now(c.find_brief(self.p, self.tid))[0]
        return next(r for r in outcomes.gate_report(self.p)["rows"] if (r["gate"], r["ptier"]) == ("audit", pt))

    def test_a_reported_unjudged_finding_blocks_the_audit_skip_flag(self):  # T-6450
        self.assertTrue(self.audit_row()["skip"], "the clean runs alone are a skip candidate")
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "adversary", "verdict": "reported", "text": "maybe"})
        row = self.audit_row()
        self.assertFalse(row["skip"], "an unjudged report could be the audit's catch")
        self.assertTrue(row.get("unjudged"))

    def test_a_judged_verdict_clears_its_report_and_the_flag_returns(self):  # T-6450: judged never clears the event itself
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "adversary", "verdict": "reported", "text": "maybe"})
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "adversary", "verdict": "rejected", "text": "maybe"})
        self.assertTrue(self.audit_row()["skip"])

    def test_a_verdict_cannot_clear_a_later_report_of_the_same_issue(self):
        issue = {"lens": "adversary", "text": "check the fallback"}
        for verdict in ("reported", "rejected", "reported"):
            c.log_event(self.p, "finding", task=self.tid, data=dict(issue, verdict=verdict))
        row = self.audit_row()
        self.assertFalse(row["skip"])
        self.assertTrue(row["unjudged"])
        self.assertEqual((row["runs"], row["catches"]), (outcomes.SKIP_RUNS + 1, 0))
        self.assertEqual(outcomes.settle_findings(self.p, self.tid), 1)
        self.assertTrue(self.audit_row()["skip"])

    def test_a_settled_report_no_longer_blocks(self):  # T-6215 + T-6450: the close settles it, so it stops blocking
        c.log_event(self.p, "finding", task=self.tid, data={"lens": "adversary", "verdict": "reported", "text": "maybe"})
        outcomes.settle_findings(self.p, self.tid)
        self.assertTrue(self.audit_row()["skip"])


class CoveredCloseIsNoRun(ForemanTestCase):  # T-6491: a covered close logs exit 0, and that is no run of the affected gate
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("task", "new", "Add session cache", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                "--step", "s")
        self.tid = c.load_briefs(self.p)[-1].id

    def affected(self):
        pt = c.ptier_now(c.find_brief(self.p, self.tid))[0]
        return {(r["gate"], r["ptier"]): r for r in outcomes.gate_report(self.p)["rows"]}.get(("affected", pt))

    def test_covered_exit_zero_closes_are_no_run_whatever_their_provenance(self):  # T-6491
        for reused in ("", None, 0):  # a falsy provenance: the old count read the covered close as a run
            c.log_event(self.p, "close_affected", task=self.tid,
                        data={"cmd": "t", "exit": 0, "reused": reused, "s": 0, "residual": {"ran": [], "covered": 3}})
        self.assertIsNone(self.affected(), "nothing ran: no affected run is counted")

    def test_a_real_affected_run_still_counts(self):  # T-6491: the fix keeps the runs that happened
        c.log_event(self.p, "close_affected", task=self.tid,
                    data={"cmd": "t", "exit": 0, "reused": None, "s": 1, "residual": {"ran": ["a"], "covered": 0}})
        self.assertEqual((self.affected()["runs"], self.affected()["catches"]), (1, 0))


class RetierChangesGates(ForemanTestCase):  # T-4106: a task's tier is re-estimated from its plan, and its gates follow it
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.tid = self.fm_json("task", "new", "Shrink the gate table to one file", "--type", "FEATURE",
                                "--tier", "L")["id"]
        self.fm("task", "set", self.tid, "scope=plugin/lib/sampo/gatemap.py")

    def test_retier_changes_gates(self):  # criterion: an L that shrank drops its L gates, and the change is logged
        from sampo import cli
        b = c.find_brief(self.p, self.tid)
        before = c.required_audits(b)
        cli._retier(self.p, b)
        b = c.find_brief(self.p, self.tid)
        self.assertEqual(b.tier, "S")
        self.assertIn("retiered from L to S", b.section("Log"))
        after = c.required_audits(b)
        self.assertNotEqual(after, before, "the gates the task needs follow its new tier")
        self.assertLess(len(after), len(before))


class AfterMergeCriteria(ForemanTestCase):  # T-3201: an 'after merge:' criterion is left out of the merge's run, not the close
    def test_the_merge_run_skips_an_after_merge_criterion_and_the_close_keeps_it(self):
        self.fm("init")
        tid = json.loads(self.fm("task", "new", "Live shots", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--ac", "after merge: live shots of the merged mod :: true", "--step", "s", "--json").stdout)["id"]
        b = c.find_brief(c.find_project(self.repo), tid)
        self.assertEqual([n for n, _ in b.verify_cmds(unchecked=True)], [1, 2], "the close runs every criterion")
        self.assertEqual([n for n, _ in b.verify_cmds(unchecked=True, merge=True)], [1], "the merge run leaves it out")
