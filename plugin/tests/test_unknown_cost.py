"""A paid child whose cost is unknown (it timed out, was killed or printed no result line) counts in every total a spend cap
reads: its estimate, or its own --max-budget-usd when that is higher. Its ledger row still says unknown (usd null), with the
assumed amount beside it. The caps summed the known costs only, so a round of children that all timed out cost nothing."""
import contextlib
import io
import json
import os
import subprocess
import sys
import time
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase, stub_claude
from test_code_worker import VERIFY, Worker
from test_lanepilot import PilotCase
from test_run_roles_chores import stand_in
from test_serve import RunCase

from sampo import bench, budget, contract, ideas, kalevala, lanepilot, models, night, pilotsig, roles, smith
from sampo import core as c

SILENT = "import sys, time\nsys.stdin.read()\ntime.sleep(60)\n"
PLAIN = "import sys\nsys.stdin.read()\nprint('an answer with no result line')\n"
PRICED = "import json, sys\nsys.stdin.read()\nprint(json.dumps({'result': 'an answer', 'total_cost_usd': 0.02}))\n"


class Case(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        ran = mock.patch.dict(budget.RUN, {"usd": 0.0, "assumed": 0.0})
        ran.start()
        self.addCleanup(ran.stop)
        self.cap = budget.effective()[0]["run"]  # what each ideas child is told as its --max-budget-usd

    def claude(self, body):
        folder = os.path.join(self.tmp, "stubs")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "claude")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"#!{sys.executable}\n{body}")
        os.chmod(path, 0o755)
        on_path = mock.patch.dict(os.environ, {"PATH": folder + os.pathsep + os.environ["PATH"]})
        on_path.start()
        self.addCleanup(on_path.stop)

    def interrupted(self):
        """^C while this command waits for its first child; what then reaps the children waits as ever."""
        real, hit = subprocess.Popen.communicate, []

        def communicate(proc, *a, **k):
            if not hit:
                hit.append(proc)
                raise KeyboardInterrupt
            return real(proc, *a, **k)
        return mock.patch.object(subprocess.Popen, "communicate", communicate)

    def told(self, *features):
        """(usd, assumed) of each row of the ledger, of these features when any is named."""
        return [(e["usd"], e.get("assumed_usd")) for e in budget.ledger(1) if not features or e["feature"] in features]


class Ledger(Case):
    def test_the_row_stays_unknown_and_each_total_a_cap_reads_counts_it(self):
        start = time.time() - 5
        budget.record("run.build", 0.25, project=self.p.slug)
        row = budget.record("run.build", None, project=self.p.slug, assumed=1.5)
        self.assertEqual((row["usd"], row["assumed_usd"]), (None, 1.5))
        self.assertEqual(budget.RUN["usd"], 1.75, "this command's total")
        self.assertEqual(budget.spent()[0], 1.75, "the day's total")
        self.assertEqual(budget.spent_in("builder", self.p.slug, "day"), 1.75, "a group budget's total")
        self.assertEqual(contract.spent(self.p, start), 1.75, "a contract's total")
        budget.set_spend("builder", 1.0, project=self.p.slug)
        self.assertIn("has spent $1.75, of it $1.50 assumed (cost unknown) of its $1.00", budget.spend_refusal("builder", self.p.slug))
        with self.assertRaisesRegex(budget.BudgetError, r"after \$1.75, of it \$1.50 assumed \(cost unknown\) already"):
            budget.check("ideas", self.cap - 1)

    def test_the_assumed_amount_is_the_higher_of_the_estimate_and_the_childs_own_cap(self):
        self.assertIsNone(budget.assume(0.0, "ideas", 0.5, ["--max-budget-usd", "3"]), "a known cost, also of nothing")
        self.assertEqual(budget.assume(None, "ideas", 0.5), 0.5, "no recent run: the fallback")
        budget.record("ideas", 0.75)
        self.assertEqual(budget.assume(None, "ideas", 0.5), 0.75, "the recent mean")
        self.assertEqual(budget.assume(None, "ideas", 0.5, ["claude", "--max-budget-usd", "3"]), 3.0)
        self.assertEqual(budget.assume(None, "ideas", 0.5, ["claude", "--max-budget-usd=0.10"]), 0.75)
        self.assertEqual(budget.assume(float("nan"), None, 0.5, ["claude", "--max-budget-usd"]), 0.5)

    def test_an_assumed_amount_teaches_no_estimate_and_a_bad_one_stops_paid_work(self):
        budget.record("ideas", 0.10)
        budget.record("ideas", None, assumed=9.0)
        budget.record("ideas", 0.20, assumed=9.0)
        self.assertEqual(budget.estimate("ideas", 1, 0.5), 0.10)
        c.append_line(os.path.join(c.state_dir(), "spend.jsonl"),
                      json.dumps({"day": budget._today(), "feature": "ideas", "usd": None, "assumed_usd": -5}) + "\n")
        self.assertAlmostEqual(budget.spent()[0], 18.3)
        with self.assertRaisesRegex(budget.BudgetError, r"invalid charge.*assumed_usd.*\(line 4 of .*spend\.jsonl\)"):
            budget.ledger(1, strict=True)

    def test_a_task_cap_sums_what_was_assumed_and_only_a_cost_with_neither_is_unverified(self):
        for usd, assumed in ((0.5, None), (None, 1.5)):
            budget.record("run.build", usd, project=self.p.slug, detail="T-0001", child={"task": "T-0001"}, assumed=assumed)
        self.fm("budget", "set", "--task", "3")
        self.assertIn("T-0001: $2.00, of it $1.50 assumed (cost unknown) over 2 builder launch(es)", budget.check_task("T-0001", self.p))
        budget.record("run.build", None, project=self.p.slug, detail="T-0001", child={"task": "T-0001"})
        with self.assertRaisesRegex(budget.BudgetError, r"1 unpriced\), task spend cannot be verified"):
            budget.check_task("T-0001", self.p)
        ledger = os.path.join(c.state_dir(), "spend.jsonl")
        c.append_line(ledger, json.dumps({"day": budget._today(), "feature": "run.build", "project": self.p.slug, "task": "T-0001", "usd": -5}) + "\n")
        with self.assertRaisesRegex(budget.BudgetError, r"cannot verify the runner spend ledger \(line 4 of .*spend\.jsonl\)"):
            budget.check_task("T-0001", self.p)
        c.append_line(ledger, "{torn\n")
        with self.assertRaisesRegex(budget.BudgetError, r"\(line 5 of .*spend\.jsonl\)"):
            budget.check_task("T-0002", self.p)

    def test_money_that_is_only_assumed_pauses_a_contract_and_never_ends_it(self):
        self.fm("contract", "--usd", "2")
        budget.record("run.build", 0.5, project=self.p.slug)
        budget.record("run.build", None, project=self.p.slug, assumed=1.5)
        said = "paused: $2.00, of it $1.50 assumed (cost unknown) of its $2; it goes on with a higher one"
        self.assertIn(said, contract.over(self.p))
        self.assertIn(said, contract.line(self.p))
        with self.assertRaisesRegex(budget.BudgetError, "the contract is paused"), budget.admit("ideas", self.p, 0.1):
            self.fail("nothing starts under a paused contract")
        self.assertFalse(c.read_meta(self.p)["contract"].get("ended"), "nothing ended it")
        self.assertIn("($1.50 of it assumed: cost unknown)", self.fm("contract", "receipt").stdout)
        budget.record("run.build", 1.5, project=self.p.slug)
        self.assertEqual((contract.over(self.p), c.read_meta(self.p)["contract"]["ended"]), ("spend", "spend"), "known money ends it")


