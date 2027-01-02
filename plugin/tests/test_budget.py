"""fm budget (T-0227): every child run and subagent records what it cost, and caps refuse what would overspend —
bounded use, not avoidance."""
import datetime
import errno
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import unittest
from unittest import mock

from helpers import FM, ForemanTestCase, read_text

from sampo import budget as bud
from sampo import cost
from sampo import core as c

RIVAL = """
import sys
sys.path.insert(0, sys.argv[1])
from sampo import budget as bud
now = float(sys.argv[2])
bud.note_snapshot({"seven_day": {"used_percentage": 70, "resets_at": int(now + 4 * 86400)}}, now=now)
"""

STUB = r'''#!/usr/bin/env python3
import json, os, sys
sys.stdin.read()
print(json.dumps({"type": "result", "is_error": False, "total_cost_usd": 0.07,
                  "result": "## Examples\n- GIVEN a WHEN b THEN c\n## Ambiguities\n- none"}))
'''


def _u(read=0, write=0, fresh=0):
    """A usage row as the transcripts keep it: the token kinds a cache miss is judged on (T-10936's stubs)."""
    return {"input_tokens": fresh, "cache_read_input_tokens": read,
            "cache_creation_input_tokens": write, "output_tokens": 10}


CACHE_ROWS = [  # T-10936: (ts, session, usage, sidechain) stubs, scan's shape with the sidechain flag: a warm hit,
    # then a 10-minute gap that expires the cache (an expiry miss), a no-gap re-write (a prefix miss), the hit that
    # reads the new write back, and a subagent session's own no-gap miss.
    ("2026-12-10T09:00:00", "s1", _u(read=100000, fresh=1000), False),
    ("2026-12-10T09:10:00", "s1", _u(write=100000, fresh=1000), False),
    ("2026-12-10T09:10:40", "s1", _u(read=2000, write=90000, fresh=1000), False),
    ("2026-12-10T09:11:00", "s1", _u(read=92000, fresh=1000), False),
    ("2026-12-10T10:00:00", "s2", _u(read=80000, fresh=1000), True),
    ("2026-12-10T10:00:20", "s2", _u(read=1000, write=80000, fresh=1000), True),
]


class AgentSpend(ForemanTestCase):
    """T-15133. Only a simulated dispatch, always in a disposable project."""
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.enterContext(mock.patch.dict(bud.RUN, {"usd": 0.0, "assumed": 0.0}))
        bud.set_caps(run=1, day=1)

    def test_a_dead_controller_keeps_its_call_in_the_day_and_task_but_no_second_charge(self):
        source = """
from sampo import budget
import os, sys
with budget.admit("builder", sys.argv[1], 0.50, task="T-0001", cap=0.50) as op:
    budget.begin_agent(op, sys.argv[1], "T-0001", "builder", "haiku")
    print("started", flush=True)
    input()
    os._exit(67)
"""
        env = dict(os.environ, PYTHONPATH=os.path.dirname(os.path.dirname(bud.__file__)))
        with subprocess.Popen([sys.executable, "-c", source, self.p.slug], env=env, cwd=self.repo,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
            try:
                self.assertEqual(proc.stdout.readline(), "started\n")
                self.assertEqual(bud.recover_agents(), 0)
                self.assertEqual(bud.ledger(), [])
                self.assertFalse(bud.refusal("ideas", self.p, 0.50))
                self.assertIn("today", bud.refusal("ideas", self.p, 0.51))
            finally:
                _, err = proc.communicate("\n", timeout=15)
        self.assertEqual(proc.returncode, 67, err)
        self.assertFalse(bud.refusal("ideas", self.p, 0.50))
        self.assertIn("today", bud.refusal("ideas", self.p, 0.51))
        self.assertEqual(bud.ledger(), [], "a preview must not settle the charge")
        with self.assertRaisesRegex(bud.BudgetError, "today"), bud.admit("ideas", self.p, 0.51):
            self.fail("the interrupted call still costs its cap")
        self.assertEqual(bud.recover_agents(), 0)
        # The cap is known as an estimate. Only a launch with neither actual nor assumed cost is unpriced.
        self.assertEqual(bud._task_totals("T-0001", self.p.slug), (0.5, 1, 0, 0.5))
        self.assertEqual(bud.RUN["usd"], 0.0)
        row, = bud.ledger()
        self.assertEqual((row["usd"], row["assumed_usd"]), (None, 0.5))
        self.assertTrue(row["builder_receipt"])

    def test_foreign_charge_allows_repeated_previews_then_books_once_in_its_own_project(self):
        with bud.admit("builder", "elsewhere", 0.2, cap=0.5) as op:
            receipt = bud.begin_agent(op, "elsewhere", "T-0001", "builder", None)
        bud.set_spend("builder", 0.25, project=self.p.slug)
        with bud._edit_budget() as data:
            data["task_limits"] = {self.p.slug: {"launches": 1}}
        c.update_meta(self.p, contract={"started": time.time() - 5, "usd": 0.25})
        with mock.patch("tempfile.NamedTemporaryFile", side_effect=AssertionError("preview wrote a lease")):
            for _ in range(3):
                self.assertFalse(bud.refusal("builder", self.p, 0.25, task="T-0001", command=False, cap=0.25))
                self.assertFalse(bud.refusal("fix", self.p, 0.01, cap=0.25))
                self.assertIn("today", bud.refusal("fix", self.p, 0.51))
        self.assertEqual(bud.ledger(), [])
        with bud.admit("fix", self.p, 0.01, cap=0.25):
            row, = bud.ledger()
            self.assertEqual((row["project"], row["builder_receipt"], row["assumed_usd"]), ("elsewhere", receipt, 0.5))
        self.assertEqual(bud.recover_agents(), 0)
        self.assertEqual(bud.RUN["usd"], 0)

    def test_preview_of_a_saved_answer_obeys_the_same_caps_as_settlement(self):
        with bud.admit("builder", self.p, 0.5, cap=0.5, task="T-0001") as op:
            receipt = bud.begin_agent(op, self.p.slug, "T-0001", "builder", None)
            with mock.patch.object(bud, "record", side_effect=OSError("disk full")), self.assertRaises(OSError):
                bud.finish_agent(receipt, True, 0.31, {})
        # The replacement after the reply must stay beside the lease and as private as the first receipt.
        path = os.path.join(c.state_dir(), "spend-reservations", "paid", "agent-charge-" + receipt)
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
        saved = json.loads(read_text(path))
        self.assertEqual((saved["receipt"], saved["status"], saved["usd"]), (receipt, "answered", 0.31))
        with bud._edit_budget() as data:
            data["task_limits"] = {self.p.slug: {"launches": 1}}
        bud.set_spend("builder", 0.5, period="week")
        c.update_meta(self.p, contract={"started": time.time() - 5, "usd": 0.75})
        for settled in (False, True):
            if settled:
                self.assertEqual(bud.recover_agents(), 1)
            self.assertFalse(bud.refusal("builder", self.p, 0.19, task="T-0002"))
            self.assertIn("launch cap", bud.refusal("builder", self.p, 0.01, task="T-0001"))
            self.assertIn("week cap", bud.refusal("builder", self.p, 0.20))
            self.assertIn("daily share", bud.refusal("builder", self.p, 0.19, day_share=0.49))
            self.assertIn("contract", bud.refusal("fix", self.p, 0.45))
            self.assertEqual(len(bud.ledger()), int(settled))

    def test_a_lost_append_acknowledgement_recovers_only_the_exact_charge(self):
        with bud.admit("builder", self.p, 0.5, cap=0.5, task="T-0001") as op:
            handle = bud.begin_agent(op, self.p.slug, "T-0001", "builder", "haiku")
            with mock.patch.object(bud, "_sync_agent_ledger", side_effect=OSError("sync failed")), self.assertRaises(OSError):
                bud.finish_agent(handle, True, 0.31, bud.child_fields("", "T-0001", "builder", "haiku"))
        self.assertFalse(bud.refusal("fix", self.p, 0.69))
        self.assertEqual(bud.recover_agents(), 1)
        self.assertEqual(bud.recover_agents(), 0)
        self.assertEqual(bud.task_spend("T-0001", self.p.slug), (0.31, 1, 0))
        self.assertEqual(len(bud.ledger()), 1)

    def test_an_unreadable_agent_charge_blocks_later_starts_and_is_kept(self):
        with bud.admit("builder", self.p, 0.5, cap=0.5) as op:
            receipt = bud.begin_agent(op, self.p.slug, None, "builder", "haiku")
        path = bud._path("spend-reservations/paid/" + bud._AGENT_CHARGE + receipt)
        self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
        with open(path, "w") as f:
            f.write("{")
        why = bud.refusal("fix", self.p, 0.01)
        self.assertIn(path, why)
        self.assertIn("sampo recover", why)
        with self.assertRaisesRegex(bud.BudgetError, "unreadable"), bud.admit("review", self.p, 0.01):
            self.fail("an unreadable receipt is not spare capacity")
        self.assertEqual(read_text(path), "{")
        self.assertEqual(bud.ledger(), [])

    def test_a_failed_sync_before_dispatch_never_charges_a_call(self):
        with bud.admit("builder", self.p, 0.5, cap=0.5) as op:
            with mock.patch.object(bud, "_sync_folder", side_effect=OSError("no storage")), self.assertRaises(OSError):
                bud.begin_agent(op, self.p.slug, None, "builder", "haiku")
        self.assertEqual(bud.recover_agents(), 0)
        self.assertEqual(bud.ledger(), [])

    def test_a_lease_lost_during_admission_still_counts_exactly_once(self):
        hold = bud.hold("builder", self.p, 0.5, task="T-0001", cap=0.5, command=False)
        self.addCleanup(hold.close)
        bud.begin_agent(hold.operation, self.p.slug, "T-0001", "builder", None)
        collect = bud._collect_agent

        def ended(*args, **kwargs):
            hold.close()  # already counted in this admission's live reservations
            return collect(*args, **kwargs)

        with mock.patch.object(bud, "_collect_agent", side_effect=ended) as sweep:
            with self.assertRaisesRegex(bud.BudgetError, "today"), bud.admit("ideas", self.p, 0.51):
                self.fail("a lost reservation opened a gap")
            sweep.assert_called_once()
        self.assertFalse(bud.ledger(), "the live reservation counted in that scan")
        with bud.admit("ideas", self.p, 0.50):
            self.assertEqual(bud.task_spend("T-0001", self.p.slug), (0.5, 1, 0))

    def test_older_live_leases_and_a_parent_remain_counted_with_a_remote_charge(self):
        import fcntl
        folder = bud._path("spend-reservations/paid")
        with bud.reserve_group("ideas", self.p, 0.125, parent=True):
            os.makedirs(folder, exist_ok=True)
            for length in (4, 6):
                lease = self.enterContext(open(os.path.join(folder, f"pending-v{length}"), "w"))
                fcntl.flock(lease, fcntl.LOCK_EX)
                json.dump([os.getpid(), "review", self.p.slug, 0.125, False, None][:length], lease)
                lease.flush()
            with bud.hold("builder", self.p, 0.5, cap=0.5) as hold:
                bud.begin_agent(hold.operation, self.p.slug, None, "builder", None)
                self.assertFalse(bud.refusal("ideas", self.p, 0.125))
                self.assertTrue(bud.refusal("ideas", self.p, 0.126))
                self.assertFalse(bud.recover_agents())
        self.assertEqual(bud.recover_agents(), 1)

    def test_a_conflicting_ledger_charge_does_not_retire_the_receipt(self):
        with bud.admit("builder", self.p, 0.5, cap=0.5) as op:
            receipt = bud.begin_agent(op, self.p.slug, None, "builder", "haiku")
            with mock.patch.object(bud, "record", side_effect=OSError("write failed")), self.assertRaises(OSError):
                bud.finish_agent(receipt, True, 0.31, {})
        bud.record("builder", 0.01, project=self.p.slug, child={"role": "builder", "builder_receipt": receipt})
        why = bud.refusal("fix", self.p, 0.01)
        self.assertIn(bud._AGENT_CHARGE + receipt, why)
        self.assertIn("spend.jsonl", why)
        self.assertIn("sampo recover", why)
        for _ in range(2):
            with self.assertRaisesRegex(bud.BudgetError, "conflicts"):
                bud.recover_agents()
        self.assertEqual(len(bud.ledger()), 1)

    def test_another_project_recovery_leaves_the_charge_and_its_own_command_untouched(self):
        with bud.admit("review", self.p, 0.5, cap=0.5) as op:
            bud.begin_agent(op, self.p.slug, None, "reviewer", "haiku")
        self.assertEqual(bud.recover_agents("elsewhere"), 0)
        self.assertFalse(bud.refusal("builder", self.p, 0.5, day_share=0.5))
        self.assertIn("daily share", bud.refusal("review", self.p, 0.01, day_share=0.5))
        self.assertEqual(bud.ledger(), [])
        self.assertEqual(bud.recover_agents(self.p.slug), 1)
        self.assertEqual(bud.RUN["usd"], 0)
        row, = bud.ledger()
        self.assertEqual((row["assumed_usd"], row["role"], row["feature"]), (0.5, "reviewer", "review"))

    def test_a_saved_non_start_is_never_recovered_as_a_charge(self):
        with bud.admit("builder", self.p, 0.5, cap=0.5) as op:
            r = bud.begin_agent(op, self.p.slug, None, "builder", "haiku")
            with mock.patch.object(bud, "_settle_agent", side_effect=OSError("interrupted")), self.assertRaises(OSError):
                bud.finish_agent(r, False, None, {})
        self.assertFalse(bud.refusal("fix", self.p, 1))
        self.assertEqual(bud.recover_agents(), 1)
        self.assertEqual(bud.recover_agents(), 0)
        self.assertEqual(bud.ledger(), [])

    def test_two_collectors_can_recover_only_once(self):
        from concurrent.futures import ThreadPoolExecutor
        with bud.admit("builder", self.p, 0.5, cap=0.5) as op:
            bud.begin_agent(op, self.p.slug, None, "builder", "haiku")
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(lambda _: bud.recover_agents(), range(2))), [0, 1])
        row, = bud.ledger()
        self.assertEqual((row.get("task"), row["assumed_usd"]), (None, 0.5))

    def test_ledger_failure_keeps_the_known_price_and_the_original_charge_day(self):
        day = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        with bud.admit("review", self.p, 0.5, cap=0.5) as op:
            with mock.patch.object(bud, "_today", return_value=day):
                handle = bud.begin_agent(op, self.p.slug, "T-0001", "reviewer", "haiku")
            with mock.patch.object(bud, "record", side_effect=OSError("write failed")), self.assertRaises(OSError):
                bud.finish_agent(handle, True, 0, bud.child_fields("", "T-0001", "reviewer", "haiku"))
        self.assertEqual(bud.recover_agents(), 1)
        self.assertEqual(bud.ledger(), [])
        row, = bud.ledger(days=2)
        self.assertEqual((row["usd"], row["day"], row["role"]), (0, day, "reviewer"))
        self.assertNotIn("assumed_usd", row)
        self.assertEqual(bud.task_spend("T-0001", self.p.slug), (0, 0, 0))


