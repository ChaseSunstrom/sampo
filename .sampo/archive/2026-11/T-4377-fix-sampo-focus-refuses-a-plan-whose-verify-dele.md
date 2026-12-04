---
id: T-4377
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T19:50:13Z
updated: 2026-11-11T20:48:29Z
base: 3b1a99aedf34a92c07499663c0f8518f165223b1
accepted_at: 1794427785.4
base_tree: 1f9e846bdb156286b735df3241358dd0250478ed
lane_stop: merged 2026-11-11T20:42:10Z
lane_verified: 819b6ed34a5d2c1aff837a92d8612e85dbbfcf2c
verified: strong
unproven: [docs]
---
# FIX: sampo focus refuses a plan whose verify deletes a small file outside the repo (gcc…
## Raw request
> FIX: sampo focus refuses a plan whose verify deletes a small file outside the repo (gcc -o /tmp/app_test && /tmp/app_test && rm -f /tmp/app_test, left behind by sampo code's own probe when the tests fail): the door gate's snapshot says 'outside the repo' without trying; a verified copy covers it (exam s8-048 goal-c-0b1e05 ended at the plan on this)
## Interpretation
1) (chosen) The door gate refuses a step or verify that deletes an existing path outside the repo because _snapshot returns 'outside the repo' before it looks at the path. A copy covers such a path as well as one inside: take it (under the same byte and entry caps, verified by hash), so the task starts. Seen live: sampo code's planner wrote the verify 'gcc … -o /tmp/app_test && /tmp/app_test && rm -f /tmp/app_test'; the pre-plan probe ran it, the tests failed before the rm, the binary stayed, and sampo focus then refused the plan for a verify that deletes untracked data.
2) Teach the gate that a file the same command creates before it deletes is the command's own: ruled out as the fix, because a file of that name that was there before is overwritten all the same, and the gate cannot tell whose it is; the copy answers both.
3) Have sampo code clean up what its probe leaves: ruled out as the fix, it hides this one path and leaves the gate refusing every other outside path a copy would cover.
## Assumptions (confidence)
## Acceptance criteria
- [x] a verify that deletes an existing small file outside the repo gets a verified copy at sampo focus and the task starts, the criterion marked as covered; the copy holds the file's bytes — verify with `python3 plugin/tests/run.py test_judgment -k outside_the_repo_gets_a_copy`
- [x] a step that deletes an existing file outside the repo gets an Undo line that restores it to its own place (run in the test: the file comes back byte for byte, a folder is not nested into itself), and nothing of the copy lands inside the repo when the Undo line runs — verify with `python3 plugin/tests/run.py test_judgment -k undo_puts_an_outside_path_back`
- [x] an outside path over the cap, a FIFO, an unreadable file, and the repo's own folder or a folder above it are still refused with the reason said, and sampo tidy removes a closed task's outside copies with the rest — verify with `python3 plugin/tests/run.py test_judgment test_tidy -k outside_still_refused -k tidy_outside`
- [x] the door, judgment and tidy tests stay green — verify with `python3 plugin/tests/run.py test_judgment test_tidy`
## Non-goals
## Approach (options → choice → why)
1) the snapshot covers outside paths: copies under <snapshot>.out/<absolute path>, the same caps and hash check, one 'cp -aT' restore per path in the Undo line; fails if: the restore nests a folder into itself or changes a parent folder's mode (so: one exact restore per path, never a tree copied over /), or a secret outside the repo is copied somewhere shared (the state folder is machine-local, as for an ignored .env today).
2) use what exists: _snapshot's caps, _size, _digest, the sidecar digests drift() reads, undo_ok (a cp line whose source exists), tidy._prune_door_snapshots; likely outcome: choice 1 is these with one more place to copy to, no new verb or file.
3) treat a path the command itself creates first as its own; fails if: a file of that name was there before with something worth keeping.
4) sampo code removes what its probe leaves; fails if: any other outside path is named, or the file was left by another run.
5) do less: pass the refusal back to the planner (T-4363's repair round does this now); fails if: the planner keeps the rm, and a round is spent on a refusal that a copy would have settled.
Choice 1 on 2 (85%): it removes the cause for every small outside path and keeps the gate's promise (nothing deleted without a way back).
## Risks and rollback
A copy of an outside file now lands in the project's state folder (capped at 20 MB and 2000 entries per step; tidy removes it after the task closes). The root and folders above the repo stay refused. Rollback: git revert of the lane's merge.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_judgment.py (DoorGate): outside_the_repo_gets_a_copy, undo_puts_an_outside_path_back, outside_still_refused, tidy_outside
2. [x] doors._snapshot: a path outside the repo is copied under <snapshot>.out at its absolute place, hashed and compared like the rest; the Undo command gains one exact restore per outside path; drift reads an absolute key as itself
3. [x] tidy._prune_door_snapshots also matches <snapshot>.out; docs/map line for the door gate; CHANGELOG
## Resume here
## Docs impact
docs/map/files-lib-1.md (the fmdoors line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_judgment test_tidy -k outside_the_repo_gets_a_copy -k undo_puts_an_outside_path_back -k outside_still_refused -k tidy_outside` → exit 0 · Ran 4 tests in 1.0s (4 jobs, 16 at a time; slowest: DoorPark.test_an_outside_still_refused_path_says_why 0s, Apply 0s, DoorPark.test_the_undo_puts_an_outside_path_back_in_its_own_place 0s; cpu 1.5 s) [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:08:40Z)
- (step 2) `python3 plugin/tests/run.py test_judgment -k outside_the_repo_gets_a_copy -k undo_puts_an_outside_path_back` → exit 0 · Ran 2 tests in 1.2s (2 jobs, 16 at a time; slowest: DoorPark.test_the_undo_puts_an_outside_path_back_in_its_own_place 0s, DoorPark.test_a_verify_deleting_a_file_outside_the_repo_gets_a_copy_and_the_ta [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:08:42Z)
- (step 3) `python3 plugin/tests/run.py test_tidy -k tidy_outside` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Apply 0s; cpu 0.8 s) / OK [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:08:44Z)
- (ac 1) `python3 plugin/tests/run.py test_judgment -k outside_the_repo_gets_a_copy` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: DoorPark 0s; cpu 0.7 s) / OK [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:08:45Z)
- (ac 2) `python3 plugin/tests/run.py test_judgment -k undo_puts_an_outside_path_back` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: DoorPark 0s; cpu 0.7 s) / OK [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:08:46Z)
- (ac 3) `python3 plugin/tests/run.py test_judgment test_tidy -k outside_still_refused -k tidy_outside` → exit 0 · Ran 2 tests in 1.4s (2 jobs, 16 at a time; slowest: DoorPark 0s, Apply 0s; cpu 1.2 s) / OK [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:08:48Z)
- (ac 4) `python3 plugin/tests/run.py test_judgment test_tidy` → exit 0 · Ran 17 tests in 17.2s (11 jobs, 16 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 10s, WantsChange.test_judgment_is_one_call_with_thinkin [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:09:06Z)
- `python3 plugin/tests/run.py test_judgment -k outside_the_repo_gets_a_copy -k undo_puts_an_outside_path_back` → ✗ exit 1 · Ran 2 tests in 4.5s (2 jobs, 16 at a time; slowest: DoorPark.test_the_undo_puts_an_outside_path_back_in_its_own_place 0s, DoorPark.test_a_verify_deleting_a_file_outside_the_repo_gets_a_copy_and_the_ta (start tree + this task's tests) [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:09:14Z)
- `python3 plugin/tests/run.py test_judgment -k outside_the_repo_gets_a_copy -k undo_puts_an_outside_path_back` → exit 0 · Ran 2 tests in 1.5s (2 jobs, 16 at a time; slowest: DoorPark.test_the_undo_puts_an_outside_path_back_in_its_own_place 0s, DoorPark.test_a_verify_deleting_a_file_outside_the_repo_gets_a_copy_and_the_ta [ran] [tree cc48ff2ceb74] [world c30dcdb9a4] (2026-11-11T20:09:14Z)
- (audit intent) `the diff read against the exam's refusal (s8-048 goal-c-0b1e05: both verifies removed /tmp/app_test, left by the probe's failed first run): with the change the same shape of verify is marked, copied and the task starts; test_judgment and test_tidy whole green (116 tests)` → met: a small outside path is copied, hashed and restorable to its own place; the gate's promise (nothing untracked deleted without a way back, or a park) is kept [tree cc48ff2ceb74] (2026-11-11T20:09:45Z)
- (audit adversary) `what a copy outside the repo could break: a tree copied over '/' would set the modes of the folders above the path (so: one exact cp -aT per path, the parent's mode asserted unchanged); a folder restored into itself (asserted: not nested, also over a folder that is there); a name that is not the path's own ('x/..': refused, no place to keep it by); a FIFO, an unreadable file, a path over the cap, the repo's folder and the folders above it (each still parks, the reason in decisions.md); a failed copy's leftovers (dropped, asserted); a secret outside the repo copied into state (state is machine-local and already holds an ignored .env's copy; capped at 20 MB, removed by tidy after the close)` → holds; left and said: the copy is of the path as it is at focus, so a file a later step rewrites before the deleting step is restored to its focus-time bytes (as for in-repo paths; drift() warns at step done) [tree cc48ff2ceb74] (2026-11-11T20:09:45Z)
- (ac 1) `python3 plugin/tests/run.py test_judgment -k outside_the_repo_gets_a_copy` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: DoorPark 0s; cpu 0.6 s) / OK [ran] [tree 343f229e2cfa] [world c30dcdb9a4] (2026-11-11T20:44:11Z)
- (ac 2) `python3 plugin/tests/run.py test_judgment -k undo_puts_an_outside_path_back` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: DoorPark 0s; cpu 0.6 s) / OK [ran] [tree 343f229e2cfa] [world c30dcdb9a4] (2026-11-11T20:44:11Z)
- (ac 3) `python3 plugin/tests/run.py test_judgment test_tidy -k outside_still_refused -k tidy_outside` → exit 0 · Ran 2 tests in 0.8s (2 jobs, 16 at a time; slowest: DoorPark 0s, Apply 0s; cpu 0.9 s) / OK [ran] [tree 343f229e2cfa] [world c30dcdb9a4] (2026-11-11T20:44:11Z)
- (ac 4) `python3 plugin/tests/run.py test_judgment test_tidy` → exit 0 · Ran 50 tests in 6.5s (28 jobs, 16 at a time; slowest: DoorGate 2s, DoorPark.test_the_digest_counts_parks_and_asks_by_door 2s, Rollback 2s; cpu 18.3 s); 106 more green in the cache / OK [ran] [tree 343f229e2cfa] [world c30dcdb9a4] (2026-11-11T20:44:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd6d9e70e)` → as recorded before the merge, after lane tip bd6d9e70e [tree 343f229e2cfa] (2026-11-11T20:44:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bd6d9e70e)` → as recorded before the merge, after lane tip bd6d9e70e [tree 343f229e2cfa] (2026-11-11T20:44:11Z)
## Log
- 2026-11-11T19:50:13Z created
- 2026-11-11T19:50:22Z planned: it has criteria and steps
- 2026-11-11T20:04:37Z lane: ~/.claude/foreman.lanes/T-4377 on foreman/T-4377
- 2026-11-11T20:05:49Z criterion 3 verify: `python3 plugin/tests/run.py test_judgment -k outside_still_refused -k tidy_outside` → `python3 plugin/tests/run.py test_judgment test_tidy -k outside_still_refused -k tidy_outside`
- 2026-11-11T20:08:40Z start point recorded late (no focus had kept one): its diff starts at 3b1a99a
- 2026-11-11T20:42:10Z merged foreman/T-4377 in merge train
- 2026-11-11T20:44:05Z verified: the full suite is green on 819b6ed34, which contains 819b6ed34
- 2026-11-11T20:48:24Z done
- 2026-11-11T20:48:27Z committed 428ac99e0 (1 file)
- 2026-11-11T20:48:29Z lane removed: ~/.claude/foreman.lanes/T-4377
## Follow-ups captured
## Close fields
CHANGELOG: sampo focus takes a verified copy of a small path outside the repo before a step or verify deletes it (under <snapshot>.out, the same caps and hash check, an exact restore per path in the Undo line) and starts the task, where it used to refuse the plan unread; a planner's verify that removes its own /tmp binary ended sampo code's run at the plan (T-4377)
TITLE: The door gate takes a verified copy of a small path outside the repo too (T-4377)
LESSON: A refusal that names a property of the thing ('outside the repo') and not a reason the safeguard cannot work is a guess: ask what the safeguard needs (a copy that restores) and refuse only where that fails.
NUMBERS: exam s8-048 (seed 8 goal): 1 of 12 runs ended at the plan on this refusal
DOCS: docs/map/files-lib-1.md (the fmdoors line)
## Why not caught
T-2342 wrote the refusal as a rule and pinned it with a test (a path outside the repo cannot be snapshotted): the test held the rule, not the need behind it, so nothing asked whether a copy could cover such a path. No test had a verify that leaves a file behind when it fails, which is what a compile-run-remove check does on its first, red run. test_judgment now holds the verify from the exam's run and the restore of a file and a folder to their own places.
## Measurements
exam s8-048 (seed 8 goal): 1 of 12 runs ended at the plan on this refusal
## Lessons
- A refusal that names a property of the thing ('outside the repo') and not a reason the safeguard cannot work is a guess: ask what the safeguard needs (a copy that restores) and refuse only where that fails.
## Files touched
- docs/map/files-lib-1.md
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/tidy.py
- plugin/tests/test_judgment.py
- plugin/tests/test_tidy.py
