"""T-10533 (c4 of T-10492): the generic http connector kind. get (read) and post (send) reach only the hosts on a connector's
allowlist; a loopback or private address is refused unless the connector allows it; the body and the redirects are capped;
the token read from the connector's secret is sent to the host and never appears in a result or a refusal. Every call
runs against the local fake service, never a real one."""
import ipaddress
import json
import os
import time
import urllib.request
from unittest import mock

from helpers import ForemanTestCase

from fixtures import fake_http_service as fhs
from sampo.connectors import http, perms, registry

TOKEN = "tok-live-0123456789abcdefABCDEF"  # pragma: allowlist secret


class Http(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.server, self.base = fhs.start()
        fhs.REQUESTS.clear()
        self.kind = registry.kind("http")
        self.env = {"HTTP_TOKEN": TOKEN}

    def tearDown(self):
        fhs.stop(self.server)
        super().tearDown()

    def cfg(self, **over):
        cfg = {"url": self.base, "allow_private": True}  # the token goes in Authorization as Bearer by default
        cfg.update(over)
        return cfg

    def test_the_kind_registers_with_get_as_read_and_post_as_send(self):
        self.assertEqual(self.kind.actions["get"].access, "read")
        self.assertEqual(self.kind.actions["post"].access, "send")
        self.assertEqual(self.kind.actions["get"].params, ("path",))

    def test_get_sends_the_token_from_the_secret_to_an_allowlisted_host(self):
        out = self.kind.call("get", {"path": "/echo"}, self.cfg(), self.env)
        self.assertEqual(out["status"], 200)
        sent = fhs.REQUESTS[-1]
        self.assertEqual(sent["method"], "GET")
        self.assertEqual(sent["headers"].get("Authorization"), f"Bearer {TOKEN}")

    def test_post_sends_a_json_body_to_the_allowlisted_host(self):
        out = self.kind.call("post", {"path": "/echo", "body": {"text": "hi"}}, self.cfg(), self.env)
        self.assertEqual(out["status"], 200)
        sent = fhs.REQUESTS[-1]
        self.assertEqual(sent["method"], "POST")
        self.assertIn('"text": "hi"', sent["body"])

    def test_private_request_data_is_refused_before_sending(self):
        from sampo import core
        with mock.patch.object(core, "private_terms", return_value=["wombatcorp", "cafélocal"]):
            for args in ({"path": "/echo?q=wombat%63orp"}, {"body": "at /home/example/file"},
                         {"body": {"request": ["cafélocal"]}}, {"body": {"wombatcorp": "data"}}):
                with self.subTest(args=args), self.assertRaisesRegex(registry.ConnectorError, "private"):
                    self.kind.call("post", args, self.cfg(), self.env)
        self.assertEqual(fhs.REQUESTS, [])

    def test_unreadable_private_terms_stop_a_request(self):
        from sampo import core
        with mock.patch.object(core, "private_terms", side_effect=core.PrivateTermsUnreadable("fixture")):
            with self.assertRaisesRegex(registry.ConnectorError, "private"):
                self.kind.call("get", {"path": "/echo"}, self.cfg(), self.env)
        self.assertEqual(fhs.REQUESTS, [])

    def test_an_off_list_host_is_refused_and_nothing_is_sent(self):
        with self.assertRaisesRegex(registry.ConnectorError, "allowlist"):
            self.kind.call("get", {"path": "/echo"}, self.cfg(hosts="api.example.com"), self.env)
        self.assertEqual(fhs.REQUESTS, [])

    def test_a_loopback_address_is_refused_unless_the_connector_allows_it(self):
        with self.assertRaisesRegex(registry.ConnectorError, "loopback|private"):
            self.kind.call("get", {"path": "/echo"}, self.cfg(allow_private=False), self.env)
        self.assertEqual(fhs.REQUESTS, [])

    def test_a_private_address_literal_is_refused_unless_allowed(self):
        with self.assertRaisesRegex(registry.ConnectorError, "private"):
            self.kind.call("get", {"path": "/"}, {"url": "http://10.0.0.1/", "hosts": "10.0.0.1"}, self.env)

    def test_a_non_http_scheme_is_refused(self):
        with self.assertRaisesRegex(registry.ConnectorError, "http or https"):
            self.kind.call("get", {"path": "/"}, {"url": "file:///etc/passwd", "allow_private": True}, self.env)

    def test_the_token_is_never_in_a_result_or_a_failure(self):
        out = self.kind.call("get", {"path": "/fail"}, self.cfg(), self.env)  # the fake echoes the headers back
        self.assertEqual(out["status"], 500)
        self.assertNotIn(TOKEN, repr(out))
        self.assertEqual(fhs.REQUESTS[-1]["headers"].get("Authorization"), f"Bearer {TOKEN}")
        out = self.kind.call("get", {"path": "/echo"}, self.cfg(), self.env)
        self.assertNotIn(TOKEN, repr(out))

    def test_an_oversize_body_is_capped_and_says_so(self):
        out = self.kind.call("get", {"path": "/big"}, self.cfg(max_bytes=1000), self.env)
        self.assertEqual(len(out["body"]), 1000)
        self.assertTrue(out["truncated"])

    def test_an_oversize_post_body_is_refused_before_it_is_sent(self):
        with self.assertRaisesRegex(registry.ConnectorError, "body"):
            self.kind.call("post", {"path": "/echo", "body": "x" * 100}, self.cfg(max_bytes=10), self.env)
        self.assertEqual(fhs.REQUESTS, [])

    def test_a_same_host_redirect_is_followed(self):
        out = self.kind.call("get", {"path": "/redirect-same"}, self.cfg(), self.env)
        self.assertEqual(out["status"], 200)
        self.assertEqual(fhs.REQUESTS[-1]["path"], "/echo")

    def test_a_redirect_to_another_host_is_refused_and_the_token_is_not_sent_there(self):
        with self.assertRaisesRegex(registry.ConnectorError, "redirect"):
            self.kind.call("get", {"path": "/redirect-other"}, self.cfg(hosts=f"127.0.0.1,localhost"), self.env)
        self.assertEqual([r["path"] for r in fhs.REQUESTS], ["/redirect-other"])

    def test_a_redirect_loop_is_stopped_not_followed_forever(self):
        out = self.kind.call("get", {"path": "/loop"}, self.cfg(), self.env)
        self.assertEqual(out["status"], 302)  # urllib refuses the loop itself: an answer, not a send
        self.assertLessEqual(len(fhs.REQUESTS), 5)  # urllib sends one url at most 4 times, plus the first request

    def test_a_post_is_never_redirected(self):
        with self.assertRaisesRegex(registry.ConnectorError, "redirect"):
            self.kind.call("post", {"path": "/redirect-same", "body": "x"}, self.cfg(), self.env)
        self.assertEqual(len(fhs.REQUESTS), 1)

    def test_a_redirect_that_changes_the_scheme_is_refused_before_the_token_goes_on(self):
        req = urllib.request.Request(self.base + "/x")
        handler = http._SameOriginRedirects(("https", "127.0.0.1:443"), {"127.0.0.1"}, True)
        with self.assertRaisesRegex(registry.ConnectorError, "scheme or host"):
            handler.redirect_request(req, None, 302, "Found", {}, "http://127.0.0.1:443/x")

    def test_a_trickling_answer_runs_out_the_timeout(self):
        started = time.monotonic()
        with self.assertRaisesRegex(registry.ConnectorError, "timeout"):
            self.kind.call("get", {"path": "/trickle"}, self.cfg(timeout=0.3), self.env)
        self.assertLess(time.monotonic() - started, 5)

    def test_a_header_trickle_runs_out_the_timeout_too(self):
        started = time.monotonic()
        with self.assertRaisesRegex(registry.ConnectorError, "timeout"):
            self.kind.call("get", {"path": "/trickle-headers"}, self.cfg(timeout=0.3), self.env)
        self.assertLess(time.monotonic() - started, 5)

    def test_a_name_that_turns_private_between_the_check_and_the_dial_is_refused(self):
        public = [ipaddress.ip_address("93.184.216.34")]
        private = [ipaddress.ip_address("127.0.0.1")]
        url = f"http://rebind.test:{self.server.server_address[1]}"
        with mock.patch.object(http, "_resolve", side_effect=[public, private]):
            with self.assertRaisesRegex(registry.ConnectorError, "private"):
                self.kind.call("get", {"path": "/echo"}, {"url": url, "hosts": "rebind.test"}, self.env)
        self.assertEqual(fhs.REQUESTS, [])

    def test_a_dual_stack_name_whose_first_address_refuses_dials_the_next(self):
        # ::1 is checked as allowed (allow_private) and nothing listens there on this port: the dial falls through to 127.0.0.1
        addrs = [ipaddress.ip_address("::1"), ipaddress.ip_address("127.0.0.1")]
        url = f"http://dual.test:{self.server.server_address[1]}"
        with mock.patch.object(http, "_resolve", return_value=addrs):
            out = self.kind.call("get", {"path": "/echo"}, {"url": url, "hosts": "dual.test", "allow_private": True}, self.env)
        self.assertEqual(out["status"], 200)
        self.assertEqual(fhs.REQUESTS[-1]["path"], "/echo")

    def test_an_environment_proxy_is_never_used(self):
        # a proxy that listens nowhere: a request routed through it fails, so the call reaching the fake service proves the bypass
        env = {"HTTP_PROXY": "http://127.0.0.1:9", "http_proxy": "http://127.0.0.1:9", "NO_PROXY": "", "no_proxy": ""}
        with mock.patch.dict(os.environ, env):
            out = self.kind.call("get", {"path": "/echo"}, self.cfg(), self.env)
        self.assertEqual(out["status"], 200)
        self.assertEqual(fhs.REQUESTS[-1]["path"], "/echo")

    def test_a_bad_port_is_a_named_refusal_not_a_crash(self):
        with self.assertRaisesRegex(registry.ConnectorError, "does not parse"):
            self.kind.call("get", {"path": "/"}, {"url": "http://127.0.0.1:99999/"}, self.env)

    def test_an_infinite_cap_is_a_named_refusal(self):
        with self.assertRaisesRegex(registry.ConnectorError, "max_bytes"):
            self.kind.call("get", {"path": "/echo"}, self.cfg(max_bytes=float("inf")), self.env)

    def test_a_refused_url_is_echoed_without_its_user_name_or_password(self):
        with self.assertRaises(registry.ConnectorError) as cm:
            self.kind.call("get", {"path": "/"}, {"url": "ftp://user:hunter2@example.com/"}, self.env)  # pragma: allowlist secret
        self.assertNotIn("hunter2", str(cm.exception))

    def test_a_token_in_an_echo_is_redacted_even_when_it_is_json_escaped(self):
        tricky = 'tok"quote\\back'
        out = self.kind.call("get", {"path": "/echo"}, self.cfg(), {"HTTP_TOKEN": tricky})
        self.assertNotIn(json.dumps(tricky)[1:-1], out["body"])  # the form a JSON echo writes it in
        self.assertNotIn(tricky, out["body"])
        self.assertIn("[redacted]", out["body"])

    def test_through_a_connector_the_secret_ref_supplies_the_token(self):
        conn = registry.Connector("web", "http", self.cfg(), ("HTTP_TOKEN",))
        with mock.patch.object(perms, "allowed", return_value="allow"):
            out = conn.call("get", {"path": "/echo"}, environ={"HTTP_TOKEN": TOKEN},
                            path=os.path.join(self.tmp, "connectors.json"), actor="task:T-10533")
        self.assertEqual(out["status"], 200)
        self.assertEqual(fhs.REQUESTS[-1]["headers"].get("Authorization"), f"Bearer {TOKEN}")
        self.assertNotIn(TOKEN, repr(out))
