# Brainstorm — lens: simplicity

- **Route every lookup through one `lookup(corpus, query)` seam** — CLEAN — value 5 — effort M — risk low — category: retrieval
  Why: recall, which, callcards.rank, lib cards, find --rank, capture dedupe and "Solved before" each carry their own lexical ranker and their own ponytail note. One seam means one place to add embeddings and a reranker, and one place to measure them.
  Done when: grep finds no ranking code outside the seam, and a test shows all seven callers return through it with Ollama off (lexical) and on (hybrid).

- **Make a ponytail comment a one-line registered probe** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: the user's meta-miss is that named ceilings never fired because nothing measured them. Simplest form is a comment grammar `ceiling: <name> | measure: <cmd> | binds-when: <threshold>`, scanned by `sampo doctor`.
  Done when: `sampo doctor` lists every ceiling with its current value, and one deliberately bound test ceiling files a task.

- **Ship one `cascade(stages, margin)` helper as the only shape of a model call** — CLEAN — value 4 — effort M — risk low — category: models
  Why: classifier, retrieval decider, reviewer and routing each hand-roll their own fallback. A single helper (cheap stage, escalate if margin is low, else answer, abstain if all fail) removes the duplicates and gives a place to log escalations.
  Done when: every model call site uses it, and with Ollama stopped each returns its rules or lexical answer within its latency budget.

- **Turn each stored steer into a single-line pre-close check, nothing else** — FEATURE — value 5 — effort M — risk low — category: feed-forward
  Why: the steers list already holds dozens of rules (the UI layout flaw, the CPU regression, the empty grid slot). Run the nearest 5 steers against the draft at close as plain yes/no questions to a local model. No new rubric format.
  Done when: replaying the 2026-11-07 empty-grid-slot diff makes the check flag it before the user sees it.

- **Cut per-turn injection to a ranked top-N, not per-source budgets** — CLEAN — value 4 — effort S — risk low — category: context
  Why: the 10 KB hook budget is split per source today. One pool ranked by embedding similarity to the prompt, filled until 10 KB, is simpler and more relevant.
  Done when: a hook bench stays inside its latency bar and the injected text is one ranked list with no source quotas.

- **Gate every new model feature on one number: beats the zero-model arm or retire** — CLEAN — value 4 — effort S — risk low — category: discipline
  Why: nothing measures whether embeddings help. A single `sampo doctor` row per feature (lexical vs model, recall@k on closed tasks) keeps additions honest and stops the zoo.
  Done when: a feature whose model arm loses to lexical on the replay set shows as "retire" in doctor.

- **Dedupe the inbox once at capture, with one nearest-neighbour check** — FEATURE — value 4 — effort S — risk low — category: inbox
  Why: 325 items, and capture already has a lexical duplicate check. Replace it with an embedding check (threshold plus the lexical one as the fallback) and merge on write, instead of clustering later.
  Done when: capturing a paraphrase of an open item adds a "duplicate of T-xxxx" link instead of a new item.

- **Delete the second source of model truth: ask Ollama what is installed at call time** — CLEAN — value 3 — effort S — risk med — category: models
  Why: profiles, purposes and the installed set can drift (LFM3 profile exists but won't load). Read installed models from Ollama, keep only purposes and sampling in the profile.
  Done when: removing a model from Ollama makes routing skip it with no registry edit.

- **Use one embedder and one vector file for everything** — CLEAN — value 4 — effort S — risk low — category: retrieval
  Why: vectors.jsonl is a shared cache with three users. Standardise on bge-m3, stamp each row with the model name, and refuse mixed cosine.
  Done when: a row from another model is ignored, and the store is rebuilt from the corpus alone.

- **wild — Let a generative model be the reranker, pointwise yes/no, before buying a cross-encoder** — FEATURE — value 4 — effort S — risk low — category: reranking
  Why: no reranker exists and none is installed, but qwen3.5:9b is. Scoring the top 10 candidates as "does this answer the query? yes/no" logprob costs no install. Mark an assumption: logprobs are exposed by the loopback server.
  Done when: on the replay set, rerank beats embedding-only recall@1, or it is dropped.

- **wild — Delete the zoo: one `sampo judge` verb used as classifier, critic and reranker** — CLEAN — value 4 — effort M — risk med — category: models
  Why: a yes/no question with a context pack and a calibrated margin covers intake type, steer checks, relevance and "did the user have to say this". One verb, one prompt shape, one eval.
  Done when: three existing call sites are rewritten onto `judge` and keep their exam scores.

- **wild — Make the whole improvement loop a single nightly command: `sampo night`** — FEATURE — value 4 — effort M — risk med — category: meta-miss
  Why: ceiling probes, replay of past misses, dedupe and index rebuild each want an idle-GPU slot. One command runs them in order and writes one page of results, so no part waits for the user to ask.
  Done when: a morning card shows what changed, with a zero-model fallback that writes "skipped: no GPU" and exits 0.

Next question: Which of the seven lexical lookups has a real synonym-miss in the closed-task history today, so the first seam migration is the one that measurably improves?
