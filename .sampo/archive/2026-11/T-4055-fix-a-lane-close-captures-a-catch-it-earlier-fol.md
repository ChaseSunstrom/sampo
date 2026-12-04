---
id: T-4055
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_diagnosis.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T09:03:58Z
updated: 2026-11-09T16:43:37Z
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-09T09:08:12Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_diagnosis.py, CHANGELOG.md]
verified: strong
unproven: [meaning]
lane_stop: merged 2026-11-09T16:41:20Z
lane_verified: e110d139af56131e35f7b4b2485657421fbd8a0f
---
# FIX: a lane close captures a 'Catch it earlier' follow-up even when the task added the…
## Raw request
> FIX: a lane close captures a 'Catch it earlier' follow-up even when the task added the catching test: T-1009's check reads only c.task_touches (Edit-tool records), so tests written by script or merged into the lane don't count; T-4050, T-4052, T-4053 were captured and then dropped as covered. Read the task's changed files (_task_files, the base diff) instead
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a close whose task changed a test file, by any route (Edit, a script, a commit or a merge into its lane), captures no 'Catch it earlier' follow-up and names the test — verify with `python3 plugin/tests/run.py test_diagnosis`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_diagnosis beside T-1009's, then the caught check reads _task_files (the base diff) as well as task_touches
## Resume here
## Docs impact
none: the close's follow-up rule is unchanged, only what it reads
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 15 more green in the cache / OK [ran] [tree 74958e39e406] [world 3c28630d6b] (2026-11-09T09:09:25Z)
- (ac 1) `python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: Prove 0s; cpu 2.6 s); 13 more green in the cache / OK [ran] [tree 74958e39e406] [world 3c28630d6b] (2026-11-09T09:09:28Z)
- `python3 plugin/tests/run.py test_diagnosis` → ✗ exit 1 · Ran 6 tests in 5.5s (3 jobs, 16 at a time; slowest: WhyNotCaught 1s, Prove 1s, Ladder 0s; cpu 5.9 s); 9 more green in the cache / FAILED (1 classes: test_diagnosis.WhyNotCaught) (start tree + this task's tests) [ran] [tree 74958e39e406] [world 3c28630d6b] (2026-11-09T09:09:37Z)
- `python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Bisect 0s; cpu 2.2 s); 14 more green in the cache / OK [ran] [tree 74958e39e406] [world 3c28630d6b] (2026-11-09T09:09:37Z)
- (ac 1) `python3 plugin/tests/run.py test_diagnosis` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T09:09:37Z [ran] [tree 74958e39e406] [world 3c28630d6b] (2026-11-09T09:09:39Z)
- (audit intent) `self: read the diff: the T-1009 check that skips the 'Catch it earlier' capture now looks for a test file in _task_files(p, b)[0], the task's edit records plus everything changed since its base (a merged lane: its own commits), with other tasks' edits left out, instead of task_touches alone; the brief is reread after the close; the pick is sorted so the named test is stable. T-1009's test (an edit record only) still passes; the new test commits tests/test_y.py with no record and sees no follow-up and the test named` → closes that added their catching test by script or merge stop filing follow-ups that are dropped as covered [tree 74958e39e406] (2026-11-09T09:09:39Z)
- (audit edge) `self: read the diff: the T-1009 check that skips the 'Catch it earlier' capture now looks for a test file in _task_files(p, b)[0], the task's edit records plus everything changed since its base (a merged lane: its own commits), with other tasks' edits left out, instead of task_touches alone; the brief is reread after the close; the pick is sorted so the named test is stable. T-1009's test (an edit record only) still passes; the new test commits tests/test_y.py with no record and sees no follow-up and the test named` → a lane that merged build before its close may count a test another lane wrote without an edit record (no follow-up then, the over-capture traded for a rare under-capture); no base on record falls back to the edit records; a why of none/new/n-a is still skipped first [tree 74958e39e406] (2026-11-09T09:09:39Z)
- (audit self) `self: read the diff: the T-1009 check that skips the 'Catch it earlier' capture now looks for a test file in _task_files(p, b)[0], the task's edit records plus everything changed since its base (a merged lane: its own commits), with other tasks' edits left out, instead of task_touches alone; the brief is reread after the close; the pick is sorted so the named test is stable. T-1009's test (an edit record only) still passes; the new test commits tests/test_y.py with no record and sees no follow-up and the test named` → no findings [tree 74958e39e406] (2026-11-09T09:09:39Z)
- (step 1) `python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 15 more green in the cache / OK [ran] [tree 15c0310607d4] [world 3c28630d6b] (2026-11-09T09:22:46Z)
- (ac 1) `python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 15 more green in the cache / OK [ran] [tree 15c0310607d4] [world 3c28630d6b] (2026-11-09T09:22:51Z)
- `python3 plugin/tests/run.py test_diagnosis` → ✗ exit 1 · Ran 12 tests in 55.2s (6 jobs, 16 at a time; slowest: WhyNotCaught 4s, NewWork 2s, Refuted 2s; cpu 13.2 s); 3 more green in the cache / FAILED (1 classes: test_diagnosis.WhyNotCaught) (start tree + this task's tests) [ran] [tree 15c0310607d4] [world 3c28630d6b] (2026-11-09T09:23:51Z)
- `python3 plugin/tests/run.py test_diagnosis` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 1.9 s); 15 more green in the cache / OK [ran] [tree 15c0310607d4] [world 3c28630d6b] (2026-11-09T09:23:51Z)
- (audit intent) `self: read the diff: the T-1009 check that skips the 'Catch it earlier' capture now looks for a test file in _task_files(p, b)[0], the task's edit records plus everything changed since its base (a merged lane: its own commits), with other tasks' edits left out, instead of task_touches alone; the brief is reread after the close; the pick is sorted so the named test is stable. T-1009's test (an edit record only) still passes; the new test commits tests/test_y.py with no record and sees no follow-up and the test named` → closes that added their catching test by script or merge stop filing follow-ups that are dropped as covered [tree 15c0310607d4] (2026-11-09T09:23:54Z)
- (audit edge) `self: read the diff: the T-1009 check that skips the 'Catch it earlier' capture now looks for a test file in _task_files(p, b)[0], the task's edit records plus everything changed since its base (a merged lane: its own commits), with other tasks' edits left out, instead of task_touches alone; the brief is reread after the close; the pick is sorted so the named test is stable. T-1009's test (an edit record only) still passes; the new test commits tests/test_y.py with no record and sees no follow-up and the test named` → a lane that merged build before its close may count a test another lane wrote without an edit record (no follow-up then, the over-capture traded for a rare under-capture); no base on record falls back to the edit records; a why of none/new/n-a is still skipped first [tree 15c0310607d4] (2026-11-09T09:23:54Z)
- (audit self) `self: read the diff: the T-1009 check that skips the 'Catch it earlier' capture now looks for a test file in _task_files(p, b)[0], the task's edit records plus everything changed since its base (a merged lane: its own commits), with other tasks' edits left out, instead of task_touches alone; the brief is reread after the close; the pick is sorted so the named test is stable. T-1009's test (an edit record only) still passes; the new test commits tests/test_y.py with no record and sees no follow-up and the test named` → no findings [tree 15c0310607d4] (2026-11-09T09:23:54Z)
## Log
- 2026-11-09T09:03:58Z created
- 2026-11-09T09:05:28Z planned: it has criteria and steps
- 2026-11-09T09:05:29Z set status=planned, scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_diagnosis.py', 'CHANGELOG.md']
- 2026-11-09T09:08:06Z lane: ~/.claude/foreman.lanes/T-4055 on foreman/T-4055
- 2026-11-09T09:08:12Z focused
- 2026-11-09T09:08:12Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-09T09:30:04Z done
- 2026-11-09T09:30:08Z committed 92109abf2 (1 file)
- 2026-11-09T16:41:20Z merged foreman/T-4055 in merge train
- 2026-11-09T16:41:26Z lane removed: ~/.claude/foreman.lanes/T-4055
- 2026-11-09T16:43:37Z verified: the full suite is green on afc6581d4, which contains e110d139a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3968 [FIX M, active, 3 steps] FIX: a merged lane's task closed from the main checkout is judged on the whole main diff…
- T-3128 [FEATURE S, done, 2 steps] Self-awareness part 3: at each task boundary, the predicted next asks no open task covers become captures, and a predicted capture the …
- T-3696 [PERFORMANCE S, done, 4 steps] Sampo check --affected in a lane diffs from the task's start commit (cli.affected:… — lesson: A test-selection base must follow whe…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar finished tasks took 2–4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_sca…
## Close fields
CHANGELOG: a close whose task added its catching test by any route (a script, a commit, a merge into its lane) no longer captures a 'Catch it earlier' follow-up that would only be dropped (T-4055)
TITLE: the catch counts however the test landed (T-4055)
LESSON: an edit record is one witness of a change; the diff is the change
NUMBERS: three follow-ups captured and dropped on 2026-11-09 (T-4050, T-4052, T-4053); none for the same closes now
DOCS: none: the close's follow-up rule is unchanged, only what it reads
## Measurements
three follow-ups captured and dropped on 2026-11-09 (T-4050, T-4052, T-4053); none for the same closes now
## Lessons
- an edit record is one witness of a change; the diff is the change
## Files touched
- plugin/lib/sampo/cli.py
- plugin/tests/test_diagnosis.py
