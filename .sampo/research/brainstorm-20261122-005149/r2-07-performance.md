# Brainstorm — lens: performance

- **Cap subagent context at one line + diff hash; refuse launch above 8k tokens** — PERFORMANCE — 5 — M — low — context
  Why: user's own PERF asks ("One short startup line for fm-* agents", "Short task and lane views for subagents") show the 180k re-read is the dominant cost; current briefs still carry the lead's project block. A hard cap forces the compact view to be the only path.
  Done when: a bench run shows every fm-* subagent launch carries ≤ 8k tokens of context; a 20k brief is refused at spawn with a one-line reason.

- **Overlap review and land instead of serializing** — PERFORMANCE — 5 — M — med — throughput
  Why: Pillar 1 says "never idle while a gate, build, pipeline or review runs"; today the lane waits for review → fix → accept → land in sequence. Starting the land pre-flight (CI, trunk sync, train slot reservation) while the fix round runs cuts wall-clock per lane by ~30–50%.
  Done when: a 5-lane bench shows land-start no later than fix-round round-1 end; total wall-clock per lane drops ≥25% vs the serialized baseline.

- **Speculative N+1: launch the next chore while N's gate is still running** — PERFORMANCE — 4 — M — med — throughput
  Why: Gates, builds and reviews are the idle windows. If the next independent task's brief is ready (dependency graph says so), launching its builder while the current gate runs hides the latency. The pack notes `sampo run --parallel` exists but is not wired to the lead's chore sequence.
  Done when: in a 3-task batch, total wall-clock is ≤ sum of (build times) not sum of (build + gate + review); the Board shows overlapping lanes.

- **Cache chore verdicts keyed by tree-hash + diff, skip re-run on unchanged tree** — PERFORMANCE — 4 — S — low — cost
  Why: User's PERF ask: "Auto-evidence recognises more command shapes: a test command already run green at the same tree is recorded as evidence without a re-run; 81 of 485 evidence calls re-ran an identical test." Generalize: any chore whose input (tree hash + scope diff) is unchanged returns the cached verdict in one call.
  Done when: a re-run of the same tree skips ≥70% of evidence and review calls; the cache hit rate is shown on the Board.

- **Batch independent chore launches into one headless `sampo run` with a single context load** — PERFORMANCE — 4 — M — low — cost
  Why: Each independent chore (briefing, reviewer prep, fix dispatch) currently re-reads ~180k. Batching 3–5 independent chores into one `sampo run --parallel` call with a shared, compacted context load amortizes the read. The pack confirms `sampo run` works headless; wiring the lead's chore list into it is the missing step.
  Done when: a 5-chore batch makes one context load, not five; token usage for the batch is ≤ 1.5× a single load.

- **Pre-warm the headless worker pool and warm-cache model connections** — PERFORMANCE — 3 — S — low — latency
  Why: Pillar 1: "never idle." The first builder launch after an idle gap pays a cold-start cost (model load, session init). A resident idle worker pool (2–3 slots) on the JARVIS local box eliminates the first-launch delay for the next lane.
  Done when: time-to-first-token for a new lane is ≤500 ms when a worker is pre-warmed vs ≥3 s cold.

- **Adaptively skip the fix round when review confidence is high** — PERFORMANCE — 4 — M — med — cost
  Why: User's words: "Process cost scales with risk… why isn't there a faster way?" If the review lens returns zero findings and the diff is small (<50 lines), a fix round is pure waste. A confidence threshold (e.g., zero findings + small diff + no new files) skips the round entirely.
  Done when: ≥40% of low-risk lanes skip the fix round; the skipped fraction and its measured cost saving are shown on the Board.

- **Predict trunk red before accept; route to a card checker instead of a full re-review** — PERFORMANCE — 4 — M — med — cost
  Why: Trunk red currently blocks closes (T-5718: "blocks the closes of T-3265 and T-3510"). If the accept gate can run a cheap pre-check (the card checkers that cover the changed files) before the full review, a red-trunk condition is caught in seconds, not after a full review + fix round.
  Done when: a planted trunk-red failure is caught at accept in ≤10 s by the card pre-check, not after the full review.

