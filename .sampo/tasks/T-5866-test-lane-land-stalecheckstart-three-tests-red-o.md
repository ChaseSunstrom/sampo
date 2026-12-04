---
id: T-5866
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T15:18:26Z
updated: 2026-11-26T23:10:36Z
asked: derived
builder_model: haiku
base: 66ec37838a5e53f1e01ecef7140cf6d570317061
base_tree: 60bddebcedd3d821ee64ffead931f43203697a09
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T15:19:35Z
plan0_scope: []
pilot_for: 2026-11-22T15:22:53Z
ptier: risky
ptier_why: sensitive: os.system(, sha1(, shell=True
lane_stop_tip: 55e80114d09f22bd552c9768ab7531d011a05175
recoveries: [red_after_merge@2026-11-22T18:59:17Z]
builder: 2026-11-22T18:59:18Z
builder_proc: archbox-hardened|pid:[4026531836]|1917135|243432
verified: strong
unproven: [docs]
---
# test_lane_land.StaleCheckStart: three tests red on trunk 5d98f2aaf: the land starts a real check instead of reading the stale one, so 'held: check red' and 'its FIX landed' never print
## Raw request
> test_lane_land.StaleCheckStart: three tests red on trunk 5d98f2aaf: the land starts a real check instead of reading the stale one, so 'held: check red' and 'its FIX landed' never print
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_lane_land -k StaleCheckStart green on trunk — verify with `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce on trunk, find the commit that changed the check start, fix code or fixture
## Resume here
## Docs impact
none: an internal variable rename, no behaviour or doc change
## Verification evidence
- `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → ✗ exit 1 · Ran 9 tests in 23.2s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they … StaleCheckStart.test_stale_lane_whose_check_start_raises_is_not_tried_again_on_every_poll 1s; cpu 12.1 s) / FAILED (3 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check) (start tree + this task's tests) [ran] [tree e18d398dc8bc] [world c30dcdb9a4] (2026-11-22T15:21:21Z)
- `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · Ran 9 tests in 6.1s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 4s, StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll 3s; cpu 9.8 s) / OK [ran] [tree e18d398dc8bc] [world c30dcdb9a4] (2026-11-22T15:21:21Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · Ran 9 tests in 4.9s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 2s, StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll 2s; cpu 8.6 s) / OK [ran] [tree e18d398dc8bc] [world c30dcdb9a4] (2026-11-22T15:22:40Z)
- (audit intent) `builder: test_lane_land -k StaleCheckStart 9 OK (3 red first, task prove red then green); test_lane_land 102 OK; test_left_out test_docs OK; EnvClassified OK` → pass: the land again waits on and reports the check it started for a stale lane; T-5793's new 'mine' set shadowed the closure's check-start set [tree e18d398dc8bc] (2026-11-22T15:23:31Z)
- (audit adversary) `read land(): hold() closure and the renamed set` → pass: three-line rename to 'trained'; no other reader of the old name [tree e18d398dc8bc] (2026-11-22T15:23:31Z)
- (audit edge) `checked halt and stop paths` → pass: test_lane_land covers T-5793's halt/stop paths, all green [tree e18d398dc8bc] (2026-11-22T15:23:31Z)
- (audit operator) `checked cost` → pass: rename only [tree e18d398dc8bc] (2026-11-22T15:23:31Z)
- (audit maintainer) `read the two sets' uses` → pass: distinct names now; lesson recorded [tree e18d398dc8bc] (2026-11-22T15:23:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · Ran 9 tests in 8.2s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 3s, StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll 2s; cpu 13.5 s) / OK [ran] [tree d89e42194d3e] [world c30dcdb9a4] (2026-11-26T22:44:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · Ran 9 tests in 13.6s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 4s, StaleCheckStart.test_stale_lane_whose_check_start_raises_is_not_tried_again_on_every_poll 3s; cpu 11.3 s; waited 8 s of 14 s wall for a slot (60%), 37 s summed over jobs; left free slots to others: fair share 4 s of 14 s wall) / OK [ran] [tree f64cd95dc2ca] [world c30dcdb9a4] (2026-11-26T22:53:42Z)
- (audit adversary) `Closer read commit 55e80114d (train.py only, 3 lines: the merged-lane set renamed to 'trained' so the check-start set 'mine' is no longer rebound) and ran test_lane_land -k StaleCheckStart on HEAD: 9 tests OK.` → the change renames a local set and changes which set halt() trims; no new input, shell or exec path; the trimmed set is still only lanes this land merged. Held. [tree f64cd95dc2ca] (2026-11-26T22:53:42Z)
- (audit self) `Closer read commit 55e80114d (train.py only, 3 lines: the merged-lane set renamed to 'trained' so the check-start set 'mine' is no longer rebound) and ran test_lane_land -k StaleCheckStart on HEAD: 9 tests OK.` → no findings [tree f64cd95dc2ca] (2026-11-26T22:53:42Z)
- (audit adversary) `Closer read commit 55e80114d (train.py only, 3 lines: the merged-lane set renamed to 'trained' so the check-start set 'mine' is no longer rebound) and ran test_lane_land -k StaleCheckStart on HEAD: 9 tests OK.` → the change renames a local set and changes which set halt() trims; no new input, shell or exec path; the trimmed set is still only lanes this land merged. Held. [tree e2643ffd511d] (2026-11-26T23:10:13Z)
- (audit self) `Closer read commit 55e80114d (train.py only, 3 lines: the merged-lane set renamed to 'trained' so the check-start set 'mine' is no longer rebound) and ran test_lane_land -k StaleCheckStart on HEAD: 9 tests OK.` → no findings [tree e2643ffd511d] (2026-11-26T23:10:13Z)
## Log
- 2026-11-22T15:18:26Z created
- 2026-11-22T15:19:14Z set priority=urgent
- 2026-11-22T15:19:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5866.builder.md
- 2026-11-22T15:19:35Z focused
- 2026-11-22T15:19:35Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T15:22:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T16:05:31Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:33Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:59:17Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8f5b28072979e92f removed, work kept on worktree-agent-a8f5b28072979e92f — recovery 1 of 2: red after merge
- 2026-11-22T18:59:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5866.builder.md
- 2026-11-26T23:10:24Z done
- 2026-11-26T23:10:36Z committed 70a1eca77 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5518 [FIX M, done, 3 steps] FIX: one red behind-verify whose automatic revert conflicted stopped every land for… — lesson: A gate that blocks all work must be able to …
- decision 2026-11-18: [costly] [confidence: 75%] [revisit: after 2026-11-19] Train 3 takes 41 lanes with T-4976 (CI red on main) first; T-4938, T-3365, T-3010, T-4968 go …
## Close fields
CHANGELOG: The land again waits on and reports the check it started for a stale lane ("held: check red", "its FIX landed"): T-5793's new set of merged lanes reused the name of the check-start set inside the land and emptied it (T-5866).
TITLE: Land: T-5793's merged-lane set no longer shadows the check-start set (T-5866)
LESSON: A new local in a long function must not reuse a name an inner closure already reads: the closure binds late, so the rebinding silently changes what the earlier code means. Grep the function for the name before adding it.
NUMBERS: StaleCheckStart: 3 red of 9 → 0 red of 9 (python3 plugin/tests/run.py test_lane_land -k StaleCheckStart)
DOCS: none: an internal variable rename, no behaviour or doc change
WHY-NOT-CAUGHT: The T-5793 lane ran its own tests and did not run `test_lane_land -k StaleCheckStart`, whose tests pin the closure that broke. No gate catches a rebound name inside a function.
## Measurements
StaleCheckStart: 3 red of 9 → 0 red of 9 (python3 plugin/tests/run.py test_lane_land -k StaleCheckStart)
## Why not caught
The T-5793 lane ran its own tests and did not run `test_lane_land -k StaleCheckStart`, whose tests pin the closure that broke. No gate catches a rebound name inside a function.
## Lessons
- A new local in a long function must not reuse a name an inner closure already reads: the closure binds late, so the rebinding silently changes what the earlier code means. Grep the function for the name before adding it.
## Files touched
- research/kith-cost-postmortem.md
