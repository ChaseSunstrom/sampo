# Brainstorm — lens: performance: wall clock from request to landed

- **Run gates on a structural hash, not a full test suite** — PERFORMANCE — value 5 — effort M — risk med — gate
  Why: Gate mean is 153 min; the gate re-runs the entire suite per train. Compute a dependency closure of *changed* files; run only tests whose import/require graph intersects the diff. Full-suite runs only when the closure exceeds N%. This cuts 153 min toward the 9.2-min observed best.
  Done when: a 7-lane train whose changes touch 3 files runs a gate that executes ≤ 20% of total test classes and passes.

- **Speculative warm-pool: keep 4 builder slots always hot, never cold-start** — PERFORMANCE — value 5 — effort S — risk low — throughput
  Why: Lanes parked at train start wait 30–60 min for land to finish; a finished resolver never starts the next. A warm pool of 4 `sampo code` sessions with pre-loaded context eliminates the 30–60 min dead gap. 19 lanes died on reboot because they were cold at restart; warm slots resume from checkpoint.
  Done when: the wall-clock gap between "land finishes" and "next builder starts editing" is ≤ 2 s.

- **Pipeline overlap: start the next train's gate while the current train merges** — PERFORMANCE — value 5 — effort M — risk med — throughput
  Why: Gate is 153 min, merge is serial. If train N is merging, train N+1's gate can run on a shadow clone simultaneously. The merge is a fast git operation; the gate is the bottleneck. Overlap shaves the gate time from the critical path.
  Done when: two consecutive trains land with wall-clock less than gate + merge (not gate + merge + gate + merge).

- **Pre-compile the plan pack in one batched headless job before the builder starts** — PERFORMANCE — value 4 — effort S — risk low — one-shot
  Why: Plan-gate retries cost 3–4 refused rounds per M plan. Pre-compile the plan pack (acceptance criteria, file scope, verify commands, known flake classes) into a single typed artifact *before* the builder session starts. The builder reads one file, not 5 re-queued context loads. This removes the 3–4 retry turns from the critical path.
  Done when: a builder session starts with zero plan-gate retry turns; the plan pack is pre-validated by a schema check.

- **Hermetic per-lane build cache with mtime-free invalidation** — PERFORMANCE — value 4 — effort M — risk low — flake
  Why: The cargo target dir flake parked 16 lanes; two checkouts sharing one target dir caused stale binaries by mtime. Give each lane its own `CARGO_TARGET_DIR` (or `PYTEST_CACHE_DIR`, `node_modules/.cache`) keyed by worktree path. Isolate build artifacts so no cross-lane contamination. This eliminates the 42-min gate wasted on a false red.
  Done when: two lanes running the same test class in parallel both pass, with no shared build directory.

- **Cache guard verdicts by command AST + tree hash** — PERFORMANCE — value 3 — effort S — risk low — hook-latency
  Why: 368 slow PreToolUse hooks today, mean 1.2 s, 73 timeouts. The guard re-evaluates the same command pattern (e.g., `cargo test -p foo`) against the same tree repeatedly. Cache the verdict keyed by (command AST, tree HEAD hash). On cache hit, skip the state stage entirely (44 ms → <1 ms).
  Done when: a repeated `cargo test` call in the same tree takes <5 ms in the hook.

- **Batch all ready accepts into one headless pass, not per-lane** — PERFORMANCE — value 4 — effort S — risk low — one-shot
  Why: The lead spends turns on review rounds, five audit texts per accept, re-queuing parked lanes. If 7 lanes are ready, run one headless `sampo run --accept-batch` that processes all 7 in a single context load, emitting typed verdicts. This collapses 7 × (review + 5 audits) into 1 context load + 7 verdicts.
  Done when: accepting 7 lanes takes ≤ 1 lead turn and 1 context load.

- **Type every spawn at the chokepoint with a model + maxTurns + token cap** — PERFORMANCE — value 4 — effort S — risk low — cost
  Why: 59% of weekly limit used, projected 199% by Wednesday. If every spawn (builder, reviewer, headless run) passes through one policy function that assigns model tier, max turns, and token cap based on task risk, there is no accidental Opus call for a chore. This is the cost gate that makes "10× cheaper" enforceable.
  Done when: `sampo doctor` reports zero spawns that exceeded their typed budget.

