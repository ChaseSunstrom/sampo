# Brainstorm — lens: capability map

- **Ship `sampo autopilot` as the default lead path** — FEATURE — 5 — L — med — autonomy
  Why: Mission says "lead makes near-zero tool calls"; the only way to guarantee zero lead turns is to promote the existing headless `sampo run` pipeline to the default and demote the interactive lead to an exception inbox. The pack shows `sampo run` already works the queue headless with `claude -p` workers, `--parallel` and `--max-usd`. Today the lead is the orchestrator by default; inverting that is the single highest-leverage capability.
  Done when: a fresh repo with one open task completes end-to-end (plan→brief→build→review→fix→accept→land→close) with the lead's tool-call count = 0 and the Board showing the run.

- **Add the full hook event graph as the check/guard seam** — FEATURE — 5 — L — med — reliability
  Why: "Everything automated end to end" requires Sampo to react to SessionStart, PreToolUse, PostToolUse, SubagentStart/Stop, Stop, and compaction without the lead polling. The pack lists PreToolUse and SubagentStop hooks existing, but the full event graph (especially Stop and compaction) is the seam that lets chore pipelines fire on state changes rather than on lead turns.
  Done when: `sampo doctor` reports every hook event wired and a synthetic session that emits each event type triggers the corresponding chore with no lead call.

- **Type and cap every pipeline stage with model + maxTurns at one policy chokepoint** — PERFORMANCE — 5 — M — low — cost
  Why: Pack evidence: "13 untyped Opus review stages used 101.6 Mtok" and "75 general-purpose agents a day." A single spawn-policy object (agentType, model, maxTurns, budget) that every stage must declare is the missing capability that makes "incredibly cheap" enforceable rather than accidental.
  Done when: a stage launched without a declared model or maxTurns is refused at the chokepoint, and `sampo why` names the missing field.

- **Risk-scaled ceremony: pick the shortest safe pipeline per task** — FEATURE — 5 — M — med — cost
  Why: User's own words: "For things like this that genuinely help in every way, and waste money by doing the whole process… why isn't there a faster way?" A three-tier pipeline (trivial / standard / high-risk) chosen at plan time from diff size, file scope, and test coverage is the capability the mission implies but the pack shows no selector for.
  Done when: a one-file doc edit lands through the trivial path in under 2 minutes with no review lane, while a multi-file logic change still gets the full loop.

- **Idle-time work: fill gates, builds and review waits with queued chores** — PERFORMANCE — 4 — M — low — throughput
  Why: Pillar 1: "never idle while a gate, build, pipeline or review runs." The capability that makes this true is a scheduler that, on every gate-open event, pulls the next independent task from the queue and starts it on the cheapest model that can. The pack shows `sampo run` can parallel, but nothing routes work into the gaps.
  Done when: with a 30-second gate open, the Board shows a new lane starting within 5 seconds of the gate opening, and the run's idle-time metric drops below 10%.

- **Compact handoff receipt: collapse the ~180k lead context into a state token** — PERFORMANCE — 5 — M — med — cost
  Why: "Each is a tool call that re-reads ~180k context." The capability that makes the lead cheap is not fewer calls but a state representation so small that a fresh-context model can resume any phase. The pack already has "one short startup line for fm-* agents" as a partial; the full capability is a typed receipt (task id, lane state, open evidence, next step) under 2k tokens that any subagent or fresh lead can consume.
  Done when: a killed lead session is replaced by a fresh 5-token-context model that resumes the task correctly, and the receipt is <2k tokens.

- **Record/replay conformance suite for the unattended path** — SECURITY — 4 — L — med — reliability
  Why: "Everything automated end to end" is untrustworthy without a replayable proof. The capability: record every event on the chore bus, replay it through a deterministic executor, and diff the outcomes. This is the "provable zero-touch" the mission needs. The pack shows no such suite.
  Done when: a recorded 5-task run replays byte-identical (modulo timestamps) through the pipeline, and a planted mutation in one chore fails the diff.

- **One autonomy dial, not per-stage toggles** — CLEAN — 4 — M — low — simplicity
  Why: The pack shows per-stage controls (risk, model, ceremony) but no single knob. A user-facing `sampo autonomy 0..5` that maps to the full pipeline policy (which stages run headless, which escalate, which ask) is the capability that makes "no tool calls" a user choice rather than a configuration maze.
  Done when: `sampo autonomy 3` changes the run's behavior observably on the Board (stages marked headless vs interactive), and `sampo doctor` names the current setting.

