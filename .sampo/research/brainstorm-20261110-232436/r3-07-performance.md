# Brainstorm — lens: performance

- **Speculative gate fan-out on the merge train** — PERFORMANCE — value 5 — effort M — risk med — category: throughput
  Why: The merge train runs gates sequentially per lane; a green gate for task A doesn't block task B's independent gate. Evidence: T-4116 shows gates as a critical path, and "speed" is the user's explicit ask. Speculative execution lets independent gates run in parallel when file diffs don't overlap.
  Done when: p95 wall-time for a 4-lane merge batch drops ≥30% vs sequential, measured on the snap-5 fixture.

- **Incremental test selection from diff, not full suite** — PERFORMANCE — value 5 — effort M — risk med — category: cost
  Why: `bench_hooks.py` and the e2e roundtrip run the full suite every merge. The user wants "an order of magnitude" cost cut, not a few percent. A diff→test-module map (already hinted by the `tests→src` line in the map) lets the train run only touched modules.
  Done when: a 3-file diff triggers <20% of the test modules that a full run would, with zero missed regressions over 50 merged tasks.

- **Warm-context lane startup: cache repo state per commit** — PERFORMANCE — value 4 — effort M — risk low — category: startup
  Why: Each new lane re-reads the repo from scratch. The map shows 9306 files; re-parsing and re-indexing per lane is pure waste. Caching parsed tree-sitter ASTs, LSP indexes, and file contents per commit hash (invalidated on diff) cuts lane cold-start from seconds to milliseconds.
  Done when: lane startup latency drops ≥70% when the commit is cached vs cold.

- **Adaptive wave size from live machine pressure** — PERFORMANCE — value 4 — effort S — risk low — category: throughput
  Why: T-4116 and the user's "machine-wide load acts" steer show that fixed wave sizes thrash under variable load. Reading `/proc/loadavg` and the session's cgroup CPU before launching the next wave lets Sampo pack more lanes when idle and back off under load, without a fixed cap.
  Done when: the average number of concurrently running lanes tracks the machine's free capacity within ±1 lane over a 2-hour session, with no OOM or thrash events.

- **Blast-radius test selection on the merge train** — PERFORMANCE — value 4 — effort M — risk med — category: cost
  Why: T-0788 (LSP for blast radius) is deferred but the concept is right: if a change touches only `plugin/bin/sampo`, there's no need to run `plugin/tests/e2e/roundtrip.py` unless the roundtrip exercises that path. A reverse-dependency map from the LSP (or tree-sitter fallback) lets the train run the minimal test set.
  Done when: a change to a single CLI verb triggers <10% of the tests a full run would, with the e2e roundtrip still passing.

- **Predict-and-preempt cost before spend** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: The user wants "efficiency, cost" as first-class goals. A local model (or a simple heuristic) estimates token count, wall-time, and test-run cost for a task *before* the lane starts, and routes to the cheapest model that will pass. This is the "one self-question, never a frontier turn" principle applied to scheduling.
  Done when: the predicted cost is within ±30% of actual for 80% of S/M tasks over a week, and frontier-model tokens per finished task drop ≥40%.

- **Context compaction on session length** — PERFORMANCE — value 4 — effort M — risk med — category: cost
  Why: The user's diagnosis names "session length" as a degradation factor. A 573-message session carries a growing context window. Compacting older turns into a summary (via a local model) while preserving the "Next:" promises and active decisions keeps the frontier model's context under a token budget without losing state.
  Done when: a 500-message session has a frontier-model context ≤50% of the uncompacted size, with no dropped promises (verified by the promise ledger).

- **Cache repo state per commit, invalidate on diff** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: Already implied by the map's "tests→src" line and the 9306-file count. A per-commit cache of parsed file contents, ASTs, and LSP indices means re-running a gate on the same commit is free. This is the foundation for speculative gates and incremental tests.
  Done when: re-running a gate on an unchanged commit takes <100ms (cache hit) vs seconds (cold).

- **Idle-time cost burn-down** — PERFORMANCE — value 3 — effort S — risk low — category: throughput
  Why: When no user work is queued, the machine is paying for idle. Sampo should use idle capacity to pre-warm caches, run the local-model improvement loop, or replay yesterday's session for steers-prevented counts. The user's "idle capacity starts work" steer is the demand signal.
  Done when: ≥80% of idle CPU cycles in a 24-hour period are spent on pre-warming, local-model runs, or self-attack, measured by a per-cycle tag.

- **Speculative parallel gate fan-out** — PERFORMANCE — value 4 — effort L — risk high — category: throughput
  Why: The merge train is the critical path. Speculatively running all gates for a lane in parallel (not sequentially) and rolling back on the first failure saves wall-time when gates are independent. The risk is that a failed gate wastes compute; mitigate by ordering gates by historical failure rate (most-failed first).
  Done when: p95 merge-train wall-time drops ≥40% vs sequential gates, with no more than 2× wasted compute on failure.

- **Live cost-per-reply meter with self-throttle** — PERFORMANCE — value 4 — effort S — risk low — category: cost
  Why: The user wants "cost" visible and actionable. A live counter at the top of every reply shows tokens spent this session, cost per finished task, and a self-throttle that refuses to start a new frontier turn if the session's cost-per-task is trending up. This is the "cost is a visible, live promise" idea made concrete.
  Done when: the user sees a live cost number on every reply, and the self-throttle triggers ≥1× per session when cost-per-task exceeds 2× the 7-day average.

- **Cost-aware scheduler ranks the queue** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: The queue is currently FIFO or priority-based. A cost-aware scheduler ranks tasks by (estimated cost × urgency), so cheap, high-urgency tasks run first and expensive, low-urgency tasks wait for idle capacity. This directly cuts "time and cost per finished task."
  Done when: the average cost per finished task drops ≥25% vs FIFO, with no increase in p95 wall-time for urgent tasks.

- **wild — Sampo self-attacks its own cost profile** — PERFORMANCE — value 5 — effort L — risk med — category: cost
  Why: The user wants "groundbreaking" improvements, not tweaks. Sampo runs a nightly self-attack: it profiles its own last 24 hours of sessions, finds the top 5 cost sinks (token waste, redundant test runs, cold starts), and files a task to fix each. The "chaos-on-idle" idea applied to cost.
  Done when: the top 3 cost sinks from last week are reduced ≥30% by the tasks filed, measured on the following week's cost-per-task.

- **wild — Speculative user-ghost pre-computation** — PERFORMANCE — value 5 — effort L — risk high — category: cost
  Why: If Sampo can predict the user's next message (via the steer-forecast oracle), it can pre-compute the response (or the expensive part of it) before the user types. When the user's actual message matches the prediction, the reply is instant. When it doesn't, the pre-computed work is discarded. The cost is the pre-computation; the payoff is latency.
  Done when: ≥20% of user messages match the prediction, and matched messages have p50 reply latency <500ms vs 5s+ for unmatched.

- **wild — Merge-train as a continuous integration pipeline** — PERFORMANCE — value 5 — effort L — risk med — category: throughput
  Why: The merge train is currently a batch process: lanes finish, then the train runs gates sequentially. Reframing it as a CI pipeline (gates run as files change, not as lanes complete) means the train is always running, and a lane's gate is already green by the time the lane finishes. This eliminates the "wait for gates" phase entirely.
  Done when: the time from lane completion to merge is <10s (gates already ran) vs the current minutes-long gate phase.

Next question: What is the current p95 wall-time for a 4-lane merge batch, and which gate is the critical path?
Next question: What fraction of the test suite is actually touched by a typical 3-file diff, and is there a diff→test-module map already in the repo?
