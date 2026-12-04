---
id: T-5949
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: [T-5947]
source: discovered
created: 2026-11-22T19:36:18Z
updated: 2026-11-26T00:13:31Z
asked: derived
builder_model: local
builder_local: jarvis
base: 953bbaf407fc21d5517fe9e6d667b91e9fee2340
base_tree: 6d1802157e24683022a551e77d5349ae8d90cdb5
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-22T19:41:36Z
plan0_scope: []
builder_returned: 2026-11-22T19:56:50Z
pilot_for: 2026-11-22T19:56:50Z
lane_stop: merged 2026-11-22T20:07:45Z
review_tree: b5512625a25b
reviewed_tip: 43c76a6ed12aac53f5c258828b706032aa175edb
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard_hardening.py; hook, guard, schema or migration path: plugin/tests/test_guard_hardening.py
verified: strong
unproven: [perf-typed]
---
# Hook notes name at most 3 unverified merges, then a count: the list grew to 50+ tasks on every prompt
## Raw request
> Hook notes name at most 3 unverified merges, then a count: the list grew to 50+ tasks on every prompt
## Interpretation
Part of T-5947 (the user: 'super improve the cost effeciency and token spend of subagents and yourself'). lanes.pm_stuck_line joins every landed merge still unverified after 30 min into the 'Next:' hook note; on 2026-11-22 it listed 50+ task ids with shas, over 1,000 characters, in every UserPromptSubmit and SessionStart note of every session. Reading 1 (chosen): name the oldest 3 and the count, with the one verb. Reading 2: drop the line; ruled out because a stuck verify must stay visible.
## Assumptions (confidence)
## Acceptance criteria
- [x] with 50 stuck records the note names the 3 oldest (task and sha), says how many more, and keeps 'fm lane verify'; with 3 or fewer it lists them as today; the red/conflict part is capped the same way — verify with `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first in test_pm_settle: 50 pending records give a note under 300 characters naming the 3 oldest and '47 more'; 2 records read as today; 12 red records cap at 3 with their verbs; then cap both lists in pm_stuck_line
## Resume here
## Docs impact
none: local run, no document changed; the review checks
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap` → ✗ exit 1 · run.py: no test matches test_pm_settle with -k StuckLineCap [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:41:50Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap` → ✗ exit 1 · Ran 4 tests in 25.5s (1 jobs, 16 at a time; slowest: StuckLineCap 4s; cpu 3.9 s; waited 20 s of 25 s wall for a slot (79%), 20 s summed over jobs) / FAILED (1 classes: test_pm_settle.StuckLineCap) [ran] [tree 5de65f156ad3] [world c30dcdb9a4] (2026-11-22T19:47:20Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap` → ✗ exit 1 · Ran 4 tests in 61.4s (1 jobs, 16 at a time; slowest: StuckLineCap 14s; cpu 4.3 s; waited 40 s of 61 s wall for a slot (65%), 40 s summed over jobs) / FAILED (1 classes: test_pm_settle.StuckLineCap) [ran] [tree f37bee642e03] [world c30dcdb9a4] (2026-11-22T19:55:39Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap` → exit 0 · Ran 4 tests in 23.4s (1 jobs, 16 at a time; slowest: StuckLineCap 3s; cpu 3.0 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree b5512625a25b] [world c30dcdb9a4] (2026-11-22T19:56:25Z)
- (step 1) `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap` → exit 0 · Ran 4 tests in 23.4s (1 jobs, 16 at a time; slowest: StuckLineCap 3s; cpu 3.0 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree b5512625a25b] [world c30dcdb9a4] (2026-11-22T19:56:25Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap` → exit 0 · Ran 4 tests in 23.6s (1 jobs, 16 at a time; slowest: StuckLineCap 3s; cpu 3.2 s; waited 20 s of 24 s wall for a slot (85%), 20 s summed over jobs) / OK [ran] [tree b5512625a25b] [world c30dcdb9a4] (2026-11-22T19:56:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b5512625a25b] (2026-11-25T23:59:38Z)
- (ac 1) `python3 plugin/tests/run.py test_pm_settle -k StuckLineCap` → exit 0 · Ran 4 tests in 4.2s (4 jobs, 16 at a time; slowest: StuckLineCap.test_50_pending_records_name_the_3_oldest_and_the_count 3s, StuckLineCap.test_12_red_records_cap_at_3_with_their_verbs 1s, StuckLineCap.test_conflict_and_red_records_are_capped_together 1s; cpu 5.0 s) / OK [ran] [tree 841871f7a02d] [world c30dcdb9a4] (2026-11-26T00:13:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43c76a6ed)` → as recorded before the merge, after lane tip 43c76a6ed [tree 841871f7a02d] (2026-11-26T00:13:07Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43c76a6ed)` → as recorded before the merge, after lane tip 43c76a6ed [tree 841871f7a02d] (2026-11-26T00:13:07Z)
## Log
- 2026-11-22T19:36:18Z created
- 2026-11-22T19:37:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5949.builder.md
- 2026-11-22T19:41:28Z lane: ~/.claude/foreman.lanes/T-5949 on foreman/T-5949
- 2026-11-22T19:41:29Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-5949
- 2026-11-22T19:41:36Z focused
- 2026-11-22T19:41:36Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-22T19:56:50Z local builder returned: close fields from the commit: changelog, title, lesson, numbers, docs
- 2026-11-22T20:07:45Z merged foreman/T-5949 in merge train
- 2026-11-26T00:13:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T00:13:17Z done
- 2026-11-26T00:13:17Z land: close commit pending
- 2026-11-26T00:13:29Z committed e7d1adea8 (1 file)
- 2026-11-26T00:13:31Z land: close committed
- 2026-11-26T00:13:31Z lane removed: ~/.claude/foreman.lanes/T-5949
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5947 [PERFORMANCE L, planned, 4 steps] Cut the token spend of subagents and the lead: tokens per landed lane by role, then the cuts
- T-5950 [PERFORMANCE M, planned, 1 steps] sampo cost --per-lane: tokens per landed lane split lead, builder, reviewer, fixer, with a saved baseline
- T-5935 [PERFORMANCE M, active, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-sh…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
## Close fields
CHANGELOG: Hook notes name at most 3 unverified merges, then a count: the list grew to 50+ tasks on every promp (T-5949).
TITLE: Hook notes name at most 3 unverified merges, then a count: the list grew to 50+ tasks on every promp (T-5949)
LESSON: none: local run, not measured
NUMBERS: none: local run, not measured
DOCS: none: local run, no document changed; the review checks
## Measurements
none: local run, not measured
## Lessons
- none: local run, not measured
## Files touched
- plugin/tests/test_pm_settle.py
