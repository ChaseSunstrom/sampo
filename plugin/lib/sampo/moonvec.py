"""T-5183 (child k2 of T-4338, Moons at scale): the moons' embedding vectors in a compact cache with a bucketed nearest
search. The funnel cached every row's vector as one JSON line in moons/vectors.jsonl (about 1 KB a row of 64 numbers, the
whole file parsed on every `_reps`), and `_nearest` compared a row with the whole pool. At 10,000 moons both grow with
the pool; here:

- vectors.bin holds float32 rows (the array module, this machine's byte order) one after another; vectors.idx holds one
  JSON line per row, {id, model, row, dim}, `row` being the row's first float in vectors.bin (models differ in dimension,
  so it is an offset, not a count). A row is written to the bin first and its idx line last, so a crash leaves at worst
  bytes no idx line points at; an idx line whose rows run past the bin's end is ignored.
- migrate(d) turns an old vectors.jsonl into the two files once (the old file stays untouched for rollback).
- Vectors.load(model, ids) seeks to the rows asked for and reads those only; Vectors.ids(model) is the set of cached ids.
- nearest(rep, x, pool) is a random-hyperplane (cosine LSH) search: TABLES tables of BITS hyperplanes each hash every
  unit vector to a bucket; a query compares only with the pool rows sharing a bucket with it in some table, and the
  best of those wins. A pool under MIN_POOL, or a query whose buckets are empty, is the caller's linear scan.
  ponytail: an approximate answer for a pair under the bar; a row whose nearest is over the bar is found with a
  probability the test measures (tests/test_moons_vectors.py), and a caller that needs the true nearest asks for the
  linear scan."""
import array
import collections
import itertools
import json
import math
import operator
import os
import random
import stat
import tempfile

from sampo import core as c

_BITS = bytes.maketrans(b"\x00\x01", b"01")  # a table of 0/1 bytes to the digits int(, 2) reads

BIN, IDX, LEGACY = "vectors.bin", "vectors.idx", "vectors.jsonl"
BITS, TABLES, PROBES, MIN_POOL, SEED = 10, 12, 3, 512, 5183
MAX_DIM = 65536  # a corrupt index cannot request a file-sized read


def _valid(e):
    v = e.get("vec")
    return isinstance(e.get("id"), str) and isinstance(e.get("model"), str) and isinstance(v, list) and v \
        and len(v) <= MAX_DIM and all(type(x) in (int, float) and abs(x) <= 3.40282346e38 for x in v)


def _paths(d):
    return os.path.join(d, BIN), os.path.join(d, IDX), os.path.join(d, LEGACY)


def _regular(path):
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise OSError("expected an unlinked regular vector cache file")


def _rows(path):
    try:
        _regular(path)
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    v = json.loads(line)
                except (ValueError, RecursionError):
                    continue
                if isinstance(v, dict):
                    yield v
    except FileNotFoundError:
        return


def pending(d):
    """True when an old vectors.jsonl waits to be migrated (and the compact cache does not exist yet)."""
    b, i, old = _paths(d)
    return os.path.isfile(old) and not (os.path.isfile(i) and os.path.isfile(b))


def migrate(d):
    """Stream one legacy row at a time. Keep the original and publish the new index last."""
    b, i, old = _paths(d)
    with c.lock(os.path.join(d, ".vectors")):
        if not pending(d):
            return False
        _regular(b)
        _regular(i)
        with tempfile.TemporaryDirectory(dir=d, prefix=".vectors-") as tmp:
            data, index, _ = _paths(tmp)
            with open(data, "wb") as fb, open(index, "w", encoding="utf-8") as fi:
                for e in _rows(old):
                    if _valid(e):
                        at = fb.tell() // 4
                        array.array("f", e["vec"]).tofile(fb)
                        fi.write(json.dumps({"id": e["id"], "model": e["model"], "row": at, "dim": len(e["vec"])}) + "\n")
                for f in (fb, fi):
                    f.flush()
                    os.fsync(f.fileno())
            os.replace(data, b)
            os.replace(index, i)
    return True


_SEEN = collections.OrderedDict()  # only the two newest parsed offset tables


def _index(d):
    """Latest valid offset per model and id, plus whether the index points beyond the binary data."""
    b, i, _ = _paths(d)
    _regular(i)
    _regular(b)
    try:
        st = os.stat(i)
    except FileNotFoundError:
        return {}, False
    try:
        bs = os.stat(b).st_size
    except FileNotFoundError:
        bs = 0
    key = (st.st_ino, st.st_size, st.st_mtime_ns, bs)
    if (hit := _SEEN.get(i)) and hit[0] == key:
        return hit[1]
    out, damaged = collections.defaultdict(dict), False
    for e in _rows(i):
        r, n = e.get("row"), e.get("dim")
        if isinstance(e.get("id"), str) and isinstance(e.get("model"), str) and type(r) is int and type(n) is int \
                and r >= 0 and 0 < n <= MAX_DIM:
            if (r + n) * 4 <= bs:
                out[e["model"]][e["id"]] = (r, n)
            else:
                damaged = True
    _SEEN[i] = (key, (out, damaged))
    while len(_SEEN) > 2:
        _SEEN.popitem(last=False)
    return out, damaged