class Gate(Case):
    """budget.admit: the one gate of every paid start."""

    def asks(self, group="ideas", est=0.5, **kw):
        try:
            with budget.admit(group, self.p, est, **kw):
                return ""
        except budget.BudgetError as e:
            return str(e)

    def test_it_asks_the_day_the_group_the_task_and_the_contract(self):
        budget.record("run.build", 1.0, project=self.p.slug, detail="T-0001", child={"task": "T-0001"})
        self.assertEqual(self.asks("builder", task="T-0001"), "")
        path = budget._path("budget.json")
        for cap, args, why in (("day", ("budget", "set", "--day", "1.2"), "today $1.00 of $1.20"),
                               ("group", ("budget", "set", "--group", "builder", "--of-project", self.p.slug, "--usd", "1.2"), "builder in"),
                               ("task", ("budget", "set", "--task", "1"), r"\$1.00 task cap reached"),
                               ("contract", ("contract", "--until", "23:59"), r"contract is ended \(time bound\)")):
            with self.subTest(cap=cap):
                self.fm(*args)
                if cap == "contract":
                    c.update_meta(self.p, contract={**c.read_meta(self.p)["contract"], "until": time.time() - 5})
                self.assertRegex(self.asks("builder", task="T-0001"), why.replace("$1.00 of $1.20", r"\$1.00 of \$1.20"))
                with contextlib.suppress(FileNotFoundError):
                    os.unlink(path)

    def test_what_runs_now_counts_until_its_cost_is_booked(self):
        budget.set_spend("builder", 1.2, project=self.p.slug)
        with contextlib.closing(budget.hold("builder", self.p, 0.5, command=False)) as first:
            self.assertRegex(first.operation, r"^pending-\w+$", "a receipt can name it")
            self.assertEqual(self.asks("builder"), "")
            with contextlib.closing(budget.hold("builder", self.p, 0.5, command=False)):
                self.assertIn("with $1.0000 reserved", self.asks("builder"))
        self.assertEqual(self.asks("builder"), "", "both have ended")

    def test_the_receipts_of_detached_builders_count_for_every_project_that_shares_the_cap(self):
        c.write_atomic(os.path.join(c.projects_dir(), "elsewhere-1", budget.RECEIPTS, "a" * 32), json.dumps({"task": "T-9", "cap": 4.0}))
        c.write_atomic(os.path.join(self.p.dir, budget.RECEIPTS, "b" * 32), "damaged")
        self.assertEqual(sorted(budget.open_receipts(), key=str), sorted([("elsewhere-1", "T-9", 4.0, None), (self.p.slug, None, 0.5, None)], key=str))
        budget.set_caps(day=4.9)
        self.assertIn("with $4.5000 reserved", self.asks())
        budget.set_caps(day=20)
        budget.set_spend("builder", 0.9, project=self.p.slug)
        self.assertIn("with $0.5000 reserved", self.asks("builder"), "the other project's builder is not in this one's cap")
        old = os.path.join(c.projects_dir(), "elsewhere-1", budget.RECEIPTS, "a" * 32)
        os.utime(old, (time.time() - 90000,) * 2)
        self.assertEqual(budget.open_receipts(), [(self.p.slug, None, 0.5, None)], "a builder of yesterday runs no more")

    def test_a_start_inside_an_admitted_one_is_the_same_money_unless_it_needs_more(self):
        budget.set_caps(run=1.0)
        with budget.admit("ideas", self.p, 0.8) as outer:
            with budget.admit("review", self.p, 0.8) as inner:
                self.assertEqual(outer, inner)
            self.assertIn("per command cap", self.asks("review", est=0.9))
            with self.assertRaises(budget.BudgetError), budget.reserve("review", 0.3):
                self.fail("a reservation of its own is always asked for")

    def test_asking_every_cap_stays_cheap_on_a_long_ledger(self):
        """80,000 rows of 190 bytes: 1,000 of today, 6,000 of the week and 39,000 of the month, as a busy machine has them."""
        now, row = time.time(), {"feature": "review", "usd": 0.01, "runs": 1, "tokens": None, "project": self.p.slug, "detail": "x" * 40}
        ages = [60 - i * 20 / 41000 for i in range(41000)] + [27 - i * 20 / 32000 for i in range(32000)] \
            + [6.9 - i * 5.8 / 6000 for i in range(6000)] + [0.0] * 1000
        with open(os.path.join(c.state_dir(), "spend.jsonl"), "w") as f:
            for days in ages:
                at = time.gmtime(now - days * 86400)
                f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", at), "day": time.strftime("%Y-%m-%d", time.localtime(now - days * 86400)), **row}) + "\n")
        budget.set_caps(day=1e6, run=1e5)
        took = {}

        def ask(name, **kw):
            spent = []
            for _ in range(5):
                start = time.process_time()
                with budget.admit("review", self.p, 0.5, **kw):
                    spent.append((time.process_time() - start) * 1000)
            took[name] = round(sorted(spent)[2], 1)
        ask("day")
        self.fm("budget", "set", "--task", "5000")
        ask("day and task", task="T-1")
        c.update_meta(self.p, contract={"started": now - 86400, "usd": 1e5})
        ask("day, task and a contract of a day", task="T-1", cap=3.0)
        c.update_meta(self.p, contract={"started": now - 6.9 * 86400, "usd": 1e5})
        ask("day, task and a contract of a week", task="T-1", cap=3.0)
        budget.set_spend("review", 1e5, period="month")
        ask("all with a budget of a month", task="T-1", cap=3.0)
        self.assertLess(took["day, task and a contract of a day"], 400, took)

    def test_a_lock_that_stays_busy_is_a_refusal_not_a_crash(self):
        with mock.patch.object(c, "lock", side_effect=c.LockTimeout("busy")):
            self.assertIn("its reservation could not be made (busy)", self.asks())

    def test_the_children_of_one_command_share_its_cap(self):
        argv = ideas.child_cmd("haiku", "system", among=3)
        self.assertEqual(float(argv[argv.index("--max-budget-usd") + 1]), self.cap / 3)
        budget.RUN["usd"] = self.cap - 0.3
        self.assertAlmostEqual(budget.share(3), 0.1)
        self.assertEqual(budget.share(3000), 0.01, "never a cap of nothing")

    def test_a_high_command_cap_gives_no_child_more_than_one_child_may_spend(self):  # 2026-12-28: a time-out booked $499.56
        with mock.patch.object(budget, "effective", return_value=({"run": 1000.0, "day": 260.0}, None)):
            self.assertEqual([budget.share(n) for n in (1, 2, 5)], [budget.CHILD_USD] * 3)
            self.assertEqual(budget.share(100), 10.0)
            self.assertEqual(budget.assume(None, None, 0.5, ["claude", "--max-budget-usd", f"{budget.share(2):g}"]), budget.CHILD_USD)

    def test_a_codex_review_quotes_no_dollars_and_counts_none(self):
        folder = os.path.join(self.tmp, "stubs")
        self.claude(PLAIN)
        os.rename(os.path.join(folder, "claude"), os.path.join(folder, "codex"))
        budget.set_caps(day=0)
        with mock.patch.object(budget, "record", wraps=budget.record) as booked:
            ideas.run_children([(["codex", "exec", "-"], "prompt", "edge")], 20, "audit", project=self.p.slug, codex_review=True)
        self.assertTrue(booked.called)
        self.assertEqual({(k.args[1], k.kwargs.get("assumed")) for k in booked.mock_calls}, {(None, None)})


