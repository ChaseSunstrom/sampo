"""T-2684: _notify records each delivery's result; fm doctor warns after three failures in a row."""
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import doctor
from sampo import serve


class NotifyDeliveryCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_three_failures_warn_and_a_success_resets(self):
        self.assertIn("no notify command", doctor.check_notify([self.p]).detail)
        self.fm("notify", "exit 1")
        for _ in range(2):
            serve._notify(self.p, "x")
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")
        serve._notify(self.p, "x")
        r = doctor.check_notify([self.p])
        self.assertEqual(r.status, "WARN")
        self.assertIn("exit 1", r.detail)
        self.assertEqual(c.read_meta(self.p)["notify_result"]["fails"], 3)
        self.fm("notify", "true")
        serve._notify(self.p, "x")
        self.assertEqual(c.read_meta(self.p)["notify_result"]["fails"], 0)
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")

    def test_a_senders_error_is_kept_without_the_users_private_words(self):  # T-10555 review
        from sampo import cli
        from sampo.connectors import gateway
        said = "no route from /home/someone/x to orchardhost"
        failed = gateway.Result("failed", error=said)
        self.fm("notify", "true")
        c.update_meta(self.p, notify_to=[{"connector": "box", "action": "one", "args": {}}])
        with mock.patch.object(c, "private_terms", return_value=["orchardhost"]), \
                mock.patch.object(cli, "guard_stored", side_effect=c.PolicyError(said)), \
                mock.patch("sampo.connectors.registry.get"), \
                mock.patch.object(serve, "_notify_args", return_value={}), mock.patch.object(gateway, "call", return_value=failed):
            serve._notify(self.p, "x")
            row = gateway._ledger_event("box", "one", "role:notify", failed, {}, "1", "call")
        meta = c.read_meta(self.p)
        for where, text in (("command", meta["notify_result"]["error"]), ("ledger", row["error"]),
                            ("target", meta["notify_to_result"]["box"]["error"])):
            with self.subTest(where=where):
                self.assertIn("no route from ~/x to ", text)
                self.assertNotIn("orchardhost", text)

    def test_command_replacement_resets_only_its_own_streak(self):
        self.fm("notify", "exit 1")
        old = {"fails": 3, "error": "exit 1", "ok": False, "at": c.now()}
        others = {"box": {"fails": 2, "error": "latest", "ok": False}}
        c.update_meta(self.p, notify_result=old, notify_to_result=others)
        self.fm("notify", "exit 1")
        self.assertEqual(c.read_meta(self.p)["notify_result"], old)
        self.assertEqual(doctor.check_notify([self.p]).status, "WARN")
        self.fm("notify", "exit 2")
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")
        self.assertFalse(c.read_meta(self.p).get("notify_result"))
        self.assertEqual(c.read_meta(self.p)["notify_to_result"], others)
        self.assertEqual(c.read_meta(self.p)["notify_previous_result"], {k: old[k] for k in ("at", "ok", "fails")})
        serve._notify(self.p, "sample")
        self.assertEqual(c.read_meta(self.p)["notify_result"]["fails"], 1)

    def test_late_old_success_does_not_clear_a_new_commands_failures(self):
        self.fm("notify", "true")
        latest = {"fails": 3, "error": "exit 1", "ok": False, "at": c.now()}

        def replace(*a, **kw):
            self.fm("notify", "exit 1")
            c.update_meta(self.p, notify_result=latest)
            return mock.Mock(returncode=0)

        with mock.patch.object(serve, "subprocess", wraps=serve.subprocess) as proc:
            proc.run.side_effect = replace
            serve._notify(self.p, "sample")
            proc.run.assert_called_once()
        self.assertEqual(c.read_meta(self.p)["notify_result"], latest)

    def test_a_late_failure_cannot_return_after_disable_then_reenable(self):
        self.fm("notify", "exit 1")
        c.update_meta(self.p, notify_result={"fails": 2, "error": "exit 1", "ok": False})

        def restart(*a, **kw):
            self.fm("notify", "--off")
            self.fm("notify", "exit 1")
            return mock.Mock(returncode=1)

        with mock.patch.object(serve, "subprocess", wraps=serve.subprocess) as proc:
            proc.run.side_effect = restart
            serve._notify(self.p, "sample")
            proc.run.assert_called_once()
        self.assertFalse(c.read_meta(self.p).get("notify_result"))
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")


