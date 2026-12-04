---
id: T-6480
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-25T17:51:32Z
updated: 2026-11-25T18:14:15Z
asked: derived
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 27
predict_attempts: 1
plan0_at: 2026-11-25T17:53:23Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, CHANGELOG.md]
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/serve.py
verified: strong
---
# sampo run hands each finished lane to the lane pilot (review, accept, land train) instead of its own serial gate and merge
## Raw request
> sampo run hands each finished lane to the lane pilot (review, accept, land train) instead of its own serial gate and merge
## Interpretation
Reading 1 (taken): a run's finished lane is handed to the existing lane pilot (headless review, then train.accept into the land train), so the run lands what it finishes. Reading 2 (ruled out): make serve's own path review the lane itself; that duplicates the pilot and keeps the hour-long serial gate per lane.
## Assumptions (confidence)
## Acceptance criteria
- [x] a finished run lane goes through sampo lane pilot and its outcome is reported — verify with `python3 plugin/tests/run.py test_parallel -k Pilot`
## Non-goals
## Approach (options → choice → why)
1) use what exists: call pilotsig._verb (sampo lane pilot TID --json) from serve._integrate when the pilot is on; likely outcome: lanes reviewed and trained, one gate run per batch. 2) do less: drop serve's review hold; fails if: unreviewed work lands. 3) review inline in serve then merge serially; fails if: one 3600 s gate per lane remains the bottleneck (T-5132 timed out). Choice 1 (85%): reuses the reviewed, batched, bisecting land path; old path stays when the pilot is off.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/moonscale.py; past FIXes T-2895, T-2949, T-3130, T-3265, T-3364.
## Execution prompt
## Steps
1. [x] test: run lane handed to pilot (stub verb), accepted/changes/exception outcomes; pilot off keeps old path
2. [x] serve._integrate routes to pilot when pilotsig is on
## Resume here
## Docs impact
CHANGELOG line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_parallel -k IntegrateThroughPilot` → exit 0 · Ran 15 tests in 6.5s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 5s; cpu 4.7 s) / OK [ran] [tree 0542f62da660] [world c30dcdb9a4] (2026-11-25T17:54:20Z)
- (step 2) `python3 plugin/tests/run.py test_parallel` → exit 0 · Ran 5 tests in 14.2s (5 jobs, 16 at a time; slowest: Collisions 1s, CaptureAndIntake 1s, MineByProject 0s; cpu 14.5 s); 57 more green in the cache / OK [ran] [tree 0542f62da660] [world c30dcdb9a4] (2026-11-25T17:55:27Z)
- `python3 plugin/tests/run.py test_parallel -k IntegrateThroughPilot` → ✗ exit 1 · Ran 4 tests in 10.1s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 6.7 s) / FAILED (1 classes: test_parallel.IntegrateThroughPilot) (start tree + this task's tests) [ran] [tree c05027bf3cea] [world c30dcdb9a4] (2026-11-25T18:13:19Z)
- `python3 plugin/tests/run.py test_parallel -k IntegrateThroughPilot` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 2.1 s) / OK [ran] [tree c05027bf3cea] [world c30dcdb9a4] (2026-11-25T18:13:19Z)
- (ac 1) `python3 plugin/tests/run.py test_parallel -k Pilot` → exit 0 · Ran 4 tests in 3.0s (1 jobs, 16 at a time; slowest: IntegrateThroughPilot 2s; cpu 2.1 s) / OK [ran] [tree c05027bf3cea] [world c30dcdb9a4] (2026-11-25T18:13:37Z)
- (audit intent) `self: serve._integrate routes to pilotsig._verb when the pilot is on; outcomes accepted/changes/exception/absent each mapped; exceptions keep the lane; pilot off keeps the serial path (tested)` → the run's finished lanes now reach review and the land train; proven red->green [tree c05027bf3cea] (2026-11-25T18:13:37Z)
- (audit edge) `self: serve._integrate routes to pilotsig._verb when the pilot is on; outcomes accepted/changes/exception/absent each mapped; exceptions keep the lane; pilot off keeps the serial path (tested)` → accepted counts as finished so --max isn't exceeded; a pilot raise keeps the lane, never ends the run [tree c05027bf3cea] (2026-11-25T18:13:37Z)
- (audit adversary) `self: serve._integrate routes to pilotsig._verb when the pilot is on; outcomes accepted/changes/exception/absent each mapped; exceptions keep the lane; pilot off keeps the serial path (tested)` → why text is untrusted child output, collapsed to one line and cut to 200 chars [tree c05027bf3cea] (2026-11-25T18:13:37Z)
- (audit intent) `self: serve._integrate routes to pilotsig._verb when the pilot is on; outcomes mapped; exceptions keep the lane; pilot off keeps the serial path (tested)` → the run's finished lanes now reach review and the land train; proven red->green [tree c05027bf3cea] (2026-11-25T18:13:59Z)
- (audit edge) `self: serve._integrate routes to pilotsig._verb when the pilot is on; outcomes mapped; exceptions keep the lane; pilot off keeps the serial path (tested)` → accepted counts as finished so --max isn't exceeded; a pilot raise keeps the lane, never ends the run [tree c05027bf3cea] (2026-11-25T18:13:59Z)
- (audit adversary) `self: serve._integrate routes to pilotsig._verb when the pilot is on; outcomes mapped; exceptions keep the lane; pilot off keeps the serial path (tested)` → why text is untrusted child output, collapsed to one line and cut to 200 chars [tree c05027bf3cea] (2026-11-25T18:13:59Z)
## Log
- 2026-11-25T17:51:32Z created
- 2026-11-25T17:53:23Z focused
- 2026-11-25T17:53:23Z predicted from its closes: 27 min, 1 attempt(s)
- 2026-11-25T18:14:03Z affected tests waived: affected set ran at 12:00 (3770 tests): reds are pre-existing trunk reds in files this task doesn't touch, captured as T-6482; test_parallel green
- 2026-11-25T18:14:07Z done
- 2026-11-25T18:14:15Z committed 63a21105d (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6442 [FEATURE M, done, 1 steps] Sampo run resumes a lane it kept with work (worker timeout or stall) once in the same… — lesson: a kept lane must carry its path on the…
- T-5706 [FEATURE M, done, 5 steps] Lane pilot: headless review of a returned lane, record clean lenses, accept — lesson: a reviewer's verdict gates the accept only when i…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Why not caught
no test or watch asserted that sampo run lands what it finishes: T-5968 added the review hold to serve's merge path and its tests stamped a review, so the runner's real path was never exercised; follow-up: a run end-to-end test whose lane must land, and a landed/finished ratio alarm
## Lessons
- a run that finishes lanes must hand them to the reviewed land path; measure landed, not finished
## Files touched
- plugin/tests/test_parallel.py
- plugin/lib/sampo/serve.py
- CHANGELOG.md