class Budget(ForemanTestCase):
    def setUp(self):
        super().setUp()
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "claude"), "w") as f:
            f.write(STUB)
        os.chmod(os.path.join(bindir, "claude"), 0o755)
        self.env = {"PATH": bindir + os.pathsep + os.environ["PATH"]}
        self.fm("init")

    def spend(self):
        path = os.path.join(c.state_dir(), "spend.jsonl")
        return [json.loads(l) for l in read_text(path).splitlines()] if os.path.exists(path) else []

    def test_a_child_run_records_its_cost(self):
        tid = json.loads(self.fm("task", "new", "Export CSV", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                 "--step", "do", "--json").stdout)["id"]
        self.fm("oracle", tid, env=self.env)
        rec = self.spend()[-1]
        self.assertEqual((rec["feature"], rec["usd"], rec["runs"]), ("oracle", 0.07, 1))
        self.assertIn("oracle", self.fm("budget").stdout)
        self.assertIn("GIVEN a WHEN b THEN c", self.fm("task", "show", tid).stdout, "the JSON result's text is used")

    def test_the_daily_and_contract_limits_include_early_rows_on_a_busy_day(self):
        from sampo import contract, kalevala
        import time
        p = c.find_project(self.repo)
        bud.set_caps(day=1, run=1)
        old = time.time() - 60
        row = bud.record("kalevala", 0.91, project=p.slug)
        bud.RUN["usd"] = 0.0
        with open(bud._path("spend.jsonl"), "a") as f:
            f.write((json.dumps(dict(row, project="other", usd=0.0)) + "\n") * 20000)
        with self.subTest("day"):
            self.assertEqual(bud.spent()[0], 0.91)
        with self.subTest("launch"), self.assertRaisesRegex(bud.BudgetError, "today"):
            bud.check("review", 0.20)
        with self.subTest("contract"):
            self.assertEqual(contract.spent(p, old), 0.91)
        with self.subTest("tower"):
            self.assertEqual(kalevala.spent_today(), 0.91)
        with self.subTest("report"):
            self.assertEqual(json.loads(self.fm("budget", "--json").stdout)["today_usd"], 0.91)

    def test_caps_refuse_what_would_overspend(self):
        bud.set_caps(day=10, run=4)
        bud.record("bench", 9.5, runs=3)
        bud.RUN["usd"] = 0.0  # that spend was earlier commands' (T-2871: this process is a new command)
        bud.check("oracle", 0.3)  # fits
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("bench", 1.0)
        self.assertIn("today", str(e.exception))
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("evolve", 5.0)
        self.assertIn("per command", str(e.exception))

    def test_lift_rejects_a_past_date(self):
        # T-5563: a lift dated before today is refused and no cap changes
        bud.set_caps(day=10, run=4)
        with self.assertRaises(bud.BudgetError):
            bud.set_lift("2000-01-01", day=50, run=20)
        self.assertEqual(bud.caps(), {"day": 10.0, "run": 4.0})
        self.assertNotIn("lift", bud._raw())

    def test_lift_raises_caps_until_its_date(self):
        # T-5563: a future lift raises the day and run ceilings; the stored caps are not rewritten by it
        bud.set_caps(day=10, run=4)
        bud.set_lift(str(int(time.time() + 3600)), day=50, run=20)
        self.assertEqual(bud.caps(), {"day": 50.0, "run": 20.0})
        self.assertEqual(bud._raw()["day"], 10.0)
        bud.set_caps(run=3)  # a cap write during a lift persists only what was asked
        self.assertEqual(bud._raw()["day"], 10.0)
        bud.RUN["usd"] = 0.0
        bud.check("bench", 12.0)  # over the stored 10 day cap, under the lifted 50 day and 20 run
        with self.assertRaises(bud.BudgetError):
            bud.check("bench", 60.0)  # over the lifted 50 day

    def test_a_fable_answer_to_a_sonnet_request_is_a_model_mismatch(self):
        # T-2544: Fable is a family too; a child answered by another family is refused, a Fable answer to Fable is not
        self.assertEqual(bud._model_mismatch("sonnet", {"claude-fable-5-5": {"outputTokens": 5}}),
                         "model mismatch: requested sonnet, reported fable")
        self.assertEqual(bud._model_mismatch("fable", {"claude-opus-4": {"outputTokens": 5}}),
                         "model mismatch: requested fable, reported opus")
        self.assertIsNone(bud._model_mismatch("fable", {"claude-fable-5-5": {"outputTokens": 5}}))

    def test_lift_lapses_to_default_caps(self):
        # T-5563: past the lift's date the prior caps return
        bud.set_caps(day=10, run=4)
        with bud._edit_budget() as data:
            data["lift"] = {"until": time.time() - 1, "day": 50, "run": 20}
        self.assertEqual(bud.caps(), {"day": 10.0, "run": 4.0})
        bud.set_lift(None)
        self.assertNotIn("lift", bud._raw())

    def test_a_command_of_many_small_calls_stops_at_the_per_command_cap(self):
        # T-2871: moons grow's 30 calls each fit the cap alone; their total did not
        bud.set_caps(day=100, run=1.0)
        for _ in range(3):
            bud.check("moons-grow", 0.3)
            bud.record("moons-grow", 0.3)
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("moons-grow", 0.3)  # 0.9 spent this command + 0.3 > 1.0
        self.assertIn("this command", str(e.exception))

    def test_reservations_count_the_real_amount_across_features_and_release_on_error(self):
        bud.set_caps(run=1, day=10)
        for group in ("exam-arm", "review"):
            with self.subTest(group=group), bud.reserve("exam-arm", 0.80):
                with self.assertRaises(bud.BudgetError), bud.reserve(group, 0.25):
                    self.fail("the two children would exceed the command cap")
                with bud.reserve(group, 0.20):
                    pass
        with self.assertRaisesRegex(RuntimeError, "exit early"), bud.reserve("review", 1.00):
            raise RuntimeError("exit early")
        with bud.reserve("exam-arm", 1.00):
            pass

    def test_different_command_reservations_share_only_the_day_cap_across_a_crash(self):
        bud.set_caps(run=0.8, day=1)
        child = """from sampo import budget
import os
with budget.reserve_group("review", "other", 0.75):
    print("held", flush=True)
    input()
    os._exit(0)
"""
        env = dict(os.environ, PYTHONPATH=os.path.dirname(os.path.dirname(bud.__file__)))
        with subprocess.Popen([sys.executable, "-c", child], env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True) as proc:
            try:
                self.assertEqual(proc.stdout.readline(), "held\n")
                with self.assertRaisesRegex(bud.BudgetError, "today"), bud.reserve("exam-arm", 0.30):
                    self.fail("over the shared daily cap")
                with bud.reserve("exam-arm", 0.25):
                    pass
            finally:
                proc.communicate("\n", timeout=10)
        self.assertEqual(proc.returncode, 0)
        with bud.reserve("exam-arm", 0.80):
            pass

    def test_estimates_come_from_recent_runs(self):
        for usd in (0.2, 0.4):
            bud.record("research", usd, runs=1)
        self.assertAlmostEqual(bud.estimate("research", 3, fallback=9), 0.9)
        self.assertEqual(bud.estimate("never-ran", 2, fallback=0.5), 1.0)

    def test_a_torn_ledger_line_in_the_window_does_not_end_the_estimate_search(self):
        # 30 runs of research sit before 5,000 other lines, one of them torn: the window reads 5,000 lines, not fewer
        path = os.path.join(c.state_dir(), "spend.jsonl")
        rows = [json.dumps({"feature": "research", "usd": 0.2, "runs": 1}) for _ in range(30)]
        rows += [json.dumps({"feature": "other", "usd": 0.01, "runs": 1}) for _ in range(4999)]
        rows.insert(4000, '{"feature": "oth')  # a torn line
        with open(path, "w") as f:
            f.write("\n".join(rows) + "\n")
        self.assertAlmostEqual(bud.estimate("research", 1, fallback=9), 0.2, 3)

    def test_builder_estimate_scans_the_tail_once_and_decodes_only_candidates(self):
        path = bud._path("spend.jsonl")
        with open(path, "w") as f:
            for i in range(30):
                f.write(json.dumps({"feature": "run.build", "usd": 0.2, "runs": 1, "index": i}) + "\n")
            f.write('{"feature": "other", "usd": 2, "runs": 1}\n' * 6000)
        calls, loads = 0, json.loads

        def count(*args, **kw):
            nonlocal calls
            calls += 1
            return loads(*args, **kw)
        with mock.patch.object(json, "loads", count):
            rows = bud._recent_runs("builder")
        self.assertEqual([r["index"] for r in rows], list(range(10, 30)))
        self.assertEqual(calls, 20, "no recharge for a growing window or unrelated rows")

    def test_builder_estimate_handles_escaped_aliases_long_records_and_no_terminal_newline(self):
        rows = [json.dumps({"feature": "run", "role": "plan", "usd": 99, "runs": 1}),
                json.dumps({"feature": "batch", "source_feature": "run.build", "usd": 0.3, "runs": 2,
                            "detail": "x" * 140000}),
                r'{"feature":"buil\u0064er","usd":0.1,"runs":1}',
                '{"feature": "run", "usd": 0.2, "runs": 1}']
        with open(bud._path("spend.jsonl"), "wb") as f:
            f.write("\r\n".join(rows).encode())
        self.assertEqual(bud.estimate("builder", 2, 9), 0.3)
        self.assertEqual(bud.estimate("batch", 2, 9), 0.3)

    def test_builder_estimate_counts_torn_and_blank_lines_toward_the_scan_limit(self):
        for suffix in ("", "\n"):
            with self.subTest(suffix=suffix), mock.patch.object(bud, "LEDGER_SCAN", 3):
                with open(bud._path("spend.jsonl"), "w") as f:
                    f.write('{"feature":"builder","runs":1,"usd":9}\n{"feature":"builder","runs":1,"usd":1}\n\n{' + suffix)
                self.assertEqual(bud.estimate("builder", 1, 3), 1)

    def test_estimate_ignores_invalid_prices_and_run_counts_without_relaxing_paid_admission(self):
        with open(bud._path("spend.jsonl"), "w") as f:
            for usd, runs in ((0.3, 1), (-1, 1), (True, 1), (float("nan"), 1), (1, False), (1, -1), (1, "1")):
                f.write(json.dumps({"feature": "run.build", "usd": usd, "runs": runs, "day": bud._today()}) + "\n")
        self.assertEqual(bud.estimate("builder", 1, 9), 0.3)
        with self.assertRaises(bud.BudgetError):
            bud.check("builder", 0.3)

    def test_caps_halve_when_weekly_usage_is_high(self):
        bud.set_caps(day=10, run=8)
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "s1.json"), "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 85}}}, f)
        with self.assertRaises(bud.BudgetError) as e:
            bud.check("bench", 6.0)
        self.assertIn("usage", str(e.exception))

    def test_raising_a_cap_is_recorded_as_a_costly_decision(self):
        self.fm("budget", "set", "--day", "5")
        self.fm("budget", "set", "--day", "20", "--because", "night bench")
        decisions = read_text(os.path.join(c.find_project(self.repo).dir, "decisions.md"))
        self.assertIn("night bench", decisions)
        self.assertEqual(decisions.count("budget"), 1, "lowering needs no decision")
        self.assertNotEqual(self.fm("budget", "set", "--day", "30", check=False).returncode, 0, "raising says why")

    def test_the_lift_verb_sets_shows_and_ends_a_dated_lift(self):  # T-5563
        self.fm("budget", "set", "--day", "10", "--run", "4")
        for args in ((), ("--day", "50", "--because", "x"), ("2000-01-01", "--day", "50", "--because", "x"),
                     ("reset", "--day", "50", "--because", "x"), ("2099-01-01", "--because", "x"),
                     ("2099-01-01", "--day", "nan", "--because", "x"), ("9" * 30, "--day", "50", "--because", "x"),
("2099-01-01", "--day", "50")):
            r = self.fm("budget", "lift", *args, check=False)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertNotIn("Traceback", r.stderr)
            self.assertNotIn("lift", bud._raw(), args)
        self.assertIn("--because", r.stderr, "a lift raises a cap, so it says why, as set does")
        self.fm("budget", "lift", "2099-01-01", "--day", "50", "--because", "release week")
        self.assertEqual(self.fm_json("budget")["caps"]["day"], 50.0)
        self.assertRegex(self.fm("budget").stdout, r"cap lift: day \$50\.00 until ")
        self.assertIn("release week", read_text(os.path.join(c.find_project(self.repo).dir, "decisions.md")))
        self.fm("budget", "lift", "off")
        self.assertEqual(self.fm_json("budget")["caps"], {"day": 10.0, "run": 4.0})
        self.assertNotIn("cap lift", self.fm("budget").stdout)

    def test_a_lift_outside_a_project_changes_no_cap(self):  # T-5563: its decision would have nowhere to be recorded
        outside = os.path.join(self.tmp, "outside")
        os.makedirs(outside)
        r = self.fm("budget", "lift", "2099-01-01", "--day", "50", "--because", "x", cwd=outside, check=False)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("lift", bud._raw())

    def test_paid_admission_refuses_an_unreadable_budget_or_ledger(self):
        bud.check("bench", 0.1)
        for filename in ("budget.json", "spend.jsonl"):
            path = bud._path(filename)
            os.mkdir(path)
            try:
                with self.assertRaisesRegex(bud.BudgetError, filename):
                    bud.check("bench", 0.1)
                self.assertEqual(bud.spent()[0], 0)
            finally:
                os.rmdir(path)

    def test_old_damage_does_not_block_today_or_erase_a_monthly_limit(self):
        old = datetime.date.today() - datetime.timedelta(days=1)
        path = bud._path("spend.jsonl")
        with open(path, "w") as f:
            f.write('{"torn":\n')
            f.write(json.dumps({"day": old.isoformat(), "usd": 1.0}) + "\n")
            f.write(json.dumps({"day": bud._today(), "usd": None}) + "\n")
        bud.check("bench", 0.1)
        with self.assertRaisesRegex(bud.BudgetError, "spend.jsonl"):
            bud.ledger(days=2, limit=None, strict=True)
        with open(path, "a") as f:
            f.write('{"torn":\n')
        bud.set_spend("bench", 1, period="month")
        self.assertIn("spend.jsonl", bud.spend_refusal("bench", "example", 0.1))

    def test_invalid_estimates_and_caps_do_not_open_paid_admission(self):
        for bad in (False, -1, float("nan"), float("inf"), 10 ** 400):
            with self.subTest(value=bad):
                with self.assertRaises(bud.BudgetError):
                    bud.check("bench", bad)
                with self.assertRaises(bud.BudgetError):
                    bud.check("bench", 0.1, run_cap=bad)
        for data in ("{", '{"day": "inf"}', '{"run": true}', '{"spend": [{}]}'):
            with open(bud._path("budget.json"), "w") as f:
                f.write(data)
            with self.assertRaisesRegex(bud.BudgetError, "budget.json"):
                bud.check("bench", 0.1)

    def test_bad_spend_cannot_erase_a_day_cap(self):
        bud.set_caps(run=1, day=1)
        for bad in (True, -2, float("nan"), "wrong", float("inf")):
            with open(bud._path("spend.jsonl"), "w") as f:
                for usd in (1, bad):
                    f.write(json.dumps({"day": bud._today(), "usd": usd}) + "\n")
            with self.assertRaisesRegex(bud.BudgetError, "spend.jsonl"):
                bud.check("bench", 0.1)
            self.assertEqual(bud.spent()[0], 1)
        with open(bud._path("spend.jsonl"), "w") as f:
            f.write('{"day":')
        with self.assertRaisesRegex(bud.BudgetError, "spend.jsonl"):
            bud.check("bench", 0.1)

    def test_a_cap_or_horizon_write_refuses_an_unreadable_budget_file(self):
        # review finding (maintainer): a write over unreadable JSON must not rewrite the file from defaults
        path = bud._path("budget.json")
        with open(path, "w") as f:
            f.write("[1, 2]")
        with self.assertRaises(bud.BudgetError):
            bud.set_caps(day=5.0)
        with self.assertRaises(bud.BudgetError):
            bud.set_horizon(float(int(time.time() + 3600)))
        with open(path) as f:
            self.assertEqual(f.read(), "[1, 2]")

    def test_a_spend_budget_refuses_an_unreadable_budget_file(self):
        # review finding (adversary): set_spend rewrote a truncated budget.json as only the spend list, dropping the caps
        path = bud._path("budget.json")
        with open(path, "w") as f:
            f.write('{"day": 5.0')
        with self.assertRaises(bud.BudgetError):
            bud.set_spend("fix", 1.0)
        with open(path) as f:
            self.assertEqual(f.read(), '{"day": 5.0')

    def test_bad_caps_never_switch_the_budget_off(self):
        # T-0227 review: --day nan made every comparison false; a corrupt file crashed every command
        for bad in ("nan", "-1", "inf"):
            with self.subTest(bad=bad):
                self.assertNotEqual(self.fm("budget", "set", "--day", bad, "--because", "x", check=False).returncode, 0)
        with open(os.path.join(c.state_dir(), "budget.json"), "w") as f:
            f.write('{"day": null, "run": [1]}')
        self.assertEqual(bud.caps(), bud.DEFAULTS)
        with open(os.path.join(c.state_dir(), "budget.json"), "w") as f:
            f.write("[1, 2]")
        self.assertEqual(bud.caps(), bud.DEFAULTS)
        self.assertIn("today", self.fm("budget").stdout)

    def test_the_days_sum_says_what_it_leaves_out(self):  # T-13207
        self.assertIn("headless runs only; the lead and its subagents are in sampo cost --all-in", self.fm("budget").stdout)

    def test_subagents_are_counted_and_capped(self):
        transcript = os.path.join(self.tmp, "agent.jsonl")
        with open(transcript, "w") as f:
            for i in range(2):
                f.write(json.dumps({"type": "assistant", "timestamp": c.now(), "message": {
                    "id": f"m{i}", "usage": {"input_tokens": 1000, "output_tokens": 100}}}) + "\n")
        self.hook("SubagentStop", {"agent_id": "a1", "agent_type": "sampo:recon",
                                   "agent_transcript_path": transcript})
        rec = self.spend()[-1]
        self.assertEqual((rec["feature"], rec["tokens"]), ("subagent:sampo:recon", 3000))
        self.assertIn("3,000", self.fm("budget").stdout)  # counted and shown, never a cap (T-0320)
        agent = {"tool_name": "Agent", "tool_input": {"subagent_type": "sampo:recon", "prompt": "x"}}
        self.assertEqual(self.hook("PreToolUse", agent).returncode, 0)
        self.usage(seven_day=(50, 6 * 86400))  # half the week used with a seventh of it gone: under 75% (T-0364)
        self.assertEqual(self.hook("PreToolUse", agent).returncode, 0)
        self.usage(seven_day=(78, 6 * 86400))
        out = self.hook("PreToolUse", agent)  # T-5562: the hold rewrites the launch to haiku, never waits
        self.assertEqual(out.returncode, 0)
        got = json.loads(out.stdout)["hookSpecificOutput"]
        self.assertEqual((got["permissionDecision"], got["updatedInput"]["model"]), ("allow", "haiku"))
        self.assertIn("weekly usage 78%", got["permissionDecisionReason"])

    def test_fm_drive_pace_off_drops_no_work_for_usage_pace(self):
        from sampo import budget as bud  # T-2327 (user steer 2026-10-31, 3): never skip work for budget or pace
        self.usage(seven_day=(95, 2 * 86400))
        p = c.find_project(self.repo)
        self.assertIn("weekly usage 95%", bud.degrade(p) or "")
        self.fm("drive", "on", "--pace", "off")
        self.assertIsNone(bud.degrade(c.find_project(self.repo)))
        self.fm("drive", "on", "--pace", "on")
        self.assertIn("weekly usage 95%", bud.degrade(c.find_project(self.repo)) or "")

    def test_StopPercent_a_project_sets_its_own_usage_stop(self):  # T-8478: foreman stops at 95, the default at 80
        from sampo import pilotsig
        p = c.find_project(self.repo)
        self.assertEqual(bud.stop_percent(p), 80, "the default project stops at 80")
        self.usage(seven_day=(85, 2 * 86400))
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")
        self.assertIs(pilotsig.budget_high(p), True, "no headless run starts at 85% on the default project")
        self.assertNotEqual(self.fm("budget", "set", "--stop-percent", "95", check=False).returncode, 0,
                            "raising the usage stop says why")
        self.assertEqual(bud.stop_percent(p), 80, "a refused raise changes nothing")
        self.fm("budget", "set", "--stop-percent", "95", "--because", "foreman runs to 95")
        p = c.find_project(self.repo)
        self.assertEqual(bud.stop_percent(p), 95)
        decisions = read_text(os.path.join(c.find_project(self.repo).dir, "decisions.md"))
        self.assertIn("foreman runs to 95", decisions, "raising the usage stop is a costly decision")
        self.assertIsNone(bud.usage_high(p), "at 85% the project does not lean")
        self.assertIsNone(bud.subagent_pause(p), "subagents do not wait at 85% either")
        self.assertIs(pilotsig.budget_high(p), False, "no headless run is refused at 85% usage")
        self.usage(seven_day=(96, 2 * 86400))
        self.assertIn("weekly usage 96%", bud.usage_high(p) or "")
        self.assertIs(pilotsig.budget_high(p), True, "past the project's own 95% stop, headless runs stop")
        self.usage(five_hour=(96, 3600))  # T-3848: the 5-hour window is not read, so it stops nothing
        self.assertIs(pilotsig.budget_high(c.find_project(self.repo)), False, "a 96% 5-hour window stops no headless run")
        self.assertIn("usage stop: 95%", self.fm("budget").stdout)
        self.assertNotEqual(self.fm("budget", "set", "--stop-percent", "0", check=False).returncode, 0,
                            "a stop percent is 1 to 100")
        self.assertEqual(bud.stop_percent(c.find_project(self.repo)), 95, "a refused value changes nothing")

    def test_pace_direction_lets_a_subagent_run_while_a_hard_cap_still_denies(self):
        # T-4152: finishing beats saving usage (sampo drive on --pace off): the pace holds no subagent back, and a cap the
        # user set still refuses the builder launch it is for
        self.usage(seven_day=(97, 2 * 86400))
        agent = {"tool_name": "Agent", "tool_input": {"subagent_type": "sampo:recon", "prompt": "x", "model": "sonnet"}}
        held = self.hook("PreToolUse", agent)
        self.assertIn("usage is ahead of the horizon's pace", held.stdout, "without the direction the pace is felt")
        self.fm("drive", "on", "--pace", "off")
        free = self.hook("PreToolUse", agent)
        self.assertEqual(free.returncode, 0, free.stdout)
        self.assertNotIn("horizon's pace", free.stdout)
        self.assertNotIn('"deny"', free.stdout)
        p = c.find_project(self.repo)
        self.fm("budget", "set", "--task", "1")
        self.assertIsNotNone(bud.check_task("T-1", p))
        bud.record("run.build", 2, project=p.slug, child={"task": "T-1"})
        with self.assertRaisesRegex(bud.BudgetError, "task cap"):
            bud.check_task("T-1", p)

    def test_a_project_can_turn_the_weekly_lean_off(self):
        # T-3049: "remove the weekly usage 80% lean on this project specifically" (the 5-hour window had no rule of its own: T-3848)
        p = c.find_project(self.repo)
        self.usage(seven_day=(85, 2 * 86400))
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")
        self.assertIn("weekly usage 85%", bud.subagent_pause(p) or "")
        self.fm("drive", "on", "--pace", "off")
        self.assertIsNone(bud.usage_high(p))
        self.assertIsNone(bud.subagent_pause(p))
        self.assertIsNone(bud.effective(p)[1], "no halved caps")
        self.assertIs(json.loads(self.fm("ui", "--json").stdout)["weekly_lean"], False, "the pane reads it")
        agent = {"tool_name": "Agent", "tool_input": {"subagent_type": "sampo:recon", "prompt": "x"}}
        self.assertEqual(self.hook("PreToolUse", agent).returncode, 0, "the hook lets subagents run past 80% weekly")
        self.assertNotIn("halved", self.fm("budget").stdout)
        old = os.getcwd()
        os.chdir(self.repo)  # no project given: the one holding the cwd
        try:
            self.assertIsNone(bud.usage_high())
        finally:
            os.chdir(old)
        self.usage(seven_day=(85, 2 * 86400), five_hour=(95, 3600))  # T-3848: a 5-hour reading is not a rule
        self.assertNotIn("5-hour", bud.usage_high(p) or "")
        self.assertNotIn("5-hour", bud.subagent_pause(p) or "")
        self.fm("drive", "on", "--pace", "on")
        self.usage(seven_day=(85, 2 * 86400))
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")

    def test_T3848_no_claude_code_path_reads_the_five_hour_window(self):  # the check: the code names it nowhere, and a reading is ignored
        self.usage(five_hour=(96, 3600))
        self.assertEqual(bud.rate_limits(), {}, "a 5-hour reading is no figure budget reads")
        self.assertIsNone(bud.usage_high(c.find_project(self.repo)))
        self.assertIsNone(bud.subagent_pause(c.find_project(self.repo)))
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        paths = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(root, "lib", "sampo")) for f in fs if f.endswith(".py")]
        paths += [os.path.join(root, "hooks", "statusline"), os.path.join(root, "web", "live", "board.js")]
        named = []
        for path in paths:
            with open(path, encoding="utf-8") as f:
                if re.search(r"[\"']five_hour[\"']", f.read()):
                    named.append(os.path.relpath(path, root))
        self.assertEqual(named, [], "no product path reads the five-hour window (T-3848)")

    def test_cache_miss(self):
        # T-10936: one miss lands as one row: the session, the role, the why and its cost in the detail, never in usd
        # (spent() sums every row's usd against the caps, and a miss is a share of spend already paid)
        bud.record_cache_miss("s1", "main", "expiry", 100000, 0.115)
        rec = self.spend()[-1]
        self.assertEqual((rec["feature"], rec["tokens"], rec["detail"]),
                         ("cache_miss", 100000, "s1 main expiry miss_usd=0.1150"))
        self.assertFalse(rec.get("usd"), "a miss adds nothing to the day's spend")

    def test_cache_miss_rows(self):
        # T-10936: the misses are classified from the usage rows alone — role and why — and each writes a spend row
        misses = cost.cache_misses(CACHE_ROWS)
        self.assertEqual([(m[1], m[2], m[3]) for m in misses],
                         [("s1", "main", "expiry"), ("s1", "main", "prefix"), ("s2", "sub", "prefix")],
                         "the two hits are never misses, and the sidechain turn is a sub's")
        spent_before = bud.spent()[0]
        self.assertEqual(len(cost.record_misses(CACHE_ROWS)), 3, "one row recorded per miss")
        rows = [r for r in self.spend() if r.get("feature") == "cache_miss"]
        self.assertEqual([r["detail"].split(" miss_usd=")[0] for r in rows], ["s1 main expiry", "s1 main prefix", "s2 sub prefix"],
                         "one row per miss, in time order")
        self.assertEqual([r["tokens"] for r in rows], [100000, 90000, 80000], "the tokens each miss re-wrote")
        self.assertEqual([r["detail"].split(" miss_usd=")[1] for r in rows], ["0.1150", "0.1035", "0.0920"],
                         "each priced at the WEIGHTS rates: a write at 1.25 where a read would be 0.1, per M")
        self.assertEqual(bud.spent()[0], spent_before, "the misses add nothing to the day's spend")
        self.assertEqual(cost.record_misses(CACHE_ROWS, after={"s1": "2026-12-10T09:10:40", "s2": "2026-12-10T10:00:20"}),
                         [], "the cursor keeps a later pass from re-recording a miss")

    def test_cache_miss_rows_keep_each_subagent_apart_from_its_parent(self):  # T-10936
        folder = os.path.join(self.tmp, "projects", "-app")
        os.makedirs(os.path.join(folder, "s1", "subagents"))
        day = time.strftime("%Y-%m-%d", time.gmtime())

        def turn(at, mid, u, **kw):
            return json.dumps({"type": "assistant", "sessionId": "s1", "timestamp": f"{day}T{at}Z",
                               "message": {"id": mid, "usage": u}, **kw}) + "\n"
        warm, first = _u(read=100000, fresh=1000), _u(write=60000, fresh=1000)
        with open(os.path.join(folder, "s1.jsonl"), "w") as f:  # the lead: always warm, but for one real miss at the end
            f.write(turn("00:00:00", "m1", warm) + turn("00:00:20", "m2", warm) + turn("00:00:40", "m3", _u(write=100000)))
        for name in ("agent-a", "agent-b"):  # each writes its own cache once, between two turns of the lead
            with open(os.path.join(folder, "s1", "subagents", name + ".jsonl"), "w") as f:
                f.write(turn("00:00:10", name, first, isSidechain=True))
        rows = cost.miss_rows([folder], "2020-01-01")
        self.assertEqual({r[1] for r in rows}, {"s1", "s1/agent-a", "s1/agent-b"})
        self.assertEqual([(m[1], m[2], m[3]) for m in cost.cache_misses(rows)], [("s1", "main", "prefix")],
                         "a subagent's first write is no miss of the lead's cache")
        bud.record_cache_miss("s1", "main", "prefix", 100000, 0.115)
        bud.record_cache_miss("s1/agent-a", "sub", "expiry", 100000, 0.115)
        bud.record_cache_miss("s1/agent-b", "sub", "prefix", 100000, 0.115)
        bud.record_cache_miss("elsewhere", "sub", "prefix", 100000, 9.0)
        self.assertEqual(cost.booked_misses(1, {"s1"}),
                         {"main": {"misses": 1, "usd": 0.115, "expiry": 0, "prefix": 1, "agents": 1},
                          "sub": {"misses": 2, "usd": 0.23, "expiry": 1, "prefix": 1, "agents": 2}})

    def usage(self, **windows):
        """A statusline snapshot: window=(used %, seconds until it resets)."""
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        rl = {k: {"used_percentage": u, "resets_at": int(time.time() + s)} for k, (u, s) in windows.items()}
        with open(os.path.join(folder, "s.json"), "w") as f:
            json.dump({"rate_limits": rl}, f)

    def test_another_sessions_stale_reading_never_counts(self):  # T-2752: a previous subscription's 96% held subagents
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        old, cur = os.path.join(folder, "old.json"), os.path.join(folder, "cur.json")
        week = {"used_percentage": 96, "resets_at": int(time.time() + 86400)}
        with open(old, "w") as f:
            json.dump({"rate_limits": {"seven_day": week}}, f)
        os.utime(old, (time.time() - 86400, time.time() - 86400))  # a day older than this session's
        with open(cur, "w") as f:
            json.dump({"model": "x"}, f)  # this session's newest snapshot carries no rate_limits yet
        self.assertNotIn("seven_day", bud.rate_limits())
        with open(cur, "w") as f:
            json.dump({"rate_limits": {"seven_day": dict(week, used_percentage=11)}}, f)
        self.assertEqual(bud.rate_limits()["seven_day"], 11)

    def test_side_files_newer_than_the_snapshot_never_hide_its_figure(self):  # T-7313: readseen files beside it
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        snap = os.path.join(folder, "s.json")
        with open(snap, "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 42, "resets_at": int(time.time() + 86400)}},
                       "model": "m", "context_size": 200000}, f)
        os.utime(snap, (time.time() - 60, time.time() - 60))
        for who in ("a", "b", "c"):
            with open(os.path.join(folder, f"s.readseen-{who}.json"), "w") as f:
                json.dump({"files": {}}, f)  # newer than the snapshot, and no rate_limits in them
        self.assertEqual([os.path.basename(p) for p in bud.session_snapshots()], ["s.json"])
        self.assertEqual(bud.rate_limits()["seven_day"], 42)
        from sampo import foresight
        self.assertEqual(foresight.setup_now()["model"], "m")  # the side files name no model either

    def test_a_fresh_side_file_beside_an_old_snapshot_is_not_fresh_usage(self):  # T-7313: night._usage
        from sampo import night
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        snap = os.path.join(folder, "old.json")
        with open(snap, "w") as f:
            json.dump({"model": "m"}, f)
        old = time.time() - (night.STALE_H + 2) * 3600
        os.utime(snap, (old, old))
        with open(os.path.join(folder, "old.readseen-a.json"), "w") as f:
            json.dump({"files": {}}, f)  # written just now
        self.assertFalse(night._usage()[1])

    def test_two_accounts_samples_never_mix_their_rates(self):  # T-14080: each account's rows stand alone
        from sampo import accounts as acc
        a, b = os.path.join(self.tmp, "acct-a"), os.path.join(self.tmp, "acct-b")
        with open(os.path.join(c.state_dir(), acc.REGISTRY), "w", encoding="utf-8") as f:
            json.dump({"accounts": [{"name": "work", "config_dir": a}, {"name": "home", "config_dir": b}]}, f)
        now = time.time()

        def reading(used):
            return {"seven_day": {"used_percentage": used, "resets_at": int(now + 4 * 86400)}}
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": a}):
            for ago, used in ((3600, 10), (1800, 20), (0, 30)):
                bud.note_snapshot(reading(used), now=now - ago)
            self.assertEqual([e["used"] for e in bud.samples()], [10, 20, 30])
            self.assertAlmostEqual(bud.weekly_rate(now), 20.0)  # 20 points in the hour between its two samples
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": b}):
            self.assertEqual(bud.samples(), [])  # the other account's rows are not its reading
            bud.note_snapshot(reading(70), now=now - 1500)
            self.assertEqual([e["used"] for e in bud.samples()], [70])
            self.assertIsNone(bud.weekly_rate(now))  # one sample: no rate, not work's 20 points an hour

    def test_a_sample_row_naming_no_account_is_unknown_once_there_is_a_pool(self):  # T-14080: pre-pool rows
        from sampo import accounts as acc
        now = time.time()
        with open(bud._path("usage-samples.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"ts": now - 600, "used": 50, "resets": int(now + 4 * 86400)}) + "\n")
        reg = os.path.join(c.state_dir(), acc.REGISTRY)
        with open(reg, "w", encoding="utf-8") as f:
            json.dump({"accounts": [{"name": "work", "config_dir": self.tmp}, {"name": "home", "config_dir": self.tmp + "2"}]}, f)
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.tmp}):
            self.assertEqual(bud.samples(), [])  # a pool's account does not own the rows from before it
        with open(reg, "w", encoding="utf-8") as f:
            json.dump({"accounts": [{"name": "work", "config_dir": self.tmp}]}, f)  # one account: no pool
        self.assertEqual([e["used"] for e in bud.samples()], [50])  # the single account's own history stays

    def test_a_spend_row_with_a_model_names_its_provider_and_tokens(self):  # T-14080: the usage post, not 'unknown'
        from sampo import live
        row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "usd": 0.5, "project": "p",
               "model": "claude-opus-4-5", "use": {"input": 10, "output": 5, "cache_read": 100, "cache_write": 1}}
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        out = live._spend_rows(set())
        self.assertEqual([(r["provider"], r["tokens_in"], r["tokens_out"]) for r in out], [("anthropic", 111, 5)])

    def test_task_spend_reads_only_the_appended_bytes_and_matches_a_full_scan(self):  # T-14048: the ledger is not re-read
        led = bud._path("spend.jsonl")
        os.makedirs(os.path.dirname(led), exist_ok=True)
        bud._TASK_SPEND.update(key=None, off=0, sums={})

        def row(task, usd, feature="run.build", project="p"):
            return json.dumps({"feature": feature, "usd": usd, "project": project, "detail": task}) + "\n"
        with open(led, "w", encoding="utf-8") as f:
            f.write("".join(row("T-1", 0.5) for _ in range(300)) + row("T-2", None) + row("T-1", 1.0, feature="run.land"))
        self.assertEqual(bud.task_spend("T-1", "p"), (150.0, 300, 0))  # the land row is not a launch
        with mock.patch.object(bud.json, "loads", wraps=bud.json.loads) as loads:
            with open(led, "a", encoding="utf-8") as f:
                f.write(row("T-1", 0.25) + row("T-2", 2.0) + row("T-1", None)[:-1])  # the last line is still being written
            # the unterminated last row counts for this call, as a full scan would count it
            self.assertEqual(bud.task_spend("T-1", "p"), (150.25, 302, 1))
            self.assertEqual(loads.call_count, 3)  # the two appended rows and the last one; the 300 are not re-read
        with open(led, "a", encoding="utf-8") as f:
            f.write("\n")  # the last line is now whole: counted once, not twice
        self.assertEqual(bud.task_spend("T-1", "p"), (150.25, 302, 1))
        tmp = led + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(row("T-1", 4.0))
        os.replace(tmp, led)  # a replaced ledger (a new inode) is read again from its start
        self.assertEqual(bud.task_spend("T-1", "p"), (4.0, 1, 0))

    def test_a_session_file_removed_between_the_listing_and_the_stat_is_skipped(self):  # FIX: the run died on it
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        gone, cur = os.path.join(folder, "gone.json"), os.path.join(folder, "cur.json")
        with open(cur, "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 11,
                                                     "resets_at": int(time.time() + 86400)}}}, f)
        with open(gone, "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 96,
                                                     "resets_at": int(time.time() + 86400)}}}, f)
        os.utime(gone, (time.time() + 1, time.time() + 1))  # newest: the sort's last element, which the code stats again
        real = os.path.getmtime

        def vanished(p):
            if p == gone:
                raise FileNotFoundError(p)  # removed after the glob listed it
            return real(p)

        with mock.patch("os.path.getmtime", side_effect=vanished):
            self.assertEqual(bud.rate_limits()["seven_day"], 11)

    def usage_read(self, ago, **windows):
        """T-4669: a statusline snapshot read `ago` seconds back (its file's mtime): window=(used %, seconds until its reset,
        or None for no reset time)."""
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "s.json")
        rl = {k: {"used_percentage": u, "resets_at": None if s is None else int(time.time() + s)}
              for k, (u, s) in windows.items()}
        with open(path, "w") as f:
            json.dump({"rate_limits": rl}, f)
        os.utime(path, (time.time() - ago, time.time() - ago))

    def test_a_weekly_figure_read_before_its_reset_or_too_long_ago_is_unknown(self):
        # T-4669: JARVIS (2026-11-14) skipped its loop at "weekly usage 85%" while its statusline read 0%
        p = c.find_project(self.repo)
        self.usage(seven_day=(85, -3600))  # the week reset an hour ago: the snapshot predates the reset
        self.assertIsNone(bud.usage_high(p), "a passed reset means the week emptied: never over")
        self.assertIsNone(bud.subagent_pause(p))
        self.usage_read(3 * 3600, seven_day=(85, 2 * 86400))  # read 3 h ago, reset in 2 days: the lean holds, says so
        self.assertIn("weekly usage 85% (read 3 h ago)", bud.usage_high(p) or "")
        self.assertIn("weekly usage 85%", bud.subagent_pause(p) or "")
        self.usage_read(bud.READ_STALE_S + 60, seven_day=(85, 2 * 86400))  # read past the stated age: unknown
        self.assertIsNone(bud.usage_high(p), "an old reading is not the usage now")
        self.assertIsNone(bud.subagent_pause(p))
        self.usage_read(bud.READ_STALE_S - 60, seven_day=(85, None))  # no reset time, but recent: still counted
        self.assertIn("weekly usage 85%", bud.usage_high(p) or "")
        self.usage_read(bud.READ_STALE_S + 60, seven_day=(85, None))  # no reset time and old: unknown
        self.assertIsNone(bud.usage_high(p))

    def test_a_millisecond_reset_that_has_passed_empties_the_week(self):  # T-4669: a ms epoch is read as seconds
        p = c.find_project(self.repo)
        folder = os.path.join(c.state_dir(), "sessions")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "s.json"), "w") as f:
            json.dump({"rate_limits": {"seven_day": {"used_percentage": 85,
                                                     "resets_at": int((time.time() - 3600) * 1000)}}}, f)
        self.assertIsNone(bud.usage_high(p), "the reset passed an hour ago: the week is empty")

    def test_clearing_a_lower_bar_requires_a_reason_and_records_the_effective_raise(self):
        p = c.find_project(self.repo)
        bud.set_stop_percent(60, p)
        r = self.fm("drive", "on", "--pace-bar", "0", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--because", r.stderr)
        self.assertEqual(bud.stop_percent(p), 60)
        self.fm("drive", "on", "--pace-bar", "0", "--because", "restore weekly default")
        self.assertEqual(bud.stop_percent(p), bud.STOP_PERCENT)
        self.assertIsNone(c.read_meta(p).get("usage_stop"))
        self.assertIn("restore weekly default", read_text(os.path.join(p.dir, "decisions.md")))

    def test_own_weekly_bar_leans_caps_subagents_and_lanes_only_past_it(self):
        # T-8474 on T-8478's per-project stop (sampo budget set --stop-percent N): "only slow at 95% on this project"
        self.usage(seven_day=(85, 2 * 86400))
        p = c.find_project(self.repo)
        self.assertIsNotNone(bud.effective(p)[1], "the default bar halves the caps at 85%")
        self.fm("drive", "on", "--pace-bar", "95", "--because", "this project runs to 95")
        p = c.find_project(self.repo)
        self.assertIsNone(bud.usage_high(p), "85% is under this project's 95% bar")
        self.assertIsNone(bud.subagent_pause(p), "no 80%-era pause before the bar")
        self.assertIsNone(bud.effective(p)[1], "no halved caps")
        self.usage(seven_day=(96, 2 * 86400))
        self.assertIn("weekly usage 96%", bud.usage_high(p) or "")
        self.assertIn("weekly usage 96%", bud.subagent_pause(p) or "")
        self.assertIsNotNone(bud.effective(p)[1], "past the bar the caps halve")
        self.fm("drive", "on", "--pace-bar", "0")  # 0 clears the bar back to the default
        self.assertEqual(bud.stop_percent(c.find_project(self.repo)), bud.STOP_PERCENT, "0 clears the bar")
        self.assertIn("weekly usage 96%", bud.usage_high(c.find_project(self.repo)) or "")

    def test_subagents_follow_the_weeks_pace(self):
        self.assertIsNone(bud.subagent_pause(), "unknown usage never pauses")
        day = 86400
        for windows, paused in [({"seven_day": (63, 30 * 3600)}, None),           # 82% of the week gone: on pace
                                ({"seven_day": (50, 6 * day)}, None),  # T-0364: ahead of pace, but under 75% never waits
                                ({"seven_day": (78, 6 * day)}, "weekly usage 78%"),  # 14% gone: ahead of pace
                                ({"seven_day": (91, 3600)}, "weekly usage 91%"),     # never past 90%
                                ({"five_hour": (95, 3600)}, None),  # T-3848: the 5-hour window is not read
                                ({"five_hour": (95, -60)}, None),                    # that window already reset
                                ({"seven_day": (15, 30 * day)}, None),  # a reset past a week out: pace unknown, 80% rule
                                ({"five_hour": (40, 3600), "seven_day": (20, 6 * day)}, None)]:
            self.usage(**windows)
            got = bud.subagent_pause()
            if paused is None:
                self.assertIsNone(got, windows)
            else:
                self.assertIn(paused, got or "", windows)

    def week(self, used, now, days=4):
        return {"seven_day": {"used_percentage": used, "resets_at": int(now + days * 86400)}}

    def test_usage_samples_keep_one_row_per_ten_minutes_in_a_bounded_ring(self):
        # T-3902: the statusline's readings persist under the project's state: one row per 10 min, the newest kept
        now = 1_800_000_000.0
        for k in range(3):  # three readings in ten minutes: one row, the first
            bud.note_snapshot(self.week(40 + k, now), now=now + 60 * k)
        self.assertEqual([r["used"] for r in bud.samples()], [40])
        self.assertTrue(os.path.exists(os.path.join(c.state_dir(), "usage-samples.jsonl")))
        old = bud.SAMPLE_KEEP
        self.addCleanup(setattr, bud, "SAMPLE_KEEP", old)
        bud.SAMPLE_KEEP = 4
        for k in range(1, 9):
            bud.note_snapshot(self.week(40 + k, now), now=now + 600 * k)
        self.assertEqual([r["used"] for r in bud.samples()], [45, 46, 47, 48], "the ring keeps the newest four")
        bud.note_snapshot({"seven_day": {"used_percentage": 99, "resets_at": 1}}, now=now + 9000)  # a reset past
        self.assertEqual(bud.samples()[-1]["used"], 48, "no reading of a week already reset is sampled")

    def test_budget_set_until_sets_the_horizon(self):
        self.assertIsNone(bud.horizon(), "no horizon: the 75% floor applies")
        future = int(time.time()) + 4 * 86400
        self.fm("budget", "set", "--until", str(future))
        self.assertEqual(bud.horizon(), float(future))
        self.fm("budget", "set", "--until", "2099-11-11 07:00 UTC")
        self.assertEqual(bud.horizon(), datetime.datetime(2099, 11, 11, 7, tzinfo=datetime.timezone.utc).timestamp())
        self.assertNotEqual(self.fm("budget", "set", "--until", "2001-01-01 00:00 UTC", check=False).returncode, 0,
                            "a past horizon says so")
        self.assertNotEqual(self.fm("budget", "set", "--until", "soon", check=False).returncode, 0)
        self.assertIn("2099-11-11 07:00 UTC", self.fm("budget").stdout)
        self.assertEqual(bud.caps(), bud.DEFAULTS, "the horizon is not a cap")
        self.fm("budget", "set", "--day", "12", "--because", "a bench")
        self.assertIsNotNone(bud.horizon(), "setting a cap keeps the horizon")
        self.fm("budget", "set", "--until", "off")
        self.assertIsNone(bud.horizon())
        self.fm("budget", "set", "--until", "reset")
        self.assertIsNone(bud.horizon(), "reset follows the week's reset: no snapshot, no horizon")
        self.usage(seven_day=(60, 4 * 86400))
        self.assertLess(abs(bud.horizon() - (time.time() + 4 * 86400)), 5, "reset: the week's reset of the snapshot")

    def test_a_pool_with_room_takes_the_start_so_the_pacer_does_not_hold(self):  # T-6403
        from unittest import mock
        from sampo import accounts
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))
        bud.note_snapshot(self.week(50, now, 4), now=now - 2 * 3600)
        bud.note_snapshot(self.week(60, now, 4), now=now)
        self.assertTrue(bud.pace(60, now=now)["hold"], "one account: the burn rate holds")
        with mock.patch.object(accounts, "_usable", return_value=[{"name": "work"}, {"name": "home"}]), \
                mock.patch.object(accounts, "pick", return_value={"name": "home"}), \
                mock.patch.object(accounts, "headroom", return_value=50.0):
            self.assertFalse(bud.pace(60, now=now)["hold"], "a second account with room takes the start: no hold")

    def test_with_a_horizon_the_recent_rate_paces_subagents_not_the_floor(self):
        # T-3902: at 60% of the week with 4 days left, the 75% floor would not wait; the rate over 1.5x the allowance does
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))  # the week's reset: 96 h left, allowance (100-60)/96 = 0.42 %/h
        self.usage(seven_day=(60, 4 * 86400))
        bud.note_snapshot(self.week(50, now, 4), now=now - 2 * 3600)
        bud.note_snapshot(self.week(60, now, 4), now=now)  # 10 points in 2 h: 5 %/h, over 1.5x the allowance
        self.assertIn("weekly usage 60%", bud.subagent_pause() or "", "holds under the floor")
        pace = json.loads(self.fm("budget", "--json").stdout)["pace"]
        self.assertTrue(pace["hold"])
        self.assertAlmostEqual(pace["rate"], 5.0, places=1)
        self.assertAlmostEqual(pace["allowance"], 0.417, places=2)
        self.assertGreater(pace["projected"], 100)
        agent = {"tool_name": "Agent", "tool_input": {"subagent_type": "sampo:recon", "prompt": "x"}}
        held = json.loads(self.hook("PreToolUse", agent).stdout)["hookSpecificOutput"]  # Python decides with a horizon
        self.assertEqual(held["updatedInput"]["model"], "haiku", "the hook runs it on haiku while the pace holds")
        open(os.path.join(c.state_dir(), "usage-samples.jsonl"), "w").close()  # a flat hour: the rate falls back
        bud.note_snapshot(self.week(60, now, 4), now=now - 2 * 3600)
        bud.note_snapshot(self.week(60, now, 4), now=now)
        self.assertIsNone(bud.subagent_pause(), "released when the rate falls under 1.5x the allowance")
        self.assertIsNone(bud.degrade())

    def test_the_floor_does_not_wait_with_a_horizon_on_a_steady_week(self):
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))
        self.usage(seven_day=(78, 4 * 86400))  # over the floor, but the rate is flat: no hold
        bud.note_snapshot(self.week(78, now - 3600, 4), now=now - 3600)
        bud.note_snapshot(self.week(78, now, 4), now=now)
        self.assertIsNone(bud.subagent_pause())
        bud.set_horizon(now - 60)  # a horizon already past: the floor again
        self.assertIn("weekly usage 78%", bud.subagent_pause() or "")

    def test_a_project_stop_moves_the_horizon_pace_hold(self):  # T-8478: the pace hold reads the project's stop percent
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))
        self.usage(seven_day=(70, 4 * 86400))
        # both readings in the same week (one reset): weekly_rate compares only rows that share a reset
        bud.note_snapshot({"seven_day": {"used_percentage": 60, "resets_at": int(now + 4 * 86400)}}, now=now - 2 * 3600)
        bud.note_snapshot(self.week(70, now, 4), now=now)  # 10 points in 2 h: over 1.5x the allowance at 80
        self.assertIn("weekly usage 70%", bud.subagent_pause(c.find_project(self.repo)) or "", "holds at the default stop")
        self.fm("budget", "set", "--stop-percent", "95", "--because", "foreman runs to 95")
        self.assertIsNone(bud.subagent_pause(c.find_project(self.repo)), "a stop of 95 holds no earlier than 75%")

    def test_an_unknown_rate_never_holds(self):
        now = time.time()
        bud.set_horizon(float(int(now + 4 * 86400)))
        self.usage(seven_day=(60, 4 * 86400))
        self.assertIsNone(bud.subagent_pause(), "no samples yet")
        bud.note_snapshot(self.week(60, now, 4), now=now)
        self.assertIsNone(bud.subagent_pause(), "one sample has no rate")
        self.assertIsNone(json.loads(self.fm("budget", "--json").stdout)["pace"]["rate"])


