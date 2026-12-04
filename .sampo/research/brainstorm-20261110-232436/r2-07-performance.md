# Brainstorm — lens: performance

Reading the pack through the performance lens: the user wants an **order-of-magnitude** cut in time and cost per finished task, not a few percent. The evidence points at wasted frontier spend, sequential verification, and idle gaps. Existing ideas already cover local-model routing, cost tracking, and speculative gates. Here are the performance gaps those don't fill.

- **Tiered pre-verification ladder** — PERFORMANCE — 5 — M — low — perf
  Why: T-4157 root: "fixed" reported without checking the real thing (54 steers). Today verification is binary (full gate vs none). A cheap local-model probe (diff-against-repo-state) runs first; only if it's ambiguous do you spend frontier tokens. Cuts cost per finished task by avoiding full re-runs on green diffs.
  Done when: a green-diff task completes with zero frontier-model verification turns, and the ladder's hit-rate is reported per task.

- **Warm-context lane startup** — PERFORMANCE — 5 — M — med — perf
  Why: assumption: each lane re-injects repo state, card, and standing-intent from scratch on spawn. The pack shows cards, map, and steers are static per commit. Pre-stage a shared context snapshot (map + steers + card) in memory; lanes load it in ms instead of re-deriving. Idle-capacity lanes (T-4171) start faster.
  Done when: a lane's time-to-first-token drops by the measured context-derivation delta, visible in the cost-per-task number.

- **Blast-radius test selection on the merge train** — PERFORMANCE — 4 — M — med — perf
  Why: T-0788 (LSP for blast radius) is deferred. The merge train (Board panel 9) currently re-runs the full suite per land. A tree-sitter diff→test mapping runs only touched modules' tests per land, full suite only on train completion. Cuts wall-time per landed task.
  Done when: a single-file land runs <N% of the full suite and the full suite still runs once per train, both logged.

- **Predict-and-preempt cost before spend** — PERFORMANCE — 5 — L — med — perf
  Why: pack: "cut time and cost per finished task by an order of magnitude." A local model estimates a task's frontier-turn count and token cost from history (task kind + diff size) before a lane commits; if the estimate exceeds a threshold, it routes to local-first with frontier fallback. This is the measured lever the user named.
  Done when: the pre-task cost estimate correlates (r>0.7) with actual spend across 20+ tasks, and over-budget tasks auto-re-route.

- **Speculative parallel gate fan-out** — PERFORMANCE — 4 — S — low — perf
  Why: verification gates currently run sequentially after a lane. Run independent gates (test module, guard, cold read) in parallel the moment the diff exists, overlapping with the land-queue wait. Cuts the serial tail of every task.
  Done when: a task with 3 independent gates finishes its verification in the max single-gate time, not the sum.

- **Context compaction on session length** — PERFORMANCE — 4 — M — med — perf
  Why: pack: "a session's length doesn't degrade the work." Long sessions bloat context and cost. A cheap local-model pass compresses the transcript to a decision-relevant summary (promises, steers, open blockers) when token count crosses a bar, keeping frontier spend flat over a long run.
  Done when: a 500-message session's per-reply token cost stays within 20% of a fresh session's.

- **Cache repo state per commit, invalidate on diff** — PERFORMANCE — 3 — S — low — perf
  Why: the pack's map (9306 files) and card are re-derived. Keying them by HEAD commit means a no-op check (idle heartbeat, re-ask) reads a cached state instead of re-scanning. Cheap, removes a repeated full-tree cost.
  Done when: a no-diff re-check returns in <1s from cache and the cache hit is logged.

- **Adaptive wave size from live pressure** — PERFORMANCE — 4 — M — med — perf
  Why: T-0829 (lens scaling) and T-0832 (shell prefilter) are deferred; pack: machine-wide load (cpu.py) is a real signal. Wave size and lane count should track live CPU/load, not a fixed SESSION_K, so idle machine capacity converts to throughput and a loaded machine sheds work to local.
  Done when: lane count tracks the live load bar within a measured band across a run, logged on the Board.

- **Idle-time cost burn-down** — PERFORMANCE — 4 — M — low — perf
  Why: pack: "Sampo's background work runs on need and idle." Idle lanes are paid-for but idle. On idle, run the local-model improvement loop (replay yesterday's steers, refine the steer-class rules) so the same infrastructure that would sit paid is improving the cost model. Cuts cost-per-finished-task over the week.
  Done when: idle hours correlate with a drop in the weekly steer-rate, reported on the reliability scorecard.

- **Distill frontier traces into a local "reasoning cache"** — PERFORMANCE — 5 — L — high — perf
  Why: user's own words: "measure their performance and keep improving Sampo massively so it allows them to reach your capability." Record frontier-model reasoning at steer moments; when a local model faces a similar class, inject the distilled trace as context. Over time the local model solves more classes without frontier spend.
  Done when: a held-out set of steer-class tasks solved by the local model with injected traces matches frontier quality on ≥60% with no frontier turn.

- **wild — Live cost-per-reply meter with self-throttle** — PERFORMANCE — 5 — S — med — delight
  Why: pack: "keep improving." A per-reply token+time cost line at the top of every reply (already an idea) plus a self-throttle: when the session's running cost crosses a bar, Sampo automatically switches the next N steps to the cheapest local path and says why. The user watches cost fall in real time.
  Done when: a long session's per-reply cost line is visible and a cost-spike triggers an automatic local-fallback within the same turn.

- **wild — Speculative user-ghost pre-computation** — PERFORMANCE — 5 — M — high — delight
  Why: user: "find issues/problems before I do." Run the local-model ghost on the current diff in parallel with the main work, pre-computing the next-likely steer's fix. If the user sends that steer, the fix is already staged; reply latency for a predicted steer is near-zero. The cost is idle local compute, already paid.
  Done when: for predicted steers, the fix lands within one turn of the user's message, and prediction hit-rate is logged.

- **wild — Merge-train as a continuous integration pipeline** — PERFORMANCE — 4 — L — high — perf
  Why: the Board shows a merge train at the gate, but lands are discrete. A continuous pipeline keeps a rolling build warm (incremental compile, running tests on every land, not per-train), so a green land lands in seconds instead of a full-suite cold start. This is the order-of-magnitude wall-time win the user asked for.
  Done when: a green land's gate-to-merge time drops to the incremental-build delta, measured per land on the Board.

- **wild — Self-attack cost regression test** — PERFORMANCE — 4 — M — med — perf
  Why: pack's "chaos-on-idle" idea. A nightly local-model pass replays yesterday's tasks and measures the cost each would have taken today with the current (improved) cost model, filing a regression task if any class regressed. The improvement loop is now measured in cost, matching the user's "measured on real tasks" hard limit.
  Done when: a nightly report shows per-class cost delta and files a task when a class regresses >10%.

- **wild — Cost-aware scheduler ranks the queue** — PERFORMANCE — 4 — M — low — perf
  Why: the queue has S/M/L tasks of very different frontier cost. A local model scores each open task's expected cost-to-value ratio; the scheduler runs high-ratio (cheap win) tasks first, so the same idle capacity finishes more tasks per hour. Directly cuts cost per finished task.
  Done when: the queue is visibly re-ordered by cost-to-value and the tasks-per-hour rate rises on the Board.

Next question: What is the actual measured frontier-token cost of one lane's cold context injection, so we can size the warm-context win before building it?
Next question: Which verification gates are truly independent (safe to fan-out in parallel) versus order-dependent, so speculative fan-out doesn't race?
