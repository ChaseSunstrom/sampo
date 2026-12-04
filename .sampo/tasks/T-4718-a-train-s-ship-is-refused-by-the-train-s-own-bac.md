---
id: T-4718
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T14:25:54Z
updated: 2026-11-16T08:37:55Z
builder_model: haiku
base: efe3bb20014b66be59187c612b4e8593d28095bc
base_tree: f92c82f9a3b46cc2254a47df4f20a7bfa3184e87
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T14:33:27Z
plan0_scope: []
builder_returned: 2026-11-15T17:36:41Z
lane_stop: merged 2026-11-15T18:08:30Z
lane_verified: ca20b5546a0dca5b50d71465f2286d6cfcaf06ee
verified: strong
unproven: [docs]
---
# A train's ship is refused by the train's own background verify: train 1115d (2026-11-15)…
## Raw request
> A train's ship is refused by the train's own background verify: train 1115d (2026-11-15) landed 5 lanes, started the full-suite 'sampo lane verify' in the background and in the same minute started 'sampo ship', whose affected run (413 files, -j 6) then waited for test slots the verify held (the gate before it waited 98% of its wall for a slot; an earlier ship 90%), hit its 898 s limit with 20 classes 'not run' and refused: nothing pushed, 6 commits waiting, a manual re-ship needed. The tree the ship tested is the tree the train's gate had just passed plus close commits. Wanted: (a) the ship after a train reuses the train's gate pass when the snapshot differs only by files outside the tests' inputs (the same cover a hand close now gets, T-4705), or (b) the background verify starts after the ship ends or yields its slots to it; and a ship cut by its time limit with only 'not run' classes says 'ran out of time waiting for slots' rather than 'the affected tests failed', and retries once when the slots are free. Measure: a train's ship pushes in the same run at load over 100.
## Interpretation
2026-11-15, train 1115d: five lanes landed, the train started the detached full-suite verify (lanes.py near line 3066, 'Detached fm lane verify') and in the same minute its ship (train.py near line 1754, 'def ship(final)'). The ship's affected run then waited for test slots the verify held, was cut by its time limit at 898 s with 20 classes 'not run' and no failing assertion, and refused with 'the affected tests failed in the scratch tree': nothing was pushed and the session re-shipped by hand after waiting for the verify to end. The tree the ship tested was the tree the train's gate had just passed plus close commits (task records and CHANGELOG.md). Wanted, all three: the ship that follows a train gets the slots before the background verify does; a ship cut only by its time limit says so and is not reported as failed tests; and it is retried once when that happens. Reading two (ruled out): raise the ship's time limit; the wait is on slots the verify holds for an hour, so any limit loses. Reading three (ruled out): drop the background verify; it is what checks the full suite after an affected-only gate.
## Assumptions (confidence)
## Acceptance criteria
- [x] after a train with a ship, the background verify takes test slots only once the ship has ended or its limit has passed; a ship cut only by its time limit says it ran out of time waiting for slots and is retried once; a real failed class is refused and not retried — verify with `python3 plugin/tests/run.py test_train_ship_order`
## Non-goals
No change to what the ship tests or to its limit; no change to slot counts; the background verify still runs after every train; no process-name matching to find a running ship (a marker or the call order).
## Approach (options → choice → why)
Option A: order the two jobs. Use what exists: the train's ship call and the detached verify start, the run.py slot code and its 'not run class' lines that train.py already parses (_CUT), and the ship's refusal text. Failing tests first in the train harness (plugin/tests/test_lane_train.py and the ship's tests): with a ship asked for, the verify is started only after the ship returns (or the verify waits on a ship marker before taking slots); a ship whose run ends with only 'not run class' lines and no failed class reports 'ran out of time waiting for test slots (N classes not run)' and is retried once after the slots free; a ship with a real failed class is refused as today and not retried. Likely outcome: about 80 lines in train.py, lanes.py and the ship code, two test modules. fails if: the ship is asked for by another process than the train (then the marker form is needed, not the call order). Option B: the ship reuses the train's gate pass when its snapshot differs from the gated tree only in files outside the tests' inputs. Likely outcome: no test run at all in the common case. fails if: close commits touch files tests read (CHANGELOG.md is read by test_docs), so the cover is rarely valid; capture it as a follow-up if it looks reachable. Option C: do less: only reword the refusal. Likely outcome: a clear message. fails if: the push is still lost each train. Choice A (80%).
## Risks and rollback
Risk: the verify never starts if the ship hangs (bound the wait by the ship's own limit and start the verify anyway, pinned by a test). Rollback: revert the commits.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, MASTER.md, docs/map/files-lib-3.md, plugin/lib/fmcli.py, plugin/lib/sampo/lanes.py; past FIXes T-2261, T-2572, T-2588, T-2589, T-2591.
## Execution prompt
## Steps
1. [x] failing tests, then the order, the message and the single retry; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T14:46:01Z steps 1/1 done
- git: worktree-agent-a65fbd25856bf1b94; 6 uncommitted: CHANGELOG.md, docs/map/files-lib-4.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_train_ship_order.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/tests/test_train_ship_order.py, docs/map/files-lib-4.md, CHANGELOG.md
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train_ship_order` → ✗ exit 1 · Ran 20 tests in 35.7s (4 jobs, 8 at a time; slowest: LandOrder 12s, Deferred 3s, Yield 1s; cpu 12.8 s) / FAILED (4 classes: test_train_ship_order.Cut, test_train_ship_order.Yield, test_train_ship_order.LandOrder, test_train_ship_order.Deferred) [ran] [tree 98335143add6] [world c30dcdb9a4] (2026-11-15T14:37:50Z)
- (ac 1) `python3 plugin/tests/run.py test_train_ship_order` → exit 0 · Ran 20 tests in 32.6s (9 jobs, 8 at a time; slowest: LandOrder.test_order_an_in_line_ship_ends_before_the_verify_starts 6s, LandOrder.test_order_a_land_with_no_grant_still_starts_the_verify 3s, LandOrder.test_order_the_land_starts_the_verify_after_it_asked_for_the_ship 3s; cpu 14.7 s; waited 17 s of 33 s wall for a slot (52%), 69 s summed over jobs) / OK [ran] [tree ef323b207c17] [world c30dcdb9a4] (2026-11-15T14:41:17Z)
- (step 1) `python3 plugin/tests/run.py test_train_ship_order` → exit 0 · Ran 20 tests in 32.6s (9 jobs, 8 at a time; slowest: LandOrder.test_order_an_in_line_ship_ends_before_the_verify_starts 6s, LandOrder.test_order_a_land_with_no_grant_still_starts_the_verify 3s, LandOrder.test_order_the_land_starts_the_verify_after_it_asked_for_the_ship 3s; cpu 14.7 s; waited 17 s of 33 s wall for a slot (52%), 69 s summed over jobs) / OK [ran] [tree ef323b207c17] [world c30dcdb9a4] (2026-11-15T14:41:17Z)
- (step 1) `python3 plugin/tests/run.py test_train_ship_order` → exit 0 · Ran 3 tests in 11.9s (1 jobs, 8 at a time; slowest: Deferred 4s; cpu 7.3 s); 17 more green in the cache / OK [ran] [tree e2590da387ad] [world c30dcdb9a4] (2026-11-15T14:45:18Z)
- (ac 1) `python3 plugin/tests/run.py test_train_ship_order 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|failed class"` → ✗ exit 1 · Ran 26 tests in 145.4s (11 jobs, 8 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 5s, L … cpu 18.7 s; waited 133 s of 145 s wall for a slot (91%), 748 s summed over jobs) / FAILED (4 classes: test_train_ship_order.LandOrder.test_order_a_pending_record_alone_starts_the_verify_once, test_train_ship_order.LandOrder.test_order_a_train_that_raises_after_its_records_were_written_still_gets_a_verify, test_train_ship_order.LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains, test_train_ship_order.Cut) [ran] [tree 5f779b4512f9] [world c30dcdb9a4] (2026-11-15T15:15:25Z)
- (ac 1) `python3 plugin/tests/run.py test_train_ship_order 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|failed class"` → exit 0 · Ran 26 tests in 49.6s (11 jobs, 8 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 3s, LandOrder.test_order_the_land_starts_the_verify_after_it_asked_for_the_ship 2s, Deferred 2s; cpu 17.1 s; waited 43 s of 50 s wall for a slot (87%), 186 s summed over jobs) / OK [ran] [tree 42e366b4aac0] [world c30dcdb9a4] (2026-11-15T15:16:48Z)
- (step 1) `python3 plugin/tests/run.py test_train_ship_order` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 2.3 s); 26 more green in the cache / OK [ran] [tree 42e366b4aac0] [world c30dcdb9a4] (2026-11-15T15:16:55Z)
- (audit intent) `one reviewer pass on the diff plus the builder's fixes for its three findings` → the ask was that a train's ship stop being refused because the train's own verify held the test slots: the verify now starts after the land's last ship was asked for, a slot-cut ship is retried once and says so, a hung class is refused by name [tree fad6560d6949] (2026-11-15T15:35:58Z)
- (audit edge) `reviewer findings fixed and pinned: a land that dies after writing its records still gets a verify (pending record on disk), a two-train land orders ship, ship, verify` → a hand ship begun while a verify is mid-run can still meet it (stated in ship_yield's docstring) [tree fad6560d6949] (2026-11-15T15:35:58Z)
- (audit adversary) `reviewer read the retry path` → exit 124 with no failed class means every class that ran was green; only the not-run classes are rerun and a red there is refused; no path pushes unverified work [tree fad6560d6949] (2026-11-15T15:35:58Z)
- (audit self) `read the one commit after the reviewed tip (7c3c6b675): only test_train_ship_order.py's Cut.setUp changed, giving its Project a temp state folder made and removed by the test` → the reviewed code is unchanged; the fix answers the shape test that left the lane out of train 1115f; the train 1115g gate passed with it merged [tree 2da1369826f5] (2026-11-15T18:47:33Z)
- `python3 plugin/tests/run.py test_train_ship_order` → ✗ exit 1 · Ran 26 tests in 11.2s (11 jobs, 8 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 2s, La … 11 s wall for a slot (47%), 23 s summed over jobs) / FAILED (11 classes: test_train_ship_order.LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains, test_train_ship_order.Deferred, test_train_ship_order.Yield, test_train_ship_order.LandOrder.test_order_a_land_that_fails_mid_way_still_starts_the_verify_it_owes, test_train_ship_order.LandOrder.test_order_an_in_line_ship_ends_before_the_verify_starts, +6 more) (start tree + this task's tests) [ran] [tree 2da1369826f5] [world c30dcdb9a4] (2026-11-15T18:48:49Z)
- `python3 plugin/tests/run.py test_train_ship_order` → exit 0 · Ran 26 tests in 10.8s (11 jobs, 8 at a time; slowest: LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 4s, LandOrder.test_order_the_land_starts_the_verify_after_it_asked_for_the_ship 2s, Deferred 2s; cpu 13.9 s; waited 6 s of 11 s wall for a slot (59%), 25 s summed over jobs) / OK [ran] [tree 2da1369826f5] [world c30dcdb9a4] (2026-11-15T18:48:49Z)
- (ac 1) `python3 plugin/tests/run.py test_train_ship_order` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T18:48:49Z [ran] [tree 2da1369826f5] [world c30dcdb9a4] (2026-11-15T18:48:56Z)
- (audit intent) `self: one reviewer pass (approve with nits, three fixes done), then a re-read of the one later commit (a test's own state folder); the train's gate passed with it merged, and the next hand ship reused the post-merge verify's full run in two minutes` → train 1115d's ship was refused because the train's own background verify held the test slots; the verify now starts only after the land's last ship was asked for, and a ship cut only by its time limit waiting for slots says so and retries once [tree 2da1369826f5] (2026-11-15T18:48:56Z)
- (audit edge) `self: one reviewer pass (approve with nits, three fixes done), then a re-read of the one later commit (a test's own state folder); the train's gate passed with it merged, and the next hand ship reused the post-merge verify's full run in two minutes` → a land that dies mid-way still starts the owed verify; a hung class is refused by name, not retried [tree 2da1369826f5] (2026-11-15T18:48:56Z)
- (audit adversary) `self: one reviewer pass (approve with nits, three fixes done), then a re-read of the one later commit (a test's own state folder); the train's gate passed with it merged, and the next hand ship reused the post-merge verify's full run in two minutes` → a retry happens only when every unfinished class was cut by the limit, never when a class failed [tree 2da1369826f5] (2026-11-15T18:48:56Z)
## Log
- 2026-11-15T14:25:54Z created
- 2026-11-15T14:32:54Z planned: it has criteria and steps
- 2026-11-15T14:32:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4718.builder.md
- 2026-11-15T14:33:27Z focused
- 2026-11-15T14:33:27Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T14:50:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T15:33:22Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T16:23:04Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 450 affected test module(s), failing test_close_reuse_row.NoEmptyStateFolder, test_map_room.MapRoom, test_selfcheck.SelfCheck; blamed: bisection, 2 probe(s) of only test_close_reuse_row.NoEmptyStateFolder, test_map_room.MapRoom, test_selfcheck.SelfCheck
    - ['test_train_ship_order.py:261']
    + [] : give each Project a real temp state folder
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.149s
    
    FAILED (failures=1)
    
      failed class: test_selfcheck.SelfCheck
      failed class: test_map_room.MapRoom
      failed class: test_close_reuse_row.NoEmptyStateFolder
    
    Ran 9455 tests in 1036.8s (3407 jobs, 8 at a time; slowest: Rendered 108s, Compare 108s, Worker 82s; cpu 5276.4 s; waited 996 s of 1037 s wall for a slot (96%), 2068 s summed over jobs)
    
    FAILED (3 classes: test_selfcheck.SelfCheck, test_map_room.MapRoom, test_close_reuse_row.NoEmptyStateFolder)
- 2026-11-15T17:36:41Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T18:08:30Z merged worktree-agent-a65fbd25856bf1b94 in merge train
- 2026-11-15T18:35:17Z verified: the full suite is green on 178fdfa34, which contains ca20b5546
- 2026-11-15T18:49:08Z done
- 2026-11-16T08:37:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a65fbd25856bf1b94
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4570 [PERFORMANCE M, done, 2 steps] PERF: a builder's one test run waited 5073 s for a slot against 727 s of running… — lesson: "Waited N s" in a parallel run is a per…
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- T-4645 [FIX M, done, 1 steps] A train's own ship (sampo lane land: shipping on the grant) started while an earlier… — lesson: A wait that reads one writer's marker misse…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
## Close fields
CHANGELOG: A land's background verify now starts only after its ship was asked for and waits while a ship runs, and a ship cut only by its time limit while waiting for test slots says so and is retried once instead of reporting failed tests (T-4718).
TITLE: Start the train's verify after its ship, retry a slot-starved ship once (T-4718)
LESSON: Two jobs that share a limited pool (test slots) must be ordered by the code, not left to start in the same minute. A refusal message must name the real cause: a timeout while waiting for slots is not a test failure.
NUMBERS: none: ordering and message fix; no metric measured
DOCS: docs/map/files-lib-4.md (one line beside the ship line) and CHANGELOG.md
WHY-NOT-CAUGHT: none: no test ran a land that held a verify and a ship at once under slot pressure, and a slots-cut run was never told apart from a failed class.
## Measurements
none: ordering and message fix; train 1115g's own ship was still refused once on an unnamed test (T-4739)
## Why not caught
none: no test ran a land that held a verify and a ship at once under slot pressure, and a slots-cut run was never told apart from a failed class.
## Lessons
- two jobs that share a limited pool are ordered by the code, not left to start in the same minute
## Files touched
- plugin/tests/test_train_ship_order.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/lanes.py
- docs/map/files-lib-4.md
- CHANGELOG.md
