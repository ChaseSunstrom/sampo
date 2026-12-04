# Brainstorm — lens: reliability

- **Trip a persistent circuit breaker per model stage** — FEATURE — value 5 — effort S — risk low — category: resilience
  Why: hooks are short-lived processes, so an in-memory timeout can't learn that Ollama is hung. At ~100 agents, each hook would pay the full deadline again. Earlier ideas give deadlines and typed fallbacks, but nothing remembers failures across processes.
  Done when: after 3 embed timeouts in 60 s, the next hook skips the embed stage in under 5 ms and logs "breaker open". It half-opens after the cooldown and recovers on one good call.

- **Inject faults with a chaos Ollama shim** — FEATURE — value 5 — effort M — risk low — category: testing
  Why: degrade-parity tests cover "Ollama absent" only. Real failures are a hang, a 500, truncated JSON, a wrong-dimension vector, NaN or zero vectors, and a model unloaded mid-call. assumption: none of these has a test today.
  Done when: a loopback shim injects each fault, and every lookup, cascade and critic returns its lexical or no-model result within budget with a named cause. Corrupt vectors are never cached.

- **Guard embed and rerank inputs against silent truncation** — FIX — value 4 — effort S — risk low — category: correctness
  Why: T-3753 showed Ollama silently cut prompts at 2048/4096. Embedders and rerankers truncate the same way. A long brief or lesson then gets a vector of its first slice, and no gate sees it.
  Done when: a fixture note over the embedder's context is chunked (or refused with a flag). A test fails if the returned token count is below the input's.

- **Serve the unembedded tail lexically** — FIX — value 4 — effort M — risk low — category: freshness
  Why: embedding at write time and cached vectors mean new notes, or notes written while Ollama was down, are invisible to semantic lookup. "Solved before" would miss the newest lesson.
  Done when: the index keeps a per-corpus watermark. A note written with the embedder off is still returned by `recall` through BM25 merge. A backfill job clears the tail when the embedder returns.

- **Run a loadability probe when a model is registered** — FIX — value 4 — effort S — risk low — category: routing
  Why: LFM3-1.7B is in Ollama but won't load on the installed llama.cpp. A profile with `purposes` tags would still be routable to it.
  Done when: registration or `sampo louhi models` sends a one-token request per profile and records loadable/unloadable with the stderr cause. `for_purpose` never returns an unloadable profile.

- **Verify the API contract per Ollama version** — SECURITY — value 3 — effort S — risk low — category: compatibility
  Why: Sampo builds native `/api/chat` bodies by hand (num_ctx fix). assumption: an Ollama upgrade can change field names or defaults without Sampo noticing.
  Done when: a probe keyed on `/api/version` checks the embed, chat and ps response shapes once per version. A mismatch drops the stage to degraded with "api drift: <field>" and Sampo files a task.

- **Pick the embedder already resident** — PERFORMANCE — value 4 — effort S — risk low — category: GPU contention
  Why: on 16 GB, a generator plus qwen3-embedding:8b can force a model swap of several seconds. That blows the hook budget and thrashes any running Smith job.
  Done when: `/api/ps` is read, and under a hook deadline the call uses the loaded embedder, or nomic if only the generator is resident. The vector stamp records which embedder was used, and mixed-space cosines are never compared.

- **Stamp each lookup with the tier that served it** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: when Ollama is absent, retrieval quietly drops to BM25 and nobody learns quality fell. A degraded-status card exists, but individual results are not tagged.
  Done when: each lookup records `semantic+rerank`, `semantic`, `lexical` or `none`. `sampo doctor` shows the 7-day share per tier, and an alarm fires when `lexical` exceeds a set share on a box that has Ollama.

- **Make pipeline stages kill-safe and resumable** — FEATURE — value 3 — effort M — risk med — category: durability
  Why: a hook killed at its deadline throws away the stages already run (retrieve done, rerank half done). The retry then pays again.
  Done when: each stage's output is memoised on hash(input, model digest, stage version). A SIGKILL mid-pipeline followed by a rerun reuses completed stages, which a test confirms by counting model calls.

- **Block adoption of a changed model behind a golden-query canary** — SECURITY — value 4 — effort M — risk low — category: regression
  Why: `ollama pull` can replace tags under the same name, and score thresholds for rerank margins, abstain and cascade escalation shift with the model. Digest stamping detects the change but not whether quality moved.
  Done when: on a digest change, 30 frozen query→expected-doc pairs and 30 frozen intake cases run before the model is routable. Below a floor, the previous digest stays pinned and a card says why.

- **Wild: scrub the vector store like a filesystem** — FEATURE — value 3 — effort M — risk low — category: integrity — wild
  Why: assumption: silent rot (partial writes, a stale vector after an edit, backend change) is the likeliest unseen retrieval failure. Nothing re-checks vectors after they are cached.
  Done when: idle GPU time re-embeds a random 2% of vectors per night and compares cosine to the stored vector. A drop below 0.99 flags the corpus for rebuild, and a deliberately corrupted vector is caught in a test.

- **Wild: keep a hook flight recorder** — FEATURE — value 3 — effort S — risk low — category: debugging — wild
  Why: hooks die by timeout and leave nothing. Replayable ledger lines are proposed for decisions, not for the stalled call.
  Done when: each hook appends stage timings to a small ring (≤2 KB per run, last 50 kept). A kill at the deadline leaves a record naming the stage in flight, and `sampo doctor` prints the last 5 stalls.

- **Wild: shed load by measured value when 100 agents contend** — PERFORMANCE — value 4 — effort L — risk med — category: scale — wild
  Why: the CPU goal is 10% at about 100 agents, and the GPU is single. A priority lease helps, but the priority is hand-set.
  Done when: each stage's past "was it used / did it change the outcome" rate becomes its shed priority. A simulated 100-agent burst drops the lowest-value stages first, hook p95 stays inside budget, and no gate stage is ever shed.

- **Wild: track abstain calibration with delayed labels** — FEATURE — value 3 — effort M — risk low — category: calibration — wild
  Why: a classifier that abstains well today drifts as briefs accumulate. The label arrives later (the user's undo, a reopened task), and today nothing compares the two.
  Done when: a rolling expected-calibration-error per slot is computed from outcomes. Above a threshold, the abstain margin auto-widens and a reversible log line says so.

Next question: which stage of the retrieve→rerank→classify pipeline fails *silently* today, and what is the smallest assertion that would make it fail loudly?
Next question: on this box, which Sampo process holds the GPU when two agents want it at once, and what does the loser do?
