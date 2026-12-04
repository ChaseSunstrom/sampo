# Brainstorm — lens: bold bets

Bold-bet lens, round 2: the unmade bet is that Sampo becomes a *closed, self-correcting, zero-lead system* — not a faster assistant. The mission already names the end (lead makes near-zero tool calls). Round-2 bets push past "automate the chores" into "replace the human in the loop except where irreversibility lives."

- **Provable zero-touch: a conformance suite for the lead** — FEATURE — value 5 — effort L — risk med — category: reliability/autonomy
  Why: the gap is "the lead still spends most turns on tool calls that re-read ~180k context." Nothing today *proves* a task runs end-to-end with the lead forbidden to call a tool. A `sampo autopilot --no-lead` conformance replay records the lead's current tool calls as the oracle spec, then fails loudly at any step that still needs a human hand. This is the acceptance test the whole mission is aiming at, and it makes "zero tool calls" a measured, regressed-against property, not a claim.
  Done when: a recorded task replays with `--no-lead` and exits 0 with no uncaught tool call; any step that would have called a tool is named in the report.

- **Cost as a first-class, spendable budget that the pipeline bids against** — FEATURE — value 5 — effort M — risk med — category: economics/autonomy
  Why: user's own words — "Process cost scales with risk… why isn't there a faster way?" — and "still incredibly fast and cheap." Today cost is observed, not *allocated*. Bold bet: every chore (review, fix round, land, close) is priced in tokens at launch and bid against a live run budget; the scheduler preempts low-value high-cost stages and routes them to the free JARVIS local models, escalating only on a typed failure. This turns "cheap" from a goal into a constraint the loop optimizes against, and makes the end-of-run receipt a real P&L.
  Done when: a run's live burn is visible on the Board against its launch forecast, and at least one stage is demonstrably re-routed to a local model when its cost/risk ratio exceeds threshold.

- **wild — The lead is a 5-token model, not Claude** — FEATURE — value 4 — effort L — risk high — category: autonomy/bold
  Why: wild. The mission says the lead only sees *exceptions*. The unmade bet: the "lead" need not be a big model at all. A tiny local router model (the JARVIS box is free) holds a collapsed state token and a decision table; it decides next-chore, routes, and stops only on an exception class (user question, security, 3-strike). Claude is demoted from driver to *consultant on demand*. This is the deepest possible version of "no tool calls" — the lead stops existing as an LLM.
  Done when: a full task completes with the routing/decisions made by the local model and Claude invoked only on the declared exception classes, logged in the flight recorder.

- **Self-healing trunk red with automatic bisect and culprit-lane naming** — FEATURE — value 5 — effort M — risk med — category: reliability/autonomy
  Why: the pack shows a live blocker — "Trunk red: test_kalevala_landed… blocks the closes of T-3265 and T-3510" — and a whole class of "Trunk red" friction. Bold bet: trunk red is not a wall, it's an *event* the pipeline consumes. On red, a headless bisect lane identifies the culprit lane/commit, files the fix as its own task, re-runs, and only escalates to the human if it can't localize. This removes one of the recurring manual interruptions the mission wants gone.
  Done when: a planted trunk red is localized to the culprit lane, a fix task is auto-filed and closed, and the pipeline resumes — all without a lead tool call.

- **Predict-and-precompute the next chore before the current one finishes** — FEATURE — value 4 — effort M — risk med — category: performance/bold
  Why: "never idle while a gate, build, pipeline or review runs" (Pillar 1) is the stated discipline, but it's *reactive*. Bold bet: a speculative scheduler launches the *next* chore's cheap precomputes (reviewer pack, code-start card, resume brief) while the current gate still runs, so the pipeline overlaps planning and execution. This directly attacks the "incredibly fast" half and collapses idle gaps.
  Done when: wall-clock per task drops measurably vs the baseline with speculative precompute on, and the Board shows the precompute starting before the prior stage's gate closed.

- **wild — Kill the lead: Sampo as a resident daemon** — FEATURE — value 5 — effort L — risk high — category: autonomy/bold
  Why: wild, and the logical terminus of the mission. If the lead makes near-zero tool calls, the "session" is an accident of how it's launched. Bold bet: `samo autopilot` is a resident local process (the JARVIS box is local and free) that owns the whole chore loop across sessions; the user-facing "lead" becomes an exception inbox and a read-only Board. This dissolves the session boundary that currently forces re-reading 180k context on every wake.
  Done when: the daemon carries a task from plan to close across a session boundary (kill and restart) with no lead re-brief, verified by the flight recorder.

