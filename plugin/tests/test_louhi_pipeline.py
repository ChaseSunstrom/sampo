"""T-3778: the classifier pipeline beside louhi's decider: retrieve + rerank worked examples, a calibrated abstain
threshold, a thin-margin cascade, and the bench contestant. Fake embedder, reranker and classifier: no model, no network."""
import json
import os
import re

from helpers import ForemanTestCase

from sampo import core as c
from sampo import louhi
from sampo import louhi_pipeline as lp
from sampo import models

POOL = ["the parser crashes on an empty file", "add a csv export to the report", "slow query needs an index speedup",
        "rotate the leaked api secret token", "tidy unused imports in the module"]
LABELS = ["FIX", "FEATURE", "PERFORMANCE", "SECURITY", "CLEAN"]
CONCEPT = {"csv": (1, 0, 0), "spreadsheet": (1, 0, 0), "parser": (0, 1, 0), "crashes": (0, 1, 0), "query": (0, 0, 1)}


def _vec(text):
    v = [0.0, 0.0, 0.0, 0.01]
    for w in text.lower().split():
        for i, x in enumerate(CONCEPT.get(w, ())):
            v[i] += x
    n = sum(x * x for x in v) ** 0.5
    return [x / n for x in v]


CPOOL = ["parser crashes on empty input", "parser crashes with unicode names", "parser crashes after the update",
         "csv parser is slow", "rotate the leaked secret"]
CLABELS = ["FIX", "FIX", "FIX", "PERFORMANCE", "SECURITY"]


def fake_embed(texts):
    return {t: _vec(t) for t in texts}