- **Type and cap every pipeline stage: maxTurns + model at the spawn chokepoint** — PERFORMANCE — 5 — M — low — cost
  Why: User's PERF ask: "Workflow stages typed and capped: refuse a Workflow agent() stage with no agentType and no model on Opus, and give every stage a maxTurns; 13 untyped Opus review stages used 101.6 Mtok." This is the single highest-leverage cost fix. Every spawn goes through one policy function that rejects untyped launches and enforces maxTurns.
  Done when: `sampo doctor` reports zero untyped agent launches in the last 24 h; the 101.6 Mtok incident class cannot recur (a bench with 20 untyped launches is refused).

- **Risk-scaled ceremony: pick the shortest safe pipeline per task at plan time** — PERFORMANCE — 5 — L — med — cost
  Why: User's words: "For things like this that genuinely help in every way, and waste money by doing the whole process… why isn't there a faster way?" A low-risk one-line fix doesn't need the full plan → brief → build → review → fix → accept → land loop. A risk classifier (diff size, files touched, test coverage delta) selects a 3-step pipeline (build → card-check → land) vs the 7-step one.
  Done when: a one-line fix closes in ≤2 min and ≤$0.05; the pipeline chosen is shown on the task card; the risk classifier's choices are logged and auditable.

- **Route every chore through the cheapest local model, escalating only on a typed failure** — PERFORMANCE — 5 — M — med — cost
  Why: The JARVIS box runs local models free. Most chores (briefing, reviewer prep, evidence check, close) don't need Claude. A local-first router at the spawn chokepoint sends 80%+ of chores to local models; only a typed failure (e.g., "local model returned an unparseable verdict") escalates to Claude.
  Done when: ≥80% of chore spawns use a local model; the escalation rate is <20%; per-run cost drops ≥50% vs all-Claude.

- **wild — Speculative parallel review: run all lenses at once, pay only for the verdict that binds** — PERFORMANCE — 3 — M — med — cost
  Why: Instead of sequential lens reviews, fire all 3–5 lenses concurrently on local models (free) and only pay for a Claude re-read on the lens whose verdict is binding (the one that gates accept). The others' verdicts are free. This turns the review stage from N×sequential into 1×parallel + 1×conditional.
  Done when: a 5-lens review costs ≤1 Claude call (the binding lens) and 4 local calls; wall-clock is ≤ the slowest single lens.

- **wild — A "no-lead" conformance bench: run a full task with the lead's tool calls forbidden** — PERFORMANCE — 4 — M — low — reliability
  Why: The mission's goal is "the lead makes near-zero tool calls." The only way to prove it is to run a full end-to-end task with the lead's tool-call budget set to zero and measure where it fails. This bench is the regression test for the whole automation pipeline; it catches every chore that still depends on a lead tool call.
  Done when: a 3-task bench runs to completion with the lead's tool calls at zero; any failure names the chore that needed a call.

- **wild — Self-tuning chore scheduler: learn the optimal batch size and model tier from the last 100 runs** — PERFORMANCE — 3 — L — high — cost
  Why: The optimal batch size, model tier per chore, and pipeline depth vary by repo, task mix and time of day. A small local model (or even a statistical model) fitted on the last 100 runs' cost/time/success data can suggest the next run's configuration. The user's standing rule "the tower advances itself" supports this.
  Done when: after 100 runs, the scheduler's suggestions reduce per-run cost by ≥20% vs the static config; the learned parameters are visible on the Board.

- **wild — Compress the lead's state into a single 500-token "state token" that survives compaction** — PERFORMANCE — 4 — M — med — context
  Why: The 180k re-read happens because the lead's context is the full project block. If the lead's state (open tasks, lane statuses, pending reviews, budget remaining) is maintained as a compact 500-token token that is the only context the lead carries after compaction, the re-read cost drops by 99%. Every chore updates the token; the lead never re-reads the full block.
  Done when: post-compaction, the lead's context is ≤500 tokens; a 10-chore run shows the lead's total context load is ≤2k tokens, not 1.8M.

Next question: what is the measured wall-clock breakdown of a single lane today (build, gate, review, fix, land) so the overlap and speculative ideas target the real bottleneck?
Next question: what fraction of the 81/485 evidence re-runs were actually on an unchanged tree vs a changed tree, so the cache key is scoped correctly?
