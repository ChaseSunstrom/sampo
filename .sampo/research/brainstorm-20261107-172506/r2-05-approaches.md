# Brainstorm — lens: approaches

- **Make bad UI states unrepresentable instead of critiqued** — FIX — value 5 — effort M — risk low — category: UI quality
  Why: T-3755 exists because the user spotted an empty grid slot beside TESTS. The panel kit can pack panels so no cell is left empty (span/fill solver, orphan rows absorbed). A screenshot critic then becomes a second line of defence rather than the only one.
  Done when: a property test over random panel sets and widths 1–3 columns finds zero layouts with an empty cell.

- **Expand notes at write time with doc2query** — FEATURE — value 4 — effort S — risk low — category: retrieval
  Why: the hook budget rules out query-time embedding, and the ponytail notes say synonyms are the ceiling. A local generator adds 5–8 paraphrase/keyword lines to each lesson, brief or decision when it's written. BM25 and FTS5 then index them with no new query-time cost. Trade-off: stale until re-expanded, and it needs Ollama at write time (skipped cleanly when absent).
  Done when: on a synonym-paraphrase query set, recall@5 with expansions beats stems-only, with hook latency unchanged in `bench_hooks.py`.

- **Distil bge-m3 into a static token-vector table** — PERFORMANCE — value 4 — effort M — risk med — category: hook-safe semantics
  Why: assumption: a one-off pass embeds the vocabulary of Sampo's own corpora and averages the token vectors, model2vec-style. Lookups then run in pure Python in microseconds with no Ollama or GPU, so they can go inside hooks. Trade-off: weaker than full embeddings, so it works as a first-stage recall or tie-break only.
  Done when: static-table recall@10 reaches at least 80% of bge-m3's on the same eval, with a p95 query under 5 ms.

- **Try bge-m3's multi-vector and sparse outputs as the reranker** — FEATURE — value 4 — effort M — risk med — category: reranking
  Why: the pack says no reranker exists, and the installed bge-m3 can emit late-interaction scores. Assumption: the local server exposes them (otherwise the llama.cpp path). This reuses an installed model, so no new download. Trade-off: it's weaker than a true cross-encoder.
  Done when: rerank over the top 20 lifts MRR on the recall eval, or the probe records that the endpoint can't expose the output.

- **Use the frontier model once as a rerank teacher, then cache** — FEATURE — value 4 — effort M — risk low — category: distillation
  Why: frontier tokens are scarce but a one-off labelling job is bounded. Judge top-20 candidates for about 300 real past queries and store the graded pairs. Local rerankers are picked and few-shot-tuned against those labels, and every future swap is scored against them for free. Trade-off: a one-off token cost and label drift.
  Done when: a labelled pair file exists, and `sampo louhi models` reports reranker agreement against it per model.

- **Fit a tiny learn-to-rank blend on usage labels** — FEATURE — value 4 — effort M — risk low — category: ranking
  Why: a lesson that was injected and later cited or acted on is a positive label, with no failure needed. A logistic blend over bm25, cosine, recency, project match and past-use rate replaces hand-tuned weights. Trade-off: it needs a log of injections and uses, which is cheap to add.
  Done when: a held-out replay shows the blend beating the fixed-weight hybrid on hit@3, with the weights saved as a small file.

- **Pre-flight the likely reaction by artifact-kind base rate** — FEATURE — value 4 — effort S — risk low — category: feed-forward quality
  Why: the user's complaints cluster by artifact kind (UI, performance, deferred upgrades). Index each past user message against the kind of work before it. At close, surface the top 2 recurring reaction classes for this kind as a checklist. It's counting plus nearest-neighbour, with no generation, and cheaper than a twin.
  Done when: for UI tasks the close output lists "empty/odd layout" from history, and a replay of the 2026-11-07 miss would have shown it.

- **Run critics on every save, asynchronously** — FEATURE — value 3 — effort M — risk med — category: pipelining
  Why: critics at close come too late. A post-edit hook enqueues the diff to a local critic and reports only when it finds something, so the hook's own latency stays flat. Trade-off: it uses GPU time and risks noise (mitigate by showing only findings that persist to close). Wild.
  Done when: a seeded layout flaw is flagged within 30 s of its save, and `bench_hooks.py` p95 is unchanged.

- **Spend embeddings only on prose and keep code lookups symbolic** — CLEAN — value 3 — effort S — risk low — category: scope
  Why: the do-less approach. Code and verb lookups (which.py, lib cards) are identifiers where tree-sitter symbols or ripgrep win. Vectors go only to lessons, briefs, steers and the inbox. That cuts the migration to three callers.
  Done when: the retrieval plan names each lookup's backend, with a bench per class showing no regression on the symbolic ones.

- **Generate a trap suite from every stored steer** — FEATURE — value 4 — effort M — risk low — category: eval
  Why: steers become rules only after a miss, and nothing tests them. A local model writes 5 task prompts per steer that would tempt a violation. The exam runs them with the rule off, then on, so each rule gets a measured effect before the next miss.
  Done when: each steer has at least 3 traps, and `sampo exam` reports a violation rate per steer.

- **Synthesize the classifier as inspectable code** — FEATURE — value 3 — effort L — risk med — category: decider (wild)
  Why: the frontier writes a plain Python decision function (rules plus features) from labelled closed briefs. It's checked on held-out projects, runs in microseconds on any machine, and is diffable by the user. It covers the classifier-first path with no GPU. Trade-off: less accurate on fuzzy cases, so it falls back to the model on abstain.
  Done when: the generated function matches the trained head's accuracy to within 3 points on the held-out set.

- **Forecast each ceiling on a synthetic 10x corpus** — FEATURE — value 4 — effort M — risk low — category: meta-miss (wild)
  Why: no probe says when the lexical ceilings bind. Inflate each corpus 10x with paraphrased synthetic notes and find the size at which recall@5 or latency crosses a threshold. File each result as "binds near N items, now at M" so upgrades are scheduled before the user asks.
  Done when: every ponytail ceiling prints a bind-size estimate in one report.

- **Vote three local drafts and escalate only on disagreement** — FEATURE — value 3 — effort M — risk med — category: cascades (wild)
  Why: local models are free, and the frontier is the scarce resource. Brief or plan drafts come from three differing small models. Where their key claims agree, ship locally. Otherwise the frontier gets only the disputed points, not the whole task.
  Done when: on the exam set, at least 40% of intake decisions resolve locally at equal accuracy, with the escalation rate logged.

Next question: Which of these stages can be shown to beat the zero-model path on a real held-out set, and where are those labels for the stages that have none?
Next question: Which retrieval-fed decisions (lesson injection, test selection) would the user notice getting worse, so we know where to keep a lexical fallback?