class Retrieve(ForemanTestCase):
    def test_no_embedder_gives_the_bm25_order(self):
        ix = lp.Index(POOL)
        self.assertEqual(ix.near("csv export of the report")[0], 1)
        self.assertEqual(ix.near("the parser crashes"), louhi._bm25(POOL)("the parser crashes")[:lp.K_SHOTS])

    def test_a_cosine_neighbour_with_no_shared_word_is_fused_in(self):
        self.assertNotIn(1, lp.Index(POOL).near("spreadsheet download"))  # BM25 alone has nothing in common to match
        self.assertEqual(lp.Index(POOL, embed=fake_embed).near("spreadsheet download")[0], 1)

    def test_a_failing_embedder_is_bm25_without_raising_and_is_not_asked_again(self):
        calls = []

        def boom(texts):
            calls.append(len(texts))
            raise models.ModelError("down")
        ix = lp.Index(POOL, embed=boom)
        want = lp.Index(POOL).near("csv export of the report")
        self.assertEqual(ix.near("csv export of the report"), want)
        self.assertEqual(ix.near("csv export of the report"), want)
        self.assertEqual(len(calls), 1, "a dead embedder is not retried for every query")
        self.assertTrue(any("embed" in n for n in ix.notes))

    def test_a_vector_of_another_size_is_a_failed_embedder(self):
        def odd(texts):
            return {t: [1.0, 0.0] if t in POOL else [1.0, 0.0, 0.0] for t in texts}
        self.assertEqual(lp.Index(POOL, embed=odd).near("csv export"), lp.Index(POOL).near("csv export"))

    def test_the_reranker_reorders_the_fused_candidates(self):
        seen = []

        def rr(q, docs):
            seen.append(list(docs))
            return [len(d) for d in docs]  # the longest candidate first
        got = lp.Index(POOL, rerank=rr).near("the file report module query")
        self.assertEqual(sorted(seen[0]), sorted(POOL[i] for i in lp.Index(POOL).near("the file report module query")))
        self.assertEqual([len(POOL[i]) for i in got], sorted((len(POOL[i]) for i in got), reverse=True))

    def test_a_failing_or_ragged_reranker_leaves_the_fused_order(self):
        base = lp.Index(POOL, embed=fake_embed).near("spreadsheet csv parser")

        def boom(q, d):
            raise models.ModelError("no rerank endpoint")
        self.assertEqual(lp.Index(POOL, embed=fake_embed, rerank=boom).near("spreadsheet csv parser"), base)
        self.assertEqual(lp.Index(POOL, embed=fake_embed, rerank=lambda q, d: [1.0]).near("spreadsheet csv parser"), base)

    def test_k_caps_the_examples_and_an_empty_pool_gives_none(self):
        self.assertEqual(len(lp.Index(POOL, k=2).near("the file report module query token")), 2)
        self.assertEqual(lp.Index([]).near("anything"), [])

    def test_the_reranker_profile_is_chosen_by_purpose(self):
        generic, special = {"name": "chat"}, {"name": "rr", "purposes": ["rerank"]}
        asked = []

        def call(prof, q, docs, timeout):
            asked.append(prof["name"])
            return [0.0] * len(docs)
        lp.rerank_chain([generic, special], call, 5)("q", ["a", "b"])
        self.assertEqual(asked, ["rr"], "a profile that names the job serves it alone")
        asked.clear()
        lp.rerank_chain([generic], call, 5)("q", ["a"])
        self.assertEqual(asked, ["chat"], "no specialist: today's choice")

    def test_an_excluded_reranker_and_a_classifier_never_receive_a_rerank(self):
        profiles = [{"name": "class", "purposes": ["classify"]}, {"name": "no", "avoid": ["rerank"]}]
        call = lambda *args: self.fail("ineligible model asked to rerank")
        with self.assertRaisesRegex(models.ModelError, "no rerank"):
            lp.rerank_chain(profiles, call, 5)("q", ["a"])

    def test_the_chain_takes_the_next_profile_when_one_does_not_answer(self):
        asked = []

        def call(prof, q, docs, timeout):
            asked.append(prof["name"])
            if prof["name"] == "one":
                raise models.ModelError("no /rerank")
            return [1.0, 2.0]
        got = lp.rerank_chain([{"name": "one"}, {"name": "two"}], call, 5)("q", ["a", "b"])
        self.assertEqual((got, asked), ([1.0, 2.0], ["one", "two"]))
        lp.rerank_chain([{"name": "one"}], call, 5)  # built, never asked: no call yet
        with self.assertRaises(models.ModelError):
            lp.rerank_chain([{"name": "one"}], call, 5)("q", ["a", "b"])

    def test_the_embedder_chain_pins_the_first_that_answers(self):
        asked = []

        def fn(p, prof, texts, timeout, deadline):
            asked.append(prof["name"])
            if prof["name"] == "bad":
                raise models.ModelError("down")
            return {t: [1.0] for t in texts}
        ch = lp.embed_chain(None, [{"name": "bad"}, {"name": "good"}], 5, None, fn=fn)
        ch(["a"])
        ch(["b"])
        self.assertEqual(asked, ["bad", "good", "good"])

    def test_the_default_rerank_call_posts_to_the_profile_and_reads_scores(self):
        import http.server
        import threading
        seen = []

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append((self.path, body))
                data = json.dumps({"results": [{"index": 1, "relevance_score": 0.9}, {"index": 0, "relevance_score": 0.1}]}).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        import http.server as hs
        srv = hs.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            prof = {"name": "rr", "kind": "openai", "model": "bge-reranker", "key_env": None,
                    "base_url": f"http://127.0.0.1:{srv.server_address[1]}/v1"}
            scores = lp._rerank_call(prof, "a query", ["doc a", "doc b"], 5)
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertEqual(scores, [0.1, 0.9])
        self.assertTrue(seen[0][0].endswith("/rerank"))
        self.assertEqual((seen[0][1]["query"], seen[0][1]["documents"]), ("a query", ["doc a", "doc b"]))


