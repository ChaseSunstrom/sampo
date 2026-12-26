"""T-10499 (T-3761 part 1): the one retrieval seam. lookup(corpus, query, docs, k) ranks (id, text) documents by BM25 over
recall's tokens and, when an embedder answers, fuses that ranking with cosine over its vectors by reciprocal rank; a
reranker, when given, reorders the top RERANK_N. A failing embedder or reranker falls back (BM25 alone, the fused order)
and never raises: models advise, they decide nothing here.

Vectors are cached per corpus in the project's state (cache/retrieval-<corpus>.json), keyed by sha256 of the model name and
the text, so an unchanged document is embedded once and an edited one again. The file holds hashes and numbers, never a
text. A sensitive project (or one whose meta can't be read, or a call naming none) goes only to loopback models; a text with a
secret is never sent to a remote one and never cached. Vectors are screened (right count, finite numbers, one width)
before a cache write. Stdlib only; no site calls it yet: replay() and wins() (T-10500) are the eval that gates each site."""
import collections
import hashlib
import json
import math
import os
import re
import time

from sampo import core as c

RRF_K = 60  # reciprocal rank fusion's constant: a rank r adds 1 / (RRF_K + r)
RERANK_N = 20  # the head a reranker reorders
POOL = 50  # candidates each ranker passes to the fusion
EMBED_BATCH, EMBED_TIMEOUT, EMBED_CHARS = 16, 30, 4000  # texts per call, seconds per call, characters of a text embedded
NEW_MAX, EMBED_BUDGET_S = 200, 60  # documents embedded and seconds spent per call: a larger corpus fills over several
CACHE_MAX = 3000 # vectors kept per corpus, the newest
SCREEN_KEEP = 4096  # secret-screen results kept in memory, the newest
K1, B = 1.2, 0.75  # BM25, as louhi's retrieval bench
OFF = "SAMPO_RETRIEVAL"  # =bm25: no embedder is asked, whatever is installed
EMBED_ENV = "SAMPO_RETRIEVAL_EMBED"  # a models profile name for the embedder; empty: none


def _env(name, default=None):
    """A SAMPO_ setting, or its FOREMAN_ twin (core mirrors the old names; the SAMPO_ name may be gone after import)."""
    return os.environ.get(name) or os.environ.get("FOREMAN_" + name[len("SAMPO_"):], default)


class Embedder:
    """`fn(texts)` -> one vector per text, of `model` (the cache key). `loopback`: it runs on this machine, the only kind a
    sensitive project's text may go to; unset it is taken as remote."""

    def __init__(self, model, fn, loopback=False):
        self.model, self.embed, self.loopback = str(model), fn, bool(loopback)


class Reranker:
    """`fn(query, texts)` -> one score per text. `loopback`: it runs on this machine, the only kind a sensitive project's
    text, or a text holding a secret, may go to; unset it is taken as remote. A bare callable is taken as remote."""

    def __init__(self, fn, loopback=False):
        self.rerank, self.loopback = fn, bool(loopback)


class _Bad(Exception):
    """An embedder's answer that fails the screen."""


# ---------------------------------------------------------------- BM25 and fusion

def _bm25(docs, query):
    """[(index, score)] of the documents sharing a word with the query, best first (a tie keeps document order)."""
    from sampo import recall
    toks, q = [recall._tokens(t) for _, t in docs], set(recall._tokens(query))
    if not q or not toks:
        return []
    avg = (sum(map(len, toks)) / len(toks)) or 1
    df = collections.Counter(w for d in toks for w in set(d) if w in q)
    out = []
    for i, d in enumerate(toks):
        tf = collections.Counter(w for w in d if w in q)
        s = sum(math.log(1 + (len(toks) - df[w] + 0.5) / (df[w] + 0.5)) * f * (K1 + 1) / (f + K1 * (1 - B + B * len(d) / avg))
                for w, f in tf.items())
        if s > 0:
            out.append((i, s))
    return sorted(out, key=lambda x: (-x[1], x[0]))


def fuse(rankings):
    """[(id, score)] best first: each id's score is the sum of 1 / (RRF_K + rank) over the rankings (lists of ids, best
    first) it is in; a tie keeps the order of first appearance."""
    score, first = collections.defaultdict(float), {}
    for r in rankings:
        for rank, i in enumerate(r, 1):
            score[i] += 1 / (RRF_K + rank)
            first.setdefault(i, len(first))
    return sorted(score.items(), key=lambda x: (-x[1], first[x[0]]))


