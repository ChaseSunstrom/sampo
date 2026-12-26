import contextlib
import http.client
import json
import os
import re
import socket
import tempfile
import threading
import time
import unittest

from orchestrator.tests.fake_engine import FakeEngine
from orchestrator import gateway

FAST = dict(token_delay=0.001, prefill_delay=0.001, config={"max_seqs": 64})


def body(text="hello", user=None, stream=False, system=None, words=6):
    d = {"model": "m", "messages": [{"role": "user", "content": text}], "max_tokens": words, "stream": stream}
    if user:
        d["metadata"] = {"user_id": user}
    if system:
        d["system"] = system
    return d


def call(gw_srv, payload, headers=None, path="/v1/messages?beta=true", method="POST", timeout=30):
    c = http.client.HTTPConnection("127.0.0.1", gw_srv.server_address[1], timeout=timeout)
    try:
        data = None if payload is None else json.dumps(payload).encode()
        c.request(method, path, body=data, headers={"content-type": "application/json", **(headers or {})})
        r = c.getresponse()
        return r.status, dict((k.lower(), v) for k, v in r.getheaders()), r.read()
    finally:
        c.close()


def closed_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Clock:
    """The gateway's `clock` under the test's control: time moves only when the test says so, so a queue timeout, a
    sticky wait or a down period never depends on how fast the box runs the threads around it."""

    def __init__(self):
        self.now, self.lock = 1_000_000.0, threading.Lock()

    def __call__(self):
        with self.lock:
            return self.now

    def advance(self, secs):
        with self.lock:
            self.now += secs


def until(pred, secs=60):  # a condition with a generous bound, not a duration the test depends on
    end = time.time() + secs
    while time.time() < end:
        if pred():
            return True
        time.sleep(0.02)
    return False


class Env(contextlib.ExitStack):
    """Fake engines plus a gateway over them: env.engines[name], env.gw, env.srv, env.lines (the log)."""

    def __init__(self, specs, **gw_kw):
        super().__init__()
        self.specs, self.gw_kw = specs, gw_kw

    def __enter__(self):
        super().__enter__()
        self.engines, ups = {}, []
        for name, spec in self.specs.items():
            spec = dict(spec)
            cap, key = spec.pop("cap", 4), spec.pop("key", "")
            url = spec.pop("url", None)
            if url is None:
                e = self.enter_context(FakeEngine(name=name, **{**FAST, **spec}))
                self.engines[name], url = e, e.endpoint
            ups.append(gateway.Upstream(name, url, cap, key))
        self.lines = []
        self.gw = gateway.Gateway(ups, log=self.lines.append, **self.gw_kw)
        self.srv = gateway.make_server(self.gw, "127.0.0.1", 0)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.callback(self.srv.server_close)
        self.callback(self.srv.shutdown)
        return self

    def post(self, payload, **kw):
        return call(self.srv, payload, **kw)

    def served_by(self, resp):
        return resp[1]["x-fake-engine"]


