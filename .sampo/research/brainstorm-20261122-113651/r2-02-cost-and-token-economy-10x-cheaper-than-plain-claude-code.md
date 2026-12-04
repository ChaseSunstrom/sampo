# Brainstorm — lens: cost and token economy: 10x cheaper than plain Claude Code

Lens: cost and token economy. The pack’s hard numbers: 59% of weekly limit used, projecting 199% by Wednesday at 2.2%/h; 368 slow PreToolUse hooks, 73 skipped notes; 5 audit texts per accept; 92 cards / 18 calls ever / 0 in 8h; MCP server never registered; 0 of ~120 lanes on a local model; re-queued parked lanes re-read briefs from scratch; land restart dropped 60 queued closes (10 GB worktrees); 180k lead context re-read; ~12k-line cli.py, train.py, lanes.py, core.py. The 10x bar must be met per task, per run, and in aggregate, with a worst-case bound, not a vibe.

- **Make "10x" a hard number with a worst-case bound, metered per task** (FIX) — value 5 — effort M — risk low — category: cost
  Why: pack says "cheap" but never states a number to shed against; 59% used, 199% projected. The scheduler and load-shedder need a number, not a vibe.
  Done when: `sampo budget show` prints a per-task and per-run ceiling in tokens and dollars, and the pipeline refuses to launch a lane that would exceed it.

- **Mine a per-call cost model from session logs and grade every chore by it** (FEATURE) — value 5 — effort M — risk low — category: cost
  Why: 368 slow hooks, 73 skipped notes, 5 audits per accept — the costliest chores are visible in the data but not priced. The lead spends most turns on chores; we need to know which are the most expensive by tokens, not just count.
  Done when: `sampo cost report` lists the top 10 chores by tokens and dollars per run, with a per-call breakdown.

- **Run the whole chore backbone on free JARVIS; Claude only at risk-gates** (FEATURE) — value 5 — effort L — risk med — category: cost
  Why: 0 of ~120 lanes ran on a local model; MCP server never registered; 92 cards / 18 calls ever. The local models are free and unlimited; Claude is only where it is needed. This is the single biggest cost lever.
  Done when: `sampo code --model local` runs a full S lane end-to-end on JARVIS, and Claude is invoked only at the risk-gate.

- **Delete the card layer that never fired; keep three verbs** (CLEAN) — value 4 — effort S — risk low — category: cost
  Why: 92 cards, 18 calls ever, 0 in 8 hours, MCP server never registered, local harness did no work. The card layer is costing context and maintenance for zero return.
  Done when: the card catalogue is cut to ≤30 cards, each with ≥1 call in 30 days, or deleted.

- **Compress the lead's 180k context into one state token the pipelines read directly** (PERFORMANCE) — value 5 — effort L — risk med — category: cost
  Why: the lead re-reads its brief from scratch after every reboot; 180k context is the single largest token sink. Compaction and the 180k re-read are named in the pack.
  Done when: the lead's context is ≤5k tokens at steady state, and a reboot recovery re-reads only the state token.

- **Batch independent chore launches into one headless `sampo run` with a single context load** (PERFORMANCE) — value 4 — effort M — risk low — category: cost
  Why: re-queuing parked lanes, plan-gate retries (3-4 refused rounds per M plan), flake diagnosis, disk care — these are independent and currently each pay the full context load.
  Done when: a batch of ≥3 independent chores runs in one `sampo run` with one context load, and the token count is < sum of individual runs.

- **Diet every tool result before it reaches a model** (PERFORMANCE) — value 4 — effort M — risk low — category: cost
  Why: 12k-line cli.py, train.py, lanes.py, core.py — reading these whole is the dominant cost in builder and reviewer context. The pack shows no evidence of truncation.
  Done when: every tool result is ≤2k tokens before reaching a model, with a fetch handle for the full content.

- **Adaptively shrink fix rounds: skip the round when the fix is high-confidence** (FEATURE) — value 4 — effort M — risk med — category: cost
  Why: security fixes needed 2-4 rounds; the second review finds issues that a pre-flight check could have caught. The pack shows no confidence-based skip.
  Done when: a high-confidence fix (schema-validated, diff ≤50 lines, no new imports) skips the second review round, and the skip is logged with the confidence score.

- **Cache guard verdicts by command AST and tree hash** (PERFORMANCE) — value 4 — effort M — risk low — category: cost
  Why: 368 slow PreToolUse hooks, 73 timeouts, 52 skipped card notes; the stat walk over 3,500 brief files blows up under contention. Idle cost was 44 ms.
  Done when: repeated guard calls on the same command + tree hash return in <5 ms from cache, and the cache hit rate is ≥80% under load.

- **Route every chore through the cheapest local model, escalating only on a typed failure** (FEATURE) — value 5 — effort L — risk med — category: cost
  Why: local models are free and unlimited; Claude is 59% of the weekly limit. The router tier choice is still a guess. This is the structural fix for the 10x.
  Done when: `sampo doctor` shows the per-gate model tier, and every chore is routed to the cheapest model that passes its acceptance bar, with escalation only on a typed failure.

- **Track rework-tokens, not just total tokens** (FEATURE) — value 4 — effort S — risk low — category: cost
  Why: the pack measures total tokens but not how many were spent on rework (fix rounds, re-queues, plan-gate retries). Rework is the hidden cost that makes "cheap" a lie.
  Done when: `sampo cost report` shows rework-tokens as a % of total, and the pipeline sheds rework when it exceeds 20% of a run.

- **wild — Cost as a spendable budget the pipeline bids against (card dividend)** (FEATURE) — value 4 — effort M — risk med — category: cost
  Why: the pipeline currently has no concept of "spending" a budget; it just runs until the limit. A spendable budget with a dividend that reinvests into cards or local models would make the 10x self-funding.
  Done when: `sampo budget spend` shows a live balance, and the pipeline refuses to launch a lane that would spend the last 10% of the budget without a user override.

- **wild — A "cost duelist" that runs two versions of the pipeline on the same task and measures the difference** (FEATURE) — value 4 — effort M — risk low — category: cost
  Why: we have no baseline to prove the 10x. Running the current pipeline and a proposed variant on the same task gives a hard number, not a vibe. The pack's 10x claim is unverified.
  Done when: `sampo duel` runs two pipeline configs on the same task and prints a side-by-side token and wall-clock comparison.

- **wild — "Token-diet" night job that auto-rewrites the costliest context sources** (CLEAN) — value 4 — effort L — risk med — category: cost
  Why: the 12k-line cli.py, the 180k lead context, the 5 audit texts per accept — these are the costliest context sources, and they are hand-written. A night job that auto-rewrites them (extract modules, compress state, collapse audits) would cut the cost at the source.
  Done when: the night job runs, and `sampo cost report` shows a ≥20% reduction in the top 3 context sources after one run.

Next question: what is the hard per-run and per-day token ceiling the user will actually set as "cheap," so the scheduler and load-shedder can be tuned to a number rather than a vibe?
Next question: which single chore in the lead's current loop accounts for the most tokens (not just tool calls), so the first zero-call path targets the true cost?
