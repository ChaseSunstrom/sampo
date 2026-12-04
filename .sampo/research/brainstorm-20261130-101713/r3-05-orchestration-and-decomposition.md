# Brainstorm — lens: orchestration and decomposition

- **Turn the lead into a state machine and call the model only on exceptions** — CLEAN — value 5 — effort M — risk med — category: orchestration, simplicity
  Why: 19,273 lead turns began from tool results, and "finish before start" (T-8883) and dormant re-review (T-8882) are fixed rules the lead currently re-reasons each turn. Plugs into the drive and `fm next`. Moves cost per landed task and lead latency. Assumption: most lead transitions (review→fix, accept→train, red→rebase) are already deterministic.
  Done when: a replay of 7 days of ledger events through the state machine reproduces at least 90% of the lead's actual transitions with zero model calls.

- **Check that a split covers its parent before any leaf starts** — FEATURE — value 4 — effort S — risk low — category: decomposition
  Why: changes rounds have a p90 of 9. A missed criterion only shows up at review. A deterministic check, with Haiku as fallback, maps every parent done-when to at least one leaf done-when. Plugs in at plan, costing one cheap call per task.
  Done when: `sampo plan` refuses a DAG that leaves a parent criterion unmapped, and the ledger shows fewer "missing criterion" findings over 2 weeks.

- **Partition leaves by write set and refuse overlapping splits** — FEATURE — value 4 — effort M — risk low — category: decomposition
  Why: there were 95 `lane_train_red` events, and parallel siblings that edit the same files cause rebase churn. Each leaf gets a file lease from the precomputed localisation. Overlaps either merge into one leaf or serialise. Costs nothing at run time.
  Done when: train reds between sibling lanes of the same parent drop to near zero on a 2-week ledger window.

- **Bisect train reds by leaf, not by commit** — FIX — value 4 — effort M — risk low — category: reliability, land
  Why: this answers an earlier open question. Of the 95 train reds, the ones that are not fixed by a rebase alone need a culprit. The train drops one leaf at a time, using only the tests that leaf touches (the per-file test-impact map). It never runs the full suite.
  Done when: a red train names its culprit leaf, and the other leaves land within one train cycle.

- **Peel the failing item out of a batch and land the rest** — FIX — value 4 — effort S — risk low — category: orchestration
  Why: T-8860 was dropped and then recreated with `--redo` because one item's verify commands named test_lanes, and the whole batch went down with it. This applies at review and land.
  Done when: a batch with one red criterion lands N−1 items and files the failing one as its own task with the finding attached.

- **Route leaves by verifiability: the 27B gets only leaves with a hard oracle** — FEATURE — value 4 — effort S — risk low — category: routing
  Why: the 27B passes 4 of 88 scenarios free-form. Leaves backed by a failing test, a typecheck or a lint rule give it an execution signal to iterate against. Leaves without one go to Haiku. This plugs into the stage routing table and keeps local calls off the critical path by running in shadow first.
  Done when: the shadow-lane pass rate of the 27B on oracle-backed leaves is reported separately and beats its overall rate by at least 3×.

- **Size leaves to the ledger's first-pass sweet spot** — FEATURE — value 4 — effort S — risk low — category: decomposition
  Why: the first pass is where most quality is lost. Fitting first-time-accept rate against diff size and file count gives a threshold. The planner splits until each leaf falls under it. This is cheaper than predicting fix rounds per task.
  Done when: the fitted curve is published, and leaves planned under it show a higher first-time accept rate than older leaves.

- **Deduplicate leaves shared across queued tasks** — PERFORMANCE — value 3 — effort M — risk med — category: orchestration
  Why: the open queue holds overlapping deferred items (T-0788 to T-0793, each a cluster of 7 to 24 ideas). When two tasks' plans contain the same leaf (same shape hash and same files), it is built once and both tasks depend on it.
  Done when: `sampo plan` reports shared leaves, and each one is built in a single lane.

- **Give each leaf a least-privilege tool set and path allowlist** — SECURITY — value 4 — effort M — risk low — category: security, sandbox
  Why: the thin categories include security, and "flag diffs that weaken their own oracle" is on the list. A test-writing leaf can't touch src, and an implementation leaf can't edit its acceptance tests. This prevents test-gaming by construction and limits injection blast radius. It is enforced in the harness, so it works for any agent CLI.
  Done when: a leaf that tries an out-of-scope write is refused, and the refusal is logged with the leaf ID.

- **Detect lane death with a per-lane heartbeat, not the lead** — FIX — value 4 — effort S — risk low — category: reliability
  Why: this answers an earlier open question, since 381 reports never returned and lead discovery lag is unmeasured. A tiny deterministic watcher checks process liveness, last commit and last tool timestamp. It files the exit cause (T-8695) and triggers salvage, so no lead turns are spent.
  Done when: the ledger records a death-to-notice time under 2 minutes and zero lead turns before salvage starts.

- **Render the task DAG live in the web UI** — FEATURE — value 3 — effort M — risk low — category: UI, developer experience
  Why: the web UI is the only surface. Users can't see why a task is slow (review wait is p90 65 h). The view shows each leaf node with model, state, cost, fix round and an animated transition on land or red. It also needs empty, loading and error states.
  Done when: every open task opens a DAG view whose per-leaf costs sum to the ledger's task cost.

- **Document the orchestration contract in one page** — CLEAN — value 3 — effort S — risk low — category: docs
  Why: docs is a thin category, and MASTER.md:669 already drifted (it names `sampo run --service`, which is not on trunk). The page covers the states, transitions, who may call a model and the escalation rules. It is generated from the state machine so it can't drift.
  Done when: `fm doctor` fails if the doc and the state table differ.

- **Simulate the queue before choosing concurrency (wild)** — FEATURE — value 4 — effort M — risk low — category: scheduling
  Why: wild. A discrete-event simulator fed by ledger phase timings tests reviewer concurrency, lane-start limits and finish-first ordering offline. It answers whether the 42.6 h median before review is set by reviewers, the lead or the slots, with zero model cost.
  Done when: the simulator reproduces last week's median builder-done-to-trunk time within 20%, and its recommended setting cuts the next week's time.

- **Run a shadow lead on the 27B and hand it the classes it agrees on (wild)** — FEATURE — value 4 — effort M — risk med — category: routing
  Why: wild. Instead of sampling Haiku agreement once, the 27B runs as a read-only lead on the live queue off the critical path. Any decision class where it matches the real lead at least 95% over a temporal holdout moves to the local model, and moves back on a drop.
  Done when: a scorecard lists per-class agreement, and at least one class is handed over with no rise in fix rounds.

- **Let a leaf that won't converge recurse into its own sub-run (wild)** — FEATURE — value 3 — effort L — risk high — category: decomposition
  Why: wild. After 2 fix rounds, a leaf becomes a fractal `sampo run` in its own worktree with its own plan, train and budget slice, capped at depth 2. This is an alternative to the T-8884 escalate-and-block path, using the same discipline at every scale.
  Done when: tasks that hit the fix-round cap land through a sub-run at a lower cost than escalation, on the same held-out scenarios.

Next question: For past multi-leaf tasks, how often did a sibling's change break another sibling's tests, and are leaf boundaries recorded so leaf-level outcomes can be measured at all?
Next question: Which lead decisions are already pure functions of ledger state, and how much of the lead's cost do they account for?
