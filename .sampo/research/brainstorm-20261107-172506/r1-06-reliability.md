# Brainstorm — lens: reliability

- **Mine every named ceiling into a tripwire** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: ponytail notes say "embeddings if synonyms start to matter" in recall, which, callcards and capture, but nothing measures whether they bind. This is the user's meta-miss.
  Done when: `sampo ceilings` lists each note with a measure and a current reading, and one seeded binding ceiling raises an inbox item with no user prompt.

- **Shadow lexical against semantic on every lookup and log the disagreements** — FEATURE — value 5 — effort M — risk low — category: evidence
  Why: no one knows how often BM25 misses what an embedder would find. Shadow mode produces the measure that justifies the upgrade, using local models that cost nothing.
  Done when: a week of lookups yields a top-1 disagreement rate per module, plus whether the surfaced item was later used. The shadow adds no more than 5 ms to a hook.

- **Stamp every vector with the model digest and refuse cross-model cosine** — FIX — value 4 — effort S — risk low — category: index integrity
  Why: `research/models/vectors.jsonl` is one file, and swapping bge-m3 for qwen3-embedding would silently mix incompatible spaces. (assumption: vectors carry no digest today.)
  Done when: a test that swaps the embedder makes lookups re-embed or fall back to lexical, and never returns mixed-space scores.

- **Replace the shared jsonl vector cache with a concurrency-safe store** — FIX — value 4 — effort M — risk med — category: concurrency
  Why: the CPU goal is about 100 agents, and appends to one jsonl from many lanes risk torn lines and duplicate embedding work. (assumption: appends are not locked.)
  Done when: 32 parallel writers produce zero corrupt rows, and each text is embedded once.

- **Coalesce embed and rerank calls through a single-flight batching queue** — PERFORMANCE — value 4 — effort M — risk med — category: GPU contention
  Why: every agent hits Ollama on one 16 GB card. Batching and deduplicating identical requests avoids a thundering herd and bounds CPU.
  Done when: 50 concurrent identical lookups cause one model call, and p95 stays inside the hook budget under a load test.

- **Pass a remaining-budget deadline through every pipeline stage** — FEATURE — value 5 — effort M — risk low — category: hook latency
  Why: retrieve → rerank → classify → verify can overrun the hook budget. Each stage should skip itself when time is short and record that it was partial.
  Done when: with the reranker artificially slowed, the hook still returns within budget, the result is marked `partial:rerank`, and it still returns lexical order.

- **Test degrade parity: one contract suite run with and without Ollama** — CLEAN — value 4 — effort S — risk low — category: fallback
  Why: the constraint says every feature degrades cleanly without a GPU. Today that is asserted per feature, not enforced.
  Done when: one suite runs every semantic entry point with the backend unreachable and asserts the same result shape and no exception.

- **Replay the user's past misses as a held-out "would Sampo have caught it first" suite** — FEATURE — value 5 — effort M — risk low — category: feed-forward eval
  Why: the empty grid slot beside TESTS, the CPU regression and the unlanded ask were each caught only after the user named them. They are labelled cases for pre-emptive critics.
  Done when: each critic reports recall on at least 8 real past misses, and a critic that scores zero cannot be marked adopted.

- **Track critic precision and auto-demote critics that cry wolf** — FEATURE — value 4 — effort M — risk low — category: critic trust
  Why: feed-forward critics add friction. A critic whose flags are dismissed more than they are accepted trains the user to ignore all of them.
  Done when: a critic below a precision floor over N flags drops to advisory, and `sampo doctor` shows the demotion.

- **Alarm when a cascade's escalation rate leaves its band** — FEATURE — value 4 — effort M — risk low — category: calibration drift
  Why: over-escalation burns scarce frontier tokens, and under-escalation ships wrong answers. Thresholds fitted once will drift as the repo changes.
  Done when: a synthetic shift in input mix trips the alarm and re-fits the threshold, with the change logged.

- **Treat retrieved lessons as data, and screen them before injection** — SECURITY — value 4 — effort M — risk low — category: context integrity
  Why: a semantic index surfaces text from research notes and tool output, and a poisoned note could rank first and hijack the per-turn context.
  Done when: a planted instruction-style note is retrieved but injected only as quoted data or dropped, and the test fails if it is injected as an instruction.

- **wild — Fuzz the stack by swapping in a deliberately worse embedder** — FEATURE — value 3 — effort S — risk low — category: chaos
  Why: if downstream gates break when retrieval quality drops, they depend on luck. A random-vector or tiny-model swap in CI exposes that.
  Done when: CI runs the pipelines with a junk embedder, and no gate gives a wrong pass because of it.

- **wild — Bisect retrieval quality across git history** — FEATURE — value 3 — effort M — risk low — category: regression
  Why: re-running a frozen query set against the index as of each past commit finds which change broke lookups, much as the CPU gate finds which change cost time.
  Done when: `sampo recall bisect` names the first commit where recall@5 on the frozen set fell below baseline.

- **wild — Deterministic mode with a variance flake detector** — FEATURE — value 3 — effort M — risk med — category: determinism
  Why: classifiers and critics run at temperature 0 with a content-addressed cache, so a rerun gives the same answer. A model whose answers differ across self-consistency samples is flagged unreliable for that input.
  Done when: the same input twice returns a cache hit, and a deliberately ambiguous input gets an "unstable" flag instead of a confident verdict.

Next question: Which of the named ceilings has already bound, and what would an hour of shadow data show about it?
Next question: When two cheap local stages disagree, which one does Sampo trust, and is that rule measured?
