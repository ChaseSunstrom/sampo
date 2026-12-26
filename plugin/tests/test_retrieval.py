"""T-10499 (T-3761 part 1): the retrieval layer, sampo.retrieval.lookup: BM25 alone, BM25 and an embedder fused by reciprocal
rank, a rerank of the top 20, and a vector cache keyed by content hash and model name. A fake embedder and a fake reranker
stand in for the models: no model, no network."""
import json
import math
import os
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import models, retrieval

# one dimension per idea: a doc and a query that share an idea share a dimension, with no word in common
IDEAS = [("car", "auto", "vehicle", "sedan"), ("fruit", "apple", "pear", "orange"), ("login", "signin", "password")]
SECRET = "token ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"

DOCS = [("d1", "the sedan needs new brakes"), ("d2", "apple and pear harvest report"),
        ("d3", "password reset on signin fails"), ("d4", "quarterly budget spreadsheet totals"),
        ("d5", "car wash opening hours")]


def vec(text):
    words = set(text.lower().split())
    v = [float(sum(w in words for w in idea)) for idea in IDEAS]
    return v if any(v) else [0.0, 0.0, 0.0]


class Fake:
    """An embedder that counts what it was asked to embed."""

    def __init__(self, model="fake-1", loopback=True, fn=None):
        self.asked, self.fn = [], fn
        self.embedder = retrieval.Embedder(model, self.run, loopback=loopback)

    def run(self, texts):
        self.asked.append(list(texts))
        return self.fn(texts) if self.fn else [vec(t) for t in texts]

    def texts(self):
        return [t for batch in self.asked for t in batch]


def straddling(lead):
    """`lead`, filler, then SECRET cut by the EMBED_CHARS boundary: the head that gets embedded holds only part of the key."""
    pad = retrieval.EMBED_CHARS - len(lead) - len("token ghp_a1B2c3")
    return lead + "x" * pad + " " + SECRET + " tail"


def open_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def ids(hits):
    return [i for i, _ in hits]


