# Brainstorm — lens: approaches

The request is a *control-architecture* question: the lead is currently the scheduler, and every chore is a turn it has to spend. The approaches span "swap the scheduler," "move the loop out of the turn model," "compress the state," "reuse what exists," and "do less."

- **Make `sampo run --auto` the only lead path; the lead becomes an exception inbox** — APPROACH (reuse, best first) — value 5 — effort M — risk med — category: architecture
  Why: the pack shows `sampo run` already works the queue headless (`claude -p`, `--parallel`, `--max-usd`) and a headless worker never wakes the lead. That is the loop already built; the gap is that the lead still does the launching/review/fix/accept by hand. Reuse the existing headless runner as the orchestrator and delete the lead from the chore path.
  Done when: a full task (plan→build→review→fix→accept→land→close) runs with the lead session issuing zero tool calls; the only lead messages are exceptions.

- **Invert pull→push: stream compact typed events into the lead, capped** — APPROACH — value 4 — effort M — risk low — category: architecture
  Why: "each is a tool call that re-reads ~180k context." The real cost is re-reading context per pull. Push a ≤500-token event (builder-done, review-verdict, land-queued, trunk-red) into the lead on an event bus, and the lead reacts without calling.
  Done when: a run's total lead-token reads drop ≥10× vs the recorded baseline of the same task before.

- **Risk-scaled ceremony: compile the shortest safe pipeline per task** — APPROACH (do less) — value 5 — effort M — risk med — category: cost
  Why: the user's own words: "why isn't there a faster way? … waste money by doing the whole process." A trivial task shouldn't run the same loop as a risky one. One compiled pipeline graph chosen by a risk classifier (diff size, protected-core touch, test surface), fast-path for low risk.
  Done when: a low-risk task completes with ≤3 pipeline stages and the fast-path is asserted in a test.

- **Reuse the JARVIS local models as the whole chore backbone** — APPROACH (reuse) — value 4 — effort S — risk low — category: cost
  Why: pack: "Local models on the JARVIS box (free) run brainstorms and bulk reads; Claude only where needed." Route the high-volume, low-value chores (read builder reports, close tasks, re-brief, capture follow-ups, trunk-red triage) to local models; escalate only typed failures.
  Done when: a run reports which chores ran on the local engine, and local spend is ~0 while Claude spend drops measurably.

- **One cheap local router at the spawn chokepoint** — APPROACH — value 4 — effort M — risk med — category: cost
  Why: every subagent/launch already goes through a point; adding a 5-token classifier there picks specialist-vs-card-vs-tier without the lead deciding. Cheaper than the lead reasoning about model choice every time.
  Done when: every spawn in a run carries a router-chosen tier and the choice is logged; no spawn is picked by the lead.

- **Do less: shrink the lead's context so it stops needing calls** — APPROACH (do less) — value 4 — effort M — risk low — category: cost
  Why: the lead calls tools to *find* state it doesn't have. If the lead holds a compact state token (open queue, lanes, pending reviews, trunk state), it acts on what it knows. This is the cheapest fix before rebuilding the loop.
  Done when: a lead session answers "what's in flight" without a single tool call.

- **Fresh-context lead per phase with a verified handoff receipt** — APPROACH (unconventional) — value 3 — effort M — risk med — category: architecture
  Why: instead of one long 180k context that must be re-read, each phase (plan, review, accept, close) gets a fresh lead with only the verified handoff receipt. Avoids the re-read entirely at the cost of a small receipt-verification step.
  Done when: a phase transition consumes ≤2k tokens of receipt and the receipt's claims are checked against tree-hash before the next phase starts.

- **Batch independent chores into one headless run** — APPROACH — value 3 — effort S — risk low — category: cost
  Why: closes, re-briefs and follow-up captures are independent and fire in bursts. Batching them into a single `sampo run` amortizes the context load that per-chore launches repeat.
  Done when: a burst of ≥5 independent closes costs one context load, not five.

- **wild — Kill the lead: Sampo runs as a resident daemon, human is an exception inbox** — value 4 — effort L — risk high — category: architecture
  Why: the request's end-state is "you don't need to do anything." The strongest reading is that the *lead session itself* is the thing to delete; a daemon owns the whole chore loop and only surfaces the one thing only the user can do. Nothing in the pack does this yet.
  Done when: a run completes with no lead session started at all, and a kill-switch + dead-man's switch halts cleanly if the daemon dies.

- **wild — "No-lead" conformance bench: forbid the lead's tool calls and fail loudly** — value 4 — effort M — risk low — category: verification
  Why: the goal is "the lead makes near-zero tool calls" — but that's a metric that can quietly regress. A bench that runs a real task with lead tool calls *forbidden* turns the goal into a test that fails where automation is missing. Best evidence this is actually done, not claimed.
  Done when: the no-lead bench passes on the recorded task set and fails on a deliberately de-automated chore.

- **wild — Speculative pipeline: launch N+1 before N confirms, two-phase apply** — value 3 — effort L — risk high — category: performance
  Why: "staying incredibly fast." The merge train and review serialize today (T-5368 moves closes off the train). If the next chore's read-only work can start while the current gate runs — applied only after N confirms via a two-phase commit with content-hash precondition — wall time drops.
  Done when: overlapping speculative read phases cut end-to-end time on a multi-task run, and a rejected N+1 reverts to identical bytes.

- **Record the lead's current tool calls as the pipeline spec, then replay** — APPROACH — value 3 — effort S — risk low — category: verification
  Why: before designing the loop, capture what the lead actually does on a real run (the gap lists them: read reports, prep reviewers, send fixes, accept, poll, close, re-brief, capture). That recording is both the spec for the pipeline and the baseline to prove the saving. Cheap, and it prevents building the wrong loop.
  Done when: a recorded run's tool-call sequence is replayed by the headless pipeline with the same final tree state.

- **wild — "One key" mode: one keystroke does the whole day, with a pre-run promise** — value 3 — effort M — risk med — category: delight
  Why: "everything automated, incredibly fast" is also a UX ask. One keystroke launches the run and shows a *pre-run* promise (what it'll do, predicted cost, the one thing only the user can do) rather than a post-run receipt the user has to read. Turns autonomy into a glance.
  Done when: one keystroke starts a full run and the promise's predicted cost lands within a stated bound of actual spend.

- **wild — Local-model dead-man's heartbeat: if the lead/Claude dies, JARVIS keeps the train alive** — value 3 — effort M — risk med — category: reliability
  Why: an unattended pipeline must survive the big model dropping (compaction, kill, usage-limit pause — all in the steers). A cheap local model holds the loop alive through those faults so the run doesn't stall waiting on the expensive engine.
  Done when: a planted mid-run lead-death is absorbed and the task still lands, with the recovery logged.

Next question: what is the recorded baseline — how many tool calls and how many lead-tokens does the current lead actually spend on one representative end-to-end task — so "near-zero" and "incredibly fast" have numbers to be tested against?
Next question: which of the named chores (read reports, prep reviewers, fix rounds, accept, poll, close, re-brief, capture) are *independent* vs *order-dependent*, because that determines whether batching and speculative N+1 are safe at all?
