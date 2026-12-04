# Brainstorm — lens: unspoken needs

- **Ceiling ledger: scan every "if X starts to matter" note and give it a live measure** — FEATURE — value 5 — effort M — risk low — category: meta-miss
  Why: the pack says each lookup module carries a ponytail note naming embeddings as the upgrade, and "nothing measures whether those ceilings bind, so none has ever fired." The user's complaint is that nothing improved until they asked.
  Done when: `sampo ceilings` lists every such comment with file:line, a metric command and its current value. It exits nonzero and files a task when one crosses its threshold, and a test plants a fake ceiling and sees it fire.

- **Retrieval replay bench: lexical vs embedding vs hybrid+rerank on real past queries** — FEATURE — value 5 — effort M — risk low — category: retrieval
  Why: recall.py, which.py, callcards.rank and capture dedupe are all lexical, and T-3761 (hybrid retrieval) is only captured. Embedders and generators are already installed locally. Assumption: past `fm recall` and `which` queries are logged or can be rebuilt from closed briefs (title to body).
  Done when: one command prints recall@1/@5 and p95 latency per module and arm. The default switches to an arm only when it beats lexical by a stated margin on held-out queries.

- **Local reranker stage using a generative model as a pointwise judge** — FEATURE — value 4 — effort M — risk med — category: reranking
  Why: no reranker exists, and no dedicated reranker model is installed (only embedders and generators). qwen3.5-4b can score top-20 candidates for free. Assumption: a 4B model's judgements beat bge-m3 cosine on Sampo's own queries.
  Done when: rerank is a flagged stage after retrieval, runs under a stated latency cap, and falls back to the retrieval order without Ollama. The replay bench shows its delta.

- **Mine the user's steers into a pre-ship rubric run by a cheap critic** — FEATURE — value 5 — effort M — risk med — category: feed-forward quality
  Why: the standing-rules list holds dozens of steers, and the user said "I shouldn't even need to say stuff like that" about an empty grid slot. Today steers are only remembered, not applied as checks before output is shown.
  Done when: at task close, a local model grades the diff or screenshot against the top relevant steers (retrieved by embedding). The close output lists each steer as "checked: pass" or "flagged", and a seeded violation is caught.

- **Embedding-based "has the user said this before?" check at intake** — FEATURE — value 4 — effort S — risk low — category: intake
  Why: the user's asks repeat in class (UI flaws, CPU, "never did that either"). Embedding the new ask against past steers and misses surfaces the prior one before work starts. Assumption: the steer text is already stored with ids.
  Done when: intake of a request whose paraphrase matches a stored steer attaches that steer to the brief, shown in the plan.

- **Wild: Predicted-correction preview ("the user would say…")** — FEATURE — value 4 — effort M — risk med — category: pre-mortem
  Why: assumption: the history of user messages after closes (pushbacks) can be retrieved by similarity to the current diff and summarised. The model drafts "likely objection: X" and Sampo checks X before showing. This is the unspoken need behind "without needing failures first."
  Done when: on replayed historical closes, the predictor's top objection matches a real later pushback above a stated rate, with a no-model arm for comparison.

- **Cascade runner: small model first, escalate on low margin, log every escalation** — FEATURE — value 4 — effort M — risk low — category: pipelines
  Why: frontier tokens are scarce and local ones are free. Reviewer lenses, flaky triage and diagnosis could try qwen3.5-4b, then 9b, then gpt-oss:20b, then frontier, and stop at an agreement threshold.
  Done when: a shared helper takes stage list, confidence rule and fallback. It reports frontier-token saving per job on a fixed task set, and works with only the frontier stage when Ollama is absent.

- **Inbox dedupe and clustering of the 325 items by embedding, proposing merges** — CLEAN — value 3 — effort S — risk low — category: backlog
  Why: the pack cites a 325-item inbox, and moonscale already dedupes with embeddings, so the code path exists. Many "Later from T-…" items overlap.
  Done when: `sampo inbox dups` lists clusters with similarity, a merge is one confirmed command, and nothing is auto-closed.

- **Context-injection packer: rank candidate notes by embedding and rerank under the 10 KB budget** — PERFORMANCE — value 4 — effort M — risk med — category: hook context
  Why: per-turn injection has a fixed 10 KB budget and lexical selection. Vectors can be precomputed so the hook only reads a cache. Assumption: the hook can read vectors.jsonl within its latency budget.
  Done when: bench_hooks shows no p95 regression, and on a replay set the injected lessons contain the one later cited more often than with lexical selection.

- **Screenshot critic against the reference image for UI work** — FEATURE — value 4 — effort L — risk med — category: visual QA
  Why: the user found an empty grid slot himself/herself... (T-3755 captured). A vision-capable local model, or a cheap pixel check for empty cells and overflow, can compare the screenshot to the reference before showing.
  Done when: a planted empty-slot layout fails the gate, the good layout passes, and with no vision model it uses pixel heuristics only.

- **Wild: Self-upgrading retrieval — Sampo opens its own PR when a ceiling binds** — FEATURE — value 4 — effort L — risk high — category: meta-miss
  Why: builds on the ceiling ledger. When the measure crosses its threshold, a lane implements the named upgrade, re-runs the replay bench and proposes it for the user's yes only if it wins. Assumption: the upgrade steps are small enough for Smith.
  Done when: in a fixture, a fake ceiling crossing produces a branch with a bench-proven change and a human-readable evidence note.

- **Wild: Self-consistency vote on briefs — three cheap local plans, flag where they disagree** — FEATURE — value 3 — effort M — risk low — category: plan quality
  Why: disagreement among free samples marks the ambiguous parts of a request, which is where the user later says "that's not what I meant." Surface those as questions in the plan.
  Done when: the plan for a seeded ambiguous ask lists the disagreement point, and a clear ask lists none.

- **Wild: "Free-token dividend" meter — what local stages saved in frontier tokens, per pipeline** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: the stated constraint is that frontier tokens are scarce, but nothing shows what the local stages return. It also tells the user whether cascades and reranking earn their keep, without them asking.
  Done when: `sampo doctor` prints tokens avoided per stage over 7 days, computed from logged calls rather than estimated.

- **Flaky-test and failure triage retrieval over the run cache** — FEATURE — value 3 — effort M — risk low — category: diagnosis
  Why: the pack notes a function-keyed run cache and many load-time flakes (e.g. test_check_paths). Embed failure output, match it to past fixed failures and show the prior fix.
  Done when: replaying known past failures shows the right prior task in the top 3 above a stated rate.

Next question: Which of Sampo's existing lookups actually has the worst measured retrieval miss today, and is the query log needed to know it already being kept?

Next question: Which of the user's past steers could be checked mechanically (pixels, timings, counts) instead of by a model critic?
