# Brainstorm — lens: performance

- **Route every chore through the cheapest local model, escalating only on a typed failure** — PERFORMANCE — value 5 — effort M — risk med — cost
  Why: The user's ask is "incredibly fast and cheap," and the pack shows local jarvis models already run brainstorms and bulk reads for free, while 75 general-purpose agents/day and 13 untyped Opus stages burned 101.6 Mtok. Every pipeline step (review prep, fix rounds, accepts, closes) currently defaults to a named model.
  Done when: a cost ledger shows per-chore model tier, and no chore uses an Opus/Sonnet call when a local model passed the same fixture.

- **Collapse the ~180k lead context into one compact event payload** — PERFORMANCE — value 5 — effort M — risk low — token cost
  Why: "Each is a tool call that re-reads ~180k context." The lead's whole burden is re-reading; if the event that wakes it carries only task, verdict, next-action, the tool call vanishes and the token cost drops with it.
  Done when: the average tokens-per-event to the lead is under 2k, measured against the current 180k baseline.

- **Batch independent chores into one headless pipeline run** — PERFORMANCE — value 4 — effort M — risk low — throughput
  Why: Accepts, closes, re-briefs and follow-ups are independent yet each fires a separate turn/launch. T-5380 already shapes waiting lanes into one merged-tree run; extend that to the chore class.
  Done when: a burst of N closes costs one launch, not N, with no ordering regression.

- **Cache chore verdicts keyed by tree-hash + diff** — PERFORMANCE — value 4 — effort S — risk low — reuse
  Why: Auto-evidence already records a green test at the same tree without re-run (81 of 485 re-ran identically). A review verdict or fix-round result at the same tree is equally re-runnable.
  Done when: a re-run at an unchanged tree returns the cached verdict in <1s instead of re-running the model.

- **Make the merge train and reviews overlap, not serialize** — PERFORMANCE — value 4 — effort L — risk med — pipeline
  Why: Pillar 1 says "never idle while a gate, build, pipeline or review runs," but the land path queues a lane first in the running land while reviews still gate it. Speculative review of the next candidate while the current one lands removes a whole idle window.
  Done when: wall-clock from accept to land drops without a single review running after the gate closes.

- **Pre-warm and warm-cache the headless worker pool** — PERFORMANCE — value 3 — effort S — risk low — cold start
  Why: "Incredibly fast" is blocked by cold session/worker startup between chores. A warm `sampo run` pool (already implied by --parallel) keeps interpreters and context hot so a chore dispatch is a dispatch, not a boot.
  Done when: dispatch-to-first-token for a queued chore is under 500ms.

- **Adaptively shrink fix rounds: skip the round when the fix is high-confidence** — PERFORMANCE — value 4 — effort M — risk med — cost
  Why: T-5704: process cost should scale with risk. A one-line fix round that re-reads the whole brief is pure waste; a risk-scored gate lets trivial fixes auto-accept after one check.
  Done when: a fix below the risk threshold closes with zero full review rounds, and the exam shows no regression.

- **Type and cap every pipeline stage with maxTurns + model** — PERFORMANCE — value 4 — effort S — risk low — cost
  Why: T-5688 already refuses untyped Opus review stages; generalize to every automated stage (fix, accept, close) so a runaway stage can't silently burn budget.
  Done when: no stage launches without an explicit agentType + model + maxTurns, enforced by doctor.

- **wild: Speculative parallel review — run all lenses at once, pay only for the verdict that binds** — PERFORMANCE — value 3 — effort M — risk med — latency
  Why: Lenses currently serialize; the binding verdict is often one. Launching them concurrently cuts review wall-clock to the slowest single lens, and cheap local models can pre-screen so only the binding lens reaches a big model.
  Done when: multi-lens review wall-clock equals the max(lens) not the sum, with no missed finding in the replay.

- **wild: Predict-and-precompute the next chore before the current one finishes** — PERFORMANCE — value 3 — effort L — risk high — pipelining
  Why: The pipeline is deterministic enough to predict (review → fix → accept → close). A predictor launches the next stage's warm worker and pre-reads its payload during the current stage's tail, hiding startup entirely.
  Done when: end-to-end chore latency is bounded by the longest single stage, not their sum, on a live run.

- **wild: Zero-lead "watchdog daemon" — a resident local process that owns the whole chore loop** — PERFORMANCE — value 4 — effort L — risk high — autonomy
  Why: The user asked for "no tool calls, do anything." The cleanest performance answer is to remove the lead from the loop entirely: a cheap resident process (local model) drives planning→brief→build→review→fix→accept→land→close, and only pokes the lead on exceptions (3-strike, security, user question).
  Done when: a full task runs to landed with zero lead tool calls, and the lead receives only exception events.

- **wild: Token-budget-aware scheduler that re-prioritizes chores by cost/turn saved** — PERFORMANCE — value 3 — effort M — risk med — cost
  Why: Cheap is explicit, but the pipeline spends budget blindly by queue order. A scheduler that ranks pending chores by (turns saved / tokens expected) under a live budget spends the same money on the highest-yield work first.
  Done when: under a fixed budget, the scheduler lands strictly more closed tasks than FIFO on the same queue.

- **Serve the Board's last snapshot instantly, refresh behind it** — PERFORMANCE — value 3 — effort S — risk low — UI latency
  Why: The Board's cold first snapshot already has a 2s budget test (T-5695); the live path can do better by serving the last good snapshot on the first paint and re-querying in the background, so the web UI never blocks the loop.
  Done when: first Board paint is <100ms from a stored snapshot, with a visible stale→fresh transition.

- **Profile the hot chore path and auto-file a task when it regresses** — PERFORMANCE — value 3 — effort M — risk low — observability
  Why: Several perf asks were found by the user noticing cost, not by Sampo measuring it. A standing profile of the chore pipeline (tokens, wall-clock per stage) that files a task when a stage regresses past a bound makes cost self-policing.
  Done when: a planted regression in a chore stage produces an auto-filed task before a human sees the cost.

Next question: what is the measured wall-clock and token cost of each chore stage today, so we know which of review, fix, accept, or land is actually the bottleneck to cut first?
Next question: how deterministic is the chore pipeline in practice (how often does a fix round loop, bounce, or hit a 3-strike), since that decides whether speculative pre-compute and the zero-lead daemon are safe to attempt?
