# Brainstorm — lens: capability map

Lens: capability map. Best-in-class here is a CI/CD controller (GitHub Actions, Buildkite), an orchestrator (Temporal, Dapr), a merge-train (Conductor, KubeFlow), a cost controller (Kubecost) and a control plane (k8s). The gaps below are the things that class of system does and Sampo's pack doesn't show.

- **Treat the pipeline as a compiled, versioned DAG with `apply`/`rollback`** — FEATURE — value 5 — effort L — risk med — capability
  Why: KubeFlow/Conductor model the workflow as an artifact you deploy, diff and roll back; Sampo's loop is implicit code. A compiled, hash-stamped spec (stages, models, maxTurns, budgets, retry edges) is what makes "no-lead" auditable and replayable.
  Done when: `sampo plan show` prints the DAG for a task and `sampo plan rollback <hash>` restores the prior spec; a spec diff is a visible task field.

- **First-class pause/resume/rewind per lane and per run** — FEATURE — value 5 — effort M — risk low — control-plane
  Why: Every orchestrator (Temporal, k8s, CI) lets you pause, rewind a failed step, or fork a branch; Sampo can only wait or kill. This is the "don't lose a half-done lane" the resume brief half-covers but can't address without a checkpoint model.
  Done when: `sampo lane pause ID`, `sampo run rewind --to <step>` re-runs from a checkpoint with no duplicate side effects.

- **Live cost controller with per-lane/per-stage caps and a worst-case bound** — PERFORMANCE — value 5 — effort M — risk low — cost
  Why: Kubecost gives you a budget, a live burn line, and an alert at 80%; Sampo has `--max-usd` but no per-lane envelope or forecast. The user's "incredibly cheap" and the T-1231 duel both need a number, not a vibe.
  Done when: Board shows live burn vs. the run's forecast; a lane that hits its cap is parked, not run to exhaustion.

- **A typed event bus with a durable, replayable log** — FEATURE — value 5 — effort L — risk med — backbone
  Why: Dapr/Temporal give a persistent event log you can replay to reconstruct any run; Sampo's "event-driven" idea (earlier brainstorm) is right but has no storage. Replay is what makes the "no-lead" drill and the time-machine idea testable.
  Done when: `sampo events replay <run> --from <ts>` reconstructs state; a crash mid-run resumes from the log, not from scratch.

- **Structured decision journal (every costly pick, with veto window)** — FEATURE — value 4 — effort M — risk low — accountability
  Why: The steers demand `fm decide --check` for costly calls; k8s gives an audit log. Sampo has decisions but no single queryable journal or a "ratify in 24h" window. This is the trust surface a colleague would ask for.
  Done when: `sampo decide list --costly` shows each pick, the steer it cites, and its expiry; an expired decision auto-ratifies and is flagged.

- **Self-healing trunk-red with automatic culprit bisect** — FIX — value 5 — effort M — risk low — reliability
  Why: Best-in-class CI (Conductor, GitHub) bisects a red pipeline to the offending job; the pack shows red trunk (T-5718) blocking closes by hand. Auto-name the lane, file the fix, and hold the train.
  Done when: a red trunk produces a named-culprit task and a held train, with no lead call; a green re-verify re-releases the held closes.

- **Per-lane circuit breaker + quarantine + dead-man's switch** — SECURITY — value 4 — effort M — risk low — safety
  Why: k8s circuit-breaks a failing pod; Sampo has a 3-strike session limit but no lane-level breaker or a "if the lead dies, halt cleanly" switch (already seeded, unshipped).
  Done when: three consecutive lane failures quarantine the lane type; killing the lead process emits a clean halt + snapshot, verified by the dead-man test.

