"""T-5178. Incremental counts for the append-only Sampo idea and decision logs.

Each offset follows a complete newline. A parseable last row without a newline is included
in this response only. File identity and a sample at the old boundary distinguish appends
from rotations. This derived index may be discarded at any time.
"""
import hashlib
import json
import os

from sampo import core as c

INDEX = "index.json"
VERSION = 2
_open = open  # tests count bytes from the two source files


def _load(path):
    try:
        with _open(path, encoding="utf-8") as f:
            idx = json.load(f)
        if (isinstance(idx, dict) and idx.get("v") == VERSION and isinstance(idx.get("files"), dict)
                and type(idx.get("rows")) is int and idx["rows"] >= 0
                and isinstance(idx.get("ids"), dict)
                and all(type(n) is int and n > 0 for n in idx["ids"].values())
                and sum(idx["ids"].values()) <= idx["rows"]
                and isinstance(idx.get("fate"), dict)
                and all(isinstance(v, list) and len(v) == 3 and all(isinstance(s, str) for s in v)
                        for v in idx["fate"].values())):
            return idx
    except (OSError, ValueError, RecursionError):
        pass
    return {"v": VERSION, "files": {}, "rows": 0, "ids": {}, "fate": {}}


def _boundary(f, off):
    f.seek(max(0, off - 4096))
    return hashlib.sha256(f.read(min(off, 4096))).hexdigest()


def _record(idx, raw, candidates):
    try:
        row = json.loads(raw.decode("utf-8", errors="replace"))
    except (ValueError, RecursionError):
        return
    if not isinstance(row, dict):
        return
    key = row.get("id")
    if candidates:
        idx["rows"] += 1
        if isinstance(key, str):
            idx["ids"][key] = idx["ids"].get(key, 0) + 1
    elif isinstance(key, str):
        idx["fate"][key] = [row[k] if isinstance(row.get(k), str) else "" for k in ("stage", "verdict", "at")]


def _reset(idx, name, candidates):
    idx["files"].pop(name, None)
    if candidates:
        idx.update(rows=0, ids={})
    else:
        idx["fate"] = {}


def _advance(idx, folder, name, candidates):
    """Read one open descriptor up to its initial size. Return dirty flag and any unsealed tail."""
    state = idx["files"].get(name)
    try:
        source = _open(os.path.join(folder, name), "rb")
    except FileNotFoundError:
        _reset(idx, name, candidates)
        return state is not None, b""
    with source as f:
        st = os.fstat(f.fileno())
        stamp = [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns]
        off = state.get("off") if isinstance(state, dict) else None
        old = state.get("stamp") if isinstance(state, dict) else None
        valid = (type(off) is int and isinstance(old, list) and len(old) == 5
                 and all(type(n) is int for n in old) and 0 <= off <= old[2] <= st.st_size
                 and old[:2] == stamp[:2] and (old == stamp or old[2] < st.st_size)
                 and state.get("boundary") == _boundary(f, off))
        if not valid:
            _reset(idx, name, candidates)
            off = 0
        if valid and off == st.st_size:
            return False, b""
        f.seek(off)
        tail = b""
        for raw in f:
            if off + len(raw) > st.st_size:
                break  # a concurrent append belongs to the next snapshot
            if not raw.endswith(b"\n"):
                tail = raw
                break
            _record(idx, raw, candidates)
            off += len(raw)
            if off == st.st_size:
                break
        updated = {"off": off, "stamp": stamp, "boundary": _boundary(f, off)}
        idx["files"][name] = updated
        return updated != state, tail


def snapshot(p, folder=None):
    """Return row counts, candidate ID multiplicities and the last stage, verdict and time per ID."""
    from sampo import moonscale as ms
    # Alternate inputs are read-only. An index write belongs only to this project's state.
    store = os.path.join(p.dir, ms.MOONS_DIR)
    folder = os.fspath(folder) if folder else store
    path = os.path.join(folder, INDEX)
    idx = _load(path)
    changed, pending_row = _advance(idx, folder, ms.CANDIDATES, True)
    moved, pending_event = _advance(idx, folder, ms.FUNNEL, False)
    if (changed or moved) and folder == store:
        try:
            c.write_atomic(os.path.join(store, INDEX), json.dumps(idx, separators=(",", ":")), durable=False)
        except OSError:
            pass  # the source data still gives a complete answer on read-only storage
    for raw, candidates in ((pending_row, True), (pending_event, False)):
        if raw:
            _record(idx, raw, candidates)
    return idx
