# Brainstorm — lens: lead session turns: what the Opus lead still does by hand

- **Compile the five accept audits into one deterministic verdict script** — FEATURE — value 5 — effort S — risk low — category: lead-chore
  Why: evidence — “lead spends most turns on chores: review rounds, five audit texts per accept”; audit prose is re-read context every accept and the biggest re-read cost. A scripted accept reads typed lane evidence (diff hash, verify, flake class) and emits one pass/fail receipt. Done when: accepting a lane makes 0 lead prose-writes and 0 extra tool calls beyond one `sampo accept ID`.
- **Pre-flight the plan gate against its own schema so first submission passes** — FIX — value 5 — effort S — risk low — category: lead-chore
  Why: evidence — “plan-gate retries (3-4 refused rounds per M plan: missing confidence wording, Undo lines, rival read)”; the lead burns turns on refusals it could self-check. Run the gate’s validators pre-submission and return a machine-applied patch. Done when: M-plan gate refusals fall from 3-4 to 0 over a week, and refused fields auto-fill.
- **Make the land restart-safe with a durable close journal** — FIX — value 5 — effort M — risk med — category: lead-chore
  Why: evidence — “land restarts drop queued closes (60 merged lanes left open, 10 GB worktrees)”; re-bootstrapping is a lead hand-chore. Persist closes/leases to a journaled ledger replayed on restart. Done when: a forced kill mid-train loses 0 closes and frees 0 orphaned worktrees.
- **Route builder launches through one card that writes the brief** — FEATURE — value 4 — effort S — risk low — category: lead-chore
  Why: evidence — “if I ask you to do something, you should be able to do it without me running a command” and “every builder must be relaunched by the lead, which re-reads its brief from scratch.” A `sampo spawn` card owns launch + brief-write, so the lead never re-reads. Done when: relaunching 19 killed lanes is one call, not 19 brief re-reads.
- **Turn the five recurring lead chores into tested commands** — FEATURE — value 4 — effort S — risk low — category: lead-chore
  Why: evidence — “re-queuing parked lanes, flake diagnosis, disk care, scripts written to dodge guard false refusals.” Mine the repeated sequences, ship each as a card, tag each remaining hand turn as “missing command.” Done when: `sampo doctor` reports lead hand-turns for those five chores as zero.
- **Make the lead a judge-only terminal; pipelines write the prose** — CLEAN — value 4 — effort M — risk med — category: lead-chore
  Why: evidence — lead does review rounds, audits, re-queue, diagnosis. Pipelines draft the report/audit/decision; the lead only ratifies. Done when: 90%+ of lead turns are a single approve/veto, no prose authored.
- **Leave a handwork tombstone for every manual lead turn** — CLEAN — value 3 — effort S — risk low — category: lead-chore
  Why: evidence — hand turns are invisible, so they recur. Log each manual lead turn with the missing command, then auto-file a task. Done when: the weekly tombstone report lists every hand turn and its filed gap.
- **Order the lead’s context for a cache-hit prefix** — PERFORMANCE — value 4 — effort S — risk low — category: lead-chore
  Why: evidence — “59% of weekly limit used, projected 199%”; re-reads dominate. Keep stable state (state token, lane list) in a fixed prefix so the 180k re-read is a cache hit. Done when: lead per-turn input tokens measured drop ≥50% with cache hits >80%.
- **wild — The lead is a 500-token state machine, not a session** — FEATURE — value 5 — effort L — risk high — category: lead-chore (wild)
  Why: assumption — the Opus lead is the single biggest token sink; if it only reads a state token and writes one decision, chores need no model at all. Collapse the lead to a deterministic state machine plus a tiny local model for exceptions. Done when: a full task lands with the Opus lead making ≤5 total turns.
- **wild — The lead only ever sees three exception classes, otherwise silence** — FEATURE — value 4 — effort M — risk med — category: lead-chore (wild)
  Why: evidence — lead polls lands, reads reports, relaunches, diagnoses. Invert: pipelines push exactly three signals (blocked-for-user, budget-overshoot, safety-trip); everything else is invisible. Done when: over a day the lead receives only those three classes and never polls.
- **wild — Charge every lead turn a live price on the Board** — PERFORMANCE — value 3 — effort S — risk low — category: lead-chore (wild)
  Why: evidence — “projected 199% by Wednesday at 2.2%/h.” Make the per-turn cost visible the instant a turn happens, so waste is felt. Done when: each lead turn shows its token cost live and the Board grades the pipeline on exception-turns/hour.
- **wild — Time-travel a finished run and show the dollars over-spent** — FEATURE — value 3 — effort M — risk med — category: lead-chore (wild)
  Why: evidence — rework rounds are invisible in aggregate cost. Replay any run and mark each rework turn’s cost. Done when: any closed task yields a cost timeline showing exactly which round spent what.
- **wild — A “lead-kill” drill: forbid the Opus lead’s tool calls and land a task** — FEATURE — value 4 — effort L — risk high — category: lead-chore (wild)
  Why: evidence — “10x cheaper than CC” is the north star; the only way to prove it is to run with the lead disabled. Conformance suite fails loudly where the lead is still needed. Done when: a real task lands end-to-end with zero lead tool calls, or the suite names exactly which chore still needs it.

Next question: which single lead chore (read reports, launch reviewers, accept, poll lands) spends the most tokens per day, so the first zero-call path targets true cost?
Next question: what is the smallest typed event schema that lets review, fix, accept and close run with no prose reports the lead must read?
