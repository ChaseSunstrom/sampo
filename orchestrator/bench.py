"""Agent-traffic benchmark (T-12981 step 2).

Agents share one long system prompt and each has its own context block, then take several turns; every third request
asks for a tool-call JSON. Requests are fixed by a seed (no turn depends on an earlier answer), so two runs, or two
configs, see byte-identical prompts: the quality gate compares answers case by case. Measured per run: completion
tok/s, TTFT p50/p95, latency p50/p95, errors. Streaming SSE against /v1/chat/completions, temperature 0.
"""
import hashlib
import http.client
import json
import random
import socket
import threading
import time
from dataclasses import dataclass

from . import _http

TOOL_MARK = "[[tool]]"
MAX_EVENT_BYTES = 1024 * 1024
MAX_STREAM_BYTES = 8 * MAX_EVENT_BYTES
VOCAB = ("repo module function test branch commit merge lane task review patch file path error trace config cache token "
         "prompt agent tool call result diff line name value list queue worker engine model kernel batch prefix").split()


@dataclass(frozen=True)
class Case:
    id: str
    agent: int
    turn: int
    kind: str          # "chat" | "tool"
    messages: tuple
    max_tokens: int

    def body(self, model):
        return {"model": model, "messages": list(self.messages), "max_tokens": self.max_tokens, "temperature": 0, "seed": 0,
                "stream": True, "stream_options": {"include_usage": True}}


def _text(rng, words):
    return " ".join(rng.choice(VOCAB) for _ in range(words))


def build_workload(agents=8, turns=3, prefix_words=400, context_words=80, tool_every=3, max_tokens=64, seed=1):
    """Cases in turn-major order (every agent's turn 1, then every agent's turn 2, ...), as a fleet of agents arrives."""
    rng = random.Random(seed)
    system = "You are a coding agent. Shared rules: " + _text(rng, prefix_words)
    contexts = [f"Agent {a} notes: " + _text(rng, context_words) for a in range(agents)]
    history = [[(_text(rng, 12), _text(rng, 20)) for _ in range(turns)] for _ in range(agents)]
    cases, n = [], 0
    for t in range(turns):
        for a in range(agents):
            msgs = [{"role": "system", "content": system}, {"role": "user", "content": contexts[a]}]
            for q, ans in history[a][:t]:
                msgs += [{"role": "user", "content": q}, {"role": "assistant", "content": ans}]
            tool = tool_every > 0 and n % tool_every == tool_every - 1
            q = history[a][t][0]
            if tool:
                q += f' Respond ONLY with a JSON tool call {{"name": "...", "arguments": {{...}}}}. {TOOL_MARK}'
            else:
                q += " Answer in two sentences."
            msgs.append({"role": "user", "content": q})
            cases.append(Case(f"a{a:02d}t{t}", a, t, "tool" if tool else "chat", tuple(msgs), max_tokens))
            n += 1
    return cases


