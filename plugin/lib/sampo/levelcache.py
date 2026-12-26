"""T-5043 (slice of T-4339, Kalevala depth): the pure store and arithmetic under Kalevala's levels. Nothing here spends,
asks a model or reads a ledger; a later slice wires it to kalevala.share.

Result cache: a graded (setup, scenario) pair is stored once under a directory the caller names, one file per pair
(<sha256 of the canonical JSON of [grader version, setup, scenario]>.json holding {key, result}), and is never run again: `run` returns
the stored result and calls the runner only for a pair not stored. The key is the canonical JSON, so dict order does not
matter and ("ab", "c") is not ("a", "bc"); the file name is the hash, so no setup or scenario text reaches a path. The
first graded result stands (`put` returns False for a pair already stored), published by exclusive link so racing
writers store one result. A runner that raises stores nothing; a file that does not parse (a torn write) counts as missing.

Level budget: level k's budget is a fixed fraction FRAC of level k-1's, budget(k) = base * frac**k (level 0 the top). A
fraction above 0.5 is refused, so the total across any depth is under base/(1-frac) <= 2 * base, which is under twice the
total of depth 2 (base * (1 + frac)) and under twice the top level's own budget, however deep the stack.

Ticks: level k ticks once per `every` rounds of level k-1, so after `rounds` rounds of level 0 it has ticked
rounds // every**k times; due(k, round) says whether it ticks on a given round."""
import copy
import hashlib
import json
import math
import os
import tempfile
import warnings

from sampo import core as c

GRADER_VERSION = "1"  # T-7533: bump when the scoring rules change. Prior files stay available for rollback.
FRAC = 0.5       # each level's budget is this fraction of the level below it (the top of the stack, level 0, has the base)
MAX_FRAC = 0.5   # the largest fraction accepted: above it the total across depths could pass twice the top level's budget
EVERY = 3        # level k ticks once per this many rounds of level k-1
MAX_DEPTH = 64   # levels in a stack; a loop over depth is bounded by this
_MISSING = object()
# ponytail: per-process memo of paid results that could not be stored; a new process reruns such a pair. A spill file under
# the dir is the upgrade path if that matters.
_UNSTORED = {}


def _plain(v):
    """Raises TypeError for a dict key that is not a string: JSON would write 1 and "1" alike, so two pairs would share a name."""
    if isinstance(v, dict):
        for k, x in v.items():
            if not isinstance(k, str):
                raise TypeError("a key must be a string, got %r" % (k,))
            _plain(x)
    elif isinstance(v, (list, tuple)):
        for x in v:
            _plain(x)


