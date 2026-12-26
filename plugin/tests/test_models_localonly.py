"""Local-only model calls. No credentials, network, subprocess or installed model required."""
import io
import os
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import lanepilot
from sampo import models as m


LOCAL = dict(name="basalt", kind="openai", model="qwen", slots=1, base_url="http://127.0.0.1:8080/v1")
REMOTE = dict(LOCAL, name="local", own=True, local=True, base_url="https://remote.invalid/v1")
CLOUD = dict(REMOTE, kind="anthropic", cli_fallback=True, key_env="ANTHROPIC_API_KEY")
CLI = dict(LOCAL, kind="cli", argv="claude -p {prompt}")


class Isolated(unittest.TestCase):
    def patch(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def setUp(self):
        state = self.enterContext(tempfile.TemporaryDirectory())
        self.patch(mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="1", FOREMAN_STATE=state))
        for k in ("FOREMAN_LOCAL_ONLY", "FOREMAN_NO_LOCAL_MODELS", "SAMPO_NO_LOCAL_MODELS", "ANTHROPIC_API_KEY"):
            os.environ.pop(k, None)
        self.patch(mock.patch.object(m, "_flag_set", return_value=False))
        self.patch(mock.patch.object(m, "note_call"))
        for name in ("socket.getaddrinfo", "socket.create_connection", "subprocess.run", "subprocess.Popen",
                     "sampo.models.secret", "sampo.models._OPENER.open", "sampo.models._LOCAL_OPENER.open"):
            self.patch(mock.patch(name, side_effect=AssertionError("unexpected " + name)))

    def refuses(self, fn, *args, **kwargs):
        with self.assertRaisesRegex(m.ModelError, "local-only"):
            fn(*args, **kwargs)