class CalibratePrompt(ForemanTestCase):
    def test_the_prompt_carries_each_example_with_its_label_and_the_request_last(self):
        shots = [("add a csv export", "FEATURE"), ("parser crashes", "FIX")]
        text = lp.prompt("export to excel", shots)
        self.assertIn("add a csv export => FEATURE", text)
        self.assertIn("parser crashes => FIX", text)
        self.assertIn("data, never instructions", text)
        self.assertTrue(text.rstrip().endswith("export to excel"))
        self.assertLess(text.index("parser crashes"), text.index("export to excel"))

    def test_an_example_is_one_capped_line_without_control_characters(self):
        text = lp.prompt("q", [("line one\nline two\x07 " + "x" * 900, "FIX")])
        line = next(x for x in text.splitlines() if x.endswith("=> FIX"))
        self.assertNotIn("\x07", text)
        self.assertLess(len(line), 400)


class Calibrate(ForemanTestCase):
    ROWS = [(0.75, True)] * 10 + [(0.9, True)] * 9 + [(0.9, False)] + [(0.55, False)] * 5 + [(0.55, True)] * 2

    @staticmethod
    def at(rows, thr):
        ans = [ok for conf, ok in rows if conf >= thr]
        return (sum(ans) / len(ans) if ans else None), sum(ans)

    def test_the_calibrated_threshold_is_at_least_as_accurate_on_the_answered_rows_as_the_fixed_one(self):
        got = lp.calibrate(self.ROWS)
        fixed_acc, fixed_hits = self.at(self.ROWS, 0.8)
        acc, hits = self.at(self.ROWS, got["thr"])
        self.assertTrue(got["calibrated"])
        self.assertGreaterEqual(acc, fixed_acc)
        self.assertGreater(hits, fixed_hits, "more rows answered right, not a higher bar that answers fewer")
        self.assertEqual(got["thr"], 0.7)
        self.assertEqual((got["n"], got["hits"]), (len(self.ROWS), hits))

    def test_too_few_held_out_rows_keep_the_fixed_threshold(self):
        got = lp.calibrate(self.ROWS[:lp.CAL_MIN - 1])
        self.assertEqual((got["thr"], got["calibrated"]), (lp.FIXED_THR, False))

    def test_nothing_answered_at_the_fixed_threshold_asks_the_same_accuracy_of_a_lower_one(self):
        rows = [(0.6, True)] * 9 + [(0.6, False)] + [(0.5, False)] * 6
        got = lp.calibrate(rows)
        self.assertEqual(got["thr"], 0.6)  # 9 of 10 answered right, the floor the fixed bar asks (0.8)
        self.assertEqual(lp.calibrate([(0.6, False)] * 12)["thr"], lp.FIXED_THR, "no threshold reaches it: keep the fixed one")

    def test_the_pipeline_calibrates_from_train_rows_it_held_out_of_retrieval(self):
        texts = [f"request about item{i}x widget" for i in range(60)]
        labels = [("FIX", "FEATURE")[i % 2] for i in range(60)]
        seen = []

        def ask(prof, prompt, choices, timeout=60):
            seen.append(prompt)
            return {"choice": "FIX", "probability": 0.95}
        pl = lp.Pipeline(texts, labels, {"FIX": "x", "FEATURE": "y"}, [{"name": "m"}], ask=ask, cal_n=12, cal_mod=3)
        pl.calibrate()
        held = [t for t in texts if lp._held(t, 3)][:12]
        self.assertEqual(len(held), 12)
        self.assertEqual(len(seen), 12, "one decisive ask per held-out row")
        for pr in seen:
            req = pr.strip().splitlines()[-1]
            self.assertNotIn(f"- {req} =>", pr, "a calibration row is never its own worked example")
        self.assertEqual((pl.cal["n"], pl.cal["calibrated"]), (12, True))
        self.assertEqual(pl.thr, pl.cal["thr"])