class Layer(ForemanTestCase):
    def test_bm25_alone_when_no_embedder_answers(self):
        hits, mode = retrieval.search("t", "brakes for the sedan", DOCS, 3, embedder=False)
        self.assertEqual(mode, "bm25")
        self.assertEqual(ids(hits), ["d1"], "only a document that shares a word ranks")
        self.assertTrue(all(isinstance(s, float) and s > 0 for _, s in hits))
        self.assertEqual(retrieval.lookup("t", "brakes for the sedan", DOCS, 3, embedder=False), hits)

    def test_bm25_ranks_the_better_match_first(self):
        docs = [("a", "login timeout"), ("b", "login timeout on slow wifi retry login backoff"), ("c", "csv export")]
        self.assertEqual(ids(retrieval.lookup("t", "login timeout retry", docs, 5, embedder=False)), ["b", "a"])

    def test_no_default_embedder_is_bm25(self):
        with mock.patch.object(retrieval, "default_embedder", return_value=None):
            hits, mode = retrieval.search("t", "sedan", DOCS, 3)
        self.assertEqual((mode, ids(hits)), ("bm25", ["d1"]))

    def test_the_off_switch_keeps_to_bm25(self):
        fake = Fake()
        with mock.patch.dict(os.environ, {"SAMPO_RETRIEVAL": "bm25"}):
            hits, mode = retrieval.search("t", "vehicle", DOCS, 3, embedder=fake.embedder)
        self.assertEqual((mode, hits, fake.asked), ("bm25", [], []))

    def test_an_embedder_finds_what_the_words_miss(self):
        fake = Fake()
        hits, mode = retrieval.search("t", "vehicle", DOCS, 3, embedder=fake.embedder)
        self.assertEqual(mode, "hybrid")
        self.assertEqual(set(ids(hits)[:2]), {"d1", "d5"}, "car and sedan share an idea with vehicle, no word")
        self.assertEqual(ids(retrieval.lookup("t", "vehicle", DOCS, 3, embedder=False)), [])

    def test_reciprocal_rank_fusion_puts_the_doc_both_rankers_like_first(self):
        docs = [("both", "sedan brakes"), ("words", "brakes brakes brakes"), ("idea", "vehicle auto")]
        hits, _ = retrieval.search("t", "sedan brakes", docs, 3, embedder=Fake().embedder)
        self.assertEqual(ids(hits)[0], "both")
        self.assertEqual(set(ids(hits)), {"both", "words", "idea"}, "a word-only and an idea-only doc both join")
        self.assertAlmostEqual(dict(hits)["both"], 2 / (retrieval.RRF_K + 1), places=9, msg="first in both rankings")

    def test_fuse_sums_one_over_k_plus_rank(self):
        k = retrieval.RRF_K
        got = retrieval.fuse([["a", "b", "c"], ["b", "c", "d"]])
        self.assertEqual([i for i, _ in got], ["b", "c", "a", "d"])
        self.assertAlmostEqual(dict(got)["b"], 1 / (k + 2) + 1 / (k + 1), places=12)
        self.assertAlmostEqual(dict(got)["c"], 1 / (k + 3) + 1 / (k + 2), places=12)
        self.assertEqual(retrieval.fuse([]), [])

    def test_k_caps_the_hits_and_an_empty_corpus_or_query_is_empty(self):
        fake = Fake()
        self.assertEqual(len(retrieval.lookup("t", "vehicle login", DOCS, 2, embedder=fake.embedder)), 2)
        self.assertEqual(retrieval.lookup("t", "vehicle", [], 3, embedder=fake.embedder), [])
        self.assertEqual(retrieval.lookup("t", "   ", DOCS, 3, embedder=fake.embedder), [])
        self.assertEqual(retrieval.lookup("t", "vehicle", DOCS, 0, embedder=fake.embedder), [])

    def test_a_failing_embedder_falls_back_to_bm25_without_raising(self):
        want = retrieval.lookup("t", "brakes sedan", DOCS, 3, embedder=False)
        for exc in (models.ModelError("down"), OSError("refused"), ValueError("bad"), RuntimeError("boom")):
            def boom(texts, exc=exc):
                raise exc
            hits, mode = retrieval.search("t", "brakes sedan", DOCS, 3, embedder=retrieval.Embedder("m", boom, True))
            self.assertEqual((mode, hits), ("bm25", want), repr(exc))

    def test_an_embedder_that_answers_the_wrong_shape_falls_back(self):
        want = retrieval.lookup("t", "brakes sedan", DOCS, 3, embedder=False)
        bad = {"too few": lambda ts: [[1.0, 0.0]] * (len(ts) - 1), "not numbers": lambda ts: [["x", "y"]] * len(ts),
               "nan": lambda ts: [[math.nan, 1.0]] * len(ts), "empty": lambda ts: [[] for _ in ts],
               "ragged": lambda ts: [[1.0] * (1 + i % 2) for i, _ in enumerate(ts)], "none": lambda ts: None,
               "bool": lambda ts: [[True, False] for _ in ts]}
        for why, fn in bad.items():
            hits, mode = retrieval.search("t", "brakes sedan", DOCS, 3, embedder=Fake(fn=fn).embedder)
            self.assertEqual((mode, hits), ("bm25", want), why)

    def test_a_reranker_reorders_the_top_twenty(self):
        docs = [(f"d{i}", f"login note {i}") for i in range(30)]
        seen = []

        def rerank(query, texts):
            seen.append(list(texts))
            return [float(i) for i in range(len(texts))]  # the last of the twenty comes first
        base, _ = retrieval.search("t", "login", docs, 25, embedder=False)
        hits, mode = retrieval.search("t", "login", docs, 25, p=self.project(False), embedder=False, reranker=rerank)
        self.assertEqual(mode, "bm25+rerank")
        self.assertEqual(len(seen), 1)
        self.assertEqual(len(seen[0]), retrieval.RERANK_N)
        self.assertEqual(ids(hits)[:20], list(reversed(ids(base)[:20])))
        self.assertEqual(ids(hits)[20:], ids(base)[20:], "below the twenty the fused order stands")
        self.assertEqual(len(hits), 25)

    def test_a_reranker_after_the_fusion(self):
        fake = Fake()
        hits, mode = retrieval.search("t", "vehicle", DOCS, 2, p=self.project(False), embedder=fake.embedder,
                                      reranker=lambda q, texts: [1.0 if "wash" in t else 0.0 for t in texts])
        self.assertEqual((mode, ids(hits)[0]), ("hybrid+rerank", "d5"))

    def test_a_failing_reranker_keeps_the_fused_order_without_raising(self):
        fake = Fake()
        base, _ = retrieval.search("t", "vehicle", DOCS, 3, embedder=fake.embedder)
        cases = {"raises": mock.Mock(side_effect=models.ModelError("down")), "short": lambda q, t: [1.0],
                 "overflow": lambda q, t: [10 ** 500] * len(t),
                 "nan": lambda q, t: [math.nan] * len(t), "text": lambda q, t: ["a"] * len(t), "none": lambda q, t: None}
        for why, fn in cases.items():
            hits, mode = retrieval.search("t", "vehicle", DOCS, 3, p=self.project(False), embedder=fake.embedder, reranker=fn)
            self.assertEqual((mode, hits), ("hybrid", base), why)

    def project(self, sensitive):
        p = c.Project("rr", self.tmp, os.path.join(self.tmp, "projr"))
        os.makedirs(p.dir, exist_ok=True)
        with open(os.path.join(p.dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump({"sensitive": sensitive}, f)
        return p

    def test_a_call_that_names_no_project_sends_nothing_to_a_remote_model(self):
        fake, rr = Fake(loopback=False), mock.Mock(return_value=[1.0])
        hits, mode = retrieval.search("t", "sedan", DOCS, 3, embedder=fake.embedder, reranker=rr)
        self.assertEqual((mode, fake.asked, rr.call_count), ("bm25", [], 0))

    def test_a_sensitive_project_never_sends_text_to_a_reranker_that_is_not_loopback(self):
        p = self.project(True)
        for why, wrap in {"bare callable": lambda fn: fn,
                          "remote": lambda fn: retrieval.Reranker(fn, loopback=False)}.items():
            fn = mock.Mock(return_value=[1.0])
            hits, mode = retrieval.search("t", "sedan", DOCS, 3, p=p, embedder=False, reranker=wrap(fn))
            self.assertEqual((mode, ids(hits)), ("bm25", ["d1"]), why)
            fn.assert_not_called()

    def test_a_sensitive_project_reranks_on_loopback(self):
        p = self.project(True)
        seen = []
        rr = retrieval.Reranker(lambda q, ts: seen.append(list(ts)) or [1.0] * len(ts), loopback=True)
        hits, mode = retrieval.search("t", "sedan", DOCS, 3, p=p, embedder=False, reranker=rr)
        self.assertEqual((mode, len(seen)), ("bm25+rerank", 1))

    def test_a_project_whose_meta_cannot_be_read_never_reaches_a_remote_reranker(self):
        p = self.project(False)
        with open(os.path.join(p.dir, "meta.json"), "w", encoding="utf-8") as f:
            f.write("{broken")
        rr = mock.Mock(return_value=[1.0])
        retrieval.search("t", "sedan", DOCS, 3, p=p, embedder=False, reranker=rr)
        rr.assert_not_called()

    def test_a_secret_is_not_sent_to_a_remote_reranker(self):
        self.assertTrue(c.secret_kinds(SECRET))
        docs = DOCS + [("s", f"sedan key {SECRET}")]
        seen = []

        def rr(query, texts):
            seen.append((query, list(texts)))
            return [float(i) for i in range(len(texts))]
        hits, mode = retrieval.search("t", "sedan brakes", docs, 5, p=self.project(False), embedder=False, reranker=rr)
        self.assertEqual(mode, "bm25+rerank")
        self.assertFalse(any(SECRET in t for _, ts in seen for t in ts), "the text with a secret stayed home")
        self.assertIn("s", ids(hits), "and it is still a hit, unreranked, after the reranked ones")
        self.assertEqual(ids(hits)[-1], "s")
        seen.clear()
        hits, mode = retrieval.search("t", f"sedan {SECRET}", docs, 5, p=self.project(False), embedder=False, reranker=rr)
        self.assertEqual((seen, mode), ([], "bm25"), "a query with a secret is not sent either")

    def test_a_reranker_is_sent_no_more_than_the_embedded_length_of_a_text(self):
        seen = []
        docs = [("a", "sedan " + "x" * (retrieval.EMBED_CHARS * 2))]
        retrieval.search("t", "sedan", docs, 1, p=self.project(False), embedder=False,
                         reranker=lambda q, ts: seen.append([len(t) for t in ts]) or [1.0])
        self.assertEqual(seen, [[retrieval.EMBED_CHARS]])

    def test_a_key_across_the_cut_is_held_from_a_remote_reranker(self):
        docs = DOCS + [("s", straddling("sedan "))]
        self.assertFalse(c.secret_kinds(docs[-1][1][:retrieval.EMBED_CHARS]), "the cut head alone no longer matches")
        self.assertTrue(c.secret_kinds(docs[-1][1]))
        seen = []

        def rr(query, texts):
            seen.append(list(texts))
            return [float(i) for i in range(len(texts))]
        hits, mode = retrieval.search("t", "sedan brakes", docs, 6, p=self.project(False), embedder=False, reranker=rr)
        self.assertEqual(mode, "bm25+rerank")
        self.assertFalse(any("ghp_" in t for ts in seen for t in ts), "not even the head of the key was sent")
        self.assertEqual(ids(hits)[-1], "s", "still a hit, unreranked")

    def test_a_long_key_whose_end_is_past_the_window_is_held_from_a_remote_reranker(self):
        pem = "-----BEGIN PRIVATE KEY-----\n" + "A" * 6000 + "\n-----END PRIVATE KEY-----"
        text = "sedan " + "x" * (retrieval.EMBED_CHARS - 40 - len("sedan ")) + " " + pem
        seen = []

        def rr(query, texts):
            seen.append(list(texts))
            return [float(i) for i in range(len(texts))]
        hits, mode = retrieval.search("t", "sedan", DOCS + [("s", text)], 6, p=self.project(False), embedder=False, reranker=rr)
        self.assertFalse(any("PRIVATE KEY" in t for ts in seen for t in ts), "not even the head of the key was sent")
        self.assertIn("s", ids(hits), "still a hit, unreranked")

    def test_a_clean_twin_of_a_secret_head_is_held_from_a_remote_reranker(self):
        # the twin is clean as a whole and shares the secret's head (which holds the key's start); the secret ranks beyond
        # the reranked head, so only a screen over every document holds the twin
        secret = "sedan " + "x" * 3980 + " " + SECRET + " tail"
        twin = secret[:retrieval.EMBED_CHARS] + " clean words"
        self.assertFalse(c.secret_kinds(twin), "the twin is clean whole")
        self.assertTrue(c.secret_kinds(secret))
        seen = []

        def rr(query, texts):
            seen.append(list(texts))
            return [float(i) for i in range(len(texts))]
        with mock.patch.object(retrieval, "RERANK_N", 1):
            hits, mode = retrieval.search("t", "sedan clean words", [("s", secret), ("c", twin)], 2, p=self.project(False), embedder=False,
                                          reranker=rr)
        self.assertEqual(ids(hits)[0], "c", "the twin ranks first, so it is the reranked head")
        self.assertFalse(any("ghp_" in t for ts in seen for t in ts), "not even the twin's head, the key's start, was sent")
        self.assertEqual(sorted(ids(hits)), ["c", "s"], "both still hits")

    def test_a_secret_may_go_to_a_loopback_reranker(self):
        docs = DOCS + [("s", f"sedan key {SECRET}")]
        seen = []
        rr = retrieval.Reranker(lambda q, ts: seen.append(list(ts)) or [0.0] * len(ts), loopback=True)
        retrieval.search("t", "sedan", docs, 5, p=self.project(False), embedder=False, reranker=rr)
        self.assertTrue(any(SECRET in t for ts in seen for t in ts))

    def test_a_query_with_a_secret_is_not_sent_to_a_remote_embedder(self):
        fake = Fake(loopback=False)
        hits, mode = retrieval.search("t", f"sedan {SECRET}", DOCS, 3, embedder=fake.embedder)
        self.assertEqual((fake.asked, mode), ([], "bm25"))

    def test_a_malformed_doc_row_is_skipped(self):
        docs = [("d1", "sedan brakes"), ("d2", None), (3, "sedan"), ("d4",), "x", ("d5", "sedan tires")]
        got = ids(retrieval.lookup("t", "sedan", docs, 5, embedder=False))
        self.assertIn("d1", got)
        self.assertNotIn("d2", got)


class Cache(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.p = c.Project("rt", self.tmp, os.path.join(self.tmp, "proj"))
        os.makedirs(self.p.dir)
        self.sensitive(False)

    def sensitive(self, on=True):
        with open(os.path.join(self.p.dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump({"sensitive": on}, f)

    def cache_files(self):
        return [os.path.join(r, f) for r, _, fs in os.walk(self.p.dir) for f in fs if "retrieval" in os.path.join(r, f)]

    def raw(self):
        out = []
        for f in self.cache_files():
            with open(f, encoding="utf-8") as fh:
                out.append(fh.read())
        return "".join(out)

    def entries(self):
        return sum(len(json.loads(open_text(f))["e"]) for f in self.cache_files())

    def docs_embedded(self, fake, docs=DOCS):
        want = {t for _, t in docs}
        return [t for t in fake.texts() if t in want]

    def test_an_unchanged_document_is_embedded_once(self):
        fake = Fake()
        first = retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        again = retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(first, again)
        self.assertEqual(sorted(self.docs_embedded(fake)), sorted(t for _, t in DOCS), "each document, one time")
        self.assertEqual(sum(b == ["vehicle"] for b in fake.asked), 2, "the query is embedded at each call")

    def test_an_edited_document_is_embedded_again_and_only_it(self):
        fake = Fake()
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        edited = [(i, t + " plus a sedan recall") if i == "d4" else (i, t) for i, t in DOCS]
        fake.asked.clear()
        retrieval.lookup("t", "vehicle", edited, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(self.docs_embedded(fake, edited), ["quarterly budget spreadsheet totals plus a sedan recall"])

    def test_another_model_is_embedded_afresh(self):
        one, two = Fake("model-a"), Fake("model-b")
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=one.embedder)
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=two.embedder)
        self.assertEqual(len(self.docs_embedded(two)), len(DOCS))
        one.asked.clear()
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=one.embedder)
        self.assertEqual(self.docs_embedded(one), [], "model-a's vectors are still kept beside model-b's")

    def test_a_same_text_under_two_ids_shares_one_vector(self):
        fake = Fake()
        docs = [("a", "sedan brakes"), ("b", "sedan brakes"), ("c", "apple pie")]
        retrieval.lookup("t", "auto", docs, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(sorted(self.docs_embedded(fake, docs)), ["apple pie", "sedan brakes"])

    def test_the_cache_is_in_the_project_dir_and_holds_no_text(self):
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=Fake().embedder)
        files = self.cache_files()
        self.assertTrue(files and all(f.startswith(self.p.dir) for f in files), files)
        body = self.raw()
        for _, text in DOCS:
            self.assertNotIn(text, body)

    def test_no_project_means_no_cache_file_and_still_works(self):
        fake = Fake()
        hits, mode = retrieval.search("t", "vehicle", DOCS, 3, embedder=fake.embedder)
        self.assertEqual(mode, "hybrid")
        self.assertEqual(self.cache_files(), [])

    def test_a_cache_link_never_imports_vectors_from_another_file(self):
        real = os.path.join(self.p.dir, "vectors.json")
        link = os.path.join(self.p.dir, "alias.json")
        vectors = {"doc": [1.0, 0.0]}
        with open(real, "w", encoding="utf-8") as f:
            json.dump({"v": 1, "e": vectors}, f)
        os.symlink(real, link)
        self.assertEqual(retrieval._load(real), vectors)
        self.assertEqual(retrieval._load(link), {})

    def test_a_corrupt_cache_is_rebuilt(self):
        fake = Fake()
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        for f in self.cache_files():
            with open(f, "w", encoding="utf-8") as fh:
                fh.write("{not json")
        fake.asked.clear()
        hits, mode = retrieval.search("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(mode, "hybrid")
        self.assertEqual(len(self.docs_embedded(fake)), len(DOCS))

    def test_an_oversized_cached_number_refreshes_only_the_invalid_vector(self):
        fake = Fake()
        hits, mode = retrieval.search("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(mode, "hybrid")
        path, = self.cache_files()
        data = json.loads(open_text(path))
        key = retrieval._key(fake.embedder.model, DOCS[0][1])
        data["e"][key][0] = 10 ** 500
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        fake.asked.clear()
        again = retrieval.search("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(again, (hits, mode))
        self.assertEqual(self.docs_embedded(fake), [DOCS[0][1]])

    def test_a_cached_vector_of_the_wrong_shape_is_not_used(self):
        fake = Fake()
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        for f in self.cache_files():
            data = json.loads(open_text(f))
            data["e"] = {k: ["x"] for k in data["e"]}
            with open(f, "w", encoding="utf-8") as fh:
                json.dump(data, fh)
        fake.asked.clear()
        retrieval.lookup("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(len(self.docs_embedded(fake)), len(DOCS))

    def test_a_sensitive_project_never_sends_text_to_a_server_that_is_not_loopback(self):
        self.sensitive()
        fake = Fake(loopback=False)
        hits, mode = retrieval.search("t", "sedan", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(fake.asked, [], "neither a document nor the query left the machine")
        self.assertEqual((mode, ids(hits)), ("bm25", ["d1"]))
        self.assertEqual(self.cache_files(), [])

    def test_a_sensitive_project_embeds_on_loopback_and_caches(self):
        self.sensitive()
        fake = Fake(loopback=True)
        hits, mode = retrieval.search("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(mode, "hybrid")
        self.assertTrue(self.cache_files())

    def test_a_project_whose_meta_cannot_be_read_counts_as_sensitive(self):
        with open(os.path.join(self.p.dir, "meta.json"), "w", encoding="utf-8") as f:
            f.write("{broken")
        fake = Fake(loopback=False)
        retrieval.lookup("t", "sedan", DOCS, 3, p=self.p, embedder=fake.embedder)
        self.assertEqual(fake.asked, [])

    def test_a_loose_project_may_use_a_remote_embedder(self):
        self.sensitive(False)
        fake = Fake(loopback=False)
        self.assertEqual(retrieval.search("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)[1], "hybrid")

    def test_a_text_that_holds_a_secret_is_not_sent_to_a_remote_embedder_nor_cached(self):
        self.assertTrue(c.secret_kinds(SECRET), "the sample is one the screen knows")
        docs = DOCS + [("s", f"sedan key {SECRET}")]
        remote = Fake(loopback=False)
        hits, mode = retrieval.search("t", "vehicle", docs, 3, p=self.p, embedder=remote.embedder)
        self.assertEqual(mode, "hybrid")
        self.assertFalse(any(SECRET in t for t in remote.texts()))
        local = Fake(loopback=True)
        retrieval.lookup("t", "vehicle", docs, 3, p=self.p, embedder=local.embedder)
        self.assertTrue(any(SECRET in t for t in local.texts()), "on this machine it may be embedded, for the call")
        self.assertNotIn("ghp_", self.raw())
        local.asked.clear()
        retrieval.lookup("t", "vehicle", docs, 3, p=self.p, embedder=local.embedder)
        self.assertEqual(len([t for t in local.texts() if SECRET in t]), 1, "never kept, so embedded at each call")

    def test_a_key_across_the_cut_is_not_sent_to_a_remote_embedder_nor_cached(self):
        text = straddling("sedan ")
        self.assertFalse(c.secret_kinds(text[:retrieval.EMBED_CHARS]), "the cut head alone no longer matches")
        docs = DOCS + [("s", text)]
        remote = Fake(loopback=False)
        hits, mode = retrieval.search("t", "vehicle", docs, 3, p=self.p, embedder=remote.embedder)
        self.assertEqual(mode, "hybrid")
        self.assertFalse(any("ghp_" in t for t in remote.texts()), "not even the head of the key was sent")
        local = Fake(loopback=True)
        retrieval.lookup("t", "vehicle", docs, 3, p=self.p, embedder=local.embedder)
        self.assertEqual(self.entries(), len(DOCS), "the held text was not cached")
        self.assertNotIn("ghp_", self.raw())

    def test_a_long_key_whose_end_is_past_the_window_is_held_too(self):
        # BEGIN sits inside the embedded head, END far past the cut: only a screen of the whole text sees the key
        pem = "-----BEGIN PRIVATE KEY-----\n" + "A" * 6000 + "\n-----END PRIVATE KEY-----"
        text = "sedan " + "x" * (retrieval.EMBED_CHARS - 40 - len("sedan ")) + " " + pem
        self.assertIn("BEGIN PRIVATE KEY", text[:retrieval.EMBED_CHARS], "the head holds the start of the key")
        self.assertTrue(c.secret_kinds(text), "the whole text holds a key")
        remote = Fake(loopback=False)
        retrieval.search("t", "vehicle", DOCS + [("s", text)], 3, p=self.p, embedder=remote.embedder)
        self.assertFalse(any("PRIVATE KEY" in t for t in remote.texts()), "not even the head of the key was sent")
        self.assertEqual(self.entries(), len(DOCS), "the held text was not cached")

    def test_a_clean_twin_of_a_secret_head_is_not_sent_to_a_remote_embedder(self):
        secret = "sedan " + "x" * 3980 + " " + SECRET + " tail"
        twin = secret[:retrieval.EMBED_CHARS] + " clean words"
        self.assertFalse(c.secret_kinds(twin), "the twin is clean whole")
        remote = Fake(loopback=False)
        retrieval.search("t", "vehicle", DOCS + [("s", secret), ("c", twin)], 3, p=self.p, embedder=remote.embedder)
        self.assertFalse(any("ghp_" in t for t in remote.texts()), "not even the twin's head, the key's start, was sent")
        self.assertEqual(self.entries(), len(DOCS), "neither held text was cached")

    def test_bad_vectors_are_screened_before_the_cache_is_written(self):
        for fn in (lambda ts: [[math.nan, 1.0, 0.0]] * len(ts), lambda ts: [[1.0, 0.0, 0.0], [1.0]] * len(ts)):
            fake = Fake(fn=fn)
            hits, mode = retrieval.search("t", "vehicle", DOCS, 3, p=self.p, embedder=fake.embedder)
            self.assertEqual(mode, "bm25")
            self.assertEqual(self.cache_files(), [])

    def test_a_query_vector_of_another_size_than_the_cache_falls_back(self):
        calls = []

        def fn(texts):
            calls.append(1)
            return [vec(t) if len(calls) < 2 else [1.0] for t in texts]  # the query comes back one number wide
        hits, mode = retrieval.search("t", "vehicle", DOCS, 3, p=self.p, embedder=Fake(fn=fn).embedder)
        self.assertEqual(mode, "bm25")

    def test_the_cache_is_capped(self):
        with mock.patch.object(retrieval, "CACHE_MAX", 4):
            docs = [(f"d{i}", f"sedan number{i}") for i in range(10)]
            retrieval.lookup("t", "vehicle", docs, 3, p=self.p, embedder=Fake().embedder)
            retrieval.lookup("t", "vehicle", docs[:2], 3, p=self.p, embedder=Fake().embedder)
        self.assertLessEqual(self.entries(), 4)

    def test_a_large_corpus_fills_over_several_calls(self):
        docs = [(f"d{i}", f"sedan number{i}") for i in range(6)]
        with mock.patch.object(retrieval, "NEW_MAX", 2):
            fakes = [Fake() for _ in range(4)]
            hits = [retrieval.lookup("t", "vehicle", docs, 6, p=self.p, embedder=f.embedder) for f in fakes]
        self.assertEqual([len(self.docs_embedded(f, docs)) for f in fakes], [2, 2, 2, 0])
        self.assertEqual([len(h) for h in hits], [2, 4, 6, 6], "each call ranks the documents it has vectors for")

    def test_what_was_screened_before_a_bad_batch_is_kept(self):
        docs = [(f"d{i}", f"sedan number{i}") for i in range(20)]
        calls = []

        def fn(texts):
            calls.append(1)
            return [vec(t) for t in texts] if len(calls) < 3 else [[math.nan] * 3 for _ in texts]
        hits, mode = retrieval.search("t", "vehicle", docs, 3, p=self.p, embedder=Fake(fn=fn).embedder)
        self.assertEqual((mode, self.entries()), ("bm25", retrieval.EMBED_BATCH))


class InboxDedupe(ForemanTestCase):
    """T-10503 (T-3761 part 3): the inbox near-duplicate check (cli._near) runs the hybrid retrieval arm in shadow beside the
    lexical one: both answers go to one shadow row, and the decision stays the lexical test's."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.fm("capture", "FIX: Signin broken for some users")
        self.old = next(b.id for b in c.load_briefs(self.p) if b.title.startswith("Signin"))

    def near(self, text, embedder="fake", type_="FIX", **kw):
        import argparse
        from sampo import cli
        args = argparse.Namespace(scope=[], anyway=False, new=False, json=False)
        for k, v in kw.items():
            setattr(args, k, v)
        fake = Fake() if embedder == "fake" else None
        emb = fake.embedder if fake else embedder
        with mock.patch.object(retrieval, "default_embedder", return_value=emb):
            got = cli._near(self.p, args, text, type_)
        return got, fake

    def rows(self, use="dedupe-hybrid"):
        with open(os.path.join(self.p.dir, "shadow.jsonl"), encoding="utf-8") as f:
            return [r for r in (json.loads(x) for x in f if x.strip()) if r["use"] == use]

    def test_a_request_the_words_miss_is_shadowed_and_the_decision_stays_lexical(self):
        (code, note), fake = self.near("FIX: Password reset on login fails badly")
        self.assertIsNone(code, "the lexical test found no near-duplicate, so the capture goes on")
        (row,) = self.rows()
        arm = json.loads(row["path"])
        self.assertEqual((arm["lexical"], arm["hybrid"][0], arm["mode"]), (None, self.old, "hybrid"))
        self.assertTrue(fake.asked, "the arm asked the embedder")

    def test_a_lexical_refusal_is_recorded_beside_the_hybrid_hit_and_still_refused(self):
        (code, _), _ = self.near("FIX: Signin broken for some users now")
        self.assertEqual(code, 5)
        arm = json.loads(self.rows()[0]["path"])
        self.assertEqual((arm["lexical"], arm["hybrid"][0]), (self.old, self.old))
        self.assertEqual(len(self.rows("dedupe")), 1, "the lexical arm's own row is still written")

    def test_anyway_keeps_both_and_the_shadow_changes_nothing_about_it(self):
        (code, _), _ = self.near("FIX: Signin broken for some users now", anyway=True)
        self.assertIsNone(code)

    def test_no_embedder_means_bm25_and_no_row(self):
        (code, _), _ = self.near("FIX: Password reset on login fails badly", embedder=None)
        self.assertIsNone(code)
        self.assertEqual(self.rows(), [], "only a hybrid answer is worth a row")

    def test_a_failing_embedder_never_costs_the_capture(self):
        def boom(texts):
            raise RuntimeError("down")
        (code, _), _ = self.near("FIX: Password reset on login fails badly",
                                 embedder=retrieval.Embedder("m", boom, loopback=True))
        self.assertIsNone(code)
        self.assertEqual(self.rows(), [])

    def test_a_slow_embedder_is_left_behind(self):
        import threading
        import time
        from sampo import cli
        release = threading.Event()

        def slow(texts):
            release.wait(10)
            return [vec(t) for t in texts]
        t0 = time.monotonic()
        with mock.patch.object(cli, "HYBRID_WAIT_S", 0.3):
            (code, _), _ = self.near("FIX: Password reset on login fails badly",
                                     embedder=retrieval.Embedder("m", slow, loopback=True))
        elapsed = time.monotonic() - t0
        release.set()
        self.assertIsNone(code)
        self.assertLess(elapsed, 5)

    def test_a_sensitive_project_never_sends_a_title_to_a_remote_embedder(self):
        with open(os.path.join(self.p.dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump({"sensitive": True}, f)
        fake = Fake(loopback=False)
        (code, _), _ = self.near("FIX: Password reset on login fails badly", embedder=fake.embedder)
        self.assertIsNone(code)
        self.assertEqual((fake.asked, self.rows()), ([], []))

    def test_only_open_tasks_of_the_requests_own_type_are_candidates(self):
        self.near("FEATURE: Password reset on login for the app", type_="FEATURE")
        self.assertEqual(self.rows(), [], "the one open task is a FIX: the lexical test compares within a type too")


# T-10500 (T-3761 part 2): a fixture history of lookups and the document each one later used. The "recall" site asks in
# other words than its documents (the embedder's ideas bridge them); the "which" site asks in the verbs' own words.
HISTORY = [
    {"site": "recall", "query": "auto", "docs": DOCS, "used": ["d1"]},
    {"site": "recall", "query": "orange", "docs": DOCS, "used": ["d2"]},
    {"site": "recall", "query": "login", "docs": DOCS, "used": ["d3"]},
    {"site": "recall", "query": "vehicle", "docs": DOCS, "used": ["d1"]},
    {"site": "which", "query": "quarterly budget totals", "docs": DOCS, "used": ["d4"]},
    {"site": "which", "query": "apple harvest report", "docs": DOCS, "used": ["d2"]},
]


class Replay(ForemanTestCase):
    def report(self, **kw):
        return retrieval.replay(HISTORY, embedders=[Fake().embedder], k=1, **kw)

    def test_every_arm_is_scored_with_hit_at_k_and_mrr_and_the_winner_is_named(self):
        r = self.report(reranker=lambda q, texts: [1.0 if "wash" in t else 0.0 for t in texts])
        self.assertEqual(sorted(r["arms"]), ["bm25", "embed:fake-1", "hybrid+rerank:fake-1", "hybrid:fake-1"])
        for arm in r["arms"].values():
            self.assertEqual(arm["cases"], 6)
            self.assertTrue(0 <= arm["hit"] <= 1 and 0 <= arm["mrr"] <= 1)
        self.assertEqual((r["k"], r["cases"]), (1, 6))
        self.assertIn(r["winner"], r["arms"])
        self.assertNotEqual(r["winner"], "bm25", "the embedder finds what the words miss in this history")

    def test_bm25_misses_the_other_words_queries_and_hybrid_finds_them(self):
        r = self.report()
        self.assertEqual(r["sites"]["recall"]["bm25"]["hit"], 0.0)
        self.assertEqual(r["sites"]["recall"]["hybrid:fake-1"]["hit"], 1.0)
        self.assertEqual(r["sites"]["which"]["bm25"], {"hit": 1.0, "mrr": 1.0, "cases": 2})

    def test_mrr_is_the_reciprocal_rank_of_the_first_used_document(self):
        hist = [{"site": "s", "query": "sedan", "docs": [("a", "sedan wash"), ("b", "sedan sedan sedan brakes")], "used": ["a"]}]
        r = retrieval.replay(hist, embedders=[], k=1)
        self.assertEqual(r["arms"]["bm25"], {"hit": 0.0, "mrr": 0.5, "cases": 1})
        r2 = retrieval.replay(hist, embedders=[], k=2)
        self.assertEqual(r2["arms"]["bm25"]["hit"], 1.0)

    def test_a_failing_embedder_scores_as_its_fallback_and_never_raises(self):
        boom = Fake(fn=lambda texts: (_ for _ in ()).throw(models.ModelError("down"))).embedder
        r = retrieval.replay(HISTORY, embedders=[boom], k=1)
        self.assertEqual(r["arms"]["hybrid:fake-1"]["hit"], r["arms"]["bm25"]["hit"])
        self.assertEqual(r["arms"]["embed:fake-1"]["hit"], 0.0)

    def test_a_malformed_case_is_skipped_and_an_empty_history_has_no_winner(self):
        r = retrieval.replay([{"query": 5}, "x", {"query": "q", "docs": DOCS, "used": []}], embedders=[], k=1)
        self.assertEqual((r["cases"], r["winner"]), (0, None))
        self.assertEqual(r["arms"]["bm25"]["cases"], 0)

    def test_the_report_is_json(self):
        json.dumps(self.report())


class Gate(ForemanTestCase):
    def report(self, **kw):
        return retrieval.replay(HISTORY, embedders=[Fake().embedder], k=1, **kw)

    def test_a_site_switches_only_on_a_measured_win_over_bm25_on_both_numbers(self):
        r = self.report()
        self.assertTrue(retrieval.wins(r, "recall"))
        self.assertFalse(retrieval.wins(r, "which"), "bm25 already finds every one: nothing to win")

    def test_a_site_with_no_cases_or_an_unknown_site_never_wins(self):
        r = self.report()
        self.assertFalse(retrieval.wins(r, "callcards"))
        self.assertFalse(retrieval.wins(r, ""))
        self.assertFalse(retrieval.wins({}, "recall"))
        self.assertFalse(retrieval.wins(None, "recall"))

    def test_a_win_must_clear_the_margin_on_hit_and_on_mrr(self):
        r = self.report()
        arm = retrieval.winning_arm(r, "recall")
        self.assertIsNotNone(arm)
        with mock.patch.object(retrieval, "MARGIN", 2.0):
            self.assertFalse(retrieval.wins(r, "recall"))
        better_hit_only = {"sites": {"s": {"bm25": {"hit": 0.5, "mrr": 0.5, "cases": 4},
                                           "x": {"hit": 1.0, "mrr": 0.5, "cases": 4}}}}
        self.assertFalse(retrieval.wins(better_hit_only, "s"), "mrr did not move")

    def test_a_site_with_too_few_cases_does_not_win_on_them(self):
        r = {"sites": {"s": {"bm25": {"hit": 0.0, "mrr": 0.0, "cases": 2}, "x": {"hit": 1.0, "mrr": 1.0, "cases": 2}}}}
        self.assertFalse(retrieval.wins(r, "s"))
        r["sites"]["s"]["bm25"]["cases"] = r["sites"]["s"]["x"]["cases"] = retrieval.MIN_CASES
        self.assertTrue(retrieval.wins(r, "s"))

    def test_a_different_count_or_invalid_metric_cannot_qualify(self):
        perfect = {"hit": 1.0, "mrr": 1.0, "cases": 5}
        base = dict(perfect, hit=0, mrr=0)
        for bad in ({"cases": 4}, {"hit": 2}, {"mrr": True}, {"hit": math.inf}):
            report = {"sites": {"s": {"bm25": base, "x": dict(perfect, **bad)}}}
            self.assertFalse(retrieval.wins(report, "s"), bad)

    def test_the_exact_five_point_margin_counts(self):
        base = {"hit": 0.7, "mrr": 0.6, "cases": 20}
        r = {"sites": {"s": {"bm25": base, "x": dict(base, hit=0.75, mrr=0.65)}}}
        self.assertTrue(retrieval.wins(r, "s"))
        r["sites"]["s"]["bm25"]["mrr"] = 0.8
        r["sites"]["s"]["x"]["mrr"] = 0.85
        self.assertTrue(retrieval.wins(r, "s"))

    def test_replay_charges_each_query_and_unique_document_only_once(self):
        fake = Fake()
        case = dict(HISTORY[0], docs=DOCS + [("d1", "new version")])
        report = retrieval.replay([case], embedders=[fake.embedder, fake.embedder],
                                  reranker=retrieval.Reranker(lambda q, texts: [0] * len(texts), loopback=True))
        self.assertEqual(fake.texts(), [case["query"]] + [text for _, text in DOCS])
        self.assertEqual({a["cases"] for a in report["arms"].values()}, {1})

    def test_a_lexical_override_never_uses_embedding_calls(self):
        fake = Fake()
        with mock.patch.dict(os.environ, {retrieval.OFF: "bm25"}):
            r = retrieval.replay(HISTORY, embedders=[fake.embedder], k=1)
        self.assertEqual(fake.asked, [])
        self.assertEqual(r["winner"], "bm25")

    def test_no_site_switches_today(self):
        self.assertEqual(retrieval.SWITCHED, ())
        for site in ("recall", "which", "callcards"):
            self.assertNotIn(site, retrieval.SWITCHED)


if __name__ == "__main__":
    unittest.main()
