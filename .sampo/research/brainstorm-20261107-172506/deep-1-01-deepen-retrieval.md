# Brainstorm — lens: deepen: retrieval

- **Ship one `lookup(corpus, query, k)` seam with a shadow-mode ledger** — FEATURE — value 5 — effort M — risk low — category: retrieval
  Why: recall, which, callcards, lib cards, find --rank, capture dedupe and "Solved before" each carry their own lexical ranker and a ponytail note; embeddings exist only in Louhi and moonscale. The seam lets every caller migrate once. Each call runs BM25 as the answer and the hybrid path in shadow, logging both ranked lists.
  Done when: all seven callers go through `lookup()`, and `sampo lookup stats` prints per-corpus top-1 agreement between lexical and hybrid from real calls.

- **Replay-bench real past queries to find where lexical ceilings bind** — FEATURE — value 5 — effort M — risk low — category: retrieval eval
  Why: the pack says "nothing measures whether those ceilings bind". Closed briefs, lessons and their later "Solved before" hits give free ground truth (title → brief, a query → the lesson that was used). Compare BM25, bge-m3, nomic, qwen3-embedding, hybrid and hybrid+rerank on recall@1/@10 and MRR, per corpus.
  Done when: `sampo louhi retrieval-bench` writes a per-corpus table, and each ponytail note gains a measured number or a "not binding" verdict.

- **Rerank with a generative yes/no pointwise scorer on the engine already running** — FEATURE — value 4 — effort S — risk low — category: reranking
  Why: no reranker exists, and the constraints rule out installs. A generative profile already served by Ollama or llama-server (qwen3.5-4b is a candidate) scores the top-20 candidates by P("yes") on "does this answer the query?". Assumption: a 4B model gets enough lift on short notes; the replay bench decides this.
  Done when: a rerank stage lifts MRR on the replay bench by a stated margin, or is recorded as not worth it. With no model present, `lookup()` returns the first-stage order unchanged.

- **Add a margin-gated cascade: lexical, then embedding, then rerank, stopping early** — PERFORMANCE — value 4 — effort M — risk low — category: retrieval latency
  Why: hooks have a latency budget and a 10 KB note limit. When BM25's top-1 beats top-2 by a calibrated margin, nothing else runs, so the common case stays at today's cost.
  Done when: on the replay set at least 70% of queries stop at stage 1 with no loss in MRR, and the hook p95 in bench_hooks.py does not rise.

- **Embed at write time into one content-addressed vector store** — PERFORMANCE — value 4 — effort M — risk low — category: indexing
  Why: vectors.jsonl is a Louhi-only file. A store keyed by hash(text, model) in one SQLite file with FTS5 (sqlite-vec if present, else brute-force numpy-free cosine over float16 blobs) lets capture, lessons, decisions and briefs embed once, in the background. Queries then embed only the query text.
  Done when: closing a task adds its vectors within seconds and a recall query touches no embedding calls except the query itself.

- **Probe synonyms continuously: mine near-miss pairs from the user's own phrasing** — FIX — value 3 — effort S — risk low — category: retrieval eval
  Why: the ponytail trigger is "if synonyms start to matter", and nobody watches for it. A cheap hook records queries whose top lexical score is low but whose embedding neighbour is strong, and counts them per corpus. The count is the measure the ceiling comment lacks.
  Done when: each lexical module's ponytail note links to a live counter, and crossing a threshold files a task by itself.

- **Retrieve before the user speaks: pre-fetch lessons for the current diff** — FEATURE — value 4 — effort M — risk med — category: feed-forward
  Why: the user's complaint is that Sampo improves only after a miss. On edit, embed the diff or plan and fetch the nearest past steers and fixes (such as "empty grid slot", "CPU regression"), then show them as a pre-mortem checklist inside the 10 KB budget. Assumption: past steers are stored as retrievable text.
  Done when: replaying the 2026-11-07 UI diff surfaces the grid-slot steer before any user comment.