class Stickiness(unittest.TestCase):
    def test_a_late_failure_cannot_clear_a_conversations_new_upstream(self):
        a, b = [gateway.Upstream(name, "http://127.0.0.1", 1) for name in ("a", "b")]
        gw = gateway.Gateway([a, b], sticky_wait=0, clock=Clock())
        self.assertIs(gw.acquire("shared", "builder")[0], a)
        self.assertIs(gw.acquire("shared", "lead")[0], b)
        gw.release(b)
        gw.release(a, failed_key="shared")
        self.assertIs(gw.acquire("shared", "builder")[0], b)
        gw.release(b, failed_key="shared")
        self.assertNotIn("shared", gw.sticky)

    def test_a_conversation_stays_on_one_upstream_and_new_ones_spread(self):
        with Env({"a": {}, "b": {}}) as env:
            homes = {}
            for rnd in range(3):
                for u in range(6):
                    st, h, _ = env.post(body(f"turn {rnd}", user=f"user-{u}"))
                    self.assertEqual(st, 200)
                    homes.setdefault(u, set()).add(h["x-fake-engine"])
            self.assertTrue(all(len(v) == 1 for v in homes.values()), homes)
            self.assertEqual({next(iter(v)) for v in homes.values()}, {"a", "b"})

    def test_without_a_user_id_the_system_prompt_and_first_message_key_the_conversation(self):
        with Env({"a": {}, "b": {}}) as env:
            seen = {env.served_by(env.post(body("first", system="you are agent 7"))) for _ in range(4)}
            self.assertEqual(len(seen), 1)

    def test_session_key_matches_llm_router(self):
        k = gateway.session_key
        self.assertEqual(k(json.dumps({"metadata": {"user_id": "x"}}).encode()), k(json.dumps({"metadata": {"user_id": "x"}, "messages": [{"a": 1}]}).encode()))
        self.assertNotEqual(k(b'{"metadata": {"user_id": "x"}}'), k(b'{"metadata": {"user_id": "y"}}'))
        self.assertEqual(len(k(b"not json")), 40)
        self.assertEqual(len(k(b"[1, 2]")), 40)
        self.assertEqual(len(k(b'{"metadata": "oops", "messages": "no"}')), 40)


