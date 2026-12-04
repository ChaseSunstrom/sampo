# Brainstorm — lens: performance: wall clock from request to landed

- **Dry-merge every train before commit** — FIX — value 5 — effort M — risk med — category: merge gate
  Why: conflict markers in cli.py caused a SyntaxError, 77 red classes, and hours parked.
  Done when: an injected conflict marker fails in a dry-merge tree before any merge commit.

- **Gate affected dry-tree tests first** — PERFORMANCE — value 5 — effort L — risk med — category: gate speed
  Why: gate means fell from 153 min to 9.2 min, but full gates still pay for unrelated lanes.
  Done when: a 7-lane train with passing affected tests lands in under 15 min without a full-suite gate.

- **Classify flake classes before blaming lanes** — PERFORMANCE — value 5 — effort M — risk med — category: flake triage
  Why: one flaky cargo-target class parked 16 lanes; red in every subset tree blamed all lanes.
  Done when: a test red in every subset tree parks 0 lanes and is marked environment/flake.

- **Serve guard state from a brief index** — FIX — value 5 — effort M — risk low — category: hook latency
  Why: 368 slow PreToolUse hooks, 1.2 s state mean, and a stat walk over 3,500 brief files.
  Done when: p95 state stage is under 100 ms at load 40 without statting the brief directory.

- **Give lanes hermetic build targets** — PERFORMANCE — value 4 — effort M — risk low — category: build cache
  Why: shared cargo target makes tests flake; cargo caches once left 2.6 GB free.
  Done when: two parallel lanes never see a stale binary, and disk reaping keeps a 2 GB free floor.

- **Make plan-gate one-shot with schema validation** — PERFORMANCE — value 4 — effort S — risk low — category: plan gate
  Why: 3-4 refused plan-gate rounds per M plan for missing wording, Undo lines, rival read.
  Done when: 50 satisfiable M plans pass the plan gate on first submission.

- **Generate accept audits from typed events** — PERFORMANCE — value 4 — effort M — risk med — category: accept chore
  Why: lead spends turns on review rounds and five audit texts per accept; close typos need hand work.
  Done when: routine lane accept produces audits and close fields without lead tool calls.

- **Make land restart-safe with a durable close queue** — FIX — value 4 — effort M — risk low — category: land reliability
  Why: land restarts dropped queued closes, leaving 60 merged lanes open and 10 GB worktrees.
  Done when: a killed land resumes every close and prune within 5 minutes with no open merged lanes.

- **Resume killed builders from compact checkpoints** — PERFORMANCE — value 5 — effort M — risk med — category: crash recovery
  Why: reboots killed 19 builders; recovery re-reads each brief from scratch.
  Done when: after reboot, each lane resumes from last verified commit with under 2k tokens and no full brief re-read.

- **Lease hot files and generate conflict-safe shims** — FEATURE — value 4 — effort L — risk high — category: hot files
  Why: 11+ lanes parked on conflicts in cli.py, train.py, lanes.py, core.py, MASTER.md.
  Done when: a 10-lane cli.py train lands without hand conflict resolution for registration/facade changes.

- **Pre-warm the next train before the current one ends** — PERFORMANCE — value 4 — effort L — risk med — category: idle prefetch
  Why: wild — finished resolvers never start the next lane; hidden wall clock hides after gates.
  Done when: next train cache is warm before current gate ends and cold-start drops under 20%.

- **Meter wall-clock SLOs by stage and shed at risk** — FEATURE — value 4 — effort M — risk med — category: SLO control
  Why: wild — “10x faster” needs a number; stalls have no per-stage SLO.
  Done when: Board shows p50/p95 for build, review, gate, merge, close and defers low-risk work before an SLO miss.

- **Apply each train as one atomic verified patch** — PERFORMANCE — value 4 — effort L — risk high — category: atomic land
  Why: wild — partial lands, dropped closes, and self-restarting land come from landing code that changes the lander.
  Done when: a train killed mid-apply fully lands or fully reverts with zero open lanes or markers.

Next question: Which lead chore—audit texts, plan-gate retries, parked-lane re-queuing, or flake diagnosis—owns the largest measured wall-clock and token cost per landed task?
Next question: What hard wall-clock SLO (minutes from request to landed) and per-stage p95 targets should the scheduler optimize against, so shedding and pre-warming can be tested against a number?
