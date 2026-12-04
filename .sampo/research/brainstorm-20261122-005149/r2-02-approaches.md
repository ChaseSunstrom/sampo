# Brainstorm — lens: approaches

Lens: approaches — every distinct way to kill the lead's tool calls, from "do less" to "no lead at all." The pack's evidence is the smoking gun: 180k-context re-reads, 75 general-purpose agents/day, 81/485 evidence re-runs, 465 reviewer reads >8000 chars. Those are not "lead should try harder" — they are "the architecture pays the lead for work a daemon should own."

- **Record the lead's current chore loop, then replay it as a pipeline spec** — FEATURE — value 5 — effort M — risk low — category: automation
  Why: the gap names the exact chore list (read reports, prep reviewers, fix rounds, accept, poll lands, close, re-brief). Recording the lead's real tool-call sequence is the ground truth no brainstorm can guess (earlier brains missed 4 of these). Baseline before automating.
  Done when: a `sampo chore trace` emits a replayable JSON of the lead's last full task's calls, and `sampo chore replay` reproduces it headless with ≤5% token delta.

- **Delete the lead: a resident daemon owns the chore loop, human is an exception inbox** — FEATURE — value 5 — effort L — risk med — category: architecture
  Why: "make the lead need no tool calls" is literally "make the lead need no turns." A `samo autopilot` daemon owns planning→brief→builders→review→accept→land→close; the lead only surfaces exceptions (user question, security, 3-strike). This is the only approach that structurally guarantees zero lead calls rather than hoping for it.
  Done when: a full task runs with the lead session never opened; the Board shows the daemon's state and a single "exceptions: 0" cell.

- **One cheap local router at the spawn chokepoint picks specialist/card/tier** — FEATURE — value 5 — effort M — risk low — category: cost
  Why: 75 general-purpose agents/day and 13 untyped Opus stages (101.6 Mtok) prove the spawn path is uncapped. One local model (free on JARVIS) at the single policy chokepoint picks the cheapest sufficient runner per chore, instead of the lead choosing.
  Done when: `fm doctor` reports 0 untyped spawns; general-purpose agents drop from 75/day to <5, and the router's pick log is inspectable.

- **Risk-scaled ceremony: compile a per-task pipeline graph, shortest safe path** — FEATURE — value 4 — effort M — risk med — category: cost
  Why: user's own words: "why isn't there a faster way? And just…" — the complaint is a full ceremony on low-risk work. A per-task risk classifier (file count, touched modules, test surface) compiles a pipeline graph; low-risk tasks skip fix-round/review-lens stages.
  Done when: a 1-file typo fix runs in ≤2 stages (vs the full loop), measured against the hand baseline.

- **Do less: collapse the lead's 180k context so it stops needing calls at all** — PERFORMANCE — value 5 — effort S — risk low — category: cost
  Why: every lead call re-reads ~180k. If the lead's context is a 5-line state token (queue, gates, next exception), the *motive* for tool calls evaporates. Cheapest approach with the highest leverage; do this before any orchestration.
  Done when: the lead's context at each turn is ≤500 tokens (measured), and the full task still completes.

- **Speculative pipeline: launch N+1 before N confirms, two-phase apply** — FEATURE — value 4 — effort L — risk high — category: performance
  Why: "never idle while a gate, build, pipeline or review runs" (Pillar 1). Speculation overlaps review with the next builder's start; two-phase apply lets a wrong verdict roll back cheaply. The only approach that makes "incredibly fast" true, not just "no idle."
  Done when: measured wall-clock for a 4-task queue drops ≥30% vs the serialized loop, with zero bad lands.

- **Reuse: `sampo run` + free JARVIS local models as the whole backbone** — FEATURE — value 4 — effort S — risk low — category: reuse
  Why: `samo run` already works the queue headless; local models already run brainstorms and bulk reads for free. The cheapest approach is to stop inventing — route 90% of chores (reads, outlines, evidence, bulk review) to local via the existing headless path, Claude only where a typed failure demands it.
  Done when: ≥80% of chore tokens are local-model tokens, and the per-task receipt shows the split.

- **Invert pull→push: stream capped compact events into the lead** — FEATURE — value 4 — effort M — risk low — category: architecture
  Why: the lead currently *pulls* (tool calls) for each status. Inverting so the pipeline *pushes* a one-line event (lane done, gate red, land accepted) means the lead never initiates a call to find out. Combined with the context collapse, the lead becomes a spectator.
  Done when: a full task completes with the lead making 0 status-check calls; every status it needs arrives as a push.

- **Fresh-context lead per phase, with a verified handoff receipt** — FEATURE — value 4 — effort M — risk med — category: architecture
  Why: a long lead session accumulates 180k and re-reads it. Starting each phase (plan, build, review, land) with a fresh context and a verified receipt (tree hash, open evidence, next step) bounds cost and avoids compaction loss — the "pre-compaction fact card" idea made structural.
  Done when: no single lead phase exceeds 50k tokens; handoff receipts verify (tree hash match) at every phase boundary.

- **Hand-baseline meter: measure saved turns from the lead's own pre-automation sessions** — FEATURE — value 5 — effort S — risk low — category: measurement
  Why: earlier brains left the question "which card calls would a hand baseline have made anyway?" Every approach here is a claim of saving; without the baseline, "fast and cheap" is asserted, not proven. Record the lead's current per-chore token/turn cost before building, then diff.
  Done when: the receipt prints "this task: hand baseline 412 turns / 18.2 Mtok → automated 38 turns / 2.1 Mtok," computed from logged real sessions, not estimates.

- **Self-tuning Sampo: it rewrites its own defaults from the ledger (wild)** — FEATURE — value 4 — effort L — risk med — category: autonomy
  Why: the standing rules and steers are hand-tuned. A self-tuning loop reads the call ledger + outcome survival (a user steer: "weakness-finding uses signals Foreman didn't author") and rewrites ceremony defaults — e.g., demote a review lens that never binds, promote a card that always saves. No lead call, no user prompt.
  Done when: after 2 weeks, Sampo's own config diff shows ≥3 self-changed defaults, each justified by a ledger row, and no measured regression.

- **One-key mode: a single keystroke does the whole day (wild)** — FEATURE — value 4 — effort M — risk med — category: UX
  Why: "make the lead need no tool calls" taken literally is "make the user need no keys." One key (or one word to a local model) triggers: drain queue, brainstorm, land, close, report — the full Pillar-7 run, user only sees the final report and exceptions. The approach where the *user* also stops calling tools.
  Done when: pressing one key on an idle machine produces a finished queue, a published Board receipt, and a "exceptions: N" list, with zero intervening user input.

- **Provable zero-touch: a conformance suite that forbids the lead's tool calls (wild)** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: every approach above is a *goal*; without a test that *forbids* lead calls, regressions creep back in. A conformance suite runs a full task with the lead's tool-calls disabled (a "no-lead" drill) and fails loudly on any chore that can't run headless. This is the only approach that makes "no tool calls" *enforced*, not aspired.
  Done when: `samo exam zero-touch` runs a 3-task queue with the lead's tool access disabled, and passes (or names the exact chore that still requires a call).

Next question: what is the single chokepoint where all 75 daily general-purpose spawns pass through, so the router can be wired there without touching 13 separate launch sites?
Next question: before building the daemon (Delete the lead), what is the minimal headless crash-recovery contract (blackstart, dead-man's switch, quarantine) that makes an unattended loop safe to run overnight?
