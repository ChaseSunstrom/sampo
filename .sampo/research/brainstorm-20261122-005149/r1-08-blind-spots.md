# Brainstorm — lens: blind spots

Read the pack. My lens: blind spots — asks the user made that no earlier brainstorm predicted. I map each listed miss to the question that would have caught it, then extract the class still missing.

The listed misses cluster into five classes, each a whole family nobody brainstormed:
1. **Reviewer context is the cost center** (T-5683, T-5687) — no idea sized *who re-reads what at what context*.
2. **Stateless recovery** (T-5684) — no idea treated a recovered session as first-class.
3. **Evidence dedup / no re-run** (T-5686) — no idea said "already green at this tree = free."
4. **Risk-scaled process** (T-5704, the "waste money on the whole process" pushback) — no idea tied ceremony to risk; the user's "faster way" is the biggest unspoken need.
5. **Lead is still the bottleneck** (T-5719, the mission ask; T-5718 red-trunk close block; T-5720 lease-same-parent) — no idea removed the lead from the loop, and none handled multi-lane shared-identity or cross-task blockers.

Below, each idea names the class and the catch-question.

- **Size every subagent launch by its context footprint, and cap it** (FIX) — value 5 — effort M — risk low — category: cost
  Why: T-5683/T-5687 — 465 reviewer reads >8000 chars, ~1 Mtok in task views, 13 untyped Opus stages burned 101.6 Mtok. The catch-question nobody asked: *"Who re-reads which ~180k context on every turn, and at what model?"* Nothing budgeted context per actor.
  Done when: a `sampo ctx-audit` reports per-agent-type tokens-in-per-turn; every launch has a declared context cap and the cap is enforced (a review pack that exceeds it is split or refused).

- **Treat a recovered lane as a first-class actor with a cold-start contract** (FEATURE) — value 4 — effort M — risk med — category: recovery
  Why: T-5684 — 39 of 100+ recovered lanes re-read from scratch. Catch-question: *"When a lane dies mid-task, what must its successor inherit to not repeat the work?"* The class: crash-loop quarantine (T-0798), blackstart, transcript repair, and *any* lane that resumes after a usage-limit pause — all assumed away.
  Done when: a recovered lane's brief carries commits + last refusal + open evidence, and a test proves the successor does not re-run an already-green check.

- **Make "already green at this tree" a free evidence source, no re-run** (PERFORMANCE) — value 4 — effort S — risk low — category: cost
  Why: T-5686 — 81 of 485 evidence calls re-ran an identical test. Catch-question: *"Which of my tool calls are pure re-checks of state that hasn't changed, and can I skip them by hash?"* The class: auto-evidence, idempotence proofs, and the whole "prove it again" habit.
  Done when: a test command green at the same tree hash is recorded as evidence without a second run, and the ledger shows the re-runs dropped.

- **Scale ceremony to risk: a fast-path that skips the full loop for low-risk work** (FEATURE) — value 5 — effort L — risk med — category: simplicity
  Why: T-5704, user's own words: "waste money by doing the whole process… why isn't there a faster way?" No idea tied gates, review lenses, fix rounds, or the brainstorm depth to a risk tier. The class: every pillar that runs at one intensity for a one-line CHANGELOG and a moonshot alike. This is the single biggest unspoken need.
  Done when: a risk classifier routes a one-file doc change through a lean path (fewer lenses, no fix round, local model) and the ledger shows its cost is a fraction of a full-path task.

- **Remove the lead from the chore loop: event-driven pipelines for the lead's recurring turns** (FEATURE) — value 5 — effort L — risk med — category: autonomy
  Why: T-5719 — the user's core ask; the lead still spends most turns reading reports, launching reviewers, accepting, polling lands, closing. Catch-question: *"Which of the lead's turns are mechanical and can be triggered by an event, not by the lead noticing?"* The class: polling lands, close-out legibility (T-0795), round ledger (T-0826) — all lead-as-poller.
  Done when: the lead's tool-call count on a finished task's accept→land→close path is zero; a SubagentStop event drives review→accept→land headless and the lead only sees exceptions.

- **Handle same-parent-lease and shared-session identity for parallel lanes** (FIX) — value 3 — effort S — risk low — category: concurrency
  Why: T-5720 — parallel builders share the lead's session id, so a lane's own hold blocks its sibling (T-5591/T-5709/T-5712). Catch-question: *"When N builders share one parent identity, how do leases and pre-claims distinguish self from sibling?"* The class: every concurrency feature that assumed one-session-per-lane (bus leases, lane pre-claims, the format-on-edit hook).
  Done when: a same-parent hold on a *different* task is treated as advisory, and a test with three sibling lanes in one parent session shows no false self-block.