class DeliveryHealth(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_only_actual_deliveries_affect_each_channels_streak(self):
        targets = [{"connector": name} for name in ("box", "other")]
        c.update_meta(self.p, notify_to=targets, notify="true", notify_result={"fails": 2, "ok": False})
        observed = serve._targets_by_name(targets)

        def record(**results):
            serve._record_targets(self.p, results, observed)
            return doctor.check_notify([self.p])

        failure, success, held = ("boom", False), (None, False), ("held for a person", True)
        self.assertEqual(record(box=failure, other=failure).status, "PASS")
        self.assertEqual(record(box=failure, other=failure).status, "PASS")
        self.assertEqual(record(box=held, other=success).status, "PASS")
        warning = record(box=failure, other=failure)
        self.assertEqual(warning.status, "WARN")
        self.assertIn("box failed 3 in a row", warning.detail)
        self.assertIn("boom", warning.detail)
        self.assertNotIn("other", warning.detail)
        self.assertEqual(record(box=success, other=failure).status, "PASS")
        self.assertIn("other failed 3 in a row", record(other=failure).detail)

    def test_removed_targets_and_successful_or_malformed_results_do_not_make_a_streak(self):
        c.update_meta(self.p, notify_to=[{"connector": "kept"}], notify_to_result={
            "old": {"fails": 3, "ok": False}, "kept": {"fails": 3, "ok": True}})
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")
        c.update_meta(self.p, notify="true", notify_result=["bad"], notify_to_result={"kept": {"fails": "3"}})
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")
        c.update_meta(self.p, notify_result={"fails": 3, "ok": True})
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")

    def test_a_warning_never_displays_the_command_arguments_or_unfiltered_diagnostics(self):
        c.update_meta(self.p, notify="send 'retired-payload'", notify_result={"ok": False, "fails": 3, "error": "exit 2"},
                      notify_to_result={"box": {"fails": 3, "ok": False,
                                                 "error": "fixtureterm /home/fixture/m a@b.invalid --token local-value"}})
        before = c.read_meta(self.p)
        with mock.patch.object(c, "private_terms", return_value=["fixtureterm"]):
            r = doctor.check_notify([self.p])
        self.assertEqual("WARN", r.status)
        self.assertIn("exit 2", r.detail)
        self.assertIn("box", r.detail)
        for word in ("retired-payload", "fixtureterm", "/home/fixture", "a@b.invalid", "local-value"):
            self.assertNotIn(word, r.detail)
        with mock.patch.object(c, "private_terms", side_effect=c.PrivateTermsUnreadable("sensitive detail")):
            warning = doctor.check_notify([self.p])
            self.assertEqual(warning.status, "WARN")
            for word in ("box", "fixtureterm", "sensitive detail"):
                self.assertNotIn(word, warning.detail)
        self.assertEqual(c.read_meta(self.p), before)

    def test_many_failed_channels_leave_a_bounded_warning(self):
        c.update_meta(self.p, notify_to_result={f"box{i}": {"fails": 3, "ok": False, "error": "boom"} for i in range(500)})
        warning = doctor.check_notify([self.p])
        self.assertEqual(warning.status, "WARN")
        self.assertLess(len(warning.detail), 1500)
        self.assertIn("more", warning.detail)


class PendingAskHealth(ForemanTestCase):
    """Only the currently pending chat asks have the prompt hook's expiry rule."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.at = "2026-01-01T00:00:00Z"
        self.expiry = c.parse_ts(self.at).timestamp() + c.APPROVAL_TTL
        self.ask = {"task": "T-0042", "at": self.at, "session": "fixture-session", "allow": ["publish"],
                    "why": "confidential phrase", "pin": "private-plugin", "claude": "private-process"}

    def check(self, offset=0):
        with mock.patch.object(doctor.time, "time", return_value=self.expiry + offset):
            return doctor.check_notify([self.p])

    def test_expiry_matches_the_hook_but_never_consumes_or_discloses_the_request(self):
        before = c.update_meta(self.p, pending_approvals=[self.ask])
        self.assertEqual(self.check(-1).status, "PASS")
        with mock.patch.object(c, "write_meta", side_effect=AssertionError("diagnostics must not mutate requests")):
            warning = self.check()
            self.assertEqual(self.check(1).detail, warning.detail)
        self.assertEqual(warning.status, "WARN")
        self.assertIn("expired", warning.detail)
        self.assertIn("T-0042", warning.detail)
        self.assertIn("sampo todo", warning.detail)
        for private in ("fixture-session", "publish", "confidential", "private-plugin", "private-process", "reply", "yes"):
            self.assertNotIn(private, warning.detail)
        self.assertEqual(before, c.read_meta(self.p))

    def test_a_new_request_for_the_task_supersedes_the_old_one_and_answers_disappear(self):
        fresh = dict(self.ask, at="2026-01-01T23:59:59Z", session="reopened", allow=["network"])
        c.update_meta(self.p, pending_approvals=[self.ask, fresh, dict(self.ask, task="T-0050")])
        warning = self.check()
        self.assertEqual(warning.status, "WARN")
        self.assertIn("T-0050", warning.detail)
        self.assertNotIn("T-0042", warning.detail)
        c.update_meta(self.p, pending_approvals=[fresh])
        self.assertEqual(self.check().status, "PASS")
        c.update_meta(self.p, pending_approvals=[])
        self.assertEqual(self.check(2 * c.APPROVAL_TTL).status, "PASS")

    def test_missing_or_malformed_evidence_and_other_decisions_do_not_expire(self):
        c.update_meta(self.p, pending_approvals=[None, {}, dict(self.ask, task="T-01\nsecret"),
                      dict(self.ask, task="T-1", at="unknown"), dict(self.ask, task="T-2", session=None),
                      dict(self.ask, task="T-3", allow=None), dict(self.ask, task="T-4", at=35)],
                      stage_counts={"outward": 9}, gate_grants=[self.ask])
        self.assertEqual(self.check().status, "PASS")

    def test_delivery_failures_cannot_crowd_out_the_latest_pending_requests(self):
        rows = [dict(self.ask, task=f"T-{n}") for n in range(1, 600)]
        c.update_meta(self.p, pending_approvals=rows,
                      notify_to_result={f"box{n}": {"ok": False, "fails": 3, "error": "boom"} for n in range(300)})
        warning = self.check()
        self.assertEqual(warning.status, "WARN")
        self.assertIn("expired", warning.detail)
        self.assertIn("T-599", warning.detail)
        self.assertIn("more", warning.detail)
        self.assertIn("3 in a row", warning.detail)
        self.assertLess(len(warning.detail), 1800)
