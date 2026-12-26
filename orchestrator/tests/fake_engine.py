"""A scripted OpenAI-compatible engine on 127.0.0.1 (ephemeral port) for the orchestrator's tests. No GPU, no LAN.

Its speed and its answers follow the canonical config (the same knob names the adapters use), so the tuner has something
real to find: more slots and prefix caching raise tok/s, speculative k helps up to 3 and hurts past it, kv_dtype fp8 is
faster but corrupts words and tool-call JSON (the gate must refuse it), and a little seeded noise at temperature 0 makes
the baseline disagree with itself the way a batched engine does (T-12982).
"""
import contextlib
import hashlib
import json
import random
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

WORDS = ("alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon phi chi "
         "psi omega").split()


def words_for(text, n):
    h = hashlib.sha256(text.encode()).digest()
    out, i = [], 0
    while len(out) < n:
        out.append(WORDS[h[i % len(h)] % len(WORDS)] + str(h[(i * 7 + 3) % len(h)] % 10))
        i += 1
        if i % len(h) == 0:
            h = hashlib.sha256(h).digest()
    return out


ENGINES = {}  # endpoint -> the live FakeEngine behind it, for scripted_bench


@contextlib.contextmanager
def scripted_bench():
    """Inside it bench.run_bench reports wall_s, tok_s and req_s from the engine's scripted delays (FakeEngine.scripted_wall)
    instead of the clock: the requests still go over HTTP and every answer, count and error is real, only the timing
    numbers are replaced. For tests whose subject is what the tuner or the knee finder does with the numbers."""
    from orchestrator import bench
    real = bench.run_bench

    def run(endpoint, model, cases, concurrency, *a, **kw):
        eng = ENGINES.get(endpoint)
        since = len(eng.service) if eng else 0
        res = real(endpoint, model, cases, concurrency, *a, **kw)
        if eng is not None and len(eng.service) > since and res["n"] > res["errors"]:
            wall = eng.scripted_wall(since, concurrency)
            res.update(wall_s=round(wall, 4), tok_s=round(res["completion_tokens"] / wall, 3),
                       req_s=round((res["n"] - res["errors"]) / wall, 3))
        return res
    with mock.patch.object(bench, "run_bench", run):
        yield


