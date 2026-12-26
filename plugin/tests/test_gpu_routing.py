"""T-3304: a moons funnel call (kill/tier judging, generation, the card writer) goes to the endpoint with the shortest
queue, not the first in models.json: the local GPU's queue is the call ledger every process shares (waiting turns and
calls running on it), a remote box's is the calls this process has in flight. Ties keep models.json's order. No live
server: the profiles and the ledger are fakes."""
import json
import os
import tempfile
import time
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import models as m
from sampo import moonscale as ms

JARVIS = {"name": "jarvis", "kind": "openai", "base_url": "https://jarvis.example/v1", "model": "qwen3.8-27b",
          "own": True, "key_env": None}
OLLAMA = {"name": "mimo", "kind": "openai", "base_url": "http://127.0.0.1:11434/v1", "model": "mimo-v2.6:9b",
          "key_env": None}


class Depth(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self._env = mock.patch.dict(os.environ, {m.CALLS_ENV: os.path.join(self._tmp.name, "calls.jsonl")})
        self._env.start()
        self.addCleanup(self._env.stop)
        ms._INFLIGHT.clear()
        self.addCleanup(ms._INFLIGHT.clear)

    def ledger(self, calls=(), wait=()):
        """Write the shared GPU ledger: each entry names a live pid (this test's) unless the test gives its own."""
        now = time.time()

        def entry(model, pid):
            return {"model": model, "pid": pid, "since": now}
        st = {"calls": {f"c{i}": entry(x, os.getpid()) for i, x in enumerate(calls)},
              "wait": {f"w{i}": entry(x, os.getpid()) for i, x in enumerate(wait)}}
        with open(m._gpu_file(), "w", encoding="utf-8") as f:
            json.dump(st, f)

    def test_gpu_depth_counts_running_calls_and_waiting_turns(self):
        self.ledger(calls=["mimo", "lfm"], wait=["mimo"])
        self.assertEqual(m.gpu_depth(), 3)

    def test_an_http_probe_error_closes_its_response_before_trying_another_profile(self):
        import io
        import urllib.error
        body = io.BytesIO(b"busy")
        err = urllib.error.HTTPError(OLLAMA["base_url"], 503, "busy", {}, body)
        self.addCleanup(err.close)
        why = []
        with mock.patch.object(m, "_check_url"), mock.patch.object(m, "_open_probe", side_effect=err):
            self.assertFalse(ms._up(OLLAMA, None, why))
            self.assertTrue(body.closed)
        self.assertEqual(why, ["http"])

    def test_gpu_depth_drops_a_dead_process(self):
        self.ledger(calls=["mimo"])
        with open(m._gpu_file(), encoding="utf-8") as f:
            st = json.load(f)
        st["wait"] = {"dead": {"model": "mimo", "pid": 2 ** 22 + 7, "since": time.time()}}
        with open(m._gpu_file(), "w", encoding="utf-8") as f:
            json.dump(st, f)
        self.assertEqual(m.gpu_depth(), 1)

    def test_gpu_depth_is_unknown_without_a_ledger(self):
        with mock.patch.object(m, "_ledger", return_value=None):
            self.assertIsNone(m.gpu_depth())

    def test_ledger_contention_keeps_current_order_even_with_an_inflight_alias(self):
        ms._INFLIGHT[ms._endpoint(JARVIS)] = 1
        with mock.patch.object(m, "_ledger", return_value=None) as ledger:
            self.assertEqual(ms.order_by_depth([JARVIS, OLLAMA]), [JARVIS, OLLAMA])
            self.assertTrue(ledger.call_args.kwargs["probe"])

    def test_aliased_endpoints_share_depth_and_return_the_slot_on_error(self):
        self.ledger()
        alias = dict(JARVIS, name="other", base_url="https://jarvis.example:443/v1/")
        with self.assertRaises(m.ModelError), ms._in_flight(JARVIS):
            self.assertEqual(ms.order_by_depth([alias, OLLAMA]), [OLLAMA, alias])
            raise m.ModelError("fixture")
        self.assertFalse(ms._INFLIGHT)

    def test_no_key_price_or_cli_upgrade(self):
        self.ledger(wait=["mimo"])
        for field, value in (("key_env", "TOKEN"), ("price", {"in": 1}), (m.CLI_FALLBACK, True)):
            other = dict(JARVIS, **{field: value})
            self.assertEqual(ms.order_by_depth([OLLAMA, other]), [OLLAMA, other])

    def test_depth_cannot_override_a_pin_or_a_purpose(self):
        self.ledger(wait=["mimo"])
        with mock.patch.dict(os.environ, MOONS_LOCAL="mimo"), mock.patch.object(m, "resolve", return_value=OLLAMA), \
                mock.patch.object(ms, "_usable", side_effect=lambda p, s: p), \
                mock.patch.object(ms, "_generative", return_value=[dict(OLLAMA, purposes=["text"]), JARVIS]):
            self.assertEqual(list(ms._locals(False)), [OLLAMA])
            del os.environ["MOONS_LOCAL"]
            self.assertEqual([p["name"] for p in ms._locals(False)], ["mimo"])

    def test_local_only_has_no_remote_probe_or_paid_fallback(self):
        with mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="1"), mock.patch.object(ms.c, "read_meta", return_value={}), \
                mock.patch.object(ms, "_generative", side_effect=([JARVIS], [])), mock.patch.object(ms, "_up") as probe, \
                mock.patch.object(ms.budget, "estimate") as paid:
            for _ in range(2):
                with self.assertRaises(ms.LocalOnly):
                    ms._ask(None, "sys", "prompt")
            probe.assert_not_called()
            paid.assert_not_called()

    def test_idle_endpoint_goes_first(self):
        # the local GPU has three calls queued, Jarvis none: Jarvis first, models.json order kept otherwise
        self.ledger(calls=["mimo"], wait=["mimo", "mimo"])
        self.assertEqual([p["name"] for p in ms.order_by_depth([OLLAMA, JARVIS])], ["jarvis", "mimo"])

    def test_remote_queue_is_this_process_in_flight(self):
        self.ledger()
        ms._INFLIGHT[ms._endpoint(JARVIS)] = 2
        self.assertEqual([p["name"] for p in ms.order_by_depth([JARVIS, OLLAMA])], ["mimo", "jarvis"])

    def test_ties_keep_models_json_order(self):
        self.ledger()
        self.assertEqual([p["name"] for p in ms.order_by_depth([JARVIS, OLLAMA])], ["jarvis", "mimo"])
        self.assertEqual([p["name"] for p in ms.order_by_depth([OLLAMA, JARVIS])], ["mimo", "jarvis"])

    def test_a_non_numeric_port_is_a_remote_profile_not_a_crash(self):
        self.ledger(wait=["mimo"] * 4)
        # not the GPU queue (its 4 waiting turns don't count): this process's in-flight calls, 0 for both, so order holds
        bad = dict(OLLAMA, base_url="http://127.0.0.1:abc/v1")
        self.assertEqual([p["name"] for p in ms.order_by_depth([bad, JARVIS])], ["mimo", "jarvis"])

    def test_locals_yield_the_idle_endpoint_first(self):
        # the wiring: _locals (what _ask walks) orders its candidates by queue depth before probing them
        self.ledger(wait=["mimo"] * 4)
        gen = [OLLAMA, JARVIS]
        env = {k: v for k, v in os.environ.items() if k != "MOONS_LOCAL"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(ms, "_generative", return_value=iter(gen)), \
                mock.patch.object(ms, "_usable", side_effect=lambda p, s: p):
            self.assertEqual([p["name"] for p in ms._locals(False)], ["jarvis", "mimo"])

    def test_ask_counts_a_remote_call_while_it_runs(self):
        seen = {}

        def fake_complete(prof, messages, **kw):
            seen["during"] = ms._INFLIGHT[ms._endpoint(prof)]
            return {"text": "ok"}
        with mock.patch.object(ms.models, "complete", side_effect=fake_complete), \
                mock.patch.object(ms, "_locals", return_value=iter([JARVIS])), \
                mock.patch.object(ms, "_usable", side_effect=lambda p, s: p), \
                mock.patch.object(ms.c, "read_meta", return_value={}):
            ms._ask(mock.Mock(slug="x"), "sys", "prompt")
        self.assertEqual(seen["during"], 1)
        self.assertEqual(ms._INFLIGHT[ms._endpoint(JARVIS)], 0)


if __name__ == "__main__":
    unittest.main()
