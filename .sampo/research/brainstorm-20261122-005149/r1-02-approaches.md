# Brainstorm — lens: approaches

**Answering an earlier question (approaches lens):** "What share of the 92 card requests are really a missing hook or a missing MCP exposure rather than a missing card?" — a large share. The recurring chores in the user's own words (read report, prep reviewer, fix round, accept, poll land, close, re-brief, capture follow-up) are *missing triggers*, not missing cards: the tool to do each already exists, nothing fires it headlessly. So wiring the chore into the event mesh (idea 1) should precede new card authoring.

- **Wire every named chore into the event mesh, not the lead** — PERFORMANCE — value 5 — effort M — risk med — category: automation
  Why: the gap list names the exact lead chores (read reports, prep reviewers, fix rounds, accept, poll lands, close, re-brief, capture follow-up), each a ~180k-context tool call; the T-5706–5708 lane pilot already fires review/fix/accept headless on SubagentStop. Trade-off: hooks are reactive, so proactive planning still needs a home (idea 6).
  Done when: a closed lane's report-read, reviewer-prep, fix-round, accept, land-poll and close produce zero lead tool calls in the ledger.

- **Do less: shrink the lead's context so it stops needing calls** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: the pain is the 180k re-read per call, not the count; the pack already has the one-line startup, compact `task show`/`lane show`, auto-evidence, code-start card and resume brief. Trade-off: asymptotes to cheap, never zero — it compounds idea 1 but can't reach it alone.
  Done when: a lead turn's context delta on a routine chore is under the budget set for it (measured, not claimed).

- **Reuse `samo run` + the free JARVIS local models as the whole backbone** — PERFORMANCE — value 4 — effort S — risk low — category: reuse
  Why: the pack says `sampo run` already works the queue headless (`claude -p`, `--parallel`, `--max-usd`) and "local models on the JARVIS box (free) run brainstorms and bulk reads; Claude only where needed." Trade-off: local models are weak, so quality gates still need Claude — but this is the cheapest path to "cheap."
  Done when: a full round of planning, bulk reads and brainstorms completes with zero Claude tokens, only local.

- **Run a fresh-context lead per phase with a verified handoff receipt** — FEATURE — value 4 — effort M — risk med — category: context
  Why: no single lead should ever hold 180k; planner-, builder-, reviewer-, closer-leads each get a compact fact receipt, so the "lead" is a cheap chain, not one giant context. Trade-off: loses continuity; correctness hinges on the receipt's completeness (the bus already exists).
  Done when: no lead session's context exceeds the per-phase cap across a full task.

- **Invert pull→push: stream compact events into the lead, capped** — FEATURE — value 4 — effort M — risk med — category: unconventional
  Why: the lead is re-reading because it pulls; hooks already inject (SessionStart/compaction), so make the lead an append-only event log it never re-reads. Trade-off: an uncapped event flood bloats the very context we're shrinking — needs a hard stream budget.
  Done when: the lead learns of a land, review verdict or fix via an injected line, with zero Read/`task show` calls.

- **Give the loop one headless orchestrator; the lead becomes an exception terminal** — FEATURE — value 5 — effort L — risk high — category: architecture
  Why: "the lead makes near-zero tool calls" is only fully true if the daemon, not the lead, owns plan→brief→build→review→fix→accept→land→close→trunk-red; reuses `samo run` as the worker layer. Trade-off: a new state machine that must "ask nothing mid-run" (steer) and survive crashes (idea 9).
  Done when: a full mission runs to close with the lead session never launched.

- **Put one cheap local router at the spawn chokepoint to pick specialist, card, tier** — FEATURE — value 4 — effort M — risk med — category: cost
  Why: "route every subagent and model spawn through one policy chokepoint" already exists; make the *decider* a free local model, so every event costs little and no human/lead loop runs. Trade-off: router errors cascade into wrong-model spawns — needs a policy floor and a fallback to the bigger model.
  Done when: 90% of spawns are chosen by the local router within the per-event token cap.

- **Precompute the plan pack in one batched headless job** — PERFORMANCE — value 3 — effort M — risk med — category: planning
  Why: planning + briefing + reviewer-prep are the lead's batchable half; one job emits a single compact pack consumed in one read. Trade-off: batch latency and a plan that goes stale if the tree moves under it.
  Done when: planning/briefing/reviewer-prep for a task appear as one pre-computed pack, one read.

- **Make the loop crash-safe (blackstart, dead-man's switch, quarantine) before going headless** — SECURITY — value 4 — effort M — risk low — category: reliability
  Why: "fully automated, unattended" is only trustworthy with crash recovery; T-0798 defers exactly "blackstart, crash-loop quarantine, replay." Trade-off: it's an enabler, not a user-visible win, but without it ideas 6 and 10 are a liability.
  Done when: a killed orchestrator restarts and resumes the in-flight lane from state with no lost work.

- **Delete the lead: `samo autopilot` as the default, human as an exception inbox** — FEATURE — value 5 — effort L — risk high — category: bold (wild)
  Why: the request's endgame is "you don't prompt, wait or check"; the cleanest reading is that the lead is a *mode*, not the default, and the human only opens an inbox (user question, security call, 3-strike). Trade-off: biggest trust jump; needs ideas 9 and the SLO (idea 13) before anyone believes it.
  Done when: a user can leave a repo to `samo autopilot` and return to a final report with zero prompts.

- **Run the pipeline speculatively: launch N+1 before N confirms, two-phase apply** — PERFORMANCE — value 3 — effort L — risk high — category: speed (wild)
  Why: "incredibly fast" means collapsing wall-clock to the critical path; optimistically fire review/fix/land and roll back on misprediction (two-phase apply with a content-hash precondition is the safety net). Trade-off: wasted work and rollback cost when the prediction is wrong.
  Done when: end-to-end round time drops measurably vs. the sequential baseline on the replay set.

- **Record and replay the lead's current tool calls as the pipeline spec and baseline** — FEATURE — value 4 — effort M — risk low — category: measurement (wild)
  Why: you can't prove "near-zero" without a baseline; recording the lead's actual chore calls both *specifies* what the headless pipeline must cover and *measures* the drop. Trade-off: recording adds overhead and bakes in current (possibly suboptimal) behavior.
  Done when: each chore has a recorded call sequence and the pipeline passes it with 0 lead calls.

- **Put a tool-call budget SLO on the Board, metered per run** — PERFORMANCE — value 4 — effort S — risk low — category: observability (wild)
  Why: "stay incredibly fast and cheap" is only honest as a number; the Board already shows state and the latest decision — add the lead's tool-call count per run with a ~0 target. Trade-off: a number can be gamed if it's the only signal, so pair it with the SLO and the replay baseline.
  Done when: the Board shows lead tool-calls/run and a run exceeding the SLO is flagged red.

Next question: does the harness actually allow a headless daemon to *inject* context into a lead session (or must the lead stay a poller), which decides whether idea 5 or a true push model is buildable?
Next question: of the ~180k per call, how much is the fixed project block vs. the live tree, so we know if shrinking context (idea 2) or fresh-context phases (idea 4) is the bigger win?
