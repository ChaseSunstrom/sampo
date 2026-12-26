"""T-2887: sampo louhi models, the decision arm (intake type and tier from held-out closed tasks, through systemone
backends) and the embedding arm (title to brief recall). Fake servers only; no live model."""
import collections
import http.server
import json
import os
from unittest import mock
import tempfile
import threading
import time

from helpers import PRIVATE_TERMS, ForemanTestCase, read_text

from sampo import core as c
from sampo import louhi
from sampo import models

TASKS = [("the parser crashes on an empty file %d", "FIX", "S"), ("add a csv export to the report %d", "FEATURE", "M")]


class Server:
    """Answers /v1/systemone with `choice` at 0.9 (and records every state it saw) and /v1/embeddings with letter counts."""

    def __init__(self, choice="FIX"):
        self.states, self.crits, self.busy, srv = [], [], 0, self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path.endswith("/systemone") and srv.busy > 0:
                    srv.busy -= 1
                    self.send_response(529)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                if self.path.endswith("/systemone"):
                    srv.states.append(body["state"])
                    srv.crits.append(next(iter(body["questions"].values()))["criteria"])
                    crit = list(srv.crits[-1])
                    pick = choice if choice in crit else crit[0]
                    out = {"answers": {"type": {"type": "choice", "choice": pick, "confidence": 0.9,
                                                "probabilities": {k: (0.9 if k == pick else 0.05) for k in crit}}}}
                else:
                    vec = lambda t: [float(t.lower().count(ch)) for ch in "abcdefghijklmnopqrstuvwxyz0123456789"]  # noqa: E731
                    xs = body["input"] if isinstance(body["input"], list) else [body["input"]]
                    out = {"data": [{"index": i, "embedding": vec(t)} for i, t in enumerate(xs)]}
                data = json.dumps(out).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}/v1"
        threading.Thread(target=self.srv.serve_forever, args=(0.02,), daemon=True).start()

    def profile(self, name, kind):
        return {"name": name, "kind": kind, "base_url": self.url, "model": name, "key_env": None, "context": 8192,
                "tools": False}

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class ExamChildNoCore(ForemanTestCase):
    def test_the_exam_runs_its_children_with_no_core_dump_limit(self):  # T-3503
        probe = "python3 -c 'import resource,sys; sys.exit(resource.getrlimit(resource.RLIMIT_CORE) != (0, 0))'"
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(louhi._run({"commands": {"exec": probe}}, d, "x"), (True, ""))
            self.assertTrue(louhi._sh(probe, d))

    def test_only_an_inherited_hard_and_soft_zero_can_skip_the_child_callback(self):
        import resource
        for limits in ((0, 0), (0, 1), (0, resource.RLIM_INFINITY), (1, 1)):
            with self.subTest(limits=limits), mock.patch.object(resource, "getrlimit", return_value=limits), \
                    mock.patch.object(louhi.subprocess, "run") as run:
                run.return_value.returncode = 0
                cmds = {"build": "cc @F@", "exec": "./a.out"}
                self.assertEqual(louhi._run({"commands": cmds}, self.tmp, "x.c"), (True, ""))
                self.assertTrue(louhi._sh("true", self.tmp))
                self.assertEqual(len(run.call_args_list), 3)
                for call in run.call_args_list:
                    self.assertIs(call.kwargs.get("preexec_fn"), None if limits == (0, 0) else louhi._nocore)

    def test_an_unreadable_parent_limit_keeps_the_child_callback(self):
        with mock.patch("resource.getrlimit", side_effect=OSError("no reading")):
            self.assertIs(louhi._core_limit_callback(), louhi._nocore)


def _closed_examples(p, count, *, shadow=True):
    """Set up the two label streams the exam reads. Batch creation avoids a full board refresh for every row."""
    from sampo import cli, capclass
    truth = {}
    for i in range(count):
        template, typ, tier = TASKS[i % 2]
        tid, raw = f"T-{i+1:04d}", template % i
        rule = capclass.TYPE_RULE
        b = c.Brief.new(tid, cli._title(raw), rule, c.guess_tier(rule, raw), raw=raw, status="captured")
        if shadow:
            cli._shadow_intake(p, raw, b)
        b.meta.update(type=typ, tier=tier, status="done", asked="verbatim")
        c.save_brief(p, b)
        truth[tid] = (typ, tier)
    return truth


class BenchExamples(ForemanTestCase):
    def test_seeded_examples_match_the_cli_for_every_benchmark_input(self):
        self.fm("init")
        p = c.find_project(self.repo)
        for i in range(8):
            template, typ, tier = TASKS[i % 2]
            tid = json.loads(self.fm("capture", template % i, "--json").stdout)["id"]
            b = c.find_brief(p, tid)
            b.meta.update(type=typ, tier=tier, status="done")
            c.save_brief(p, b)
        expected = louhi._bench_data(p, 10)
        self.assertTrue(expected["seen"]["intake-type"])
        with tempfile.TemporaryDirectory(dir=self.tmp) as state:
            fresh = c.Project(p.slug, p.root, state)
            os.makedirs(os.path.join(state, "tasks"))
            _closed_examples(fresh, 8)
            self.assertEqual(louhi._bench_data(fresh, 10), expected)


