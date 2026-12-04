# Brainstorm — lens: performance: wall clock from request to landed

Performance lens: wall clock from request to landed. Round 3 = gaps, second-order, and what a fully-featured version still lacks. I focus on what the measured evidence shows is *actually* eating wall clock and what earlier rounds under-tuned.

**Answers to earlier-brainstorm questions (performance lens):**
- Hard per-run ceiling: set per-task by task-kind × diff-size (S/M/L) with a worst-case bound, not one number; the 10x baseline is the ceiling.
- Most expensive chore: reading/re-writing reports and plan-gate retries (3–4 rounds), not launch — target those two.
- Absent guarantee: the *idempotent, crash-safe close* (restart dropped 60 closes); that is what stalls "landed" most.
- Source of truth for "red": the gate runner's verdict; select.md must be generated from it or hand-kept is a wall-clock tax.
- Cheapest-model-per-gate map: not yet; build it from the card ledger's per-card pass rates.
- Smallest event schema: one typed `chore` event (stage, verdict, cost, files, tree-hash) — no prose.

**Ideas, best first:**

- **Index the state folder; kill the 3,500-file stat walk** (FIX) — PERFORMANCE — value 5 — effort M — risk low — state
  Why: evidence says the stat walk is what blows hook latency under load (1.2 s mean, 73 timeouts, 52 skipped notes); idle is 44 ms. Every skipped note is a lost card hint = an extra turn later. This is the single biggest *measured* hook win.
  Done when: `sampo doctor` reports state-stage mean < 100 ms at load 40 and zero skipped notes in a full gate.

- **Overlap gate and next-train pre-warm** (PERFORMANCE) — FEATURE — value 5 — effort M — risk med — throughput
  Why: evidence shows gates mean 153→9.2 min and lanes park at train start waiting for land (30–60 min). Run the next train's test deps + shadow merge while the current gate runs; speculative N+1 already noted but not wired to the *gate* specifically.
  Done when: median wall-clock from "train start" to "next lane unblocks" drops by ≥50% with no red introduced.

- **One deterministic accept verdict, not five audit texts** (PERFORMANCE) — FEATURE — value 5 — effort M — risk med — acceptance
  Why: five audit prose texts per accept burn lead turns and tokens; evidence lists them as a top lead chore. Compile to one typed verdict + machine patch; this is second-order over "replace prose reports" — it cuts the *accept* wall clock, not just tokens.
  Done when: accept for a green lane is one lead turn (sign) and produces zero free-text audit fields.

- **Pre-flight the plan-gate locally, first submission passes** (PERFORMANCE) — FEATURE — value 4 — effort S — risk low — one-shot
  Why: evidence: 3–4 refused plan-gate rounds per M plan (confidence wording, Undo lines, rival read). A local schema/wording linter pre-validates so the first submission is accepted. Cuts the single most repeated back-and-forth.
  Done when: ≥95% of M plans pass plan-gate on first submission in a week of runs.

- **Reboot-safe close: journal closes + worktree leases, replay on start** (PERFORMANCE) — FEATURE — value 5 — effort M — risk med — reliability
  Why: evidence: land restarts dropped queued closes (60 merged lanes open, 10 GB worktrees); each reboot killed 19 builders of unsaved work. This is the missing *idempotent close* guarantee. Wall clock to "landed" is dominated by recovery here, not by the gate.
  Done when: after a `kill -9` mid-land, `sampo recover` lands all closed lanes with zero manual re-close and no orphan worktrees.

- **Hermetic per-lane build/test cache (mtime-free)** (PERFORMANCE) — FIX — value 5 — effort M — risk med — isolation
  Why: evidence: two checkouts sharing one cargo target dir, stale binary by mtime, flaky class parked 16 lanes and the gate blamed all of them. A shared-cache flake is a pure wall-clock tax that *looks* like a code failure.
  Done when: the flaky class passes in parallel checkouts for 100 runs, and no lane is parked for a class red in all subset trees.