def _cosine(q, v):
    nq, nv = math.sqrt(sum(x * x for x in q)), math.sqrt(sum(x * x for x in v))
    return sum(a * b for a, b in zip(q, v)) / (nq * nv) if nq and nv else 0.0


# ---------------------------------------------------------------- vectors

def _number(x):
    try:
        return type(x) in (int, float) and math.isfinite(x)
    except OverflowError:  # a JSON integer may be too large to convert to a float
        return False


def _vector(v, width=None):
    """v as a list of rounded floats when it is a non-empty list of finite numbers (of `width` when given); else None."""
    if not isinstance(v, list) or not v or (width is not None and len(v) != width) or not all(_number(x) for x in v):
        return None
    return [round(float(x), 4) for x in v]


def _sensitive(p):
    """Whether the texts stay on this machine. No project named, or a meta that can't be read: yes (fails closed)."""
    try:
        return p is None or bool(c.read_meta(p).get("sensitive"))
    except Exception:
        return True


_SCREENED = collections.OrderedDict()  # sha256 of a text -> whether the whole text holds a secret; the newest SCREEN_KEEP


def _has_secret(text):
    """Whether the whole text holds a secret. Screened whole: a key across the cut (or one whose end lies past it, a PEM
    block) would be truncated past its pattern and its head would go out unrecognised. Memoized by digest: the PEM pattern
    is quadratic in the BEGIN markers of a text without an END (1.8 s at 112 KB), and a corpus is screened on every call."""
    d = hashlib.sha256(text.encode("utf-8", "surrogatepass")).digest()
    if d not in _SCREENED:
        _SCREENED[d] = bool(c.secret_kinds(text))
        while len(_SCREENED) > SCREEN_KEEP:
            _SCREENED.popitem(last=False)
    return _SCREENED[d]


def _key(model, text):
    return hashlib.sha256(f"{model}\0{text}".encode("utf-8", "surrogatepass")).hexdigest()[:40]


def _cache_path(p, corpus):
    name = str(corpus)
    return os.path.join(p.dir, "cache", "retrieval-" + re.sub(r"[^A-Za-z0-9_.-]", "_", name)[:40]
                        + "-" + hashlib.sha1(name.encode("utf-8", "replace"), usedforsecurity=False).hexdigest()[:8] + ".json")


def _load(path):
    try:
        with c.open_regular(path) as f:
            got = json.load(f)
        e = got["e"]
        return e if got["v"] == 1 and isinstance(e, dict) else {}
    except (OSError, ValueError, LookupError, TypeError, RecursionError):
        return {}


def _save(p, corpus, fresh, used):
    """The kept vectors with `fresh` merged in, the ones `used` this call last so the cap drops the stalest. A failed write
    costs only a later embedding, so it raises nothing. T-12034: the path is built here from p.dir (_cache_path), so the
    private-sink walk places the write."""
    path = _cache_path(p, corpus)
    try:
        with c.lock(os.path.dirname(path), timeout=5):
            kept = _load(path)
            merged = {k: v for k, v in kept.items() if k not in used}
            merged.update({k: v for k, v in kept.items() if k in used})
            merged.update(fresh)
            while len(merged) > CACHE_MAX:
                del merged[next(iter(merged))]
            c.write_atomic(_cache_path(p, corpus), json.dumps({"v": 1, "e": merged}, separators=(",", ":")), durable=False)
    except Exception:
        pass


def _embed_all(emb, texts, deadline, got, width=None):
    """Appends to `got` a screened vector (of `width` when given) for as many of `texts` as the budget allows, in order,
    a batch at a time; a batch whose answer fails the screen raises _Bad and leaves `got` with the batches before it."""
    for i in range(0, len(texts), EMBED_BATCH):
        if got and time.monotonic() > deadline:
            break
        part = texts[i:i + EMBED_BATCH]
        out = emb.embed(part)
        if not isinstance(out, (list, tuple)) or len(out) != len(part):
            raise _Bad("count")
        vs = [_vector(v, width or (len(out[0]) if isinstance(out[0], list) else None)) for v in out]
        if any(v is None for v in vs) or len({len(v) for v in vs}) != 1:
            raise _Bad("vector")
        got += vs