class Admission(unittest.TestCase):
    def test_a_release_cannot_grant_a_ticket_past_its_deadline_before_the_waiter_wakes(self):
        clock = Clock()
        u = gateway.Upstream("a", "http://127.0.0.1", 1)
        gw = gateway.Gateway([u], queue_timeout=5, max_queue=1, clock=clock)
        gw.acquire("first", "builder")
        answers = []

        def delayed():
            try:
                answers.append(gw.acquire("late", "lead"))
            except gateway.Refused as e:
                answers.append(e.status)

        waiter = threading.Thread(target=delayed, daemon=True)
        waiter.start()
        self.assertTrue(until(lambda: gw.status()["queue_total"] == 1))
        with gw.cond:
            clock.advance(5)
            gw.release(u)
        waiter.join(5)
        self.assertEqual(answers, [429])
        self.assertEqual((gw.status()["refused"], u.inflight), (1, 0))
        self.assertNotIn("late", gw.sticky)
        self.assertIs(gw.acquire("next", "builder")[0], u)
        gw.release(u)

    def test_queue_time_must_be_bounded_and_zero_allows_an_immediate_slot(self):
        u = gateway.Upstream("a", "http://127.0.0.1", 1)
        for timeout in (float("nan"), float("inf"), -1, "30", True):
            with self.subTest(timeout=timeout), self.assertRaisesRegex(gateway.GatewayError, "queue_timeout"):
                gateway.Gateway([u], queue_timeout=timeout)
        gw = gateway.Gateway([u], queue_timeout=0)
        self.assertIs(gw.acquire("first", "builder")[0], u)
        with self.assertRaises(gateway.Refused) as caught:
            gw.acquire("late", "lead")
        self.assertEqual(caught.exception.status, 429)
        gw.release(u)

    def test_requests_past_the_cap_queue_and_all_are_served(self):
        hold = threading.Event()
        with Env({"a": {"cap": 2, "hold": hold}}) as env:
            out = []
            ts = [threading.Thread(target=lambda i=i: out.append(env.post(body(f"q{i}", user=f"u{i}"))[0])) for i in range(5)]
            for t in ts:
                t.start()
            self.assertTrue(until(lambda: env.gw.status()["upstreams"][0]["inflight"] == 2 and env.gw.status()["queue_total"] == 3), env.gw.status())
            hold.set()
            for t in ts:
                t.join(30)
            self.assertEqual(sorted(out), [200] * 5)
            self.assertLessEqual(env.engines["a"].peak, 2)
            self.assertEqual(env.gw.status()["upstreams"][0]["inflight"], 0)

    def test_a_full_queue_and_a_long_wait_answer_429_with_retry_after(self):
        hold, clk = threading.Event(), Clock()
        with Env({"a": {"cap": 1, "hold": hold}}, max_queue=1, queue_timeout=60, clock=clk) as env:
            first = threading.Thread(target=lambda: env.post(body("one", user="1")))
            first.start()
            self.assertTrue(until(lambda: env.gw.status()["upstreams"][0]["inflight"] == 1))
            waiter = []
            t2 = threading.Thread(target=lambda: waiter.append(env.post(body("two", user="2"))))
            t2.start()
            self.assertTrue(until(lambda: env.gw.status()["queue_total"] == 1))
            st, h, b = env.post(body("three", user="3"))
            self.assertEqual(st, 429)
            self.assertEqual(h["retry-after"], "5")
            self.assertIn("queue is full", json.loads(b)["error"]["message"])
            t2.join(0.3)
            self.assertTrue(t2.is_alive())  # the clock has not moved: its 60s are not up
            clk.advance(61)
            t2.join(60)
            self.assertEqual(waiter[0][0], 429)  # waited past queue_timeout
            self.assertIn("waited", json.loads(waiter[0][2])["error"]["message"])
            hold.set()
            first.join(10)
            self.assertEqual(env.gw.status()["queue_total"], 0)

    def test_priority_lead_then_builder_then_shadow_first_come_first_served_within_one(self):
        hold = threading.Event()
        with Env({"a": {"cap": 1, "hold": hold}}) as env:
            threads = []

            def send(tag, prio):
                t = threading.Thread(target=lambda: env.post(body(tag, user=tag), headers={"x-agent-priority": prio} if prio else None))
                t.start()
                threads.append(t)

            send("first", "builder")
            self.assertTrue(until(lambda: env.gw.status()["upstreams"][0]["inflight"] == 1))
            for n, (tag, prio) in enumerate([("shadow1", "shadow"), ("builder1", "builder"), ("shadow2", "shadow"), ("lead1", "lead"),
                                             ("nohdr", None), ("junk", "root"), ("lead2", "LEAD")]):
                send(tag, prio)
                self.assertTrue(until(lambda n=n: env.gw.status()["queue_total"] == n + 1))
            hold.set()
            for t in threads:
                t.join(30)
            order = [b["messages"][0]["content"] for _, _, b in env.engines["a"].log if b]
            self.assertEqual(order, ["first", "lead1", "lead2", "builder1", "nohdr", "junk", "shadow1", "shadow2"])

    def test_a_pinned_upstream_that_is_full_is_waited_for_until_sticky_wait_then_the_conversation_moves(self):
        clk = Clock()
        with Env({"a": {"cap": 1}, "b": {"cap": 1}}, sticky_wait=40, clock=clk) as env:
            gw = env.gw
            ua, ub = gw.upstreams
            a1, _, _ = gw.acquire("k", "builder")
            self.assertIs(a1, ua)
            got = []
            t = threading.Thread(target=lambda: got.append(gw.acquire("k", "builder")))
            t.start()
            self.assertTrue(until(lambda: gw.status()["queue_total"] == 1))
            clk.advance(30)
            t.join(1)  # the loop looks again within a quarter second of real time; the clock says 30 of 40 sticky seconds
            self.assertEqual(got, [])  # b is free, but k's prefix cache lives on a: it waits
            clk.advance(11)
            t.join(60)
            self.assertIs(got[0][0], ub)
            self.assertGreaterEqual(got[0][1], 41)  # the queued seconds are the clock's
            gw.release(ua)
            gw.release(ub)

    def test_a_hung_up_client_gives_its_slot_back(self):
        with Env({"a": {"cap": 1, "token_delay": 0.05}}) as env:
            c = socket.create_connection(("127.0.0.1", env.srv.server_address[1]))
            data = json.dumps(body("go", user="u", stream=True, words=24)).encode()
            c.sendall(b"POST /v1/messages HTTP/1.0\r\ncontent-type: application/json\r\ncontent-length: " + str(len(data)).encode() + b"\r\n\r\n" + data)
            c.recv(200)
            c.close()
            self.assertTrue(until(lambda: env.gw.status()["upstreams"][0]["inflight"] == 0, 15), env.gw.status())


