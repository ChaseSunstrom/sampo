---
id: T-5915
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:57:20Z
updated: 2026-11-26T00:12:44Z
asked: derived
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-22T18:07:01Z
plan0_scope: []
builder_returned: 2026-11-22T18:07:56Z
pilot_for: 2026-11-22T18:07:56Z
lane_stop: merged 2026-11-22T19:08:28Z
review_tree: 44f9a9657934
reviewed_tip: 7aa686202a7cffe81a95ab173d89607ce997d028
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/session.py, plugin/tests/killguard.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/killguard.py, plugin/tests/test_guard_sampo.py, 1 left out
verified: strong
---
# test_release.PushHold red on trunk: big.py task_close runs land_holds without recording what it landed
## Raw request
> test_release.PushHold red on trunk: big.py task_close runs land_holds without recording what it landed
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] every landing path records what it landed, including big.py task_close — verify with `python3 plugin/tests/run.py test_release -k PushHold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Record the landing in big.py task_close the way the other paths do; test green
## Resume here
## Docs impact
none: comment only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 11 tests in 9.5s (11 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 8s, PushHold.test_every_push_path_is_held_or_exempt 6s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s; cpu 18.2 s; waited 6 s of 9 s wall for a slot (62%), 23 s summed over jobs) / OK [ran] [tree 44f9a9657934] [world c30dcdb9a4] (2026-11-22T18:07:47Z)
- `python3 plugin/tests/run.py test_release -k PushHold` → ✗ exit 1 · Ran 11 tests in 27.7s (1 jobs, 16 at a time; slowest: PushHold 21s; cpu 21.1 s) / FAILED (1 classes: test_release.PushHold) (start tree + this task's tests) [ran] [tree 44f9a9657934] [world c30dcdb9a4] (2026-11-22T18:33:04Z)
- `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 11 tests in 10.6s (11 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 8s, PushHold.test_every_push_path_is_held_or_exempt 6s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s; cpu 18.3 s; waited 8 s of 11 s wall for a slot (80%), 50 s summed over jobs) / OK [ran] [tree 44f9a9657934] [world c30dcdb9a4] (2026-11-22T18:33:04Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 44f9a9657934] (2026-11-25T23:58:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 44f9a9657934] (2026-11-25T23:58:59Z)
- (ac 1) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 28 tests in 10.7s (21 jobs, 16 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 9s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHoldTiming 5s; cpu 28.3 s) / OK [ran] [tree 70942b2d7658] [world c30dcdb9a4] (2026-11-26T00:12:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7aa686202)` → as recorded before the merge, after lane tip 7aa686202 [tree 70942b2d7658] (2026-11-26T00:12:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7aa686202)` → as recorded before the merge, after lane tip 7aa686202 [tree 70942b2d7658] (2026-11-26T00:12:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7aa686202)` → as recorded before the merge, after lane tip 7aa686202 [tree 70942b2d7658] (2026-11-26T00:12:16Z)
## Log
- 2026-11-22T17:57:20Z created
- 2026-11-22T18:06:44Z set priority=urgent
- 2026-11-22T18:06:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5915.builder.md
- 2026-11-22T18:07:01Z focused
- 2026-11-22T18:07:01Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-22T18:07:57Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T19:08:28Z merged worktree-agent-ac646e7feb06d8b7c in merge train
- 2026-11-26T00:12:28Z done
- 2026-11-26T00:12:28Z land: close commit pending
- 2026-11-26T00:12:43Z committed 5a788eda8 (1 file)
- 2026-11-26T00:12:44Z land: close committed
- 2026-11-26T00:12:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac646e7feb06d8b7c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-4805 [SECURITY M, done, 3 steps] SECURITY: release _push, ship and the genesis publish (rune.py ~1708) run only the… — lesson: a gate that skips what a recorded path l…
- T-5242 [FEATURE M, planned, 2 steps] A GIANT wave names each milestone by what it needs next
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: The every-landing-records scan accepts big.py task_close, whose landing _record logs, so test_release.PushHold is green on trunk again (T-5915).
TITLE: big close marks its landing as recorded by _record (T-5915)
LESSON: a scan of one function body misses a record made by its helper: mark the hand-off where the scan looks.
NUMBERS: none: test fix
DOCS: none: comment only
WHY-NOT-CAUGHT: the big close landed without running test_release PushHold.
LENSES: cost: none (a comment); error: n/a, no runtime change; races: none; test: test_release.PushHold.test_every_landing_path_records_what_it_landed; input: none
## Measurements
none: test fix
## Why not caught
the big close landed without running test_release PushHold.
## Lessons
- a scan of one function body misses a record made by its helper: mark the hand-off where the scan looks.
