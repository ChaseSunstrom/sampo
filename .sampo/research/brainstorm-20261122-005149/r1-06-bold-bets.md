# Brainstorm — lens: bold bets

The lead's turn is the bottleneck: each chore re-reads ~180k context and a tool call. Bold bets attack the architecture, not the list. The user’s own words (“why isn’t there a faster way”, “make it so you dont need to call tools… incredibly fast”) point to a need the pack only half-meets: **the lead should stop being an orchestrator and become a supervisor that only sees exceptions.** Everything below is about collapsing the orchestration loop into deterministic, event-driven machinery.

- **Invert control: events, not turns** — FEATURE — value 5 — effort L — risk med — category: orchestration
  Why: The lead currently *pulls* (reads reports, launches reviewers, polls lands). Flip it to *push*: every builder stop, land, review-fail and close emits an event to a local bus (the existing bus.py already carries leases); a headless dispatcher reacts with the cheapest capable model. Evidence: “a headless worker’s return never wakes the lead” is the existing seam — extend it to all chores.
  Done when: a full task (build→review→fix→land→close) completes with the lead session making zero tool calls; the ledger shows the lead touched only exceptions.

- **One deterministic pipeline graph, compiled per task** — FEATURE — value 5 — effort L — risk med — category: orchestration
  Why: Planning/briefing/launch/accept/land/close are a fixed DAG; today the lead re-derives it each turn. Compile the task into an explicit graph (stages already typed, T-5718) and run it with a small local scheduler; the lead only approves the graph once. Evidence: “Workflow stages typed and capped” already exists — the bet is to remove the LLM from running the stages entirely.
  Done when: two identical tasks produce byte-identical stage sequences and the LLM is invoked only on exception branches.

- **Speculate the whole lane** — FEATURE — value 4 — effort M — risk med — category: performance
  Why: Waiting for a review is idle time (Pillar 1). Speculatively run the fix-round and the land pre-check while the review is still in flight; discard on red. Evidence: “never idle while a gate/build/review runs.”
  Done when: median end-to-end task time drops ≥30% with no extra landings of bad code.

- **Collapse the lead context to a state token** — PERFORMANCE — value 5 — effort M — risk low — category: performance
  Why: “Each tool call re-reads ~180k context” is the core cost. Replace the lead’s project block with a 1-line state token (task, lane, next — the startup-line idea already exists) plus a pointer to a cached fact card; the lead never re-reads the repo. Evidence: T-5687 short views, resume brief T-5684.
  Done when: the lead’s per-chore context is <2k tokens instead of ~180k, measured over a full run.

- **Route by risk, model by cost** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: “Process cost scales with risk” (user’s own words) is unbuilt. A single policy chokepoint assigns each stage to the cheapest model that can pass its gate (local jarvis for planning/reads, Claude only where a gate demands). Evidence: local models already run brainstorms/bulk reads.
  Done when: a risk-typed run spends the same or less Claude tokens as a flat run and passes every gate.

- **Self-healing trunk red** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: T-5718 (trunk red blocks T-3265/T-3510) is exactly the class the lead should never touch. A headless bisect+fix loop names the culprit lane, re-runs only the red slice (T-5587 selection), and re-lands — no lead turn. Evidence: “trunk-red fixes” named in the request; auto-evidence re-run logic exists (T-5686).
  Done when: a planted trunk-red self-heals to green with the lead making zero calls.

- **Autonomy ladder with a single user-only sheet** — FEATURE — value 4 — effort S — risk low — category: simplicity
  Why: “Never interrupt mid-run; only outward/protected/irreversible actions wait.” Build an explicit ladder: every decision resolves against steers; what can’t, lands on ONE sheet in the final report (already the pattern). The bet: make the ladder the *default*, not an exception path. Evidence: standing rules on fm decide, never block.
  Done when: a full run ends with ≤1 item on the user sheet and no mid-run prompts.

