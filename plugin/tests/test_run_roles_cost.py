"""T-10523. Project spend for the orchestration and worker roles."""
# map-links: plugin/lib/sampo/cost.py plugin/lib/sampo/cli.py plugin/lib/sampo/serve.py
import datetime
import io
import json
import unittest
from unittest import mock

from helpers import ForemanTestCase


class SignIn(unittest.TestCase):
    def test_only_a_final_result_with_an_unambiguous_expiry_warns(self):
        from sampo import budget
        now = datetime.datetime(2026, 12, 1, 12, tzinfo=datetime.timezone.utc)

        def warning(value, **changes):
            row = dict({"type": "result", "result": "ok", "credential_expires_at": value}, **changes)
            return budget.login_warning(json.dumps(row), now=now)

        self.assertIn("within 10 days", warning("2026-12-11T14:00:00+02:00"))
        self.assertEqual(warning("2026-12-11T14:00:00.001+02:00"), "")
        self.assertIn("within 1 day ", warning("2026-12-02T12:00:00Z"))
        self.assertIn("3 days earlier", warning("2026-12-02T12:00:00Z"))
        self.assertIn("past", warning("2026-12-01T12:00:00Z"))
        for invalid in (None, True, [], {}, 1796112000, "1796112000", "2026-12-02", "2026-12-02T12:00:00",
                        "2026-12-02T12:00:00-00:00", "2026-12-02T12:00:00+01:65", "2026-11-31T12:00:00Z"):
            self.assertEqual(warning(invalid), "")
        expiry = "2026-12-02T12:00:00Z"
        self.assertEqual(warning(expiry, type="assistant"), "")
        self.assertEqual(warning(None, result=json.dumps({"credential_expires_at": expiry})), "")
        row = json.dumps(dict(type="result", credential_expires_at=expiry, result="ok"))
        for text in (row + "\n{}", row + "\ncut off", row + "\n" + "[" * 2000, "", None):
            self.assertEqual(budget.login_warning(text, now=now), "")

    def test_login_status_expiry(self):  # T-10930: `claude auth status` is a multi-line JSON with loginExpiresAt
        from sampo import budget
        now = datetime.datetime(2026, 12, 1, 12, tzinfo=datetime.timezone.utc)

        def status(value, **changes):
            return budget.status_warning(json.dumps(dict({"loggedIn": True, "loginExpiresAt": value}, **changes),
                                                    indent=2), now=now)
        self.assertIn("within 1 day ", status("2026-12-02T11:00:00.407Z"))  # 23 h left
        self.assertIn("3 days earlier", status("2026-12-02T11:00:00.407Z"))
        self.assertIn("past", status("2026-12-01T11:00:00.000Z"))
        self.assertEqual(status("2027-01-15T11:43:48.407Z"), "")  # 45 days out: nothing to say
        for bad in (None, 1796112000, "2026-12-02", "2026-12-02T12:00:00-00:00", "2026-11-31T12:00:00Z"):
            self.assertEqual(status(bad), "")
        self.assertEqual(budget.status_warning("not json", now=now), "")
        self.assertEqual(budget.status_warning("[1, 2]", now=now), "")
        self.assertEqual(budget.status_warning(json.dumps({"loggedIn": True, "result": "loginExpiresAt"}), now=now), "")