class LouhiModels(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.truth = _closed_examples(self.p, 12)
        self.held = sorted(t for t in self.truth if louhi.holdout(t))
        self.srv = Server("FIX")
        self.addCleanup(self.srv.close)

    def test_intake_excludes_type_and_size_tags_from_the_question_and_retrieval_examples(self):
        for tid in self.truth:
            b = c.find_brief(self.p, tid)
            b.set_section("Raw request", "> PERF S: Speed up startup\n> Keep the progress line")
            c.save_brief(self.p, b)
        data = louhi._bench_data(self.p, 100)
        for use in louhi.BENCH_USES:
            self.assertEqual({row[1] for row in data[use][0]}, {"Speed up startup Keep the progress line"})
        self.assertEqual({row[0] for row in data["train-raw"]}, {"Speed up startup Keep the progress line"})
        for text, body in (("BUG!: retry", "retry"), ("REFACTOR: move", "move"), ("FIX:", ""),
                           ("FIX: FEATURE: nested", "nested"), ("FIX the parser: today", "FIX the parser: today")):
            b.set_section("Raw request", "> " + text)
            self.assertEqual(louhi._raw(b), body)

    def test_decision_and_retrieval_inputs_share_one_read_per_finished_task(self):
        with mock.patch.object(louhi, "_raw", wraps=louhi._raw) as reads:
            data = louhi._bench_data(self.p, 2, {"intake-type": self.held[-1:]})
        self.assertEqual(reads.call_count, len(self.truth))
        self.assertEqual(data["intake-type"][0][0][0], self.held[-1])
        self.assertEqual(data["ids"]["intake-type"], self.held)
        self.assertEqual(data["ids"]["intake-tier"], self.held)
        self.assertEqual(len(data["train-raw"]), len(self.truth) - len(self.held))
        self.assertEqual([r[0] for r in data["intake-tier"][0]], self.held[:2])

    def run_bench(self, **kw):
        return louhi.bench_models(self.p, decision=[self.srv.profile("kev", "systemone")],
                                  embedders=[self.srv.profile("nomic", "openai")], **kw)

    def rows(self):
        with open(os.path.join(self.p.dir, louhi.BENCH)) as f:
            return [json.loads(x) for x in f]

    def test_run_writes_one_row_per_backend_and_use_from_held_out_tasks_only(self):
        self.assertTrue(self.held and len(self.held) < len(self.truth))
        res = self.run_bench()
        rows = self.rows()
        self.assertEqual(len(rows), len(res["rows"]))
        by = {(r["backend"], r["use"]): r for r in rows}
        for use in ("intake-type", "intake-tier"):
            r = by[("kev", use)]
            self.assertEqual((r["arm"], r["n"], r["errors"]), ("decision", len(self.held), 0))
            for k in ("accuracy", "brier", "p50_ms", "p95_ms", "run", "held"):
                self.assertIn(k, r)
            for base in ("majority", "orchestrator"):  # T-2894: two honest baselines, labelled
                self.assertEqual(by[(base, use)]["arm"], "decision")
            self.assertIn("orchestrator's own", by[("orchestrator", use)]["note"])
            self.assertNotIn(("without", use), by)
        train = [self.truth[t][0] for t in self.truth if t not in self.held]
        top = max(sorted(set(train)), key=train.count)
        self.assertEqual(by[("majority", "intake-type")]["accuracy"],
                         round(sum(self.truth[t][0] == top for t in self.held) / len(self.held), 3))
        typ = by[("kev", "intake-type")]
        want = sum(self.truth[t][0] == "FIX" for t in self.held) / len(self.held)
        self.assertAlmostEqual(typ["accuracy"], round(want, 3), places=3)
        self.assertAlmostEqual(typ["brier"], round(sum((0.9 - (self.truth[t][0] == "FIX")) ** 2 for t in self.held)
                                                   / len(self.held), 3), places=3)
        emb = by[("nomic", "title-to-brief")]
        self.assertEqual(emb["arm"], "embedding")
        self.assertEqual(emb["n"], len(self.held))
        self.assertTrue(0 <= emb["recall_at_1"] <= emb["recall_at_10"] <= 1)
        self.assertEqual(emb["recall_at_10"], 1.0)  # fewer than ten held-out briefs: the right one is always in the top ten
        # no held-out label reaches a prompt, and no train task is asked about
        inputs = {louhi._raw(c.find_brief(self.p, t)) for t in self.held}  # T-2894: the briefs' raw requests, no shadow row
        self.assertTrue(self.srv.states and set(self.srv.states) <= inputs)
        self.assertFalse([s for s in self.srv.states if "FEATURE" in s or "FIX" in s.split()])
        # every option carries its description, not its own label
        crits = [x for x in self.srv.crits if "FIX" in x]
        self.assertTrue(crits)
        for crit in self.srv.crits:
            self.assertTrue(all(v != k and len(v) > 12 for k, v in crit.items()), crit)

    def test_retrieval_rows_vote_from_the_nearest_train_requests_and_abstain_when_split(self):
        self.run_bench()
        by = {(r["backend"], r["use"]): r for r in self.rows()}
        for name in ("bm25", "retrieval:nomic"):
            r = by[(name, "intake-type")]
            self.assertEqual((r["arm"], r["n"]), ("retrieval", len(self.held)))
            self.assertEqual(r["answered"] + r["abstained"], r["n"])
            self.assertEqual(r["coverage"], round(r["answered"] / r["n"], 3))
            # T-3068: accuracy has the same denominator as the majority baseline (every brief, an abstain is wrong)
            self.assertLessEqual(r["accuracy"], r["coverage"])
            if name == "bm25":  # the two kinds of request share no words (the fake embedder's letter counts blur them)
                self.assertEqual((r["accuracy"], r["accuracy_answered"]), (r["coverage"], 1.0))
            self.assertIn((name, "intake-tier"), by)
        self.assertEqual(louhi._vote(["FIX"] * 4 + ["FEATURE"] * 3), "FIX")
        self.assertIsNone(louhi._vote(["FIX"] * 3 + ["FEATURE"] * 3))  # split: abstain
        self.run_bench()  # a second run embeds nothing new: the vectors are cached by model and text hash
        with open(os.path.join(self.p.dir, louhi.RETRIEVAL_VECTORS)) as f:
            ids = [(json.loads(x)["id"]) for x in f]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(os.path.exists(os.path.join(self.p.root, louhi.RETRIEVAL_VECTORS)), "the cache stays out of the repo")

    def test_a_gpu_turn_wait_is_left_out_of_the_bench_latency(self):  # T-2886: the wait is not latency, so p50 goes negative
        from unittest import mock
        real = models.systemone

        def waits(pr, *a, **k):  # a call that waited 0.05 s for a GPU turn, which the bench's timer must subtract
            time.sleep(0.05)  # the wait is inside the call's own clock, as _post measures it: it cannot exceed the elapsed time
            models._turns.waited = models.gpu_waited() + 0.05
            return real(pr, *a, **k)

        self.enterContext(mock.patch.object(models, "systemone", side_effect=waits))
        self.run_bench()
        typ = {(r["backend"], r["use"]): r for r in self.rows()}[("kev", "intake-type")]
        self.assertGreaterEqual(typ["p50_ms"], 0, "a latency is never negative: the wait is not counted twice")
        self.assertLess(typ["p50_ms"], 1000, "the 0.05 s wait is left out, the rest of a call is a few ms")

    def test_a_gpu_turn_wait_on_a_grow_worker_is_handed_back_to_the_caller(self):  # T-7357 review: the count is thread-local
        import concurrent.futures
        from unittest import mock
        from sampo import moonscale

        def ask(*a, **k):
            models._turns.waited = models.gpu_waited() + 0.05  # the worker thread's own GPU-turn wait, as _post records it
            return "text", "model"
        with mock.patch.object(moonscale, "_ask", side_effect=ask), concurrent.futures.ThreadPoolExecutor(1) as ex:
            *_, waited = ex.submit(moonscale._timed).result()
        self.assertAlmostEqual(waited, 0.05, places=3, msg="the worker reports its wait")
        before = models.gpu_waited()
        models.add_gpu_waited(waited)  # what grow's settle does on the calling thread
        self.assertAlmostEqual(models.gpu_waited() - before, 0.05, places=3)

    def test_a_busy_529_is_retried_then_counted(self):
        self.srv.busy = 4  # models._post retries 3 times; the bench retries after it
        louhi.BUSY_WAIT, was = 0, models._sleep
        models._sleep = lambda s: None
        self.addCleanup(setattr, louhi, "BUSY_WAIT", 2)
        self.addCleanup(setattr, models, "_sleep", was)
        self.run_bench()
        r = {(x["backend"], x["use"]): x for x in self.rows()}[("kev", "intake-type")]
        self.assertEqual((r["n"], r["errors"]), (len(self.held), 0))

    def test_the_generation_arm_writes_yield_and_pass_rate_one_endpoint_at_a_time(self):
        a, b = "http://127.0.0.1:1/v1", "http://127.0.0.1:2/v1"
        mk = lambda n, u: {"name": n, "kind": "openai", "base_url": u, "model": n, "key_env": None, "context": 8192}  # noqa: E731
        profs = [mk("b1", b), mk("a1", a), mk("b2", b), mk("a2", a)]
        calls = []

        def grow(prof, k):
            calls.append(("grow", prof["name"], k))
            return {"added": k, "kept": k // 2, "seconds": 30.0, "fallback": 0}

        def funnel(prof, sample):
            calls.append(("funnel", prof["name"], sample))
            return {"kill": {"in": 8, "kept": 6}, "tier": {"in": sample, "kept": 2}}

        def smith(prof):
            calls.append(("smith", prof["name"]))
            return {"closed": 3, "seeds": 4}

        louhi.bench_models(self.p, decision=[], embedders=[], generators=profs, k=16, grow_fn=grow, funnel_fn=funnel,
                           smith_fn=smith)
        order = [x[1] for x in calls]
        self.assertEqual(order, ["a1"] * 3 + ["a2"] * 3 + ["b1"] * 3 + ["b2"] * 3)  # an endpoint's models never alternate
        rows = {(x["backend"], x["use"]): x for x in self.rows() if x["arm"] == "generation"}
        y = rows[("a1", "moons-yield")]
        self.assertEqual((y["k"], y["added"], y["admitted"], y["kill_kept"], y["tier_in"], y["tier_kept"], y["moons_per_min"]),
                         (16, 16, 8, 6, 8, 2, 32.0))  # 16 moons in 30 s
        self.assertIn("sample", y["note"])  # the tier stage takes a sample and says so
        s = rows[("b2", "smith-seeds")]
        self.assertEqual((s["pass_rate"], s["n"]), (0.75, 4))
        self.assertIn("b2", self.fm("exam", "models", "show").stdout)

    def test_no_endpoint_is_named_in_the_code(self):
        src = os.path.join(os.path.dirname(louhi.__file__))
        for f in ("louhi.py", "models.py"):
            with open(os.path.join(src, f)) as fh:
                self.assertFalse(c.has_private(fh.read(), PRIVATE_TERMS), f"{f} names a private term")
        self.assertFalse(hasattr(louhi, "SERVING"))
        profs = [{"base_url": "http://x/v1", "model": "first"}, {"base_url": "http://x/v1", "model": "second"}]
        self.assertEqual(louhi._serving(profs), {"http://x/v1": "first"})

    def test_cap_leaves_rows_out_and_show_says_how_many(self):
        self.run_bench(cap=1)
        r = {(x["backend"], x["use"]): x for x in self.rows()}[("kev", "intake-type")]
        self.assertEqual((r["n"], r["held"]), (1, len(self.held)))
        out = self.fm("exam", "models", "show").stdout
        self.assertIn("kev", out)
        self.assertIn(f"{len(self.held) - 1} held-out left out", out)

    def test_backends_run_grouped_by_endpoint_the_served_model_first(self):
        # a llama-swap endpoint takes ~3 minutes a switch and can't be asked what it holds: ordering, never alternation
        r, o = "https://jarvis.example/llm/v1", "http://127.0.0.1:11434/v1"
        mk = lambda base, model: ("decision", {"base_url": base, "model": model})  # noqa: E731
        jobs = [mk(r, "big-35b"), mk(o, "kev"), mk(r, "qwen3.8-27b"), mk(o, "d3"), mk(r, "big-35b")[0:1] + (
            {"base_url": r, "model": "aaa"},)]
        got = [(j[1]["base_url"], j[1]["model"]) for j in louhi._bench_order(jobs, {r: "qwen3.8-27b"})]
        self.assertEqual(got, [(o, "d3"), (o, "kev"), (r, "qwen3.8-27b"), (r, "aaa"), (r, "big-35b")])

    def _remote_cast(self):
        mk = lambda name, kind, own=False: {  # noqa: E731
            "name": name, "kind": kind, "base_url": "https://models.example.test/v1", "model": name, "key_env": "REMOTE_KEY",
            "context": 8192, "tools": False, **({"own": True} if own else {})}
        return (self.srv.profile("near", "systemone"), mk("far", "systemone"), mk("mine", "systemone", True),
                self.srv.profile("near-emb", "openai"), mk("far-emb", "openai"), mk("far-gen", "systemone"))

    def _spy(self):
        """Every profile name the bench asks (decision, embedding, generation, retrieval); fake answers, no network."""
        from unittest import mock
        asked = []
        ans = {"choice": "FIX", "probability": 0.9}
        self.enterContext(mock.patch.object(models, "systemone", side_effect=lambda pr, *a, **k: asked.append(pr["name"]) or ans))
        self.enterContext(mock.patch.object(models, "embed", side_effect=lambda pr, xs, **k: asked.append(pr["name"]) or [[1.0]] * len(xs)))
        self.enterContext(mock.patch.object(louhi, "bench_generation", side_effect=lambda p, gens, *a, **k: asked.extend(
            g["name"] for g in gens) or []))
        return asked

    def test_the_night_bench_asks_only_loopback_or_own_profiles_and_logs_a_skipped_row_for_each_other(self):  # T-5376
        near, far, mine, near_e, far_e, far_g = self._remote_cast()
        asked = self._spy()
        res = louhi.bench_night(self.p, decision=[near, far, mine], embedders=[near_e, far_e], generators=[far_g, mine])
        for bad in ("far", "far-emb", "far-gen"):
            self.assertNotIn(bad, asked)
        for good in ("near", "mine", "near-emb"):
            self.assertIn(good, asked)
        skipped = {r["backend"]: r for r in res["rows"] if r["arm"] == "skipped"}
        self.assertEqual(set(skipped), {"far", "far-emb", "far-gen"})
        self.assertTrue(all("loopback or own" in r["why"] and r["use"] == "*" for r in skipped.values()))
        self.assertEqual({r["backend"] for r in self.rows() if r["arm"] == "skipped"}, {"far", "far-emb", "far-gen"})
        self.assertNotIn("skipped", res)  # a bench that ran is no skipped run: its last good rows are replaced

    def test_the_night_bench_reads_models_json_and_skips_its_remote_profile(self):
        far = dict(self._remote_cast()[1], key_env="FM_UNUSED_PROFILE_KEY")
        del far["name"]
        with open(os.path.join(self.home, "models.json"), "w", encoding="utf-8") as f:
            json.dump({"profiles": {"far": far}}, f)
        self.fm("exam", "models", "run", "--night", env={"FOREMAN_NO_LOCAL_MODELS": "1"}, timeout=60)
        rows = [r for r in self.rows() if r["backend"] == "far"]
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(row["arm"], "skipped")
            self.assertIn("loopback or own", row["why"])

    def test_the_night_bench_skips_a_configured_remote_profile_before_asking(self):  # T-5376
        from unittest import mock
        far = self._remote_cast()[1]
        asked = self._spy()
        with mock.patch.object(models, "configured", return_value=(None, {"far": far})), mock.patch.object(
                models, "systemone_profiles", return_value=[]), mock.patch.object(models, "embedding_profiles", return_value=[]):
            louhi.bench_night(self.p)
        self.assertEqual(asked, [])
        self.assertIn("far", [r["backend"] for r in self.rows() if r["arm"] == "skipped"])

    def test_a_night_bench_never_runs_beside_a_moons_grow_and_logs_a_skipped_row(self):  # T-2886 criterion 5
        from sampo import moonscale
        near = self._remote_cast()[0]
        asked = self._spy()
        with moonscale.grow_lock(self.p):  # a grow holds its lock: the night's bench must not start beside it
            res = louhi.bench_night(self.p, decision=[near], embedders=[])
        self.assertEqual(asked, [])
        self.assertEqual(res["rows"][0]["arm"], "skipped")
        self.assertIn("grow", res["rows"][0]["why"])
        self.assertEqual(self.rows()[-1]["arm"], "skipped")
        louhi.bench_night(self.p, decision=[near], embedders=[])  # the lock is released with the grow: the bench runs again
        self.assertIn("near", asked)

    def test_a_night_bench_skipped_under_a_grow_lock_exits_busy_as_the_night_reads_it(self):  # T-7357: exit 0 was a clean run
        from sampo import moonscale
        with moonscale.grow_lock(self.p):  # a grow holds the store: the night's `exam models run --night` is busy, not done
            r = self.fm("exam", "models", "run", "--night", check=False)
        self.assertEqual(r.returncode, moonscale.BUSY_EXIT, r.stdout + r.stderr)  # night.py counts only this exit as busy
        self.assertIn("skipped", r.stdout + r.stderr)

    def test_a_manual_bench_still_asks_a_remote_profile_and_a_skipped_row_leaves_the_others_fresh(self):  # T-5376
        far = self._remote_cast()[1]
        asked = self._spy()
        louhi.bench_models(self.p, decision=[far], embedders=[])
        self.assertIn("far", asked)
        self.assertFalse([r for r in self.rows() if r["arm"] == "skipped"])
        rows = [{"arm": "decision", "use": "intake-type", "backend": "near", "run": "m1", "n": 3, "errors": 0, "accuracy": 1.0, "gen": 1},
                {"arm": "skipped", "use": "*", "backend": "far", "run": "m2", "why": "not local", "gen": 1}]
        view = louhi.models_view(rows)
        self.assertIsNone(view["uses"]["intake-type"]["backends"][0]["stale_since"])
        self.assertEqual(view["skips"], [], "a named profile's skip is no skipped run")
        rows.insert(1, {"arm": "decision", "use": "intake-type", "backend": "far", "run": "m0", "n": 3, "errors": 0, "accuracy": 1.0, "gen": 0})
        by = {b["backend"]: b for b in louhi.models_view(rows)["uses"]["intake-type"]["backends"]}
        self.assertEqual(by["far"]["stale_since"], "gen 1", "the skipped profile's own last good row goes stale")
        self.assertIsNone(by["near"]["stale_since"])

    def test_a_failing_backend_counts_errors_and_a_second_run_appends_a_new_run(self):
        dead ={"name": "gone", "kind": "systemone", "base_url": "http://127.0.0.1:1/v1", "model": "gone", "key_env": None}
        louhi.bench_models(self.p, decision=[dead], embedders=[])
        r = {(x["backend"], x["use"]): x for x in self.rows()}[("gone", "intake-type")]
        self.assertEqual((r["n"], r["errors"], r["accuracy"]), (0, len(self.held), None))
        self.run_bench()
        self.assertEqual(len({x["run"] for x in self.rows()}), 2)
        self.assertNotIn("gone", self.fm("exam", "models", "show").stdout)  # show prints the latest run only


def _pool(n=12, lose_on=None):
    """Three fake projects a, b, c of n rows each; today's path is wrong on every row (right on `lose_on`'s)."""
    rows, truth = [], {}
    for pr in "abc":
        for i in range(n):
            t, typ = f"request {pr} {i}", ("FIX", "FEATURE")[i % 2]
            rows.append({"project": pr, "text": t, "type": typ, "tier": "S",
                         "path": {"intake-type": typ if pr == lose_on else "RESEARCH", "intake-tier": "S"}})
            truth[t] = typ
    return rows, truth


def _model(truth, lose_on=None, conf=0.9):
    """A contestant that knows every answer, except on project `lose_on`, where it answers wrong."""
    def make(train, use):
        return lambda text: ((truth[text] if f" {lose_on} " not in text else "RESEARCH") if use == "intake-type" else "S", conf)
    return make


class PostRecordsTheGpuWait(ForemanTestCase):  # T-2886: _post is where a chat call's GPU-turn wait is recorded, once
    def test_a_chat_call_that_waited_for_its_gpu_turn_records_the_wait_before_it_sends(self):
        from unittest import mock
        url = "http://127.0.0.1:11434/api/chat"

        def take(*a, **k):  # the turn came after 0.05 s of waiting
            time.sleep(0.05)
            return None, False

        sent = []

        def send(*a, **k):
            sent.append(models.gpu_waited())  # the wait is on the thread before the call goes out
            return {"message": {"content": "ok"}}

        with mock.patch.object(models, "LOCAL", {"ollama": "http://127.0.0.1:11434"}), \
                mock.patch.object(models, "_gpu_take", side_effect=take), \
                mock.patch.object(models, "_send", side_effect=send):
            models._turns.waited = 0.0
            models._post(url, {"model": "qwen"}, {}, 30, "key")
        self.assertEqual(len(sent), 1)
        self.assertGreaterEqual(sent[0], 0.05, "the wait the call spent is counted before it is sent")
        self.assertLess(sent[0], 5.0)


class GenGrowLeavesOutTheGpuWait(ForemanTestCase):  # T-7357: a generation row's moons_per_min takes the seconds without the GPU-turn wait
    def test_one_profile_generates_the_whole_sample_with_no_paid_side_worker(self):
        import shutil
        from sampo import louhi_scratch, moonscale
        self.fm("init")
        prof = {"name": "fixture", "slots": 1, "kind": "ollama", "base_url": "http://127.0.0.1:11434"}  # T-14154: a local one
        text = json.dumps([{"title": f"case {i}"} for i in range(8)])
        with mock.patch.object(models, "resolve", return_value=prof), \
                mock.patch.object(moonscale, "_usable", return_value=prof), \
                mock.patch.object(models, "complete", return_value={"text": text}) as local, \
                mock.patch.object(moonscale.budget, "check"), \
                mock.patch.object(moonscale.ideas, "run_child", return_value=text) as paid:
            result = louhi_scratch._gen_grow(c.find_project(self.repo), prof, 16)
            self.addCleanup(shutil.rmtree, result["scratch"].dir)
        self.assertEqual((local.call_count, paid.call_count, result["fallback"], result["added"]),
                         (2, 0, 0, 16))

    def test_incomplete_or_wrong_profile_is_an_error_before_judging_and_releases_scratch(self):
        from sampo import moonscale
        self.fm("init")
        p = c.find_project(self.repo)
        prof = {"name": "fixture", "base_url": "http://localhost", "model": "fixture"}
        for outcome in ({"added": 0, "kept": 0, "stopped": "local", "models": {}},
                        {"added": 16, "kept": 5, "stopped": "target", "models": {"stray": 2}},
                        {"added": 16, "kept": 5, "stopped": "target", "models": {}},
                        OSError("offline")):
            with self.subTest(outcome=outcome):
                funnel = mock.Mock(return_value={"kill": {"in": 0, "kept": 0}, "tier": {"in": 0, "kept": 0}})
                with mock.patch.dict(os.environ, {"MOONS_LOCAL": "original"}), \
                        mock.patch.object(moonscale, "grow", side_effect=[outcome]) as grow:
                    rows = louhi.bench_generation(p, [prof], k=16, funnel_fn=funnel,
                                                  smith_fn=lambda pr: {"seeds": 1, "closed": 1})
                    self.assertEqual(os.environ["MOONS_LOCAL"], "original")
                self.assertFalse(os.path.exists(grow.call_args.args[0].dir))
                self.assertEqual([r["errors"] for r in rows], [1, 0])
                self.assertNotIn("moons_per_min", rows[0])
                funnel.assert_not_called()

    def test_failed_scratch_setup_removes_only_the_new_benchmark_store(self):
        from sampo import louhi_scratch
        self.fm("init")
        p = c.find_project(self.repo)
        with mock.patch.object(louhi_scratch.shutil, "copy", side_effect=OSError("offline")) as copy:
            with self.assertRaises(OSError):
                louhi_scratch._scratch(p)
        self.assertFalse(os.path.exists(copy.call_args.args[1]))
        self.assertTrue(os.path.isdir(p.dir))

    def test_gen_grow_seconds_leave_out_the_gpu_turn_wait(self):
        from unittest import mock
        from sampo import louhi_scratch, moonscale
        waits = iter([0.0, 0.25])  # the GPU-turn seconds this thread waited: before the grow, after it

        def slow_grow(*a, **k):
            time.sleep(0.3)
            return {"added": 2, "kept": 1, "models": {"gpu+nothink": 1}}
        with mock.patch.object(models, "gpu_waited", side_effect=lambda: next(waits)), \
                mock.patch.object(louhi_scratch, "_scratch", return_value="/nonexistent/scratch"), \
                mock.patch.object(moonscale, "grow", side_effect=slow_grow):
            r = louhi_scratch._gen_grow(None, {"name": "gpu"}, 2)
        self.assertEqual(r["added"], 2)
        self.assertLess(r["seconds"], 0.2, f"the 0.25 s GPU-turn wait counted as grow time: {r['seconds']}")


class LouhiLoo(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_project_holdout_removes_answer_tags_for_train_and_test_without_mutating_rows(self):
        rows, truth = _pool()
        tagged = [dict(row, text=row["type"] + ": " + row["text"]) for row in rows]
        train_seen, test_seen = set(), set()

        def chooser(train, use):
            train_seen.update(r["text"] for r in train)
            def choose(text):
                test_seen.add(text)
                return ("FIX", 0.95)
            return choose

        self.loo(tagged, local=chooser)
        self.assertSetEqual(train_seen, set(truth))
        self.assertSetEqual(test_seen, set(truth))
        self.assertTrue(tagged[0]["text"].startswith("FIX: "))

    def loo(self, rows, **cons):
        return louhi.loo_models(self.p, rows=rows, contestants=cons)

    def rows(self):
        with open(os.path.join(self.p.dir, louhi.BENCH)) as f:
            return [json.loads(x) for x in f]

    def test_each_project_is_held_out_whole_and_rows_carry_coverage_and_a_wilson_bound_per_contestant(self):
        rows, truth = _pool()
        seen = []

        def make(train, use):
            seen.append(sorted({r["project"] for r in train}))  # what a held-out project's contestant trained on
            return _model(truth)(train, use)
        res = self.loo(rows, good=make)
        self.assertEqual(sorted(set(map(tuple, seen))), [("a", "b"), ("a", "c"), ("b", "c")])  # never the held-out one
        rs = [r for r in res["rows"] if r["backend"] == "good" and r["use"] == "intake-type"]
        self.assertEqual({r["project"] for r in rs} - {"pooled"}, {louhi._lake_h(x) for x in "abc"})
        pooled = {r["thr"]: r for r in rs if r["project"] == "pooled"}
        self.assertEqual(set(pooled), set(louhi.LOO_THRS))
        self.assertEqual((pooled[0.5]["n"], pooled[0.5]["coverage"], pooled[0.5]["accuracy"]), (36, 1.0, 1.0))
        self.assertAlmostEqual(pooled[0.5]["wilson_lb"], models.wilson_lower(36, 36), places=3)
        self.assertLess(pooled[0.5]["wilson_lb"], 1.0)
        self.assertEqual(pooled[0.95]["coverage"], 0.0)  # conf 0.9 abstains over 0.95
        self.assertEqual(self.rows()[-1]["arm"], "loo")  # written to the bench file

    def test_a_contestant_that_is_down_gets_no_rows_and_is_reported_down_after_three_straight_failures(self):
        # T-4111: jeff-serve was not running; its 159/159 errors were written as coverage 0, over the last real numbers
        rows, truth = _pool()
        calls = collections.Counter()

        def dead(train, use):
            def predict(text):
                calls[use] += 1
                raise models.ModelError("connection refused")
            return predict

        def flaky(train, use):  # fails on some rows only: still scored, its errors counted
            good = _model(truth)(train, use)
            return lambda text: (_ for _ in ()).throw(models.ModelError("x")) if text.endswith(" 3") else good(text)
        res = self.loo(rows, good=_model(truth), dead=dead, flaky=flaky)
        self.assertEqual(res["down"], ["dead"])
        self.assertNotIn("dead", {r["backend"] for r in res["rows"]})
        self.assertEqual(dict(calls), {"intake-type": 3})  # stops calling it for the run: no 120 s timeout per row
        fl = [r for r in res["rows"] if r["backend"] == "flaky" and r["project"] == "pooled" and r["use"] == "intake-type"]
        self.assertTrue(fl and all(r["errors"] == 3 for r in fl), fl)

    def test_default_contestants_are_unchanged_and_each_row_carries_its_abstain_rate(self):  # T-3778: the pipeline adds a column, not a contestant
        rows, truth = _pool()
        res = louhi.loo_models(self.p, rows=rows)  # no contestants given: the two baselines only
        self.assertEqual({r["backend"] for r in res["rows"]}, {"majority", "bm25"})
        self.assertNotIn("pipeline", {r["backend"] for r in res["rows"]})
        for r in res["rows"]:
            self.assertIn("abstain_rate", r)
            if r["n"]:
                self.assertAlmostEqual(r["abstain_rate"], round(1 - r["coverage"], 3), places=3, msg=r)
        res = self.loo(rows, good=_model(truth))
        top = [r for r in res["rows"] if r["backend"] == "good" and r["project"] == "pooled" and r["thr"] == 0.95]
        self.assertTrue(top and all(r["abstain_rate"] == 1.0 for r in top), top)  # conf 0.9 abstains over 0.95

    def test_majority_share_is_the_held_out_projects_own_top_class_and_a_one_project_result_says_so(self):
        # T-3071: type is 50/50 here (k=2), tier all S (k=1): the baseline is never under 1/k, never impossible for a majority class
        rows, truth = _pool()
        res = self.loo(rows, good=_model(truth))
        for r in res["rows"]:
            self.assertEqual(r["majority_share"], 0.5 if r["use"] == "intake-type" else 1.0, r)
            self.assertGreaterEqual(r["majority_share"], 1 / r["classes"])
            if r["project"] == "pooled":
                self.assertEqual(r["scope"], "3 projects")
        one = [r for r in rows if r["project"] != "c"]  # two projects: one held out at a time, still two
        self.assertEqual({r["scope"] for r in self.loo(one, good=_model(truth))["rows"] if r["project"] == "pooled"}, {"2 projects"})
        skew = [{**r, "type": "FIX"} if r["project"] == "a" else r for r in rows]  # a is all FIX: its own share is 1.0
        a = [r for r in self.loo(skew, good=_model(truth))["rows"] if r["project"] == louhi._lake_h("a") and r["use"] == "intake-type"]
        self.assertEqual({r["majority_share"] for r in a}, {1.0})
        self.assertEqual(louhi._scope(1), "one project")

    def test_a_contestant_that_wins_on_two_projects_and_loses_the_held_out_third_is_not_adopted(self):
        rows, truth = _pool(lose_on="c")
        res = self.loo(rows, mixed=_model(truth, lose_on="c"))
        a = res["adopt"]["intake-type"]
        self.assertFalse(a["adopt"], a)
        self.assertLessEqual(a["delta_lb"], 0)
        self.assertEqual(louhi.adopt_models(self.p, res["run"])["intake-type"][0], "shadow")
        self.assertFalse(models.live(self.p, "intake-type"))

    def test_a_contestant_ahead_on_every_project_is_adopted_with_the_run_cited_and_abstains_fall_back_to_the_path(self):
        rows, truth = _pool()
        res = self.loo(rows, good=_model(truth))
        a = res["adopt"]["intake-type"]
        self.assertTrue(a["adopt"] and a["delta_lb"] > 0 and a["projects"] == 3, a)
        self.assertEqual(louhi.adopt_models(self.p, res["run"])["intake-type"][0], "live")
        self.assertTrue(models.live(self.p, "intake-type"))  # the row cites the bench run: m...
        self.assertIn(res["run"], read_text(os.path.join(self.p.dir, "decisions.md")))
        path = lambda: "RESEARCH"  # noqa: E731
        self.assertEqual(models.resolve_use("intake-type", "x", lambda t: ("FIX", 0.9), path, 0.5), ("FIX", "model"))
        self.assertEqual(models.resolve_use("intake-type", "x", lambda t: ("FIX", 0.4), path, 0.5), ("RESEARCH", "path"))
        self.assertEqual(models.resolve_use("intake-type", "x", lambda t: None, path), ("RESEARCH", "path"))

    def test_one_project_the_model_loses_on_blocks_adoption_even_when_the_bootstrap_bound_is_positive(self):
        lb, ok = louhi._gate([0.3, 0.3, -0.05])
        self.assertGreater(lb, 0)  # the 5% quantile of 3 projects misses the worst one...
        self.assertFalse(ok)  # ...so the worst project's own gain must be >= 0 too
        self.assertTrue(louhi._gate([0.3, 0.3, 0.0])[1])
        self.assertFalse(louhi._gate([0.0, 0.0, 0.0])[1])  # a tie is not a win, whatever the float noise

    def test_a_confidence_of_none_falls_back_to_the_path(self):
        self.assertEqual(models.resolve_use("u", "x", lambda t: ("FIX", None), lambda: "FEATURE"), ("FEATURE", "path"))

    def test_rows_and_decision_name_the_baseline_actually_used(self):
        rows, truth = _pool()  # every row has a path
        res = self.loo(rows, good=_model(truth))
        self.assertEqual({r["baseline"] for r in res["rows"]}, {"path"})
        louhi.adopt_models(self.p, res["run"])
        self.assertIn("beat today's path", read_text(os.path.join(self.p.dir, "decisions.md")))
        nop = [{k: v for k, v in r.items() if k != "path"} for r in rows]
        res = louhi.loo_models(self.p, rows=nop, contestants={"good": _model(truth)})
        self.assertEqual({r["baseline"] for r in res["rows"]}, {"majority"})
        self.assertEqual(res["adopt"]["intake-type"]["baseline"], "majority")

    def test_under_three_projects_nothing_is_adopted(self):
        rows, truth = _pool()
        res = self.loo([r for r in rows if r["project"] != "c"], good=_model(truth))
        a = res["adopt"]["intake-type"]
        self.assertFalse(a["adopt"])
        self.assertIn("3 projects", a["why"])

    def test_the_bootstrap_is_seeded(self):
        rows, truth = _pool(lose_on="c")
        a = self.loo(rows, mixed=_model(truth, lose_on="c"))["adopt"]["intake-type"]["delta_lb"]
        self.assertEqual(self.loo(rows, mixed=_model(truth, lose_on="c"))["adopt"]["intake-type"]["delta_lb"], a)

    def test_a_live_use_whose_live_agreement_falls_under_the_floor_goes_back_to_shadow_once(self):
        rows, truth = _pool()
        louhi.adopt_models(self.p, self.loo(rows, good=_model(truth))["run"])
        self.assertTrue(models.live(self.p, "intake-type"))
        self.assertEqual(models.demote(self.p), [])  # no booked answers: nothing to judge
        # the floor is the path's accuracy on the booked rows (12/20), not on every shadow row (n=40, 36 hits)
        fake = {"intake-type": {"n": 40, "path_hits": 36, "model_n": 20, "model_hits": 8, "model_path_hits": 12}}
        orig = louhi.replay_models
        louhi.replay_models = lambda p: fake
        try:
            self.assertEqual(models.demote(self.p)[0][:3], ("intake-type", 8, 20))
            self.assertFalse(models.live(self.p, "intake-type"))
            self.assertEqual(models.demote(self.p), [])  # a second run: already shadow
        finally:
            louhi.replay_models = orig

    def test_the_flip_report_names_each_change_between_two_runs(self):
        rows, truth = _pool(lose_on="c")
        r1 = self.loo(rows, m=_model(truth, lose_on="c"))["run"]
        rows2, _ = _pool()
        r2 = louhi.loo_models(self.p, rows=rows2, contestants={"m": _model(truth)})["run"]
        text = louhi.flip_report(self.p, r1, r2)
        self.assertRegex(text, r"FLIP intake-type m: shadow -> live")
        self.assertIn("no change", louhi.flip_report(self.p, r2, r2))


def _row(run, backend, use="intake-type", gen=None, acc=0.6, n=48, err=0, ok=None, **kw):
    r = {"run": run, "at": "2026-11-04T00:00:00Z", "intake": "untagged-v1", "arm": "decision", "use": use, "backend": backend, "accuracy": acc,
         "brier": 0.2, "p50_ms": 10, "p95_ms": 20, "n": n, "errors": err, "held": n, **kw}
    if gen is not None:
        r["gen"] = gen
    if ok is not None:
        r["ok"] = ok
    return r


def _oks(hits, ids, p, flat=False, right=None):
    """{task: [hit, probability]}: the first `hits` of `ids` (or `right`) right, said with p when right and 1-p when wrong
    (every answer at p when `flat`)."""
    right = set(right if right is not None else ids[:hits])
    return {t: [int(t in right), None if p is None else p if flat or t in right else round(1 - p, 3)] for t in ids}


class AdoptReadsOwnRows(ForemanTestCase):  # T-6494: adopt_models reads the run's rows from the bench, not the caller's result
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_adopt_takes_only_the_run_id_so_a_caller_result_cannot_authorise_a_model(self):  # T-7132
        rows, truth = _pool(lose_on="c")  # the bench rows say: not adopted (the model loses on c)
        res = louhi.loo_models(self.p, rows=rows, contestants={"mixed": _model(truth, lose_on="c")})
        self.assertFalse(res["adopt"]["intake-type"]["adopt"])
        self.assertEqual(louhi.adopt_models(self.p, res["run"])["intake-type"][0], "shadow")
        self.assertFalse(models.live(self.p, "intake-type"))
        with self.assertRaises(ValueError):  # a result dict that says adopt is refused, not read
            louhi.adopt_models(self.p, {**res, "adopt": {"intake-type": {**res["adopt"]["intake-type"], "adopt": True}}})
        self.assertFalse(models.live(self.p, "intake-type"))

    def test_legacy_holdout_winner_requires_a_fresh_run_with_untagged_inputs(self):
        rows, truth = _pool()
        result = louhi.loo_models(self.p, rows=rows, contestants={"good": _model(truth)})
        self.assertTrue(result["adopt"]["intake-type"]["adopt"])
        with open(os.path.join(self.p.dir, louhi.BENCH), "w") as f:
            for row in result["rows"]:
                row.pop("intake", None)
                f.write(json.dumps(row) + "\n")
        self.assertEqual(louhi.adopt_models(self.p, result["run"])["intake-type"][0], "shadow")
        self.assertFalse(models.live(self.p, "intake-type"))

    def test_adopt_reads_its_rows_not_a_caller_result_that_says_shadow(self):
        rows, truth = _pool()  # the bench rows say: adopted
        res = louhi.loo_models(self.p, rows=rows, contestants={"good": _model(truth)})
        self.assertTrue(res["adopt"]["intake-type"]["adopt"])
        self.assertEqual(louhi.adopt_models(self.p, res["run"])["intake-type"][0], "live")
        self.assertTrue(models.live(self.p, "intake-type"))

    def test_a_recorded_winner_gets_the_next_intake_instead_of_the_first_available_model(self):
        from sampo import capclass
        rows, truth = _pool()
        res = louhi.loo_models(self.p, rows=rows, contestants={"good": _model(truth)})
        self.assertEqual(louhi.adopt_models(self.p, res["run"])["intake-type"][0], "live")
        pool = [{"name": name, "local": True, "profile": {"kind": "systemone", "name": name}}
                for name in ("other", "good")]
        with mock.patch.object(models, "systemone", return_value={"choice": "FIX", "probability": 1.0}) as ask:
            outcome = capclass.classify(self.p, "Fix an importer", tier="S", backends=pool, rows=[])
        self.assertEqual(ask.call_count, 1)
        self.assertEqual(ask.call_args.args[0]["name"], "good")
        self.assertEqual(outcome["type"]["backend"], "good")

    def test_a_new_winner_replaces_the_old_route_and_replays_cannot_rewind_it(self):
        rows, truth = _pool()
        def run(name, threshold):
            return louhi.loo_models(self.p, rows=rows, contestants={name: _model(truth, conf=0.99)},
                                    thresholds=[threshold])["run"]

        use = "intake-type"
        first, second, third = run("alpha", 0.8), run("beta", 0.8), run("beta", 0.95)
        for key, name, bar in [(first, "alpha", 0.8), (second, "beta", 0.8), (third, "beta", 0.95)]:
            self.assertEqual(louhi.adopt_models(self.p, key)[use][0], "live")
            self.assertIn(f"exam {key}: {name} at confidence >= {bar}", models.live_decision(self.p, use))
        skipped, latest = run("intermediate", 0.9), run("beta", 0.95)
        louhi.adopt_models(self.p, latest)
        with mock.patch.object(models, "_set_state") as write:
            for key in (first, third, skipped, latest):
                louhi.adopt_models(self.p, key)
        write.assert_not_called()

    def test_a_superseded_approval_cannot_undo_a_demotion(self):
        rows, truth = _pool()
        first = louhi.loo_models(self.p, rows=rows, contestants={"good": _model(truth)})["run"]
        louhi.adopt_models(self.p, first)
        models._set_state(self.p, "shadow", "intake-type", "accuracy fell")
        self.assertEqual(louhi.adopt_models(self.p, first)["intake-type"][0], "shadow")
        self.assertFalse(models.live(self.p, "intake-type"))

    def test_a_second_adopt_with_the_same_run_writes_nothing(self):  # T-7132
        rows, truth = _pool()
        run = louhi.loo_models(self.p, rows=rows, contestants={"good": _model(truth)})["run"]
        self.assertEqual(louhi.adopt_models(self.p, run)["intake-type"][0], "live")
        with mock.patch.object(models, "_set_state") as set_state:
            again = louhi.adopt_models(self.p, run)
        self.assertEqual(again["intake-type"][0], "live")
        set_state.assert_not_called()

    def test_a_corrupt_bench_line_does_not_stop_the_demotion(self):
        rows, truth = _pool()
        louhi.adopt_models(self.p, louhi.loo_models(self.p, rows=rows, contestants={"good": _model(truth)})["run"])
        self.assertTrue(models.live(self.p, "intake-type"))
        bad_rows, _ = _pool(lose_on="c")
        res = louhi.loo_models(self.p, rows=bad_rows, contestants={"mixed": _model(truth, lose_on="c")})
        with open(os.path.join(self.p.dir, louhi.BENCH), "a") as f:
            f.write('{"arm": "lo\n')  # a torn line in the bench: the rows around it still count
        self.assertEqual(louhi.adopt_models(self.p, res["run"])["intake-type"][0], "shadow")
        self.assertFalse(models.live(self.p, "intake-type"))

    def test_a_run_with_no_rows_in_the_bench_adopts_nothing_and_does_not_raise(self):  # T-6853: exam --adopt still demotes
        self.assertEqual(louhi.adopt_models(self.p, "m20261125-171500123"), {})


class BenchMigrates(ForemanTestCase):  # T-3064: the bench moved to the state dir; an old copy is carried over, once
    ROW = '{"use": "x", "n": 1}\n'

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.root_copy = os.path.join(self.p.root, c.BENCH_REL)
        self.state_copy = os.path.join(self.p.dir, c.BENCH_REL)

    def git(self, *a):
        import subprocess
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=self.repo, capture_output=True, check=True)

    def test_a_root_copy_is_copied_and_kept(self):
        os.makedirs(os.path.dirname(self.root_copy), exist_ok=True)
        with open(self.root_copy, "w") as f:
            f.write(self.ROW)
        self.assertEqual(c.bench_path(self.p), self.state_copy)
        self.assertEqual(read_text(self.state_copy), self.ROW)
        self.assertTrue(os.path.exists(self.root_copy))

    def test_a_copy_deleted_in_history_is_restored_from_the_commit_before(self):
        os.makedirs(os.path.dirname(self.root_copy), exist_ok=True)
        with open(self.root_copy, "w") as f:
            f.write(self.ROW)
        self.git("add", "-f", c.BENCH_REL)
        self.git("commit", "-qm", "add bench")
        self.git("rm", "-q", c.BENCH_REL)
        self.git("commit", "-qm", "drop bench")
        self.assertFalse(os.path.exists(self.root_copy))
        c.bench_path(self.p)
        self.assertEqual(read_text(self.state_copy), self.ROW)

    def test_neither_gives_an_empty_read_and_an_existing_state_copy_is_never_overwritten(self):
        self.assertFalse(os.path.exists(c.bench_path(self.p)))
        self.assertEqual(louhi.bench_show(self.p).count('"use"'), 0)
        os.makedirs(os.path.dirname(self.state_copy), exist_ok=True)
        with open(self.state_copy, "w") as f:
            f.write("mine\n")
        os.makedirs(os.path.dirname(self.root_copy), exist_ok=True)
        with open(self.root_copy, "w") as f:
            f.write(self.ROW)
        c.bench_path(self.p)
        self.assertEqual(read_text(self.state_copy), "mine\n")


class ModelBenchVisible(ForemanTestCase):  # T-3093: the Models section, the per-generation rerun, the promotion rule
    IDS = [f"T-{i:04d}" for i in range(1, 261)]

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def write(self, rows, frozen=None):
        path = os.path.join(self.p.dir, louhi.BENCH)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
        if frozen:
            os.makedirs(os.path.join(self.p.root, os.path.dirname(louhi.FROZEN)), exist_ok=True)
            with open(os.path.join(self.p.root, louhi.FROZEN), "w") as f:
                json.dump({"gen": 4, "ids": frozen}, f)

    def runs(self, model_hits=150, path_hits=100, maj_hits=90, run="m20261104-000000001", gen=5, ids=None, p=0.8, flat=False,
             right=None):
        ids = ids or self.IDS[:200]
        return [_row(run, "orchestrator", gen=gen, n=len(ids), acc=path_hits / len(ids), ok=_oks(path_hits, ids, None)),
                _row(run, "majority", gen=gen, n=len(ids), acc=maj_hits / len(ids), ok=_oks(maj_hits, ids, None), ceiling=0.9),
                _row(run, "kev", gen=gen, n=len(ids), acc=model_hits / len(ids), ok=_oks(model_hits, ids, p, flat, right))]

    def decisions(self):
        return read_text(os.path.join(self.p.dir, "decisions.md")) if os.path.exists(os.path.join(self.p.dir, "decisions.md")) else ""

    def test_the_section_keeps_the_last_complete_run_and_says_stale_since(self):
        rows = [_row("r1", "kev", gen=4, acc=0.7), _row("r1", "majority", gen=4, acc=0.5), _row("r1", "orchestrator", gen=4, acc=0.6),
                _row("r1", "d3", gen=4, acc=0.45),
                _row("r2", "kev", gen=5, acc=None, n=0, err=48),  # a failed run
                _row("r2", "d3", gen=5, acc=0.4, n=20, err=3)]  # a partial run
        v = louhi.models_view(rows)["uses"]["intake-type"]
        by = {b["backend"]: b for b in v["backends"]}
        self.assertEqual((by["kev"]["accuracy"], by["kev"]["run"], by["kev"]["stale_since"]), (0.7, "r1", "gen 5"))
        self.assertEqual(by["kev"]["p95_ms"], 20)
        self.assertEqual(by["d3"]["accuracy"], 0.45, "the partial run never replaces the complete one")
        self.assertEqual((v["path"]["accuracy"], v["majority"]["accuracy"]), (0.6, 0.5))
        skip = {"run": "r3", "at": "x", "arm": "skipped", "use": "*", "backend": "*", "why": "busy", "gen": 6}
        by = {b["backend"]: b for b in louhi.models_view(rows[:4] + [skip])["uses"]["intake-type"]["backends"]}
        self.assertEqual(by["kev"]["stale_since"], "gen 6", "a skipped run marks every backend stale")
        by = {b["backend"]: b for b in louhi.models_view(rows[:4])["uses"]["intake-type"]["backends"]}
        self.assertIsNone(by["kev"]["stale_since"])
        self.assertEqual(louhi.models_view([])["uses"], {})

    def test_two_served_models_on_one_backend_are_two_tallies_and_an_unstamped_row_is_unknown(self):  # T-14159
        rows = [_row("r1", "kev", gen=4, acc=0.9, model="qwen-a"), _row("r1", "kev", gen=4, acc=0.2, model="qwen-b"),
                _row("r1", "kev", gen=4, acc=0.5), _row("r1", "majority", gen=4, acc=0.5),
                _row("r1", "orchestrator", gen=4, acc=0.6)]
        v = louhi.models_view(rows)["uses"]["intake-type"]
        by = {(b["model"], b["accuracy"]) for b in v["backends"] if b["backend"] == "kev"}
        self.assertEqual(by, {("qwen-a", 0.9), ("qwen-b", 0.2), ("unknown", 0.5)}, v["backends"])
        self.assertEqual(v["path"]["accuracy"], 0.6, "the baselines still come from the run")
        later = [_row("r2", "kev", gen=5, acc=None, n=0, err=48, model="qwen-b")]  # qwen-b's failed run stales only qwen-b
        stale = {b["model"]: b["stale_since"] for b in louhi.models_view(rows + later)["uses"]["intake-type"]["backends"]
                 if b["backend"] == "kev"}
        self.assertEqual(stale, {"qwen-a": None, "qwen-b": "gen 5", "unknown": None})

    def test_a_backend_goes_live_only_on_200_frozen_rows_beating_both_baselines_by_5_points(self):
        ids = self.IDS[:200]
        rows = self.runs()
        base = {"path": rows[0], "majority": rows[1]}
        v = louhi.promote_verdict(rows[2], base, ids)
        self.assertTrue(v["pass"], v)
        self.assertLess(v["p_path"], 0.05)
        self.assertFalse(louhi.promote_verdict(self.runs(model_hits=104)[2], base, ids)["pass"], "4 points over the path")
        short = louhi.promote_verdict(rows[2], base, ids[:199])
        self.assertFalse(short["pass"])
        self.assertIn("199", short["why"])
        loud = louhi.promote_verdict(self.runs(p=0.99, flat=True)[2], base, ids)
        self.assertFalse(loud["pass"], "no sense of which answers are right: Brier worse than a flat guess")
        self.assertIn("Brier", loud["why"])
        # 5 points over the path (110 v 100 right) by winning 60 tasks and losing 50: not significant
        noisy = louhi.promote_verdict(self.runs(right=ids[50:160])[2], base, ids)
        self.assertFalse(noisy["pass"])
        self.assertGreaterEqual(noisy["p_path"], 0.05)
        self.assertEqual(noisy["gain_path"], 0.05)
        wide = {t: [0, 0.8] for t in self.IDS[200:]}  # rows closed since are rolling only
        r = dict(rows[2], ok={**rows[2]["ok"], **wide})
        self.assertEqual(louhi.promote_verdict(r, base, ids), v)

    def test_unmarked_or_mixed_intake_promotions_keep_history_but_cannot_choose_a_route(self):
        for missing in (0, 1, 2):
            rows = self.runs()
            rows[missing].pop("intake", None)
            self.write(rows, frozen={"intake-type": self.IDS[:200]})
            view = louhi.models_view(rows, {"intake-type": self.IDS[:200]}, self.p)
            best = view["uses"]["intake-type"]["backends"][0]
            self.assertEqual(best["accuracy"], 0.75)
            self.assertFalse(best["verdict"]["judgeable"])
            self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "shadow")
            self.assertFalse(models.live(self.p, "intake-type"))

    def test_the_rule_writes_a_decision_row_citing_the_run_and_demotes_on_a_later_fall(self):
        from sampo import models
        ids = self.IDS[:200]
        self.write(self.runs(), frozen={"intake-type": ids})
        self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "live")
        self.assertTrue(models.live(self.p, "intake-type"))
        text = self.decisions()
        self.assertIn("m20261104-000000001", text)
        self.assertIn("backend kev", text)
        self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "live")
        self.assertEqual(self.decisions(), text, "a second call writes nothing")
        later = self.runs(model_hits=101, run="m20261105-000000001", gen=6)
        self.write(self.runs() + later, frozen={"intake-type": ids})
        self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "shadow")
        self.assertFalse(models.live(self.p, "intake-type"))
        self.assertIn("m20261105-000000001", self.decisions())

    def test_a_later_run_too_thin_to_judge_leaves_a_live_backend_alone(self):
        from sampo import models
        ids = self.IDS[:200]
        self.write(self.runs(), frozen={"intake-type": ids})
        louhi.apply_promotion(self.p)
        thin = self.runs(model_hits=10, run="m20261105-000000001", gen=6, ids=ids[:50])
        self.write(self.runs() + thin, frozen={"intake-type": ids})
        louhi.apply_promotion(self.p)
        self.assertTrue(models.live(self.p, "intake-type"))

    def test_no_frozen_set_no_promotion(self):
        from sampo import models
        self.write(self.runs())
        louhi.apply_promotion(self.p)
        self.assertFalse(models.live(self.p, "intake-type"))

    def test_a_held_moons_store_does_not_stop_a_bench_round(self):  # T-3487: a grow --keep holds the moons store for days
        from sampo import moonscale, rune
        os.makedirs(os.path.join(rune.home(self.p), "gen-4"))
        import threading  # the store lock is re-entrant per thread: the grow holds it from its own thread
        held, done = threading.Event(), threading.Event()

        def grow():
            with moonscale.store_lock(self.p):
                held.set()
                done.wait(30)
        t = threading.Thread(target=grow)
        t.start()
        held.wait(30)
        try:
            res = louhi.bench_night(self.p, decision=[], embedders=[])
        finally:
            done.set()
            t.join()
        self.assertNotIn("skipped", res)
        rows = [json.loads(x) for x in read_text(os.path.join(self.p.dir, louhi.BENCH)).splitlines()]
        self.assertTrue(rows and all(r["arm"] != "skipped" for r in rows), "the round ran beside the grow")

    def test_a_busy_exam_lock_is_a_skipped_row_and_the_generation_stays_due(self):
        from sampo import rune
        os.makedirs(os.path.join(rune.home(self.p), "gen-4"))
        self.assertEqual(louhi.current_gen(self.p), 4)
        self.assertTrue(louhi.bench_due(self.p))
        with louhi._exam_lock(self.p):  # another bench run holds it (flock is per open file, so this thread is refused too)
            res = louhi.bench_night(self.p, decision=[], embedders=[])
        self.assertIn("another bench run", res["skipped"])
        rows = [json.loads(x) for x in read_text(os.path.join(self.p.dir, louhi.BENCH)).splitlines()]
        self.assertEqual([(r["arm"], r["gen"]) for r in rows], [("skipped", 4)])
        self.assertTrue(louhi.bench_due(self.p), "a skip leaves the generation due")
        self.assertEqual(louhi.models_view(rows)["uses"], {})
        self.assertNotIn("skipped", louhi.bench_show(self.p).lower().replace("no model bench", ""))

    def test_the_exam_lock_names_its_holder_and_is_free_again_after_release(self):  # T-3487: the deadline and the pid
        with louhi._exam_lock(self.p):
            with self.assertRaises(louhi.ExamBusy) as e:
                with louhi._exam_lock(self.p, wait=0.1):
                    pass
            self.assertIn(f"pid {os.getpid()}", str(e.exception))
        with louhi._exam_lock(self.p, wait=0.1):
            pass

    def test_a_rerun_stamps_its_gen_and_per_task_hits_and_pins_the_frozen_set_once(self):
        from unittest import mock

        from sampo import rune
        for i in range(12):
            title, typ, tier = TASKS[i % 2]
            b = c.find_brief(self.p, json.loads(self.fm("capture", title % i, "--json").stdout)["id"])
            b.meta.update(type=typ, tier=tier, status="done")
            c.save_brief(self.p, b)
        for t in c.load_briefs(self.p):  # T-5377: only tasks the rules path saw (a shadow row) are pinned, and enough of them
            for use in louhi.BENCH_USES:
                if louhi.holdout(t.id):
                    models.shadow(self.p, use, "x", "FIX", task=t.id)
        patch = mock.patch.object(louhi, "PROMOTE_MIN", 2)
        patch.start()
        self.addCleanup(patch.stop)
        os.makedirs(os.path.join(rune.home(self.p), "gen-3"))
        srv = Server("FIX")
        self.addCleanup(srv.close)
        prof = srv.profile("kev", "systemone")
        res = louhi.bench_night(self.p, decision=[prof], embedders=[])
        self.assertFalse(os.path.exists(os.path.join(self.p.root, louhi.FROZEN)), "nothing is pinned before gen 4")
        os.makedirs(os.path.join(rune.home(self.p), "gen-4"))
        res = louhi.bench_night(self.p, decision=[prof], embedders=[])
        self.assertNotIn("skipped", res)
        kev = next(r for r in res["rows"] if r["backend"] == "kev" and r["use"] == "intake-type")
        self.assertEqual(kev["gen"], 4)
        self.assertEqual(len(kev["ok"]), kev["n"])
        self.assertTrue(all(len(v) == 2 for v in kev["ok"].values()))
        fz = json.loads(read_text(os.path.join(self.p.root, louhi.FROZEN)))
        self.assertEqual(fz["gen"], 4)
        self.assertEqual(sorted(fz["ids"]["intake-type"]), sorted(kev["ok"]))
        maj = next(r for r in res["rows"] if r["backend"] == "majority" and r["use"] == "intake-type")
        self.assertEqual(maj["ceiling"], 1.0)
        self.assertFalse(louhi.bench_due(self.p), "this generation has its run")
        os.makedirs(os.path.join(rune.home(self.p), "gen-5"))
        self.assertTrue(louhi.bench_due(self.p))
        self.fm("capture", "a new held out thing 99")
        louhi.bench_night(self.p, decision=[], embedders=[])
        self.assertEqual(json.loads(read_text(os.path.join(self.p.root, louhi.FROZEN))), fz, "pinned once, never rewritten")

    def test_a_backend_that_keeps_failing_is_cut_and_the_rest_count_as_errors(self):
        from unittest import mock
        rows = [("T-%d" % i, "text", "FIX", None) for i in range(10)]
        with mock.patch.object(models, "systemone", side_effect=models.ModelError("down")) as m:
            got = louhi._bench_decide({"name": "x"}, rows, "intake-type", 1)
        self.assertEqual((m.call_count, got["errors"], got["n"]), (louhi.BENCH_GIVE_UP, 10, 0))

    def test_the_noise_ceiling_is_the_share_of_tasks_never_re_tiered(self):
        for t in ("T-1", "T-2"):
            c.log_event(self.p, "task_set", task=t, data={"changes": {"tier": "M"}})
        c.log_event(self.p, "task_set", task="T-3", data={"changes": {"cost_cap": "5"}})
        self.assertEqual(louhi.noise_ceiling(self.p, "intake-tier", ["T-1", "T-2", "T-3", "T-4"]), 0.5)
        self.assertEqual(louhi.noise_ceiling(self.p, "intake-type", ["T-1"]), 1.0)
        self.assertIsNone(louhi.noise_ceiling(self.p, "intake-tier", []))


