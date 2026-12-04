# Brainstorm — lens: deepen: reliability

- **Build a failure-forecast ledger that every gate, lane and ship step writes to** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: Merges the "record every gate refusal", "co-failure graph" and "circuit breaker" ideas into one store. Evidence: 22 "unmerged" lanes (most already merged) refused every builder on 2026-11-07, and GitHub got no code for ~10 hours because priority trains never shipped. Each was found by hand, after the fact.
  Done when: `sampo forecast` lists, for the last 7 days, each refusal/stall with its cause class, and a replay of 2026-11-07's lane log raises an alarm before the 22nd stale lane.

- **Model-check admission, cap and ship as one state machine** — FEATURE — value 5 — effort M — risk med — category: reliability
  Why: Combines the lane-cap, admission and 2× load ideas. The 2026-11-07 failure was a counting bug: merged-but-open lanes counted against both the builder cap and UNMERGED_MAX. Liveness ("idle capacity plus queued work never means zero progress") is checkable by exhaustive search over a small model.
  Done when: a checker explores the cap, UNMERGED_MAX, merged-awaiting-close and ship states, finds the old 2026-11-07 deadlock when the fix is reverted, and passes on current code.

- **Replay the last week of lane traffic at 2× against a scratch repo each night** — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: Merges the train rehearsal with the dry-run of tomorrow's queue. Idle hardware exists, and the failure classes (priority trains never shipping) only appear under real ordering.
  Done when: a nightly job replays recorded lane events at 2× and reports throughput, refusals and "work merged but not shipped" against a threshold, and the report is filed as a task when it goes red.

- **Add a "merged but not shipped" invariant checked after every train** — FIX — value 5 — effort S — risk low — category: reliability
  Why: The 13:16 to 23:5x gap went unnoticed for 10 hours. A one-line invariant (origin/main is not behind the local merge head for more than N minutes with no train running) closes the whole class.
  Done when: with a merged commit left unpushed in a test repo, `sampo doctor` and the hourly tick both name it within one tick, and shipping clears it.

- **Give every long-lived process a code-hash heartbeat that triggers a safe re-exec** — FIX — value 4 — effort M — risk med — category: reliability
  Why: Extends the live-page fix (sampo-live served stale code for hours) to every service, the drive and Kalevala, and to sessions that never learned renamed skills (parlor still on plugin "foreman"). Re-exec only between jobs, never mid-train.
  Done when: editing a source file makes each registered process restart itself within a minute at an idle point, and `sampo doctor` lists any process whose hash differs from disk.

- **Make auto-update a transaction with a drain, a canary and a rollback** — FEATURE — value 5 — effort M — risk high — category: reliability
  Why: T-3874 adds a daily automatic update that runs migrations. Updating while a train, land or open session holds the old layout is the next outage. Migrations already have backup, manifest and undo (the rename), so reuse them.
  Done when: an update waits for no running train or land, runs `sampo doctor` and a smoke test on the new version, and on failure restores the previous version and the migration undo, leaving one line saying why.

- **Run the installer through a kill-at-every-step matrix** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: T-3883 restructures install.sh into one function per step. A harness that kills after each step and reruns should show it converges, and that a second run changes nothing.
  Done when: for each step N, kill-then-rerun leaves an identical tree to a clean run, and the matrix runs in CI.

- **Wild: Stage every past correction as a recurrence drill** — FEATURE — value 4 — effort L — risk med — category: reliability — wild
  Why: The steers list is a catalogue of failures the user already paid for (stale page server, unshipped merges, unlearned skills). Each steer becomes a scripted fault injection in a scratch environment, and the standing-rule check asserts Sampo now survives it.
  Done when: `sampo drill` re-creates at least five past incidents in a sandbox and each fails when its fix is reverted.

- **Wild: Let Kalevala run a fire drill against itself weekly** — FEATURE — value 4 — effort L — risk high — category: reliability — wild
  Why: Kalevala drives towers unattended, with holds after two failures. Injecting a killed session, a forced compaction, a usage-limit pause and a misleading test (the planted faults the long-horizon tier already names) into a scratch tower tells you whether holds and timeouts recover, before a real night run.
  Done when: a weekly drill kills a headless step mid-run and the tower resumes with no duplicate filing and no stuck hold.

- **Wild: Publish a "stale-copy census" that lists every cached copy and its refresh trigger** — FEATURE — value 3 — effort M — risk low — category: reliability — wild
  Why: Skills in running sessions, the page server's code, the profile digest, plugin ids, the rename's old names and the README screenshots are all copies that went stale. A registry makes the next one a doctor line instead of a surprise.
  Done when: each copy-holder registers an owner, source and refresh trigger, and `sampo doctor` flags any whose source changed with no refresh.

- **Add an expiry horizon to every time-bound grant, hold and pause** — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: Publish grants are spent on use, tower holds persist after two failures, and the cap bounds spend between share checks. Anything that can outlive its reason should surface on a date.
  Done when: `sampo doctor` lists each grant, hold and pause with its age and reason, and one older than its horizon becomes a task.

- **Score the stop and depth rules against reopen cost** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: Answers the open question about wrong stops. Today only the exam scores them. Joining reopened tasks, reviewer catches and later FIX tasks to the original close gives the real cost.
  Done when: `sampo scorecard` shows reopen rate per tier and model for the last 30 days, and the hourly tick files a task when one exceeds its bar for two ticks.

- **Make a fix claim carry a recurrence forecast** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: Several FIXes this week were a symptom of a class (lane count, ship, stale code). A close that names the class, plus a probe that would catch it, lets the next brainstorm and the doctor check it.
  Done when: closing a FIX without a class and probe is refused, and the probe runs in the nightly doctor.

Next question: Which of the user's reliability losses on 2026-11-07 and 2026-11-08 were caught by a Sampo check, and which only by the user, and what would have caught the second group?
Next question: What stops the reliability checks themselves (the ledger, the drills, the heartbeat) from silently failing, and who watches the watcher?
