# Brainstorm — lens: reliability

- **Pin every vector to its model digest and refuse cross-model cosine** — FIX — value 5 — effort S — risk low — category: retrieval integrity
  Why: vectors.jsonl is shared by Louhi, moonscale and the bench, with three installed embedders (qwen3-embedding:8b, bge-m3, nomic). An Ollama update or a swapped model silently makes old and new vectors incomparable, so the cosine is garbage and nothing errors.
  Done when: a test that re-embeds with a different model digest finds the old rows unused (re-embedded or skipped, never compared) and logs one named reason.

- **Replace the shared jsonl vector cache with a concurrent-safe store** — FIX — value 4 — effort M — risk med — category: state safety
  Why: with a 100-agent CPU goal, many lanes append to research/models/vectors.jsonl at once. Interleaved or torn lines are the classic failure. Assumption: appends are not yet locked.
  Done when: 16 parallel writers embedding overlapping texts leave zero malformed rows and zero duplicate keys, and a killed writer leaves the store readable.

- **Shadow lexical against semantic on live lookups and log disagreements before switching** — FEATURE — value 5 — effort M — risk low — category: safe rollout
  Why: no ponytail ceiling has ever been measured, so switching recall, which and callcards to embeddings blind could regress them. The user wants quality without a failure as the trigger.
  Done when: `sampo recall` in shadow mode writes a per-query lexical vs hybrid top-k diff, and a report gives the agreement rate and the cases where only one arm hit the later-used item.

- **Give every model call a deadline and a typed fallback, with the budget passed down the pipeline** — FIX — value 5 — effort M — risk low — category: latency
  Why: the hooks have a latency budget and a 10 KB cap, and a cold Ollama model load takes seconds. A rerank stage that stalls on GPU contention would blow a hook.
  Done when: with Ollama stopped or the model busy, each hook still returns inside its bench bar using the lexical result, and the receipt names the cause (down, cold, busy, timeout).

- **Run one degrade-parity contract suite with and without Ollama** — CLEAN — value 4 — effort S — risk low — category: testing
  Why: the constraint is that every feature must degrade cleanly without a GPU. Each new stage tends to test only its happy path.
  Done when: one parametrised suite runs every semantic entry point in both modes in CI, and a stage that raises or returns an empty result in no-model mode fails the build.

- **Coalesce embed and rerank calls through a single-flight queue with a GPU lease** — PERFORMANCE — value 4 — effort M — risk med — category: scheduling
  Why: a 16 GB card shared by embedder, reranker, a 9B generator, SWE-bench runs and Smith can OOM or thrash when everything arrives at once. Assumption: no arbiter exists.
  Done when: 50 concurrent identical embed requests cause one backend call, and a load test with a generator and an embedder resident never produces a model-load OOM.

- **Treat retrieved lessons as untrusted data and screen them before injection** — SECURITY — value 4 — effort S — risk low — category: injection
  Why: semantic retrieval pulls in more text from research and briefs. Anything that came from a tool result or repo file, retrieved then injected into a turn, is a prompt-injection channel. T-0791 is deferred.
  Done when: a planted "ignore previous instructions" lesson is retrieved but is fenced or dropped at injection, and the drop is logged.

- **Track critic precision and auto-demote critics that cry wolf** — FEATURE — value 4 — effort M — risk low — category: false alarms
  Why: pre-show critics (UI, steer rubric, pre-mortem) will add friction if noisy, and the user's complaint is about misses, not about noise they would then be buried in. Assumption: critics will be added.
  Done when: each critic has a rolling precision against the user's accept/override outcome, and one below the floor drops to advisory-only with a ledger line.

- **Replay the user's past misses as a held-out "would Sampo have caught it first" suite** — FEATURE — value 5 — effort M — risk low — category: regression
  Why: the UI grid gap, the CPU regression and the missing embeddings were each noticed by the user. Without a replay suite the same classes recur.
  Done when: each past named miss (T-3755, T-3757, T-3761, T-3753) has a fixture, and the suite fails if the pre-ship pipeline would have passed the original bad state.

- **Alarm when a cascade's escalation rate leaves its band** — FEATURE — value 3 — effort S — risk low — category: drift
  Why: a cascade that escalates 5% today and 60% tomorrow, or never, means the small model drifted or the threshold is wrong, and frontier tokens quietly go up.
  Done when: a synthetic shift in the margin distribution trips a named alert in `sampo doctor` within one window.

- **wild — Fuzz the stack by swapping in a deliberately worse embedder** — FEATURE — value 3 — effort S — risk low — category: robustness
  Why: wild. If a downgraded embedder changes no verdict in the exam, the semantic layer isn't earning its place. If everything collapses, there is a single point of failure.
  Done when: the exam runs with a random-vector embedder and the scorecard prints the delta per consumer.

- **wild — Bisect retrieval quality across git history** — FEATURE — value 3 — effort M — risk low — category: regression
  Why: wild. Hybrid retrieval will quietly degrade as the corpus grows to 2.8k research files. Replaying a fixed query set at past commits finds which change broke it.
  Done when: a command prints the commit where recall@10 on the fixed set first dropped more than 3 points.

- **wild — Deterministic mode with a variance flake detector** — FEATURE — value 3 — effort M — risk med — category: determinism
  Why: wild. Self-consistency and cascades use sampled models, so a gate that passes one run and fails the next erodes trust. Running each model gate three times at temperature 0 and a seed separates a real fail from noise.
  Done when: a gate that disagrees across seeded runs is reported as flaky rather than red or green.

Next question: Which of the semantic stages can be wrong silently (returning plausible but irrelevant context) rather than loudly, and what ground truth would detect that without the user?
Next question: What is the real failure behaviour of the shared Ollama when two jobs ask for different models on 16 GB, and has anyone measured it?