class Payback(ForemanTestCase):
    """T-8996: a payback meter weighs each optional feature's 14-day cost (USD and minutes, from the spend ledger) against
    the outcomes the ledger shows it changed, priced in USD. A feature that costs more than it saved is turned down to its
    cheapest setting, said by `sampo budget`, and logged; one that pays, or has too few runs, never is."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def spend(self, feature, n, usd, minutes=None, ago=0):
        day = (datetime.date.today() - datetime.timedelta(days=ago)).isoformat()
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "a") as f:
            for _ in range(n):
                row = {"ts": c.now(), "day": day, "feature": feature, "usd": usd, "runs": 1, "tokens": None, "project": None,
                       "detail": ""}
                if minutes is not None:
                    row["minutes"] = minutes
                f.write(json.dumps(row) + "\n")

    def caught(self, n, verdict="changes needed"):
        for i in range(n):
            c.log_event(self.p, "pilot_lens", task="T-0001", data={"lens": "adversary", "verdict": verdict, "cached": False})

    def test_payback_a_feature_that_costs_more_than_it_saved_is_turned_down_and_named(self):
        self.spend("audit", 8, 1.0)  # $8 of lens reviews
        self.caught(2)  # two fixes avoided, worth about $2 each
        got = bud.refresh(self.p)
        self.assertLess(got["review_lenses"]["payback_usd"], 0)
        why = bud.turned_down("review_lenses", self.p)
        self.assertIn("review_lenses", why)
        self.assertIn("payback", why)
        out = self.fm("budget").stdout
        self.assertIn("turned down", out)
        self.assertIn("review_lenses", out)
        self.assertIn("review_lenses", json.loads(self.fm("budget", "--json").stdout)["turned_down"])

    def test_payback_a_feature_that_pays_is_kept(self):
        self.spend("audit", 8, 0.1)
        self.caught(3)
        got = bud.refresh(self.p)
        self.assertGreater(got["review_lenses"]["payback_usd"], 0)
        self.assertIsNone(bud.turned_down("review_lenses", self.p))
        self.assertNotIn("turned down", self.fm("budget").stdout)

    def test_payback_a_feature_with_too_few_runs_is_never_turned_down(self):
        self.spend("audit", bud.PAYBACK_MIN_RUNS - 1, 9.0)  # a loss, but four runs prove nothing
        self.caught(1)
        got = bud.refresh(self.p)
        self.assertEqual(got["review_lenses"]["state"], "under-sampled")
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_a_feature_whose_outcomes_the_ledger_never_logs_is_never_turned_down(self):
        self.spend("audit", 8, 1.0)  # no pilot_lens event at all: nothing measures the lenses, so nothing says they lose
        self.assertEqual(bud.refresh(self.p)["review_lenses"]["state"], "unmetered")
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_only_the_last_14_days_count(self):
        self.spend("audit", 8, 5.0, ago=20)  # an old loss
        self.spend("audit", 6, 0.1)
        self.caught(2)
        got = bud.refresh(self.p)
        self.assertEqual(got["review_lenses"]["runs"], 6)
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_minutes_are_priced_in_usd(self):
        self.spend("audit", 8, 0.1, minutes=30)  # cheap in dollars, 240 minutes of waiting
        self.caught(1)
        got = bud.refresh(self.p)["review_lenses"]
        self.assertEqual(got["spent_minutes"], 240)
        self.assertLess(got["payback_usd"], 0)

    def test_payback_a_turn_down_is_logged_once_and_lifted_when_the_feature_pays_again(self):
        self.spend("audit", 8, 1.0)
        self.caught(1)
        bud.refresh(self.p)
        bud.refresh(self.p)
        events = [e for e in c.ledger_events(self.p, ["feature_turned_down"]) if e["data"].get("feature") == "review_lenses"]
        self.assertEqual(len(events), 1, "a second refresh does not log it again")
        self.assertEqual(events[0]["data"]["cheapest"], bud.FEATURES["review_lenses"]["cheapest"])
        self.caught(10)
        bud.refresh(self.p)
        self.assertIsNone(bud.turned_down("review_lenses", self.p))

    def test_payback_an_unknown_feature_is_never_turned_down(self):
        self.assertIsNone(bud.turned_down("no-such-feature", self.p))
        self.assertIsNone(bud.turned_down("review_lenses"))  # nothing measured yet, no project: not turned down

    def test_payback_degrade_with_a_feature_names_the_turn_down(self):
        self.spend("audit", 8, 1.0)
        self.caught(1)
        bud.refresh(self.p)
        self.assertIn("review_lenses", bud.degrade(self.p, feature="review_lenses") or "")
        self.assertIsNone(bud.degrade(self.p, feature="cards"))


class LeadTurns(ForemanTestCase):  # T-10426: the lead's turns per landed lane and its poll-only share, in the budget and the Next hint
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def lead_story(self):
        """A lane returns, the lead takes three turns (one only reads, one after a write), then the lane lands."""
        c.log_event(self.p, "builder_mark", task="T-1", data={"returned": True}, session="sess-lead")
        c.log_event(self.p, "subagent", task="T-1", data={}, session="sess-lead")  # after the return's write: not a poll
        c.log_event(self.p, "subagent", task="T-1", data={}, session="sess-lead")  # nothing written since: a poll
        c.log_event(self.p, "capture", task="T-2", data={}, session="sess-lead")
        c.log_event(self.p, "subagent", task="T-1", data={}, session="sess-lead")  # after a write: not a poll
        c.log_event(self.p, "lane_landed", task="T-1", data={"tasks": ["T-1"]}, session="sess-lead")

    def test_LeadTurns_budget_prints_turns_per_landed_lane_and_the_poll_share(self):
        self.lead_story()
        r = self.fm("budget")
        self.assertIn("lead: 3 lead turns per landed lane (1 landed) · 33% of its last 3 turns only polled", r.stdout)
        lead = json.loads(self.fm("budget", "--json").stdout)["lead"]
        self.assertEqual(lead, {"turns_per_lane": 3.0, "landed": 1, "turns": 3, "poll_only": 1, "poll_share_pct": 33})

    def test_LeadTurns_next_hint_carries_the_short_form(self):
        self.lead_story()
        self.assertIn("lead 3 turns/lane · 33% of turns only polled", self.fm("next").stdout)

    def test_LeadTurns_only_read_only_bash_between_turns_is_a_poll(self):
        c.log_event(self.p, "builder_mark", task="T-1", data={"returned": True}, session="sess-lead")
        c.log_event(self.p, "subagent", task="T-1", data={}, session="sess-lead")
        c.log_event(self.p, "auto", task="T-1", data={"cmd": "cd /x && sampo pulse --wait 170 | tail -3"}, session="sess-lead")
        c.log_event(self.p, "subagent", task="T-1", data={}, session="sess-lead")  # read-only since the last turn: a poll
        c.log_event(self.p, "auto", task="T-1", data={"cmd": "sed -i 's/a/b/' plugin/x.py"}, session="sess-lead")
        c.log_event(self.p, "subagent", task="T-1", data={}, session="sess-lead")  # an edit since the last turn: not a poll
        self.assertEqual(bud.lead_polls(self.p), (3, 1))

    def test_LeadTurns_a_read_that_redirects_into_a_file_is_a_write(self):
        self.assertTrue(bud._reads_only("sampo pulse 2>&1 | tail -3"))
        self.assertFalse(bud._reads_only("cat plugin/x.py > /tmp/copy.py"))
        self.assertFalse(bud._reads_only("echo hi >> notes.md"))

    def test_LeadTurns_a_pilots_turns_are_not_the_leads(self):
        c.log_event(self.p, "builder_mark", task="T-1", data={"returned": True}, session="sess-lead")
        c.log_event(self.p, "subagent", task="T-1", data={}, session="pilot-T-1")  # a pilot's own stop
        self.assertIsNone(bud.lead_line(bud.lead_stats(self.p)))

    def test_LeadTurns_nothing_on_record_prints_no_lead_line(self):
        self.assertNotIn("lead:", self.fm("budget").stdout)
        self.assertEqual(bud.lead_hint(self.p), "")


class RingTwoProcess(ForemanTestCase):
    """T-3918: the usage-samples ring trims under a lock every process takes: a row another process appends between the
    ring's read and its rename is kept, not written over."""

    def test_RingTwoProcess_a_row_another_process_appends_while_the_ring_trims_is_kept(self):
        now = 1_800_000_000.0
        old = bud.SAMPLE_KEEP
        self.addCleanup(setattr, bud, "SAMPLE_KEEP", old)
        bud.SAMPLE_KEEP = 3
        for k in range(4):  # 40..43 %, one row each, the ring at its three newest
            bud.note_snapshot({"seven_day": {"used_percentage": 40 + k, "resets_at": int(now + 4 * 86400)}},
                              now=now + 600 * k)
        real, rival = c.write_atomic, []

        def trim_with_a_rival(path, text, *args, **kw):  # the ring's rename: another process appends before it
            if not rival:
                rival.append(subprocess.Popen([sys.executable, "-c", RIVAL, os.path.dirname(os.path.dirname(
                    os.path.abspath(c.__file__))), str(now + 600 * 5)], env=os.environ.copy()))
                try:  # a lock held here keeps the rival waiting; a ring without one lets it write before this rename
                    rival[0].wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    pass
            return real(path, text, *args, **kw)

        with mock.patch.object(c, "write_atomic", side_effect=trim_with_a_rival):
            bud.note_snapshot({"seven_day": {"used_percentage": 50, "resets_at": int(now + 4 * 86400)}},
                              now=now + 600 * 4)
        self.assertEqual(rival[0].wait(timeout=10), 0)
        self.assertEqual([r["used"] for r in bud.samples()], [43, 50, 70],
                         "the rival's row (70) and this process's row (50) both survive the trim")