- **wild — Kill the lead: run Sampo as a daemon** — FEATURE — value 5 — effort L — risk high — category: bold
  Why: If the lead’s job is exceptions, the end state is no lead process at all — a supervised daemon that wakes on events, does the work, and writes a receipt. The web UI becomes the only human surface (the only surface found). Evidence: “make it so you also dont need to call tools or really do anything.”
  Done when: a machine with no interactive session completes a full queue overnight and produces a verifiable report; no lead process exists in the process tree.

- **wild — The lead is a 5-token model, not Claude** — PERFORMANCE — value 4 — effort M — risk med — category: bold
  Why: Most “lead” decisions (route, accept, close) are near-deterministic. Route them to a tiny local classifier/model with Claude only for genuine judgment (a 3-strike, a security call). This makes the lead both free and fast by construction. Evidence: local jarvis models exist; risk-scaled routing above.
  Done when: ≥95% of lead decisions come from the local model, and the Claude-lead tokens drop an order of magnitude.

- **wild — Cost as a first-class, spendable budget** — FEATURE — value 4 — effort M — risk med — category: performance
  Why: “Incredibly fast and cheap” is currently an afterthought. Make the per-task budget a hard input to the compiler: the scheduler picks the model/depth that *fits* the budget before it starts, and a burn-down shows on the Board. This is the “card dividend” idea inverted — budget drives the plan, not just the pacing. Evidence: --max-usd exists on `sampo run`; budget caps exist.
  Done when: `sampo run --budget X` never exceeds X and a Board cell shows live spend vs. budget.

- **wild — Dream the queue: overnight autonomous pass** — FEATURE — value 3 — effort M — risk med — category: bold
  Why: The user wants brainstorms “for these” without prompting. A scheduled overnight pass re-brainstorms (existing super-recursive loop), files its ideas, and builds the cheap ones on local models while the user is away; morning digest on the Board. Evidence: local models run brainstorms free; “overnight and periodic work” is T-0793 (deferred).
  Done when: an unattended overnight run files ≥1 new task and lands ≥1 cheap fix by morning, no prompt.

- **wild — Provable zero-touch: a conformance suite for the lead** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: “The lead makes near-zero tool calls” is a claim that needs a test. Record a lead session, replay it, and assert tool-call count = 0 for the happy path and = exceptions-only for the fault path. This turns the whole mission into a regression gate. Evidence: the long-horizon tier already replays real repos; the “would a card have caught this” tag idea.
  Done when: a CI job fails any change that lets a happy-path chore reach a lead tool call.

- **Second-order: make every stage idempotent and replayable** — CLEAN — value 4 — effort M — risk low — category: reliability
  Why: Speculation, self-healing and the daemon all depend on safely re-running a stage (land, close, fix). Guarantee each stage is a pure function of (task, tree hash) with a receipt, so a crash or a red just replays. Evidence: “make apply atomic and crash-safe”, “replay ledger rows nightly.”
  Done when: killing a mid-run process and resuming produces the identical final tree and no double-land.

- **Second-order: exception-only UI, not a full board** — FEATURE — value 3 — effort S — risk low — category: ui
  Why: If the lead sees only exceptions, the web UI should mirror that: a mostly-calm surface with a live “quiet” state, and the board *only* animates on the three exception classes (user question, security, 3-strike). Everything else is a passive receipt trail. Evidence: “the lead only sees exceptions.”
  Done when: a normal run shows zero interactive prompts in the UI and the exception counter stays 0.

- **wild — Sampo drives itself: the dogfooding loop is the test** — FEATURE — value 3 — effort L — risk med — category: bold
  Why: The strongest proof of “no tool calls needed” is Sampo running its own queue on the new pipeline with the old lead retired. Make the flagship repo’s self-run the standing acceptance test for every change to the orchestration. Evidence: Sampo already runs on its own project (Board snapshot).
  Done when: a green run of Sampo-on-Sampo with the lead disabled is a merge gate.

Next question: what is the concrete exception contract — the exact set of conditions (3-strike, security, user-only action) that are the *only* things allowed to wake the lead, and is there a fourth (e.g. budget exhaustion) we keep excluding?
Next question: what is the maximum acceptable latency for the event bus and the local scheduler, given the “incredibly fast” bar and the 2s cold-snapshot budget test already on the Board?