def _doc_vectors(p, corpus, emb, docs, query):
    """(query vector, {index: vector}) for the documents it may embed. Raises _Bad or the embedder's own error."""
    deadline = time.monotonic() + EMBED_BUDGET_S
    qs = []
    _embed_all(emb, [query[:EMBED_CHARS]], deadline, qs)
    q = qs[0]
    path = _cache_path(p, corpus) if p is not None else None
    kept = _load(path) if path else {}
    texts = {i: t[:EMBED_CHARS] for i, (_, t) in enumerate(docs)}
    # a text with a secret (screened whole, before the cut) goes only to a local embedder, and is never kept, even on
    # loopback (the kept text would be the key's head; a clean twin of it is re-embedded per call). Held by its embedded
    # text, not its index: a clean document whose head equals a secret one's head carries the same part of the key
    held = {texts[i] for i, (_, t) in enumerate(docs) if _has_secret(t)}
    allowed = {i for i in texts if emb.loopback or texts[i] not in held}
    keys, vecs, need = {}, {}, collections.OrderedDict()
    for i in sorted(allowed):
        keys[i] = _key(emb.model, texts[i])
        v = _vector(kept.get(keys[i]), len(q))
        if v is not None:
            vecs[i] = v
        else:
            need.setdefault(texts[i], []).append(i)
    todo = list(need)[:NEW_MAX]
    got, failed = [], None
    try:
        _embed_all(emb, todo, deadline, got, len(q))
    except Exception as e:  # what was screened before the bad batch is kept; the lookup itself falls back
        failed = e
    new = dict(zip(todo, got))
    if path and new:
        _save(p, corpus, {_key(emb.model, t): v for t, v in new.items() if t not in held},
              {keys[i] for i in vecs} | {_key(emb.model, t) for t in new})
    if failed is not None:
        raise failed
    for t, v in new.items():
        for i in need[t]:
            vecs[i] = v
    return q, vecs


# ---------------------------------------------------------------- resolving the embedder

_PROFILES = [0.0, []]  # (when, models.embedding_profiles()): the Ollama tag list is asked once a minute


def default_embedder():
    """The embedder this machine has: SAMPO_RETRIEVAL_EMBED's profile when set (empty: none), else the first local
    embedding model. None when there is none or the profile can't be had. A sensitive project's is the caller's to refuse
    (search checks `loopback`)."""
    from sampo import models
    name = _env(EMBED_ENV)
    try:
        if name is not None:
            prof = models.resolve(name.strip()) if name.strip() else None
        else:
            if time.monotonic() - _PROFILES[0] > 60:
                _PROFILES[:] = [time.monotonic(), models.embedding_profiles()]
            prof = next(iter(_PROFILES[1]), None)
        if not prof or prof.get("kind") != "openai":
            return None
        from urllib.parse import urlsplit
        host = urlsplit(prof.get("base_url") or "").hostname or ""
        return Embedder(prof.get("embed_model") or prof.get("model") or "",
                        lambda texts: models.embed(prof, texts, timeout=EMBED_TIMEOUT), models.is_loopback(host))
    except Exception:
        return None


# ---------------------------------------------------------------- the lookup

def _rerank(reranker, query, ranked, docs, by_id):
    """The head of `ranked` ([(id, score)]) reordered by the reranker's scores, else None when it fails or answers wrong."""
    head, rest = ranked[:RERANK_N], ranked[RERANK_N:]
    texts = [docs[by_id[i]][1][:EMBED_CHARS] for i, _ in head]
    held = []  # a text with a secret stays home from a remote reranker: it follows the reranked ones, unscored
    if not reranker.loopback:
        if c.secret_kinds(query):
            return None
        # held by the text sent, over every document: a clean one whose head equals a secret one's head is held too
        held_heads = {t[:EMBED_CHARS] for _, t in docs if _has_secret(t)}
        held = [n for n, t in enumerate(texts) if t in held_heads]
        head, texts = [h for n, h in enumerate(head) if n not in held], [t for n, t in enumerate(texts) if n not in held]
        if not texts:
            return None
    try:
        got = reranker.rerank(query, texts)
    except Exception:
        return None
    if not isinstance(got, (list, tuple)) or len(got) != len(head) or not all(_number(x) for x in got):
        return None
    order = sorted(range(len(head)), key=lambda j: (-got[j], j))
    kept = ranked[:RERANK_N]
    return [(head[j][0], float(got[j])) for j in order] + [kept[n] for n in held] + rest


def _documents(docs):
    seen, rows = set(), []
    for r in docs if isinstance(docs, (list, tuple)) else ():
        if isinstance(r, (list, tuple)) and len(r) == 2 and isinstance(r[0], str) and isinstance(r[1], str) \
                and r[0] not in seen:
            seen.add(r[0])
            rows.append((r[0], r[1]))
    return rows