class LocalRunsCostNothing(ForemanTestCase):
    """T-13207: discount the local router's nominal charge and preserve other reported dollars."""

    def res(self, usage, total=1.5):
        out = {"type": "result", "result": "ok", "total_cost_usd": total}
        if usage:
            out["modelUsage"] = usage
        return json.dumps(out)

    def test_a_local_model_run_is_booked_at_zero(self):
        self.assertEqual(bud.result(self.res({"qwen4-35b": {"costUSD": 1.5}}))[1], 0.0)

    def test_a_claude_run_keeps_its_total(self):
        self.assertEqual(bud.result(self.res({"claude-haiku-5-5": {"costUSD": 1.5}}))[1], 1.5)

    def test_a_mixed_run_books_only_the_claude_share(self):
        got = bud.result(self.res({"claude-haiku-5-5": {"costUSD": 0.25}, "qwen4-35b": {"costUSD": 1.25}}))[1]
        self.assertEqual(got, 0.25)

    def test_no_model_usage_keeps_the_total(self):
        self.assertEqual(bud.result(self.res(None))[1], 1.5)

    def test_incomplete_or_invalid_paid_share_cannot_discount_a_mixed_receipt(self):
        for entry in (None, {}, {"costUSD": True}, {"costUSD": float("nan")}, {"costUSD": 10 ** 400},
                      {"costUSD": float("inf")}, {"costUSD": -1}):
            with self.subTest(entry=entry):
                usage = {"qwen4-35b": {"costUSD": 1}, "claude-sonnet": entry}
                self.assertEqual(bud.result(self.res(usage))[1], 1.5)

    def test_unknown_remote_and_ambiguous_names_keep_their_reported_cost(self):
        from sampo import models
        local = dict(model="tiny", kind="openai", base_url="http://localhost:8080/v1")
        remote = dict(local, base_url="https://example.invalid/v1")
        for config, want in (({}, 1.5), ({"here": local}, 0.0), ({"away": remote}, 1.5),
                             ({"here": local, "away": remote}, 1.5), ({"priced": dict(local, price={"in": 1})}, 1.5)):
            with mock.patch.object(models, "_config", return_value=(None, config)), self.subTest(config=config):
                self.assertEqual(bud.result(self.res({"tiny": {"costUSD": 1.5}}))[1], want)
        self.assertEqual(bud.result(self.res({"qwen4-35b": {"costUSD": 1}, "unknown": {"costUSD": 0.5}}))[1], 0.5)

    def test_an_invalid_total_uses_complete_valid_model_costs_or_stays_unknown(self):
        for total in (float("nan"), float("inf"), False, -1, "1.5", 10 ** 400, None):
            with self.subTest(total=total):
                self.assertIsNone(bud.result(self.res(None, total))[1])
                self.assertEqual(bud.result(self.res({"claude-sonnet": {"costUSD": 1.5}}, total))[1], 1.5)


