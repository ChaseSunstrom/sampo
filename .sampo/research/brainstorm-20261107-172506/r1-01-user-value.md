# Brainstorm — lens: user value

- **Ceiling register with binding measures** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: ponytail notes ("embeddings if synonyms start to matter") sit in recall.py, which.py, callcards.rank, lib cards, capture dedupe; nothing measures whether they bind, so none ever fired and the user had to ask.
  Done when: `sampo ceilings` lists every ponytail/"if X starts to matter" comment with an attached measure and last value, and a test fails if a new such comment lacks a measure.

- **Synonym-miss probe for lexical lookups** — FEATURE — value 5 — effort S — risk low — category: retrieval
  Why: T-3761 hybrid retrieval is captured but unmeasured; the user asked about embeddings/rerankers directly. Replay closed-task titles and recorded "Solved before" queries through BM25 vs bge-m3, and report the recall@5 gap per module.
  Done when: a report shows per-module recall@5 lexical vs embedding on real queries, and any module with a gap over a set threshold auto-files its upgrade task.

- **Rerank-then-inject for per-turn context** — FEATURE — value 5 — effort M — risk med — category: context
  Why: hooks inject under a 10 KB budget; spending it on the lexically top lessons wastes frontier tokens. assumption: a local reranker (qwen3-embedding:8b as scorer or a small cross-encoder) fits inside the hook latency budget when cached.
  Done when: on a replay of 50 past turns, reranked injection includes the lesson that later mattered more often than BM25 alone, and p95 hook latency stays within bench_hooks's bar.

- **Steer-rubric pre-flight critic** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: the user said "I shouldn't even need to say stuff like that" (empty grid slot, CPU regression). 60+ steers are stored as rules but are only checked by fm genesis sweep. A local model scores a diff or screenshot against the retrieved top-5 relevant steers before the close is presented.
  Done when: replaying the empty-grid-slot and CPU-regression cases, the critic flags both before close, with a measured false-flag rate on 20 clean tasks.

- **Predict-the-correction check at close** — FEATURE — value 4 — effort M — risk med — category: feed-forward
  Why: the user's corrections follow patterns (UI flaws, performance, "again"). Retrieve the k nearest past user corrections to the current diff and surface "last time this kind of change drew: X; checked: yes/no" in the receipt.
  Done when: on held-out history, the top-3 retrieved corrections include the actual later correction at a measured rate above the random baseline.

- **Retrieval-augmented intake classifier with calibrated abstain** — FEATURE — value 4 — effort M — risk low — category: classifier
  Why: Louhi's decider already uses k=7 kNN votes needing 4; add a rerank step and a cascade (kNN, then 4B, then frontier) so only low-confidence intakes cost frontier tokens.
  Done when: the cascade matches the frontier's type/tier labels on a held-out set at ≥ the current agreement while sending fewer than 30% to the frontier model.

- **Inbox dedupe and clustering with embeddings** — FEATURE — value 4 — effort S — risk low — category: inbox
  Why: 325-item inbox and capture's lexical duplicate check; vectors already cached for briefs.
  Done when: clustering the current inbox yields merge proposals that a human-labelled sample confirms at ≥80% precision, and capture warns on a semantic duplicate lexical missed.

- **Screenshot-vs-reference visual critic** — FEATURE — value 4 — effort L — risk med — category: ui qa
  Why: T-3755 UI QA gate; the user caught the empty slot manually. assumption: a local vision-capable profile (gemma4 or qwen-vl) can compare a render with the reference board image and list layout defects.
  Done when: seeded defects (empty grid cell, overlap, clipped text) are caught in at least 8 of 10 renders with zero false flags on 10 known-good renders.

- **Test selection by embedding plus run-cache** — PERFORMANCE — value 3 — effort M — risk med — category: tests
  Why: the run-cache selects by import read sets, and a stale-format record made a lane run all ~416 modules. A semantic prior (diff to test file similarity) is a fallback when the cache has no record.
  Done when: for lanes with no function-keyed record, the selected set is under 20% of modules and still includes every test that failed on a seeded regression.

- **Local pre-digest stage for frontier prompts** — PERFORMANCE — value 4 — effort M — risk low — category: token cost
  Why: local models are free, frontier tokens are scarce. Have a local model summarize logs, failure output and research notes before they reach the frontier prompt, with a fidelity check.
  Done when: median frontier input tokens per task drops measurably on a replay, with no drop in pass rate on a fixed task set.

- **wild — Ask-twin that answers before the user types** — FEATURE — value 5 — effort L — risk high — category: user twin
  Why: wild. Fine-tune or few-shot a local model on the user's past asks and corrections, and at each plan, have the twin write the pushback the user would likely make, then address it before showing the plan. Assumption: the history is sufficient to beat chance.
  Done when: on 30 held-out past tasks, the twin's drafted objection matches the user's actual objection (judged by a cold reader) above a baseline set by a random nearest-neighbour.

- **wild — Ceiling auto-upgrader that opens its own PR** — FEATURE — value 4 — effort L — risk high — category: self-improve
  Why: wild. When a ceiling's measure binds, a lane implements the named upgrade (for example, a swap to embedding retrieval behind a flag), runs the eval gate, and parks the result for the user without being asked.
  Done when: a seeded ceiling whose measure is forced to bind produces a gated, merged-to-lane upgrade with before/after numbers and no human prompt.

- **wild — Overnight "second user" red team on the day's outputs** — FEATURE — value 4 — effort M — risk med — category: pre-mortem
  Why: wild. Each night, local models replay the day's closed tasks, write "what the user would complain about" pre-mortems, then check the repo for each, and file the real hits before the user wakes.
  Done when: the morning card lists at least one verified pre-mortem hit per week that the user confirms as a real miss, with a tracked precision.

Next question: Which of the ceilings in the register would have changed a decision the user actually complained about, so we upgrade those first rather than all?
Next question: What is the real hook latency headroom on this box with a warm embedder, and does it fit one rerank call or only a cached lookup?