def _hybrid(p, corpus, query, rows, embedder, lexical):
    """Share one query and one set of vectors between standalone, fused and reranked results."""
    if isinstance(embedder, Embedder) and _env(OFF, "").strip().lower() != "bm25" \
            and (embedder.loopback or not (_sensitive(p) or c.secret_kinds(query))):
        try:
            q, vecs = _doc_vectors(p, corpus, embedder, rows, query)
            cos = ((i, _cosine(q, v)) for i, v in vecs.items())
            near = sorted(((i, s) for i, s in cos if s > 0), key=lambda x: (-x[1], x[0]))
            dense = [rows[i][0] for i, _ in near]
            return dense, fuse([[i for i, _ in lexical[:POOL]], dense[:POOL]]), "hybrid"
        except Exception:  # a down or wrong-answering embedder: BM25 alone
            pass
    return [], lexical, "bm25"


def _reranked(p, query, rows, by_id, reranker, ranked, mode):
    if reranker is not None and not isinstance(reranker, Reranker) and callable(reranker):
        reranker = Reranker(reranker)  # a bare callable is taken as remote
    if isinstance(reranker, Reranker) and ranked and (reranker.loopback or not _sensitive(p)):
        again = _rerank(reranker, query, ranked, rows, by_id)
        if again is not None:
            ranked, mode = again, mode + "+rerank"
    return ranked, mode


def search(corpus, query, docs, k=5, *, p=None, embedder=None, reranker=None):
    """([(id, score)], mode): the best `k` of `docs` ([(id, text)]; a row that isn't a string pair is skipped, a repeated
    id keeps its first) for `query`; mode is "bm25", "hybrid", each with "+rerank" when the reranker answered. `corpus`
    names the document set (the cache is per corpus); `p` is the project whose state holds the cache and whose
    `sensitive` flag limits the models to loopback (no `p`: loopback only). `embedder`: an Embedder, None for the machine's own
    (default_embedder), False for none. `reranker`: a Reranker, or a bare callable (taken as remote); `fn(query, texts)`
    -> one finite score per text, higher is better; the head it reorders carries its scores, the rest the fused ones. A
    remote embedder or reranker gets nothing from a sensitive project, nor a query with a secret; a remote reranker is
    also not shown a text with a secret (it follows the reranked head, unscored). Never raises on a model's account."""
    rows = _documents(docs)
    query = query if isinstance(query, str) else ""
    if k < 1 or not rows or not query.strip():
        return [], "bm25"
    by_id = {i: n for n, (i, _) in enumerate(rows)}
    lexical = _bm25(rows, query)
    ranked = [(rows[n][0], s) for n, s in lexical]
    if embedder is None and _env(OFF, "").strip().lower() != "bm25":
        embedder = default_embedder()
    _, ranked, mode = _hybrid(p, corpus, query, rows, embedder, ranked)
    ranked, mode = _reranked(p, query, rows, by_id, reranker, ranked, mode)
    return [(i, float(s)) for i, s in ranked[:k]], mode


def lookup(corpus, query, docs, k=5, **kw):
    """search()'s hits alone: [(id, score)], best first, at most k."""
    return search(corpus, query, docs, k, **kw)[0]


# ---------------------------------------------------------------- the replay eval and the site gate (T-10500)

MARGIN = 0.05  # an arm must beat BM25 by this much on both hit@k and MRR (absolute) for a site to switch
MIN_CASES = 3  # and over at least this many replayed lookups of the site
SWITCHED = ()  # the sites that look documents up by more than BM25 today: none, until wins() says so for one


def _score(ids, used, k):
    """(hit@k, reciprocal rank) of the first of `used` in the ranked ids (0, 0 when none is ranked)."""
    for rank, i in enumerate(ids, 1):
        if i in used:
            return (1.0 if rank <= k else 0.0), 1.0 / rank
    return 0.0, 0.0