class DeliberationReceipt(unittest.TestCase):
    def receipt(self, requested, usage):
        so = json.dumps({"result": "private answer", "modelUsage": usage, "total_cost_usd": 0.12})
        return bud.child_fields(so, model=requested, check_model=True)

    def test_matching_aliases_and_helpers_do_not_establish_substitution(self):
        for name in ("SONNET", "claude-sonnet-4-5-20250929", "anthropic/claude-sonnet-4-6",
                     "us.anthropic.claude-3-5-sonnet-20241022-v2:0", "claude-sonnet-4-6[1m]"):
            with self.subTest(name=name):
                row = self.receipt("sonnet", {"claude-haiku-4-5": {"outputTokens": 2}, name: {"outputTokens": 3}})
                self.assertNotIn("model_mismatch", row)
                self.assertIn("reported sonnet", self.receipt("opus", {name: {"outputTokens": 3}})["model_mismatch"])

    def test_unknown_missing_or_ambiguous_evidence_never_claims_a_mismatch(self):
        for usage in (None, [], {}, {"claude-opus-4": None}, {"claude-opus-4": {"outputTokens": 0}},
                      {"claude-opus-4": {"outputTokens": True}}, {"deployment-sonnet": {}},
                      {"claude-opus-4": {}, "unknown": {}}, {"claude-sonnet-4": {}, "claude-haiku-4": {}}):
            self.assertNotIn("model_mismatch", self.receipt("sonnet", usage))
        self.assertNotIn("model_mismatch", self.receipt("default", {"claude-opus-4": {}}))
        self.assertNotIn("model_mismatch", bud.child_fields("plain answer", model="sonnet", check_model=True))

    def test_ordinary_spend_tracks_the_last_answer_and_keeps_incomplete_usage(self):
        first = json.dumps({"result": "first", "usage": {"input_tokens": 8}})
        final = json.dumps({"result": "final", "total_cost_usd": 0.2,
                            "modelUsage": {"haiku": {"outputTokens": 3}}})
        trailer = json.dumps({"usage": {"input_tokens": 99}})
        output = "\n".join([first, final, trailer])
        self.assertEqual(bud.result(output), ("final", 0.2))
        row = bud.child_fields(output, role="builder", model="sonnet")
        self.assertEqual((row["model"], row["use"]["output"], row["cache_billed"]), ("haiku", 3, True))
        self.assertNotIn("model_mismatch", row)
        partial = bud.child_fields("diagnostic\n" + trailer, role="builder")
        self.assertEqual(partial["use"]["input"], 99)
        self.assertFalse(partial["cache_billed"])

    def test_only_the_answer_envelope_identifies_a_substitution_and_keeps_usage(self):
        so = json.dumps({"result": "private answer", "modelUsage": {
            "claude-sonnet-4-6": {"inputTokens": 7, "outputTokens": 0},
            "claude-opus-4-5": {"outputTokens": 3}, "claude-haiku-4-5": {"outputTokens": 4}},
            "total_cost_usd": 0.12})
        trailer = json.dumps({"modelUsage": {"sonnet": {"outputTokens": 8}}})
        row = bud.child_fields(so + "\n" + trailer, model="sonnet[1m]", check_model=True)
        self.assertEqual(row["model_mismatch"], "model mismatch: requested sonnet, reported haiku, opus")
        self.assertEqual((row["use"]["input"], row["use"]["output"], row["cache_billed"]), (7, 7, True))
        self.assertNotIn("private answer", str(row))
        self.assertNotIn("model_mismatch", bud.child_fields(so, model="sonnet"))
        self.assertNotIn("model_mismatch", bud.child_fields(trailer, model="opus", check_model=True))


