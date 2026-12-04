# Brainstorm — lens: speed: hours from ready to on trunk

- **Scope audit freshness to the lane's import closure** — PERFORMANCE — value 5 — effort M — risk med — category: close audits
  Why: 876 "audits predate the lane tip" refusals cost 896 h, because freshness counts any tip move, so trunk commits outside a lane's closure void valid audits. assumption: the import graph T-8455 builds is available at close.
  Done when: replaying the 876 refusals against the recorded trunk moves accepts every refusal whose moved paths miss the lane's closure, and cites the audit by tree hash.

- **Audit each builder commit as it lands** — PERFORMANCE — value 4 — effort S — risk low — category: close audits
  Why: "no audit recorded" refusals cost 1,519 h, because the audit starts only after the builder reports, so the lane waits on work that could have run during execution.
  Done when: in a replay of a lane whose final commit already has a passing audit, close records zero "no audit recorded" refusals.

- **Cache gate verdicts by input hash so a rebase re-runs only what changed** — PERFORMANCE — value 4 — effort M — risk low — category: gate cache
  Why: every trunk move re-runs the full gate set after a refusal, though the real inputs (closure files, config, toolchain fingerprint) are knowable.
  Done when: a rebase that changes no closure file and no toolchain fingerprint re-runs zero gates, and each verdict cites its cached key.

- **Fast slice before land, canary after** — FIX — value 5 — effort M — risk med — category: whole-tree gates
  Why: 95 lane_train_red and 100 postmerge_inherited failures come from whole-tree classes that run after merge, because SHAPE_WALL_S=900 defers them and the hand lists miss 73 scanners.
  Done when: a planted whole-tree break is caught by the post-land canary in one cycle and reverted automatically, and the pre-land gate finishes under 5 minutes on the recorded trunk.

- **Stream verify per commit so verifying overlaps executing** — PERFORMANCE — value 4 — effort M — risk med — category: verify
  Why: verifying is 18.0% of task hours and starts only after the builder stops, though earlier commits already name what to test. assumption: per-commit runs on the affected-test set are cheap.
  Done when: on a three-commit lane, the time from the final commit to a verdict is no longer than verifying the final commit alone.

- **Land disjoint lanes beside the train, not behind it** — PERFORMANCE — value 4 — effort M — risk med — category: land train
  Why: trains carry lanes one express at a time in the observed case, so lanes whose closures don't intersect still wait their turn.
  Done when: two lanes with disjoint closures both reach trunk in one train interval, and the resulting tree equals the serial result.

- **Show the close as a single pass that reports every failure at once** — CLEAN — value 3 — effort S — risk low — category: close gates
  Why: close refusals arrive one per round trip (audit, then fields, then trunk-red, then speed), and each costs a lead turn to read.
  Done when: a lane failing three close gates gets one refusal listing all three, and the replay shows one round trip instead of three.

- **Fold the done step into land's transaction** — FIX — value 4 — effort S — risk low — category: task state
  Why: 174 tasks spent over 1 h between landing and done (5,243 h), and the cause is unestablished. assumption: the done write is a separate later step.
  Done when: no task in a replayed set spends more than 5 minutes between its trunk commit and done, and any task over that names the step it waited on.

- **Rank the ready queue by how much waiting work each lane unblocks** — PERFORMANCE — value 3 — effort M — risk low — category: scheduling
  Why: ready-wait is 36.8% of task hours (median 19.8 h), and queue order is FIFO, so lanes that unblock sweeps wait behind unrelated work.
  Done when: on a replayed backlog, total wait of tasks that depend on a ready lane drops against FIFO.

- **Wake held spawns on the event that clears them** — PERFORMANCE — value 3 — effort S — risk low — category: scheduling
  Why: postmerge_spawn_held counts 969 rows, and held work waits for the next pass, so a pass acts as a poll.
  Done when: a spawn held on a lock starts within 1 s of the release in a test with a 10-minute pass interval.

- **Wild: Pipeline each builder across its review** — PERFORMANCE — value 3 — effort L — risk high — category: builder throughput
  Why: assumption: a builder idles while its lane waits for review, and that time could start a second lane from the same base, rebased later.
  Done when: builder idle time during a review is spent on a second lane, and that lane's rebase after the first lands needs no conflict resolution in replay.

- **Wild: Start a lane on its predicted ready time, cancelled on mismatch** — PERFORMANCE — value 3 — effort M — risk med — category: ready wait
  Why: the dependency graph predicts when tasks become ready, and ready-wait is 36.8% of hours. assumption: predictions match often enough to pay.
  Done when: a matched prediction saves the measured ready wait, and a mismatch is cancelled with no trunk or task change.

- **Wild: Tide windows for trunk writes** — PERFORMANCE — value 2 — effort L — risk high — category: land train
  Why: assumption: a short fixed window that batches landings in predicted order removes lock contention, at a cost in latency for the first lane.
  Done when: with 20 concurrent ready lanes, the p90 land wait stays under one tide window plus gate time.

Next question: Which of the 36.8% ready-wait hours fall in windows where the load gate was closed, and does the logged limit (T-8639) match what the replay shows?
Next question: For the 1,623 pilot reviews ending in an exception, how many were lanes that were already audited on their final tree, so a faster audit path would have closed them?