- **Wild: `sampo daemon` — a resident local process that owns the whole chore loop** — FEATURE — 5 — L — high — autonomy
  Why: The ultimate "lead makes zero calls" is no lead session at all. A daemon (systemd service or `sampo daemon`) that watches the repo, the merge train, and the queue, and runs the entire pipeline unattended, is the capability the mission implies at full autonomy. The pack shows `sampo run` as a command; a persistent daemon with a dead-man's switch is the missing surface.
  Done when: on a machine with no terminal open, a new task filed via `sampo task new` is planned, built, reviewed, and landed within 30 minutes, with the Board as the only UI.

- **Wild: Local-model reflex router — a tiny model that pre-runs chores before the lead thinks** — PERFORMANCE — 4 — M — med — cost
  Why: "Incredibly fast" means chores that are predictable (auto-evidence, per-lens reviewer pack, resume brief) should start before the lead's next turn. A 1B–3B local model on the JARVIS box that watches the event bus and fires the next chore in parallel is the capability that removes latency, not just cost. The pack shows local models running brainstorms; routing chores through them is the gap.
  Done when: in a 5-task run, at least 3 of the 5 review packs are ready before the builder's SubagentStop fires, and the total wall-clock is 20% shorter than the sequential pipeline.

- **Wild: "No-lead" drill as a standing exam** — SECURITY — 4 — M — low — reliability
  Why: The only way to trust "zero tool calls" is to forbid them and see what breaks. A standing test (like the existing exam arms) that runs a full task with the lead's tool-call channel disabled, and fails loudly on any chore that can't proceed, is the capability that proves the pipeline is complete. The pack's exam framework has free arms and Haiku arms; a "no-lead" arm is the missing one.
  Done when: `sampo exam no-lead` runs a 3-task suite with the lead's tool channel closed, and every task lands green; a planted missing hook fails it.

- **Capability-gap board that auto-files every missing cell** — FEATURE — 4 — M — med — completeness
  Why: Pillar 2: "name the best products in this space, list everything they do, mark what this project has, half-has or lacks; every sensible gap becomes a task." The capability is a live board (the Board's 9th panel or a dedicated `sampo gap`) that ingests the capability map and files a task for each red cell automatically. The pack shows the Board but not an auto-filing gap tracker.
  Done when: after a `sampo gap --ingest` run, new tasks appear in the queue for every red cell, and the Board's gap panel shows the count and the top 3.

- **Predict trunk red before accept, route to a card checker** — FEATURE — 4 — M — med — reliability
  Why: "Trunk red: test_kalevala_landed.Landed no-GIANT case fails… blocks the closes of T-3265 and T-3510." A predictive gate that runs the affected test classes against the merged tree before accept, using the card's cached test results (tree-hash keyed), is the capability that prevents the land-backlog pile-up. The pack shows the test-selection mechanism (T-5587); the predictive pre-accept run is the missing step.
  Done when: a lane that would break trunk red is flagged pre-accept with the failing class named, and the fix round starts before the accept.

- **Exception-only UI: the Board as the sole lead surface** — CLEAN — 4 — M — low — ui
  Why: If the lead makes zero calls, the only UI it needs is the exception inbox. The Board's 9 panels are the full system state; the lead's role collapses to "watch the Board, act on red." A capability that strips the interactive lead to a read-only exception view (one panel: "needs you" with 0–3 items) is the UI that matches the zero-call mission. The pack shows the Board but not an exception-filtered view.
  Done when: `sampo watch --web` has an `--exceptions` flag that renders only items requiring user action, and the default view hides all headless pipeline state.

- **Wild: Dream the queue — overnight autonomous pass on local models** — FEATURE — 3 — M — med — cost
  Why: "Incredibly fast and cheap" at scale means the queue should be working while the user sleeps. An overnight job that runs the local JARVIS models over the full open queue (brainstorms, card canaries, trunk-red bisects, deferred tasks) and files a morning digest with completed items and blocked items is the capability that turns Sampo from a reactive tool into an autonomous worker. The pack shows `sampo night` for card canaries; extending it to the full queue is the gap.
  Done when: a 12-hour overnight run completes at least 5 deferred tasks on local models and posts a digest to the Board with items closed and items blocked with reasons.

Next question: what is the single biggest source of lead tool calls in the last 10 closed tasks (by call count), so the first chore to pipeline is chosen by evidence, not guess?
Next question: which existing hook events are already firing and logged, so the event-bus wiring starts from what's proven rather than what's assumed?
