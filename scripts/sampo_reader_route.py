"""Opt-in local proposal reader for a bounded offline trial. No runner, profiles, state or CLI."""
import contextlib
import http.client
import io
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import threading
import time


_MODEL = "qwen3.5:4b"
_DIGEST = "d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04"
_MIB = 1 << 20
_HOLDS = ("SAMPO_NO_LOCAL_MODELS", "FOREMAN_NO_LOCAL_MODELS", "SAMPO_NO_NET", "FOREMAN_NO_NET")


def _require(ok):
    if not ok:
        raise RuntimeError("reader check failed")


def _available():
    def sample(path, pattern):
        value, = re.findall(pattern, Path(path).read_text(), re.MULTILINE)
        return value

    _require(not any(os.environ.get(k) for k in _HOLDS))
    load = os.getloadavg()[0]
    _require(type(load) in (int, float) and 0 <= load <= 17)
    _require(int(sample("/proc/meminfo", r"^MemAvailable:[ \t]+([0-9]+) kB$")) >= 11 * 1024**2)
    for kind, limit in (("cpu", 15), ("memory", .5)):
        _require(float(sample("/proc/pressure/" + kind, r"^some avg10=([0-9]+(?:\.[0-9]+)?)(?=\s|$)")) <= limit)
    value = subprocess.check_output(
        ["/usr/bin/nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
        stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, timeout=3, env={"LC_ALL": "C"}).strip()
    _require(re.fullmatch("[0-9]+", value) and int(value) >= 3072)
    return (int(value) - 3072) * _MIB


def _object(raw):
    def unique(pairs):
        obj = dict(pairs)
        _require(len(obj) == len(pairs))
        return obj

    obj = json.loads(raw, object_pairs_hook=unique, parse_constant=lambda _: _require(False))
    _require(type(obj) is dict)
    return obj


def _remaining(end):
    seconds = end - time.monotonic()
    _require(seconds > 0)
    return seconds


class _Reader(io.RawIOBase):
    """Use the original deadline for every socket read, including partial headers and chunked bodies."""
    def __init__(self, sock, end):
        self.sock, self.end = sock, end

    def makefile(self, mode):
        return io.BufferedReader(self)

    def readable(self):
        return True

    def readinto(self, buf):
        self.sock.settimeout(_remaining(self.end))
        return self.sock.recv_into(buf)


def _request(path, body=None):
    _require(not any(os.environ.get(k) for k in _HOLDS))
    chat = path == "chat"
    _require(path in ("tags", "ps", "chat") and chat == (body is not None))
    method, limit = ("POST", 16384) if chat else ("GET", 262144)
    data = json.dumps(body).encode() if chat else b""
    header = (f"{method} /api/{path} HTTP/1.1\r\nHost: 127.0.0.1:11434\r\nConnection: close\r\n"
              f"Content-Type: application/json\r\nContent-Length: {len(data)}\r\n\r\n").encode()
    end = time.monotonic() + (30 if chat else 3)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as peer:
        peer.settimeout(_remaining(end))
        peer.connect(("127.0.0.1", 11434))
        peer.settimeout(_remaining(end))
        peer.sendall(header + data)
        with http.client.HTTPResponse(_Reader(peer, end)) as res:
            res.begin()
            h = res.headers
            # Reject proxy, redirect, authentication and billing extensions on this keyless route.
            _require(res.status == 200 and res.version == 11 and not h.defects)
            _require({k.lower() for k in h} <= {"date", "connection", "content-type", "content-length",
                                                "transfer-encoding", "server", "vary", "cache-control"})
            content, = h.get_all("Content-Type", [])
            _require(re.fullmatch(r"application/json(?:; *charset=utf-8)?", content, re.IGNORECASE))
            lengths, encodings = h.get_all("Content-Length", []), h.get_all("Transfer-Encoding", [])
            if encodings:
                _require(not lengths and encodings == ["chunked"])
            else:
                _require(len(lengths) == 1 and re.fullmatch("[0-9]+", lengths[0]) and 0 < int(lengths[0]) <= limit)
            raw = res.read(limit + 1)
            _require(len(raw) <= limit and (not lengths or len(raw) == int(lengths[0])))
    _remaining(end)
    _require(not any(os.environ.get(k) for k in _HOLDS))
    return _object(raw.decode("utf-8"))


def _models(path):
    obj = _request(path)
    _require(set(obj) == {"models"} and type(obj["models"]) is list)
    return obj["models"]


def _identity(row):
    _require(row["name"] == _MODEL and row.get("model", _MODEL) == _MODEL and row["digest"] == _DIGEST
             and type(row["size"]) is int and row["size"] > 0)
    _require(row.keys() <= {"name", "model", "digest", "details", "size", "modified_at", "expires_at",
                            "size_vram", "context_length", "capabilities"})
    if "capabilities" in row:
        caps = row["capabilities"]
        _require(type(caps) is list and "completion" in caps and set(caps) <= {"completion", "vision", "tools", "thinking"})
    details = row.get("details", {})
    _require(details.keys() <= {"parent_model", "format", "family", "families", "parameter_size",
                                "quantization_level", "context_length", "embedding_length", "runner"})
    _require(details.get("runner", "llamacpp") == "llamacpp")
    for key in ("context_length", "embedding_length"):
        _require(type(details.get(key, 1)) is int and details.get(key, 1) > 0)
    _require(all(isinstance(details.get(key, ""), str) for key in
                 ("format", "parent_model", "family", "parameter_size", "quantization_level")))


def _check(*, loaded=False):
    free = _available()
    tag, = [row for row in _models("tags") if row["name"] == _MODEL or row.get("model") == _MODEL]
    _identity(tag)
    residents = _models("ps")
    if not residents:
        # Cold-start floor from the 4B pilot, increased if the registered model itself is larger.
        _require(not loaded and free >= max(3500 * _MIB, tag["size"]))
        return
    row, = residents
    _identity(row)
    _require(type(row["size_vram"]) is int and row["size_vram"] == row["size"])


def _choice(obj, count):
    _require(obj.keys() <= {"model", "created_at", "message", "done_reason", "done", "prompt_eval_count",
                            "eval_count", "total_duration", "load_duration", "prompt_eval_duration", "eval_duration"})
    _require(obj["model"] == _MODEL and obj["done"] is True and obj["done_reason"] == "stop")
    _require(type(obj.get("created_at", "")) is str)
    _require(all(type(value) is int and value >= 0 for k, value in obj.items() if k.endswith("_duration")))
    prompt, output = obj["prompt_eval_count"], obj["eval_count"]
    _require(type(prompt) is int and type(output) is int and 1 <= output <= 32 and 1 <= prompt <= 2048 - output)
    msg = obj["message"]
    _require(msg.keys() <= {"role", "content", "thinking"} and msg["role"] == "assistant" and msg.get("thinking", "") == "")
    _require(type(msg["content"]) is str and len(msg["content"]) <= 128)
    result = _object(msg["content"])
    _require(set(result) == {"pick"} and type(result["pick"]) is int and 0 <= result["pick"] <= count)
    return dict(pick=result["pick"], prompt=prompt, output=output)


class Route:
    """Two simultaneous, independent calls at most. The caller owns the total trial budget."""
    def __init__(self, *, enabled=False):
        self._enabled = enabled is True
        self._slots = threading.BoundedSemaphore(2)

    @contextlib.contextmanager
    def _admitted(self):
        if not self._enabled or not self._slots.acquire(blocking=False):
            raise RuntimeError("reader disabled or busy")
        try:
            _check()
            yield
        except Exception:
            # Never relay response text, headers, prompts or subprocess diagnostics.
            raise RuntimeError("local reader unavailable or invalid response") from None
        finally:
            self._slots.release()

    def admit(self):
        with self._admitted():
            return True

    def choose(self, prompt: str, count: int) -> dict:
        if (type(prompt) is not str or not 0 < len(prompt) <= 2400 or not prompt.strip()
                or re.search(r"[\ud800-\udfff]", prompt) or type(count) is not int or not 1 <= count <= 10):
            raise ValueError("invalid proposal prompt or count")
        schema = dict(type="object", properties={"pick": dict(type="integer", enum=list(range(count + 1)))},
                      required=["pick"], additionalProperties=False)
        system = f"Return only JSON with pick. Choose one numbered option 1 to {count}, or 0 to abstain."
        body = dict(model=_MODEL, stream=False, think=False, format=schema,
                    messages=[dict(role="system", content=system), dict(role="user", content=prompt)],
                    options=dict(temperature=0, num_ctx=2048, num_predict=32))
        with self._admitted():
            start = time.monotonic()
            reply = _request("chat", body)
            elapsed = time.monotonic() - start
            _check(loaded=True)
            return dict(_choice(reply, count), seconds=elapsed)
