---
id: T-4692
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T06:37:50Z
updated: 2026-11-15T18:35:17Z
builder_model: haiku
base: efe3bb20014b66be59187c612b4e8593d28095bc
base_tree: f92c82f9a3b46cc2254a47df4f20a7bfa3184e87
predict_minutes: 74
predict_attempts: 1
plan0_at: 2026-11-15T13:04:33Z
plan0_scope: []
builder_returned: 2026-11-15T13:37:01Z
lane_stop: merged 2026-11-15T18:08:30Z
verified: strong
unproven: [docs]
lane_verified: 145866779ecc54124b647404ef34f9026476dec6
---
# FIX: the drive's Stop hook tells the session to focus a queued task while a merge train…
## Raw request
> FIX: the drive's Stop hook tells the session to focus a queued task while a merge train runs in the same checkout (2026-11-15: T-2971 then T-3748 offered three Stops in a row during a four-lane train), but a focus mid-train makes the land leave its lanes for hand closes (2026-11-14, T-4681: two lanes): either the land tolerates another focused task (it closes by task id, not by focus), or the drive offers only work that needs no focus (lane briefs, reviews, read-only research) while a train or land holds the checkout, and says which
## Interpretation
2026-11-14/15: while a merge train ran in this checkout, the drive's Stop hook told the session three Stops in a row to focus a queued task (T-2971, T-3748). A focus mid-train is harmful: on 2026-11-14 (T-4681) it made the land leave two lanes for hand closes, and on 2026-11-15 the session had to defer or block real tasks only to quiet the hook (T-3057, T-2971, T-3748 deferred, T-3856 blocked 'until the train ends'), which mis-states the queue. Two halves, both wanted. (a) The land: find why another task being active in the main checkout makes the train leave lanes for hand closes (the session-start note says 'T-N is active in the main checkout and holds the land of N finished lanes'); a close made by the train names its task by id, so an unrelated focused task with no uncommitted change touching the lane's files should not hold it. (b) The drive: while a train or land of this project is running (the train's own lock or record, never a process-name match), the Stop hook's 'Next' offers only work that needs no focus in the main checkout: plan and brief a lane, review a returned lane, read-only research, and it says in one line that a train holds the checkout and what it offers instead; it never offers 'sampo focus'. Reading 2 (ruled out): only (b); a user or another session can still focus by hand and lose lanes. Reading 3 (ruled out): pause the drive during a train; an hour or two idle per train breaks 'never idle'.
## Assumptions (confidence)
## Acceptance criteria
- [x] a train lands and closes its lanes while an unrelated task is focused in a clean main checkout, and still holds when uncommitted changes touch a lane's files — verify with `python3 plugin/tests/run.py test_train_beside_focus`
- [x] while a train of this project runs, the drive's next action never tells the session to focus a task and offers lane, review or read-only work, saying the train holds the checkout — verify with `python3 plugin/tests/run.py test_drive_during_train`
## Non-goals
No change to what a close requires (lenses, proof); the train never closes or commits another task's work; no process-name matching to detect a train; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: the train's lock or state record (find how sampo lane train marks itself running: grep train.py for its lock), the drive's next-action code in hooks.py and what sampo next prints, the land's check for an active task (grep for 'holds the land'), and the harnesses in plugin/tests/test_lane_train.py and the drive's tests. Failing tests first. Land half: in the train harness, another task focused in the main checkout with a clean tree: the train lands and closes its lanes (red today: left for hand closes or held); with an uncommitted change that touches a lane's file the land still holds, and says which file. Drive half: with a train record live, the Stop hook's next line carries no focus instruction and names lane or review work; with the record stale (its process gone) the drive behaves as before; with nothing queued that fits, it says the train holds the checkout and waits on it as a job with the train's typical time (JOB_TYPICAL_MIN gets a train kind if it has none). Likely outcome: under 120 lines in two commits. fails if: the land's hold on an active task exists to protect uncommitted work of that task (then keep the hold only when the tree is dirty, and say so). 2) only the drive half. Likely outcome: the hook stops offering a focus. fails if: a hand focus still loses lanes. 3) do less: a line in the rules telling sessions not to focus mid-train. fails if: memory lines are what the user asked to stop relying on (tripwires, not notes). Choice 1 (80%): both halves, since either alone leaves a way to lose lanes.
## Risks and rollback
Risk: a land going ahead beside another task's uncommitted edits (held when the tree is dirty in the lanes' files; pinned by a test). Rollback: revert the commits.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, docs/map/files-lib-3.md, plugin/tests/test_run.py, plugin/tests/run.py, plugin/lib/sampo/cli.py; past FIXes T-4007.
## Execution prompt
## Steps
1. [x] the land half: failing tests, fix
2. [x] the drive half: failing tests, fix; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T13:20:40Z steps 2/2 done
- git: worktree-agent-a56fd34b0af1d844d; 6 uncommitted: docs/map/ops-2.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/tests/test_drive_during_train.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_land_merged.py, plugin/tests/test_lane_land.py, plugin/lib/sampo/hooks.py, plugin/tests/test_drive_during_train.py, docs/map/ops-2.md
## Docs impact
docs/map/files-lib-4.md (hold phrases), docs/map/ops-2.md (the drive during a train).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train_beside_focus test_land_refused_active` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 8 at a time; slowest: ; cpu 2.9 s); 9 more green in the cache / OK [ran] [tree 17462d3cd74f] [world c30dcdb9a4] (2026-11-15T13:09:48Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_during_train` → ✗ exit 1 · Ran 6 tests in 7.4s (1 jobs, 8 at a time; slowest: DriveDuringTrain 2s; cpu 2.6 s) / FAILED (1 classes: test_drive_during_train.DriveDuringTrain) [ran] [tree aed0e7a8d814] [world c30dcdb9a4] (2026-11-15T13:16:05Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_during_train` → ✗ exit 1 · Ran 6 tests in 7.8s (1 jobs, 8 at a time; slowest: DriveDuringTrain 3s; cpu 2.5 s) / FAILED (1 classes: test_drive_during_train.DriveDuringTrain) [ran] [tree 0e1ac88bf064] [world c30dcdb9a4] (2026-11-15T13:16:36Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_during_train` → exit 0 · Ran 6 tests in 10.3s (1 jobs, 8 at a time; slowest: DriveDuringTrain 3s; cpu 5.5 s) / OK [ran] [tree 68bf867e4cc9] [world c30dcdb9a4] (2026-11-15T13:16:52Z)
- (step 2) `python3 plugin/tests/run.py test_drive_during_train` → exit 0 · Ran 6 tests in 10.3s (1 jobs, 8 at a time; slowest: DriveDuringTrain 3s; cpu 5.5 s) / OK [ran] [tree 68bf867e4cc9] [world c30dcdb9a4] (2026-11-15T13:16:52Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_during_train` → exit 0 · (no output) [ran] [tree 2f67a8c077e6] [world c30dcdb9a4] (2026-11-15T13:19:35Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_during_train` → exit 0 · Ran 8 tests in 13.5s (8 jobs, 8 at a time; slowest: DriveDuringTrain.test_the_timer_wakes_the_idle_session_when_the_train_ends 2s, DriveDuringTrain.test_a_queued_task_is_offered_as_a_lane_never_a_focus_while_a_train_runs 1s, DriveDuringTrain.test_the_task_in_hand_is_still_pushed_during_a_train 1s; cpu 8.2 s) / OK [ran] [tree e5c7c7cb0035] [world c30dcdb9a4] (2026-11-15T13:20:10Z)
- (step 2) `python3 plugin/tests/run.py test_drive_during_train` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 8 at a time; slowest: ; cpu 3.3 s); 8 more green in the cache / OK [ran] [tree e5c7c7cb0035] [world c30dcdb9a4] (2026-11-15T13:20:18Z)
- (step 2) `python3 plugin/tests/run.py test_drive_during_train` → exit 0 · Ran 8 tests in 13.7s (1 jobs, 8 at a time; slowest: DriveDuringTrain 4s; cpu 7.3 s) / OK [ran] [tree 5de7fc16da15] [world c30dcdb9a4] (2026-11-15T13:25:03Z)
- (step 1) `python3 plugin/tests/run.py test_train_beside_focus` → exit 0 · Ran 5 tests in 9.7s (5 jobs, 8 at a time; slowest: BesideFocus.test_an_unrelated_focused_task_in_a_clean_checkout_does_not_hold_the_land 5s, BesideFocus.test_uncommitted_work_that_touches_no_lane_file_is_left_where_it_is 5s, BesideFocus.test_next_holds_the_land_only_for_a_focus_with_uncommitted_lane_files 2s; cpu 11.5 s) / OK [ran] [tree a3630168c07d] [world c30dcdb9a4] (2026-11-15T13:36:50Z)
- (audit self) `builder's report` → premise checked first: a land did refuse on any active task though its close never needed the focus; the land now holds only for uncommitted changes to a lane's files or the changelog, and the drive during a live train lock offers a lane or waits; 13 new tests and 163 neighbouring tests exit 0 by its report; the six shape modules were not re-run together after its last one-line fix [tree 1db5d10720ea] (2026-11-15T13:45:26Z)
- (audit intent) `the request against the diff` → three Stops in a row pushed a focus mid-train and a focus mid-train cost lanes their close; both halves are built [tree 1db5d10720ea] (2026-11-15T13:45:27Z)
- (audit edge) `builder's tests` → a stale train lock reads as no train; a train past two hours reads as stuck; a land lock held without the train lock is not read as a train (noted) [tree 1db5d10720ea] (2026-11-15T13:45:27Z)
- (audit adversary) `what could go wrong` → a land beside another task's dirty files is still refused and names them, re-checked at each close [tree 1db5d10720ea] (2026-11-15T13:45:28Z)
- (ac 1) `python3 plugin/tests/run.py test_train_beside_focus` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 5 more green in the cache / OK [ran] [tree 3f1ad711f6e3] [world c30dcdb9a4] (2026-11-15T18:08:57Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_during_train` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 8 more green in the cache / OK [ran] [tree 3f1ad711f6e3] [world c30dcdb9a4] (2026-11-15T18:08:57Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b545b1931)` → as recorded before the merge, after lane tip b545b1931 [tree 3f1ad711f6e3] (2026-11-15T18:08:57Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b545b1931)` → as recorded before the merge, after lane tip b545b1931 [tree 3f1ad711f6e3] (2026-11-15T18:08:57Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b545b1931)` → as recorded before the merge, after lane tip b545b1931 [tree 3f1ad711f6e3] (2026-11-15T18:08:57Z)
## Log
- 2026-11-15T06:37:50Z created
- 2026-11-15T12:55:12Z planned: it has criteria and steps
- 2026-11-15T13:04:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4692.builder.md
- 2026-11-15T13:04:33Z focused
- 2026-11-15T13:04:33Z predicted from its closes: 74 min, 1 attempt(s)
- 2026-11-15T13:37:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T16:38:41Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 386 affected test module(s), failing test_map_room.MapRoom, test_selfcheck.SelfCheck; blamed: bisection, 2 probe(s) of only test_map_room.MapRoom, test_selfcheck.SelfCheck
        self.assertIsNone(selfcheck.map_room(types.SimpleNamespace(root=ROOT), [], time.time()))
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'docs/map/ops-2.md has 988 bytes left of its 90000 → split it: move a block of entries to a new docs/map shard and their MASTER.md index links with it' is not None
    
    ----------------------------------------------------------------------
    Ran 6 tests in 0.262s
    
    FAILED (failures=1)
    
      failed class: test_selfcheck.SelfCheck
      failed class: test_map_room.MapRoom
    
    Ran 6380 tests in 833.5s (2488 jobs, 8 at a time; slowest: KeptArmPairs 82s, Worker 77s, Rendered 72s; cpu 4166.7 s; waited 740 s of 834 s wall for a slot (89%), 1482 s summed over jobs); 2621 more green in the cache
    
    FAILED (2 classes: test_selfcheck.SelfCheck, test_map_room.MapRoom)
- 2026-11-15T18:08:30Z merged worktree-agent-a56fd34b0af1d844d in merge train
- 2026-11-15T18:09:24Z done
- 2026-11-15T18:09:35Z committed 767f02f11 (1 file)
- 2026-11-15T18:09:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a56fd34b0af1d844d
- 2026-11-15T18:35:17Z verified: the full suite is green on 178fdfa34, which contains 145866779
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4644 [FIX M, done, 1 steps] Drive's stop hook keeps telling a session to run 'sampo task finish ID' while a… — lesson: A time-based demotion of long jobs must not appl…
- T-4670 [FIX S, done, 1 steps] FIX: the drive's 'waits for background work' stop lets a session sit idle although its… — lesson: A once-per-session offer plus a said-once…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: A land is no longer held by an unrelated focused task, only by uncommitted changes to a lane's files or the changelog (named in the refusal), and while a train runs the drive offers a lane or waits on it and says the train holds the checkout instead of pushing a focus, waking the idle session when the train ends (T-4692).
TITLE: A land holds only for uncommitted lane files, and the drive never pushes a focus during a train (T-4692)
LESSON: A blanket hold should name the resource actually at risk (here the uncommitted files the operation writes), not any active task. A drive that steers around a long job must read the same lock the job holds, never a process name.
NUMBERS: none: behaviour fix, 13 tests added (5 + 8), no measured metric.
DOCS: docs/map/files-lib-4.md (hold phrases), docs/map/ops-2.md (the drive during a train).
WHY-NOT-CAUGHT: no test covered a focus made beside a running train or a drive during a train; the land's blanket active-task hold was tested only as a refusal, so nothing asked whether it was too wide.
## Measurements
none: behaviour fix, 13 tests added (5 + 8), no measured metric.
## Why not caught
no test covered a focus made beside a running train or a drive during a train; the land's blanket active-task hold was tested only as a refusal, so nothing asked whether it was too wide.
## Lessons
- A blanket hold should name the resource actually at risk (here the uncommitted files the operation writes), not any active task. A drive that steers around a long job must read the same lock the job holds, never a process name.
## Files touched
- plugin/tests/test_train_beside_focus.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/core.py
- plugin/tests/test_land_refused_active.py
- docs/map/files-lib-4.md
- plugin/tests/test_drive_during_train.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_land_merged.py
- plugin/tests/test_lane_land.py
- docs/map/ops-2.md
- plugin/tests/run.py