def key(setup, scenario):
    """The pair's name: sha256 of the canonical JSON of [grader version, setup, scenario]. TypeError for a value JSON can't hold."""
    _plain([setup, scenario])
    text = json.dumps([GRADER_VERSION, setup, scenario], sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def path(d, setup, scenario):
    return os.path.join(d, key(setup, scenario) + ".json")


def _load(f, k):
    try:
        doc = json.load(f)
    except (ValueError, RecursionError):
        return _MISSING
    if not isinstance(doc, dict) or doc.get("key") != k or "result" not in doc:
        return _MISSING
    return doc["result"]


def _read(p, k):
    """The stored result at p for key k, or _MISSING for no file, a torn one or one that isn't this pair's."""
    try:
        with c.open_regular(p) as f:
            return _load(f, k)
    except OSError:
        return _MISSING


def get(d, setup, scenario):
    """The stored result, or None when the pair has not been graded (use has() to tell a stored None from a miss)."""
    r = _read(path(d, setup, scenario), key(setup, scenario))
    return None if r is _MISSING else r


def has(d, setup, scenario):
    return _read(path(d, setup, scenario), key(setup, scenario)) is not _MISSING


def put(d, setup, scenario, result):
    """Store a graded result; True when stored, False when the pair already had one (the first stands). NaN and inf are
    stored (JSON reads them back), so a graded pair never reruns for them. A result JSON can't hold raises before anything
    is written: TypeError for a foreign object, ValueError for a circular result, RecursionError for an over-deep one;
    OSError on disk failure or LockTimeout if a damaged record is busy during repair."""
    k = key(setup, scenario)
    text = json.dumps({"key": k, "result": result}, sort_keys=True)
    p = os.path.join(d, k + ".json")
    if _read(p, k) is not _MISSING:
        return False
    os.makedirs(d, exist_ok=True)
    # T-7532: publish a complete, owner-only file with one exclusive link. Another grade or the
    # directory lock cannot delay this pair. The temporary directory shares the cache's filesystem.
    with tempfile.TemporaryDirectory(dir=d, prefix=".grade-") as staging:
        ready = os.path.join(staging, "result")
        c.write_atomic(ready, text + "\n", mode=0o600)
        try:
            os.link(ready, p)
        except FileExistsError:
            with c.open_regular(p) as old:
                if _load(old, k) is not _MISSING:
                    return False  # a racing writer won
                # Only a corrupt existing grade needs repair. Lock that old inode alone and check
                # it is still the damaged one we opened. Never replace a concurrent repair.
                if not c._flock_wait(old, c.LINE_LOCK_S, raise_errors=True):
                    raise c.LockTimeout("damaged grade is busy")
                if not os.path.samestat(os.fstat(old.fileno()), os.lstat(p)):
                    return False
                os.replace(ready, p)
    return True


def _kept(result):
    """T-7535: what this process keeps for a result that could not be stored: its JSON text when it encodes (every later
    call decodes a fresh copy, so no caller's mutation reaches it), else a deep copy of the raw object."""
    try:
        return ("json", json.dumps(result))
    except (TypeError, ValueError, RecursionError):
        return ("raw", copy.deepcopy(result))


def _from_kept(kept):
    tag, v = kept
    return json.loads(v) if tag == "json" else copy.deepcopy(v)


def run(d, setup, scenario, runner, on_error=None):
    """The pair's result: the stored one, else runner() stored and returned in its stored (JSON-decoded) form, so the
    first call and later ones agree (a tuple is a list, an int key a str). A graded pair is never run again; a runner
    that raises leaves nothing stored. If the result can't be stored (TypeError, ValueError for a circular result,
    RecursionError for an over-deep one, OSError, LockTimeout) the result is returned all the same (in its stored form when JSON can hold it) and
    the error goes to on_error(e), or a RuntimeWarning when none is given. The result is then kept in this process, so later calls here do not run
    the pair again, and each of them tries the store again; a new process reruns it only when none of those stored it. (Two callers racing a new pair may both run it; the first result stands and both
    get it, so the spend is bounded by the callers, not by retries.)"""
    k = key(setup, scenario)
    p = os.path.join(d, k + ".json")
    r = _read(p, k)
    if r is not _MISSING:
        return r
    memo = (os.path.abspath(d), k)
    if memo in _UNSTORED:
        held = _from_kept(_UNSTORED[memo])
        try:  # T-7535: the disk may take it now; stored, no later process pays for it again
            put(d, setup, scenario, held)
            _UNSTORED.pop(memo, None)
            r = _read(p, k)  # a racing process's grade may have been stored first: that one stands
        except (TypeError, ValueError, RecursionError, OSError, c.LockTimeout):
            r = _MISSING
        return held if r is _MISSING else r
    result = runner()
    try:
        stored = put(d, setup, scenario, result)
    except (TypeError, ValueError, RecursionError, OSError, c.LockTimeout) as e:
        # the paid result is not lost because it could not be stored: keep it here, return it as it is, and report why
        _UNSTORED[memo] = _kept(result)
        if on_error is None:
            warnings.warn("levelcache: result not cached: %s: %s" % (type(e).__name__, e), RuntimeWarning, stacklevel=2)
        else:
            on_error(e)
        # T-7535: the form every later call gives back, so the first caller sees no tuple where the next one sees a list
        return _from_kept(_UNSTORED[memo]) if _UNSTORED[memo][0] == "json" else result
    if stored:
        return json.loads(json.dumps(result))  # the stored form, as every later call returns it
    r = _read(p, k)
    return result if r is _MISSING else r


def count(d):
    """How many graded pairs the directory holds."""
    try:
        names = os.listdir(d)
    except OSError:
        return 0
    return sum(1 for n in names if len(n) == 69 and n.endswith(".json") and all(ch in "0123456789abcdef" for ch in n[:64]))


def _int(v, name, lo=0, hi=None):
    if isinstance(v, bool) or not isinstance(v, int) or v < lo or (hi is not None and v > hi):
        raise ValueError("%s must be an integer from %d%s, got %r" % (name, lo, "" if hi is None else " to %d" % hi, v))
    return v


def _num(v, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
        raise ValueError("%s must be a finite number >= 0, got %r" % (name, v))
    return float(v)


def _frac(frac):
    if isinstance(frac, bool) or not isinstance(frac, (int, float)) or not 0 < frac <= MAX_FRAC:
        raise ValueError("frac must be above 0 and at most %s, got %r" % (MAX_FRAC, frac))
    return float(frac)


def budget(level, base, frac=FRAC):
    """Level `level`'s budget: base * frac**level, a fixed fraction of the level below it."""
    _int(level, "level", 0, MAX_DEPTH)
    return _num(base, "base") * _frac(frac) ** level


def split(depth, base, frac=FRAC):
    """The budgets of a stack `depth` levels deep, top (level 0) first."""
    _int(depth, "depth", 0, MAX_DEPTH)
    return [budget(k, base, frac) for k in range(depth)]


def total(depth, base, frac=FRAC):
    """What a stack `depth` levels deep spends in all: under base/(1-frac), so under 2 * base for any depth."""
    return sum(split(depth, base, frac))


def ticks(level, rounds, every=EVERY):
    """How often level `level` has ticked after `rounds` rounds of level 0: rounds // every**level (level 0 ticks every
    round; level k once per `every` rounds of level k-1)."""
    _int(level, "level", 0, MAX_DEPTH)
    _int(rounds, "rounds", 0)
    _int(every, "every", 2)
    n = rounds
    for _ in range(level):
        n //= every
        if not n:
            break
    return n


def due(level, rnd, every=EVERY):
    """Whether level `level` ticks on level-0 round `rnd` (1-based): round `rnd` is a multiple of every**level."""
    _int(level, "level", 0, MAX_DEPTH)
    _int(rnd, "rnd", 0)
    _int(every, "every", 2)
    return rnd > 0 and ticks(level, rnd, every) > ticks(level, rnd - 1, every)