class Share(Case):
    """What a start may spend is worked out under the gate's lock, from what the contract has left beside all that runs."""

    def setUp(self):
        super().setUp()
        self.fm("contract", "--usd", "2")

    def test_each_start_is_told_what_is_left_and_one_with_no_cap_must_fit(self):
        with budget.admit("audit", self.p, 0.5, cap=1.5) as first:
            self.assertEqual(first.cap, 1.5)
            with contextlib.closing(budget.hold("builder", self.p, 0.3, cap=6.0)) as second:
                self.assertEqual(second.operation.cap, 0.5)
                for kw in ({"cap": 6.0}, {}):
                    with self.assertRaisesRegex(budget.BudgetError, r"contract is paused: \$0.00 spent and \$2.00 reserved"), \
                            contextlib.closing(budget.hold("review", self.p, 0.1, **kw)):
                        self.fail("nothing is left")
        with self.assertRaisesRegex(budget.BudgetError, r"this needs at least \$2.50"), budget.admit("draft", self.p, 2.5, command=False):
            self.fail("nobody can hold it to less")
        self.assertFalse(c.read_meta(self.p)["contract"].get("ended"))

    def test_the_children_of_a_batch_divide_it_and_a_session_gets_a_cap(self):
        self.claude("import json, sys\nsys.stdin.read()\nprint(json.dumps({'result': sys.argv[sys.argv.index('--max-budget-usd') + 1], "
                    "'total_cost_usd': 0.0}))\n")
        jobs = [(["claude", "--max-budget-usd", cap], "prompt", cap) for cap in ("3", "1")]
        self.assertEqual(ideas.run_children(jobs, 20, "ideas", project=self.p.slug), [("1.5", None), ("0.5", None)])
        self.assertEqual(budget.session_cap(self.p, 0.5), 6.0)
        self.assertEqual(budget.session_cap(self.p, 3.0), 9.0)
        c.update_meta(self.p, contract=None)
        self.assertIsNone(budget.session_cap(self.p, 0.5), "without a contract nothing changes")

    def test_a_cap_in_a_command_line_is_lowered_or_added_and_never_raised(self):
        self.assertEqual(budget.limited(["claude", "--max-budget-usd", "6", "-p"], 2.5), ["claude", "--max-budget-usd", "2.5", "-p"])
        self.assertEqual(budget.limited(["claude", "--max-budget-usd=6"], 2.5), ["claude", "--max-budget-usd", "2.5"])
        self.assertEqual(budget.limited(["claude", "-p"], 2.5), ["claude", "-p", "--max-budget-usd", "2.5"])
        for usd in (None, 9):
            self.assertEqual(budget.limited(["claude", "--max-budget-usd", "6"], usd), ["claude", "--max-budget-usd", "6"])

    def test_a_session_taken_over_by_a_new_image_keeps_its_reservation(self):
        from sampo import serve
        self.assertEqual(serve._spend_hold(self.p, "T-1", ["claude"]), "")
        self.addCleanup(serve._spend_free, self.p, "T-1")
        had = serve._spend_id(self.p, "T-1")
        cmd, env = serve._spend_told(self.p, "T-1", ["claude", "-p", "x"], {"A": "1"})
        self.assertEqual((cmd, env), (["claude", "-p", "x", "--max-budget-usd", "2"], {"A": "1", budget.OPERATION_ENV: had[0]}))
        serve._spend_free(self.p, "T-1")
        self.assertEqual(serve._spend_hold(self.p, "T-1", force=True, held=json.loads(json.dumps(had))), "")
        self.assertEqual(serve._spend_id(self.p, "T-1"), had)
        with self.assertRaises(budget.BudgetError), budget.admit("audit", self.p, 0.1, cap=1.0):
            self.fail("the session holds all of it")

    def test_the_sessions_of_a_runner_may_use_all_of_the_contract_and_not_a_cent_more(self):
        """`sampo code` spends nothing itself: its reservation keeps a place, and what it starts is told what is left."""
        from sampo import serve
        self.assertEqual(serve._spend_hold(self.p, "T-1", [sys.executable, "fm", "code", "--task", "T-1", "--worker", "claude"]), "")
        self.addCleanup(serve._spend_free, self.p, "T-1")
        cmd, env = serve._spend_told(self.p, "T-1", ["fm", "code"], {})
        self.assertEqual((cmd, serve._spend_id(self.p, "T-1")[1:]), (["fm", "code"], (None, True)))
        turn = lambda: budget.admit("fm code", self.p.slug, 0.5, command=False, cap=6.0)  # noqa: E731
        with mock.patch.dict(os.environ, env):
            with turn() as first:
                self.assertEqual(first.cap, 2.0)
            budget.record("fm code", 1.5, project=self.p.slug)
            with turn() as second:
                self.assertEqual(second.cap, 0.5)
            budget.record("fm code", 0.47, project=self.p.slug)
            with self.assertRaisesRegex(budget.ContractHeld, r"\$1.97 spent of its \$2, and this needs at least \$0.05"), turn():
                self.fail("three cents start nothing useful")

    def test_only_the_code_that_reserves_says_what_is_a_parent(self):
        with contextlib.closing(budget.hold("builder", self.p, 0.5, cap=1.5)) as session, \
                mock.patch.dict(os.environ, {budget.OPERATION_ENV: session.operation}):
            with budget.admit("ideas", self.p, 0.1, cap=6.0) as child:
                self.assertEqual(child.cap, 0.5, "a session's $1.50 is held against what it starts")
            path = os.path.join(c.state_dir(), "spend-reservations", "paid", session.operation)
            with open(path) as f:
                row = json.load(f)
            for said in (None, 1, "yes", {}):  # nothing but the word True makes one
                with open(path, "w") as f:
                    json.dump([*row[:7], said], f)
                with budget.admit("ideas", self.p, 0.1, cap=6.0) as child:
                    self.assertEqual(child.cap, 0.5, said)
        with budget.admit("exam-arm", self.p, 0.5, parent=True):
            for _ in range(2):
                with budget.admit("bench", self.p, 0.5, command=False, cap=3.0) as arm:
                    self.assertEqual(arm.cap, 2.0)
                    with self.assertRaises(budget.ContractHeld), contextlib.closing(budget.hold("bench", self.p, 0.5, cap=3.0)):
                        self.fail("each turn of an arm reserves for itself")