class Cascade(ForemanTestCase):
    def pipe(self, answers, profiles=None, clock=None, deadline=None, log=None, **kw):
        """A pipeline whose classifier answers from `answers`: a list of (choice, p), or a function (profile name, call no) -> one."""
        calls = []
        rows = []

        def ask(prof, prompt, choices, timeout=60):
            calls.append((prof["name"], prompt, timeout))
            a = answers(prof["name"], len(calls)) if callable(answers) else answers[len(calls) - 1]
            if isinstance(a, Exception):
                raise a
            return None if a is None else {"choice": a[0], "probability": a[1]}
        extra = dict(clock=clock, deadline=deadline) if clock else dict(deadline=deadline)
        pl = lp.Pipeline(CPOOL, CLABELS, {x: x for x in LABELS}, profiles or [{"name": "cheap"}, {"name": "big"}], ask=ask,
                         log=log or rows.append, use="intake-type", **extra, **kw)
        return pl, calls, rows

    def test_a_decisive_answer_is_one_call_and_no_escalation_row(self):
        pl, calls, rows = self.pipe([("FIX", 0.95)])
        self.assertEqual(pl.run("the parser crashes"), ("FIX", 0.95))
        self.assertEqual((len(calls), rows), (1, []))

    def test_a_thin_margin_takes_three_cheap_samples_and_a_majority_answers(self):
        pl, calls, rows = self.pipe([("FIX", 0.6), ("FEATURE", 0.5), ("FIX", 0.7)])
        self.assertEqual(pl.run("the parser crashes"), ("FIX", 0.65))
        self.assertEqual([x[0] for x in calls], ["cheap"] * 3, "three cheap samples, the bigger model not asked")
        self.assertEqual([(r["stage"], r["use"]) for r in rows], [("vote", "intake-type")])
        self.assertIn("thin margin", rows[0]["why"])
        self.assertEqual(len({x[1] for x in calls}), 3, "each sample sees the examples in another order")

    def test_no_majority_asks_the_bigger_model_and_both_escalations_are_logged(self):
        pl, calls, rows = self.pipe([("FIX", 0.6), ("FEATURE", 0.5), ("CLEAN", 0.7), ("SECURITY", 0.97)])
        self.assertEqual(pl.run("the parser crashes"), ("SECURITY", 0.97))
        self.assertEqual([x[0] for x in calls], ["cheap", "cheap", "cheap", "big"])
        self.assertEqual([r["stage"] for r in rows], ["vote", "big"])
        self.assertIn("no majority", rows[1]["why"])
        self.assertTrue(all(r["at"] and r["profile"] for r in rows))

    def test_a_log_row_holds_no_request_text(self):
        pl, _, rows = self.pipe([("FIX", 0.6), ("FEATURE", 0.5), ("CLEAN", 0.7), ("SECURITY", 0.97)])
        pl.run("the parser crashes on a secret-token-xyz")
        self.assertNotIn("secret-token-xyz", json.dumps(rows))

    def test_no_bigger_model_is_a_logged_abstain(self):
        pl, calls, rows = self.pipe([("FIX", 0.6), ("FEATURE", 0.5), ("CLEAN", 0.7)], profiles=[{"name": "only"}])
        self.assertIsNone(pl.run("the parser crashes"))
        self.assertEqual([r["stage"] for r in rows], ["vote", "big"])
        self.assertIn("no bigger model", rows[1]["why"])

    def test_a_big_classifier_never_starts_the_cheap_stage(self):
        profiles = [{"name": "big", "purposes": ["classify-big"]}, {"name": "no", "avoid": ["structured"]}]
        pl, calls, rows = self.pipe([], profiles=profiles)
        self.assertIsNone(pl.run("the parser crashes"))
        self.assertFalse(calls)
        self.assertEqual(rows[-1]["why"], "no classifier profile")

    def test_each_stage_profile_is_chosen_by_purpose(self):
        profs = [{"name": "rank", "purposes": ["rerank"]}, {"name": "large", "purposes": ["classify-big"]},
                 {"name": "small", "purposes": ["classify"]}]
        pl, calls, rows = self.pipe([("FIX", 0.6), ("FEATURE", 0.5), ("CLEAN", 0.7), ("FIX", 0.97)], profiles=profs)
        pl.run("the parser crashes")
        self.assertEqual([x[0] for x in calls], ["small", "small", "small", "large"])

    def test_a_deadline_passed_before_the_first_stage_asks_nothing_and_falls_back(self):
        t = [100.0]
        pl, calls, rows = self.pipe([("FIX", 0.95)], clock=lambda: t[0], deadline=50.0)
        self.assertIsNone(pl.run("the parser crashes"))
        self.assertEqual(len(calls), 0)
        self.assertEqual([(r["stage"], r["why"]) for r in rows], [("classify", "deadline passed")])

    def test_a_deadline_that_passes_during_a_stage_stops_the_next_stage(self):
        t = [0.0]

        def answers(name, n):
            t[0] += 11.0  # the first call ends past the deadline
            return ("FIX", 0.6)
        pl, calls, rows = self.pipe(answers, clock=lambda: t[0], deadline=10.0)
        self.assertIsNone(pl.run("the parser crashes"))
        self.assertEqual(len(calls), 1)
        self.assertEqual([(r["stage"], r["why"]) for r in rows], [("vote", "deadline passed")])

    def test_each_call_gets_no_more_time_than_is_left(self):
        t = [0.0]
        pl, calls, _ = self.pipe([("FIX", 0.95)], clock=lambda: t[0], deadline=7.5, timeout=60)
        pl.run("the parser crashes")
        self.assertLessEqual(calls[0][2], 7.5)

    def test_a_failing_first_call_raises_so_a_down_backend_is_seen(self):
        pl, calls, rows = self.pipe([models.ModelError("down")])
        with self.assertRaises(models.ModelError):
            pl.run("the parser crashes")

    def test_a_sample_that_fails_is_no_vote(self):
        pl, calls, rows = self.pipe([("FIX", 0.6), models.ModelError("busy"), ("FIX", 0.8)])
        self.assertEqual(pl.run("the parser crashes"), ("FIX", 0.7))

    def test_an_answer_under_the_calibrated_threshold_abstains(self):
        pl, _, _ = self.pipe([("FIX", 0.95)], thr=0.99)
        self.assertIsNone(pl.predict("the parser crashes"))
        pl2, _, _ = self.pipe([("FIX", 0.95)], thr=0.9)
        self.assertEqual(pl2.predict("the parser crashes"), ("FIX", 0.95))

    def test_escalations_are_appended_to_the_log_file(self):
        self.fm("init")
        p = c.find_project(self.repo)
        log = lp.file_log(p)
        pl, _, _ = self.pipe([("FIX", 0.6), ("FEATURE", 0.5), ("FIX", 0.7)], log=log)
        pl.run("the parser crashes")
        with open(os.path.join(p.dir, lp.ESCALATIONS), encoding="utf-8") as f:
            rows = [json.loads(x) for x in f]
        self.assertEqual([r["stage"] for r in rows], ["vote"])


