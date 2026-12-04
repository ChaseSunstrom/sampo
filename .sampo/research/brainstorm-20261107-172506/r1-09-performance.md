# Brainstorm — lens: performance

- **Run a cheap-first retrieval cascade with a margin gate** — PERFORMANCE — value 5 — effort M — risk low — category: retrieval
  Why: recall, which, callcards and lib cards are all lexical, and no ceiling has ever been measured. Run BM25 first. Call bge-m3 only when the top-1/top-2 score margin is thin, and rerank the top 20 only when the dense and lexical top-1 disagree.
  Done when: on a replayed set of past lookups, quality at least matches always-embed and p95 hook latency stays within budget, with the share of lookups that escalated printed.

- **Warm a resident embed/rerank broker on a unix socket** — PERFORMANCE — value 5 — effort M — risk med — category: serving
  Why: the CPU goal is 10% at about 100 agents, and cold model calls per hook would blow it. One broker holds the embedder and a reranker, batches requests across sessions, and answers within a 25 ms timeout. After a timeout, callers use the lexical path and log a typed fallback.
  Done when: 100 simulated clients get embeddings with a p95 under the timeout, and killing the broker leaves every verb working lexically.

- **Share one content-addressed vector store across all lookups** — PERFORMANCE — value 4 — effort M — risk low — category: storage
  Why: vectors.jsonl serves only Louhi today. Key each vector by hash(text, model) in one mmap-able store, update it incrementally on write, and never re-embed unchanged text.
  Done when: a second `recall`/`which`/`lib` run embeds zero texts, and the store is shared by Louhi, moons and recall.

- **Prefetch the per-turn injection in the background** — PERFORMANCE — value 5 — effort M — risk med — category: hooks
  Why: the 10 KB hook budget limits what gets injected, and semantic retrieval at hook time is too slow. When a turn ends or the session idles, precompute the likely lessons, decisions and test hints from the diff and plan. The prompt hook then only reads a file.
  Done when: the hook's added latency is unchanged with semantic retrieval on, and the injected note reaches the model in at least 80% of turns.

- **Add a ceiling census with an auto-fire measure** — FEATURE — value 5 — effort M — risk low — category: meta
  Why: this answers the meta-miss. Scan for "if X starts to matter" and ponytail comments, attach each a measure (for example, the fraction of lookups where lexical top-1 differs from dense top-1), and print the ones that bind in `sampo doctor`.
  Done when: every ponytail note has a measure id, and a seeded synonym miss flips its ceiling to "binds" and files a task.

- **Route by cascade with abstain-escalate on local models** — PERFORMANCE — value 4 — effort M — risk med — category: routing
  Why: local models are free and frontier tokens are scarce. Run qwen3.5-4b first, escalate to the 9B or 27B on low margin or a self-consistency split, and escalate to frontier only after that. Log tokens saved per decision.
  Done when: on intake type/tier decisions, the cascade matches the classifier's accuracy with at least 60% of calls ending at the first stage.

- **Lease the GPU with a priority scheduler** — PERFORMANCE — value 4 — effort M — risk med — category: scheduling
  Why: there are 16 GB of VRAM and many generators. Keep the embedder always resident, swap generators in batches, and give interactive hooks priority over bulk moons and benches.
  Done when: a bench running concurrently with an interactive lookup adds under 50 ms to the lookup, and model swaps per hour are reported.

- **Pick tests from the diff embedding plus the run-cache** — PERFORMANCE — value 4 — effort M — risk med — category: tests
  Why: an old-format run-cache once made the suite run ~416 modules for one lane. Predict likely-affected tests by similarity between the diff and each test's covered code. Use the prediction only as a fast-first ordering and a floor, never to skip tests.
  Done when: the first failing test is reached in under 30% of the median time, and the full set still runs before merge.

- **Pre-screen with a local rubric critic** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: the user shouldn't have to say "I shouldn't need to say that". Embed the plan or diff and match it against stored steers. A local model then answers a yes/no per matched rubric item, and only flagged items go to the frontier reviewer.
  Done when: replaying the 2026-11-07 UI-grid miss flags it pre-ship, with zero frontier tokens spent on clean diffs.

- **Cluster the 325-item inbox once, then incrementally** — CLEAN — value 3 — effort S — risk low — category: dedupe
  Why: this is a one-shot embedding job that is free locally. Merge near-duplicates under one parent and keep their evidence.
  Done when: the inbox shrinks with each merge reversible, and a new near-duplicate file attaches to its cluster in under 1 s.

- **Add a semantic cache for frontier calls (wild)** — PERFORMANCE — value 4 — effort M — risk med — category: cache
  Why: `second` and fm-reviewer see near-identical inputs repeatedly. Key verdicts by embedding of the normalized input. Reuse one above a high similarity threshold, and re-run it if the reuse later regrets.
  Done when: a repeated near-identical review returns from cache with zero tokens, and a changed hunk always misses.

- **Draft the plan locally and have the frontier edit it (wild)** — PERFORMANCE — value 4 — effort L — risk med — category: pipelining
  Why: a retrieve, rerank and local-draft step runs first, then the frontier model edits and verifies instead of writing from scratch. This mirrors speculative decoding at the plan level.
  Done when: the frontier output tokens per plan fall at least 40% at equal reviewer pass rate.

- **Use idle-time dream precompute on spare GPU (wild)** — PERFORMANCE — value 3 — effort M — risk low — category: scheduling
  Why: the GPU idles overnight and between turns. Pre-embed new files, pre-rank the briefs likely to be asked about, and pre-score open tasks.
  Done when: the first lookup of the morning hits a warm store, with the hit rate printed.

- **Use a generative model as a pointwise reranker (wild)** — FEATURE — value 3 — effort S — risk low — category: reranking
  Why: no reranker exists and Sampo doesn't install new packages. Score "is this relevant? yes/no" from the logit of a 4B model already installed, on the top 20 only.
  Done when: reranked recall@1 beats embedding-only on the title-to-brief bench by a stated margin, or the stage is dropped.

Next question: What fraction of present hook CPU is retrieval versus bookkeeping, so the broker is sized against the right cost?
Next question: Does lexical-versus-dense disagreement actually predict a user's re-ask, so the margin gate's threshold can be set from real misses?
