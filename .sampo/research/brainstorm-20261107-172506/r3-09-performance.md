# Brainstorm — lens: performance

- **Classify with one token and read the logprobs** — PERFORMANCE — value 4 — effort S — risk low — category: local inference
  Why: the decider and cascade need a calibrated margin, and generating a label costs a full decode. Assumption: Ollama and llama-server both return top logprobs for the first token.
  Done when: an intake-type classification runs with `max_tokens=1`, returns label and margin from logprobs, and the bench shows at least 5x lower latency than free-text generation at equal accuracy.

- **Truncate Matryoshka embeddings for stage one** — PERFORMANCE — value 4 — effort S — risk low — category: retrieval
  Why: the pack lists qwen3-embedding:8b among the installed embedders, and I believe it supports Matryoshka truncation (assumption). A 256-d first pass with a full-dimension rescore of the top 50 cuts scan CPU and cache size about 4x. The scan sits in the hook path.
  Done when: recall@10 on the closed-brief replay bench stays within 1 point of full-dimension, and the scan time is at least 3x lower.

- **Binary-quantize vectors with a popcount prefilter** — PERFORMANCE — value 3 — effort M — risk low — category: retrieval
  Why: the vectors live in a jsonl cache and are scanned in pure Python, which fits the "CPU goal 10% at ~100 agents" target poorly. Assumption: numpy is not guaranteed on the plugin path.
  Done when: a 50k-vector lookup runs in under 20 ms on one core without numpy, with recall@10 at least 0.95 of exact.

- **Order injected context for frontier prompt-cache hits** — PERFORMANCE — value 5 — effort M — risk med — category: frontier tokens
  Why: frontier tokens are the scarce resource, and per-turn injection under the 10 KB budget probably reshuffles bytes each turn (assumption). A stable, slowly changing prefix and a small volatile tail would let the provider's prompt cache apply.
  Done when: a replayed 20-turn session shows the injected prefix byte-identical on at least 80% of turns, with the cache-read fraction reported in `sampo doctor`.

- **Digest long tool output locally before the frontier sees it** — PERFORMANCE — value 4 — effort M — risk med — category: frontier tokens
  Why: free local models can compress test logs and grep dumps. T-0828 (compact output rollout) only covers deterministic compaction. Needs a fetch-back handle so nothing is lost.
  Done when: median tool-result tokens fall at least 30% on a replayed session, and a fetch-back call returns the original bytes exactly.

- **Pick draft models for speculative decoding on llama-server** — PERFORMANCE — value 3 — effort M — risk low — category: local inference
  Why: qwen3.5-4b and qwen3.5:9b sit in the same family on a 16 GB card, so the 4B can draft for the 9B. Smith and bench runs are generation-bound.
  Done when: `sampo louhi models` reports tokens/s with and without a draft, and the winning pair is stored on the profile. A pair with a speedup under 1.3x is rejected.

- **Memoize read-only verbs by git tree hash** — PERFORMANCE — value 4 — effort M — risk med — category: CPU
  Why: the map covers 9156 files, and verbs like `map`, `find` and `doctor` recompute from scratch. The run-cache only covers tests.
  Done when: a second `sampo map` on an unchanged tree returns in under 50 ms, and any tracked-file edit invalidates the entry (tested).

- **Fail fast by running the likeliest-red tests first** — PERFORMANCE — value 3 — effort S — risk low — category: tests
  Why: the suite is about 416 modules and CPU-heavy. Ordering by past failure rate and diff similarity cuts time to first red without changing coverage.
  Done when: on 20 replayed past-red diffs, the median position of the first failing module drops at least 50%, and the full-pass set is unchanged.

- **Build a 100-agent soak harness that reports CPU%** — PERFORMANCE — value 5 — effort M — risk low — category: CPU gate
  Why: the user asked why CPU is still a problem. T-3757 gates merges but may be measuring per-call cost. The goal is stated as a fleet figure.
  Done when: `sampo bench soak --agents 100` drives synthetic hook and verb traffic, prints total CPU%, and fails a merge above 10%.

- **Tier hot and cold state so lookups skip the archive** — PERFORMANCE — value 3 — effort M — risk med — category: storage
  Why: `.sampo` holds 2836 research files, 2418 tasks and 1206 archived entries, and the state is about 2.4 GB. Recall and embedding should index the hot tier by default and the cold tier only on a miss.
  Done when: default recall latency is unchanged as the archive grows 10x, and a cold-tier hit is still found via the fallback.

- **wild — Spend frontier-wait time on GPU precompute** — PERFORMANCE — value 4 — effort M — risk low — category: scheduling
  Why: while an agent awaits a frontier response, its local GPU sits idle for seconds. That window can run likely-next stages: rerank candidates, pre-mortem, embedding the new files.
  Done when: the next-turn injection is ready before the response lands in at least 60% of turns in a replay, with zero added wall-clock.

- **wild — Predict each task's cost and admit lanes against a CPU budget** — PERFORMANCE — value 4 — effort L — risk med — category: scheduling
  Why: 100 agents at 10% CPU needs admission control, not just cheaper verbs. A small regressor over past task CPU and tokens, trained on the ledger, could gate lane starts.
  Done when: the predicted-versus-actual CPU rank correlation is at least 0.6 on held-out tasks, and a 100-lane run stays under budget with admission on.

- **wild — Auction frontier tokens among pipeline stages** — PERFORMANCE — value 3 — effort L — risk high — category: frontier tokens
  Why: each stage (critic, reranker, second read) has a measured quality gain per token from the exam. An allocator spends the scarce tokens where the gain per token is highest.
  Done when: at equal token spend, an auction-allocated run scores at least as well as a fixed split on the held-out exam, and the allocation is logged per task.

Next question: which of Sampo's hook and verb latencies are dominated by Python start-up and state reads rather than model or retrieval work, so these ideas aren't optimizing the smaller cost?
Next question: what is the measured frontier-token split across injected context, tool output and model output per session, so effort goes to the biggest share?
