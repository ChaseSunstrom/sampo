"""Synthetic protocol and admission tests only. No Ollama, hardware or state access."""
from concurrent.futures import ThreadPoolExecutor
import contextlib
import io
import json
import os
import socket
import subprocess
import threading
import unittest
from unittest.mock import patch

import sampo_reader_route as r


MODEL = "qwen3.5:4b"
DIGEST = "d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04"
SIZE = 3400 << 20
TAG = dict(name=MODEL, model=MODEL, digest=DIGEST, size=SIZE)
GPU = dict(TAG, size_vram=SIZE)
MESSAGE = dict(role="assistant", content='{"pick":2}')
GOOD = dict(model=MODEL, done=True, done_reason="stop", message=MESSAGE, prompt_eval_count=77, eval_count=5)


def frame(data, *, status=200, headers=None):
    body = data.encode() if isinstance(data, str) else json.dumps(data).encode()
    if headers is None:
        headers = f"Content-Length: {len(body)}"
    return f"HTTP/1.1 {status} fixture\r\nContent-Type: application/json\r\n{headers}\r\n\r\n".encode() + body


class FakeSocket(contextlib.AbstractContextManager):
    def __init__(self, answer):
        self.answer = answer
        self.stream = None
        self.timeouts = []

    def __exit__(self, *exc):
        return False

    def settimeout(self, value):
        self.timeouts.append(value)

    def connect(self, addr):
        self.addr = addr

    def sendall(self, raw):
        self.stream = io.BytesIO(self.answer(raw))

    def recv_into(self, buf):
        return self.stream.readinto(buf)