- **Capability-gap board that auto-files every empty cell** — FEATURE — value 4 — effort M — risk low — parity
  Why: The standing steer wants a real coverage grid; best-in-class parity tools (the "capability bingo" in the pack's rival list) keep the grid live. Auto-filing turns the grid from a doc into a queue.
  Done when: `sampo genesis check` emits a task for each empty, non-n/a cell; the Board shows filled/half/lacked per cell.

- **Record/replay conformance suite for the no-lead path** — FEATURE — value 4 — effort L — risk med — verification
  Why: The "no-lead" drill is named but there is no replay harness. Best-in-class (CC session-replay in the pack) records a real run and diffs it; Sampo needs the same to *prove* zero tool calls, not claim it.
  Done when: a recorded run replays with the lead's tool calls forbidden and passes only if the chore loop completes headless.

- **Exception-only lead inbox (the lead sees only 3 exception classes)** — CLEAN — value 4 — effort M — risk low — ui
  Why: The gap statement says the lead should "only see exceptions (user question, security call, 3-strike block)." A dedicated inbox that suppresses everything else is the control-plane surface k8s gives an operator. Nothing in the pack routes exceptions separately.
  Done when: during a full run the lead receives only user-question/security/3-strike items; all other chores stay out of its context.

- **Local-model reflex router as the spawn chokepoint** — FEATURE — value 4 — effort M — risk med — cost
  Why: Best-in-class cost controllers route to the cheapest node that can do the work. Sampo has a free JARVIS box and a 180k re-read problem; a tiny router that picks specialist/card/tier per chore is the "incredibly fast and cheap" lever, and it centralizes the scattered model picks.
  Done when: every subagent spawn logs model+reason+cost via the router; the Board shows the routing decision per chore.

- **wild — Self-tuning scheduler that rewrites its own defaults** — FEATURE — value 3 — effort L — risk high — autonomy
  Why: A genuinely complete orchestrator learns its batch size and model tier from history (k8s HPA, the "self-tuning" seed). Sampo's defaults are hand-set; letting the loop tune against the last N runs is the ambitious end-state the steers ("Sampo advances itself") imply.
  Done when: after 50 runs the scheduler changes a default (e.g. batch size) and logs the before/after metric that justified it; a cold reviewer confirms no metric-gaming.

- **wild — Cost as a spendable budget the pipeline bids against (card dividend)** — FEATURE — value 3 — effort M — risk med — economics
  Why: No product in the pack treats budget as a *resource that gets reallocated*. Best-in-class controllers (k8s requests/limits, Kubecost budgets) make spend a first-class currency. Turning saved tokens into reinvestable budget for the big model is a whole new capability class Sampo lacks.
  Done when: a run's ledger shows "spend vs. cap" and a "reinvested" line; the next run's budget reflects the prior run's savings.

- **wild — Provable zero-touch conformance bench (the "no-lead" exam)** — FEATURE — value 4 — effort M — risk low — verification
  Why: Best-in-class ships a conformance suite that *proves* a capability; Sampo's goal is a claim ("no tool calls") with no gate. A standing exam that fails loudly where the lead is still needed turns the mission into a measurable, auto-filing target — matching the lean-substance steer.
  Done when: `sampo exam no-lead` runs a held-out task with lead tool calls disabled and reports the exact first tool call it would have made, filed as a gap task.

- **wild — Ambient Board as a status lamp + time-machine replay** — FEATURE — value 3 — effort M — risk low — delight
  Why: The capability map includes the operator's *experience*: k8s gives dashboards and history; Sampo's Board is a snapshot. A glance-able lamp (state, live cost, next user-thing) plus branchable replay of any finished run is the "small touch people show others" that the delight lens wants, and nothing in the pack offers replay.
  Done when: the Board's corner lamp shows state+cost+next-user-thing without opening panels; `sampo run replay <id>` lets you scrub and branch at any decision.

Next question: does the event log (durable bus) need to be crash-safe and secret-scanned before the no-lead drill can trust it — and who owns that?
Next question: is "cheap" a hard number the user sets (cap) or a forecast the pipeline must hit (SLO), because the cost controller's design branches on it?
