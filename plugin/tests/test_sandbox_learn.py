"""T-3234. Job destinations use the same public-address safeguards before they can be proposed."""
import contextlib
import unittest
from unittest import mock

import helpers  # noqa: F401  Sampo test bootstrap
from sampo import sandbox as sb


class EmbeddedDestinations(unittest.TestCase):
    def vet(self, addresses, allow):
        answers = [(0, 0, 0, "", (ip, 443)) for ip in addresses]
        with mock.patch.object(sb.socket, "getaddrinfo", return_value=answers) as resolver:
            verdict = sb.vet("fixture.example", 443, allow)
            resolver.assert_called_once()
        return verdict

    def test_link_local_through_a_gateway_is_refused_even_with_an_explicit_port(self):
        for target in ("64:ff9b::a9fe:a9fe", "2002:a9fe:a9fe::1", "::ffff:169.254.169.254"):
            with self.subTest(address=target):
                self.assertFalse(self.vet(["8.8.8.8", target], ["fixture.example:443"])[0])

    def test_a_private_address_requires_an_exact_name_and_port(self):
        for target in ("10.0.0.7", "64:ff9b::a00:7", "2002:a00:7::1"):
            for entry in ("fixture.example", "*.example:443"):
                with self.subTest(address=target, entry=entry):
                    self.assertFalse(self.vet([target], [entry])[0])
        self.assertEqual(self.vet(["10.0.0.7"], ["fixture.example:443"]), (True, "", ["10.0.0.7"]))
        self.assertEqual(self.vet(["8.8.8.8"], ["*.example:443"]), (True, "", ["8.8.8.8"]))

    def test_empty_dns_answer_does_not_authorize_a_connection(self):
        self.assertFalse(self.vet([], ["fixture.example:443"])[0])


class PrivateProxySocket(unittest.TestCase):
    def test_a_deep_job_temp_directory_still_holds_the_socket_bound_into_the_job(self):
        import os
        import socket
        import stat
        import subprocess
        import tempfile
        from sampo import core
        if not hasattr(os, "O_PATH") or not os.path.isdir("/proc/self/fd"):
            self.skipTest("the job tier uses Linux")

        def bind(address, handler):
            with socket.socket(socket.AF_UNIX) as sock:
                sock.bind(address)  # kernel pathname limit, no listener or connection
            return mock.Mock()

        def command(*args, net_dir, **kw):
            self.assertEqual(os.path.dirname(net_dir), deep)
            self.assertTrue(stat.S_ISSOCK(os.stat(os.path.join(net_dir, "proxy.sock")).st_mode))
            return ["fixture"]

        with tempfile.TemporaryDirectory() as root:
            deep = os.path.join(root, "ä" * 60)
            os.mkdir(deep)
            child = subprocess.CompletedProcess([], 0, stderr="")
            with mock.patch.object(tempfile, "tempdir", deep), mock.patch.object(sb, "argv", side_effect=command), \
                    mock.patch.object(sb, "_Proxy", side_effect=bind), mock.patch.object(sb.threading, "Thread"), \
                    mock.patch.object(core, "find_project", return_value=None), \
                    mock.patch.object(sb, "available", return_value=(True, "")), \
                    mock.patch.object(sb, "_beside", return_value=contextlib.nullcontext(0.0)), \
                    mock.patch.object(sb.subprocess, "run", return_value=child) as run:  # the turn beside the checkout asks git: not here
                self.assertIs(sb.run(["fixture"], root, net="allow"), child)
            run.assert_called_once()
            self.assertEqual(os.listdir(deep), [])