class Metered(Case):
    """models.complete on a profile somebody is paid for."""
    PRICED = {"name": "cloud", "kind": "openai", "model": "m", "base_url": "https://api.example.com/v1", "price": {"in": 1, "out": 10}, "key_env": "K"}
    KEYED = {k: v for k, v in PRICED.items() if k != "price"}

    def ask(self, profile, reply=None, error=None):
        wire = mock.patch.object(models, "_wire_complete", side_effect=error) if error else \
            mock.patch.object(models, "_wire_complete", return_value={"text": "yes", "usage": reply or {}})
        with wire as self.wire, mock.patch.object(models, "_check_url"), mock.patch.object(models, "_key", return_value="k"), \
                mock.patch.object(models, "lan_gate"), mock.patch.object(models, "_loopback_capped", side_effect=lambda p, call, project=None: call(p)):
            return models.complete(profile, [{"role": "user", "content": "x" * 4000}], max_tokens=1000, purpose="text")

    def test_each_call_is_booked_at_its_price_or_at_what_it_may_have_cost(self):
        self.ask(self.PRICED, {"in": 1000, "out": 100})
        self.ask(self.PRICED)  # it told no token counts
        self.ask(self.KEYED, {"in": 1000, "out": 100})
        for error in (models.ModelError("cut", transient=True), models.ModelError("HTTP 401", status=401), KeyboardInterrupt()):
            with self.assertRaises(type(error)):
                self.ask(self.PRICED, error=error)
        self.assertEqual(self.told("model"), [(0.002, None), (None, 0.011), (None, models.METERED_USD), (None, 0.011), (None, 0.011)])
        self.assertEqual({e["project"] for e in budget.ledger(1)}, {None}, "this test stands in no project")

    def test_none_is_sent_once_a_cap_is_reached(self):
        budget.set_caps(day=0.0)
        for profile in (self.PRICED, self.KEYED):
            with self.assertRaisesRegex(models.ModelError, r"cloud: not asked: budget: .*today \$0.00 of \$0.00"):
                self.ask(profile)
            self.wire.assert_not_called()

    def test_what_nobody_is_paid_for_is_never_refused(self):
        budget.set_caps(day=0.0)
        local = {"name": "own", "kind": "openai", "model": "m", "base_url": "http://127.0.0.1:9/v1"}
        for profile in (local, dict(local, base_url="http://192.168.1.9/v1", own=True, key_env="K"), dict(self.KEYED, price={"in": 0, "out": 0})):
            with self.subTest(profile=profile):
                self.assertEqual(self.ask(profile)["text"], "yes")
        self.assertEqual(budget.ledger(1), [])
        self.assertIsNotNone(models.metered_usd(dict(local, key_env="K"), [], 10), "a key may stand for a paid model behind a proxy")

    def test_a_run_of_sampo_code_asks_for_each_call_and_books_it_once(self):
        run, rows = smith.Run(SimpleNamespace(), self.repo, self.tmp), []
        run.log = lambda **row: rows.append(row) if row["kind"] == "spend" else None
        run.emit = lambda *a, **k: None
        for name in ("_check_url", "lan_gate"):
            patched = mock.patch.object(models, name)
            patched.start()
            self.addCleanup(patched.stop)
        call = lambda profile: smith.complete_retrying(run, profile, [{"role": "user", "content": "x" * 4000}], max_tokens=1000)  # noqa: E731
        with mock.patch.object(models, "_wire_complete", return_value={"text": "yes", "usage": {}}) as wire, \
                mock.patch.object(models, "_key", return_value="k"):
            run.usage(call(self.KEYED), self.KEYED, "step")
            self.assertEqual(self.told(), [(None, models.METERED_USD)], "one row, by the run")
            self.assertEqual(run.usd, models.METERED_USD, "its --max-usd counts it")
            budget.set_spend("fm code", 0.06)
            with self.assertRaisesRegex(models.ModelError, "not asked: budget: fm code in all projects"):
                call(self.KEYED)
            self.assertEqual(wire.call_count, 1)
        self.assertEqual(len(self.told()), 1)


