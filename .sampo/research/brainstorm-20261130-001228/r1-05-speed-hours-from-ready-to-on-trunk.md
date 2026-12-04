# Brainstorm — lens: speed: hours from ready to on trunk

- **Hold each lane's land wait to a measured p90 and page the runner when it breaks** — ALARM — 5 — S — risk low — category: speed
  Why: builder done to on-trunk median 42.6 h, p90 179 h; 20 tasks parked past 2 h; "ready" is 36.8% of task hours with median 19.8 h before a lane exists, and nothing alarms on it today (the "Alarm when a lane outlives its stage's measured p90" idea is listed but not scoped to the land wait specifically).
  Done when: a fixture where a lane sits in the land queue past the stage p90 emits exactly one page with the lane id, the stage, and the waited hours.

- **Land a finished lane in one transaction, skipping the close-refusal round trip** — FEATURE — 5 — M — risk med — category: landing
  Why: "audits predate the lane tip" costs 896 h over 876 refusals and "no audit recorded" 1,519 h over 586; the audit is voided by a no-op commit even when the tree is identical (assumption: freshness keyed on tree hash would remove most of these).
  Done when: a no-op amend on a lane with a passing audit lands without a second audit run, and the test asserts the audit was reused by tree hash.

- **Key audit freshness by tree hash, not commit time** — FIX — 5 — S — risk low — category: close audit
  Why: freshness is the tip's commit time, so a no-op commit voids a valid audit of the same tree (876 refusals, 896 h in the ledger).
  Done when: re-committing an identical tree keeps the prior audit valid, and a changed file invalidates it, both covered by a test.

- **Run the trunk-red path check against the diff's import closure, not the path list** — FIX — 4 — S — risk low — category: close gate
  Why: the trunk-red check refuses closes whose diff touches none of the red paths (791 h), which means it asks the wrong question for indirect breakage; the affected-test set from the import graph (T-8455) is already filed, so this is the same data reused at close time.
  Done when: a lane that edits a module imported by a red test is not refused, and a lane touching only unrelated files still is.

- **Land express when a lane's tree has already passed its gates on an identical base** — PERFORMANCE — 4 — M — risk med — category: land train
  Why: train 1 carried 1 lane because only one was ready; 290 trains total, and the cut is already express-first, so the win is in not re-verifying a tree that the pilot already proved on the same parent.
  Done when: a second land of an identical tree on an unchanged trunk skips the test run and records a "proved-by" receipt pointing to the first run.

- **Replace the hand list of whole-tree scanners with one generated set** — CLEAN — 4 — M — risk med — category: post-merge red
  Why: 95 lane_train_red and 100 postmerge_inherited escapes come from whole-tree classes running after merge because REPO_SHAPE and LIVE_SCANS miss 73 scanners; the lists drift from the scanners they mirror.
  Done when: adding a new whole-tree scanner file without registering it fails the gate before the lane is built.

- **Pre-warm the lane start so the ready wait falls to a single load check** — PERFORMANCE — 4 — S — risk low — category: lane start
  Why: median 19.8 h wait before a lane exists while 4+ tasks executing in 213 of 226 long waits; the deferrals are unlogged, so the limit that binds is unknown (T-8639 files the logging; this idea acts on the result, not the log).
  Done when: with the logged deferral reason in place, a run where the binding limit is the load gate starts the lane within one pass after load drops below the threshold.

- **Land trivial green changes without a model turn** — PERFORMANCE — 5 — M — risk med — category: cost-speed crossover
  Why: close refusals and pilot round-trips cost hours; a lane whose diff is docs-only or a single-file green change with a recorded verify does not need a reviewer turn to reach trunk. Already in the pack as an idea, but the speed angle is the wait it removes.
  Done when: a docs-only lane with a green verify lands with zero model calls logged between ready and on-trunk.

- **Give each held lane a deadline and a one-line next action on the Board** — UI — 3 — S — risk low — category: visibility
  Why: 102 blocked intervals (2,435 h) have no recorded reason and nothing re-triages stale blocks; idle holds are invisible in speed terms.
  Done when: every held lane on the Board shows a reason, a next action, and a time-to-next-check, and a blocked interval with no reason fails doctor.

- **Stop the lane-close paperwork from running after the refusal** — PERFORMANCE — 4 — M — risk low — category: close fields
  Why: close-field gates (why_not_caught, red_green, lesson, docs) cost 409 h because drafting runs only after the refusal; a single pre-flight draft produced with the diff would remove the round trip.
  Done when: a lane's close form is drafted and checked in one pass before submit, and the close-field refusal count for a replayed lane is zero.

- **Wild: Land a lane speculatively on a shadow trunk and promote it when the real trunk agrees** — FEATURE — 4 — L — risk high — category: optimistic landing — wild
  Why: assumption: most lanes don't conflict with trunk; the merge-train waits are serialized behind one land lock. A shadow merge on a scratch ref lets verify run in parallel with the train and promote only if the shadow matches.
  Done when: two non-overlapping lanes land in a single train with both verifies overlapping in time, and a forced conflict reverts the shadow without touching trunk.

- **Wild: A stuck land becomes its own short-lived lane with a timeout and a rollback** — FIX — 3 — M — risk med — category: land recovery — wild
  Why: 20 builders parked past 2 h; stuck lands currently hold the train. Treating the stuck land as a lane gives it its own clock.
  Done when: a land that exceeds its timeout is rolled back to its pre-land tip and re-queued, with one receipt, and the train continues.

- **Wild: Play the land queue as a live tide the user can read at a glance** — UI — 2 — S — risk low — category: visibility — wild
  Why: the user asked for speed and the ledger shows hours; a tide line on the Board turns queue depth into something felt rather than inspected.
  Done when: the Board shows queue depth and the oldest waiting lane as a single animated line, and it stops moving when the queue is empty.

- **Wild: Race two land strategies per train and keep the one that reaches trunk first** — PERFORMANCE — 3 — L — risk high — category: land strategy — wild
  Why: assumption: rebase-land and merge-land have different wall-clock profiles on the same tree; the faster one is unknown per repo.
  Done when: a train run under both strategies records which landed first, and the next train of the same shape picks the faster one.

Next question: Of the 102 blocked intervals with no reason, how many were waiting on a lock, a load gate, or a human, and does the close-refusal wait overlap the land-train wait in the same task's timeline?