class ByRole(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        from sampo import budget, core, cost
        self.p = core.find_project(self.repo)
        self.budget, self.cost = budget, cost

    def record(self, feature, usd, **kw):
        self.budget.record(feature, usd, project=self.p.slug, **kw)

    def test_cli_keeps_unpriced_and_unknown_outcomes_visible_across_worker_roles(self):
        self.record("run", None, detail="T-4")
        self.record("run.build", 0.75, detail="T-4", child={"pool_finished": True})
        self.record("run.build", 1.25, detail="T-4", child={"pool_finished": False})
        self.record("run.land", 0, child={"pool_finished": False})
        self.record("run.chores", None, runs=3, child={"pool_finished": True})
        self.budget.record("run.build", 50, project="elsewhere")
        self.record("other", 99)
        got = json.loads(self.fm("cost", "--by-role", "--json").stdout)["by_role"]
        self.assertEqual((got["build"]["runs"], got["build"]["usd"], got["build"]["finished"]), (3, 2.0, 1))
        self.assertEqual((got["build"]["unknown"], got["build"]["unpriced"]), (1, 1))
        self.assertEqual((got["land"]["runs"], got["land"]["finished"]), (1, 0))
        self.assertEqual((got["chores"]["runs"], got["chores"]["finished"]), (3, 1))
        self.assertEqual(got["review"]["runs"], 0)
        text = self.fm("cost", "--by-role").stdout
        for word in ("plan", "build", "land", "chores", "unpriced", "unknown", "$2.00"):
            self.assertIn(word, text)

    def test_repeated_plans_keep_estimated_debits_separate(self):
        self.record("run-plan", 1.1, detail="T-5")
        self.record("run-plan", 0.6, detail="T-5 (timeout)", child={"estimated": True})
        self.record("run-plan", 0.3, child={"task": "T-5"})
        self.record("run-plan", 0.2, detail="batch")
        self.record("review", 0.7, detail="T-5")
        got = self.cost.by_role(self.p, 1)
        self.assertEqual((got["plan"]["tasks"], got["plan"]["repeats"], got["plan"]["runs"]), (1, 2, 4))
        self.assertEqual((got["plan"]["usd"], got["plan"]["estimated_usd"]), (1.6, 0.6))
        self.assertEqual(got["review"]["usd"], 0.7)

    def test_shared_call_charges_once_and_counts_each_distinct_participant(self):
        self.record("run-plan", 0.25, detail="T-5")
        self.record("run-plan", 1.0, child={"task_group": ["T-5", "T-6", "T-6", {"bad": 1}]})
        self.record("run-plan", 0.5, child={"task_group": "T-6"})
        p = self.cost.by_role(self.p, 1)["plan"]
        self.assertEqual((p["runs"], p["usd"], p["tasks"], p["repeats"]), (3, 1.75, 2, 1))

    def test_invalid_data_never_becomes_price_or_success(self):
        rows = [{"project": self.p.slug, "feature": "run.build", "usd": value, "runs": True, "pool_finished": 1}
                for value in (True, -1, 10**400, float("nan"), None)]
        rows.append({"project": self.p.slug, "feature": []})
        with mock.patch.object(self.budget, "ledger", return_value=rows) as ledger:
            got = self.cost.by_role(self.p, 1)["build"]
        ledger.assert_called_once_with(1, limit=None)
        self.assertEqual((got["runs"], got["usd"], got["unpriced"], got["finished"]), (5, 0, 5, 0))

    def test_login_advisory_stays_on_stderr_and_does_not_change_spend(self):
        from sampo import serve
        expiry = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=7)
        output = json.dumps(dict(type="result", result="private", total_cost_usd=0.5, credential_expires_at=expiry.isoformat()))
        with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            for claude in (True, False):
                self.assertEqual(serve._record_session(self.p, "T-1", output, claude=claude), (0.5, 0))
            self.assertEqual(err.getvalue().count("within 7 days"), 1)
            self.assertNotIn("private", err.getvalue())
        rows = self.budget.ledger(1)
        self.assertEqual([r["usd"] for r in rows], [0.5, 0.5])
        self.assertNotIn(expiry.isoformat(), json.dumps(rows))

    def test_worker_spend_preserves_failed_attempts_and_unconfirmed_landings(self):
        from sampo import serve
        for finished in (True, False):
            serve._record_session(self.p, "T-1", "plain output", finished=finished)
        rec = {"land": 0.0, "review": 0.0}
        for result in ("accepted: queued", "kept in lane: awaiting proof", "nothing to merge", "merged into trunk"):
            with mock.patch.object(serve, "_integrate", return_value=result):
                self.assertEqual(serve._timed_land(self.p, "T-1", "lane", rec), result)
        with mock.patch.object(serve, "_integrate", side_effect=ValueError("failed")), self.assertRaises(ValueError):
            serve._timed_land(self.p, "T-1", "lane", rec)
        rows = self.cost.by_role(self.p, 1)
        self.assertEqual((rows["build"]["runs"], rows["build"]["finished"]), (2, 1))
        self.assertEqual((rows["land"]["runs"], rows["land"]["finished"]), (5, 1))
        self.assertEqual([r["feature"] for r in self.budget.ledger(1)], ["run.build"] * 2 + ["run.land"] * 5)

    def test_land_receipt_failure_cannot_change_the_result(self):
        from sampo import serve
        with mock.patch.object(serve, "_integrate", return_value="merged into trunk"), \
                mock.patch.object(self.budget, "record", side_effect=OSError("busy")) as rec:
            result = serve._timed_land(self.p, "T-1", "lane", {"land": 0.0, "review": 0.0})
        self.assertEqual(result, "merged into trunk")
        self.assertEqual(rec.call_count, 1)

    def test_invalid_window(self):
        for days in ("0", "-1", "nan", "inf"):
            result = self.fm("cost", "--by-role", "--days", days, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)

    def test_group_limit_counts_old_and_new_builder_rows_exactly_once(self):
        self.budget.set_spend("builder", 0.50, project=self.p.slug)
        self.record("builder", 0.10)
        self.record("run", 0.20, child={"role": "builder"})
        self.record("run", 5.0, child={"role": "research"})
        self.record("run.build", 0.15, child={"role": "builder"})
        self.assertEqual(self.budget.spent_in("builder", self.p.slug, "day"), 0.45)
        self.assertIn("builder", self.budget.spend_refusal("builder", self.p.slug, 0.1))
        self.assertEqual(self.budget.estimate("builder", 1, 9), 0.15)
        self.assertEqual(self.cost.by_role(self.p, 1)["build"]["usd"], 0.45)
