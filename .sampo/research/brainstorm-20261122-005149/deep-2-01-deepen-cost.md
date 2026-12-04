# Brainstorm — lens: deepen: cost

- **Collapse the lead's 180k context into one state token the pipelines read directly** — FEATURE — value 5 — effort M — risk med — category: cost context
  Why: the gap says each lead chore "re-reads ~180k context"; that 180k is the per-call price that multiplies every exception the lead still takes. Shrinking it to a compact (task, lane, next, open-evidence, budget) token makes even the remaining exception calls near-free — the real cost lever behind "near-zero tool calls."
  Done when: a test asserts the session-start/compaction block a headless pipeline reads is ≤ 5k tokens (vs ~180k), and the Board shows the lead's live context footprint dropping accordingly.

- **Make the tree the cache key: one evidence ledger for all reads, re-runs and resumes** — FEATURE — value 5 — effort M — risk med — category: cost cache
  Why: combines "already-green free evidence," "auto-evidence command shapes" (81/485 re-ran an identical test), "evidence-cache invalidation by tree-hash," "resume brief" (39 recovered lanes re-briefed) and "per-lens reviewer pack" (465 reads over 8k) into one subsystem: green evidence, diff summaries and outlines are lookups keyed by (tree-hash, command-shape, lens); when the tree changes only invalidated entries recompute.
  Done when: re-running a green test at the same tree-hash is a cache hit (0 tokens, no re-run), and the 81/485 re-run case measures ~0.

- **One spawn chokepoint does all four cost jobs** — FEATURE — value 5 — effort M — risk med — category: cost gate
  Why: combines "cheap local router," "size/cap every launch by footprint," "type every spawn with a token+turn ceiling" and "treat cheap as a per-call number" into a single gate every subagent spawn passes: pick the cheapest model that can, compute the context footprint from the state token + diff hash, refuse/rewrite over the cap, and log the per-call cost. The pack's "75 general-purpose agents a day" and "13 untyped Opus stages = 101.6 Mtok" are what this stops.
  Done when: a test rejects a spawn over the token/turn cap, and every logged spawn carries model-tier, footprint and per-call cost.

- **Run the whole chore backbone on free JARVIS; Claude only at risk-gates** — FEATURE — value 5 — effort L — risk med — category: cost backbone
  Why: grows "reuse JARVIS as the chore backbone" + "risk-scaled ceremony" + "batch independent chores" into one: each task's pipeline graph compiles to cheap edges (reports→review-prep→fix→close on free local models) plus gated edges (Claude/Opus only at the high-risk accept or a security call). Directly answers the user's "why isn't there a faster way?" with a measured, risk-scaled answer.
  Done when: a full build→review→fix→accept pipeline for a low-risk task costs $0 of Claude (all edges on JARVIS, Claude only at the accept gate), asserted by the cost model.

- **Zero-poll: one exception-only event bus replaces every polling call** — PERFORMANCE — value 5 — effort S — risk low — category: cost events
  Why: the gap lists "polling lands" as a lead chore; each poll re-reads context for nothing. The bus already has SubagentStop and pulse/wait; the cost move is to delete the timer/poll class entirely so the lead is woken only by SubagentStop, land-done and trunk-red — "never idle while a gate runs."
  Done when: a full headless run log shows 0 poll/timer turns; the lead is woken only by the three exception events.

- **Cost contract: forecast at launch, meter live, shed on overshoot** — FEATURE — value 5 — effort M — risk low — category: cost feedback
  Why: combines "forecast each run's cost," "hard context+turn budget metered on the Board," "wild load-shedder" and "meter every read/launch" into one closed loop: at launch emit a token/time/$ forecast from the pipeline graph + past duels; meter live; on >125% forecast the shedder routes heavy re-reads to local and drops non-essential review lenses.
  Done when: a run log shows the forecast, live burn, and at least one shedder action (re-read→local) fired when burn crossed the threshold.

- **Mine a per-call cost model from session logs** — FEATURE — value 4 — effort M — risk low — category: cost measure
  Why: the 2026-11-22 steer says "Claude cost measured offline from session logs"; the router, forecast and duelist all need real numbers, not guesses. This answers the left questions "where do real card calls get recorded first / baseline reach rate" and "which card areas show highest repeated tool-call volume."
  Done when: `fm cost report` prices the last N closed tasks' calls from logs with per-call tokens+$+time, matching a hand sample within a stated tolerance.

- **Budget the brief: token cap plus top-N cards by measured demand** — FEATURE — value 4 — effort S — risk low — category: cost brief
  Why: answers the left question "what stops a large card store from bloating the tool list and briefs, and what is the budget in tokens per brief?" A brief is a budgeted artifact, not an append-only list: a hard token cap, only the top-N demand-ranked (by repeated tool-call volume in closed tasks) cards in it.
  Done when: a test asserts no brief exceeds the token cap and only top-N demand-ranked cards appear.

- **Batch every ready land, accept and close into one headless pass** — PERFORMANCE — value 4 — effort S — risk low — category: cost batch
  Why: grows "batch independent chores into one headless run" + "live land": all closes/accepts/land-polls that are ready at a moment are issued in a single headless pass instead of N lead calls.
  Done when: a run log shows all ready closes/accepts issued in one batched pass (1 call) rather than one call each.

- **Charge every lead turn a price; grade the pipeline on exception-turns/hour** — FEATURE — value 4 — effort S — risk low — category: cost metric (wild)
  Why: wild — the mission's real success is "the lead does nothing," so make that the number: a live "exception-turns/hour" counter that only increments when an exception genuinely needs the lead (user question, security call, 3-strike block), not just tokens.
  Done when: the Board shows exception-turns/hour and it drops before/after on the same run.

- **Run a cost duelist that must beat the hand baseline on every chore edge** — FEATURE — value 4 — effort M — risk med — category: cost duel (wild)
  Why: wild — answers "which card calls would a Claude session have made by hand anyway (hand baseline), so saved turns are measured rather than claimed" and "minimal sample size per card before a duel verdict is trustworthy": for each chore edge, a duel compares the headless pipeline's cost against the measured hand baseline, and the edge must win (n≥X) or be flagged.
  Done when: each chore edge shows pipeline cost < measured hand-baseline cost, or the edge is flagged, with n≥X samples recorded.

- **Run a token-diet night job that auto-rewrites the costliest context sources** — CLEAN — value 4 — effort M — risk low — category: cost cleanup (wild)
  Why: wild — a free JARVIS night job scans session logs for the most-read/heaviest context (the 180k lead block, the "superpowers text re-injected," the 465 8k reviewer reads, py-callers at 21s) and files ranked auto-tasks to shrink each below a threshold, each naming $-saved.
  Done when: the night job files a ranked task per over-threshold source, each with a $-saved figure, top item being the 180k block or the superpowers re-injection.

Next question: Is there a hard $ ceiling per generation/run the pipeline must stay under, and what is the current measured burn against it — the pack says "cheap" but never states a number to shed against.
Next question: Do we have the map of the cheapest model that passes each gate's acceptance bar per task kind yet, or is the router's tier choice still a guess that the duelist must discover?