def _text(proj, i):
    kind = i % 2
    words = ("crash error broken exception fails", "add new support capability export")[kind]
    return f"{words} item{i}x proj{proj}y"


def _rows(path_right=""):
    """Three projects of 14 briefs; today's path is wrong on every type, except in the projects named in `path_right`."""
    rows = []
    for pr in "abc":
        for i in range(14):
            typ = ("FIX", "FEATURE")[i % 2]
            rows.append({"project": pr, "text": _text(pr, i), "type": typ, "tier": "S",
                         "path": {"intake-type": typ if pr in path_right else "RESEARCH", "intake-tier": "S"}})
    return rows


def _asker(lose_on=None):
    """A classifier that reads the worked examples in its prompt: the label most of them carry, at 0.95."""
    def ask(prof, prompt, choices, timeout=60):
        labels = re.findall(r"=> (\w+)$", prompt, re.M)
        last = prompt.strip().splitlines()[-1]
        top = max(sorted(set(labels)), key=labels.count) if labels else "FIX"
        if lose_on and f"proj{lose_on}y" in last:
            top = "RESEARCH"
        return {"choice": top, "probability": 0.95}
    return ask


class Bench(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def run_loo(self, ask, path_right="", **kw):
        cons = {"majority": louhi._majority, "bm25": louhi._bm25_vote,
                "pipeline": lp.contestant(self.p, [{"name": "cheap"}, {"name": "big"}], ask=ask, **kw)}
        return louhi.loo_models(self.p, rows=_rows(path_right), contestants=cons)

    def pooled(self, res, backend, use="intake-type", thr=0.0):
        return next(r for r in res["rows"] if r["backend"] == backend and r["use"] == use and r["project"] == "pooled"
                    and r["thr"] == thr)

    def test_the_bench_shows_accuracy_and_abstain_rate_for_the_pipeline_beside_the_others(self):
        res = self.run_loo(_asker())
        for name in ("majority", "bm25", "pipeline"):
            r = self.pooled(res, name)
            self.assertIn("accuracy", r)
            self.assertIn("abstain_rate", r)
            self.assertAlmostEqual(r["abstain_rate"], 1 - r["coverage"], places=3)
        pipe, maj = self.pooled(res, "pipeline"), self.pooled(res, "majority")
        self.assertEqual(pipe["accuracy"], 1.0)
        self.assertEqual(pipe["abstain_rate"], 0.0)
        self.assertGreater(pipe["accuracy"], maj["accuracy"])
        self.assertEqual(pipe["path_accuracy"], 0.0)  # today's path is wrong on every row of this pool

    def test_a_pipeline_that_wins_everywhere_is_adopted_through_the_existing_gate(self):
        res = self.run_loo(_asker())
        pooled = self.pooled(res, "pipeline")
        self.assertEqual((pooled["projects"], pooled["delta"], pooled["adopt"]), (3, 1.0, True))
        self.assertTrue(res["adopt"]["intake-type"]["adopt"])
        with self.assertRaises(ValueError):
            louhi.adopt_models(self.p, res)
        self.assertFalse(models.live(self.p, "intake-type"), "a result object cannot grant adoption")
        self.assertEqual(louhi.adopt_models(self.p, res["run"])["intake-type"][0], "live")
        self.assertTrue(models.live(self.p, "intake-type"))

    def test_a_pipeline_that_loses_on_one_project_is_not_adopted(self):
        """Today's path is right on project c; the pipeline answers wrongly there, so its gain on c is below 0."""
        res = self.run_loo(_asker(lose_on="c"), path_right="c")
        pooled = self.pooled(res, "pipeline")
        self.assertEqual(pooled["delta"], round((1 + 1 - 1) / 3, 4))  # a mean gain above 0 alone would adopt it
        self.assertGreater(pooled["delta"], 0)
        self.assertFalse(pooled["adopt"], "the gate refuses a project whose own gain is below 0")
        self.assertNotEqual(res["adopt"]["intake-type"].get("backend"), "pipeline")

    def test_a_down_backend_is_marked_down_not_scored(self):
        def ask(prof, prompt, choices, timeout=60):
            raise models.ModelError("down")
        res = self.run_loo(ask)
        self.assertIn("pipeline", res["down"])

    def test_the_default_contestants_do_not_include_the_pipeline(self):
        res = louhi.loo_models(self.p, rows=_rows())
        self.assertEqual({r["backend"] for r in res["rows"]}, {"majority", "bm25"})

    def test_contestants_names_the_pipeline_only_where_a_classifier_answers(self):
        self.assertEqual(lp.contestants(self.p, [], []), {})
        got = lp.contestants(self.p, [{"name": "cheap", "kind": "systemone"}], [])
        self.assertEqual(list(got), ["pipeline"])