def replay(history, *, embedders=(), reranker=None, k=5, p=None):
    """T-10500: score each retrieval arm on a history of lookups and the documents later used. `history`: [{"site", "query",
    "docs": [(id, text)], "used": [id, ...]}] (a case with no query, docs or used id is skipped). Arms: "bm25"; for each
    embedder (Embedder) "embed:<model>" (its cosine alone), "hybrid:<model>" (fused with BM25), and with a `reranker`
    "hybrid+rerank:<model>". The report: {"k", "cases", "arms": {arm: {"hit", "mrr", "cases"}}, "sites": {site: the same},
    "winner"}: hit is hit@k (a used document in the first k), mrr the mean reciprocal rank of the first used one over the
    whole ranking; the winner is the arm with the best MRR (then hit@k; a tie keeps the earlier arm, BM25 first), None for no
    case. A failing model scores as its fallback (embed: nothing, hybrid: BM25); never raises."""
    k = max(1, int(k))
    unique = {}
    for e in embedders:
        if isinstance(e, Embedder):
            unique.setdefault(e.model, e)
    embedders = list(unique.values())
    arms = ["bm25"]
    for e in embedders:
        arms += [f"embed:{e.model}", f"hybrid:{e.model}"] + ([f"hybrid+rerank:{e.model}"] if reranker is not None else [])
    tally = {}  # (site, arm) -> [hit sum, rr sum, cases]; site None: all
    n = 0
    for case in history if isinstance(history, (list, tuple)) else ():
        if not isinstance(case, dict) or not isinstance(case.get("query"), str) or not case["query"].strip() \
                or not isinstance(case.get("docs"), (list, tuple)) or not case["docs"]:
            continue
        used = {u for u in (case.get("used") if isinstance(case.get("used"), (list, tuple)) else [case.get("used")])
                if isinstance(u, str) and u.strip()}
        if not used:
            continue
        site, q, docs = str(case.get("site") or ""), case["query"], case["docs"]
        rows = _documents(docs)
        if not rows:
            continue
        n += 1
        by_id = {i: j for j, (i, _) in enumerate(rows)}
        lexical = [(rows[j][0], score) for j, score in _bm25(rows, q)]
        ranked = {"bm25": [i for i, _ in lexical]}
        for e in embedders:
            dense, fused, mode = _hybrid(p, "replay", q, rows, e, lexical)
            ranked[f"embed:{e.model}"] = dense
            ranked[f"hybrid:{e.model}"] = [i for i, _ in fused]
            if reranker is not None:
                again, _ = _reranked(p, q, rows, by_id, reranker, fused, mode)
                ranked[f"hybrid+rerank:{e.model}"] = [i for i, _ in again]
        for arm in arms:
            hit, rr = _score(ranked[arm], used, k)
            for key in ((None, arm), (site, arm)):
                t = tally.setdefault(key, [0.0, 0.0, 0])
                t[0] += hit
                t[1] += rr
                t[2] += 1

    def row(t):
        return {"hit": t[0] / t[2] if t[2] else 0.0, "mrr": t[1] / t[2] if t[2] else 0.0, "cases": t[2]}
    out = {"k": k, "cases": n, "arms": {a: row(tally.get((None, a), [0.0, 0.0, 0])) for a in arms},
           "sites": {s: {a: row(tally[(s, a)]) for a in arms} for s in sorted({s for s, _ in tally if s is not None})},
           "winner": None}
    if n:
        out["winner"] = max(arms, key=lambda a: (out["arms"][a]["mrr"], out["arms"][a]["hit"]))
    return out


def winning_arm(report, site):
    """The arm that beats BM25 on `site` by MARGIN on both hit@k and MRR, over at least MIN_CASES lookups of both (the best
    MRR of those), else None."""
    def valid(row):
        return (isinstance(row, dict) and type(row.get("cases")) is int and row["cases"] >= MIN_CASES
                and all(type(row.get(k)) in (float, int) and 0 <= row[k] <= 1 for k in ("hit", "mrr")))

    if not isinstance(report, dict) or not isinstance(report.get("sites"), dict) or not isinstance(site, str) or not site.strip():
        return None
    arms = report["sites"].get(site)
    if not isinstance(arms, dict) or not valid(base := arms.get("bm25")):
        return None
    choices = [name for name, a in arms.items() if isinstance(name, str) and name != "bm25" and valid(a)
               and a["cases"] == base["cases"] and all(a[k] - base[k] + 1e-12 >= MARGIN for k in ("hit", "mrr"))]
    return max(choices, key=lambda name: (arms[name]["mrr"], arms[name]["hit"]), default=None)


def wins(report, site):
    """T-10500: whether `site` may look documents up by more than BM25: true only when an arm of the replay `report` beats BM25
    on that site's lookups by MARGIN on both hit@k and MRR. No measured win, no switch (recall, which and callcards stay
    lexical until one is measured)."""
    return winning_arm(report, site) is not None
