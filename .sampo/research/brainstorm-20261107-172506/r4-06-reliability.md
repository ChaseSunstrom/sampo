# Brainstorm — lens: reliability

Lens: reliability. These ideas avoid the registered-ceiling, circuit-breaker, vector-stamp, deadline, degrade-parity, record/replay and kill-safe ideas already listed.

- **Evaluate retrieval leave-one-out** — FIX — value 5 — effort S — risk low — category: eval integrity
  Why: Louhi's retrieval baseline and the embedder bench use closed briefs as both index and queries. Unless each query's own brief and its near-duplicates are excluded, recall@1 is inflated and no ceiling ever looks binding. Assumption: the bench doesn't exclude them today.
  Done when: a test plants a query whose answer is only its own brief, and the bench reports a miss, not a hit.

- **Assert metamorphic invariants on every model stage** — FEATURE — value 4 — effort M — risk low — category: test quality
  Why: assumption: the stages have no oracle on live data. Properties still hold: paraphrase keeps top-1, adding an irrelevant doc doesn't change the ranking, candidate order doesn't change the rerank, a classifier's label is stable under whitespace.
  Done when: `sampo louhi invariants` runs these against recall, which and the intake classifier, and fails when a seeded order-sensitive rerank is swapped in.

- **Quarantine queries of death** — FIX — value 3 — effort S — risk low — category: fault isolation
  Why: assumption: an input that stalls or crashes a stage (an oversized brief, odd bytes, a runaway generation) is retried every turn, which burns the hook budget each time.
  Done when: an input that times out twice gets its hash quarantined, is served by the lexical path with a logged reason, and is retried once after the model digest changes.

- **Validate embedder output before it is cached** — FIX — value 4 — effort S — risk low — category: data integrity
  Why: a partly loaded model or a server error can return a zero vector, NaN, a wrong dimension or identical vectors for different texts. These get written to vectors.jsonl and silently poison every later cosine.
  Done when: a stub embedder returning NaN or a constant vector is rejected, nothing is written, and doctor names the stage.

- **Run an error budget per model stage** — FEATURE — value 4 — effort M — risk med — category: SLO
  Why: the circuit breaker covers outages only. A stage that answers but is wrong more often, such as a critic or rerank whose agreement with the zero-model arm falls, needs a burn-rate rule: when its budget is spent, auto-demote it to shadow.
  Done when: a simulated degraded reranker is demoted within N calls and the ledger records the burn.

- **Swap retrieval indexes by generation with auto-rollback** — FEATURE — value 4 — effort M — risk med — category: safe rollout
  Why: switching embedders (bge-m3, nomic, qwen3-embedding) means re-embedding. Build the new generation beside the old, flip an atomic pointer only after the golden queries pass, and flip back if live shadow disagreement spikes. The pointer is written by rename, so a crash mid-build leaves the old index serving.
  Done when: killing the builder at a random point leaves lookups on the old generation, and an injected bad generation reverts itself.

- **Add supersession edges so stale lessons lose** — FEATURE — value 4 — effort M — risk med — category: temporal correctness
  Why: retrieval ranks by similarity, but a lesson can be contradicted by a later decision or steer, and a reranker will happily inject the outdated one. Assumption: no supersedes link exists.
  Done when: for a planted old lesson and a newer contradiction, the injected pack contains only the newer one, and `sampo recall --why` shows the supersession.

- **Supervise local model processes** — FIX — value 4 — effort M — risk low — category: process health
  Why: with a resident broker, llama-server and Ollama, killed agents leave orphans and leaked VRAM. A leaky resident process also grows over a long run. The supervisor needs a restart budget so it doesn't flap.
  Done when: killing an agent mid-call leaves no orphan model process after N seconds, and a memory-hog stub is restarted at most K times.

- **Verify the model servers' network exposure** — SECURITY — value 3 — effort S — risk low — category: loopback
  Why: llama-server and custom 127.0.0.1 endpoints are only safe while they stay bound to loopback. One `--host 0.0.0.0` in a profile and the box is serving retrieval over the LAN.
  Done when: session start fails soft (model layer off, with a reason) if any registered endpoint listens on a non-loopback address.

- **Declare postcondition checks per stage** — FEATURE — value 3 — effort M — risk low — category: stage contracts
  Why: each stage in a pipeline gets a cheap deterministic checker, such as a plan mentioning a file that exists, a classifier label in the enum, or a rerank being a permutation of its input. Failing a check falls back to the previous tier.
  Done when: a stage returning an invalid output is caught and replaced, and the log shows which check fired.

- **Fingerprint resident models hourly (wild)** — SECURITY — value 3 — effort S — risk low — category: drift
  Why: assumption: a re-pull, a quantization swap or a corrupt GGUF changes behavior with no signal. An idle lane runs a fixed prompt with temperature 0 and stores a hash of the top logprobs per model.
  Done when: replacing a model's weights with a different quantization flips its fingerprint and files a task.

- **Plant decoy notes in a sandbox corpus (wild)** — FEATURE — value 3 — effort M — risk low — category: adversarial eval
  Why: assumption: the reranker's resistance to stale, near-duplicate or subtly wrong notes has never been measured. Clone the corpus, add decoys, and score how often they outrank the truth.
  Done when: a decoy-win rate per lookup is printed and gated against a threshold.

- **Brown out the box on purpose (wild)** — PERFORMANCE — value 4 — effort M — risk low — category: soak
  Why: the stated target is 10% CPU at about 100 agents. `sampo brownout 30` cgroup-limits CPU and VRAM and replays a recorded multi-agent session to show which stages miss deadlines first.
  Done when: the report ranks stages by deadline misses at 30% and 60% capacity, and the zero-model path stays inside the hook budget.

- **Put idempotency keys on model-stage side effects** — FIX — value 3 — effort S — risk low — category: duplicates
  Why: a retried or double-fired hook can append duplicate ledger lines, inject twice or file duplicate tasks. Assumption: only some paths dedupe.
  Done when: firing the same hook payload twice produces one effect, with the second logged as a replay.

Next question: which stages have a path where a model failure is silent and indistinguishable from "nothing to report", and what is each stage's failure signal today?
Next question: what happens to every registered model profile when the machine has a different GPU or none, and has that been exercised on a second box?
