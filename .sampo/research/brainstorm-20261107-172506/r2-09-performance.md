# Brainstorm — lens: performance

- **Bind every model call to a latency and VRAM lease** — FEATURE — value 5 — effort M — risk med — category: scheduling
  Why: 16 GB card shared by embedder, reranker, generators, SWE-bench and Terminal-Bench runs; qwen3-embedding:8b plus a 9B generator can evict each other and make cold loads dominate. Assumption: no GPU arbiter exists today.
  Done when: two concurrent jobs requesting incompatible model sets serialise by priority, and a hook-class call never waits more than its budget (falls back to lexical).

- **Run a resident embed/rerank broker on a unix socket** — PERFORMANCE — value 5 — effort M — risk low — category: serving
  Why: forked `fm` calls were 48% of test-suite CPU (T-3677) and interpreter start-up is paid per call; hooks have a 10 KB, low-latency budget. Assumption: each lookup currently opens its own Ollama connection.
  Done when: p95 of a hook-path semantic lookup via the broker is under a stated budget (e.g. 50 ms warm) versus the per-process baseline in `bench_hooks.py`, and it degrades to lexical if the socket is absent.

- **Embed at write time and keep one content-addressed vector store** — PERFORMANCE — value 5 — effort M — risk med — category: retrieval
  Why: vectors live in `research/models/vectors.jsonl`, a flat file keyed for one caller; recall, which, callcards and the inbox each would otherwise re-embed. Assumption: writers (lessons, briefs, decisions) don't embed yet.
  Done when: a new lesson is queryable semantically within one second of capture, and a query embeds only the query string (verified by call counter).

- **Gate every merge on a per-verb CPU budget** — PERFORMANCE — value 5 — effort M — risk low — category: regression gate
  Why: the user asked why CPU is a problem "like 600 tasks ago" it was fixed; T-3757 is captured but nothing yet stops new costs. Target is 10% CPU at ~100 agents.
  Done when: a merge that raises any measured verb's CPU-ms past its recorded ceiling plus tolerance fails `sampo ship`, naming the verb and delta.

- **Cascade small-to-large with a margin gate, logged per escalation** — FEATURE — value 4 — effort M — risk low — category: cascade
  Why: local models are free, frontier tokens scarce; the decider already has kNN votes (4 of 7). Assumption: the vote margin is a usable confidence.
  Done when: ≥X% of intake classifications resolve at the cheap stage with agreement against the full-arm label above a stated floor, and escalation rate is reported.

- **Prefetch the next turn's injection in the background** — PERFORMANCE — value 4 — effort M — risk med — category: latency hiding
  Why: per-turn context under a 10 KB hook budget must be ranked; ranking after the prompt arrives sits on the critical path. Assumption: the previous turn predicts the next's topic.
  Done when: hook-path injection reads a precomputed pack on a hit (measured hit rate reported) and falls back to inline lexical on a miss without exceeding the hook budget.

- **Pick tests by diff embedding plus the run-cache** — PERFORMANCE — value 4 — effort M — risk med — category: test selection
  Why: T-3711 showed old-format records selecting all ~416 modules for one lane (load 66). Assumption: function-keyed records exist for most classes.
  Done when: on 50 replayed past diffs, the selected set misses no test that failed in the full run, and averages under a stated fraction of the suite.

- **Semantic-cache verified local answers** — PERFORMANCE — value 3 — effort M — risk med — category: caching
  Why: repeated near-identical prompts (second reads, brief checks, moon dedupe) cost generation time. Assumption: repeat rate is meaningful; unmeasured.
  Done when: a replay of a week's local calls shows a hit rate, and every hit is checked against a fresh answer on a sample with agreement above a floor.

- **Incrementally cluster the 325-item inbox once, then on capture** — PERFORMANCE — value 3 — effort S — risk low — category: inbox
  Why: pairwise dedupe over the inbox is O(n²) each time; incremental nearest-neighbour is O(n) per capture.
  Done when: capturing a duplicate flags its cluster in under 100 ms and a full re-cluster is never needed on the hot path.

- **Stamp each vector with model digest and refuse mismatched cosine** — SECURITY — value 3 — effort S — risk low — category: correctness
  Why: three embedders are installed; mixing vectors from bge-m3 and nomic in one cache gives silently wrong ranks, a quiet quality loss costing no CPU to find.
  Done when: a query against a store built by a different digest triggers a reindex or lexical fallback, never a score.

- **wild — Spend idle-GPU hours precomputing "dreams"** — FEATURE — value 4 — effort L — risk med — category: speculative work
  Why: assumption: the GPU idles overnight while frontier tokens are scarce. Replay yesterday's closes against current models and prebuild embeddings, briefs' pre-mortems and rerank pairs.
  Done when: the morning's first lookups hit precomputed caches at a reported rate and the dream lane never delays a foreground call.

- **wild — Draft the plan locally, let the frontier model only edit it** — PERFORMANCE — value 5 — effort L — risk high — category: token economy
  Why: frontier tokens are the scarce resource; a local 9B/80B drafts brief and plan from retrieved neighbours. Assumption: editing costs less than writing.
  Done when: on a held-out set, frontier tokens per accepted plan fall by a stated percentage with no drop in first-time pass rate.

- **wild — Pointwise generative reranker using a tiny resident model** — FEATURE — value 3 — effort M — risk low — category: reranking
  Why: no reranker exists and none is installed; a yes/no logprob from an existing generator avoids any new download.
  Done when: reranked recall@1 beats embedding-only on 100 past queries, with latency within the hook budget at k≤10.

- **wild — Fuzz the stack with a deliberately worse embedder** — SECURITY — value 3 — effort S — risk low — category: resilience
  Why: proves the eval gate and degrade paths detect quality regressions rather than assuming them.
  Done when: swapping in a random-vector embedder makes the retrieval bench fail, and the gate refuses to ship.

Next question: What is the measured per-call cost split (process start, Ollama round-trip, ranking) of today's hook path, so every proposed stage can be priced before it is built?

Next question: Which of the 325 inbox items and open tasks were created by Sampo itself versus the user, and what share of CPU does the drive spend working the former?