class Children(Case):
    def one(self, timeout=20):
        return ideas.run_child("ideas", "system", "prompt", "haiku", timeout, project=self.p.slug)

    def test_a_child_that_times_out_counts_and_the_next_one_waits(self):
        self.claude(SILENT)
        budget.set_caps(run=1.02)
        with self.assertRaisesRegex(ValueError, "timed out"):
            self.one(timeout=1)
        self.assertEqual(self.told(), [(None, 1.0)], "a small child never holds the whole command's cap: three killed at once ate the day")
        with self.assertRaisesRegex(ValueError, "per command cap"):
            self.one(timeout=1)

    def test_a_child_with_no_result_line_counts(self):
        self.claude(PLAIN)
        self.assertIn("no result line", self.one())
        self.assertEqual(self.told(), [(None, 1.0)])

    def test_a_stopped_child_counts(self):
        self.claude(SILENT)
        with self.interrupted(), \
                self.assertRaises(KeyboardInterrupt):
            self.one()
        self.assertEqual(self.told(), [(None, 1.0)])

    def batch(self, timeout=20, n=2):
        argv = ideas.child_cmd("haiku", "system", among=n)
        return ideas.run_children([(argv, "prompt", f"job {i}") for i in range(n)], timeout, "ideas", project=self.p.slug)

    def test_each_child_of_a_batch_counts_what_it_told_or_what_it_could_spend(self):
        self.claude(PLAIN)
        self.batch()
        self.assertEqual(self.told(), [(None, self.cap / 2)] * 2, "each has its share of the command's cap, not all of it")
        self.assertEqual(budget.RUN["usd"], self.cap)

    def test_a_batch_that_times_out_or_is_stopped_counts(self):
        self.claude(SILENT)
        self.assertEqual([why for _, why in self.batch(timeout=1)], ["timed out after 1s"] * 2)
        budget.RUN["usd"] = 0.0  # another command
        with self.interrupted(), \
                self.assertRaises(KeyboardInterrupt):
            self.batch()
        self.assertEqual(self.told(), [(None, self.cap / 2)] * 4)

    def test_a_priced_child_counts_its_price_alone(self):
        self.claude(PRICED)
        self.batch()
        self.assertEqual(self.told(), [(0.02, None)] * 2)

    def test_the_claude_fallback_of_a_model_call_counts(self):
        self.claude(SILENT)
        with self.assertRaisesRegex(models.ModelError, "timed out") as said:
            models._cli_fallback({"model": "haiku"}, [{"role": "user", "content": "hi"}], 1)
        self.assertEqual(self.told("cli-fallback"), [(None, self.cap)])
        self.assertEqual(said.exception.spent, (None, self.cap, True), "the caller's own cap counts it too, and books it no second time")