- **Classify environment-reds before blaming lanes** (PERFORMANCE) — FIX — value 4 — effort S — risk low — triage
  Why: evidence: shape cull blamed all 16 lanes for a class red in every subset tree; a blame search parked every lane. A cheap "is this red in ALL subset trees / all checkouts?" check classifies it environment and skips the 42-min gate.
  Done when: a class red in all subsets is auto-classified environment and no lane is parked, in the 09:23-train replay.

- **Resume killed builders from a compact checkpoint receipt** (PERFORMANCE) — FEATURE — value 4 — effort M — risk med — recovery
  Why: evidence: reboot re-launched 19 builders and each "re-read its brief from scratch." A compact receipt (diff-so-far + tree-hash + turn count) lets a builder resume instead of re-deriving — a large hidden wall-clock cost on every crash.
  Done when: a relaunched builder resumes with context ≤10k tokens and re-lands the same diff with no re-read of the full brief.

- **Cache guard verdicts by command AST + tree hash** (PERFORMANCE) — PERFORMANCE — value 4 — effort S — risk med — guard
  Why: evidence: 368 slow PreToolUse hooks today, max 5.1 s. The same command+tree re-decided repeatedly is pure latency. Second-order over "AST-parsed guard" — adds the *cache* the parse needs to pay off.
  Done when: a repeated identical command in an unchanged tree returns in <5 ms, verified in `sampo doctor`.

- **Bound advisory hooks; let safe ones skip under load** (PERFORMANCE) — FIX — value 4 — effort S — risk low — guard
  Why: evidence: 73 hooks timed out, 52 skipped notes; load ~40 on 16 CPUs. A hard per-hook latency budget with a *safe-skip* path (log + defer, don't block) keeps the pipeline moving when the box is hot.
  Done when: under load 40, no PreToolUse hook blocks a tool call longer than its budget, and skipped notes are deferred, not lost.

- **Idle-time lane filling: schedule parked/resumable lanes into gate and review waits** (PERFORMANCE) — FEATURE — value 3 — effort M — risk med — throughput
  Why: evidence: gates take minutes; idle windows are wasted. Fill 30–60 min gate waits with independent lane work so wall clock to "landed" for the batch shrinks. Second-order over "idle-time work" but tuned to *batch land*, not just CPU.
  Done when: ≥50% of gate wall-clock has at least one independent lane progressing, measured per train.

- **wild — Speculative whole-lane with two-phase shadow-merge** (PERFORMANCE) — FEATURE — value 4 — effort L — risk high — speculation
  Why: nobody has speculatively *merged*, only speculatively launched. Launch builder pre-plan-gate-confirm, dry-merge onto trunk in a shadow clone while the gate runs; if shadow green, land in <1 min. Highest-risk, highest-reward; the evidence (153→9.2 min gates) says the payoff is real.
  Done when: one S-lane lands end-to-end with the shadow-merge green and zero reds, wall clock < half a cold lane.

- **wild — "Gate on green shadow": skip the full gate when the shadow clone is green** (PERFORMANCE) — FEATURE — value 4 — effort M — risk high — speculation
  Why: second-order on the gate itself. If a shadow dry-merge + affected tests pass on a clone, the real gate is redundant re-work — run it only for the residual risk classes. Turns the gate from a serial wall into a fast-path check.
  Done when: a low-risk lane lands with only the shadow gate (no full suite) and a shadow re-verify on green catches zero regressions over a week.

- **wild — "Birth protocol": warm a new repo/first lane in ~10 min, no cold-start tax** (PERFORMANCE) — FEATURE — value 3 — effort M — risk med — cold-start
  Why: first-run cost is a hidden wall-clock killer and is untested (evidence mentions cold-start budgets for surfaces but not for a *new repo's first lane*). A pinned bootstrap probe (stack, verify, guard policy, warm pool) makes the first landed task as fast as the tenth.
  Done when: a fresh clone's first S-lane lands within 1.5× of a warm repo's, verified in a zero-config canary.

Next question: what is the measured per-stage wall-clock breakdown (plan → build → gate → review → accept → land) for one real S-lane, so we know which stage the overlap and pre-flight work actually unblocks rather than which we assume?
Next question: does any existing local-model already pass the plan-gate and reviewer acceptance bars per task kind, and at what cost — because that decides whether the "local as the whole deterministic layer" idea is a 2x or a 10x?
