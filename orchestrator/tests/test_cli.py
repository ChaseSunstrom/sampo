import contextlib
import io
import json
import os
import socket
import stat
import sys
import tempfile
import threading
import unittest
from unittest import mock

from orchestrator.tests.fake_engine import FakeEngine
from orchestrator import cli, gateway

FAKE = os.path.join(os.path.dirname(__file__), "fake_engine.py")
FAST = dict(token_delay=0.001, prefill_delay=0.001, config={"max_seqs": 64})


def run(*argv, env=None):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err), mock.patch.dict(os.environ, env or {}):
        rc = cli.main(list(argv), out)
    return rc, out.getvalue(), err.getvalue()


def dead_endpoint():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return f"http://127.0.0.1:{s.getsockname()[1]}"


class DryRunTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.out = os.path.join(self.dir.name, "result.json")

    def assertPlanOnly(self, rc, out, err):
        self.assertEqual(rc, 0, err)
        self.assertTrue(json.loads(out)["dry_run"])
        self.assertIn("--run", err)
        self.assertFalse(os.path.exists(self.out), "a dry run must write nothing")

    def test_every_subcommand_plans_without_acting(self):
        dead = dead_endpoint()  # nothing listens: a dry run that connected would fail
        cfg = os.path.join(self.dir.name, "gw.json")
        with open(cfg, "w") as f:
            json.dump({"upstreams": [{"name": "a", "url": dead, "cap": 2}]}, f)
        for argv in (["profile", "--out", self.out],
                     ["probe", "--engine", "vllm", "--endpoint", dead, "--out", self.out],
                     ["bench", "--endpoint", dead, "--model", "m", "--out", self.out],
                     ["tune", "--engine", "llama", "--model", "/m/q.gguf", "--out", self.out, "--swap-out", self.out],
                     ["serve", "--endpoint", dead, "--cap", "3", "--port", "0"],
                     ["serve", "--config", cfg, "--port", "0"]):
            with self.subTest(argv=argv[0]), mock.patch("subprocess.Popen") as popen:
                self.assertPlanOnly(*run(*argv))
                popen.assert_not_called()

    def test_serve_dry_run_names_the_caps_and_opens_no_log(self):
        def logdirs():
            return {n for n in os.listdir(tempfile.gettempdir()) if n.startswith("orchestrator-gateway-")}
        before = logdirs()
        rc, out, _ = run("serve", "--endpoint", "http://127.0.0.1:9", "--endpoint", "http://127.0.0.1:10", "--cap", "3")
        self.assertEqual(rc, 0)
        plan = json.loads(out)
        self.assertEqual([u["cap"] for u in plan["upstreams"]], [3, 3])
        self.assertEqual(logdirs() - before, set(), "no log directory for a dry run")

    def test_a_public_host_is_warned_about(self):
        rc, out, _ = run("serve", "--endpoint", "http://127.0.0.1:9", "--cap", "1", "--host", "0.0.0.0")
        self.assertTrue(json.loads(out)["warnings"])