- **Auto-file cross-task blockers (red trunk, missing select.md) as their own tasks** (FIX) — value 4 — effort S — risk low — category: reliability
  Why: T-5718 — a Landed no-GIANT test failed on select.md and silently blocked the closes of T-3265 and T-3510; nothing surfaced it until the user hit it. Catch-question: *"When a close is blocked by a state I didn't author, who files that as work?"* The class: "auto-file a task when anything waits on a hand-run command" and the whole blocked-task invisibility.
  Done when: a close blocked by a pre-existing red (not the lane's own) auto-files a named task for it, and `sampo why` names the blocker on the held close.

- **Predict trunk red before accept, and route it to a card checker** (PERFORMANCE) — value 4 — effort M — risk med — category: reliability
  Why: T-5718 class: trunk goes red *after* land, then blocks others. Catch-question: *"Can I know a lane will break trunk before I accept it, rather than after?"* The class: the gate-fixer cards, the "predict before accept" idea, and the 87-test-class CHANGELOG re-run (the re-run *cost* is itself the blind spot — nobody sized why one file reruns everything).
  Done when: an accept that would leave trunk red is refused pre-accept with the failing class named, and a test proves the red is caught before, not after, land.

- **wild — A context-budget "load shedder" that routes heavy re-reads to local models** (wild) — value 4 — effort M — risk med — category: cost
  Why: T-5683/T-5687 class, extended: the *pattern* is that expensive context gets re-read on the most expensive model by default. Catch-question: *"Which reads could be done by a free local model without losing quality, and who decides?"* Nobody asked about per-read model routing, only per-agent.
  Done when: a reader-type call over >8000 chars of context defaults to a local model and passes a quality spot-check; the ledger shows Claude reads dropped.

- **wild — "Would a card / a hook / an MCP exposure have caught this" post-mortem tag on every miss** (wild) — value 3 — effort S — risk low — category: observability
  Why: The whole blind-spot class is *the user discovering a missing capability by hand*. Catch-question: *"For each hand-turn the user or lead took, was that a missing card, a missing hook, a missing MCP exposure, or a genuinely-new capability?"* The pack's own open question (share of 92 card requests that are really missing hooks/MCP) is unanswered. This makes the blind-spot-detection itself automated.
  Done when: every closed task that involved a hand-done chore carries a tag (card/hook/mcp/new) and a monthly report lists the most-missed class.

- **wild — A "no-lead" drill: run a full task end-to-end with the lead's tool calls forbidden, and fail loudly where it can't** (wild) — value 4 — effort L — risk high — category: autonomy
  Why: T-5719, extended to a test. Catch-question: *"If I ban the lead from calling any tool, which parts of the pipeline break — and where do I need events or cards?"* This is the executable proof of the mission's "lead needs no tool calls," and it forces the gap list to be *measured*, not claimed.
  Done when: `sampo run --lead-lock` completes a sample task with zero lead tool calls; every failure it hits is auto-filed as an autonomy gap task.

- **Recover the "user's hand work" as the first measured baseline, not a guess** (FEATURE) — value 4 — effort M — risk low — category: cost
  Why: The pack's open question — "which card calls would Claude have done by hand anyway, so saved turns are measured not claimed" — was never answered by any idea. Catch-question: *"What is the hand-baseline turn count for each chore, so a card's value is a measured delta?"* The class: the "card saved you" receipt, the savings pool, and "score cards by user KPIs" — all currently *claimed*, not measured, because the baseline was never captured.
  Done when: each of the first 10 card calls logs a "hand-equivalent turns" estimate and the ledger reports a measured, not asserted, saved-turns number.

- **Treat the state folder and ledgers as a growth-bounded, secret-scanned store** (CLEAN) — value 3 — effort S — risk low — category: privacy
  Why: The 92 card requests, requests.jsonl redaction (T-5683-class), and "scan the state folder for secrets" all sit unconnected. Catch-question: *"As the unattended pipeline writes more state (ledgers, reports, briefs), what stops it leaking secrets or bloating unbounded?"* The class: state-folder growth budget, ledger redaction, and every new unattended writer — none scoped for privacy or size.
  Done when: `sampo doctor` fails on a secret pattern in the state folder and on a state folder over its growth budget; a test plants a secret and a 500 MB file and both are caught.

Next question: What is the measured per-turn context cost of the lead vs each subagent type today, so "near-zero lead calls" can be tracked as a number rather than a claim?
Next question: Which of the user's recurring hand chores (the "own words" list) are *already* one hook or MCP call away, versus a genuinely new capability — i.e., is the biggest gap a missing wiring or a missing feature?