class Tower(Case):
    def test_a_round_never_starts_after_children_that_told_no_cost(self):
        pack = os.path.join(self.tmp, "pack.md")
        with open(pack, "w", encoding="utf-8") as f:
            f.write("# Pack\nA small project.\n")
        r = self.fm("ideas", "--pack", pack, "--rounds", "3", "--dry", "0", "--lens=lens 0", "--lens=lens 1", cwd=self.repo,
                    check=False, env={"FOREMAN_SPEND_AS": "kalevala", **stub_claude(self.tmp, "no result line")})
        self.assertIn("a tower's ideas run stops after round 1", r.stderr, r.stderr)
        self.assertEqual(self.told("kalevala"), [(None, self.cap / 2)] * 2)


class Sessions(RunCase):
    def test_a_run_stops_at_max_usd_when_its_sessions_tell_no_cost(self):
        for t in ("one", "two", "three"):
            self.task(t)
        self.stub("claude", self.finisher + "echo done\n")
        out = self.run_fm("--max-usd", "0.8").stdout
        self.assertEqual(len([ln for ln in self.called().splitlines() if ln.startswith("claude ")]), 2)  # $0.50 each
        self.assertIn("spend cap reached", out)
        self.assertIn("$1.00 of it assumed", out)
        rows = [e for e in budget.ledger(1) if e["feature"] == "run.build"]
        self.assertEqual([(e["usd"], e["assumed_usd"]) for e in rows], [(None, 0.5)] * 2)


class Exams(Case):
    def test_a_session_with_no_cost_counts_at_its_budget_unless_it_never_started(self):
        self.assertEqual(bench.unknown_cost({}, "timed out after 5 min", 3.0), 3.0)
        self.assertEqual(bench.unknown_cost({"total_cost_usd": 0.4, "cost_unknown": True}, None, 3.0), 3.0)
        self.assertIsNone(bench.unknown_cost({"total_cost_usd": 0.4}, None, 3.0))
        self.assertIsNone(bench.unknown_cost({}, bench.NotStarted("can't start claude"), 3.0))
        self.assertEqual(bench.unknown_cost({}, "exit 1", None), 0.5)

    def test_a_last_turn_cut_short_marks_the_whole_cost_unknown(self):
        turns = [({"total_cost_usd": 0.3, "result": "Still going.", "session_id": "s"}, None), ({}, "timed out after 5 min")]
        with mock.patch.object(bench, "_turn", side_effect=turns), mock.patch.object(bench, "_compactions", return_value=0):
            res, _ = bench._session(self.repo, {}, [], "go", None, 3.0, 60, nudges=3)
        self.assertEqual((res["total_cost_usd"], res["cost_unknown"]), (0.3, True))