class KeyedBindTests(unittest.TestCase):
    """An upstream key is swapped into every request, so a gateway holding one must not listen beyond loopback."""

    def test_a_key_env_with_a_public_host_is_refused_on_the_dry_run_and_the_real_run(self):
        for run_flag in ([], ["--run"]):
            rc, out, err = run("serve", *run_flag, "--endpoint", "http://127.0.0.1:9", "--cap", "1", "--host", "0.0.0.0",
                               "--key-env", "ORCH_TEST_KEY", "--port", "0", env={"ORCH_TEST_KEY": "k-secret"})
            self.assertEqual(rc, 2, run_flag)
            self.assertIn("loopback", err)
            self.assertIn("key", err)
            self.assertNotIn("k-secret", err + out)

    def test_a_config_upstream_with_key_env_and_a_public_host_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "gw.json")
            with open(cfg, "w") as f:
                json.dump({"upstreams": [{"name": "a", "url": "http://127.0.0.1:9", "cap": 1, "key_env": "ORCH_TEST_KEY"}]}, f)
            rc, _, err = run("serve", "--config", cfg, "--host", "0.0.0.0", "--port", "0", env={"ORCH_TEST_KEY": "k-secret"})
        self.assertEqual(rc, 2)
        self.assertIn("loopback", err)

    def test_make_server_refuses_it_too(self):
        gw = gateway.Gateway([gateway.Upstream("a", "http://127.0.0.1:9", 1, "k-secret")])
        for host in ("0.0.0.0", "", "192.168.1.5", "::"):
            with self.assertRaises(gateway.GatewayError, msg=host):
                gateway.make_server(gw, host, 0)

    def test_the_loopback_default_with_a_key_env_is_served(self):
        rc, out, _ = run("serve", "--endpoint", "http://127.0.0.1:9", "--cap", "1", "--key-env", "ORCH_TEST_KEY", env={"ORCH_TEST_KEY": "k-secret"})
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["warnings"], [])
        srv = gateway.make_server(gateway.Gateway([gateway.Upstream("a", "http://127.0.0.1:9", 1, "k-secret")]), "127.0.0.1", 0)
        srv.server_close()

    def test_a_public_host_without_a_key_is_still_allowed_with_the_warning(self):
        rc, out, _ = run("serve", "--endpoint", "http://127.0.0.1:9", "--cap", "1", "--host", "0.0.0.0")
        self.assertEqual(rc, 0)
        self.assertTrue(json.loads(out)["warnings"])


class ErrorTests(unittest.TestCase):
    def test_serve_without_a_cap_is_refused_not_guessed(self):
        rc, out, err = run("serve", "--endpoint", "http://127.0.0.1:9")
        self.assertEqual(rc, 2)
        self.assertIn("cap", err)
        self.assertEqual(out, "")

    def test_a_key_env_that_is_not_set_is_an_error_not_a_keyless_call(self):
        rc, _, err = run("probe", "--run", "--engine", "vllm", "--endpoint", "http://127.0.0.1:9", "--key-env", "ORCH_TEST_NO_SUCH_KEY",
                         env={"ORCH_TEST_NO_SUCH_KEY": ""})
        self.assertEqual(rc, 2)
        self.assertIn("ORCH_TEST_NO_SUCH_KEY", err)

    def test_bench_against_nothing_says_so(self):
        rc, _, err = run("bench", "--run", "--endpoint", dead_endpoint(), "--model", "m", "--agents", "2", "--turns", "1")
        self.assertEqual(rc, 2)
        self.assertIn("does not answer", err)

    def test_levels_below_one_are_refused(self):
        rc, _, err = run("bench", "--endpoint", "http://127.0.0.1:9", "--model", "m", "--levels", "1,0")
        self.assertEqual(rc, 2)
        self.assertIn("at least 1", err)

    def test_an_endpoint_url_with_a_password_is_refused(self):
        rc, out, err = run("serve", "--endpoint", "http://user:secretpw@127.0.0.1:9", "--cap", "1")
        self.assertEqual(rc, 2)
        self.assertNotIn("secretpw", out + err)

    def test_config_and_endpoint_together_are_refused(self):
        rc, _, err = run("serve", "--endpoint", "http://127.0.0.1:9", "--cap", "1", "--config", "x.json")
        self.assertEqual(rc, 2)


class RunTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def path(self, name):
        return os.path.join(self.dir.name, name)

    def read(self, name):
        with open(self.path(name), encoding="utf-8") as f:
            return f.read()

    def test_bench_saves_the_knee_and_serve_reads_it_as_the_cap(self):
        with FakeEngine(**{**FAST, "config": {"max_seqs": 3}}) as eng:
            rc, out, err = run("bench", "--run", "--endpoint", eng.endpoint, "--model", "fake-model", "--levels", "1,2,4,8",
                               "--agents", "4", "--turns", "1", "--out", self.path("bench.json"))
        self.assertEqual(rc, 0, err)
        saved = json.loads(self.read("bench.json"))
        self.assertEqual(saved, json.loads(out))
        self.assertGreaterEqual(saved["knee"], 1)
        self.assertEqual(stat.S_IMODE(os.stat(self.path("bench.json")).st_mode), 0o600)
        gw = cli.build_gateway(cli.parse(["serve", "--endpoint", "http://127.0.0.1:9", "--cap-from", self.path("bench.json"),
                                          "--log", self.path("gw.log")]))
        self.addCleanup(gw.log.close)
        self.assertEqual(gw.upstreams[0].cap, saved["knee"])

    def test_probe_reports_the_endpoint(self):
        with FakeEngine(**FAST) as eng:
            rc, out, err = run("probe", "--run", "--engine", "llama", "--endpoint", eng.endpoint, "--model", "fake-model")
        self.assertEqual(rc, 0, err)
        rep = json.loads(out)
        self.assertTrue(rep["health"]["ok"])
        self.assertTrue(rep["capabilities"]["stream"])

    def test_serve_builds_a_working_gateway_with_a_private_log(self):
        with FakeEngine(**FAST) as eng:
            gw = cli.build_gateway(cli.parse(["serve", "--endpoint", eng.endpoint, "--cap", "2", "--port", "0"]))
            self.addCleanup(gw.log.close)
            self.assertEqual(stat.S_IMODE(os.stat(os.path.dirname(gw.log_path)).st_mode), 0o700)
            self.assertEqual(stat.S_IMODE(os.stat(gw.log_path).st_mode), 0o600)
            srv = gateway.make_server(gw, "127.0.0.1", 0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            self.addCleanup(srv.server_close)
            self.addCleanup(srv.shutdown)
            import http.client
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=20)
            c.request("POST", "/v1/chat/completions", body=json.dumps({"model": "m", "messages": [{"role": "user", "content": "hi"}], "max_tokens": 4}),
                      headers={"content-type": "application/json"})
            r = c.getresponse()
            r.read()
            c.close()
            self.assertEqual(r.status, 200)
        with open(gw.log_path) as f:
            self.assertIn("status=200", f.read())

    def test_a_symlinked_log_is_refused(self):
        target = self.path("victim")
        os.symlink(target, self.path("gw.log"))
        rc, _, err = run("serve", "--run", "--endpoint", "http://127.0.0.1:9", "--cap", "1", "--port", "0", "--log", self.path("gw.log"))
        self.assertEqual(rc, 2)
        self.assertFalse(os.path.exists(target))

    def test_tune_finds_the_faster_config_and_writes_the_swap_file(self):
        engine = self.path("engine.json")
        with open(engine, "w") as f:
            json.dump({"engine": "basalt", "cmd_template": [sys.executable, FAKE, "--port", "{port}"],
                       "knobs": [{"name": "max_seqs", "flags": ["--slots"], "kind": "int", "lossless": True, "candidates": [1, 4]}]}, f)
        rc, out, err = run("tune", "--run", "--engine", "basalt", "--engine-file", engine, "--model", "fake-model", "--concurrency", "4",
                           "--agents", "4", "--turns", "2", "--ready-timeout", "120", "--max-trials", "4", "--out", self.path("tune.json"),
                           "--swap-out", self.path("swap.yaml"), "--name", "coder")
        self.assertEqual(rc, 0, err)
        res = json.loads(out)
        self.assertEqual(res, json.loads(self.read("tune.json")))
        self.assertTrue(res["improved"], res["trials"])
        self.assertEqual(res["config"]["max_seqs"], 4)
        swap_text = self.read("swap.yaml")
        self.assertIn('"coder":', swap_text)
        self.assertIn("--slots 4", swap_text)
        self.assertEqual(stat.S_IMODE(os.stat(self.path("swap.yaml")).st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