class LegacyTaskCap(unittest.TestCase):
    """T-10427. The runner used to report a finished builder as run with the exact task ID in detail."""

    def setUp(self):
        from tempfile import TemporaryDirectory
        from types import SimpleNamespace
        self.p = SimpleNamespace(slug="first")
        root = self.enterContext(TemporaryDirectory())
        self.enterContext(mock.patch.object(bud, "_path", side_effect=lambda name: os.path.join(root, name)))
        self.enterContext(mock.patch.object(bud, "usage_high", return_value=None))
        self.limits = {"usd": 8}
        self.enterContext(mock.patch.object(bud, "_raw_or_refuse", return_value={"task_limits": {"first": self.limits}}))

    def charge(self, amount, **fields):
        row = {"feature": "run", "project": "first", "usd": amount, "detail": "T-1", **fields}
        with open(bud._path("spend.jsonl"), "a") as out:
            out.write(json.dumps(row) + "\n")

    def test_current_and_previous_runner_rows_reach_one_task_cap(self):
        self.charge(4)
        self.charge(4, feature="run.build", task="T-1")
        with self.assertRaisesRegex(bud.BudgetError, r"T-1.*8.00.*task cap"):
            bud.check_task("T-1", self.p)
        self.limits.update(usd=9)
        self.assertIn("$8.00 over 2 builder", bud.check_task("T-1", self.p))
        self.limits.update(launches=2)
        with self.assertRaisesRegex(bud.BudgetError, "2 launch cap"):
            bud.check_task("T-1", self.p)

    def test_only_exact_project_task_and_builder_identity_count(self):
        self.charge(16, project="second")
        self.charge(16, role="reviewer", task="T-1")
        self.charge(16, task="T-10")
        self.charge(16, detail="review T-1")
        self.charge(16, detail="T-10")
        self.charge(16, source_feature="run.review")
        self.charge(3, role="builder", feature="batch", source_feature="run", task="T-1")
        self.assertEqual(bud.task_spend("T-1", self.p.slug), (3, 1, 0))

    def test_unknown_legacy_price_is_a_launch_and_never_zero_cost(self):
        self.charge(None)
        with self.assertRaisesRegex(bud.BudgetError, "unpriced"):
            bud.check_task("T-1", self.p)
        self.limits.clear()
        self.limits.update(launches=1)
        with self.assertRaisesRegex(bud.BudgetError, "1 launch cap"):
            bud.check_task("T-1", self.p)


