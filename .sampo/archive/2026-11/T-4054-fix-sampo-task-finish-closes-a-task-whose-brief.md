---
id: T-4054
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_execution.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T08:41:35Z
updated: 2026-11-09T16:43:37Z
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-09T08:47:14Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_execution.py, CHANGELOG.md]
verified: strong
unproven: [meaning]
lane_stop: merged 2026-11-09T16:41:20Z
lane_verified: 1a94220064472ddd3995e54fc83ff1b09599b2ef
---
# FIX: sampo task finish closes a task whose brief has no CHANGELOG line in its Close…
## Raw request
> FIX: sampo task finish closes a task whose brief has no CHANGELOG line in its Close fields and writes none, then the land refuses that task's close ('no CHANGELOG line in its Close fields'); T-4037, T-4045 and T-4051 each needed the fields added by hand afterwards. finish should take the line itself (--changelog TEXT, like --lesson) and refuse a lane close without one, the same check train._close_gaps makes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task finish --changelog LINE writes that CHANGELOG line (as the Close fields' CHANGELOG would); a close in the task's own lane with no CHANGELOG line in either is refused before anything runs, naming --changelog — verify with `python3 plugin/tests/run.py test_execution`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_execution.BoardClose, then --changelog in finish's parser and the lane refusal in _task_finish (stacked on T-4049's lane detection)
## Resume here
## Docs impact
finish's --changelog help; the rules' finish line is unchanged (the refusal names the flag)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_execution` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ResumeCheck 0s; cpu 1.8 s); 22 more green in the cache / OK [ran] [tree 6cc5549a9bb0] [world 3c28630d6b] (2026-11-09T08:48:24Z)
- (ac 1) `python3 plugin/tests/run.py test_execution` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 23 more green in the cache / OK [ran] [tree 6cc5549a9bb0] [world 3c28630d6b] (2026-11-09T08:48:26Z)
- `python3 plugin/tests/run.py test_execution` → ✗ exit 1 · Ran 23 tests in 8.1s (7 jobs, 16 at a time; slowest: BoardClose 4s, Scaffold 1s, PlanCheck 0s; cpu 9.7 s) / FAILED (1 classes: test_execution.BoardClose) (start tree + this task's tests) [ran] [tree 6cc5549a9bb0] [world 3c28630d6b] (2026-11-09T08:48:37Z)
- `python3 plugin/tests/run.py test_execution` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ResumeCheck 0s; cpu 1.8 s); 22 more green in the cache / OK [ran] [tree 6cc5549a9bb0] [world 3c28630d6b] (2026-11-09T08:48:37Z)
- (ac 1) `python3 plugin/tests/run.py test_execution` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T08:48:37Z [ran] [tree 6cc5549a9bb0] [world 3c28630d6b] (2026-11-09T08:48:39Z)
- (audit intent) `self: read the diff (stacked on T-4049): _task_finish reads the lane once (HEAD is the task's lane_branch or foreman/<id>); --changelog overrides the Close fields' CHANGELOG before anything runs; in the task's own lane a close with no CHANGELOG line in either is refused with a PolicyError that names --changelog, before any run, audit or status change; off the lane nothing is refused and nothing new is committed; _changelog_line still validates the line through lanes.close_line (one line, no URL, ends with the task's id). Tests: T-4049's lane close passes --changelog; the new test sees the refusal (status not done), then the line under Unreleased and a clean tree` → a lane close can no longer reach the land without the CHANGELOG line the land requires [tree 6cc5549a9bb0] (2026-11-09T08:48:39Z)
- (audit edge) `self: read the diff (stacked on T-4049): _task_finish reads the lane once (HEAD is the task's lane_branch or foreman/<id>); --changelog overrides the Close fields' CHANGELOG before anything runs; in the task's own lane a close with no CHANGELOG line in either is refused with a PolicyError that names --changelog, before any run, audit or status change; off the lane nothing is refused and nothing new is committed; _changelog_line still validates the line through lanes.close_line (one line, no URL, ends with the task's id). Tests: T-4049's lane close passes --changelog; the new test sees the refusal (status not done), then the line under Unreleased and a clean tree` → an explicit --commit in the lane still needs the line, a done task's commit retry in its lane is refused without one (pass --changelog), a project without CHANGELOG.md or Unreleased skips the write as before, a line naming another task is dropped by close_line [tree 6cc5549a9bb0] (2026-11-09T08:48:39Z)
- (audit self) `self: read the diff (stacked on T-4049): _task_finish reads the lane once (HEAD is the task's lane_branch or foreman/<id>); --changelog overrides the Close fields' CHANGELOG before anything runs; in the task's own lane a close with no CHANGELOG line in either is refused with a PolicyError that names --changelog, before any run, audit or status change; off the lane nothing is refused and nothing new is committed; _changelog_line still validates the line through lanes.close_line (one line, no URL, ends with the task's id). Tests: T-4049's lane close passes --changelog; the new test sees the refusal (status not done), then the line under Unreleased and a clean tree` → no findings [tree 6cc5549a9bb0] (2026-11-09T08:48:39Z)
- (step 1) `python3 plugin/tests/run.py test_execution test_lanes test_parallel` → exit 0 · Ran 89 tests in 13.6s (88 jobs, 16 at a time; slowest: Parallel.test_a_usage_limit_stops_new_lanes 5s, Land 4s, Parallel.test_tasks_that_could_collide_run_one_at_a_time 4s; cpu 60.6 s); 197 more green [ran] [tree b82ccfdcce71] [world 3c28630d6b] (2026-11-09T09:03:36Z)
- (ac 1) `python3 plugin/tests/run.py test_execution test_lanes test_parallel` → exit 0 · Ran 44 tests in 6.8s (43 jobs, 16 at a time; slowest: Land 3s, Scaffold 1s, PostMergeVerify.test_the_real_detached_runner_verifies_a_landed_merge 1s; cpu 17.9 s); 242 more green in the cache / OK [ran] [tree b82ccfdcce71] [world 3c28630d6b] (2026-11-09T09:03:43Z)
- `python3 plugin/tests/run.py test_execution test_lanes test_parallel` → ✗ exit 1 · Ran 267 tests in 28.6s (26 jobs, 16 at a time; slowest: LaneRecovery 24s, Lanes 23s, Parallel 21s; cpu 94.1 s); 24 more green in the cache / FAILED (1 classes: test_execution.BoardClose) (start tree + this task's tests) [ran] [tree b82ccfdcce71] [world 3c28630d6b] (2026-11-09T09:04:19Z)
- `python3 plugin/tests/run.py test_execution test_lanes test_parallel` → exit 0 · Ran 12 tests in 6.5s (7 jobs, 16 at a time; slowest: Land 3s, ProbeProvisional 3s, CaptureAndIntake 0s; cpu 9.5 s); 274 more green in the cache / OK [ran] [tree b82ccfdcce71] [world 3c28630d6b] (2026-11-09T09:04:19Z)
- (audit intent) `self: read the diff (stacked on T-4049): _task_finish reads the lane once (HEAD is the task's lane_branch or foreman/<id>); --changelog overrides the Close fields' CHANGELOG before anything runs; in the task's own lane a close with no CHANGELOG line in either is refused with a PolicyError that names --changelog, before any run, audit or status change; off the lane nothing is refused and nothing new is committed; _changelog_line still validates the line through lanes.close_line (one line, no URL, ends with the task's id). Tests: T-4049's lane close passes --changelog; the new test sees the refusal (status not done), then the line under Unreleased and a clean tree. After the first close was refused: the refusal applies only when the project's CHANGELOG.md has '## Unreleased' (_keeps_changelog), so lanes in projects that keep no changelog close as before` → a lane close can no longer reach the land without the CHANGELOG line the land requires [tree b82ccfdcce71] (2026-11-09T09:04:22Z)
- (audit edge) `self: read the diff (stacked on T-4049): _task_finish reads the lane once (HEAD is the task's lane_branch or foreman/<id>); --changelog overrides the Close fields' CHANGELOG before anything runs; in the task's own lane a close with no CHANGELOG line in either is refused with a PolicyError that names --changelog, before any run, audit or status change; off the lane nothing is refused and nothing new is committed; _changelog_line still validates the line through lanes.close_line (one line, no URL, ends with the task's id). Tests: T-4049's lane close passes --changelog; the new test sees the refusal (status not done), then the line under Unreleased and a clean tree. After the first close was refused: the refusal applies only when the project's CHANGELOG.md has '## Unreleased' (_keeps_changelog), so lanes in projects that keep no changelog close as before` → an explicit --commit in the lane still needs the line, a done task's commit retry in its lane is refused without one (pass --changelog), a project without CHANGELOG.md or Unreleased skips the write as before, a line naming another task is dropped by close_line [tree b82ccfdcce71] (2026-11-09T09:04:22Z)
- (audit self) `self: read the diff (stacked on T-4049): _task_finish reads the lane once (HEAD is the task's lane_branch or foreman/<id>); --changelog overrides the Close fields' CHANGELOG before anything runs; in the task's own lane a close with no CHANGELOG line in either is refused with a PolicyError that names --changelog, before any run, audit or status change; off the lane nothing is refused and nothing new is committed; _changelog_line still validates the line through lanes.close_line (one line, no URL, ends with the task's id). Tests: T-4049's lane close passes --changelog; the new test sees the refusal (status not done), then the line under Unreleased and a clean tree. After the first close was refused: the refusal applies only when the project's CHANGELOG.md has '## Unreleased' (_keeps_changelog), so lanes in projects that keep no changelog close as before` → no findings [tree b82ccfdcce71] (2026-11-09T09:04:22Z)
## Log
- 2026-11-09T08:41:35Z created
- 2026-11-09T08:47:08Z planned: it has criteria and steps
- 2026-11-09T08:47:08Z set status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_execution.py', 'CHANGELOG.md']
- 2026-11-09T08:47:09Z lane: ~/.claude/foreman.lanes/T-4054 on foreman/T-4054
- 2026-11-09T08:47:14Z focused
- 2026-11-09T08:47:14Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-09T09:03:21Z steer: first close refused (test_lanes, test_parallel close lanes in projects without a CHANGELOG): the refusal now applies only when the project's CHANGELOG.md has '## Unreleased', where _changelog_line would write
- 2026-11-09T09:09:28Z done
- 2026-11-09T09:09:32Z committed 0d521e29a (1 file)
- 2026-11-09T16:41:20Z merged foreman/T-4054 in merge train
- 2026-11-09T16:41:25Z lane removed: ~/.claude/foreman.lanes/T-4054
- 2026-11-09T16:43:37Z verified: the full suite is green on afc6581d4, which contains 1a9422006
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3500 [FEATURE M, done, 4 steps] Sampo lands its own lanes: the builder's return records the changelog line, lesson and numbers, and sampo lane land trains, closes, par…
- T-3973 [FIX M, done, 3 steps] sampo lane land restarts itself on new code at a train boundary: a land outlives the trains that merge changes to Sampo's own modules (trai…
- T-3969 [FIX S, active, 5 steps] The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Close fields
CHANGELOG: `sampo task finish --changelog LINE` writes the task's CHANGELOG line; a close in the task's own lane without one (here or in its Close fields) is refused before anything runs, since the land would refuse it later (T-4054)
TITLE: a lane close takes its CHANGELOG line or is refused (T-4054)
LESSON: when a later stage refuses on a missing input, the earlier stage that could still take it must ask for it
NUMBERS: three closes on 2026-11-09 (T-4037, T-4045, T-4051) needed their fields added by hand; none now
DOCS: finish's --changelog help; the rules' finish line is unchanged (the refusal names the flag)
## Measurements
three closes on 2026-11-09 (T-4037, T-4045, T-4051) needed their fields added by hand; none now
## Lessons
- when a later stage refuses on a missing input, the earlier stage that could still take it must ask for it
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/tests/test_execution.py
