---
id: T-5984
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:07:56Z
updated: 2026-11-22T22:30:42Z
asked: derived
builder_model: sonnet
base: 45a591412bef61bb39f9992384e442d5f122be21
base_tree: cc0c79a47e0a45f711efd158383ed5824a607388
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T21:08:13Z
plan0_scope: []
pilot_for: 2026-11-22T21:19:42Z
review_tree: f563585a84c3
pilot_done_for: 2026-11-22T21:19:42Z
builder_returned: 2026-11-22T21:19:42Z
reviewed_tip: e9cc20352c76652b1609db543d0d7176e9b8db21
ptier: small
ptier_why: claimed S
accepted_at: 1795382410.7
pilot_tip: e9cc20352c76652b1609db543d0d7176e9b8db21
lane_stop: merged 2026-11-22T21:30:05Z
verified: strong
---
# Trunk red: test_lane_land -k stale fails twice after the 15:01 land (T-5561's tests against the holds another lane changed)
## Raw request
> Trunk red: test_lane_land -k stale fails twice after the 15:01 land (T-5561's tests against the holds another lane changed)
## Interpretation
After the 15:01 live land, python3 plugin/tests/run.py test_lane_land -k stale fails on trunk: one test expects a stale-tip lane to be retried but gets 'held: no passing affected check at its tip'; another expects 'its FIX landed: the close is queued again' but the land started a check instead. T-5561 merged with these as its criterion and its close refused. Each lane was green alone; the combination is red. Reading 1 (chosen): find which merged lane changed the hold or retry behaviour (git log on train.py/lanes.py since 14:51), decide which behaviour is intended from both tasks' criteria, and fix code or test so both tasks' criteria hold. Reading 2: revert T-5561; ruled out, it drops a feature for a test conflict.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_lane_land -k stale passes on trunk plus the fix, and the criterion tests of the lane the bisect names still pass — verify with `python3 plugin/tests/run.py test_lane_land -k stale`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: run the two tests at each first-parent merge since 14:51 (git bisect run) to name the lane, then reconcile. fails if: both behaviours are intended and conflict (then the newer task's criterion wins, logged). 2) Read the diffs without bisecting. fails if: slower to be sure. 3) Do less: none, trunk must be green. Choice 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] bisect the two tests over the 15:01 land's merges; reconcile; re-run both tasks' criteria
## Resume here
## Docs impact
none: no behaviour documented changes
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k stale 2>&1 | tail -60` → ✗ exit 1 · Ran 10 tests in 8.6s (10 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_the … ts_note_and_no_check_is_started 1s; cpu 11.3 s; left free slots to others: a priority run 2 s of 9 s wall) / FAILED (3 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check) [ran] [tree ad84b0c27744] [world c30dcdb9a4] (2026-11-22T21:08:28Z)
- `python3 plugin/tests/run.py test_lane_land -k stale` → ✗ exit 1 · Ran 10 tests in 11.5s (10 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_th … art.test_stale_lane_in_a_live_project_trains_at_once_with_its_note_and_no_check_is_started 1s; cpu 12.3 s) / FAILED (3 classes: test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) (start tree + this task's tests) [ran] [tree 9d8c35a10c18] [world c30dcdb9a4] (2026-11-22T21:13:02Z)
- `python3 plugin/tests/run.py test_lane_land -k stale` → exit 0 · Ran 10 tests in 12.0s (10 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 2s, StaleCheckStart.test_stale_lane_whose_check_start_raises_is_not_tried_again_on_every_poll 2s; cpu 9.6 s; waited 9 s of 12 s wall for a slot (75%), 34 s summed over jobs) / OK [ran] [tree 9d8c35a10c18] [world c30dcdb9a4] (2026-11-22T21:13:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k stale` → exit 0 · Ran 10 tests in 6.2s (10 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 2s, StaleCheckStart.test_stale_lane_whose_check_start_raises_is_not_tried_again_on_every_poll 2s; cpu 9.6 s) / OK [ran] [tree 9d8c35a10c18] [world c30dcdb9a4] (2026-11-22T21:13:11Z)
- (audit intent) `read the builder's reasoning on both fixes; ran test_lane_land -k stale in its lane (10 OK)` → met: the _land_trains closure rebind fixed (mine→trained), close fields follow T-5681/T-5854's newest intent via core.CLOSE_FIELD_AGENTS read by the hook and both tests [tree f563585a84c3] (2026-11-22T21:20:08Z)
- (audit edge) `builder: fixer/resolver fields never overwrite a builder's; scout/reviewer/Explore store nothing` → held: tested in test_close_fields_tail [tree f563585a84c3] (2026-11-22T21:20:09Z)
- (audit adversary) `agent_type matched by fullmatch against a fixed list` → held: no outside text reaches a path [tree f563585a84c3] (2026-11-22T21:20:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k stale` → exit 0 · Ran 10 tests in 6.0s (10 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 2s, StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll 2s; cpu 9.2 s) / OK [ran] [tree ae44133e94ac] [world c30dcdb9a4] (2026-11-22T21:30:18Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k stale` → exit 0 · Ran 10 tests in 6.0s (10 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 2s, StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll 2s; cpu 9.2 s) / OK [ran] [tree ae44133e94ac] [world c30dcdb9a4] (2026-11-22T21:30:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9cc20352)` → as recorded before the merge, after lane tip e9cc20352 [tree ae44133e94ac] (2026-11-22T21:30:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9cc20352)` → as recorded before the merge, after lane tip e9cc20352 [tree ae44133e94ac] (2026-11-22T21:30:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9cc20352)` → as recorded before the merge, after lane tip e9cc20352 [tree ae44133e94ac] (2026-11-22T21:30:18Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9cc20352)` → as recorded before the merge, after lane tip e9cc20352 [tree ae44133e94ac] (2026-11-22T21:30:18Z)
## Log
- 2026-11-22T21:07:56Z created
- 2026-11-22T21:08:00Z set priority=urgent
- 2026-11-22T21:08:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5984.builder.md
- 2026-11-22T21:08:13Z focused
- 2026-11-22T21:08:13Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T21:16:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T21:18:54Z lane pilot: pilot could not run: exit 1: sampo: T-5984: exception: tip moved during review (lane was at 80ca1306b1d7, now 80ca1306b1d7); nothing accepted, rerun the pilot
- 2026-11-22T21:19:42Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T21:21:36Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:30:05Z merged worktree-agent-ac4caa5e053b4e518 in merge train
- 2026-11-22T21:30:24Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:30:26Z done
- 2026-11-22T21:30:26Z land: close commit pending
- 2026-11-22T22:30:41Z committed f49f513fc (1 file)
- 2026-11-22T22:30:42Z land: close committed
- 2026-11-22T22:30:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac4caa5e053b4e518
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- research T-4286-review: Verdict** — changes needed. [stale: plugin/agents/fm-builder.md, plugin/lib/sampo/train.py changed since it was written]
- research T-4767-review: Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run. [stale: docs/map/files-lib-4.md, plu…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The land's merged-lane set no longer rebinds the check-start set, so a stale lane's check the land started is waited for again, and the CloseFields test follows the builder-only close-field recorder (T-5984).
TITLE: Land waits for the checks it started again; CloseFields test matches the builder-only recorder (T-5984)
LESSON: two lanes' names in one long function collide when each is green alone; a closure reads the last binding, so a new local in a function of 600 lines needs a grep for its name first.
NUMBERS: none: a repair of red tests
DOCS: none: no behaviour documented changes
WHY-NOT-CAUGHT: T-5793 and T-5561 were each green alone; no lint flags a closure variable rebound later in the same function.
LENSES: cost: no extra runtime; error: no new path, the wait loop fails closed as before; races: none, the same sets; test: test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train fails without the change; input: none
## Measurements
none: a repair of red tests
## Why not caught
T-5793 and T-5561 were each green alone; no lint flags a closure variable rebound later in the same function.
## Lessons
- two lanes' names in one long function collide when each is green alone; a closure reads the last binding, so a new local in a function of 600 lines needs a grep for its name first.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_close_fields_tail.py