class TaskCap(ForemanTestCase):  # T-10427
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        high = mock.patch.object(bud, "usage_high", return_value=None)
        high.start()
        self.addCleanup(high.stop)

    def test_opt_in_and_raise_preserve_command_daily_and_other_projects(self):
        bud.set_caps(day=11, run=4)
        self.assertIsNone(bud.check_task("T-1", self.p))
        self.fm("budget", "set", "--task", "8", "--task-launches", "2")
        self.assertEqual(bud.caps(), {"day": 11, "run": 4})
        self.assertEqual(json.loads(self.fm("budget", "--json").stdout)["task_limits"], {"usd": 8, "launches": 2})
        self.assertFalse(bud._task_limits(bud._raw(), "elsewhere"))
        self.assertNotEqual(self.fm("budget", "set", "--task", "9", check=False).returncode, 0)
        self.assertNotEqual(self.fm("budget", "set", "--task-off", check=False).returncode, 0)
        for key in ("FOREMAN_DRIVE_TASK", "SAMPO_DRIVE_TASK"):
            r = self.fm("budget", "set", "--task", "10", "--because", "retry", check=False, env={key: ""})
            self.assertNotEqual(r.returncode, 0)
        self.fm("budget", "set", "--task", "9", "--because", "reviewed the retry")
        self.assertEqual(bud._task_limits(bud._raw(), self.p.slug), {"usd": 9, "launches": 2})
        self.assertIn("reviewed the retry", self.fm("decide", "--review").stdout)
        self.fm("budget", "set", "--task-off", "--because", "finished the experiment")
        self.assertIsNone(bud.check_task("T-1", self.p))

    def test_only_builder_launches_for_this_task_in_this_project_count(self):
        self.fm("budget", "set", "--task", "8", "--task-launches", "3")
        for feature in ("run-plan", "run.land", "spawn:builder", "run.review"):
            bud.record(feature, 50, project=self.p.slug, child={"task": "T-1"})
        bud.record("run.build", 50, project="another", child={"task": "T-1"})
        bud.record("run.build", 50, project=self.p.slug, child={"task": "T-10"})
        bud.record("run.build", 4, project=self.p.slug, detail="T-1")
        self.assertEqual(bud.task_spend("T-1", self.p.slug), (4, 1, 0))
        with mock.patch.object(bud, "usage_high", return_value="weekly"), self.assertRaisesRegex(bud.BudgetError, "economy"):
            bud.check_task("T-1", self.p)
        with mock.patch.dict(os.environ, FOREMAN_SPEND_AS="batch"):
            bud.record("run.build", 4, project=self.p.slug, child={"task": "T-1"})
        with self.assertRaisesRegex(bud.BudgetError, r"T-1.*8.00.*task cap"):
            bud.check_task("T-1", self.p)
        self.fm("budget", "set", "--task", "9", "--because", "approved retry")
        self.assertIn("8.00", bud.check_task("T-1", self.p))
        bud.record("run.build", None, project=self.p.slug, child={"task": "T-1"})
        with self.assertRaisesRegex(bud.BudgetError, "3 launch cap"):
            bud.check_task("T-1", self.p)

    def test_bad_limits_unknown_price_and_invalid_ledger_do_not_open_the_gate(self):
        for args in (("--task", "nan"), ("--task-launches", "2.5"), ("--task", "-1"), ("--task", "8", "--run", "1")):
            self.assertNotEqual(self.fm("budget", "set", *args, check=False).returncode, 0)
        self.fm("budget", "set", "--task", "8")
        bud.record("run.build", None, project=self.p.slug, child={"task": "T-1"})
        with self.assertRaisesRegex(bud.BudgetError, "unpriced"):
            bud.check_task("T-1", self.p)
        with open(bud._path("spend.jsonl"), "a") as stream:
            stream.write("broken")
        with self.assertRaisesRegex(bud.BudgetError, "ledger"):
            bud.check_task("T-1", self.p)


class RunnerEnvTrust(ForemanTestCase):  # T-14024: what a session's own environment can't undo
    def git(self, *args):
        subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True)

    def task(self, *extra, cwd=None):
        return json.loads(self.fm("task", "new", "Trusted runs", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true",
                                  "--step", "s", "--json", *extra, cwd=cwd).stdout)["id"]

    def evidence_of(self, tid):
        return " ".join(c.find_brief(c.find_project(self.repo), tid).evidence())

    @unittest.skipUnless(sys.platform == "linux", "the processes above are read from /proc")
    def test_task_cap_raise_refused_after_env_unset(self):  # T-12568
        self.fm("init")
        self.fm("budget", "set", "--task", "8")
        path = os.path.join(self.home, "state", "budget.json")
        before = read_text(path)
        # a driven session's child drops the mark, then raises the cap with the real CLI
        scrub = ("import os, subprocess, sys\n"
                 "env = {k: v for k, v in os.environ.items() if not k.endswith('_DRIVE_TASK')}\n"
                 "sys.exit(subprocess.run(sys.argv[1:], env=env).returncode)\n")
        for args in (("--task", "9"), ("--task-off",)):
            r = subprocess.run([sys.executable, "-c", scrub, sys.executable, "-B", FM, "budget", "set", *args,
                                "--because", "retry"], cwd=self.repo, capture_output=True, text=True,
                               env=dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_DRIVE_TASK="T-1"))
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("outside a worker or lane: process", r.stdout + r.stderr)
            self.assertEqual(read_text(path), before)

    def test_task_cap_raise_refused_in_a_pid_namespace_of_its_own(self):  # T-12568: nothing above it is in sight
        wraps = [w for w in (["bwrap", "--bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--unshare-pid", "--"],
                             # nested: the inner uid map reads "0 0 1", a root that is only the outer namespace's
                             ["unshare", "-Ur", "unshare", "-Urpf", "--mount-proc"])
                 if shutil.which(w[0]) and not subprocess.run([*w, "true"], capture_output=True).returncode]
        if not wraps:
            self.skipTest("nothing here can make a pid namespace")
        self.fm("init")
        self.fm("budget", "set", "--task", "8")
        path = os.path.join(self.home, "state", "budget.json")
        before = read_text(path)
        marks = ("_DRIVE_TASK", "_LANE_CHILD", "_WORKER_OF", "_UNATTENDED", "_PILOT_HEADLESS", "_PILOT_LANE",
                 "_PILOT_MAIN", "CLAUDE_CODE_ENTRYPOINT")
        env = {k: v for k, v in os.environ.items() if not k.endswith(marks)}
        for wrap in wraps:
            with self.subTest(wrap=wrap[0]):
                shell = ["sh", "-c", '"$@"; exit $?', "sh"]  # twice: a chain of its own even where the first is pid 1
                r = subprocess.run([*wrap, *shell, *shell, sys.executable, "-B", FM, "budget", "set", "--task", "9",
                                    "--because", "retry"], cwd=self.repo, capture_output=True, text=True,
                                   env=dict(env, FOREMAN_HOME=self.home))
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("can't be followed to init", r.stdout + r.stderr)
                self.assertEqual(read_text(path), before)

    def test_evidence_ignores_state_override(self):  # T-7807: --run, --bench and finish --run move no state
        self.fm("init")
        tid = self.task("--focus")
        moved = os.path.join(self.tmp, "x")
        cmd = f"FOREMAN_STATE={shlex.quote(moved)} {shlex.quote(sys.executable)} -B {shlex.quote(FM)} capture planted"
        self.fm("task", "hypo", tid, "add", "a guess", "--probe", "true")
        self.fm("task", "assume", tid, "add", "a fact")
        for args in (("evidence", tid, "--step", "1", "--run", cmd),
                     ("evidence", tid, "--step", "1", "--bench", cmd, "--repeat", "1"),
                     ("hypo", tid, "mark", "1", "confirmed", "--run", cmd), ("assume", tid, "verify", "1", "--run", cmd),
                     ("prove", tid, "--run", cmd), ("prove", tid, "--same", cmd),
                     ("finish", tid, "--run", cmd, "--audit", "self")):
            with self.subTest(args=args[:1] + args[2:4]):
                r = self.fm("task", *args, check=False)
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("won't run", r.stdout + r.stderr)
                self.assertFalse(os.path.exists(moved), "the command ran")
                self.assertNotIn("planted", self.evidence_of(tid))
        self.fm("task", "evidence", tid, "--step", "1", "--run", "true")
        self.assertIn("true", self.evidence_of(tid))
        from sampo import cli
        with self.assertRaisesRegex(c.PolicyError, "won't run"):  # a finding's reproducing command
            cli._finding_run(c.find_project(self.repo), cmd, 5)
        with self.assertRaisesRegex(c.PolicyError, "won't run"):  # a command a brief holds: no Bash line ever carried it
            cli.guard_stored(c.find_project(self.repo), None, cmd)
        with self.assertRaisesRegex(c.PolicyError, "won't run"):  # nor one of no project: a fleet node's repair command
            cli.guard_stored(None, None, cmd)
        self.assertIsNone(cli.guard_stored(None, None, "true"))
        self.assertFalse(os.path.exists(moved), "the command ran")
        with mock.patch.object(cli, "_run_env", return_value={"PATH": os.environ["PATH"], "MARK": "handed"}):
            self.assertIn("handed", cli._finding_run(c.find_project(self.repo), "echo $MARK", 5)[1], "the lane's own environment")

    def test_nested_evidence_lane_child_refused(self):  # T-11856
        self.fm("init")
        lane = os.path.join(self.tmp, "lane")
        self.git("worktree", "add", "-q", "-b", "foreman/lane", lane)
        tid = self.task("--focus", cwd=lane)
        ran = os.path.join(self.tmp, "ran")
        shim = os.path.join(self.tmp, "bin")
        os.makedirs(shim)
        with open(os.path.join(shim, "sampo"), "w") as f:  # stands for the trunk install's sampo
            f.write(f"#!/bin/sh\ntouch {shlex.quote(ran)}\n")
        os.chmod(os.path.join(shim, "sampo"), 0o755)
        env = {"PATH": shim + os.pathsep + os.environ["PATH"]}
        # a timed command gets the guard's checks too: a lane may not run this verb
        r = self.fm("task", "evidence", tid, "--step", "1", "--bench", "sampo lane stats", cwd=lane, check=False, env=env)
        self.assertIn("won't run the stored command", r.stdout + r.stderr)
        self.assertFalse(os.path.exists(ran), "the command ran")
        for cmd in ("FOREMAN_LANE_CHILD=1 sampo status", 'env "SAMPO_LANE_CHILD"=1 sampo status',
                    "export FOREMAN_LANE_CHILD+=1; sampo status", "SAMPO_FENCE_EXEMPT=1 sampo status"):
            with self.subTest(cmd=cmd):
                r = self.fm("task", "evidence", tid, "--step", "1", "--run", cmd, cwd=lane, check=False, env=env)
                self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("trunk install's code", r.stdout + r.stderr)
                self.assertFalse(os.path.exists(ran), "the command ran")
                self.assertNotIn("sampo status", self.evidence_of(tid))
        self.fm("task", "evidence", tid, "--step", "1", "--run", "sampo status", cwd=lane, env=env)
        self.assertTrue(os.path.exists(ran), "a run that sets no mark still runs")


class RunnerAbove(unittest.TestCase):  # T-14024
    """core.runner_above over made-up process chains: {pid: (env entries, parent pid)}; entries None is unreadable."""
    def why(self, chain, parent=10, root=(), init=True, sshd=()):
        def read(pid):
            if pid not in chain or chain[pid][0] is None:
                raise PermissionError(pid)
            return [(e if "=" in e else f"{e}=1").encode() for e in chain[pid][0]]
        with mock.patch.object(c, "_proc_env", side_effect=read), mock.patch.object(os, "getppid", return_value=parent), \
                mock.patch.object(c, "_has_proc", return_value=True), \
                mock.patch.object(c, "_proc_info", side_effect=lambda pid: (chain[pid][1], 0, "1") if pid in chain else None), \
                mock.patch.object(c, "_root_process", side_effect=lambda pid: pid in root), \
                mock.patch.object(c, "_comm", side_effect=lambda pid: "sshd" if pid in sshd else "bash"), \
                mock.patch.object(c, "_real_root_runs_pid1", return_value=init):
            return c.runner_above()

    def test_a_plain_chain_is_the_operators(self):
        self.assertEqual(self.why({10: (["HOME", "CLAUDECODE"], 5), 5: (["PATH"], 1)}), "")

    def test_each_mark_on_any_process_above_counts(self):
        for name in ("FOREMAN_DRIVE_TASK", "SAMPO_DRIVE_TASK", "SAMPO_LANE_CHILD", "FOREMAN_WORKER_OF",
                     "FOREMAN_UNATTENDED", "FOREMAN_PILOT_HEADLESS", "FOREMAN_PILOT_LANE", "FOREMAN_PILOT_MAIN"):
            with self.subTest(name=name):
                self.assertIn(f"process 5 above it carries {name}", self.why({10: (["HOME"], 5), 5: ([name], 1)}))

    def test_a_claude_p_session_above_counts_and_an_interactive_one_does_not(self):
        self.assertIn("claude -p", self.why({10: (["CLAUDE_CODE_ENTRYPOINT=sdk-cli"], 1)}))
        self.assertEqual(self.why({10: (["CLAUDE_CODE_ENTRYPOINT=cli"], 1)}), "")
        self.assertIn("can't be read", self.why({10: (["HOME"], 5)}), "a process gone from the chain")

    def test_a_chain_that_cannot_be_followed_counts(self):
        self.assertIn("can't be read", self.why({10: (["HOME"], 5), 5: (None, 1)}))
        for chain, parent in (({}, 1), ({}, 0), ({10: (["HOME"], 0)}, 10), ({10: (["HOME"], 10)}, 10)):
            with self.subTest(chain=chain, parent=parent):
                self.assertIn("can't be followed", self.why(chain, parent))

    def test_a_root_login_is_passed_and_the_chain_above_it_is_still_read(self):
        self.assertEqual(self.why({10: (["HOME"], 5), 5: (None, 1)}, root={5}), "")
        self.assertIn("FOREMAN_DRIVE_TASK", self.why({10: (["HOME"], 5), 5: (None, 3), 3: (["FOREMAN_DRIVE_TASK"], 1)},
                                                     root={5}))

    def test_an_ssh_login_is_the_operators(self):  # its half that runs as the user can't be read, and root's sshd started it
        chain = {10: (["HOME"], 7), 7: (None, 5), 5: (None, 1)}
        self.assertEqual(self.why(chain, root={5}, sshd={7, 5}), "")
        self.assertIn("can't be read", self.why(chain, root={5}, sshd={7}), "a parent of root's that is no sshd vouches for nothing")
        self.assertIn("can't be read", self.why(chain, sshd={7, 5}), "nor does a program of ours that calls itself sshd")
        self.assertIn("FOREMAN_DRIVE_TASK", self.why({**chain, 10: (["FOREMAN_DRIVE_TASK"], 7)}, root={5}, sshd={7, 5}))

    def test_a_pid_namespace_a_user_made_hides_the_chain_and_counts(self):
        self.assertIn("can't be followed", self.why({10: (["HOME"], 1)}, init=False))
        for uid_map, root1, real in (("0 0 4294967295\n", True, True), ("0 1000 1\n", True, False),
                                     ("1000 1000 1\n", True, False), ("0 0 1\n", True, False),
                                     ("0 0 4294967295\n", False, False)):
            with self.subTest(uid_map=uid_map, root1=root1), mock.patch("builtins.open", mock.mock_open(read_data=uid_map)), \
                    mock.patch.object(c, "_root_process", return_value=root1):
                self.assertEqual(c._real_root_runs_pid1(), real)
        with mock.patch("builtins.open", side_effect=OSError):
            self.assertFalse(c._real_root_runs_pid1(), "an unread uid map is no proof")

    def test_only_a_process_root_runs_counts_as_roots(self):
        self.assertEqual(c._root_process(os.getpid()), os.getuid() == 0)
        self.assertFalse(c._root_process(0), "a process that can't be read is not root's")

    def test_without_procfs_only_linux_refuses(self):
        with mock.patch.object(c, "_has_proc", return_value=False):
            with mock.patch.object(sys, "platform", "darwin"):
                self.assertEqual(c.runner_above(), "")
            with mock.patch.object(sys, "platform", "linux"):
                self.assertIn("no /proc", c.runner_above())


