# Brainstorm — lens: cost and token economy: 10x cheaper than plain Claude Code

Read the pack through the cost lens. The hard numbers: 59% of weekly limit at 2.2%/h (199% by Wed), lead spends most Opus turns on chores, 368 slow hooks at 1.2s each, 77 test classes red from one conflict marker, 0/120 local lanes running, cards 18 calls ever. The 10x is a *token* target, and the leak is not model price — it’s the lead re-reading 180k context per chore turn and paying Opus for judgment that a card or a local model already has. Ideas below go past the existing list (event bus, state token, local router, cost duelist are all there).

- **Instrument the token ledger before you optimize** (FIX) — value 5 — effort M — risk low — category: measurement
  Why: every prior idea targets a cost, but the pack never proves *where* tokens go. The 2.2%/h burn is a vibe; the five accept audits, plan-gate retries, and 180k re-reads are suspects, not proven. A per-turn token ledger (Opus vs local vs cards, by chore class) is the one artifact that turns "10x" from a slogan into a tunable number and makes every other idea verifiable.
  Done when: `sampo cost --run ID` prints tokens by model-tier and chore-class for any finished run, and the Board shows live burn against a hard ceiling the user sets.

- **Replace the five accept audits with one deterministic verdict + patch** (FIX) — value 5 — effort M — risk med — category: accept-path
  Why: the lead spends five audit *texts* per accept on Opus. The evidence (confidence wording, Undo lines, rival read) is mechanical. A local model or card emits one typed verdict (pass/fail + the missing line) and the lead signs, never writes. This is the single biggest Opus-chore cut the pack evidences.
  Done when: accept emits one verdict event + optional patch; Opus tokens per accept drop >5x vs the measured baseline.

- **Cache the plan pack by tree-hash; build once, reuse across lanes** (PERFORMANCE) — value 4 — effort M — risk low — category: planning
  Why: plan-gate retries (3-4 refused rounds per M plan) and per-lane planning re-derive the same facts. A tree-hash-keyed plan pack built once in a batched headless job is read, not recomputed, for every lane sharing that trunk.
  Done when: a second lane on the same trunk reports plan-pack cache-hit (0 planning tokens) in its cost ledger.

- **Route the 92 cards through the local model by default** (FEATURE) — value 4 — effort M — risk med — category: cards
  Why: 18 calls ever, 0/120 lanes on local, the MCP server never registered. The cards are the cheapest deterministic surface and they’re dead. Fixing registration + routing them to free JARVIS models makes card coverage a *cost* win (zero Claude tokens) rather than a curiosity.
  Done when: `sampo doctor` shows cards registered and ≥1 lane/week closes with a card call at 0 Claude tokens.

- **Token-diet: compress every tool result before it reaches a model** (PERFORMANCE) — value 4 — effort M — risk med — category: context
  Why: the 180k re-read is mostly raw tool output (test logs, file reads). Truncating to a budgeted, diff-scoped envelope before injection is the cheapest way to shrink every turn without changing models.
  Done when: a builder’s per-turn context is metered and capped; the ledger shows tokens-in below the raw baseline.

- **Charge every lead chore-turn a live price on the Board** (FEATURE) — value 4 — effort S — risk low — category: feedback
  Why: the user asked "10x cheaper" but the lead doesn’t *feel* the cost. Making each chore turn print its token price turns the user’s own pushback ("taking forever") into a live meter they can watch, and makes the next cheapest cut obvious.
  Done when: each lead chore turn logs a token price; the Board shows an exception-turns/hour and a running cost line.

- **Track rework-tokens as a first-class cost, not total** (FIX) — value 5 — effort M — risk low — category: one-shot
  Why: the 10x target is really "one-shot, not back-and-forth." Total tokens hide that 40% is fix-round rework (security 2-4 rounds). Metering *rework* tokens separately is the only metric that rewards first-try-right and exposes which gates cause the rounds.
  Done when: the cost ledger splits fresh vs rework tokens per lane; a lane’s rework share is visible at close.

- **Diet the hook state walk: index 3,500 brief files, not stat them** (PERFORMANCE) — value 4 — effort M — risk low — category: hooks
  Why: 368 slow PreToolUse hooks, 1.2s mean, 73 timeouts that skipped notes — pure wall-clock and idle-cost that scales to more lanes. An indexed manifest (cut 44→27ms, still blowing up under contention) removes the per-hook disk contention that degrades every other stage.
  Done when: under load ~40 the state stage mean is <50ms and 0 notes are skipped for timeout.

- **wild — Cost as a spendable budget the pipeline bids against (card dividend)** — value 5 — effort L — risk med — category: wild-budget
  Why: "cheap" is a vibe. If the run has a spendable token budget, the scheduler bids each chore (card < local < Claude) against it, and unspent tokens reinvest as a "card dividend" that funds more local-model coverage. The pipeline self-funds its own 10x.
  Done when: a run sets a budget at launch, the ledger shows the bid per chore, and an end-of-run receipt shows tokens saved vs the budget.

- **wild — The "first-try" oracle: predict the fix-round before the builder submits** — value 4 — effort L — risk med — category: wild-one-shot
  Why: the review→fix→re-review loop is the hidden token sink. A local model that scans the builder’s diff against a corpus of past fix-round failures *before* submit (and injects the known fix) turns a 2-round lane into a 1-round one — the cheapest one-shot win.
  Done when: lanes with oracle pre-check show ≥30% fewer fix rounds in the cost ledger vs a baseline arm.

- **wild — The cost duelist runs on the user’s own last run** — value 4 — effort M — risk low — category: wild-proof
  Why: "10x cheaper than CC" is unproven. Replaying the user’s *actual* last task on both plain Claude Code and Sampo, with the same brief, produces the single number that proves (or falsifies) the target — using their real data, not a bench.
  Done when: a replay rig emits one side-by-side receipt: CC tokens vs Sampo tokens, landed time, and the delta.

- **wild — Token "load shedder" that re-routes heavy re-reads to local on pressure** — value 4 — effort M — risk med — category: wild-resilience
  Why: at 199% projection by Wednesday the system will stall. A shedder that, near the ceiling, re-routes non-judgment reads (file scans, log greps) to free local models and queues Opus for judgment-only preserves quality while the budget holds.
  Done when: under a simulated ceiling the ledger shows reads shed to local and Opus spend confined to gated judgments, with no quality drop in the verdicts.

- **wild — The "boring" worst-case bound: a per-run cost ceiling that halts, not stalls** — value 5 — effort M — risk low — category: wild-bound
  Why: the user will set a number, not a vibe. A hard per-run ceiling that, when approached, degrades gracefully (local-only, skip ceremony) and, when breached, halts with a one-line reason is the only thing that makes "10x" *predictably* cheap rather than aspirationally cheap.
  Done when: a run exceeding its ceiling degrades then halts with `sampo why` explaining the stop, and the Board shows worst-case, not average, cost.

Next question: what is the hard per-run and per-day token ceiling the user will actually set as "cheap," so the ledger, shedder, and bidder are tuned to a number rather than a vibe?
Next question: of the lead's current tool calls, which is the most expensive *by tokens* (not count), so the first zero-call path targets the true cost rather than the most frequent chore?