def percentile(values, p):
    """Nearest-rank percentile; None for no values (a missing number is not a zero)."""
    if not values:
        return None
    s = sorted(values)
    return s[min(len(s) - 1, max(0, int(-(-p * len(s) // 100)) - 1))]


def _expire(sock):
    # A stream that trickles bytes never hits the socket idle timeout. Interrupt
    # the original socket even when getresponse has handed it to HTTPResponse.
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass  # already closed


def _one(endpoint, model, case, api_key, timeout):
    """Send one case; returns a dict with ok, text, tokens, ttft, lat, error."""
    rec = {"id": case.id, "kind": case.kind, "ok": False, "text": "", "tokens": 0, "ttft": None, "lat": None, "error": "", "usage": False}
    t0 = time.monotonic()
    conn = timer = None
    try:
        h = {"content-type": "application/json", **_http.auth_headers(api_key, endpoint)}  # before any connection is made
        conn, prefix = _http.connect(endpoint, timeout)
        conn.request("POST", prefix + "/v1/chat/completions", body=json.dumps(case.body(model)).encode(), headers=h)
        if isinstance(conn.sock, socket.socket):
            timer = threading.Timer(max(0, timeout - (time.monotonic() - t0)), _expire, (conn.sock,))
            timer.daemon = True
            timer.start()
        r = conn.getresponse()
        if r.status != 200:
            rec["error"] = f"status {r.status}"
            return rec
        chunks, text, remaining = 0, [], MAX_STREAM_BYTES
        while True:
            line = r.readline(min(MAX_EVENT_BYTES, remaining) + 1)
            if time.monotonic() - t0 >= timeout:
                raise TimeoutError("benchmark response deadline exceeded")
            remaining -= len(line)
            if len(line) > MAX_EVENT_BYTES or remaining < 0:
                raise ValueError("SSE response exceeds byte limit")
            if not line:
                break
            line = line.strip()
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip()
            if data == b"[DONE]":
                rec["ok"] = True
                break
            try:
                ev = json.loads(data)
            except ValueError:
                rec["error"] = "bad SSE event"
                break
            if not isinstance(ev, dict) or ev.get("error") is not None:
                raise ValueError("bad SSE event")
            usage = ev.get("usage")
            if usage is not None:
                if not isinstance(usage, dict):
                    raise ValueError("bad SSE usage")
                if "completion_tokens" in usage:
                    n = usage["completion_tokens"]
                    if type(n) is not int or n < 0:
                        raise ValueError("bad SSE completion count")
                    rec["tokens"], rec["usage"] = n, True
            choices = ev.get("choices", [])
            if not isinstance(choices, list):
                raise ValueError("bad SSE choices")
            for c in choices:
                if not isinstance(c, dict) or not isinstance(c.get("delta", {}), dict):
                    raise ValueError("bad SSE choice")
                piece = c.get("delta", {}).get("content")
                if piece is not None and not isinstance(piece, str):
                    raise ValueError("bad SSE content")
                if piece:
                    if rec["ttft"] is None:
                        rec["ttft"] = time.monotonic() - t0
                    text.append(piece)
                    chunks += 1
        if not rec["usage"]:
            rec["tokens"] = chunks
        rec["text"] = "".join(text)
        if rec["ok"] and not rec["text"].strip():
            rec["ok"], rec["error"] = False, "empty answer"
        if not rec["ok"] and not rec["error"]:
            rec["error"] = "stream ended without [DONE]"
    except (OSError, ValueError, RecursionError, http.client.HTTPException) as e:
        rec["error"] = f"{type(e).__name__}: {str(e)[:100]}"
    finally:
        rec["lat"] = time.monotonic() - t0
        if timer is not None:
            timer.cancel()
        if conn is not None:
            conn.close()
    return rec


def run_bench(endpoint, model, cases, concurrency, api_key=None, timeout=120):
    """Run `cases` with `concurrency` requests in flight. The result keeps every answer for the gate."""
    todo = list(cases)
    expected = {case.id for case in todo}
    if len(expected) != len(todo):
        raise ValueError("benchmark case IDs must be unique")
    # Request identity belongs to the workload. Engines and model labels may differ.
    # Compute it before starting the throughput clock and keep prompts out of the result.
    inputs = {case.id: hashlib.sha256(json.dumps(case.body(""), sort_keys=True).encode()).hexdigest()
              for case in todo}
    lock = threading.Lock()
    recs = []

    def worker():
        while True:
            with lock:
                if not todo:
                    return
                case = todo.pop(0)
            rec = _one(endpoint, model, case, api_key, timeout)
            with lock:
                recs.append(rec)

    t0 = time.monotonic()
    threads = [threading.Thread(target=worker, daemon=True) for _ in range(max(1, min(concurrency, len(expected) or 1)))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    if len(recs) != len(expected) or {r["id"] for r in recs} != expected:
        raise ValueError("incomplete benchmark. A worker did not report every assigned case")
    wall = max(time.monotonic() - t0, 1e-9)
    ok = [r for r in recs if r["ok"]]
    errs = [r for r in recs if not r["ok"]]
    toks = sum(r["tokens"] for r in ok)
    ttfts = [r["ttft"] for r in ok if r["ttft"] is not None]
    lats = [r["lat"] for r in ok]
    return {"endpoint": endpoint, "model": model, "concurrency": concurrency, "n": len(recs), "errors": len(errs),
            "error_samples": sorted({r["error"] for r in errs})[:3], "wall_s": round(wall, 4), "completion_tokens": toks,
            "tok_s": round(toks / wall, 3), "req_s": round(len(ok) / wall, 3),
            "tokens_source": "usage" if ok and all(r["usage"] for r in ok) else "chunks",
            "ttft_p50": percentile(ttfts, 50), "ttft_p95": percentile(ttfts, 95),
            "lat_p50": percentile(lats, 50), "lat_p95": percentile(lats, 95),
            "cases": {r["id"]: {"text": r["text"], "ok": r["ok"], "kind": r["kind"],
                                "input_sha256": inputs[r["id"]]} for r in recs}}


def summary(res):
    """The numbers of a run without the answers, for printing and for trial logs."""
    return {k: v for k, v in res.items() if k != "cases"}


def find_knee(endpoint, model, cases, levels=(1, 2, 4, 8, 16, 32), api_key=None, gain=0.10, timeout=120):
    """The concurrency past which more requests in flight buy less than `gain` more tok/s (or start to fail): the
    admission cap for the gateway. Returns {"knee", "reason", "table"}; the table keeps every level measured."""
    table, knee, reason = [], None, "highest level measured still gained"
    prev = None
    for lv in levels:
        res = run_bench(endpoint, model, cases, lv, api_key, timeout)
        row = {"concurrency": lv, "tok_s": res["tok_s"], "ttft_p95": res["ttft_p95"], "errors": res["errors"]}
        table.append(row)
        if res["errors"]:
            reason = f"errors at {lv}"
            break
        if res["tok_s"] <= 0:
            reason = f"no measured output at {lv}"
            break
        if prev is not None and res["tok_s"] < prev["tok_s"] * (1 + gain):
            reason = f"{lv} gained under {int(gain * 100)}% over {prev['concurrency']}"
            break
        knee, prev = lv, row
    return {"knee": knee, "reason": reason, "table": table}