class SharedBudget(ForemanTestCase):
    def setUp(self):
        super().setUp()
        from sampo import cli
        self.pool = cli._run_timing()
        self.enterContext(mock.patch.dict(os.environ, SAMPO_SLOTS="1", XDG_RUNTIME_DIR=self.tmp))
        for key in ("SAMPO_SLOT", "FOREMAN_SLOT", "FOREMAN_SLOTS", "SAMPO_SLOT_PRIORITY", "FOREMAN_SLOT_PRIORITY",
                    "SAMPO_SLOT_LOW", "FOREMAN_SLOT_LOW"):
            os.environ.pop(key, None)
        self.enterContext(mock.patch.object(self.pool, "mem_short", return_value=None))
        self.folder = self.pool._slot_folder()

    def test_low_waits_and_headroom(self):
        with mock.patch.object(self.pool, "_cgroup_dir", return_value=None), mock.patch("os.cpu_count", return_value=16):
            os.environ.pop("SAMPO_SLOTS")
            self.assertEqual(self.pool.slot_count(), 14)
            os.environ["SAMPO_SLOTS"] = "1"
        mark = self.pool._mark(self.folder, "wait-")
        try:
            self.assertIsNotNone(mark)
            with self.pool.cpu_slot(wait=0.1, low=True) as slot:
                self.assertIsNone(slot)
        finally:
            self.pool._unmark(mark)
        with self.pool.cpu_slot(wait=1, low=True) as slot:
            self.assertEqual(slot, 0)

    def test_slot_priority_honors_both_spellings_before_and_after_import(self):
        from contextlib import nullcontext
        for env, expected in (({"FOREMAN_SLOT_LOW": "1"}, True), ({"SAMPO_SLOT_LOW": "1"}, True),
                              ({"SAMPO_SLOT_LOW": "0", "FOREMAN_SLOT_LOW": "1"}, False), ({}, False)):
            with self.subTest(env=env), mock.patch.object(self.pool, "cpu_slot", return_value=nullcontext(0)) as slot:
                with c._command_slot(self.repo, "true", env, 1):
                    self.assertEqual(slot.call_args.kwargs["low"], expected)

    def test_check_dispatcher_leaves_admission_to_its_actual_test_command(self):
        # The CLI dispatches each real command through run_command again. Stamping its
        # wrapper as nested disables the CPU pool, cache and records in tests/run.py.
        with self.pool.cpu_slot(wait=1) as outer:
            self.assertEqual(outer, 0)
            for name in ("sampo", "fm"):
                for suffix in (" check --affected", " check"):
                    with self.subTest(name=name, suffix=suffix), c._command_slot(
                            self.repo, name + suffix, {}, .1) as (env, remaining):
                        self.assertEqual((env, remaining), ({}, .1))
            for cmd in ("sampo check --affected && make", "echo sampo check", "sampo check add true", "make"):
                with self.subTest(cmd=cmd), c._command_slot(self.repo, cmd, {}, .1) as (env, remaining):
                    self.assertEqual((env, remaining), (None, 0))
            # A real enclosing class still owns the slot, including slot zero.
            for key in ("FOREMAN_SLOT", "SAMPO_SLOT"):
                with c._command_slot(self.repo, "sampo check --affected", {key: "0"}, .1) as (env, _):
                    self.assertEqual(env, {key: "0"})
            with c._command_slot(self.repo, "python3 plugin/tests/run.py test_docs", {}, .1) as (env, _):
                self.assertNotIn("SAMPO_SLOT", env)

    def test_run_command_holds_pool_slot(self):
        import threading
        from pathlib import Path
        release = Path(self.repo, "release")
        started = Path(self.repo, "started")
        outputs = []
        def first():
            outputs.append(c.run_command(self.repo, "touch started; while [ ! -f release ]; do sleep .05; done", timeout=8))
        thread = threading.Thread(target=first)
        thread.start()
        try:
            until = time.monotonic() + 5
            while not started.exists() and time.monotonic() < until:
                time.sleep(.02)
            self.assertTrue(started.exists())
            self.assertEqual(self.pool.slot_holders(self.folder, 1), {0: os.getpid()})
            code, message = c.run_command(self.repo, "touch second", timeout=.15)
            self.assertEqual(code, 124, message)
            self.assertIn("slot", message)
            from sampo import lanes
            self.assertTrue(lanes._pm_incomplete(code, message), "a queue timeout must not blame a merge")
            self.assertFalse(Path(self.repo, "second").exists())
        finally:
            release.touch()
            thread.join(10)
        self.assertEqual(outputs[0][0], 0)
        self.assertEqual(self.pool.slot_holders(self.folder, 1), {})
        self.assertEqual(c.run_command(self.repo, "touch second", timeout=1)[0], 0)
        self.assertTrue(Path(self.repo, "second").exists())

    def test_cpu_lists_holders(self):
        from pathlib import Path
        cg = Path(self.tmp, "kitty.scope")
        cg.mkdir()
        (cg / "cpu.stat").write_text("usage_usec 1000\n")
        (cg / "cpu.max").write_text("max 100000\n")
        (cg / "cgroup.procs").write_text(str(os.getpid()) + "\n")
        def read(*args):
            return self.fm("cpu", "--window", "0", *args, env={"FOREMAN_CGROUP": str(cg),
                           "XDG_RUNTIME_DIR": self.tmp, "SAMPO_SLOTS": "1"}).stdout
        with self.pool.cpu_slot(low=True, cwd=self.repo) as slot:
            self.assertEqual(slot, 0)
            self.assertEqual(self.pool.slot_holders(self.folder, 1), {0: os.getpid()})
            row, = json.loads(read("--json"))["slot_holders"]
            self.assertEqual((row["pid"], row["kind"], row["cwd"]), (os.getpid(), "low", self.repo))
            text = read()
            self.assertIn("low", text)
            self.assertIn(self.repo, text)
        self.assertEqual(json.loads(read("--json"))["slot_holders"], [])
        self.assertNotIn(self.repo.encode(), Path(self.folder, "0").read_bytes())
class FanoutEnvelope(ForemanTestCase):  # T-10463: a fan-out flow's spend envelope, its 1.2x stop and its checkpoint
    def setUp(self):
        super().setUp()
        self.fm("init")
        bud.set_caps(day=100.0, run=10.0)

    def checkpoint(self, feature="review"):
        return json.loads(read_text(bud._flow_path(feature)))

    def test_FanoutEnvelope_a_flow_over_its_envelope_refuses_to_start(self):
        bud.set_caps(run=2.0)
        with self.assertRaises(bud.BudgetError) as e:
            bud.envelope("review", {"scope": 1.5, "review": 1.5})  # 3.0 against a 2.0 per-command cap
        self.assertIn("per command", str(e.exception))
        self.assertFalse(os.path.exists(bud._flow_path("review")), "a refused flow writes no envelope")

    def test_FanoutEnvelope_a_bad_estimate_is_refused(self):
        for bad in ({}, {"scope": -1}, {"scope": "nan"}, {"scope": float("inf")}):
            with self.subTest(bad=bad), self.assertRaises(bud.BudgetError):
                bud.envelope("review", bad)

    def test_FanoutEnvelope_a_stage_past_1_2x_its_estimate_stops_and_checkpoints(self):
        bud.envelope("review", {"scope": 1.0, "review": 2.0, "verify": 1.0})  # 4.0 in all
        self.assertEqual(bud.begin_stage("review", "scope", {"diff": "a"}), "run")
        bud.end_stage("review", "scope", {"diff": "a"}, usd=1.1)  # 1.1x: within the stop
        self.assertEqual(bud.begin_stage("review", "review", {"diff": "a"}), "run")
        with self.assertRaises(bud.FlowStopped) as e:
            bud.end_stage("review", "review", {"diff": "a"}, usd=2.5)  # 1.25x of its 2.0 estimate
        self.assertIsInstance(e.exception, bud.BudgetError, "a stop is a clean refusal to the caller")
        cp = self.checkpoint()
        self.assertEqual(cp["stages"]["scope"]["state"], "done", "the stages before the stop stay checkpointed")
        self.assertEqual(cp["stages"]["review"]["state"], "stopped")
        self.assertEqual(cp["stages"]["review"]["usd"], 2.5)
        spent = [r["usd"] for r in bud.ledger(days=1) if r.get("feature") == "review" and r.get("usd")]
        self.assertEqual(sorted(spent), [1.1, 2.5], "the measured spend reaches the ledger, stop or not")

    def test_FanoutEnvelope_a_stage_at_exactly_1_2x_does_not_stop(self):
        bud.envelope("review", {"review": 2.0})
        bud.end_stage("review", "review", {"diff": "a"}, usd=2.4)
        self.assertEqual(self.checkpoint()["stages"]["review"]["state"], "done")

    def test_FanoutEnvelope_a_rerun_skips_completed_stages_whose_inputs_are_unchanged(self):
        bud.envelope("review", {"scope": 0.5, "review": 2.0})
        bud.end_stage("review", "scope", {"diff": "a", "files": ["x.py"]}, usd=0.4)
        bud.envelope("review", {"scope": 0.5, "review": 2.0})  # the rerun starts a new envelope
        self.assertEqual(bud.begin_stage("review", "scope", {"diff": "a", "files": ["x.py"]}), "skip")
        self.assertEqual(bud.begin_stage("review", "scope", {"diff": "b", "files": ["x.py"]}), "run",
                         "changed inputs run again")
        self.assertEqual(bud.begin_stage("review", "review", {"diff": "a"}), "run", "a stage never done runs")

    def test_FanoutEnvelope_a_stopped_stage_is_not_skipped_on_rerun(self):
        bud.envelope("review", {"review": 1.0})
        with self.assertRaises(bud.FlowStopped):
            bud.end_stage("review", "review", {"diff": "a"}, usd=3.0)
        bud.envelope("review", {"review": 1.0})
        self.assertEqual(bud.begin_stage("review", "review", {"diff": "a"}), "run")

    def test_FanoutEnvelope_a_reboot_never_reuses_a_checkpoint(self):
        bud.envelope("review", {"scope": 0.5})
        bud.end_stage("review", "scope", {"diff": "a"}, usd=0.4)
        bud.envelope("review", {"scope": 0.5})
        with mock.patch.object(bud, "_boot_id", return_value="another-boot"):
            self.assertEqual(bud.begin_stage("review", "scope", {"diff": "a"}), "run")

    def test_FanoutEnvelope_a_stage_is_refused_once_the_run_has_spent_past_the_envelope(self):
        bud.envelope("review", {"a": 1.0, "b": 1.0})
        self.assertEqual(bud.begin_stage("review", "a", {}), "run")
        bud.end_stage("review", "a", {}, usd=1.2)  # within its 1.2x stop, but the envelope has 0.8 less to give
        with self.assertRaises(bud.BudgetError) as e:
            bud.begin_stage("review", "b", {})  # 1.2 spent + 1.0 for b passes the 2.0 envelope
        self.assertIn("envelope", str(e.exception))

    def test_FanoutEnvelope_a_stage_outside_the_envelope_is_refused(self):
        bud.envelope("review", {"scope": 1.0})
        with self.assertRaises(bud.BudgetError):
            bud.begin_stage("review", "verify", {})
        with self.assertRaises(bud.BudgetError):
            bud.begin_stage("ideas", "scope", {})  # never started

    def test_FanoutEnvelope_an_unmeasured_stage_counts_its_estimate_and_writes_no_spend(self):
        bud.envelope("review", {"scope": 0.5, "review": 1.0})
        bud.end_stage("review", "scope", {"diff": "a"})  # the runtime reports no cost for the stage
        cp = self.checkpoint()
        self.assertEqual((cp["stages"]["scope"]["state"], cp["stages"]["scope"]["measured"]), ("done", False))
        self.assertEqual(cp["spent"], 0.5)
        self.assertFalse([r for r in bud.ledger(days=1) if r.get("feature") == "review" and r.get("usd")])

    def test_FanoutEnvelope_the_cli_gates_a_stage_and_refuses_over_the_envelope(self):
        out = self.fm_json("budget", "flow", "review", "--start", "--estimates", '{"scope": 0.5, "review": 1.0}')
        self.assertEqual(out["total"], 1.5)
        self.assertEqual(self.fm_json("budget", "flow", "review", "--begin", "scope", "--inputs", '{"diff": "a"}')["action"], "run")
        self.fm("budget", "flow", "review", "--end", "scope", "--inputs", '{"diff": "a"}', "--usd", "0.4")
        self.assertEqual(self.fm_json("budget", "flow", "review", "--begin", "scope", "--inputs", '{"diff": "a"}')["action"], "skip")
        refused = self.fm("budget", "flow", "review", "--begin", "verify", "--inputs", "{}", check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("envelope", refused.stderr + refused.stdout)


class RingNoFlock(ForemanTestCase):
    """T-3918 review round 2: a file system with no flock (ENOLCK, EOPNOTSUPP) still keeps the usage reading: the ring is
    written without the lock, where before the reading was dropped."""

    def test_RingNoFlock_a_reading_is_kept_where_flock_is_unsupported(self):
        now = 1_800_000_000.0
        with mock.patch.object(c.fcntl, "flock", side_effect=OSError(errno.ENOLCK, "no locks")):
            bud.note_snapshot({"seven_day": {"used_percentage": 40, "resets_at": int(now + 4 * 86400)}}, now=now)
        self.assertEqual([r["used"] for r in bud.samples()], [40])

    def test_RingNoFlock_a_busy_ring_still_keeps_the_row_untrimmed(self):  # T-12392: a busy lock drops no reading
        now = 1_800_000_000.0
        resets = int(now + 4 * 86400)
        bud.note_snapshot({"seven_day": {"used_percentage": 40, "resets_at": resets}}, now=now)
        with mock.patch.object(c, "lock_wait", return_value=None):
            bud.note_snapshot({"seven_day": {"used_percentage": 55, "resets_at": resets}}, now=now + bud.SAMPLE_EVERY)
        self.assertEqual([r["used"] for r in bud.samples()], [40, 55])
