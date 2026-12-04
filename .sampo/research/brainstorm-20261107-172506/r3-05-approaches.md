# Brainstorm — lens: approaches

- **Generate under the steers, not critique after** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: the user's complaint is that Sampo improves only after a named miss. Most ideas so far check output after it is written. This approach retrieves the nearest stored steers at plan and generation time and puts them in the prompt as constraints. A cheap local "applies here?" filter drops irrelevant steers first. Trade-off: it prevents the miss instead of catching it, but it spends prompt tokens and can over-constrain. The critic-after approach is the fallback for steers that don't fit in a prompt.
  Done when: replaying 20 past UI and brief misses with the matching steer in context cuts the repeat-miss rate against the no-steer arm, and the bench prints both arms.

- **Reuse the existing store: FTS5 plus sqlite-vec in one file** — FEATURE — value 4 — effort M — risk low — category: retrieval
  Why: recall already has an FTS5 bm25 path, and vectors sit in a loose `vectors.jsonl`. Keeping lexical and vector in one SQLite file means one transactional index and no new service. Trade-off: it depends on the extension being loadable, which I'm assuming and haven't checked. Without it, fall back to a pure-Python cosine scan, which is fine up to roughly 50k rows.
  Done when: one `lookup(corpus, q)` returns the fused ranking from a single `.db`, and with the extension removed it returns the same top-10 through the fallback.

- **Do less first: reciprocal-rank fusion, no reranker** — FEATURE — value 4 — effort S — risk low — category: retrieval
  Why: RRF of bm25 and bge-m3 neighbours needs no new model, no training and no latency beyond one embed call. Trade-off: it is weaker than a true reranker on hard queries, but it may close most of the synonym gap. Build it first so the reranker has to beat it on evidence.
  Done when: the exam reports recall@5 for lexical, RRF and RRF+rerank on recall's closed-task queries, and the reranker stage is built only if it beats RRF by a stated margin.

- **Rerank with the engine already in use: llama-server `/v1/rerank`** — FEATURE — value 4 — effort M — risk med — category: retrieval
  Why: the box already runs llama-server for the 3D-coder GGUF, and llama.cpp has a rerank endpoint for bge-reranker-style GGUFs (assumption: the installed build supports `--reranking`). Trade-off: it avoids Ollama's lack of a rerank API and a pointwise generative-judge hack, but it needs a second resident process and VRAM arbitration. Fall back to RRF with no reranker if the server is missing.
  Done when: `rerank(q, docs)` returns scores with the GGUF present and returns the input order unchanged, with a typed `no-reranker` note, when it is absent.

- **Listwise rerank in one local call** — FEATURE — value 3 — effort S — risk med — category: retrieval
  Why: pointwise yes/no judging costs N calls per query. One call over the top 8 asking for an ordered list costs one. Trade-off: it is cheaper but position-biased and noisier on small models, so run it twice with shuffled order and keep only the agreed ranking.
  Done when: on the replay set, listwise with the shuffle-agree rule matches pointwise recall@3 within 2 points at about a fifth of the calls.

- **Precompute neighbours at write time so hooks make zero model calls** — PERFORMANCE — value 5 — effort M — risk low — category: hooks
  Why: hooks have a latency budget and a 10 KB cap. When a lesson, decision or brief is written, store its top-k neighbours and its "applies when" embedding in a sidecar. The per-turn hook then does a file read and a dot product against one cached query vector, or a keyword prefilter. Trade-off: the sidecar can go stale after edits, so key it to a content hash and rebuild lazily.
  Done when: `bench_hooks.py` shows the injection hook's p95 unchanged with semantic retrieval on, and an edited note is re-indexed on its next read.

- **Inject nothing by default: a relevance gate before the packer** — FEATURE — value 4 — effort S — risk low — category: context
  Why: the pack shows packing under 10 KB, but not a decision to skip injection. A small gate scores the top candidate and injects only above a threshold calibrated on closed-task usage. Trade-off: it risks missing a useful note, but it cuts frontier tokens and noise on the many turns where nothing applies.
  Done when: the fraction of turns with injection drops with no fall in first-time-pass rate on the replay set, and every skip is logged with its score.

