# Brainstorm — lens: reliability

- **Detach builders from the runner so a runner exit can't kill them** — FIX — value 5 — effort M — risk med — category: process supervision
  Why: T-7195: a land held the project lock past 5 s, and the runner's exit killed every live builder.
  Done when: SIGKILL on the runner during a build leaves every builder process alive, and the next runner pass adopts them without relaunching.

- **Stamp project locks with a holder record and a heartbeat** — FIX — value 4 — effort S — risk low — category: locking
  Why: T-7195 shows the daemon waited on a lock with no liveness check, so a dead holder and a slow one looked the same. Assumption: the holder's PID and last heartbeat are not recorded.
  Done when: a lock whose holder PID is dead is reclaimed within one heartbeat interval, and a live but slow holder is never reclaimed.

- **Give each pool pass its own typed result record** — FIX — value 4 — effort S — risk low — category: runner state
  Why: T-7284: T-7259's gapped bool overwrote T-7148's gapped dict in `_run_pool` and crashed the next pass.
  Done when: a test that writes a bool and a dict under the same key fails at the write with a type error, not at the next pass.

- **Reset the recovery budget when a lane's tip moves** — FIX — value 4 — effort S — risk low — category: take-back
  Why: `RECOVERIES_MAX = 2` counts attempts, so 5 lanes at the cap stay parked even where new commits have landed since.
  Done when: a lane at the cap whose tip changed is resumed on the next pass, and one whose tip did not change stays parked.

- **Escalate a repeated identical refusal to a different action** — FEATURE — value 4 — effort M — risk low — category: retry policy
  Why: 26 refused closes were retried with identical inputs after their cause went away, and 12 blocked lanes had no action.
  Done when: the same refusal text twice in a row files one task with a changed step, and the next retry uses different inputs.

- **Preflight reviewer file access before spending a review** — FIX — value 5 — effort S — risk low — category: pilot reviews
  Why: E: lens reviewers were silently denied Read and Grep outside their allowed dirs, and the cheap lens answered "changes needed" (fail-closed).
  Done when: a probe that reads one file in the lane runs before the review; if it is denied, the lane blocks with "reviewer cannot read", not a change request.

- **Make task finish reversible until the land confirms** — FEATURE — value 4 — effort M — risk med — category: lane close
  Why: A: builders run `sampo task finish` inside their lane, so the task reads done before the merge, and the pilot refused it.
  Done when: a finished task whose lane has not reached trunk shows as "landing", and returns to open if the land fails.

- **Write a restart receipt on every runner start** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the lead found causes A–F by reading logs hours or days later. Assumption: the runner keeps no summary of what the previous pass did.
  Done when: each restart writes one file listing the last pass's outcome, adopted builders, and each parked lane with its reason.

- **Pause the runner before the weekly limit and resume with state intact** — FEATURE — value 4 — effort M — risk med — category: usage limits
  Why: weekly usage is on pace to run out about 28 h early. Only weekly, token and USD limits apply here (the 5-hour window is excluded by the standing rule).
  Done when: when the forecast says the limit will be hit, the runner launches no new lanes, holds running ones, and after the reset continues from the same lane states.

- **File unclassifiable lanes to a dead-letter list** — FEATURE — value 3 — effort S — risk low — category: triage
  Why: 100 items waited at the pilot stage, and 12 blocked lanes had no owner, so no rule acted on them. Assumption: those are the ones no resume or refusal rule matches.
  Done when: an item that matches no rule appears in one dead-letter list with its raw reason, and the count shows on the board.

- **Wild: Make a stuck land a lane with its own timeout** — FEATURE — value 4 — effort M — risk med — category: lock scheduling
  Why: wild: T-7195 shows a land that holds the lock blocks the whole runner. Re-queuing the land as a lane with its own deadline would let the runner keep moving.
  Done when: a land that runs past 5 s is re-queued with a deadline, and other lanes keep launching in the meantime.

- **Wild: Run each runner pass in a forked child that reports back** — FEATURE — value 4 — effort M — risk med — category: fault isolation
  Why: wild: T-7284 let one pass's bad state crash the whole pool. A child per pass confines the failure to that pass.
  Done when: an injected exception in one pass leaves the other passes and their builders running, and the parent logs the child's traceback.

- **Wild: Recover a lane's state from git when its state file is lost** — FEATURE — value 4 — effort M — risk low — category: state recovery
  Why: wild: 18 orphaned lanes sat in "building" for 5 to 475 h. Branch, tip and worktree already hold the truth, so the state file is a cache.
  Done when: deleting a lane's state file and running reconcile restores its status from branch, tip and worktree with no manual step.

Next question: Which runner exits happened in the last month, and what signal (exit code, lock wait, OOM kill) came right before each one?
Next question: Which files does the runner rewrite while a lane is running, and what does a reader see if the runner crashes mid-write?