class FakeEngine:
    def __init__(self, config=None, token_delay=0.002, prefill_delay=0.03, noise=0.01, seed=7, models=("fake-model",),
                 status=200, hold=None, name="fake", words=24, port=0, inside=None, pause=None):
        self.port = port
        # inside: an Event every request waits on once it holds a slot; pause: an Event a streamed answer waits on after
        # its first event. Tests release them instead of sleeping, so no assertion depends on how fast the box is.
        self.inside, self.pause = inside, pause
        self.service = []  # (prefix key, decode seconds, cache hit) per request served: the scripted clock's input
        self.config = dict(config or {})
        self.token_delay, self.prefill_delay, self.noise, self.models = token_delay, prefill_delay, noise, list(models)
        self.status, self.hold, self.name, self.words = status, hold, name, words  # hold: an Event the answer waits for
        self.rng, self.rng_lock = random.Random(seed), threading.Lock()
        self.slots = threading.Semaphore(int(self.config.get("max_seqs", 2)))
        self.seen_prefix, self.lock = set(), threading.Lock()
        self.inflight = self.peak = self.served = 0
        self.log = []  # (path, headers dict, body dict)
        self.httpd = None

    # ---- behaviour from the config ---------------------------------------------------------------------------------
    def per_token(self):
        k = int(self.config.get("spec_k", 0) or 0)
        d = self.token_delay / (1 + 0.35 * k) if k <= 3 else self.token_delay * (1 + 0.15 * (k - 3))
        return d * 0.8 if self.config.get("kv_dtype") in ("fp8", "fp8_e5m2", "fp8_e4m3", "q4_0") else d

    def degrade(self):
        return 0.25 if self.config.get("kv_dtype") in ("fp8", "fp8_e5m2", "fp8_e4m3", "q4_0") else 0.0

    def answer(self, body):
        msgs = body.get("messages") or []
        last = str(msgs[-1].get("content")) if msgs else ""
        if "[[tool]]" in last:
            call = {"name": "read_file", "arguments": {"path": "src/" + words_for(last, 1)[0] + ".py"}}
            text = json.dumps(call)
            units = [text[i:i + 4] for i in range(0, len(text), 4)]
            with self.rng_lock:
                if self.rng.random() < self.degrade() * 2:
                    units[-1] = units[-1][:-1]  # a truncated call: invalid JSON
            return units
        units = [w + " " for w in words_for(last, min(int(body.get("max_tokens") or self.words), self.words))]
        with self.rng_lock:
            for i in range(len(units)):
                if self.rng.random() < self.noise + self.degrade():
                    units[i] = "zz "
        return units

    def prefill_cost(self, body):
        """(seconds to sleep, prefix key, whether the prefix was already cached)."""
        msgs = body.get("messages") or []
        key = hashlib.sha1(json.dumps(msgs[:1]).encode()).hexdigest()
        with self.lock:
            hit = key in self.seen_prefix
            self.seen_prefix.add(key)
        if self.config.get("prefix_caching", True) and hit:
            return self.prefill_delay * 0.1, key, hit
        return self.prefill_delay, key, hit

    # ---- the scripted clock ----------------------------------------------------------------------------------------
    def scripted_wall(self, since, concurrency):
        """Seconds the requests served after `since` take on an engine with this many slots, from the scripted delays
        alone: a longest-first schedule over min(slots, concurrency) servers. It reads no clock, so it is the same on an
        idle box and a loaded one. Which request of a prefix pays the cold prefill depends on arrival order, so the cost
        goes to the group's shortest decode instead: the multiset of times, and so the answer, never varies."""
        with self.lock:
            rows = list(self.service[since:])
        cache = self.config.get("prefix_caching", True)
        groups = {}
        for key, decode, hit in rows:
            groups.setdefault(key, []).append((decode, hit))
        times = []
        for g in groups.values():
            g.sort()
            cold = sum(1 for _, hit in g if not hit)
            for i, (decode, _) in enumerate(g):
                times.append(decode + (self.prefill_delay if i < cold or not cache else self.prefill_delay * 0.1))
        times.sort(reverse=True)
        servers = [0.0] * max(1, min(int(self.config.get("max_seqs", 2)), concurrency, len(times)))
        for t in times:
            servers[servers.index(min(servers))] += t
        return max(servers)

    # ---- server ----------------------------------------------------------------------------------------------------
    def start(self):
        engine = self

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def log_message(self, *a):
                pass

            def _send(self, status, body, ctype="application/json", extra=None):
                data = body if isinstance(body, bytes) else json.dumps(body).encode()
                self.send_response(status)
                self.send_header("content-type", ctype)
                self.send_header("content-length", str(len(data)))
                self.send_header("x-fake-engine", engine.name)
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                with engine.lock:
                    engine.log.append((self.path, dict(self.headers.items()), None))
                if self.path.rstrip("/") == "/v1/models":
                    self._send(200, {"object": "list", "data": [{"id": m, "object": "model"} for m in engine.models]})
                else:
                    self._send(404, {"error": "no such path"})

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("content-length") or 0))
                try:
                    body = json.loads(raw or b"{}")
                except ValueError:
                    return self._send(400, {"error": "bad json"})
                with engine.lock:
                    engine.log.append((self.path, dict(self.headers.items()), body))
                if engine.hold is not None:
                    engine.hold.wait(30)
                if engine.status != 200:
                    return self._send(engine.status, {"error": "scripted failure"})
                with engine.lock:
                    engine.inflight += 1
                    engine.peak = max(engine.peak, engine.inflight)
                self._counted = False
                try:
                    with engine.slots:
                        if engine.inside is not None:
                            engine.inside.wait(60)
                        cost, key, hit = engine.prefill_cost(body)
                        time.sleep(cost)
                        units = engine.answer(body)
                        with engine.lock:
                            engine.service.append((key, engine.per_token() * len(units), hit))
                        try:
                            self._reply(body, units)
                        except (BrokenPipeError, ConnectionResetError):
                            pass  # the client (or the gateway) hung up mid-stream
                finally:
                    self._release()

            def _reply(self, body, units):
                n_in = sum(len(str(m.get("content"))) for m in body.get("messages") or []) // 4
                usage = {"prompt_tokens": n_in, "completion_tokens": len(units), "total_tokens": n_in + len(units)}
                if not body.get("stream"):
                    time.sleep(engine.per_token() * len(units))
                    self._release()
                    return self._send(200, {"id": "c1", "object": "chat.completion", "model": body.get("model"), "usage": usage,
                                            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "".join(units)}}]})
                self.send_response(200)
                self.send_header("content-type", "text/event-stream")
                self.send_header("x-fake-engine", engine.name)
                self.end_headers()

                def event(obj):
                    self.wfile.write(b"data: " + (obj if isinstance(obj, bytes) else json.dumps(obj).encode()) + b"\n\n")
                    self.wfile.flush()
                event({"id": "c1", "object": "chat.completion.chunk", "choices": [{"index": 0, "delta": {"role": "assistant"}}]})
                if engine.pause is not None:
                    engine.pause.wait(60)
                for u in units:
                    time.sleep(engine.per_token())
                    event({"id": "c1", "object": "chat.completion.chunk", "choices": [{"index": 0, "delta": {"content": u}}]})
                if (body.get("stream_options") or {}).get("include_usage"):
                    event({"id": "c1", "object": "chat.completion.chunk", "choices": [], "usage": usage})
                self._release()  # the slot is free before the client can see the end, so it cannot start the next one early
                event(b"[DONE]")

            def _release(self):
                if not self._counted:
                    self._counted = True
                    with engine.lock:
                        engine.inflight -= 1
                        engine.served += 1

        self.httpd = ThreadingHTTPServer(("127.0.0.1", self.port), H)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        ENGINES[self.endpoint] = self
        return self.endpoint

    @property
    def endpoint(self):
        return f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def stop(self):
        for ev in (self.hold, self.inside, self.pause):
            if ev is not None:
                ev.set()
        ENGINES.pop(self.endpoint if self.httpd else None, None)
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *a):
        self.stop()


class FakeLauncher:
    """A tuner launcher over FakeEngine: `with launcher(config) as endpoint`. OOM when gpu_mem >= 0.97."""

    def __init__(self, **engine_kw):
        self.kw, self.launched = engine_kw, []

    def __call__(self, config):
        launcher = self

        class Ctx:
            def __enter__(self):
                from orchestrator.tune import LaunchError
                if float(config.get("gpu_mem", 0) or 0) >= 0.97:
                    raise LaunchError("CUDA out of memory (scripted)")
                self.engine = FakeEngine(config, **launcher.kw)
                launcher.launched.append(dict(config))
                return self.engine.start()

            def __exit__(self, *a):
                self.engine.stop()
        return Ctx()


def main(argv):
    """Script mode, for the process launcher's test: fake_engine.py --port N [--slots S]."""
    port, slots = 0, 2
    it = iter(argv)
    for a in it:
        if a == "--port":
            port = int(next(it))
        elif a == "--slots":
            slots = int(next(it))
    FakeEngine({"max_seqs": slots}, port=port).start()
    threading.Event().wait()


if __name__ == "__main__":
    main(sys.argv[1:])