- **Dream the queue: an overnight autonomous pass on local models** — FEATURE — value 4 — effort M — risk med — category: autonomy/bold
  Why: "Local models on the JARVIS box (free) run brainstorms and bulk reads." Bold bet: overnight, the daemon runs the whole queue on free local models — pre-computing reviewer packs, resuming recovered lanes, drafting briefs, mining the 92 card requests, and staging tomorrow's first moves — so the user wakes to a pre-warmed queue. This is where "free local" stops being a fallback and becomes the *idle-time engine* that makes the day's Claude spend nearly free.
  Done when: after an overnight run, the next morning's first task starts with its brief, reviewer pack and resume brief already materialized, at ~zero Claude tokens.

- **Speculative parallel review: pay only for the verdict that binds** — FEATURE — value 4 — effort M — risk med — category: performance/bold
  Why: the pack shows a concrete waste — "13 untyped Opus review stages used 101.6 Mtok" and "465 reviewer reads over 8,000 chars." Bold bet: fire all review lenses in parallel on cheap models first; only the *binding* verdict (the one that actually gates) triggers a big-model review. This is the single biggest lever on the "101.6 Mtok" line and on cost, and it's already half-present (per-lens packs) — the bet is parallelizing and gating by bindingness.
  Done when: a task's review cost drops to roughly the cost of its single binding verdict, with non-binding lenses shown as cheap local reads on the Board.

- **wild — Cost-spendable budget with a "card dividend" that the loop reinvests** — FEATURE — value 3 — effort M — risk high — category: economics/bold
  Why: wild combination of two round-1 ideas (cost-as-budget, card savings). If the pipeline saves tokens by routing to local models and cards, that saving is a *budget line the loop can spend* — e.g., it can afford one Claude big-model review on a high-risk task this week because it banked local savings last week. This makes the whole "fast and cheap" goal a self-funding loop rather than a constraint, and gives the user a legible "you earned X, we spent it on Y" receipt.
  Done when: the end-of-run receipt shows a banked-local-savings line and at least one escalation explicitly funded by it.

- **Provable idempotence: replay every applying chore twice and require identical bytes** — FEATURE — value 4 — effort M — risk med — category: reliability/autonomy
  Why: the mission wants unattended, crash-safe, replayable autonomy; round-1 already names "make every stage idempotent and replayable" as thin. Bold bet: for every *applying* chore (land, close, card apply), the pipeline runs it twice against a snapshot and asserts byte-identical results; a divergence is a reliability bug filed automatically. This is what makes "kill the lead / daemon / dream overnight" *safe* — you can only trust a zero-human loop that you can replay.
  Done when: the applying-chore conformance suite runs each op twice on a fixture and flags any byte divergence as a filed task.

- **wild — Time-machine replay of a finished run, branchable at any decision** — FEATURE — value 4 — effort L — risk med — category: autonomy/bold
  Why: wild. Round-1 named "flight recorder" but not what you *do* with it. Bold bet: every unattended run is fully reconstructable — you can scrub the Board to any decision, see the exact state token, the bid, the route, and *branch*: "what if this fix round had used Claude instead of local?" This turns the flight recorder from an audit log into a *what-if lab*, which is how you actually trust and tune a zero-lead system. It's also the debug surface for a daemon the user can't watch live.
  Done when: you can load a finished run, scrub to a decision, fork it with an alternate model/budget, and see the divergent outcome on the Board.

- **wild — One-key mode: a single keystroke runs the whole day** — FEATURE — value 3 — effort M — risk high — category: autonomy/bold
  Why: wild, user-facing terminus. If the daemon owns the loop, the *user's* interface collapses to one action: "run my day" (or a statusline lamp you tap). It plans, bids, routes, dreams, and stops only on the exception sheet — everything the user must do goes to the final report, per the standing rule "what only the user can do goes in the final report." This is the honest end-state of "you also don't need to really do anything."
  Done when: one keystroke takes the open queue to the final report with no intermediate user prompt, and the report lists exactly the user-only blockers.

- **Risk-scaled ceremony as a compiled pipeline graph, not a ladder** — FEATURE — value 4 — effort M — risk med — category: autonomy/bold
  Why: user: "why isn't there a faster way? And just… [do less]." Round-1 has "scale ceremony to risk" as a thin item. Bold bet: risk is not a slider the user sets — the pipeline *compiles* a per-task DAG (which stages, which models, which caps) from the task's diff, touched files, and blast radius, and the graph is the unit of execution and of the SLO. This makes "fast and cheap" structural: low-risk tasks get a 2-stage graph, high-risk a full one, and the cost/turn budget is attached to the graph, not to the session.
  Done when: two tasks of clearly different risk produce structurally different compiled graphs with different model/cap assignments, visible on the Board.

Next question: which of the user's recurring hand chores (from "the user's own words") would *actually* survive a `--no-lead` conformance replay today, so the zero-touch suite has a real first fixture rather than an invented one?
Next question: what is the token-per-brief budget and the max number of cards/stages allowed in one compiled graph, so "incredibly fast and cheap" has a hard number the scheduler can bid against?
