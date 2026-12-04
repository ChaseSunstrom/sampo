# Brainstorm — lens: capability map

- **Tool-output digester before the frontier sees it** — FEATURE — value 5 — effort M — risk med — category: token savings
  Why: frontier tokens are scarce and local models are free. Test logs, diffs and tool results go into context raw; the compact-output rollout (T-0828) is rule-based, not model-based.
  Done when: a 50 KB failing-test log reaches the frontier as under 2 KB (failing assertion, file:line, error class), and a replay shows the same diagnosis on 20 recorded failures.

- **Learned synonym map for the lexical path** — FEATURE — value 4 — effort S — risk low — category: degrade-clean retrieval
  Why: the constraints require clean degradation without Ollama, and BM25 over stems is the fallback. Mine a term-to-term table from steers, brief titles and bge-m3 neighbours once, then expand queries with it, so synonyms help with no GPU.
  Done when: on the replay bench, no-Ollama recall@5 rises measurably over plain BM25 with the table on, and `sampo which` finds the verb for 10 paraphrased queries it misses today.

- **Structure-aware chunking per corpus** — FEATURE — value 4 — effort M — risk low — category: retrieval quality
  Why: assumption: briefs, decisions and research notes are embedded whole or by length. Chunking by heading for markdown, by function for code, and by field for ledger lines is what Cursor and Aider's repo map do.
  Done when: a chunk-strategy flag is benched against whole-document embedding on the same queries, and the winner per corpus is recorded.

- **Federated lookup with a corpus router** — FEATURE — value 4 — effort M — risk low — category: retrieval
  Why: lessons, decisions, research, briefs, cards and verbs each have their own lookup. A user asking "have we done this?" shouldn't have to know which store to hit. A tiny router picks the corpora, then one rerank merges the results.
  Done when: one query returns a merged top-5 labelled by source, and routing accuracy over 50 labelled queries is reported.

- **Stuck-agent detector from action embeddings** — FEATURE — value 4 — effort M — risk low — category: agent supervision
  Why: the loop and negative-label notes show that spinning sessions waste tokens. Embedding consecutive tool calls and flagging cosine above a threshold over N steps catches semantic repeats that exact-match loop checks miss.
  Done when: replayed traces of 10 known loops each trigger within 8 steps, with zero alarms on 50 healthy sessions.

- **Mutation-score check on red-first tests** — FEATURE — value 4 — effort M — risk med — category: feed-forward quality
  Why: gates trust that a test fails without the change, but not that it would catch a nearby wrong change. A cheap local model proposes 5 plausible mutants of the diff, and the new test must kill at least 3 of them.
  Done when: a deliberately weak test (assert True) is rejected, and a strong one passes in under 60 s of local compute.

- **Prompt-regression matrix for Sampo's own prompts** — FEATURE — value 4 — effort M — risk low — category: eval (promptfoo-style)
  Why: Sampo has many prompts (second, reviewer, moons, intake) and many model profiles, with purpose routing just added. There is no per-prompt, per-model assertion grid to say which prompt breaks on which model.
  Done when: `sampo louhi prompts` prints a prompt × model pass grid, and a deliberately broken prompt turns its row red.

- **Active-learning question batcher** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: the user hates having to say things. When classifiers are uncertain, rank the lowest-margin decisions across all slots and ask at most 3 sharp questions per day, with each answer becoming a label.
  Done when: the daily batch is capped at 3, each answer is stored as a training label, and later margins on similar items measurably rise.

- **Prompt compression of injected context** — PERFORMANCE — value 3 — effort M — risk med — category: token savings
  Why: LLMLingua-style pruning with a local model could fit more useful notes into the 10 KB hook budget. Assumption: the budget currently truncates by source rather than by information content.
  Done when: at equal bytes, the compressed pack beats the plain pack on a held-out "was the needed lesson present" check.

- **Keep-warm and prefix-cache policy for local models** — PERFORMANCE — value 3 — effort S — risk low — category: local serving
  Why: assumption: per-call cold loads and re-ingested stable preambles waste seconds on a 16 GB card that holds several models. Use `keep_alive` tuning and a stable prefix ordering so llama.cpp's prompt cache hits.
  Done when: p50 latency for the second identical-prefix call drops at least 40%, measured in the bench.

- **Graph plus vector retrieval across decisions, tasks and commits** — FEATURE — value 4 — effort L — risk med — category: GraphRAG
  Why: the ledger already links steers, tasks, lessons and merges. Expanding a vector hit along those edges ("this lesson came from that failure on that commit") answers why-questions that flat similarity can't.
  Done when: for 20 "why does X exist" questions, graph expansion finds the originating task in at least 80% of cases, against a measured flat-search rate.

- **Synthetic-user UI explorer (wild)** — FEATURE — value 4 — effort L — risk med — category: visual QA
  Why: wild. The user spotted the empty grid slot by eye. A local VLM persona clicks through the web UI at three viewport sizes and reports anything odd (empty slots, overflow, dead controls) before the user opens it.
  Done when: replaying the 2026-11-07 TESTS-panel flaw is caught by the explorer with no hint.

- **Hard-negative museum for the reranker (wild)** — FEATURE — value 3 — effort M — risk low — category: eval
  Why: wild. Every time a retrieved item was injected but unused, or a user steer was missed, store the (query, wrong item, right item) triple. Over time this becomes a reranker training and regression set that no off-the-shelf benchmark has.
  Done when: the museum has at least 100 triples from real sessions, and a reranker change must beat the prior one on it to ship.

- **Capability-gap census against rival tools (wild)** — FEATURE — value 3 — effort M — risk med — category: self-audit
  Why: wild. The user asked "how come you never did that?" because no one had listed what Aider, Cursor, Greptile, Continue and Cody ship. A scheduled local pass reads their public changelogs and files "Sampo lacks X" with a measure attached, so the gap list is never user-triggered.
  Done when: one run files at least 5 grounded gap items, each with a link to its source and an attached probe.

- **Dual-embedder disagreement queue** — FEATURE — value 3 — effort S — risk low — category: retrieval QA
  Why: bge-m3 and qwen3-embedding are both installed. Where their top-3 sets diverge sharply on a real query, that query is likely ambiguous or poorly indexed. Queue those for labelling at zero extra cost.
  Done when: the nightly job lists the 10 most divergent queries, and labelling them yields a measured fix rate.

Next question: Which of these lookups has any recorded query log today, since retrieval ideas can't be benched without real past queries and gold answers?
Next question: What is the actual per-call VRAM and latency cost when an embedder, a reranker and a generator must all be resident on the 16 GB card during a live session?