class Execution(Isolated):
    def test_deterministic_results_are_bound_to_local_only_mode_and_endpoint(self):
        from sampo import respcache
        cache = {}
        same_name = dict(LOCAL, base_url=REMOTE["base_url"])
        other_port = dict(LOCAL, base_url="http://127.0.0.1:8081/v1")
        with mock.patch.object(respcache, "get", side_effect=cache.get), \
                mock.patch.object(respcache, "put", side_effect=cache.__setitem__), \
                mock.patch.object(m, "_complete", side_effect=[{"text": t} for t in ("remote", "local", "second")]) as ask:
            with mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="0"):
                self.assertEqual("remote", m.complete(same_name, [], deterministic=True)["text"])
            self.assertEqual("local", m.complete(LOCAL, [], deterministic=True)["text"])
            self.assertEqual("local", m.complete(LOCAL, [], deterministic=True)["text"])
            self.assertEqual("second", m.complete(other_port, [], deterministic=True)["text"])
            self.assertEqual(3, ask.call_count)

    def test_untrusted_profiles_refused_before_lookup_cache_or_transport(self):
        with mock.patch("sampo.respcache.get", return_value={"text": "cached"}) as cache:
            for prof in (REMOTE, CLOUD, CLI, dict(LOCAL, key_env="K"), dict(LOCAL, price={"in": 0.1}),
                         dict(LOCAL, cli_fallback=True), dict(LOCAL, model="qwen:cloud"),
                         dict(LOCAL, model="qwen:4b-cloud"), dict(LOCAL, kind="other")):
                with self.subTest(profile=prof):
                    self.refuses(m.complete, prof, [])
                    self.refuses(m.complete, prof, [], deterministic=True)
                    self.refuses(m._complete, prof, [], think_budget=50)
            cache.assert_not_called()
        self.refuses(m.embed, REMOTE, ["text"])
        self.refuses(m.embed, dict(LOCAL, embed_model="embed:cloud"), ["text"])
        self.refuses(m.systemone, dict(REMOTE, kind="systemone"), "?", ["a", "b"])
        self.refuses(m.planner_reply, REMOTE, [], feature="exam", role="exam", project=None,
                     tasks=[], cap=50, timeout=1, estimate=0.1)

    def test_cli_and_keyed_or_missing_key_fallback_are_closed(self):
        self.refuses(m._cli, CLI, [], 2)
        self.refuses(m._cli_fallback, CLOUD, [], 2)
        with mock.patch.object(m, "_cli_fallback") as cli, mock.patch.object(m, "_complete",
                side_effect=m.ModelError("unauthorized", 401)) as api:
            for value in ("", "test-key"):
                with mock.patch.dict(os.environ, ANTHROPIC_API_KEY=value):
                    self.refuses(m._anthropic_or_cli, CLOUD, [], None, 20, 2, None)
            api.assert_not_called()
            cli.assert_not_called()

    def test_endpoint_policy_rejects_ambiguous_authorities_without_dns(self):
        for url in ("http://router.localhost", "http://10.1.2.3", "http://0.0.0.0", "http://[::]",
                    "http://[::ffff:192.0.2.1]", "http://127.0.0.1:0", "http://127.0.0.1:fish",
                    "http://127.0.0.1@remote.invalid", "https://remote.invalid@localhost",
                    "http://[::1]remote.invalid", "http://127.0.0.1%40outside", "http://[::1%25zone]",
                    "http://localhost?url=https://remote.invalid", "file://127.0.0.1/", "http://[", ""):
            with self.subTest(url=url):
                self.refuses(m.complete, dict(LOCAL, base_url=url), [])
                self.refuses(m._send, url, {}, {}, 1, None)

    def test_even_direct_posts_cannot_supply_remote_pin_proxy_or_redirect(self):
        hostile = mock.Mock()
        pin = ("http", "localhost", 80, ("192.0.2.1",))
        self.refuses(m._send, REMOTE["base_url"], {}, {}, 1, None, opener=hostile)
        self.refuses(m._send, LOCAL["base_url"], {}, {}, 1, "key")
        self.refuses(m._send, LOCAL["base_url"], {}, {"Authorization": "Bearer fake"}, 1, None)
        with mock.patch.dict(os.environ, HTTP_PROXY=REMOTE["base_url"]), mock.patch("socket.create_connection") as dial:
            dial.return_value.makefile.return_value = io.BytesIO(
                b"HTTP/1.1 302 Found\r\nLocation: https://remote.invalid/v1\r\nContent-Length: 0\r\n\r\n")
            with self.assertRaises(m.ModelError) as e:
                m._send("http://localhost", {}, {}, 1, None, opener=hostile, pin=pin)
            self.assertEqual(302, e.exception.status)
            self.assertEqual(1, dial.call_count)
            self.assertEqual(("127.0.0.1", 80), dial.call_args.args[0])
        hostile.open.assert_not_called()

    def test_loopback_completions_vectors_and_decisions(self):
        with mock.patch.object(m, "_key_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b'{"choices":[{"message":{"content":"ok"}}]}'
            for host in ("127.0.0.1", "localhost", "[::1]", "[::ffff:127.0.0.1]"):
                with self.subTest(host=host):
                    p = dict(LOCAL, base_url="https://" + host + ":8080/v1")
                    self.assertEqual("ok", m.complete(p, [])["text"])
                    self.assertEqual("https", opener.call_args.args[0][0])
            response.read.return_value = b'{"data":[{"embedding":[0.5]}]}'
            self.assertEqual([[0.5]], m.embed(LOCAL, ["input"]))
            response.read.return_value = b'{"answers":{"q":{"choice":"a","probabilities":{"a":0.9}}}}'
            self.assertEqual("a", m.systemone(dict(LOCAL, kind="systemone"), "?", ["a", "b"])["choice"])

    def test_existing_local_off_refuses_even_a_pre_resolved_profile(self):
        with mock.patch.dict(os.environ, FOREMAN_NO_LOCAL_MODELS="1"):
            self.refuses(m.complete, LOCAL, [])
        with mock.patch.dict(os.environ, SAMPO_NO_LOCAL_MODELS="1"):
            self.refuses(m.complete, LOCAL, [])
        with mock.patch.object(m, "_flag_set", return_value=True):
            self.refuses(m.embed, LOCAL, ["input"])


class Discovery(Isolated):
    def test_daemon_cache_is_isolated_and_honors_turning_local_models_off(self):
        url = "http://127.0.0.1:11434/v1"
        m._tags.cache_clear()
        self.addCleanup(m._tags.cache_clear)
        with mock.patch.object(m, "LOCAL", [("ollama", url)]), mock.patch.object(m, "_open_probe") as probe:
            response = probe.return_value.__enter__.return_value
            response.read.return_value = b'{"models":[{"name":"qwen:cloud"},{"name":"qwen"}]}'
            with mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="0"):
                self.assertEqual(2, len(m._tags(url)))
            self.assertEqual([{"name": "qwen"}], m._tags(url))
            self.assertEqual([{"name": "qwen"}], m._tags(url))
            with mock.patch.object(m, "_flag_set", return_value=True):
                self.assertFalse(m._tags(url))
            self.assertEqual(2, probe.call_count)

    def test_remote_and_wildcard_probes_never_open_or_resolve(self):
        for url in (REMOTE["base_url"], "http://0.0.0.0/v1", "http://router.localhost/v1"):
            profile = dict(REMOTE, base_url=url)
            with self.subTest(url=url):
                self.assertIsNone(m._probe("ollama", url))
                self.assertFalse(m._tags(url))
                self.assertFalse(m.systemone_profiles(url))
                self.assertFalse(m.embedding_profiles(url))
                self.assertIsNone(m.served_context(profile))
                self.assertIsNone(m._show_quant(url, "qwen"))
                self.assertEqual(m.LOCAL_CONTEXT, m._local_context("llamacpp", url, "qwen", {}))
                self.assertFalse(m._reachable({"profile": profile}))
                self.refuses(m.lan_gate, profile)
                self.refuses(m._post, url + "/api/chat", {"model": "qwen"}, {}, 1, None)

    def test_discovery_pins_localhost_and_excludes_cloud_tags(self):
        with mock.patch.object(m, "_key_opener") as opener:
            res = opener.return_value.open.return_value.__enter__.return_value
            res.read.side_effect = [
                b'{"data":[{"id":"qwen:cloud"},{"id":"qwen"}]}',
                b'{"models":[{"name":"qwen"}]}',
                b'{"parameters":"num_ctx 8192"}',
                b'{"models":[{"name":"qwen:4b-cloud","capabilities":["embedding"]}]}',
                b'{"models":[{"name":"local","capabilities":["decision"]}]}']
            url = "http://localhost:11434/v1"
            p = m._probe("ollama", url)
            self.assertEqual(("qwen", 8192), (p["model"], p["context"]))
            self.assertEqual([], m.embedding_profiles(url))
            self.assertEqual("local", m.systemone_profiles(url)[0]["model"])
            self.assertEqual(5, opener.call_count)
            for call in opener.call_args_list:
                self.assertEqual(("http", "localhost", 11434, ("127.0.0.1", "::1")), call.args[0])

    def test_local_profile_cannot_fork_a_model_cli_with_inherited_ollama_host(self):
        prof = dict(LOCAL, ctx_variant=True, context=32768)
        with mock.patch.dict(os.environ, OLLAMA_HOST=REMOTE["base_url"]), \
                mock.patch.object(m, "_tags", return_value=[]), mock.patch.object(m, "variants", return_value={}), \
                mock.patch.object(m, "_ollama_ps", return_value=(LOCAL["base_url"], [])), \
                mock.patch.object(m, "_show_quant", return_value="F16"), mock.patch("shutil.which") as find:
            self.refuses(m.context_variant, prof, served=4096)
            self.refuses(m.quant_variant, prof)
            find.assert_not_called()