class LedgerLogsHostsAndDenials(helpers.ForemanTestCase):
    def setUp(self):
        super().setUp()
        from sampo import core
        self.fm("init")
        self.project = core.find_project(self.repo)

    def job(self, events, *, interrupted=False):
        from contextlib import ExitStack
        import subprocess
        from sampo import core
        child = subprocess.CompletedProcess([], 0, stderr="")
        with ExitStack() as stack:
            for name in ("_Proxy", "argv", "_tidy", "_before"):
                stack.enter_context(mock.patch.object(sb, name))
            stack.enter_context(mock.patch.object(sb, "available", return_value=(True, "fixture")))
            stack.enter_context(mock.patch.object(sb, "_handler", side_effect=lambda allow, log: log.extend(events)))
            stack.enter_context(mock.patch.object(sb.threading, "Thread"))
            stack.enter_context(mock.patch.object(core, "find_project", return_value=self.project))
            stack.enter_context(mock.patch.object(sb.subprocess, "run", return_value=child,
                                                   side_effect=TimeoutError if interrupted else None))
            return sb.run(["example", "private argument"], self.repo, net="allow", allow=["public.example"])

    def test_job_records_vetted_hosts_and_denials_and_keeps_public_api(self):
        events = [("public.example", 443, True, "", ["8.8.8.8"]),
                  ("denied.example", 80, False, "not on the allowlist", None),
                  ("secret@invalid.example", 80, False, "private reason", None)]
        result = self.job(events)
        self.assertEqual(result.net, [row[:4] for row in events])
        self.assertIn("denied.example:80", result.stderr)
        from sampo import core
        row, = core.ledger_tail(self.project, kinds=("sandbox_job",))
        self.assertEqual(row["data"]["denied"], 2)
        self.assertIn("denied.example", str(row))
        for hidden in ("private reason", "private argument", "secret@"):
            self.assertNotIn(hidden, str(row))
        before = core.read_meta(self.project).get("sandbox")
        self.assertEqual(self.fm_json("sandbox", "learn", "--json"), ["public.example:443"])
        self.assertEqual(before, core.read_meta(self.project).get("sandbox"))

    def test_the_job_report_cannot_emit_controls_or_make_a_clipped_name_into_ledger_evidence(self):
        from sampo import core
        prefix = ("a" * 62 + ".") * 3 + "b" * 56 + ".example"
        result = self.job([("bad\x1bname.example", 443, False, "reason\nline", None),
                           (prefix + ".more", 443, False, "x" * 300, None),
                           (prefix + ".more", 80, True, "", ["8.8.8.8"])])
        self.assertEqual(result.net[0], ("bad?name.example", 443, False, "reason?line"))
        self.assertEqual(result.net[1], (prefix, 443, False, "x" * 253))
        self.assertEqual(result.stderr.splitlines(), ["sampo sandbox: refused bad?name.example:443 (reason?line)",
                                                      f"sampo sandbox: refused {prefix}:443 ({'x' * 253})"])
        row, = core.ledger_tail(self.project, kinds=("sandbox_job",))
        self.assertEqual(row["data"]["hosts"], [])
        self.assertEqual(sb.learn(self.project), [])

    def test_an_interrupted_job_keeps_its_observations_and_a_ledger_failure_cannot_replay_it(self):
        from sampo import core
        events = [("8.8.4.4", 443, False, "not on the allowlist", None)]
        with self.assertRaises(TimeoutError):
            self.job(events, interrupted=True)
        self.assertEqual(sb.learn(self.project), ["8.8.4.4:443"])
        with mock.patch.object(core, "log_event", side_effect=OSError("read-only")) as log:
            self.assertEqual(self.job(events).returncode, 0)
        log.assert_called_once()
        self.assertFalse(log.call_args.kwargs["wait"])