- **Reuse retrieval as the classifier's memory (retrieve, rerank, vote)** — FEATURE — value 4 — effort M — risk med — category: classification
  Why: Louhi's kNN decider (k=7, 4 votes) already works. Add a reranked neighbour set and let the vote weight use the rerank score. Abstain when neighbours split, which is the calibrated "say nothing" the earlier questions asked for.
  Done when: abstention precision on a held-out set beats the 4-of-7 rule at equal coverage.

- **Expand notes with doc2query at write time** — FEATURE — value 3 — effort S — risk low — category: indexing
  Why: this fixes synonym gaps in BM25 itself with no query-time cost, so it helps hooks that cannot afford an embedding call. A free local generator writes 3 likely questions per lesson or brief, stored beside the text.
  Done when: replay recall@5 for lexical-only improves on synonym-miss queries, with no change at query time.

- **Dedupe the 325-item inbox by clustering embeddings and merging into threads** — FEATURE — value 3 — effort S — risk low — category: dedupe
  Why: moonscale already dedupes ideas, but the inbox is not covered. Cluster by cosine, rerank within each cluster, and present one lead item with its duplicates folded away.
  Done when: the inbox shrinks by a measured share with zero false merges in a hand-checked sample.

- **Credit retrieval by use: learn which hits the session actually acted on** — FEATURE — value 3 — effort M — risk med — category: feedback-free learning
  Why: "Solved before" hints don't record whether they helped. If a later diff touched the cited file, or the brief was quoted, the hit gains weight in a prior that is mixed into rankings. This tunes retrieval from success rather than from user complaints.
  Done when: a lookup's rank for a hit rises after it is used, and a test shows it falls again when it is shown but ignored.

- **Wild: let two embedders disagree on purpose** — FEATURE — value 3 — effort M — risk low — category: retrieval, wild
  Why: when bge-m3 and qwen3-embedding return different top-1s, the query is ambiguous or the corpus is thin. Treat the disagreement as a signal and surface both candidates, or log it as a gap worth a new note. Assumption: disagreement correlates with errors; the replay bench checks it.
  Done when: on the replay set, disagreement predicts a wrong top-1 better than low score alone.

- **Wild: idle-GPU config search for the retrieval stack** — PERFORMANCE — value 3 — effort L — risk low — category: autotune, wild
  Why: local compute is free and the GPU is often idle. A background job sweeps embedder, k, fusion weights, rerank depth and margin on the replay set, then proposes the best config to a decide-record. Nobody has to say that retrieval got worse.
  Done when: a nightly run writes a better-or-equal config with its measured MRR, and refuses to switch if hook latency rises.

- **Wild: a retrieval "ghost" that warns when an edit resembles a later-fixed diff** — FEATURE — value 4 — effort L — risk med — category: feed-forward, wild
  Why: closed tasks hold pairs of a bad change and its fix, all of which came from real failures. Embed the pairs; when a new diff lands near a "before" half, warn with the "after" half. This feeds the user's "get it right the first time" request.
  Done when: replaying history, the ghost flags at least a stated fraction of known regressions before their tests ran, at a false-alarm rate the user would accept.

- **Wild: ponytail-note auditor that turns every "upgrade if X" comment into a probe** — FEATURE — value 4 — effort M — risk low — category: meta-miss, wild
  Why: the user's meta-miss is that upgrades wait for them to ask. Scan the repo for ceiling comments, attach each to a counter (such as the synonym-miss one), and file or run the upgrade when the counter crosses its threshold.
  Done when: `sampo ceilings` lists every ponytail with its measure and status, and one upgrade fires without a human prompt.

Next question: Do the closed briefs, lessons and "Solved before" logs hold enough labelled query-to-answer pairs to make a trustworthy replay set, or does ground truth first need to be collected?
Next question: What is the hook p95 budget in milliseconds, so the cascade's margin threshold can be set against it rather than guessed?