class Routing(Isolated):
    def setUp(self):
        super().setUp()
        self.config = self.patch(mock.patch.object(m, "_config", return_value=(None, {})))
        self.variants = self.patch(mock.patch.object(m, "variants", return_value={}))
        self.local = self.patch(mock.patch.object(m, "_local", side_effect=lambda *a: iter(())))
        os.environ.update(ANTHROPIC_API_KEY="test-key", TYPESAFE_BASE_URL=REMOTE["base_url"])

    def test_either_flag_blocks_implicit_named_or_cli_routes_even_with_keys(self):
        with mock.patch("shutil.which", return_value="/fake/claude") as which:
            for new, old in (("1", "0"), ("0", "1"), ("1", "1")):
                with self.subTest(new=new, old=old), mock.patch.dict(
                        os.environ, SAMPO_LOCAL_ONLY=new, FOREMAN_LOCAL_ONLY=old):
                    self.refuses(m.resolve)
                    self.refuses(m._resolve, None)
                    self.refuses(m.resolve, "anthropic")
                    self.refuses(m.resolve, "openai", purpose="tools")
                    self.assertEqual([], m._cloud(keyed=False))
                    self.assertIsNone(m.cloud_fallback_profile("sonnet"))
                    with self.assertRaises(m.ModelError) as e:
                        m.resolve("cli-alias")
                    self.assertNotIsInstance(e.exception, m.UnknownProfile)
            which.assert_not_called()

    def test_unset_or_disabled_restores_the_normal_routes(self):
        os.environ.pop("SAMPO_LOCAL_ONLY")
        for flags in ({}, {"FOREMAN_LOCAL_ONLY": "0", "SAMPO_LOCAL_ONLY": "0"}):
            with mock.patch.dict(os.environ, flags):
                self.assertEqual("anthropic", m.resolve()["name"])
                self.assertTrue(m.cloud_fallback_profile("sonnet")[m.CLI_FALLBACK])
                self.assertEqual("openai", m.resolve("openai")["name"])
                with self.assertRaises(m.UnknownProfile):
                    m.resolve("cli-alias")
                self.assertEqual("typesafe", m.profiles()[0]["name"])

    def test_pinned_profiles_variants_and_planning_dont_fall_through(self):
        self.config.return_value = "bad", {"bad": REMOTE, "ok": LOCAL}
        self.variants.return_value = {"bad-variant": REMOTE, "good-variant": LOCAL}
        self.local.side_effect = lambda *a: iter([LOCAL])
        for name in (None, "bad", "bad-variant"):
            self.refuses(m.resolve, name)
            self.refuses(m.resolve, name, purpose="structured")
        self.assertEqual(LOCAL, m.resolve("ok"))
        self.assertEqual(LOCAL, m.resolve("good-variant"))
        self.local.assert_not_called()
        settings = {"roles": {"run-plan": "bad"}, "profiles": {"bad": dict(LOCAL, price={"in": 1})}}
        with mock.patch.object(m, "_settings", return_value=("fixture", settings)):
            self.refuses(m.planner_profile)
        self.config.return_value = None, {}
        self.assertEqual(LOCAL, m.resolve())
        self.assertEqual(LOCAL, m.resolve(purpose="tools"))
        self.local.side_effect = lambda *a: iter([REMOTE])
        self.refuses(m.resolve)

    def test_registry_decisions_and_automatic_pools_ignore_remote_specialists(self):
        paid = dict(LOCAL, name="paid", price={"out": 1})
        remote = dict(REMOTE, purposes=["structured"])
        profiles = {"remote": remote, "paid": paid, "ok": LOCAL}
        self.config.return_value = "remote", profiles
        self.assertEqual((None, {"ok": LOCAL}), m.configured())
        self.assertEqual([LOCAL], m.profiles())
        self.assertEqual([LOCAL], m.for_purpose(profiles.values(), "structured"))
        self.assertEqual([LOCAL], m.route("structured", profiles.values(), scores={}))
        self.assertEqual([LOCAL], [b["profile"] for b in m.registry()])
        self.assertEqual([LOCAL], [b["profile"] for b in m.own_backends()])
        with mock.patch.object(m, "complete") as send:
            self.assertIsNone(m.decide("test", "?", ["a", "b"], backends=[
                {"name": "bogus", "profile": remote, "local": True, "own": True}]))
            send.assert_not_called()
        self.assertFalse(m.profile_local(dict(LOCAL, base_url="http://alias.localhost/v1")))
        self.assertFalse(m.profile_local(paid))

    def test_local_off_and_parity_never_fall_back_to_claude(self):
        with mock.patch.object(m, "_flag_set", return_value=True):
            self.refuses(m.default_engine, None)
            self.refuses(m.resolve)
        with mock.patch.object(lanepilot, "parity_rows", return_value=[]) as rows, \
                mock.patch.object(lanepilot, "parity_window", return_value=(0, 0, lanepilot.PARITY_WINDOW)), \
                mock.patch.object(lanepilot, "routed_back", return_value=False) as routed:
            self.refuses(m.default_engine, None)
            with mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="0"):
                self.assertEqual("claude", m.default_engine(None))
            rows.return_value = [{"lens": "correctness", "class": "S/FEATURE"}]
            self.assertEqual("local", m.default_engine(None))
            with mock.patch.dict(os.environ, SAMPO_NO_LOCAL_MODELS="1"):
                self.refuses(m.default_engine, None)
            routed.return_value = True
            self.refuses(m.default_engine, None)

    def test_claude_gate_even_when_project_enabled_cli(self):
        from sampo import cli
        with mock.patch.dict(m._FOCUS), mock.patch.object(m, "claude_on", return_value=True):
            for profile in (None, REMOTE, CLOUD, CLI):
                with self.assertRaisesRegex(cli.UsageError, "local-only"):
                    m.claude_gate("project", "evaluation", profile)
            m.claude_gate("project", "evaluation", LOCAL)
