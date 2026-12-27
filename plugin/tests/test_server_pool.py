"""T-12796: a queue's lane workers spread over the user's own model servers. No test reaches the network: each server's
up or down answer is set in serverpool._UP, and every address is a literal one."""
import contextlib
import io
import json
import os
import subprocess
import sys
import time
import unittest
import urllib.error
from types import SimpleNamespace
from unittest import mock

from helpers import SampoTestCase

from sampo import cli, models, serve, serverpool
from sampo import core as c

A, B, HERE = "https://10.0.0.5:8443/v1", "http://10.0.0.6:8080/v1", "http://127.0.0.1:8080/v1"


class ServerPool(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        base = {"kind": "anthropic", "model": "qwen4-35b", "context": 256000, "tools": True, "own": True, "slots": 1}
        self.profiles = {"box": {**base, "name": "box", "base_url": A, "key_env": "BOX_KEY"},
                         "desk": {**base, "name": "desk", "base_url": B, "key_env": None},
                         "here": {**base, "name": "here", "base_url": HERE, "key_env": "BOX_KEY"},
                         "cloud": {**base, "name": "cloud", "base_url": "https://203.0.113.7/v1", "own": False}}
        for patch in (mock.patch.object(models, "configured", return_value=(None, self.profiles)),
                      mock.patch.dict(os.environ, {"BOX_KEY": "box-key", "FOREMAN_STATE": os.path.join(self.tmp, "state")}),
                      mock.patch.dict(serverpool._UP, {}, clear=True), mock.patch.dict(serverpool._DOWN, {}, clear=True), mock.patch.object(serverpool, "_SAID", set())):
            patch.start()
            self.addCleanup(patch.stop)
        self.args = SimpleNamespace(servers="box,desk", runner=None, save=False)
        self.err = io.StringIO()
        for url in (A, B, HERE):
            self.up(url)

    def up(self, base, ok=True):
        serverpool._UP[base] = (time.monotonic(), ok)

    def took(self, args=None):
        with contextlib.redirect_stderr(self.err):
            got = serverpool.take(self.p, args or self.args)[0]
        return got and got["name"]

    def test_two_workers_start_on_two_servers_and_the_third_on_the_runs_own(self):
        self.assertEqual([self.took() for _ in range(3)], ["box", "desk", None])

    def test_a_down_server_gets_no_worker(self):
        self.up(A, ok=False)
        self.assertEqual(self.took(), "desk")

    def answers(self, *codes):
        """(whether desk is up when its GETs are answered with these codes, the addresses asked)."""
        asked, left = [], list(codes)

        def send(req, timeout):
            asked.append(req.full_url)
            code = left.pop(0)
            if code == 200:
                return contextlib.nullcontext(SimpleNamespace(status=200))
            raise urllib.error.HTTPError(req.full_url, code, "no", {}, None)
        serverpool._UP.clear()
        with mock.patch.object(models, "_open_probe", side_effect=send), contextlib.redirect_stderr(self.err):
            return serverpool.up(self.profiles["desk"]), asked

    def test_a_server_that_answers_wrongly_is_not_up(self):
        for code in (500, 502, 503, 401, 403, 429, 301, 307, 308):
            with self.subTest(code):
                self.assertFalse(self.answers(code)[0])
        self.assertIn("server left out: desk: it answered 503", self.err.getvalue())
        self.assertEqual(self.answers(200, 405), (True, [B + "/models", B + "/messages"]))
        self.assertTrue(self.answers(404, 404)[0], "a server need not list its models")
        self.assertFalse(self.answers(200, 307)[0], "a redirect where the worker asks: it could take the key along")

    def test_the_probe_shows_a_keyed_server_its_key_only_at_the_address_that_was_checked(self):
        serverpool._UP.clear()
        pins, asked = [], []

        def opener(pin):
            pins.append(pin)

            def send(req, timeout):
                asked.append((req.full_url, req.get_header("X-api-key")))
                raise urllib.error.HTTPError(req.full_url, 404, "no", {}, None)
            return SimpleNamespace(open=send)
        with mock.patch.object(models, "_key_opener", opener), mock.patch.object(models, "_open_probe") as plain:
            self.assertTrue(serverpool.up(self.profiles["box"]))
        plain.assert_not_called()
        self.assertEqual(asked, [(A + "/models", "box-key"), (A + "/messages", "box-key")])
        self.assertEqual({p[:3] for p in pins}, {("https", "10.0.0.5", 8443)})

    def test_a_server_whose_worker_failed_gets_no_other_for_some_minutes(self):
        self.args.servers = "box"
        serverpool.failed("box")
        self.assertIsNone(self.took(), "whatever the last probe said")
        with mock.patch.dict(serverpool._DOWN, {"box": time.monotonic() - 1}):
            self.assertEqual(self.took(), "box")

    def test_the_worker_gets_its_servers_address_key_and_model_and_none_of_the_runs_logins(self):
        env = {"ANTHROPIC_BASE_URL": "https://api.anthropic.com", "ANTHROPIC_API_KEY": "cloud", "ANTHROPIC_AUTH_TOKEN": "t",
               "CLAUDE_CODE_OAUTH_TOKEN": "o", "PATH": "/bin"}
        got = serverpool.worker_env(self.p, dict(env), self.profiles["box"])
        self.assertEqual((got["ANTHROPIC_BASE_URL"], got["ANTHROPIC_API_KEY"]), ("https://10.0.0.5:8443", "box-key"))
        self.assertFalse({"ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN"} & set(got))
        self.assertEqual(serverpool.worker_env(self.p, dict(env), self.profiles["desk"])["ANTHROPIC_API_KEY"], "none",
                         "a server with no key never gets the run's")
        self.assertEqual(serverpool.worker_env(self.p, dict(env), None), env)
        self.assertEqual(serverpool.worker_route({"S": "sonnet", "M": "opus"}, "S", self.profiles["box"]),
                         {"S": "qwen4-35b", "M": "opus"})

    def test_a_key_never_goes_over_plain_http_to_another_machine(self):
        plain = self.profiles["box"]
        plain["base_url"] = "http://10.0.0.5:8080/v1"
        self.up(plain["base_url"])
        with self.assertRaisesRegex(cli.UsageError, "box: .*plain http"):
            serve._servers(self.p, self.args)
        self.assertEqual(self.took(), "desk", "at a start too, whatever the last probe said")
        env = {}
        with self.assertRaisesRegex(serverpool.Refused, "plain http"):
            serverpool.worker_env(self.p, env, plain)
        self.assertEqual(env, {}, "refused before the key is read or set")
        serverpool._UP.clear()
        with mock.patch.object(models, "_open_probe") as probe:
            self.assertFalse(serverpool.up(plain))
        probe.assert_not_called()
        self.args.servers = "here"
        self.up(HERE)  # cleared above; whether a real server answers on this host is not asked
        self.assertEqual(self.took(), "here", "on this machine plain http is fine")

    PROXY = {k: "http://proxy.example:3128" for kind in ("HTTP", "HTTPS", "ALL") for name in [f"{kind}_PROXY"] for k in (name, name.lower())}

    def test_a_proxy_never_stands_between_a_worker_and_the_keyed_server_on_this_machine(self):
        got = serverpool.worker_env(self.p, {**self.PROXY, "PATH": "/bin"}, self.profiles["here"])
        self.assertFalse(set(self.PROXY) & set(got), "with a key, plain http and a proxy the key would leave the machine")
        for k in ("NO_PROXY", "no_proxy"):
            self.assertLessEqual({"localhost", "127.0.0.1", "[::1]"}, set(got[k].split(",")))
        self.assertEqual(got["ANTHROPIC_API_KEY"], "box-key")

    def test_a_server_on_the_network_is_reached_past_the_proxy_the_workers_tools_still_have(self):
        env = {**self.PROXY, "NO_PROXY": "corp.example", "no_proxy": "corp.example, old.example"}
        got = serverpool.worker_env(self.p, dict(env), self.profiles["desk"])
        self.assertEqual({k: got[k] for k in self.PROXY}, self.PROXY)
        for k in ("NO_PROXY", "no_proxy"):
            self.assertEqual(got[k], "corp.example,old.example,localhost,127.0.0.1,[::1],10.0.0.6")
        self.profiles["desk"]["base_url"] = "http://[fd00::6]:8080/v1"
        got = serverpool.worker_env(self.p, {}, self.profiles["desk"])
        self.assertLessEqual({"fd00::6", "[fd00::6]"}, set(got["NO_PROXY"].split(",")))

    def test_a_worker_on_the_runs_own_server_keeps_its_proxies(self):
        self.assertEqual(serverpool.worker_env(self.p, dict(self.PROXY), None), self.PROXY)

    def test_a_sensitive_projects_work_goes_to_no_other_machine_even_when_it_is_marked_during_the_run(self):
        self.args.servers = "box,desk,here"
        self.profiles["box"]["slots"] = 5
        self.assertEqual(self.took(), "box")
        c.update_meta(self.p, sensitive=True)
        self.assertEqual(self.took(), "here", "only the server on this machine")
        self.assertIn("box: this project is sensitive", self.err.getvalue())
        with self.assertRaises(serverpool.Refused):
            serverpool.worker_env(self.p, {}, self.profiles["desk"])
        self.assertEqual(self.took(), None)
        self.assertEqual(self.err.getvalue().count("box: this project is sensitive"), 1, "said once")

    def test_a_typed_choice_is_refused_for_a_sensitive_project_and_a_kept_one_is_left_out_with_a_word(self):
        c.update_meta(self.p, sensitive=True, run_servers=["desk"])
        with self.assertRaisesRegex(cli.UsageError, "desk: this project is sensitive"):
            serve._servers(self.p, self.args)
        with contextlib.redirect_stderr(self.err):
            serve._servers(self.p, SimpleNamespace(servers=None, save=False))
        self.assertIn("server left out: desk: this project is sensitive", self.err.getvalue())
        self.assertIsNone(self.took(SimpleNamespace(servers=None, runner=None)))

    def test_what_cannot_be_read_is_a_no(self):
        with mock.patch.object(c, "read_meta", side_effect=c.CorruptState("bad")):
            self.assertIsNone(self.took(), "a typed choice, a project that can't be read")
            self.assertIsNone(self.took(SimpleNamespace(servers=None, runner=None)))
        self.assertTrue(serverpool.refusal(None, self.profiles["desk"]))
        with mock.patch.object(models, "project_may_ask", side_effect=AttributeError):
            self.assertIsNone(self.took(), "without the shared rule nothing is sent")

    def test_a_slot_lives_as_long_as_its_worker_whatever_became_of_the_run(self):
        self.args.servers = "box"
        proc = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE)
        try:
            _x, slot = serverpool.take(self.p, self.args)
            serverpool.bind(slot, proc.pid)
            with open(os.path.join(serverpool._folder(), "slots.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["box"][0]["pid"], proc.pid)
            self.assertIsNone(self.took(), "its one slot is taken")
        finally:
            proc.communicate()
        self.assertEqual(self.took(), "box", "free once the worker is gone")

    def test_a_worker_that_never_started_gives_its_slot_back(self):
        self.args.servers = "box"
        _x, slot = serverpool.take(self.p, self.args)
        serverpool.release(slot)
        self.assertEqual(self.took(), "box")
        with mock.patch.object(serverpool, "START_S", 0):  # a run that died between the slot and the start
            self.assertEqual(self.took(), "box")

    def test_only_the_users_own_servers_with_slots_are_taken_and_a_typed_name_says_why_not(self):
        del self.profiles["desk"]["slots"]
        self.args.servers = "cloud,desk,nowhere"
        with self.assertRaises(cli.UsageError) as got:
            serve._servers(self.p, self.args)
        for part in ('cloud: it is not marked "own": true', 'desk: it has no "slots" count', "nowhere: no such profile"):
            self.assertIn(part, str(got.exception))

    def test_a_server_with_a_price_gets_no_worker_since_the_caps_would_not_see_its_cost(self):
        self.profiles["box"].update(price={"in": 0, "out": 2.5}, slots=2)
        with mock.patch.object(models, "project_may_ask", return_value=True, create=True):  # S-B3's rule, asked elsewhere
            with self.assertRaisesRegex(cli.UsageError, "box: it has a price, and a worker's cost there can't be counted"):
                serve._servers(self.p, self.args)
            self.assertEqual([self.took(), self.took()], ["desk", None])
            self.assertEqual(self.err.getvalue().count("box: it has a price"), 1, "said once")
            self.profiles["box"]["price"] = {"in": 0, "out": 0}
            self.assertEqual(self.took(), "box", "a price of nothing is none")

    def test_a_kept_choice_is_used_by_the_next_run_and_off_forgets_it(self):
        self.args.save = True
        serve._servers(self.p, self.args)
        later = SimpleNamespace(servers=None, runner=None)
        self.assertEqual(serverpool.names(self.p, later), ["box", "desk"])
        serve._servers(self.p, SimpleNamespace(servers="off", save=True))
        self.assertEqual(serverpool.names(self.p, later), [])
        self.assertIsNone(self.took(later), "no choice: every worker on the run's own server")

    def test_a_code_worker_names_its_own_model(self):
        self.args.runner = "local"
        self.assertIsNone(self.took())


if __name__ == "__main__":
    unittest.main()