class Jobs(Case):
    def test_a_killed_kalevala_step_counts_and_a_result_with_no_cost_counts_at_the_cap(self):
        def cut(argv, cwd, env):
            raise subprocess.TimeoutExpired(argv, 5)
        kalevala._job(self.p, "speed", {"stage": "grow", "gen": 1}, ["sampo", "genesis"], dict(os.environ), cut)
        self.assertEqual(self.told(kalevala.FEATURE), [(None, kalevala.EST_JOB)])
        self.assertEqual(kalevala.spent_today(), kalevala.EST_JOB)
        with mock.patch.object(kalevala, "_spawn", return_value=(0, '{"result": "filed"}', "")):
            argv = ["claude", "--max-budget-usd", "8"]
            self.assertEqual(kalevala._run(argv, self.repo, {})[2], kalevala.UNKNOWN)
            kalevala._job(self.p, "speed", {"stage": "seed", "gen": 0}, argv, dict(os.environ), kalevala._run)
        self.assertEqual(self.told(kalevala.FEATURE)[-1], (None, 8.0), "its row says unknown, the cap counts all it could spend")

    def test_a_night_job_that_is_killed_counts_at_its_estimate(self):
        jobs = [("second session", ["second", "session"], 0.05), ("landscape", ["research"], 0.05)]
        with mock.patch.object(night, "jobs", return_value=jobs), mock.patch("sampo.cli.resolve", return_value=self.p), \
                mock.patch.object(budget, "usage_high", return_value=None), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(night, "_child", side_effect=subprocess.TimeoutExpired("fm", 5)):
            night.cmd_night(SimpleNamespace(max_usd=1.0, only=None, dry_run=False, json=True))
        self.assertEqual(self.told("night"), [(None, 0.05)] * 2)

    def test_a_killed_chore_counts_and_one_that_ended_by_itself_does_not(self):
        log = os.path.join(self.tmp, "chores.log")
        roles.add_chore(self.p, ["cards", "60", "0", "0"])
        roles.add_chore(self.p, ["cards", "0", "0", "0"])
        pool = roles.ChoresPool(self.p, cap=1, spend_cap=0.4, timeout_s=2, command=stand_in(log))
        pool.drain()
        self.assertEqual((pool.stopped, pool.usd), ("spend", roles.CHORE_USD), "the role's cap counts the killed one")
        self.assertEqual(self.told("chores"), [(None, roles.CHORE_USD)])
        free = roles.ChoresPool(self.p, cap=1, command=stand_in(log))
        free.drain()
        self.assertEqual((free.usd, len(self.told("chores"))), (0.0, 1))


class Pilot(PilotCase):
    def rows(self, feature):
        return [(e["usd"], e.get("assumed_usd")) for e in budget.ledger(1) if e["feature"] == feature]

    def test_a_fix_session_that_told_no_cost_counts_at_its_cap(self):
        for n, code in enumerate((1, 124), 1):  # it crashed; it timed out
            with mock.patch.object(lanepilot, "fix_cap", return_value=1.25), \
                    mock.patch.object(lanepilot, "_run_claude", return_value=(code, "", "it crashed")):
                lanepilot.fix_round(c.find_project(self.repo), self.brief(), ["edge: HIGH a.py:3 issue"], n, [], single=True)
            self.assertEqual(self.rows("fix"), [(None, 1.25)] * n)

    def test_two_fix_rounds_at_once_share_what_the_contract_has_left(self):
        """$4.50 of a $5 contract was spent, and each of the two was told $0.50."""
        import multiprocessing
        ctx = multiprocessing.get_context("fork")
        told, running, done = ctx.Queue(), ctx.Event(), ctx.Event()
        self.fm("contract", "--usd", "5")
        budget.record("review", 4.5, project=c.find_project(self.repo).slug)

        def round_(wait):
            def claude(argv, *a, **k):
                told.put(budget.argv_cap(argv) if hasattr(budget, "argv_cap") else float(argv[argv.index("--max-budget-usd") + 1]))
                running.set()
                if wait:
                    done.wait(60)
                return 1, "", "it crashed"
            with mock.patch.object(lanepilot, "_run_claude", side_effect=claude):
                why = lanepilot.fix_round(c.find_project(self.repo), self.brief(), ["edge: HIGH a.py:3 issue"], 1, [], single=True)
            if not wait:
                told.put(why)
        first = ctx.Process(target=round_, args=(True,))
        first.start()
        self.assertTrue(running.wait(60))
        self.assertEqual(told.get(timeout=30), 0.5)
        second = ctx.Process(target=round_, args=(False,))
        second.start()
        said = told.get(timeout=60)
        done.set()
        for x in (first, second):
            x.join(60)
        self.assertIn("$0.50 reserved for what runs now of its $5", str(said))

    def test_no_fixer_and_no_resolver_starts_once_the_day_is_spent(self):
        p = c.find_project(self.repo)
        budget.record("ideas", 1.0)
        budget.set_caps(day=1.0)
        with mock.patch.object(lanepilot, "_run_claude") as run:
            why = lanepilot.fix_round(p, self.brief(), ["edge: HIGH a.py:3 issue"], 1, [], single=True)
        self.assertIn("today $1.00 of $1.00 is spent", why)
        run.assert_not_called()
        b = self.brief()
        b.meta["pilot_pid"] = str(os.getpid())
        c.save_brief(p, b)
        with mock.patch.object(pilotsig, "plan", return_value=("review", "stub", "review", "fixture")), \
                mock.patch.object(pilotsig, "claude_found", return_value=True), \
                mock.patch.object(pilotsig, "_headless") as run, contextlib.redirect_stdout(io.StringIO()) as out:
            got = pilotsig._resolve_run(p, self.tid)
        run.assert_not_called()
        self.assertEqual(got["outcome"], "none")
        self.assertIn("today $1.00 of $1.00 is spent", got["why"])
        self.assertIn("today $1.00 of $1.00 is spent", out.getvalue(), "the pilot's log says why")
        after = self.brief().meta
        self.assertFalse(after.get("pilot_pid"), "the claim is given back")
        self.assertFalse(after.get("resolves"), "and no try was used")

    def test_a_resolver_whose_claude_is_missing_books_nothing_and_one_that_is_stopped_counts(self):
        p, argv = c.find_project(self.repo), ["--max-budget-usd", pilotsig.MAX_USD]
        with mock.patch.object(pilotsig, "_note_claude", return_value=True):
            run = pilotsig._run_headless(p, self.tid, self.repo, "sampo:resolver",
                                         [os.path.join(self.tmp, "no-such-claude"), *argv], self.tmp, 60.0)
            self.assertEqual((run.ended, run.pending), (False, False), run.tail)
            self.assertFalse(run.quick_failure)
            self.assertEqual(self.rows("resolve"), [], "it never ran")
            real, hit = subprocess.Popen.wait, []

            def wait(proc, *a, **k):
                if not hit:
                    hit.append(proc)
                    raise KeyboardInterrupt
                return real(proc, *a, **k)
            with mock.patch.object(subprocess.Popen, "wait", wait), self.assertRaises(KeyboardInterrupt):
                pilotsig._run_headless(p, self.tid, self.repo, "sampo:resolver",
                                       [sys.executable, "-c", "import time; time.sleep(60)", *argv], self.tmp, 60.0)
        self.assertEqual(self.rows("resolve"), [(None, float(pilotsig.MAX_USD))])

    def test_a_real_exit_127_is_not_proof_that_the_resolver_never_started(self):
        p = c.find_project(self.repo)
        said = json.dumps({"result": "the command failed", "total_cost_usd": 0.27})
        with mock.patch.object(pilotsig, "_note_claude", return_value=True):
            for body in ("", f"print({said!r})", "print('no such file or directory')"):
                argv = [sys.executable, "-c", body + "\nraise SystemExit(127)", "--max-budget-usd", pilotsig.MAX_USD]
                run = pilotsig._run_headless(p, self.tid, self.repo, "sampo:resolver", argv, self.tmp, 60.0)
                self.assertEqual(run.quick_failure, not body)
        self.assertEqual(self.rows("resolve"), [(None, 5), (0.27, None), (None, 5)])

    def test_a_resolver_run_counts_what_it_told_or_its_cap(self):
        p, argv = c.find_project(self.repo), ["--max-budget-usd", pilotsig.MAX_USD]
        said = json.dumps({"result": "resolved it", "total_cost_usd": 0.6})
        with mock.patch.object(pilotsig, "_note_claude", return_value=True):
            for body in (f"print({said!r})", "print('cut')"):
                run = pilotsig._run_headless(p, self.tid, self.repo, "sampo:resolver",
                                             [sys.executable, "-c", body, *argv], self.tmp, 60.0)
                self.assertTrue(run.ended, run.tail)
                self.assertFalse(run.quick_failure)
        self.assertEqual(self.rows("resolve"), [(0.6, None), (None, float(pilotsig.MAX_USD))])
        self.assertNotIn("total_cost_usd", run.tail)