- **wild — Speculative whole-lane: launch the builder before the plan gate confirms** — PERFORMANCE — value 5 — effort L — risk high — throughput
  Why: Plan-gate retries cost 3–4 rounds; the builder waits for plan approval. Launch the builder *speculatively* on the draft plan; if the plan gate rejects, the builder's work is discarded (it's in a worktree, cheap to kill). If the plan passes (likely), the builder is already 30+ min into editing. This shaves the plan-gate latency from the critical path. Trade-off: wasted compute on rejected plans; mitigated by the cheap local model for speculative builds.
  Done when: a builder starts editing ≤ 5 min after the task is filed, with plan-gate still pending.

- **wild — Predict-and-precompute: run the next chore while the current one finishes** — PERFORMANCE — value 4 — effort M — risk med — throughput
  Why: The lead's loop is serial: review → fix → review → accept → close. If chore N is in its second review, chore N+1's pre-work (plan pack, warm pool, gate pre-run on a shadow clone) can start *now*. A tiny local-model router (or even a static schedule) identifies which chore is "next" and pre-runs its deterministic prep. This pipelines the lead's serial loop.
  Done when: chore N+1's builder starts ≤ 10 min after chore N's review begins, not after it ends.

- **wild — "Gate on green shadow": run the gate on a shadow clone, land in <1 min if green** — PERFORMANCE — value 5 — effort L — risk med — one-shot
  Why: Gate is 153 min because it runs on the actual trunk, blocking everything. Run the gate on a shadow clone (same tree, same test suite, isolated cache). If green, the actual merge is a fast git operation (<1 min). If red, the shadow clone is discarded, and the culprit is identified in isolation without parking the real trunk. This decouples gate latency from merge latency.
  Done when: a 7-lane train lands in ≤ 5 min when the gate passes, with the gate running in the background on a shadow clone.

- **Cut the state-folder stat walk from 3,500 files to an indexed manifest** — PERFORMANCE — value 4 — effort S — risk low — hook-latency
  Why: The stat walk over 3,500 brief files blows up under load (44 ms idle → 1.2 s under contention). Replace it with a single `manifest.json` that lists all brief files with their mtime and hash. The guard reads one file instead of walking 3,500 inodes. Update the manifest on write (atomic rename).
  Done when: the state stage completes in <10 ms under load 40.

- **Pre-warm the next train's test dependencies while the current gate runs** — PERFORMANCE — value 3 — effort S — risk low — throughput
  Why: When the gate finishes, the next train's build must compile dependencies from scratch. If the next train's changed files are known (they are: they're in the queue), pre-compile their dependencies during the current gate's run. This is idle-time work that fills the 153-min gate with useful prep.
  Done when: the next train's first build after gate completion is <5 min (not 15+ min).

- **wild — "Zero-poll" exception bus: the lead never polls, it is interrupted** — PERFORMANCE — value 5 — effort M — risk med — one-shot
  Why: The lead spends turns polling: "is the gate done?", "is the review ready?", "is the close queued?". Each poll is a tool call, a context re-read, a token burn. Replace polling with a single exception bus: the lead's session receives a typed event *only* when something needs its attention (gate red, review passed, close ready). The lead does zero polling turns. This eliminates an entire class of lead chore turns.
  Done when: the lead's session log shows zero "check status" or "poll" tool calls across a full day of operation.

- **wild — "One-key" launch: one command starts the entire pipeline with zero lead turns** — PERFORMANCE — value 5 — effort L — risk high — one-shot
  Why: The user said: "if I ask you to do something, you should be able to do it without me running a command." A single `sampo go TASK_ID` command compiles the plan, launches the builder, starts the gate, runs review, accepts, closes, and lands — all headless, zero lead turns. The lead is only invoked on exceptions. This is the "one key" mode: one keystroke does the whole day.
  Done when: a task goes from `sampo go` to landed with zero interactive lead turns, and the lead is only called if a gate fails or a review rejects.