class Failover(unittest.TestCase):
    def test_retry_skips_the_unbounded_upstream_error_body(self):
        from unittest.mock import Mock, patch
        lines = []
        gw = gateway.Gateway([gateway.Upstream(name, "http://127.0.0.1", 1) for name in ("a", "b")], log=lines.append)
        handler = gateway.make_handler(gw)
        request = object.__new__(handler)
        request.path, request.headers = "/v1/models", {}
        request.send_response, request.end_headers = Mock(), Mock()
        first, second = Mock(), Mock()
        error, success = first.getresponse.return_value, second.getresponse.return_value
        error.status, error.read.return_value = 500, b"echoed request detail"
        success.status, success.getheaders.return_value, success.read1.return_value = 200, [], b""
        with patch.object(gateway._http, "connect", side_effect=[(first, ""), (second, "")]):
            request.do_GET()
        request.send_response.assert_called_once_with(200)
        error.read.assert_not_called()
        error.close.assert_called_once_with()
        self.assertFalse(any("echoed request" in line for line in lines))
        self.assertEqual([u.inflight for u in gw.upstreams], [0, 0])

    def test_a_5xx_before_any_byte_moves_the_request_and_marks_the_server_down(self):
        with Env({"a": {"status": 500}, "b": {}}, down_secs=30) as env:
            st, h, _ = env.post(body("x", user="u1"))
            self.assertEqual((st, h["x-fake-engine"]), (200, "b"))
            s = {u["name"]: u for u in env.gw.status()["upstreams"]}
            self.assertFalse(s["a"]["up"])
            self.assertTrue(s["b"]["up"])
            seen_before = len(env.engines["a"].log)
            for i in range(4):  # a is down: new conversations do not even try it
                self.assertEqual(env.served_by(env.post(body("y", user=f"n{i}"))), "b")
            self.assertEqual(len(env.engines["a"].log), seen_before)
            self.assertTrue(any("to=a" in l and "failed=upstream 500" in l and "sent=False" in l for l in env.lines), env.lines)

    def test_a_down_server_is_tried_again_after_down_secs(self):
        clk = Clock()
        with Env({"a": {"status": 500}, "b": {}}, down_secs=30, clock=clk) as env:
            env.post(body("x", user="u1"))
            clk.advance(29)
            self.assertFalse(env.gw.status()["upstreams"][0]["up"])
            clk.advance(2)
            self.assertTrue(env.gw.status()["upstreams"][0]["up"])

    def test_a_refused_connection_fails_over(self):
        with Env({"a": {"url": f"http://127.0.0.1:{closed_port()}"}, "b": {}}) as env:
            st, h, _ = env.post(body("x", user="u1"))
            self.assertEqual((st, h["x-fake-engine"]), (200, "b"))
            self.assertFalse(env.gw.status()["upstreams"][0]["up"])

    def test_a_413_moves_the_conversation_but_keeps_the_server_up(self):
        with Env({"a": {"status": 413}, "b": {}}) as env:
            st, h, _ = env.post(body("x", user="u1"))
            self.assertEqual((st, h["x-fake-engine"]), (200, "b"))
            self.assertTrue(env.gw.status()["upstreams"][0]["up"])

    def test_every_server_down_is_a_502_with_an_anthropic_shaped_error(self):
        with Env({"a": {"url": f"http://127.0.0.1:{closed_port()}"}, "b": {"url": f"http://127.0.0.1:{closed_port()}"}}) as env:
            st, h, b = env.post(body("x", user="u1"))
            self.assertEqual(st, 502)
            self.assertEqual(json.loads(b)["error"]["message"], "no model server answered")
            self.assertEqual(env.gw.status()["upstreams"][0]["inflight"], 0)

    def test_a_single_upstream_passes_its_error_through(self):
        with Env({"a": {"status": 500}}) as env:
            self.assertEqual(env.post(body("x", user="u"))[0], 500)


