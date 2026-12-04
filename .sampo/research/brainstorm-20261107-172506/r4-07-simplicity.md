# Brainstorm — lens: simplicity

- **Delete what each upgrade replaces, in the same task** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Why: recall.py, which.py, callcards.rank and find --rank each carry their own lexical code and a ponytail note. Semantic retrieval (T-3761) will add a layer beside them unless deletion is required.
  Done when: the hybrid-retrieval task's diff removes more lines than it adds, and a test fails if the old BM25 path is still importable once the shadow window has passed.

- **Cap the inbox with backpressure** — FEATURE — value 4 — effort S — risk med — category: inbox
  Why: 325 open items, 30+ "Later from" deferrals. Capture only ever adds, so triage cost keeps growing.
  Done when: once open items reach N (default 60), a new capture must merge into or retire the lowest-value item, which `sampo next` names. Nothing is deleted: displaced items go to not-yet.md with their blocker, as the standing rules require.

- **Give every capability the same eval row** — CLEAN — value 4 — effort M — risk med — category: evals
  Why: Louhi bench, the embedder recall@k bench, moonscale dedupe, the exam kinds, the SWE/TB harnesses and the retrieval "would it have caught it" replays each have their own fixtures. A ceiling probe is too costly to write when every one needs its own harness.
  Done when: one jsonl row shape `{corpus, input, expect, source_task}` and one runner serve at least three existing benches, and a new probe is a one-line row.

- **Lint that local-model output only picks from a menu** — SECURITY — value 4 — effort S — risk low — category: model safety
  Why: cheap local stages (classify, rerank, critic) are about to multiply. A weak model's free text reaching Edit or Bash is the cheapest injection path, and retrieved lessons are untrusted text.
  Done when: a static check fails any stage whose return type is a string that flows to a shell, file write or prompt for a tool-using agent. Stages may only return enum, index or score.

- **Make local stages unable to reach the network** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: the pack's constraint is that nothing is sent without an explicit setting, and notes and vectors are sensitive.
  Done when: the embed, rerank and classify modules import no network client except the loopback Ollama or llama-server helper. An import-lint test enforces this, and the loopback helper refuses non-127.0.0.1 hosts.

- **Cap every Sampo-written prompt by tokens** — PERFORMANCE — value 3 — effort S — risk low — category: prompt diet
  Why: small models (4B, 9B) are the cheap stages, and long prompts cost them quality and latency. The num_ctx truncation bug (T-3753) showed prompts already outgrow defaults.
  Done when: a test measures every Sampo prompt template against a budget (default 400 tokens, with listed exceptions) and fails on growth.

- **Return one Verdict shape from every model-backed verb** — CLEAN — value 4 — effort M — risk low — category: API
  Why: lookups, the classifier, critics and routing each invent their own outputs. Abstain, tier, confidence and degraded-reason are therefore added case by case.
  Done when: all such verbs return `{answer, confidence, tier, abstained, degraded_reason}`. `--json` prints it, and a contract test runs with and without Ollama.

- **Embed titles and first lines only; fetch bodies on demand** — PERFORMANCE — value 3 — effort S — risk low — category: retrieval cost
  Why: bge-m3 over 5k+ research and task notes is the largest embed bill, and the 10 KB hook budget wants short items anyway.
  Done when: recall@10 on the replay bench is within 2 points of full-text embedding at no more than a quarter of the index time and size.

- **Replace "ask" with a default that stands unless vetoed** — FEATURE — value 4 — effort M — risk med — category: autonomy
  Why: the standing rules say never block on rules, gates or process questions, and the user dislikes needing to say things.
  Done when: every non-outward choice carries a model-proposed default and a stored veto window. A veto is one keystroke (`sampo no <id>`) and is logged as a regret label.

- **Wild: write pipeline stages as plain `stdin → JSON-lines` programs** — FEATURE — value 3 — effort M — risk med — category: pipelining
  Why: assumption: retrieve → rerank → classify → verify is hard to test and swap when stages are Python imports. Stages that work with `cat fixtures | stage | stage` can be replaced by any language or model, run in parallel, and checked with golden files.
  Done when: one existing flow (intake classify) runs as a three-stage shell pipe, its golden-file test passes, and swapping the middle stage needs no code change.

- **Wild: freeze each injected context pack as a readable file** — FEATURE — value 3 — effort S — risk low — category: context
  Why: assumption: the per-turn 10 KB injection is currently only diagnosable by rerunning retrieval.
  Done when: each turn's injection lands in one small file (ids, scores, tier), and `sampo why-injected` prints it. This is also the replay bench's free dataset.

- **Wild: add a one-word health lamp to every hook, and nothing else** — FEATURE — value 2 — effort S — risk low — category: DX
  Why: assumption: users and agents cannot tell "no models", "slow model" and "healthy" apart, so degradation goes unnoticed until someone asks.
  Done when: `sampo status` prints one word per stage (up, slow, off). The hook path stays under the existing latency budget, and with Ollama stopped the word flips within one call.

- **Move stale deferrals out of the way with a re-open trigger** — CLEAN — value 3 — effort S — risk low — category: backlog
  Why: about 30 deferred "Later from T-07xx/08xx" items name no check that would reopen them. Standing rules forbid killing ideas, so they go to not-yet.md with a blocker.
  Done when: each deferred item has a one-line trigger, such as a measure or a capability that arrives. The sweep re-lists only the ones whose trigger holds, and the open-work view shrinks.

Next question: which single stage, if removed, would the user notice first? Only that stage needs the measure and the lamp before the others.
Next question: how many lines of lexical or classifier code can be deleted if the zero-model arm loses on only one corpus?
