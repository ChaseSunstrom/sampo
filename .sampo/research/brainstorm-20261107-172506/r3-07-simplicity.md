# Brainstorm — lens: simplicity

- **One `lookup(corpus, query)` seam for every retrieval** — FEATURE — value 5 — effort M — risk low — category: retrieval
  Why: recall, which, callcards, lib cards, find --rank, capture dedupe and "Solved before" each carry their own BM25/idf code and ponytail note. One seam means embeddings and a reranker land once, not seven times.
  Done when: grep shows no module ranking text outside `lookup`, and one flag switches all callers between lexical and hybrid.

- **Ceiling comment becomes a one-line probe** — FEATURE — value 5 — effort S — risk low — category: meta-miss
  Why: the user's "how come you never did that" is about ponytail notes that never fired. Format: `# ceiling: <name> | measure: <cmd> | binds-at: <n>`; `sampo doctor` runs them all.
  Done when: every existing "if X starts to matter" note has a probe, and doctor prints the ones that bind.

- **`cascade(stages, margin)` as the only shape of a model call** — CLEAN — value 4 — effort M — risk low — category: model layer
  Why: Louhi, moons, second, reviewer and routing each wire their own escalate/fallback. One helper gives a typed fallback, a deadline and a log line of every escalation. Without Ollama it falls straight through to the rules arm.
  Done when: no model call exists outside `cascade`, and a test with Ollama off returns the rules answer.

- **Generative yes/no pointwise reranker, no new install** — FEATURE — value 4 — effort S — risk low — category: retrieval
  Why: no reranker exists, and no cross-encoder is installed. A resident qwen3.5-4b scoring "does this note answer the query?" runs on `lookup`'s top 20.
  Done when: on a replay of past queries, recall@3 with rerank beats BM25 alone, and rerank is skipped when the box is busy.

- **Turn each stored steer into one pre-close check line** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: steers pile up and are only enforced after the user repeats them ("I shouldn't even need to say stuff like that"). `fm decide --check` already stores a check; extend it so a steer lacking one is refused.
  Done when: storing a steer without a check fails, and the close runs every check against the diff.

- **Zero-model arm is the tested default; every model must beat it** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Why: the constraint is a clean degrade without GPU. One contract suite runs every pipeline twice (Ollama on, off), and a model stage that doesn't beat the lexical arm on replay gets retired.
  Done when: CI runs the suite both ways and a stage that loses fails the gate.

- **Cut per-turn injection to ranked top-N** — PERFORMANCE — value 4 — effort S — risk low — category: context
  Why: the 10 KB hook budget is split per source today. A single ranked list filled to the budget is simpler and gives better notes.
  Done when: the injected note stays under 10 KB, per-source quotas are gone, and the hook bench doesn't regress.

- **Dedupe the inbox once, at capture** — FEATURE — value 3 — effort S — risk low — category: inbox
  Why: 325 inbox items. One nearest-neighbour check against open items at capture (bge-m3, vector cached) replaces a later cleanup pass.
  Done when: capturing a paraphrase of an open item links it instead of adding a duplicate.

- **One embedder, one content-addressed vector file** — CLEAN — value 3 — effort M — risk low — category: storage
  Why: vectors live in a shared jsonl cache for Louhi alone. Key vectors by (model digest, text hash), embed at write time, and refuse cross-model cosine.
  Done when: all callers read one store, and swapping the embedder rebuilds it rather than mixing models.

- **One nightly `sampo night` command** — FEATURE — value 3 — effort M — risk med — category: pipeline
  Why: idle GPU is free. Chaining ceiling probes, inbox dedupe, vector refresh and the regret replay behind one verb avoids a zoo of schedulers.
  Done when: one command runs all stages, skips each cleanly without Ollama, and writes a note under 10 KB.

- **wild — Delete the model-profile table: ask Ollama what's installed at call time** — CLEAN — value 3 — effort M — risk med — category: models
  Why: purposes and sampling already come from each model's card (T-3744). Static profiles go stale as models arrive.
  Done when: a newly pulled model is routable with zero edits to Sampo.

- **wild — `sampo judge`: one verb that is classifier, critic and reranker** — FEATURE — value 4 — effort M — risk med — category: model layer
  Why: classify, rerank and critique all reduce to "given rubric and item, answer with a label and margin". One verb with retrieved examples replaces separate prompt stacks.
  Done when: intake type, rerank and a UI-steer critic all call `judge`, and each beats its previous baseline on replay.

- **wild — Let a failing ceiling file and run its own upgrade** — FEATURE — value 4 — effort L — risk high — category: meta-miss
  Why: probes only help if someone acts. When a probe binds, Sampo opens a task and runs the eval-gated swap through `fm ship`.
  Done when: a synthetic ceiling that binds yields a merged, gated change with no human prompt.

Next question: Which of the seven lexical lookups has actual synonym misses in the past 90 days of real queries, and can a replay measure it before anything is built?