class NeverProposesPrivateRange(unittest.TestCase):
    def test_only_observed_public_answers_and_literal_public_denials_qualify_without_dns(self):
        from sampo import core
        events = [("registry.example", 443, True, "", ["8.8.8.8"])] * 2
        for ip in ("10.0.0.1", "::1", "169.254.169.254", "fe80::1", "::ffff:127.0.0.1", "224.0.0.5",
                   "64:ff9b::a9fe:a9fe", "2002:a9fe:a9fe::1", "100.64.0.1", "168.63.129.16"):
            events.extend([(ip, 443, False, "not on the allowlist", None),
                           ("mixed.example", 443, True, "", ["8.8.8.8", ip])])
        events.extend([("none.example", 443, True, "", []), ("loop.local", 443, True, "", ["8.8.8.8"]),
                       ("registry.example", 443, False, "not on the allowlist", None),
                       ("unverified.example", 443, False, "not on the allowlist", None),
                       ("2606:4700:4700::1111", 8443, False, "not on the allowlist", None)])
        with mock.patch.object(sb.socket, "getaddrinfo", side_effect=AssertionError("learn queried DNS")), \
                mock.patch.object(core, "log_event") as log:
            sb._record_job(object(), events)
            record = log.call_args.kwargs["data"]
            self.assertEqual(record["requests"], len(events))
            with mock.patch.object(core, "ledger_tail", return_value=[{"data": record}]):
                self.assertEqual(sb.learn(object()), ["[2606:4700:4700::1111]:8443", "registry.example:443"])

    def test_a_private_answer_withdraws_a_prior_hint_and_malformed_evidence_does_not_count(self):
        from sampo import core
        with mock.patch.object(core, "log_event") as log:
            sb._record_job(object(), [("changed.example", 443, True, "", ["8.8.8.8"]),
                                      ("changed.example", 443, True, "", ["127.0.0.1"])])
            rows = [{"data": log.call_args.kwargs["data"]}, {"data": 1}, {"data": {"hosts": [None, {}]}}]
            with mock.patch.object(core, "ledger_tail", return_value=rows):
                self.assertEqual(sb.learn(object()), [])

    def test_a_private_answer_withdraws_public_hints_for_that_name_on_other_ports(self):
        from sampo import core
        with mock.patch.object(core, "log_event") as log:
            sb._record_job(object(), [("changed.example", 443, True, "", ["8.8.8.8"]),
                                      ("stable.example", 443, True, "", ["8.8.8.8"])])
            sb._record_job(object(), [("CHANGED.example.", 80, True, "", ["10.0.0.1"])])
        rows = [{"data": call.kwargs["data"]} for call in log.call_args_list]
        with mock.patch.object(sb.socket, "getaddrinfo", side_effect=AssertionError("learn queried DNS")):
            for order in (rows, rows[::-1]):
                with mock.patch.object(core, "ledger_tail", return_value=order):
                    self.assertEqual(sb.learn(object()), ["stable.example:443"])

    def test_a_held_answer_beyond_the_endpoint_cap_withdraws_earlier_public_evidence(self):
        from sampo import core
        public = [("changed.example", 443, True, "", ["8.8.8.8"]),
                  ("stable.example", 443, True, "", ["8.8.8.8"])]
        noise = [(f"unused-{i}.example", 443, False, "not on the allowlist", None) for i in range(64)]
        for prior, held in ((False, ("CHANGED.example.", 80, True, "", ["10.0.0.1"])),
                            (True, ("changed.example", 80, False, "not a public address", None))):
            with self.subTest(prior=prior), mock.patch.object(core, "log_event") as log, \
                    mock.patch.object(sb.socket, "getaddrinfo", side_effect=AssertionError("learn queried DNS")):
                if prior:
                    sb._record_job(object(), public)
                noisy = ([] if prior else public) + noise + [held]
                sb._record_job(object(), noisy)
                events = [{"data": core.cap_payload(call.kwargs["data"])} for call in log.call_args_list]
                last = events[-1]["data"]
                self.assertEqual((last["requests"], len(last["hosts"])), (len(noisy), 64))
                self.assertEqual(last["denied"], 64 + int(not held[2]))
                with mock.patch.object(core, "ledger_tail", return_value=events):
                    self.assertEqual(sb.learn(object()), ["stable.example:443"])

    def test_an_unrecordable_held_answer_cannot_restore_a_hint_from_an_earlier_job(self):
        from sampo import core
        hosts = [f"changed-{i}.example" for i in range(65)]
        with mock.patch.object(core, "log_event") as log:
            sb._record_job(object(), [(hosts[-1], 443, True, "", ["8.8.8.8"])])
            sb._record_job(object(), [(host, 80, True, "", ["10.0.0.1"]) for host in hosts])
        events = [{"data": core.cap_payload(call.kwargs["data"])} for call in log.call_args_list]
        self.assertEqual(len(events[-1]["data"]["hosts"]), 64)
        with mock.patch.object(core, "ledger_tail", return_value=events):
            self.assertEqual(sb.learn(object()), [])

    def test_a_noisy_job_cannot_fill_the_ledger_with_distinct_names(self):
        from sampo import core
        events = [(f"sample-{i}.example", 443, False, "not on the allowlist", None) for i in range(400)]
        with mock.patch.object(core, "log_event") as log:
            sb._record_job(object(), events)
        log.assert_called_once()
        data = log.call_args.kwargs["data"]
        self.assertEqual((len(data["hosts"]), data["requests"], data["denied"]), (64, 400, 400))
