"""Where the package sends an API key: never over plain http beyond loopback, never to a process that is not the engine
it launched (T-12981 review 2)."""
import os
import subprocess
import sys
import unittest
from unittest import mock

from orchestrator.tests.fake_engine import FakeEngine
from orchestrator import _http, bench, engines, gateway, tune

HERE = os.path.dirname(__file__)

LAN_HTTP = "http://192.168.1.50:8000"
LAN_HTTPS = "https://192.168.1.50:8000"


class PlainHttpTests(unittest.TestCase):
    def test_a_key_is_refused_over_http_beyond_loopback(self):
        for url in (LAN_HTTP, "http://box.lan:8000", "http://0.0.0.0:1", "http://[fe80::1]:8000"):
            with self.assertRaises(ValueError, msg=url) as cm:
                _http.auth_headers("k-secret", url)
            self.assertIn("https", str(cm.exception))
            self.assertNotIn("k-secret", str(cm.exception))

    def test_loopback_http_and_https_anywhere_carry_the_key(self):
        for url in ("http://127.0.0.1:8000", "http://localhost:8000", "http://[::1]:8000", LAN_HTTPS):
            self.assertEqual(_http.auth_headers("k", url)["authorization"], "Bearer k", url)

    def test_no_key_is_no_headers_whatever_the_scheme(self):
        self.assertEqual(_http.auth_headers(None, LAN_HTTP), {})
        self.assertEqual(_http.auth_headers("", LAN_HTTP), {})

    def test_health_capabilities_and_bench_send_nothing_for_a_keyed_plain_lan_url(self):
        with mock.patch.object(_http, "connect", side_effect=AssertionError("connected")):
            h = engines.health(LAN_HTTP, api_key="k-secret")
            c = engines.capabilities(LAN_HTTP, "m", api_key="k-secret")
            r = bench.run_bench(LAN_HTTP, "m", bench.build_workload(agents=1, turns=1), 1, api_key="k-secret", timeout=1)
        self.assertFalse(h["ok"])
        self.assertIn("https", h["error"])
        self.assertIn("https", c["error"])
        self.assertEqual((r["errors"], r["n"]), (1, 1))
        self.assertIn("https", r["error_samples"][0])

    def test_a_gateway_upstream_with_a_key_needs_https_beyond_loopback(self):
        with self.assertRaises(gateway.GatewayError) as cm:
            gateway.Upstream("lan", LAN_HTTP, 2, "k-secret")
        self.assertIn("https", str(cm.exception))
        self.assertNotIn("k-secret", str(cm.exception))
        gateway.Upstream("lan", LAN_HTTPS, 2, "k-secret")
        gateway.Upstream("here", "http://127.0.0.1:8000", 2, "k-secret")
        gateway.Upstream("lan-open", LAN_HTTP, 2, "")  # no key held: the client's own auth passes through as before


class LauncherKeyTests(unittest.TestCase):
    def sleeper(self, config, host, port):
        return [sys.executable, "-c", "import time; time.sleep(60)"]

    def test_a_process_squatting_the_port_never_sees_the_key_and_is_not_reported_ready(self):
        with FakeEngine() as squatter:
            port = int(squatter.endpoint.rsplit(":", 1)[1])
            launcher = tune.ProcessLauncher(self.sleeper, ready_timeout=20, api_key="k-secret")
            ctx = launcher({})
            with mock.patch.object(tune, "free_port", return_value=port):
                with self.assertRaises(tune.LaunchError) as cm:
                    ctx.__enter__()
            seen = [headers for _, headers, _ in squatter.log]
        self.assertIn("not the engine it launched", str(cm.exception))
        self.assertNotIn("k-secret", str(cm.exception))
        self.assertTrue(seen, "the squatter was probed (so the probe, not a timeout, is what was refused)")
        for headers in seen:
            self.assertNotIn("authorization", {k.lower() for k in headers})
            self.assertNotIn("x-api-key", {k.lower() for k in headers})
        self.assertIsNotNone(ctx.proc.poll(), "the launched process is stopped")

    def test_an_interrupt_while_waiting_for_readiness_stops_the_engine(self):
        ctx = tune.ProcessLauncher(self.sleeper, ready_timeout=20, api_key="k-secret")({})
        # (patching time.sleep itself would also break Popen.wait inside the stop, which sleeps in a loop)
        with mock.patch.object(tune.engines, "health", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                ctx.__enter__()
        self.assertIsNotNone(ctx.proc.poll(), "the engine is stopped, not left running after Ctrl-C")

    def test_the_engine_it_launched_is_ready_with_a_key_set(self):
        argv = lambda c, h, p: [sys.executable, os.path.join(HERE, "fake_engine.py"), "--port", str(p)]  # noqa: E731
        with tune.ProcessLauncher(argv, ready_timeout=120, api_key="k-secret")({}) as endpoint:
            self.assertTrue(engines.health(endpoint)["ok"])

    def test_an_engine_run_by_a_wrapper_counts_as_launched(self):
        fake = os.path.join(HERE, "fake_engine.py")
        code = f"import subprocess,sys,time; subprocess.Popen([sys.executable, {fake!r}, '--port', sys.argv[1]]); time.sleep(60)"
        argv = lambda c, h, p: [sys.executable, "-c", code, str(p)]  # noqa: E731
        with tune.ProcessLauncher(argv, ready_timeout=120, api_key="k")({}) as endpoint:
            self.assertTrue(engines.health(endpoint)["ok"])

    def test_an_engine_that_wants_a_key_for_the_probe_is_still_ready(self):
        # the probe sends no key, so a 401 from /v1/models means "up, and it wants auth", not "not ready"
        answers = {"ok": False, "status": 401, "models": [], "secs": 0.0, "error": "status 401"}
        launcher = tune.ProcessLauncher(self.sleeper, ready_timeout=20, api_key="k-secret")
        ctx = launcher({})
        with mock.patch.object(tune.engines, "health", return_value=answers) as hp, mock.patch.object(tune, "owns_port", return_value=True):
            endpoint = ctx.__enter__()
        try:
            self.assertTrue(endpoint.startswith("http://127.0.0.1:"))
            self.assertNotIn("api_key", hp.call_args.kwargs)
        finally:
            ctx.__exit__()

    def test_a_status_500_is_not_ready(self):
        answers = {"ok": False, "status": 500, "models": [], "secs": 0.0, "error": "status 500"}
        ctx = tune.ProcessLauncher(self.sleeper, ready_timeout=1)({})
        with mock.patch.object(tune.engines, "health", return_value=answers), mock.patch.object(tune, "owns_port", return_value=True):
            with self.assertRaises(tune.LaunchError) as cm:
                ctx.__enter__()
        self.assertIn("not ready", str(cm.exception))

    def test_owns_port_reads_the_listener_inode_against_the_process_tree(self):
        with FakeEngine() as e:
            port = int(e.endpoint.rsplit(":", 1)[1])
            self.assertTrue(tune.owns_port(os.getpid(), port), "this test process holds the listener")
            other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
            try:
                self.assertFalse(tune.owns_port(other.pid, port), "an unrelated process does not")
            finally:
                other.kill()
                other.wait()
        self.assertFalse(tune.owns_port(os.getpid(), port), "nothing listens once the engine stopped")


if __name__ == "__main__":
    unittest.main()