class Passthrough(unittest.TestCase):
    def test_streaming_arrives_as_the_upstream_produces_it(self):
        pause = threading.Event()  # the engine sends its first event, then holds the rest until the test lets go
        with Env({"a": {"pause": pause}}) as env:
            c = http.client.HTTPConnection("127.0.0.1", env.srv.server_address[1], timeout=120)
            c.request("POST", "/v1/messages", body=json.dumps(body("s", user="u", stream=True, words=12)).encode(), headers={"content-type": "application/json"})
            r = c.getresponse()
            self.assertEqual(r.getheader("content-type"), "text/event-stream")
            first = r.readline()  # a gateway that buffered the answer would block here until the timeout
            self.assertFalse(pause.is_set())
            self.assertTrue(first.startswith(b"data:"))
            pause.set()
            rest = r.read()
            c.close()
            self.assertIn(b"[DONE]", rest)

    def test_the_clients_auth_headers_reach_the_upstream_untouched(self):
        with Env({"a": {}}) as env:
            env.post(body("x", user="u"), headers={"x-api-key": "client-key-1", "authorization": "Bearer client-key-1", "anthropic-version": "2023-06-01"})
            _, h, _ = env.engines["a"].log[-1]
            low = {k.lower(): v for k, v in h.items()}
            self.assertEqual(low["x-api-key"], "client-key-1")
            self.assertEqual(low["authorization"], "Bearer client-key-1")
            self.assertEqual(low["anthropic-version"], "2023-06-01")
            self.assertNotIn("x-agent-priority", low)
            self.assertFalse(any("client-key-1" in l for l in env.lines))

    def test_a_keyless_upstream_off_loopback_gets_no_client_auth_and_loopback_keeps_it(self):
        lan = gateway.Upstream("lan", "http://192.168.1.50:8000", 1)
        auth = [("Authorization", "Bearer c"), ("x-api-key", "c"), ("anthropic-version", "1")]
        self.assertEqual(gateway.forwarded_headers(auth, lan), {"anthropic-version": "1"})
        local = gateway.Upstream("a", "http://127.0.0.1:8000", 1)
        self.assertEqual(gateway.forwarded_headers(auth, local), {k: v for k, v in auth})

    def test_a_browser_page_cannot_spend_a_held_key_through_the_gateway(self):
        with Env({"a": {"key": "lan-secret-9"}}) as env:
            st, _, _ = env.post(body("x", user="u"), headers={"origin": "http://evil.example"})
            self.assertEqual(st, 403)
            self.assertEqual(env.engines["a"].log, [])

    def test_an_upstream_with_its_own_key_replaces_the_clients_and_the_key_is_never_logged(self):
        with Env({"a": {"key": "lan-secret-9"}}) as env:
            env.post(body("x", user="u"), headers={"x-api-key": "client-key-1", "authorization": "Bearer client-key-1"})
            low = {k.lower(): v for k, v in env.engines["a"].log[-1][1].items()}
            self.assertEqual(low["x-api-key"], "lan-secret-9")
            self.assertEqual(low["authorization"], "Bearer lan-secret-9")
            self.assertFalse(any("lan-secret-9" in l or "client-key-1" in l for l in env.lines))

    def test_the_path_and_query_pass_through_and_a_get_is_forwarded(self):
        with Env({"a": {}}) as env:
            st, _, b = env.post(None, method="GET", path="/v1/models")
            self.assertEqual(st, 200)
            self.assertEqual(json.loads(b)["data"][0]["id"], "fake-model")
            env.post(body("x", user="u"), path="/v1/messages?beta=true")
            self.assertEqual(env.engines["a"].log[-1][0], "/v1/messages?beta=true")

    def test_the_log_line_keeps_llm_routers_shape_and_adds_priority_and_wait(self):
        with Env({"a": {}}) as env:
            env.post(body("x", user="u"), headers={"x-agent-priority": "lead"})
            self.assertEqual(len(env.lines), 1)
            self.assertRegex(env.lines[0], r"^to=a sess=[0-9a-f]{8} POST /v1/messages\?beta=true status=200 secs=\d+\.\d prio=lead queued=\d+\.\d$")

    def test_status_is_answered_locally_and_shows_the_state(self):
        with Env({"a": {"cap": 3}, "b": {"cap": 5}}) as env:
            env.post(body("x", user="u"))
            st, h, b = env.post(None, method="GET", path="/gateway/status")
            d = json.loads(b)
            self.assertEqual(st, 200)
            self.assertEqual([(u["name"], u["cap"]) for u in d["upstreams"]], [("a", 3), ("b", 5)])
            self.assertEqual(d["queue"], {"lead": 0, "builder": 0, "shadow": 0})
            self.assertEqual((d["requests"], d["conversations"]), (1, 1))
            self.assertFalse(any(p == "/gateway/status" for e in env.engines.values() for p, _, _ in e.log))
            self.assertNotIn("key", json.dumps(d).lower())

    def test_upload_memory_is_reserved_before_reading_and_released_even_on_a_short_body(self):
        with Env({"a": {}}, max_buffer_bytes=1024) as env:
            port = env.srv.server_address[1]
            with socket.create_connection(("127.0.0.1", port), timeout=5) as first:
                first.sendall(b"POST /v1/messages HTTP/1.0\r\nContent-Length: 1024\r\n\r\n{")
                self.assertTrue(until(lambda: env.gw.status()["buffered_bytes"] == 1024, 3))
                status, h, _ = env.post(body("hello"))
                self.assertEqual(status, 429)
                self.assertIn("retry-after", h)
                self.assertEqual(env.gw.status()["buffered_bytes"], 1024)
                self.assertEqual(env.gw.status()["queue_total"], 0)
                first.shutdown(socket.SHUT_WR)
                self.assertIn(b" 400 ", first.recv(200))
            self.assertTrue(until(lambda: env.gw.status()["buffered_bytes"] == 0, 3))
            self.assertEqual(env.engines["a"].log, [])
            self.assertEqual(env.post(body("hello"))[0], 200)
            self.assertTrue(until(lambda: env.gw.status()["buffered_bytes"] == 0, 3))

    def test_idle_upload_returns_its_budget(self):
        from unittest.mock import patch
        with Env({"a": {}}, max_buffer_bytes=16) as env, patch.object(gateway, "UPLOAD_SECONDS", 0.1):
            with socket.create_connection(env.srv.server_address, timeout=5) as first:
                first.sendall(b"POST /v1/messages HTTP/1.0\r\nContent-Length: 16\r\n\r\n{")
                self.assertIn(b" 408 ", first.recv(200))
            self.assertTrue(until(lambda: env.gw.status()["buffered_bytes"] == 0, 3))
            self.assertEqual(env.engines["a"].log, [])

    def test_too_large_for_the_buffer_budget_never_allocates_and_never_queues(self):
        with Env({"a": {}}, max_buffer_bytes=16) as env:
            self.assertEqual(env.post(body("hello"))[0], 413)
            self.assertEqual(env.gw.status()["buffered_bytes"], 0)
            self.assertEqual(env.engines["a"].log, [])
        for value in (0, -5, True, 3.5):
            with self.subTest(limit=value), self.assertRaises(gateway.GatewayError):
                gateway.Gateway([gateway.Upstream("m", "http://127.0.0.1", 1)], max_buffer_bytes=value)

    def test_bad_requests_are_refused_by_the_gateway(self):
        with Env({"a": {}}) as env:
            c = socket.create_connection(("127.0.0.1", env.srv.server_address[1]))
            c.sendall(b"POST /v1/messages HTTP/1.0\r\ncontent-length: abc\r\n\r\n")
            self.assertIn(b" 400 ", c.recv(200))
            c.close()
            c = socket.create_connection(("127.0.0.1", env.srv.server_address[1]))
            c.sendall(b"POST /v1/messages HTTP/1.0\r\ntransfer-encoding: chunked\r\n\r\n")
            self.assertIn(b" 411 ", c.recv(200))
            c.close()
            self.assertEqual(env.engines["a"].log, [])


