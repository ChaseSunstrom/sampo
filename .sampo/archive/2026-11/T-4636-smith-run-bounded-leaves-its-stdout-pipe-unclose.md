---
id: T-4636
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T10:59:23Z
updated: 2026-11-14T18:11:32Z
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-14T13:06:06Z
plan0_scope: []
builder_returned: 2026-11-14T13:19:46Z
lane_stop: merged 2026-11-14T17:33:48Z
verified: strong
unproven: [docs]
lane_verified: 56344d25972bcbbeaa44f6db389d9ec36cc8f5ea
---
# smith.run_bounded leaves its stdout pipe unclosed (a ResourceWarning on every call under…
## Raw request
> smith.run_bounded leaves its stdout pipe unclosed (a ResourceWarning on every call under test): close it
## Interpretation
Reading 1 (chosen): smith.run_bounded opens the command with stdout as a pipe and returns without closing that pipe object on every path, so each call leaves an open file until the collector runs: a ResourceWarning under -W error or -X dev, and, in a long fm code run with hundreds of commands, descriptors held longer than needed. Wanted: the pipe (and stdin where it was opened) is closed on every way out of run_bounded (normal end, timeout, an exception from a callback), after the reader has finished, and a test shows no ResourceWarning and no growth in open descriptors over many calls. Reading 2 (ruled out): silence the warning in tests; the descriptor is still held. Reading 3 (ruled out): rewrite run_bounded around subprocess.run; it loses the live line callbacks and the bounded memory.
## Assumptions (confidence)
## Acceptance criteria
- [x] run_bounded closes its pipes on the normal end, on a timeout and when a callback raises: no ResourceWarning with warnings as errors and no descriptor growth over 50 calls — verify with `python3 plugin/tests/run.py test_run_bounded_closes`
## Non-goals
No change to what run_bounded returns, to its kill or reap order, or to its callbacks.
## Approach (options → choice → why)
1) use what exists: run_bounded's own end-of-run block (the group kill and the reap), fmcore.pump which reads the pipe, the existing run_bounded tests (grep plugin/tests for run_bounded). Close p.stdout in the finally that already ends the run, after the pump thread is joined. Measure: tests in plugin/tests/test_run_bounded_closes.py: with warnings turned into errors a call raises no ResourceWarning (normal end, a timeout, a callback that raises); the count of entries in /proc/self/fd is the same after 50 calls as before. Likely outcome: no warning and a flat descriptor count; fails if: a leftover grandchild still holds the write end and the close blocks or the pump is still reading (then close only after the join with its existing bound). 2) wrap the Popen in a with block. Likely outcome: closed on every path; fails if: the with's exit waits for the process and defeats the timeout handling. 3) do less: close only on the normal path. Likely outcome: the common warning gone; fails if: timeouts, the path with the most leftover processes, still leak. Choice 1 (85%).
## Risks and rollback
Risk: closing while the pump thread still reads raises in that thread; the close comes after the join. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] reproduce the warning; failing tests in plugin/tests/test_run_bounded_closes.py; the close after the join; the existing run_bounded and keep-check tests green; map note in docs/map/files-lib-4.md
## Resume here
## Docs impact
docs/map/files-lib-4.md (a line for the run_bounded pipe close)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_bounded_closes` → ✗ exit 1 · Ran 8 tests in 22.0s (1 jobs, 8 at a time; slowest: Closes 10s; cpu 4.9 s) / FAILED (1 classes: test_run_bounded_closes.Closes) [ran] [tree e16cecdb5484] [world c30dcdb9a4] (2026-11-14T13:07:24Z)
- (ac 1) `python3 plugin/tests/run.py test_run_bounded_closes` → exit 0 · Ran 8 tests in 8.4s (8 jobs, 8 at a time; slowest: Closes.test_the_descriptor_count_is_flat_over_50_calls 4s, Closes.test_a_leftover_grandchild_holding_the_write_end_neither_blocks_nor_raises 2s, Closes.test_a_timeout_leaves_no_resource_warning 1s; cpu 5.7 s) / OK [ran] [tree 03dbe82cd1af] [world c30dcdb9a4] (2026-11-14T13:07:45Z)
- (step 1) `python3 plugin/tests/run.py test_run_bounded_closes` → exit 0 · Ran 8 tests in 8.4s (8 jobs, 8 at a time; slowest: Closes.test_the_descriptor_count_is_flat_over_50_calls 4s, Closes.test_a_leftover_grandchild_holding_the_write_end_neither_blocks_nor_raises 2s, Closes.test_a_timeout_leaves_no_resource_warning 1s; cpu 5.7 s) / OK [ran] [tree 03dbe82cd1af] [world c30dcdb9a4] (2026-11-14T13:07:45Z)
- `python3 plugin/tests/run.py test_run_bounded_closes` → ✗ exit 1 · Ran 8 tests in 14.9s (8 jobs, 8 at a time; slowest: Closes.test_the_descriptor_count_is_flat_over_50_calls 6s, Closes.test_a_leftover_grandchild_holdi … 7.4 s) / FAILED (6 classes: test_run_bounded_closes.Closes.test_a_timeout_leaves_no_resource_warning, test_run_bounded_closes.Closes.test_the_normal_end_leaves_no_resource_warning, test_run_bounded_closes.Closes.test_a_close_that_fails_never_reaches_the_caller, test_run_bounded_closes.Closes.test_a_command_that_never_reads_its_stdin_leaves_no_resource_warning, test_run_bounded_closes.Closes.test_stdin_text_leaves_no_resource_warning, +1 more) (start tree + this task's tests) [ran] [tree acd27a8bc536] [world c30dcdb9a4] (2026-11-14T13:14:47Z)
- `python3 plugin/tests/run.py test_run_bounded_closes` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 8 more green in the cache / OK [ran] [tree acd27a8bc536] [world c30dcdb9a4] (2026-11-14T13:14:47Z)
- (step 1) `python3 plugin/tests/run.py test_run_bounded_closes` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 8 more green in the cache / OK [ran] [tree acd27a8bc536] [world c30dcdb9a4] (2026-11-14T13:14:53Z)
- (audit self) `lane diff read from the main checkout: the reader thread closes p.stdout when its pump ends; after the bounded join the caller closes it only if the thread is dead; stdin closed in a finally; _close_quietly never raises or blocks; return values, kill and reap order and callbacks unchanged` → pass: proved red to green (5 of 8 fail with the ResourceWarning on the start tree) [tree 6e84c416fbd3] (2026-11-14T13:30:02Z)
- (audit intent) `asked: the pipes closed on the normal end, a timeout and a raising callback, with no warning; the descriptor count is kept as a regression guard although it was flat before too (said in the report)` → pass [tree 6e84c416fbd3] (2026-11-14T13:30:03Z)
- (audit edge) `a reader that outlives the join because a setsid grandchild holds the write end closes its pipe when that grandchild exits, never under a blocked reader (no descriptor reuse); on_spawn raising still leaves the child running, existing behaviour, noted` → pass [tree 6e84c416fbd3] (2026-11-14T13:30:03Z)
- (ac 1) `python3 plugin/tests/run.py test_run_bounded_closes` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 8 more green in the cache / OK [ran] [tree a160718bb605] [world c30dcdb9a4] (2026-11-14T17:36:29Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2410ed49c)` → as recorded before the merge, after lane tip 2410ed49c [tree a160718bb605] (2026-11-14T17:36:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2410ed49c)` → as recorded before the merge, after lane tip 2410ed49c [tree a160718bb605] (2026-11-14T17:36:29Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2410ed49c)` → as recorded before the merge, after lane tip 2410ed49c [tree a160718bb605] (2026-11-14T17:36:29Z)
## Log
- 2026-11-14T10:59:23Z created
- 2026-11-14T11:04:27Z planned: it has criteria and steps
- 2026-11-14T11:47:01Z criterion 2 removed: run_bounded closes its pipes on the normal end, on a timeout and when a callback raises: no ResourceWarning with warnings as errors and no descriptor growth over 50 calls — verify with `python3 plugin/tests/run.py test_run_bounded_closes`
- 2026-11-14T11:47:02Z step 2 removed: reproduce the warning; failing tests in plugin/tests/test_run_bounded_closes.py; the close after the join; the existing run_bounded and keep-check tests green; map note in docs/map/files-lib-4.md
- 2026-11-14T13:05:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4636.builder.md
- 2026-11-14T13:06:06Z focused
- 2026-11-14T13:06:06Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-14T13:19:47Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T17:33:48Z merged worktree-agent-aa86eb6cdccc95aec in merge train
- 2026-11-14T17:36:55Z done
- 2026-11-14T17:37:07Z committed 0540b6ced (1 file)
- 2026-11-14T17:37:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa86eb6cdccc95aec
- 2026-11-14T18:11:32Z verified: the full suite is green on 35dda7d2e, which contains 56344d259
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- research T-4295-review: Verdict:** changes needed [stale: docs/map/ops-3.md, plugin/lib/sampo/smith.py changed since it was written]
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: smith's run_bounded closes the stdout and stdin pipes it opens on every way out (normal end, timeout, a raising callback), so a call no longer leaves an open file and a ResourceWarning behind (T-4636)
TITLE: run_bounded closes its pipes on every way out (T-4636)
LESSON: A pipe handed to a reader thread is closed by that thread when it ends, and by the caller only once the thread is dead; closing a descriptor under a blocked reader risks fd reuse.
NUMBERS: ResourceWarning per run_bounded call: 1 → 0 (warnings recorded with gc forced, test_run_bounded_closes); open descriptors over 50 calls: flat before and after (/proc/self/fd count)
DOCS: docs/map/files-lib-4.md (a line for the run_bounded pipe close)
## Behaviour lock
none: the builder hook refused the lock run inside the lane before the first edit (T-4514; captured as T-4648). In its place: the keep-check and verify neighbours (test_smith_keep_passing, _flaky, _split, test_smith_time_restore, test_smith_verify) ran green on the lane after the change and the criterion test was proved red on the start tree
## Measurements
ResourceWarning per run_bounded call: 1 → 0 (warnings recorded with gc forced, test_run_bounded_closes); open descriptors over 50 calls: flat before and after (/proc/self/fd count)
## Lessons
- A pipe handed to a reader thread is closed by that thread when it ends, and by the caller only once the thread is dead; closing a descriptor under a blocked reader risks fd reuse.
## Files touched
- plugin/tests/test_run_bounded_closes.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-4.md