class BenchAudit(ForemanTestCase):
    """T-5377 (the T-2886 audit): the frozen set the rules path can score, Jeff and SelfJev never scored on what they
    trained on, a cut or killed run that keeps its rows, and the timeout every row records."""

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        _closed_examples(self.p, 36, shadow=False)
        self.held = sorted(b.id for b in c.load_briefs(self.p) if louhi.holdout(b.id))
        self.assertGreaterEqual(len(self.held), 7)
        with open(os.path.join(self.p.dir, models.SHADOW), "w"):  # each test says which ones the path saw
            pass
        self.srv = Server("FIX")
        self.addCleanup(self.srv.close)

    def seen(self, tasks, uses=louhi.BENCH_USES):
        for t in tasks:
            for use in uses:
                models.shadow(self.p, use, "x", "FIX", task=t)

    def patch(self, **kw):
        from unittest import mock
        for k, v in kw.items():
            m = mock.patch.object(louhi, k, v)
            m.start()
            self.addCleanup(m.stop)

    def gen_dir(self, n=4):
        from sampo import rune
        os.makedirs(os.path.join(rune.home(self.p), f"gen-{n}"))

    def bench_rows(self):
        with open(os.path.join(self.p.dir, louhi.BENCH)) as f:
            return [json.loads(x) for x in f]

    def jeff(self):
        from sampo import jeffexport
        return dict(self.srv.profile(jeffexport.PROFILE, "systemone"), model=jeffexport.NAME)

    def holds_out(self, holdout):
        from sampo import jeffexport
        path = os.path.join(self.p.dir, jeffexport.META)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump({"holdout": holdout}, f)

    # ---- criterion 1: a frozen set the rules path can score
    def test_the_frozen_set_is_pinned_from_tasks_with_a_shadow_row_once_enough_have_one(self):
        self.gen_dir()
        want = self.held[-5:]
        self.seen(want[:4], ("intake-type",))
        self.patch(PROMOTE_MIN=5)
        self.assertIsNone(louhi.freeze_set(self.p), "4 shadowed tasks of the 5 needed: wait")
        self.assertFalse(os.path.exists(os.path.join(self.p.root, louhi.FROZEN)))
        self.seen(want[4:], ("intake-type",))
        ids = louhi.freeze_set(self.p)
        self.assertEqual(sorted(ids["intake-type"]), want, "the unshadowed held-out tasks are left out")
        self.assertNotIn("intake-tier", ids, "a use with no shadow rows is not pinned yet")
        self.seen(want, ("intake-tier",))
        louhi.freeze_set(self.p)
        fz = louhi.frozen_ids(self.p)
        self.assertEqual((sorted(fz["intake-type"]), sorted(fz["intake-tier"])), (want, want))
        self.seen(self.held, ("intake-type",))
        louhi.freeze_set(self.p)
        self.assertEqual(sorted(louhi.frozen_ids(self.p)["intake-type"]), want, "a use is pinned once")

    def test_a_set_pinned_before_the_shadow_rows_existed_is_pinned_again_and_a_judgeable_one_is_left(self):
        self.gen_dir()
        want = self.held[-5:]
        self.seen(want)
        self.patch(PROMOTE_MIN=5)
        path = os.path.join(self.p.root, louhi.FROZEN)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:  # the old pin: ids the path never scored (and tier's, which it did)
            json.dump({"gen": 4, "ids": {"intake-type": self.held[:5], "intake-tier": want}}, f)
        louhi.freeze_set(self.p)
        fz = louhi.frozen_ids(self.p)
        self.assertEqual((sorted(fz["intake-type"]), sorted(fz["intake-tier"])), (want, want))

    def test_a_pinned_set_over_the_cap_is_a_seeded_hash_sample_not_the_oldest_ids(self):
        self.gen_dir()
        self.seen(self.held)
        self.patch(PROMOTE_MIN=2, FROZEN_MAX=3)
        got = louhi.freeze_set(self.p)["intake-type"]
        rank = lambda t: louhi._frozen_rank("intake-type", t)  # noqa: E731
        self.assertEqual(sorted(got), sorted(sorted(self.held, key=rank)[:3]))
        self.assertEqual(louhi._frozen_rank("intake-type", self.held[0]), rank(self.held[0]), "seeded: the same every time")

    def test_the_frozen_file_is_written_whole_or_not_at_all(self):
        from unittest import mock
        self.gen_dir()
        self.seen(self.held)
        self.patch(PROMOTE_MIN=2)
        with mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as w:
            louhi.freeze_set(self.p)
        self.assertEqual([os.path.basename(x.args[0]) for x in w.call_args_list], ["frozen.json"])

    def test_a_run_over_the_pinned_set_is_judgeable_where_the_rules_path_saw_only_some_of_the_tasks(self):
        self.gen_dir()
        seen = self.held[-5:]  # the first held-out ids sorted (what the old pin took) hold only some of them
        self.seen(seen)
        self.patch(PROMOTE_MIN=5, FROZEN_MAX=len(self.held) - 2)
        louhi.bench_night(self.p, decision=[self.srv.profile("kev", "systemone")], embedders=[])
        view = louhi.models_view(louhi._bench_rows(self.p), louhi.frozen_ids(self.p))["uses"]["intake-type"]
        verdict = view["backends"][0]["verdict"]
        self.assertTrue(verdict["judgeable"], verdict)
        self.assertEqual(verdict["n"], 5)

    # ---- criterion 2: Jeff and SelfJev only where they did not train
    def test_jeff_and_selfjev_are_skipped_in_the_decision_arm_where_they_trained(self):
        self.srv.states.clear()
        kev, jeff = self.srv.profile("kev", "systemone"), self.jeff()
        selfjev = dict(self.srv.profile("typesafe", "systemone"), model="selfjev-4b")
        louhi.bench_models(self.p, decision=[kev, jeff, selfjev], embedders=[])
        rows = self.bench_rows()
        scored = {r["backend"] for r in rows if r["arm"] == "decision"}
        self.assertIn("kev", scored)
        self.assertFalse(scored & {jeff["name"], "typesafe"}, "no row for a backend that saw these tasks")
        skips = {r["backend"]: r for r in rows if r["arm"] == "skipped"}
        self.assertEqual(sorted(skips), ["jeff-sampo-decide", "typesafe"])
        for r in skips.values():
            self.assertIn("trained on this project", r["why"])
            self.assertEqual(r["cut"], [r["backend"]])
        by = {b["backend"]: b for b in louhi.models_view(rows)["uses"]["intake-type"]["backends"]}
        self.assertIsNone(by["kev"]["stale_since"], "a skipped Jeff does not make kev stale")

    def test_a_generation_whose_only_backends_trained_here_is_not_due_every_night(self):  # T-5531
        self.gen_dir()
        louhi.bench_models(self.p, decision=[self.jeff()], embedders=[])
        self.assertFalse([r for r in self.bench_rows() if r["arm"] == "decision" and r["backend"] not in louhi.BASELINES])
        self.assertFalse(louhi.bench_due(self.p), "nothing is left to ask this generation")

    def test_jeff_is_scored_on_the_project_its_adapter_held_out(self):
        from sampo import lake
        self.holds_out(lake._h(os.path.realpath(self.p.root)))
        louhi.bench_models(self.p, decision=[self.jeff()], embedders=[])
        self.assertIn("jeff-sampo-decide", {r["backend"] for r in self.bench_rows() if r["arm"] == "decision"})
        self.assertFalse([r for r in self.bench_rows() if r["arm"] == "skipped"])

    def test_a_tagged_or_renamed_jeff_model_is_still_taken_as_trained(self):
        from sampo import jeffexport
        for prof in ({"name": "jeff-sampo-decide", "model": f"{jeffexport.NAME}:latest"},
                     {"name": "renamed", "model": f"{jeffexport.NAME}:latest"},
                     {"name": f"x-{jeffexport.NAME}", "model": None},
                     {"name": "typesafe", "model": None}):
            self.assertTrue(louhi._trained_on(self.p, prof), prof)
        self.assertIsNone(louhi._trained_on(self.p, {"name": "kev", "model": "other"}))

    def test_a_sensitive_project_is_one_the_lake_never_read_so_jeff_is_scored(self):
        meta = c.read_meta(self.p)
        meta["sensitive"] = True
        c.write_meta(self.p, meta)
        louhi.bench_models(self.p, decision=[self.jeff()], embedders=[])
        self.assertIn("jeff-sampo-decide", {r["backend"] for r in self.bench_rows() if r["arm"] == "decision"})

    def test_promote_verdict_refuses_a_backend_that_trained_on_the_project_and_the_rule_never_promotes_it(self):
        from sampo import jeffexport, lake
        ids = [f"T-{i:04d}" for i in range(1, 201)]
        name = jeffexport.PROFILE
        rows = [_row("m1", "orchestrator", gen=5, n=200, acc=0.5, ok=_oks(100, ids, None)),
                _row("m1", "majority", gen=5, n=200, acc=0.45, ok=_oks(90, ids, None), ceiling=0.9),
                _row("m1", name, gen=5, n=200, acc=0.75, ok=_oks(150, ids, 0.8))]
        base = {"path": rows[0], "majority": rows[1]}
        self.assertTrue(louhi.promote_verdict(rows[2], base, ids)["pass"], "without the project: the old verdict")
        v = louhi.promote_verdict(rows[2], base, ids, p=self.p)
        self.assertEqual((v["pass"], v["judgeable"]), (False, False))
        self.assertIn("trained on this project", v["why"])
        self.assertTrue(louhi.promote_verdict(dict(rows[2], backend="kev"), base, ids, p=self.p)["pass"])
        self.holds_out(lake._h(os.path.realpath(self.p.root)))
        self.assertTrue(louhi.promote_verdict(rows[2], base, ids, p=self.p)["pass"], "its own holdout: a fair test")
        self.holds_out("someotherproj")
        path = os.path.join(self.p.dir, louhi.BENCH)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
        os.makedirs(os.path.join(self.p.root, os.path.dirname(louhi.FROZEN)), exist_ok=True)
        with open(os.path.join(self.p.root, louhi.FROZEN), "w") as f:
            json.dump({"gen": 4, "ids": {"intake-type": ids}}, f)
        self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "shadow")
        self.assertFalse(models.live(self.p, "intake-type"))

    # ---- criterion 3: rows kept on a kill or a cut
    def test_each_backends_rows_are_on_disk_before_the_next_backend_starts(self):
        from unittest import mock
        kev, nomic = self.srv.profile("kev", "systemone"), self.srv.profile("nomic", "openai")
        seen = {}

        def killed(*a, **k):
            seen["rows"] = [(r["backend"], r["use"]) for r in self.bench_rows()]
            raise RuntimeError("the night's kill")
        with mock.patch.object(louhi, "_bench_embed", side_effect=killed):
            with self.assertRaises(RuntimeError):
                louhi.bench_models(self.p, decision=[kev], embedders=[nomic])
        self.assertIn(("kev", "intake-type"), seen["rows"])
        self.assertIn(("kev", "intake-tier"), seen["rows"])
        self.assertEqual(sorted(set(self.bench_rows()[i]["backend"] for i in range(len(self.bench_rows())))),
                         ["kev", "majority", "orchestrator"], "what finished stays after the kill")

    def test_a_deadline_hit_inside_a_backend_cuts_it_and_the_rest_and_names_them_in_a_skipped_row(self):
        from unittest import mock
        self.gen_dir()
        real = louhi._bench_decide

        def decide(prof, *a, **k):
            if prof["name"] == "zslow":
                raise louhi.BenchCut("deadline")
            return real(prof, *a, **k)
        profs = [self.srv.profile("kev", "systemone"), self.srv.profile("zslow", "systemone")]
        with mock.patch.object(louhi, "_bench_decide", side_effect=decide):
            res = louhi.bench_night(self.p, decision=profs, embedders=[self.srv.profile("nomic", "openai")])
        self.assertNotIn("skipped", res, "a cut is not the busy lock's skip")
        self.assertEqual(res["cut"], ["zslow", "retrieval:nomic"])
        rows = self.bench_rows()
        self.assertEqual({r["backend"] for r in rows if r["arm"] == "decision"}, {"kev", "majority", "orchestrator"})
        self.assertIn("nomic", {r["backend"] for r in rows if r["arm"] == "embedding"})
        skip = [r for r in rows if r["arm"] == "skipped"]
        self.assertEqual(len(skip), 1)
        self.assertEqual((skip[0]["cut"], skip[0]["gen"], skip[0]["run"]), (["zslow", "retrieval:nomic"], 4, res["run"]))
        self.assertIn("zslow", skip[0]["why"])
        by = {b["backend"]: b for b in louhi.models_view(rows)["uses"]["intake-type"]["backends"]}
        self.assertIsNone(by["kev"]["stale_since"], "kev finished this run: the cut does not make it stale")

    def test_a_deadline_already_past_asks_no_backend_and_keeps_the_baselines(self):
        self.gen_dir()
        self.srv.states.clear()
        profs = [self.srv.profile("kev", "systemone")]
        res = louhi.bench_night(self.p, decision=profs, embedders=[self.srv.profile("nomic", "openai")], limit=0)
        self.assertEqual(res["cut"], ["kev", "nomic", "retrieval:nomic"])
        self.assertEqual(self.srv.states, [], "no ask after the deadline")
        rows = self.bench_rows()
        self.assertEqual({r["backend"] for r in rows if r["arm"] == "decision"}, {"majority", "orchestrator"})
        self.assertEqual({r["backend"] for r in rows if r["arm"] == "retrieval"}, {"bm25"}, "BM25 asks no backend: it runs")
        self.assertFalse([r for r in rows if r["arm"] == "embedding"])
        self.assertEqual(rows[-1]["arm"], "skipped")
        self.assertTrue(louhi.bench_due(self.p), "nothing reached a backend: the generation stays due")

    def test_a_cut_backend_keeps_the_generation_due_and_runs_first_next_night(self):
        from unittest import mock
        self.gen_dir()
        real = louhi._bench_decide
        asked = []

        def decide(prof, *a, **k):
            asked.append(prof["name"])
            if prof["name"] == "kev" and not self.srv.busy_ok:
                raise louhi.BenchCut("deadline")
            return real(prof, *a, **k)
        self.srv.busy_ok = False
        profs = [self.srv.profile("kev", "systemone"), self.srv.profile("zfast", "systemone")]
        with mock.patch.object(louhi, "_bench_decide", side_effect=decide):
            louhi.bench_night(self.p, decision=profs, embedders=[])
            self.assertTrue(louhi.bench_due(self.p), "kev was cut and has no row: not done for the generation")
            asked.clear()
            self.srv.busy_ok = True
            louhi.bench_night(self.p, decision=list(reversed(profs)), embedders=[])
        self.assertEqual(asked[0], "kev", "the cut backend goes first, whatever the sort says")
        self.assertFalse(louhi.bench_due(self.p), "every backend has its row this generation")

    def test_a_backend_cut_twice_in_a_generation_is_skipped_with_its_reason_and_the_rest_still_run(self):  # T-13903
        from unittest import mock
        self.gen_dir()
        real = louhi._bench_decide
        asked = []

        def decide(prof, *a, **k):
            asked.append(prof["name"])
            if prof["name"] == "kev":
                raise louhi.BenchCut("deadline")
            return real(prof, *a, **k)
        self.srv.busy_ok = False
        profs = [self.srv.profile("kev", "systemone"), self.srv.profile("zfast", "systemone")]
        with mock.patch.object(louhi, "_bench_decide", side_effect=decide):
            louhi.bench_night(self.p, decision=profs, embedders=[])
            louhi.bench_night(self.p, decision=profs, embedders=[])
            asked.clear()
            louhi.bench_night(self.p, decision=profs, embedders=[])
            asked.clear()
            louhi.bench_night(self.p, decision=profs, embedders=[])  # after the run that wrote kev's skipped row (T-13903 review)
        self.assertNotIn("kev", asked, "a backend cut twice is not begun a third time, nor after its skipped row")
        self.assertIn("zfast", asked, "the other backends still run")
        skip = [r for r in self.bench_rows() if r["arm"] == "skipped" and r["backend"] == "kev"]
        self.assertTrue(skip, "each run that skips kev records the skip with its reason")  # one per run that skipped it
        self.assertIn("two runs", skip[-1]["why"])
        self.assertFalse(louhi.bench_due(self.p), "kev has its skipped row and zfast its run: the generation is done")

    def test_the_night_deadline_is_under_the_nights_own_job_timeout(self):
        from sampo import night
        self.assertLess(louhi.BENCH_DEADLINE, night.JOB_TIMEOUT)

    # ---- criterion 4: the timeout is recorded
    def test_decision_and_embedding_rows_record_the_timeout_they_asked_with(self):
        louhi.bench_models(self.p, decision=[self.srv.profile("kev", "systemone")], embedders=[self.srv.profile("nomic", "openai")])
        mine = [r for r in self.bench_rows() if r["backend"] in ("kev", "nomic")]
        self.assertEqual(len(mine), 3)
        self.assertEqual({r["timeout"] for r in mine}, {120}, "a loopback backend's timeout")
        view = louhi.models_view(self.bench_rows())["uses"]["intake-type"]["backends"]
        self.assertEqual(next(b for b in view if b["backend"] == "kev")["timeout"], 120)

    def test_a_down_embedder_still_records_its_timeout(self):
        from unittest import mock
        with mock.patch.object(models, "embed", side_effect=models.ModelError("down")):
            got = louhi._bench_embed({"name": "x"}, [("T-1", "a title", "text")], 77)
        self.assertEqual((got["n"], got["timeout"]), (0, 77))

    def test_generation_rows_record_the_seed_timeout_their_profile_ran_with(self):
        grow = lambda pr, n: {"added": 2, "kept": 1, "seconds": 6.0, "scratch": None}  # noqa: E731
        funnel = lambda pr, s: {"kill": {"in": 1, "kept": 1}, "tier": {"in": 1, "kept": 1}}  # noqa: E731
        smith = lambda pr: {"closed": 1, "seeds": 2}  # noqa: E731
        slow = dict(self.srv.profile("gen", "openai"), seed_timeout=900)
        plain = self.srv.profile("gen2", "openai")
        rows = louhi.bench_generation(self.p, [slow, plain], grow_fn=grow, funnel_fn=funnel, smith_fn=smith)
        self.assertEqual({(r["backend"], r["use"]): r["seed_timeout"] for r in rows},
                         {("gen", "moons-yield"): 900, ("gen", "smith-seeds"): 900, ("gen2", "moons-yield"): 600,
                          ("gen2", "smith-seeds"): 600})

    # ---- the LOWs
    def test_a_backend_demoted_after_a_run_is_not_promoted_again_from_that_run(self):
        ids = [f"T-{i:04d}" for i in range(1, 201)]
        run = lambda r, hits, gen: [_row(r, "orchestrator", gen=gen, n=200, acc=0.5, ok=_oks(100, ids, None)),  # noqa: E731
                                    _row(r, "majority", gen=gen, n=200, acc=0.45, ok=_oks(90, ids, None), ceiling=0.9),
                                    _row(r, "kev", gen=gen, n=200, acc=hits / 200, ok=_oks(hits, ids, 0.8))]
        path = os.path.join(self.p.dir, louhi.BENCH)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in run("m20261104-000000001", 150, 5))
        os.makedirs(os.path.join(self.p.root, os.path.dirname(louhi.FROZEN)), exist_ok=True)
        with open(os.path.join(self.p.root, louhi.FROZEN), "w") as f:
            json.dump({"gen": 4, "ids": {"intake-type": ids}}, f)
        self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "live")
        models._set_state(self.p, "shadow", "intake-type", "live agreement 0.4 under the floor 0.6")  # models.demote's row
        self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "shadow", "the run that promoted it cannot again")
        self.assertFalse(models.live(self.p, "intake-type"))
        with open(path, "a") as f:
            f.writelines(json.dumps(r) + "\n" for r in run("m20261105-000000001", 152, 6))
        self.assertEqual(louhi.apply_promotion(self.p)["intake-type"][0], "live", "a newer run that passes may")
