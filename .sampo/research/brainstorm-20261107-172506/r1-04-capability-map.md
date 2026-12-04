# Brainstorm — lens: capability map

## Capability map: AI and pipelining in Sampo

Reference tools: Continue.dev and Cursor (embeddings plus reranker indexing), Aider (repo map), Greptile, LlamaIndex and Haystack (retrieve → rerank → generate pipelines), DSPy (compile prompts against a metric), RouteLLM and FrugalGPT (cascades), semantic-router, Promptfoo and Ragas (evals), Applitools and Chromatic (visual diff), Launchable (predictive test selection), mutation testers (Stryker, mutmut).

Ideas below are new relative to the decider-heavy list in the pack.

- **Add a local cross-encoder reranker stage to recall, which and callcards** — FEATURE — value 5 — effort M — risk low — category: retrieval
  Why: the pack says no reranker exists, and `recall.py`, `which.py` and `callcards.rank` are all lexical. `qwen3-embedding:8b` is installed, and a `qwen3-reranker` GGUF can be served through llama-server's rerank endpoint (assumption: it fits alongside the embedder in 16 GB).
  Done when: `sampo recall --rerank` beats BM25 on a frozen query set by a margin the exam prints, and it falls back to BM25 with no Ollama present.

- **Scan the repo for every ponytail ceiling and attach a probe to each** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: item 4 of the request. The notes "upgrade to embeddings if synonyms start to matter" never fire because nothing measures them.
  Done when: `sampo ceilings` lists every such comment with a probe, such as recall@k on a synonym-paraphrase set. It files a task automatically when a probe crosses its threshold.

- **Run an eval-gated index swap: bge-m3 vs nomic vs qwen3-embedding per corpus** — PERFORMANCE — value 4 — effort S — risk low — category: retrieval
  Why: Louhi already benches embedders on title-to-brief recall only. Lessons, decisions, research and inbox are different corpora.
  Done when: a per-corpus table of recall@1/@10 and latency exists, and the profile's `purposes: embeddings` routing picks the winner per corpus.

- **Pick the per-turn context pack by rerank under the 10 KB budget** — FEATURE — value 5 — effort M — risk med — category: context
  Why: hooks inject under a 10 KB budget. Today the choice is lexical, so the budget is spent on the nearest words rather than the most useful notes.
  Done when: an A/B on replayed sessions shows that injected notes were more often used (cited or acted on) than under lexical selection. The hook stays within its bench latency bar, using cached vectors only.

- **Add HyDE and query expansion for recall using the local generator** — FEATURE — value 3 — effort S — risk low — category: retrieval
  Why: terse or jargon queries fail on lexical stems. A small local model can write a hypothetical answer for the embedder to match against, at no frontier-token cost.
  Done when: recall@5 on a held-out paraphrase set rises, and expansion is skipped when Ollama is down.

- **Cluster the 325-item inbox by embedding and merge duplicates with a reranked near-dup review** — FEATURE — value 4 — effort S — risk low — category: intake
  Why: the pack names the 325-item inbox, and capture's duplicate check is lexical.
  Done when: `sampo inbox dedupe` proposes clusters with a representative title for each, applies nothing without a yes, and shows a measured precision on a labelled sample.

- **Run a small-to-large cascade with logged escalation for every local model job** — FEATURE — value 5 — effort M — risk med — category: routing
  Why: local calls are free and frontier tokens are scarce. Sampo already has purpose routing (T-3744) and per-profile scores.
  Done when: a job runs on the 4B model first, escalates when token-logprob or self-consistency confidence is low, and a report shows the frontier-token reduction at equal exam score.

- **Rank tests by predicted failure given the diff, using embedding similarity plus the run-cache** — PERFORMANCE — value 4 — effort M — risk med — category: tests
  Why: T-3711 shows test selection is function-keyed and fragile. A semantic fallback covers unseen or re-recorded classes, instead of running all ~416 modules.
  Done when: for a diff with no run-cache record, the selected set contains the test that later failed in ≥90% of replayed historical cases, with ≤30% of the suite selected.

- **Add a screenshot critic: a local VLM compares the render to the reference image and to a layout checklist before UI work is shown** — FEATURE — value 5 — effort M — risk med — category: UI QA
  Why: the user had to point out an empty grid slot (T-3755, "I shouldn't even need to say stuff like that"). The Board has a reference board look.
  Done when: the critic catches the planted empty-slot, overlap and clipped-label fixtures in a corpus, and a task cannot close UI work without its verdict. It skips with a stated reason when no VLM is installed.

- **Compile a steer rubric: embed every stored steer and score each draft against the nearest ones before showing** — FEATURE — value 5 — effort M — risk med — category: feed-forward
  Why: there are dozens of standing steers, and the user keeps restating them. The checker asks "which stored steers does this output touch, and does it comply?" with no failure as trigger.
  Done when: replaying known past misses (the empty slot, CPU regression) retrieves the matching steer in the top 3, and the critic flags the violation before close.

- **Add a pre-mortem pass from a local model: list the three likeliest user corrections, with retrieval over past corrections** — FEATURE — value 4 — effort S — risk low — category: feed-forward
  Why: the pack's through-line is that Sampo improves only after a named miss.
  Done when: for 20 past tasks, ≥40% of the user's actual later corrections appear in the predicted list, and the predictions are shown at plan time.

- **Calibrate every LLM-judge arm against held-out human verdicts and report agreement before it may gate** — CLEAN — value 3 — effort M — risk low — category: eval
  Why: second reads, the reviewer, the cold reads and the screenshot critic would all be model judges with no stated reliability.
  Done when: each judge has a Cohen's kappa against labelled cases printed in `sampo doctor`, and a judge below the floor is advisory only.

- **wild — Train a tiny DSPy-style prompt optimizer over Sampo's own prompts against the exam metric** — FEATURE — value 4 — effort L — risk med — category: self-tuning
  Why: assumption: prompts for second, reviewer and intake were hand-written. Exams already exist as a metric, and local inference is free overnight.
  Done when: one prompt is auto-rewritten with a held-out exam gain, and the diff is shown for approval.

- **wild — Add a semantic response cache for local calls: near-identical prompts replay a verified earlier answer** — PERFORMANCE — value 3 — effort S — risk med — category: pipelining
  Why: local calls repeat across lanes (about 100 agents), and the CPU goal is 10%.
  Done when: the hit rate and the answer-agreement rate are both reported, and a hit never serves an answer from a differing file state.

- **wild — Keep a "ghost reviewer" fleet that reads each merged diff against the user's last 90 days of corrections and writes the objections as a file the user may never see unless they're severe** — FEATURE — value 4 — effort M — risk low — category: feed-forward
  Why: the user shouldn't have to be the critic. An unattended specialist pipeline of retrieve → critique → rerank → threshold surfaces only the top finding.
  Done when: on replayed merges it re-finds ≥1 later-reported miss per 10 merges at ≤1 false alert per 20.

Next question: Which of the lexical lookups has the highest query volume per session, so the first reranker lands where it saves the most?
Next question: What is the real VRAM and latency cost of keeping the embedder, reranker, VLM and a 9B generator resident together on the 16 GB card, and which should swap?
