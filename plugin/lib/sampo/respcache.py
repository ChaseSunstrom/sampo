"""T-8996: an exact-match response cache for model calls that are asked to be deterministic.

models.complete(..., deterministic=True) looks here first. The key is the sha256 of the harness name, the profile name, the
model, the messages and the sorted (path, git blob hash) of the input files the answer depends on, so an answer is reused
only when every one of them is byte for byte the same. It is opt-in: a call without the flag never reads or writes it.

The store is state/respcache/<key>.json, one file per answer, written atomically. It is bounded three ways: RESP_KEEP
entries, RESP_BYTES in all, and RESP_TTL_S seconds of age; the oldest go first. A cache that can't be read or written is a
miss: no error here ever reaches the caller, and an unreadable input file is no key at all (the call is made plain).
"""
import hashlib
import json
import os
import time

from sampo import core as c

RESP_KEEP = 500  # answers kept
RESP_BYTES = 16 * 1024 * 1024  # bytes kept, all answers together
RESP_TTL_S = 7 * 24 * 3600  # an answer older than this is a miss
MAX_INPUT_BYTES = 8 * 1024 * 1024  # an input file larger than this makes no key (the blob hash would read it whole)


CACHE_SUB = "respcache"  # the answers' folder under the state folder


def cache_dir():
    return os.path.join(c.state_dir(), CACHE_SUB)


def blob_hash(path):
    """git's blob id of the file's bytes (sha1 of 'blob <size>\\0' + bytes), or None when it can't be read whole."""
    try:
        if os.path.getsize(path) > MAX_INPUT_BYTES:
            return None
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def key(harness, profile, model, messages, files=(), root=None, extra=None):
    """The cache key, or None when an input file can't be hashed (fail closed: no key, no caching). `extra` is whatever else
    shapes the answer (tools, schema, token cap): it is part of the hash when given."""
    pairs = []
    for rel in sorted({str(x) for x in files or ()}):
        h = blob_hash(os.path.join(root, rel) if root else rel)
        if h is None:
            return None
        pairs.append([rel, h])
    body = json.dumps([str(harness), str(profile), str(model), messages, pairs, extra], sort_keys=True, default=str,
                      separators=(",", ":"))
    return hashlib.sha256(body.encode("utf-8", "replace")).hexdigest()


def _path(k):
    return os.path.join(c.state_dir(), CACHE_SUB, f"{k}.json")  # the same file cache_dir() holds, built from the state folder


def get(k, now=None):
    """The stored answer for key k, or None: a miss, an expired entry (removed), or any read error."""
    now = time.time() if now is None else now
    try:
        with open(_path(k)) as f:
            row = json.load(f)
        if not isinstance(row, dict) or not isinstance(row.get("value"), dict) or not isinstance(row.get("ts"), (int, float)):
            return None
        if now - row["ts"] > RESP_TTL_S:
            try:
                os.unlink(_path(k))
            except OSError:
                pass
            return None
        return row["value"]
    except (OSError, ValueError):
        return None


def put(k, value, now=None):
    """Store `value` (a JSON-able dict) under key k, then prune. Any error is swallowed: the next call is a miss."""
    now = time.time() if now is None else now
    try:
        os.makedirs(cache_dir(), exist_ok=True)
        c.write_atomic(_path(k), json.dumps({"ts": now, "value": value}, sort_keys=True), durable=False)
        prune(now)
    except (OSError, ValueError, TypeError):
        pass


def prune(now=None):
    """Drop the expired answers, then the oldest until RESP_KEEP entries and RESP_BYTES bytes hold."""
    now = time.time() if now is None else now
    rows = []
    try:
        names = os.listdir(cache_dir())
    except OSError:
        return
    for n in names:
        p = os.path.join(cache_dir(), n)
        if not n.endswith(".json"):
            continue
        try:
            with open(p) as f:
                ts = json.load(f).get("ts")
            ts = ts if isinstance(ts, (int, float)) else 0
            rows.append((ts, n, os.path.getsize(p)))
        except (OSError, ValueError, AttributeError):
            ts = 0
            try:
                rows.append((0, n, os.path.getsize(p)))  # a torn file is the oldest: it goes first
            except OSError:
                pass
    rows.sort()
    live = [r for r in rows if now - r[0] <= RESP_TTL_S]
    drop = [r for r in rows if r not in live]
    total = sum(r[2] for r in live)
    while live and (len(live) > RESP_KEEP or total > RESP_BYTES):
        r = live.pop(0)
        total -= r[2]
        drop.append(r)
    for _, n, _ in drop:
        try:
            os.unlink(os.path.join(cache_dir(), n))
        except OSError:
            pass