class Vectors:
    """The cache of one moons folder: which (model, id) rows it holds, a row's floats on demand, rows appended."""

    def __init__(self, d):
        self.d = d
        self.index, _ = _index(d)

    def models(self):
        return sorted(self.index)

    def ids(self, model):
        return self.index.get(model, {}).keys()

    def has_all(self, model, ids):
        rows = self.index.get(model, {})
        return all(i in rows for i in ids)

    def load(self, model, ids, transform=None):
        """{id: [floats]} of the ids this model has, read from their rows only (in file order: one pass over the bin)."""
        rows = self.index.get(model, {})
        want = sorted((rows[i] + (i,) for i in dict.fromkeys(ids) if i in rows))
        out = {}
        if want:
            with open(os.path.join(self.d, BIN), "rb") as f:
                for r, n, i in want:
                    f.seek(r * 4)
                    a = array.array("f")
                    a.frombytes(f.read(n * 4))
                    if len(a) != n:
                        raise OSError("incomplete vector cache read")
                    out[i] = transform(a) if transform else a.tolist()
        return out

    def append(self, model, got):
        """Append floats before their index rows, serializing only vector writers."""
        if not got:
            return
        b, i, _ = _paths(self.d)
        with c.lock(os.path.join(self.d, ".vectors")):
            # An incomplete index entry must not become valid by pointing at a later row's floats.
            index, damaged = _index(self.d)
            if damaged:
                c.write_atomic(i, "".join(json.dumps({"id": k, "model": m, "row": r, "dim": n}) + "\n"
                                           for m, rows in index.items() for k, (r, n) in rows.items()))
            lines = []
            fd = os.open(b, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, "ab") as f:
                f.write(b"\0" * (-f.tell() % 4))
                for key, vec in got.items():
                    if not _valid({"id": key, "model": model, "vec": vec}):
                        raise ValueError("invalid embedding vector")
                    lines.append(json.dumps({"id": key, "model": model, "row": f.tell() // 4, "dim": len(vec)}))
                    array.array("f", vec).tofile(f)
                f.flush()
                os.fsync(f.fileno())
            c.append_line(i, "\n".join(lines), nofollow=True)
            self.index, _ = _index(self.d)


class Representations(dict):
    """Let the bucket index go when the caller releases the vectors."""
    index = None


class Index:
    """Random-hyperplane buckets over unit vectors: TABLES tables of BITS hyperplanes. add(id, v) files a vector under
    its bucket in each table; nearest(v, allowed) is the best match among the vectors sharing a bucket with v."""

    def __init__(self, dim, bits=BITS, tables=TABLES, probes=PROBES, seed=SEED):
        r = random.Random(seed)
        self.dim, self.bits, self.probes = dim, bits, probes
        self.planes = [[r.gauss(0, 1) for _ in range(dim)] for _ in range(bits * tables)]  # table t holds t*bits..+bits
        self.buckets = [collections.defaultdict(list) for _ in range(tables)]
        self.vec, self.order = {}, {}
        self.compared = 0  # the vectors the last query compared with

    def _proj(self, v):
        """v's projection on every hyperplane, in one C-level pass (a Python loop over 120 planes a vector is the cost
        of adding 10,000 rows)."""
        return list(map(math.sumprod, itertools.repeat(v), self.planes))

    def _key(self, proj):
        """A table's bucket number from its planes' projections: bit j (the first plane the top bit) is 1 when v lies on
        the plane's positive side."""
        return int(bytes(map(operator.gt, proj, itertools.repeat(0.0))).translate(_BITS), 2)

    def _keys(self, v):
        n = self.bits
        proj = self._proj(v)
        return [self._key(proj[i:i + n]) for i in range(0, len(proj), n)]

    def add(self, key, v):
        if key in self.vec or len(v) != self.dim:
            return
        self.vec[key], self.order[key] = v, len(self.order)
        for table, k in zip(self.buckets, self._keys(v)):
            table[k].append(key)

    def nearest(self, v, allowed=None, *, pool=None):
        """Best allowed (similarity, id), or (0.0, None). Ties follow this pool, else insertion order."""
        if len(v) != self.dim:
            self.compared = 0
            return 0.0, None
        seen, n, allproj = set(), self.bits, self._proj(v)
        for t, table in enumerate(self.buckets):
            proj = allproj[t * n:(t + 1) * n]
            k = self._key(proj)
            seen.update(table.get(k, ()))
            for j in sorted(range(n), key=lambda j: abs(proj[j]))[:self.probes]:  # the likeliest near misses
                seen.update(table.get(k ^ (1 << (n - 1 - j)), ()))
        if allowed is not None:
            seen &= allowed
        self.compared = len(seen)
        best, tied = None, set()
        for key in seen:
            score = math.sumprod(v, self.vec[key])
            if best is None or score > best:
                best = score
                tied.clear()
            if score == best:
                tied.add(key)
        if not tied:
            return 0.0, None
        # A parent omitted on an earlier query can precede every indexed row now.
        # Consult the current order only on an actual tie.
        if pool is not None and len(tied) > 1:
            return best, next(key for key in pool if key in tied)
        return best, min(tied, key=self.order.__getitem__)


def nearest(rep, x, pool):
    """Search eligible rows. A caller with no matching bucket falls back to the exact scan."""
    v = rep[x]
    ix = getattr(rep, "index", None)
    if ix is None or ix.dim != len(v):
        ix = Index(len(v))
        if isinstance(rep, Representations):
            rep.index = ix
    allowed = set(pool)
    if missing := allowed.difference(ix.vec):
        for key in pool:
            if key in missing:
                ix.add(key, rep[key])
    sim, near = ix.nearest(v, allowed, pool=pool)
    return (sim, near) if near is not None else None
