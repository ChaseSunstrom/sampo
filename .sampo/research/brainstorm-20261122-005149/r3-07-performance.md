# Brainstorm — lens: performance

Performance lens. The pack names the exact cost: the lead re-reads ~180k context per tool call, 75 general-purpose agents/day, 101.6Mtok in untyped Opus review, 81/485 evidence re-runs, 21s `py-callers`. "Incredibly fast and cheap" is the hard constraint. I target the latency and token budgets that a zero-tool-lead run actually hits.

- **Type every spawn at the chokepoint with a token+turn ceiling** (PERFORMANCE) — value 5 — effort M — risk low — category: cost
  Why: 13 untyped Opus review stages burned 101.6Mtok; 75 general-purpose agents/day. Every `agent()` with no agentType/model gets refused; every stage gets a maxTurns and a hard context cap, metered on the Board.
  Done when: `sampo doctor` fails if any launch lacks a typed agent + model + maxTurns, and a bench shows the review-stage token total down ≥60%.

- **Make "already green at this tree" a free evidence source** (PERFORMANCE) — value 5 — effort S — risk low — category: cost
  Why: 81/485 evidence calls re-ran an identical test. A command already green at the same tree hash is recorded as evidence with zero re-run, keyed by tree-hash + command.
  Done when: re-running a green suite at an unchanged tree costs 0 test invocations, and the evidence ledger shows the dedup hit.

- **One batched context load for the whole queue** (PERFORMANCE) — value 5 — effort M — risk med — category: speed
  Why: each lead tool call re-reads ~180k. Batch independent planning, briefing, and launches into a single headless `sampo run` with one context load, so N independent chores pay the 180k once, not N times.
  Done when: a 5-task batch's total lead-context tokens ≈ one single-task load, measured on the Board.

- **Speculative N+1: launch the next chore while the gate runs** (PERFORMANCE) — value 4 — effort M — risk med — category: speed
  Why: gates, builds, pipelines and reviews are dead time; the pillar says never idle. Launch chore N+1's prep while N's gate/build is in flight, two-phase apply on N's verdict.
  Done when: the Board shows zero idle seconds between a green verdict and the next chore's start on a synthetic queue.

- **Local-model reflex router pre-runs the next chore** (PERFORMANCE) — value 4 — effort L — risk med — category: speed — wild
  Why: the JARVIS box runs brainstorms/bulk reads free. A tiny local router, fed the chore ledger, pre-runs the highest-confidence chore (review prep, evidence, triage) before the big model needs it, hiding latency.
  Done when: p50 time-to-verdict drops ≥30% on the bench, and the router's pre-run hit rate is logged.

- **Overlap review and land instead of serializing** (PERFORMANCE) — value 4 — effort M — risk med — category: speed
  Why: live-land already queues lanes, but review and land are drawn sequential. Queue a lane into the running merge train the moment a reviewer passes, so land overlaps the next review.
  Done when: a 3-lane queue finishes land before the last review would, with no regression in accept quality.

- **Evidence cache invalidation by tree hash** (PERFORMANCE) — value 4 — effort S — risk low — category: cost
  Why: re-reads and re-runs dominate. Cache chore verdicts and test results keyed by tree-hash + diff; invalidate only on change, so a churn-free lane reuses everything.
  Done when: a no-op re-accept of an unchanged lane performs zero test re-runs and zero file re-reads.

- **Compress subagent context to one line + diff hash** (PERFORMANCE) — value 4 — effort S — risk low — category: cost
  Why: short task/lane views and one-line startup are in-build but not enforced. Cap every subagent's launch context at one line + the diff hash; refuse launch above a token ceiling.
  Done when: the Board shows mean subagent launch context below the cap across 100 launches.

- **Profile the hot chore path, auto-file a regression task** (PERFORMANCE) — value 3 — effort M — risk low — category: reliability
  Why: without a meter, "incredibly fast" is a vibe. Meter fixed overhead per queue (context loads, spawns, re-runs); when a p95 regression crosses a threshold, auto-file a task with the culprit.
  Done when: a planted slowdown produces a filed task naming the regressed stage within one run.

- **Pre-warm the headless worker pool** (PERFORMANCE) — value 3 — effort S — risk low — category: speed
  Why: cold `claude -p` and cold stats cache add first-call latency; the Board's cold snapshot has a 2s budget. Keep warm workers and a warm stats cache resident so the first chore doesn't pay the cold start.
  Done when: first-chore start-to-first-output stays under budget with a fully cold machine state.

- **Risk-scaled ceremony: skip the full loop when high-confidence** (PERFORMANCE) — value 4 — effort M — risk med — category: cost
  Why: the user's own words (2026-11-22): "why isn't there a faster way… waste money doing the whole process?" A low-risk, high-confidence fix skips review + fix round + full land, keeping only the gate.
  Done when: a classified low-risk task completes with no review spawn and no fix round, and the fast-path share is logged.

- **Load-shedder routes heavy re-reads to local models** (PERFORMANCE) — value 4 — effort L — risk med — category: cost — wild
  Why: the 180k re-read is the single biggest token sink. A load-shedder detects a context re-read over a threshold and hands the bulk read to a free local model, escalating to the big model only on a typed failure.
  Done when: the total big-model context tokens per run drop ≥40% with no loss of verdict correctness on the bench.

- **Token-budget-aware scheduler re-priorizes by cost/turn saved** (PERFORMANCE) — value 3 — effort L — risk med — category: cost — wild
  Why: "incredibly fast and cheap" needs a number. A single `--budget` value (not a ladder) becomes spendable; the scheduler orders chores by expected turns saved per token so the cheapest high-value work runs first under a cap.
  Done when: a fixed budget completes the highest-savings subset of a 10-task queue, and the Board shows live burn against the budget.

Next question: what is the hard per-run and per-day token ceiling the user will actually set as "cheap," so the scheduler and load-shedder can be tuned to a number rather than a vibe?
Next question: which single chore in the lead's current loop (reading reports, launching reviewers, accepting, polling lands) accounts for the most tool calls and context re-reads, so the batched-load and load-shedder target the real hotspot?