- **Free relevance labels from implicit misses** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: nothing measures whether the lexical ceilings bind, so none has fired. A session that re-queries the same lookup with different words, or gets a zero or low-score result and then opens a different note, is a miss signal that needs no user feedback. Trade-off: the labels are noisy, but they are free and unbounded. Use them to trigger the upgrade measure, not to train.
  Done when: `sampo doctor` shows per-lookup rephrase and null-result rates, and a threshold crossing files a gated upgrade task.

- **Contract-first: the done-when comes from analogous closed briefs** — FEATURE — value 4 — effort M — risk med — category: feed-forward
  Why: the rubric is written before the work, not after the reviewer sees it. Retrieve the 5 nearest closed briefs, extract which gates and checks mattered on them, and propose a machine-checkable done-when at intake. Trade-off: it is stronger than a generic checklist but only as good as the old briefs, and the user edits it rather than writing it.
  Done when: new briefs carry an auto-drafted done-when, and the share of tasks where a reviewer raises an unlisted check falls against the baseline.

- **Spot-audit local stages with the frontier model on a small sample** — SECURITY — value 3 — effort S — risk low — category: calibration
  Why: frontier tokens are scarce and local calls are free. Spend frontier tokens only on auditing about 2% of local classifier, rerank and critic outputs and keep a running precision interval per stage. Trade-off: it gives a measured error rate without a human, but small samples mean wide intervals early. A stage whose lower bound falls below its zero-model arm is demoted automatically.
  Done when: each local stage prints "n audited, precision interval", and a stage that crosses its floor is switched to its fallback with a log line.

- **Route models by bandit over close outcomes** — FEATURE — value 3 — effort M — risk med — category: routing
  Why: purposes are tagged from model cards (T-3744), but scores come from hand benches. A per-purpose Thompson-sampling bandit takes each close's pass or fail as reward and shifts traffic to the model that holds, with a floor of exploration on free local models. Trade-off: it learns from real use, but outcomes are confounded by task difficulty, so stratify by tier.
  Done when: after N closes the router's per-purpose weights match bench ranking or explain the divergence in a printed table.

- **Wild: config search on idle GPU** — PERFORMANCE — value 3 — effort L — risk med — category: retrieval
  Why: wild. A nightly genetic search over embedder, k, fusion weight and chunking, with the replay exam as fitness, so retrieval tunes itself without anyone naming a miss. Trade-off: it risks overfitting the exam, so hold out the last 20% of queries by date. It is free in tokens and costs only idle GPU.
  Done when: a morning line reports "best config beats current by X on held-out", and it is adopted only through `sampo ship`.

- **Wild: negative-space index for first-time-in-this-area risk** — FEATURE — value 3 — effort M — risk low — category: risk
  Why: wild. Embed the areas of a project that no closed brief has touched. A request that lands far from every past brief raises ceremony: a plan-first requirement, an extra reviewer lens, a pre-mortem. A request near many closed briefs takes the fast path. Trade-off: it adds friction in unfamiliar areas, which is where misses are most likely.
  Done when: the nearest-brief distance is logged per intake, and in the replay set high-distance tasks show a higher correction rate than low-distance ones.

- **Wild: acceptance-surprise score from a user-message twin** — FEATURE — value 3 — effort L — risk high — category: feed-forward
  Why: wild. A small local model is tuned or few-shot prompted on the user's own reactions to closes. Score how likely "ok, good" is as the reply to a draft close summary. Low likelihood means the close is probably missing something the user would say. Trade-off: it is a continuous score rather than a list of objections, and it can be wrong in ways nobody can inspect, so it only advises and never blocks.
  Done when: on a held-out set of past closes, the score separates closes the user accepted from closes they corrected, with AUC reported and an off switch.

Next question: Which of the lexical lookups (recall, which, callcards, lib, find) has the highest real rephrase or null-result rate in actual session logs, so the first semantic swap goes where the ceiling binds?
Next question: What is the smallest per-turn hook budget in milliseconds that a precomputed-neighbour read can meet on this box with 100 concurrent agents?