class Config(unittest.TestCase):
    def write(self, d, obj):
        p = os.path.join(d, "gw.json")
        with open(p, "w") as f:
            json.dump(obj, f)
        return p

    def test_cap_from_a_bench_file_and_key_env(self):
        with tempfile.TemporaryDirectory() as d:
            bench_json = os.path.join(d, "bench.json")
            with open(bench_json, "w") as f:
                json.dump({"knee": 6, "reason": "x", "table": []}, f)
            p = self.write(d, {"upstreams": [{"name": "local", "url": "http://127.0.0.1:8790", "cap_from": bench_json},
                                             {"name": "lan", "url": "https://10.0.0.5:8000/v1/", "cap": 4, "key_env": "ORCH_TEST_KEY"}],
                               "down_secs": 5})
            gw = gateway.load_config(p, env={"ORCH_TEST_KEY": "k"})
            self.assertEqual([(u.name, u.cap, u.key) for u in gw.upstreams], [("local", 6, ""), ("lan", 4, "k")])
            self.assertEqual(gw.down_secs, 5)
            self.assertEqual(gw.upstreams[1].url, "https://10.0.0.5:8000/v1")

    def test_bad_configs_are_refused_by_name(self):
        with tempfile.TemporaryDirectory() as d:
            ok = {"name": "a", "url": "http://127.0.0.1:1", "cap": 2}
            for bad, why in (({"upstreams": []}, "non-empty"), ({"upstreams": [{"name": "a"}]}, "name and a url"),
                             ({"upstreams": [{**ok, "cap": 0}]}, "cap"), ({"upstreams": [{**ok, "cap": "6"}]}, "cap"),
                             ({"upstreams": [{**ok, "url": "ftp://x"}]}, "http(s)"), ({"upstreams": [ok, ok]}, "repeat"),
                             ({"upstreams": [{**ok, "key_env": "ORCH_NOT_SET"}]}, "ORCH_NOT_SET")):
                with self.assertRaises(gateway.GatewayError, msg=bad) as cm:
                    gateway.load_config(self.write(d, bad), env={})
                self.assertIn(why, str(cm.exception))
            nok = {"upstreams": [{"name": "a", "url": "http://x:1", "cap_from": self.write(d, {"knee": None})}]}
            with self.assertRaises(gateway.GatewayError):
                gateway.load_config(self.write(d, nok), env={})


class LogFile(unittest.TestCase):
    def test_log_lines_cannot_be_forged_and_a_symlink_log_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.log")
            log = gateway.file_logger(p)
            log("to=a evil\nto=b forged line\r\x00end")
            log.close()
            with open(p) as f:
                lines = f.read().splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(os.stat(p).st_mode & 0o777, 0o600)
            victim = os.path.join(d, "victim")
            with open(victim, "w") as f:
                f.write("keep")
            os.symlink(victim, os.path.join(d, "l.log"))
            with self.assertRaises(OSError):
                gateway.file_logger(os.path.join(d, "l.log"))
            with open(victim) as f:
                self.assertEqual(f.read(), "keep")


if __name__ == "__main__":
    unittest.main()