class ReaderRoute(unittest.TestCase):
    def setUp(self):
        st = contextlib.ExitStack()
        self.addCleanup(st.close)
        self.socket = st.enter_context(patch.object(socket, "socket", side_effect=self.client))
        self.smi = st.enter_context(patch.object(subprocess, "check_output", return_value="6572\n"))
        self.load = st.enter_context(patch.object(os, "getloadavg", return_value=(17.0, 0., 0.)))
        self.files = {"/proc/meminfo": "MemAvailable: 11534336 kB\n",
                      "/proc/pressure/cpu": "some avg10=15.00 avg60=0.00 total=0\n",
                      "/proc/pressure/memory": "some avg10=0.50 avg60=0.00 total=0\n"}
        st.enter_context(patch.object(r.Path, "read_text", lambda p: self.files[str(p)]))
        st.enter_context(patch.dict(os.environ, {}, clear=True))
        self.tags = [TAG]
        self.resident = []
        self.after = [GPU]
        self.chat = frame(GOOD)
        self.chat_seen = False
        self.peers, self.requests = [], []
        self.route = r.Route(enabled=True)

    def client(self, family, kind):
        self.assertEqual((family, kind), (socket.AF_INET, socket.SOCK_STREAM))
        peer = FakeSocket(self.answer)
        self.peers.append(peer)
        return peer

    def answer(self, raw):
        header, body = raw.split(b"\r\n\r\n")
        request = header.split(b"\r\n")[0]
        self.requests.append((header, body))
        if request == b"GET /api/tags HTTP/1.1":
            return frame(dict(models=self.tags))
        if request == b"GET /api/ps HTTP/1.1":
            return frame(dict(models=self.after if self.chat_seen else self.resident))
        self.assertEqual(request, b"POST /api/chat HTTP/1.1")
        self.chat_seen = True
        return self.chat

    def test_opt_in_and_each_global_hold_precede_resources(self):
        for route in (r.Route(), r.Route(enabled=1), r.Route(enabled="yes")):
            with self.assertRaises(RuntimeError):
                route.admit()
            with self.assertRaises(RuntimeError):
                route.choose("x", 1)
        for k in ("FOREMAN_NO_LOCAL_MODELS", "SAMPO_NO_LOCAL_MODELS", "FOREMAN_NO_NET", "SAMPO_NO_NET"):
            with patch.dict(os.environ, {k: "1"}), self.assertRaises(RuntimeError):
                self.route.choose("x", 1)
        self.socket.assert_not_called()
        self.smi.assert_not_called()

    def test_prompt_and_count_are_checked_before_access(self):
        for prompt, count in [("a" * 2401, 1), ("\ud800", 2), (" ", 2), ("x", True), ("x", 0), ("x", 11), (None, 2), ("x", 1.0)]:
            with self.assertRaises(ValueError):
                self.route.choose(prompt, count)
        self.socket.assert_not_called()
        self.smi.assert_not_called()

    def test_fixed_uncredentialed_schema_and_usage(self):
        with patch.dict(os.environ, OLLAMA_HOST="elsewhere", HTTP_PROXY="elsewhere", OLLAMA_API_KEY="never"):
            self.assertIs(self.route.admit(), True)
            result = self.route.choose("a" * 2400, 10)
        self.assertEqual(result, dict(pick=2, prompt=77, output=5, seconds=result["seconds"]))
        self.assertGreaterEqual(result["seconds"], 0.)
        self.assertEqual(len(self.peers), 7)
        for peer, (header, _) in zip(self.peers, self.requests):
            self.assertEqual(peer.addr, ("127.0.0.1", 11434))
            self.assertNotIn(b"Authorization", header)
            self.assertNotIn(b"never", header)
            self.assertTrue(peer.timeouts and all(0 < n <= 30 for n in peer.timeouts))
        sent, = [json.loads(body) for _, body in self.requests if body]
        self.assertEqual(sent["model"], MODEL)
        self.assertFalse(sent["stream"] or sent["think"])
        self.assertNotIn("tools", sent)
        self.assertNotIn("keep_alive", sent)
        self.assertEqual(sent["options"], {"temperature": 0, "num_ctx": 2048, "num_predict": 32})
        self.assertEqual(sent["format"], dict(type="object", properties={"pick": dict(type="integer", enum=list(range(11)))},
                                              required=["pick"], additionalProperties=False))
        self.chat = frame(dict(GOOD, message=dict(MESSAGE, content='{"pick":0}')))
        self.assertEqual(self.route.choose("abstain", 1)["pick"], 0)

    def test_local_capabilities_are_metadata_only_and_chunked_json_is_read_to_completion(self):
        self.tags = [dict(TAG, capabilities=["completion", "vision", "tools", "thinking"],
                          details=dict(format="gguf", context_length=262144, embedding_length=2560,
                                       runner="llamacpp", parent_model="", family="qwen35", families=["qwen35"],
                                       parameter_size="4.7B", quantization_level="Q4_K_M"))]
        original = self.answer

        def chunked(raw):
            payload = original(raw).split(b"\r\n\r\n")[1]
            frames = b"".join(b"%x\r\n" % len(part) + part + b"\r\n" for part in (payload[:7], payload[7:]))
            return (b"HTTP/1.1 200 OK\r\nContent-Type: application/json; charset=utf-8\r\n"
                    b"Transfer-Encoding: chunked\r\n\r\n" + frames + b"0\r\n\r\n")

        self.answer = chunked
        self.assertEqual(self.route.choose("x", 2)["pick"], 2)
        sent, = [json.loads(body) for _, body in self.requests if body]
        self.assertNotIn("tools", sent)
        self.assertFalse(sent["think"])

    def test_missing_ambiguous_or_remote_tags_and_non_gpu_residents(self):
        for self.tags in ([], [TAG, TAG], [dict(TAG, digest=DIGEST[:12])], [dict(TAG, model="other")],
                          [dict(TAG, size=True)], [dict(TAG, remote_host="remote")], [dict(TAG, cost=0)],
                          [dict(TAG, details=dict(cost=0))], [dict(TAG, capabilities=["completion", "remote"])]):
            with self.assertRaises(RuntimeError):
                self.route.admit()
        self.tags = [TAG]
        for self.resident in ([GPU, GPU], [dict(GPU, name="other")], [dict(GPU, digest="x")],
                              [dict(GPU, size_vram=SIZE - 1)], [dict(GPU, size_vram=True)], [dict(GPU, size=0)]):
            with self.assertRaises(RuntimeError):
                self.route.choose("x", 2)
        self.assertFalse(self.chat_seen)

    def test_pressure_limits_and_cold_headroom_are_inclusive(self):
        self.assertTrue(self.route.admit())
        for key, sample in (("/proc/meminfo", "MemAvailable: 11534335 kB"), ("/proc/pressure/cpu", "some avg10=15.01"),
                            ("/proc/pressure/memory", "some avg10=0.51"), ("/proc/pressure/cpu", "full avg10=0.00"),
                            ("/proc/pressure/memory", "some avg10=nan")):
            with patch.dict(self.files, {key: sample}), self.assertRaises(RuntimeError):
                self.route.admit()
        for n in (17.001, float("nan")):
            self.load.return_value = (n, 0., 0.)
            with self.assertRaises(RuntimeError):
                self.route.admit()
        self.load.return_value = (0., 0., 0.)
        self.tags = [dict(TAG, size=(3500 << 20) + 1)]
        with self.assertRaises(RuntimeError):
            self.route.admit()
        self.tags = [TAG]
        self.smi.return_value = "6571"
        with self.assertRaises(RuntimeError):
            self.route.admit()
        self.resident = [GPU]
        self.smi.return_value = "3072"
        self.assertTrue(self.route.admit())
        for self.smi.return_value in ("3071", "4096\n8192", "missing"):
            with self.assertRaises(RuntimeError):
                self.route.admit()

    def test_postcheck_requires_stable_residency_and_headroom(self):
        for self.after in ([], [dict(GPU, digest="other")], [GPU, GPU], [dict(GPU, size_vram=SIZE - 1)]):
            self.chat_seen = False
            with self.assertRaises(RuntimeError):
                self.route.choose("x", 2)
            self.assertTrue(self.chat_seen, "testing failure on the post-check")
        self.after = [GPU]
        self.chat_seen = False
        self.smi.side_effect = ["6572", "3071"]
        with self.assertRaises(RuntimeError):
            self.route.choose("x", 2)

    def test_closed_json_and_complete_unpriced_usage(self):
        for change in (dict(done=False), dict(done=1), dict(model="other"), dict(done_reason="length"),
                       dict(prompt_eval_count=2047), dict(eval_count=33), dict(eval_count=False), dict(cost=0),
                       dict(error="failure"), dict(created_at={"price": 0}), dict(total_duration=-1),
                       dict(message=dict(MESSAGE, tool_calls=[{}])),
                       dict(message=dict(MESSAGE, thinking="reason")), dict(message=dict(MESSAGE, role="user"))):
            self.chat = frame(dict(GOOD, **change))
            with self.assertRaises(RuntimeError):
                self.route.choose("x", 2)
        for text in ('{"pick":2,"pick":1}', '{"pick":true}', '{"pick":1.0}', '{"pick":-1}', '{"pick":3}',
                     '{"pick":0,"cost":0}', '{"pick":NaN}', '{"pick":1} {}', '[]', 'untrusted response'):
            self.chat = frame(dict(GOOD, message=dict(MESSAGE, content=text)))
            with self.assertRaises(RuntimeError) as error:
                self.route.choose("x", 2)
            self.assertNotIn(text, str(error.exception))

    def test_bad_http_and_dribbling_body_never_redirect_or_fall_back(self):
        charged = frame(GOOD).replace(b"Content-Length:", b"X-Price: 0.002\r\nContent-Length:")
        for self.chat in (charged, frame(GOOD, status=302), frame(GOOD, headers="Content-Length: 10000"),
                          frame(GOOD, headers="Content-Length: 1\r\nContent-Length: 1"),
                          frame('{"done":false,' + json.dumps(GOOD)[1:]), frame("x" * 200000)):
            before = len(self.requests)
            self.chat_seen = False
            with self.assertRaises(RuntimeError):
                self.route.choose("x", 2)
            self.assertEqual(sum(bool(body) for _, body in self.requests[before:]), 1)
        self.chat = frame(GOOD)
        now = [1.]
        def dribble(peer, buf):
            now[0] += .5
            return peer.stream.readinto(memoryview(buf)[:1])
        with patch.object(FakeSocket, "recv_into", dribble), patch.object(r.time, "monotonic", lambda: now[0]):
            with self.assertRaises(RuntimeError):
                self.route.admit()
            self.assertLessEqual(now[0], 32)

    def test_hold_between_checks_cancels_request_and_releases_both_slots(self):
        original = self.answer

        def stop(raw):
            data = original(raw)
            os.environ["SAMPO_NO_LOCAL_MODELS"] = "1"
            return data

        self.answer = stop
        for _ in range(2):
            with self.assertRaises(RuntimeError):
                self.route.choose("x", 1)
            os.environ.pop("SAMPO_NO_LOCAL_MODELS")
        self.assertFalse(self.chat_seen)
        self.assertEqual(len(self.requests), 2)
        self.answer = original
        self.assertTrue(self.route.admit())

    def test_two_callers_can_overlap_without_sharing_replies(self):
        self.resident = [GPU]
        arrived = threading.Barrier(3)
        release = threading.Event()
        original = self.answer

        def wait(raw):
            if not raw.startswith(b"POST"):
                return original(raw)
            question = json.loads(raw.split(b"\r\n\r\n")[1])["messages"][-1]["content"]
            arrived.wait(timeout=3)
            release.wait(timeout=3)
            return frame(dict(GOOD, message=dict(MESSAGE, content=json.dumps(dict(pick=int(question))))))

        self.answer = wait
        with ThreadPoolExecutor(max_workers=2) as pool:
            runs = [pool.submit(self.route.choose, str(k), 2) for k in (1, 2)]
            try:
                arrived.wait(timeout=3)
                with self.assertRaises(RuntimeError):
                    self.route.choose("0", 2)
            finally:
                release.set()
        self.assertEqual([job.result()["pick"] for job in runs], [1, 2])