class CodeRun(Worker):
    """`sampo code --max-usd` with the claude CLI as its worker."""

    def test_a_worker_turn_with_no_result_line_counts_at_what_was_left(self):
        self.cli("claude", "echo I stopped early\n")
        r = self.work("FIX: make calc.add add", "--worker", "claude", "--verify", VERIFY, "--json", "--max-usd", "2", check=False)
        self.assertIn("stopped: the run spent $2.00, of it $2.00 assumed (cost unknown) of its $2 cap", r.stdout + r.stderr)
        with open(os.path.join(self.home, "state", "spend.jsonl")) as f:
            rows = [e for e in map(json.loads, f) if e["feature"] == "fm code"]
        self.assertEqual([(e["usd"], e["assumed_usd"]) for e in rows], [(None, 2.0)], "no fix round starts past the cap")

    def failing(self, profile, error=None):
        """The dollars a run counts for one model call that failed, and its spend rows (what a resume adds up again)."""
        run, rows = smith.Run(SimpleNamespace(), self.repo, self.tmp), []
        run.log = lambda **row: rows.append(row) if row["kind"] == "spend" else None
        run.emit = lambda *a, **k: None
        fails = mock.patch.object(models, "complete", side_effect=error) if error else contextlib.nullcontext()
        with fails, self.assertRaises(models.ModelError):
            smith.complete_retrying(run, profile, [{"role": "user", "content": "x" * 4000}], max_tokens=1000)
        return run.usd, rows

    def test_a_priced_endpoint_that_never_answers_counts_the_prompt_and_a_whole_reply(self):
        cloud = {"name": "cloud", "kind": "openai", "base_url": "https://cloud.example.invalid/v1", "price": {"in": 1, "out": 10}}
        usd, rows = self.failing(cloud, models.ModelError("no reply", transient=True))
        self.assertGreater(usd, 0.02, "each of its two tries")
        self.assertEqual([r["usd"] for r in rows], [None, None])
        self.assertEqual(self.failing(cloud, models.ModelError("HTTP 401", status=401)), (None, []), "a refusal costs nothing")

    def test_a_cli_planner_that_fails_counts_what_it_told_or_what_it_could_spend(self):
        planner = {"name": "claude", "kind": "cli", "argv": f"{self.bin}/claude -p {{prompt}}", "stream": "claude", "max_usd": 1.5}
        self.cli("claude", 'echo "cut short" >&2\nexit 1\n')
        self.assertEqual(self.failing(planner), (1.5, [{"kind": "spend", "usd": None, "assumed_usd": 1.5}]))
        self.cli("claude", """echo '{"type":"result","subtype":"error_max_turns","total_cost_usd":0.07}'\nexit 1\n""")
        self.assertEqual(self.failing(planner), (0.07, [{"kind": "spend", "usd": 0.07}]))


for _name in [n for n in dir(Worker) if n.startswith("test_")]:
    setattr(CodeRun, _name, None)  # Worker lends its helpers, not its tests
del _name, Worker
