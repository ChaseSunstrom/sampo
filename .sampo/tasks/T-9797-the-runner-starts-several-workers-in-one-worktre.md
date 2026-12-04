---
id: T-9797
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-02T00:37:47Z
updated: 2026-12-02T05:05:27Z
asked: derived
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T02:19:23Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
review_tree: e4eea33911dc
changes_asked: a5386f55c4cd58c71
changes_asked_at: 2026-12-02T02:37:50Z
changes_asked_tree: 31fdd31de998
ptier: normal
ptier_why: claimed M; 85 changed lines
verified: strong
builder_returned: 2026-12-02T03:31:59Z
returned_tip: 46d569e2b6ea7904f64fbef2d5f14b7035f7d5d1
deferred_to: T-9885
deferred_tree: e4eea33911dc
reviewed_tip: 5201c08e428a0675c7bba814fd47e9ed7279af25
accepted_tip: 5201c08e428a0675c7bba814fd47e9ed7279af25
accepted_at: 1796182736.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T05:05:09Z
---
# The runner starts several workers in one worktree: T-5379, T-7852 and T-7914 resumed in lane T-5379 at once (run 4130929, 2026-12-01 18:31); start at most one worker per lane path
## Raw request
> The runner starts several workers in one worktree: T-5379, T-7852 and T-7914 resumed in lane T-5379 at once (run 4130929, 2026-12-01 18:31); start at most one worker per lane path
## Interpretation
Reading 1 (taken): the pool dedupes kept-lane resumes by task id only (resumed set, serve.py ~2416/2462), so two or more open tasks whose run_kept names the same worktree (here T-7852 and T-7914 were joined to T-5379's lane on 2026-11-29) each get a worker in one directory at once; they race on the index, commits and the pilot's fix rounds. The fix: one live worker per lane path; the other tasks in that lane wait their turn. Reading 2 (ruled out): stop several tasks sharing one lane at all; ruled out because joined follow-ups in a parent's lane are intended (they land together), only concurrent sessions are wrong.
## Assumptions (confidence)
## Acceptance criteria
- [x] Two or more open tasks kept in one lane path (run_kept or lane equal) get one live worker: the pool starts the first, the others wait until it exits, then the next resumes in that lane; a task id is still resumed once per run — verify with `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane`
- [x] A fresh start (start() or _start_in_lane) for a task whose lane path a live worker or a held pilot already uses waits instead of spawning a second session there — verify with `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane`
## Non-goals
## Approach (options → choice → why)
1. Path lock in the pool: resumes are popped only when no live worker's path equals rpath (a held path re-queues the resume, as the T-7244 busy branch does), and start() returns False for a kept lane whose path a live entry or pilotsig.held holds; likely outcome: one session per worktree, the rest start as it exits. 2. Merge co-lane tasks into one session (one worker gets all briefs in the lane); fails if: the prompt and close paths assume one task per session. 3. Do less: only the resume dedupe; fails if: a fresh start or a pilot still enters a held path (T-9685 HIGH). 4. Use what exists: live already maps futures to (brief, path, …) and pilotsig.held exists; no new store; fails if: an adopted handoff entry carries a different path spelling, so compare realpath. Choice 1 built on 4 (80%). Siblings: T-9620 (two pilots on one lane), T-9685's HIGH (pilot vs resumed worker).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Failing tests in test_serve class OneWorkerPerLane on a fixture project: three briefs whose run_kept names one lane path with work; one pool pass starts exactly one worker, the next starts after it exits; a start into a path a live worker holds returns False
2. [x] serve.py: resumes deduped by lane path at the pool's resume pop (the resumed set stays by task id), and start()/_start_in_lane refuse a lane path held by a live worker in live (and pilotsig.held, as T-9685's HIGH finding asks) so the task waits
## Resume here
<!-- auto -->
- 2026-12-02T02:37:10Z step 1/2: Failing tests in test_serve class OneWorkerPerLane on a fixture project: three briefs whose run_kept names one lane path with work; one pool pass starts exactly one worker, the next starts after it exits; a start into a path a live worker holds returns False
- git: foreman/T-9797; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
## Docs impact
none: internal pool logic, no user docs describe lane resume
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k OneWorkerPerLane 2>&1 | tail -70` → ✗ exit 1 · Ran 2 tests in 7.1s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 5s; cpu 6.4 s) / FAILED (1 classes: test_serve.OneWorkerPerLane) [ran] [tree 415a5f335e9f] [world c30dcdb9a4] (2026-12-02T02:22:25Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k OneWorkerPerLane 2>&1 | tail -70` → ✗ exit 1 · Ran 2 tests in 7.1s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 5s; cpu 6.4 s) / FAILED (1 classes: test_serve.OneWorkerPerLane) [ran] [tree 415a5f335e9f] [world c30dcdb9a4] (2026-12-02T02:22:25Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane` → ✗ exit 1 · Ran 2 tests in 7.4s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 6s; cpu 6.5 s) / FAILED (1 classes: test_serve.OneWorkerPerLane) [ran] [tree 415a5f335e9f] [world c30dcdb9a4] (2026-12-02T02:22:36Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k OneWorkerPerLane 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 18.1s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 4s; cpu 3.9 s; waited 8 s of 18 s wall for a slot (43%), 8 s summed over jobs) / FAILED (1 classes: test_serve.OneWorkerPerLane) [ran] [tree 730b9a146690] [world c30dcdb9a4] (2026-12-02T02:23:37Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k OneWorkerPerLane 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 18.1s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 4s; cpu 3.9 s; waited 8 s of 18 s wall for a slot (43%), 8 s summed over jobs) / FAILED (1 classes: test_serve.OneWorkerPerLane) [ran] [tree 730b9a146690] [world c30dcdb9a4] (2026-12-02T02:23:37Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k OneWorkerPerLane 2>&1 | tail -40` → exit 0 · Ran 2 tests in 9.9s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 8s; cpu 6.8 s) / OK [ran] [tree 31fdd31de998] [world c30dcdb9a4] (2026-12-02T02:24:53Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k OneWorkerPerLane 2>&1 | tail -40` → exit 0 · Ran 2 tests in 9.9s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 8s; cpu 6.8 s) / OK [ran] [tree 31fdd31de998] [world c30dcdb9a4] (2026-12-02T02:24:53Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_serve -k OneWorkerPerLane 2>&1 | tail -40` → exit 0 · Ran 2 tests in 9.9s (1 jobs, 14 at a time; slowest: OneWorkerPerLane 8s; cpu 6.8 s) / OK [ran] [tree 31fdd31de998] [world c30dcdb9a4] (2026-12-02T02:24:53Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 45 tests in 164.9s (45 jobs, 14 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 20s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 15s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 15s; cpu 109.5 s; waited 130 s of 165 s wall for a slot (79%), 1037 s summed over jobs; left free slots to others: a priority run 4 s of 165 s wall); 263 more green in the cache / OK [ran] [tree 31fdd31de998] [world c30dcdb9a4] (2026-12-02T02:33:53Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 177 tests in 870.3s (162 jobs, 14 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 24s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 16s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 15s; cpu 260.4 s; waited 846 s of 870 s wall for a slot (97%), 7064 s summed over jobs; left free slots to others: a priority run 37 s of 870 s wall); 131 more green in the cache / OK [ran] [tree cfc1e341ca9c] [world c30dcdb9a4] (2026-12-02T02:53:03Z)
- (audit intent) `fm-reviewer subagent read the diff and the brief (sampo audit prep)` → MEDIUM: a landed lane starts the sibling in a new lane (AC1 says resume in that lane); kept as a decision, since the lane's work is landed. AC2 covered via _held_paths and the start() busy check. [tree cfc1e341ca9c] (2026-12-02T02:53:22Z)
- (audit edge) `fm-reviewer subagent read the pool resume loop, the wait and cmd_run` → HIGH: all-held resumes with nothing live returned at once and cmd_run spun; FIXED (held pass sets deferred, the pool waits); OneWorkerPerLane OK and test_serve+test_parallel OK after the fix. LOW busy-after-_new_lane dismissed: a fresh path cannot be busy, a kept lane skips _new_lane. Residual: a pilot held over 10 min ends the run at LOAD_TRIES with the host-loaded message. [tree cfc1e341ca9c] (2026-12-02T02:53:23Z)
- (audit adversary) `fm-reviewer subagent, read-only, on the diff` → no new exec, kill or unlink sink; kill guards (int pid, pid > 1, _ours) unchanged. [tree cfc1e341ca9c] (2026-12-02T02:53:24Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane` → exit 0 · Ran 2 tests in 22.7s (2 jobs, 14 at a time; slowest: OneWorkerPerLane.test_OneWorkerPerLane_three_tasks_kept_in_one_lane_run_one_at_a_time_and_each_once 8s, OneWorkerPerLane.test_OneWorkerPerLane_a_path_a_live_worker_holds_is_held_and_a_free_one_is_not 0s; cpu 7.0 s; waited 20 s of 23 s wall for a slot (89%), 23 s summed over jobs; left free slots to others: a priority run 1 s of 23 s wall) / OK [ran] [tree cfc1e341ca9c] [world c30dcdb9a4] (2026-12-02T02:54:25Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane` → exit 0 · Ran 2 tests in 22.7s (2 jobs, 14 at a time; slowest: OneWorkerPerLane.test_OneWorkerPerLane_three_tasks_kept_in_one_lane_run_one_at_a_time_and_each_once 8s, OneWorkerPerLane.test_OneWorkerPerLane_a_path_a_live_worker_holds_is_held_and_a_free_one_is_not 0s; cpu 7.0 s; waited 20 s of 23 s wall for a slot (89%), 23 s summed over jobs; left free slots to others: a priority run 1 s of 23 s wall) / OK [ran] [tree cfc1e341ca9c] [world c30dcdb9a4] (2026-12-02T02:54:25Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane` → exit 0 · Ran 2 tests in 22.7s (2 jobs, 14 at a time; slowest: OneWorkerPerLane.test_OneWorkerPerLane_three_tasks_kept_in_one_lane_run_one_at_a_time_and_each_once 8s, OneWorkerPerLane.test_OneWorkerPerLane_a_path_a_live_worker_holds_is_held_and_a_free_one_is_not 0s; cpu 7.0 s; waited 20 s of 23 s wall for a slot (89%), 23 s summed over jobs; left free slots to others: a priority run 1 s of 23 s wall) / OK [ran] [tree cfc1e341ca9c] [world c30dcdb9a4] (2026-12-02T02:54:25Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane` → exit 0 · Ran 2 tests in 11.8s (2 jobs, 14 at a time; slowest: OneWorkerPerLane.test_OneWorkerPerLane_three_tasks_kept_in_one_lane_run_one_at_a_time_and_each_once 8s, OneWorkerPerLane.test_OneWorkerPerLane_a_path_a_live_worker_holds_is_held_and_a_free_one_is_not 1s; cpu 7.1 s) / OK [ran] [tree adc25ce8f83aa90366a2b9c0f469590ca91e5431] [world c30dcdb9a4] (2026-12-02T03:32:26Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k OneWorkerPerLane` → exit 0 · Ran 2 tests in 11.4s (2 jobs, 14 at a time; slowest: OneWorkerPerLane.test_OneWorkerPerLane_three_tasks_kept_in_one_lane_run_one_at_a_time_and_each_once 9s, OneWorkerPerLane.test_OneWorkerPerLane_a_path_a_live_worker_holds_is_held_and_a_free_one_is_not 1s; cpu 7.2 s; waited 9 s of 11 s wall for a slot (76%), 9 s summed over jobs) / OK [ran] [tree adc25ce8f83aa90366a2b9c0f469590ca91e5431] [world c30dcdb9a4] (2026-12-02T03:32:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree adc25ce8f83a] (2026-12-02T03:35:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree adc25ce8f83a] (2026-12-02T03:35:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e4eea33911dc] (2026-12-02T03:38:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e4eea33911dc] (2026-12-02T03:38:46Z)
- (audit intent) `fm audit run (findings deferred to T-9885)` → ok [tree e4eea33911dc] (2026-12-02T03:38:47Z)
## Log
- 2026-12-02T00:37:47Z created
- 2026-12-02T00:38:43Z set priority=urgent
- 2026-12-02T02:19:20Z lane: ~/.claude/foreman.lanes/T-9797 on foreman/T-9797
- 2026-12-02T02:19:23Z focused
- 2026-12-02T02:19:23Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T02:19:41Z focused
- 2026-12-02T02:23:51Z hypothesis: a kept lane that landed with its first sibling is gone; its other resumes are dropped from resumed so the queue takes them up as new tasks in this run (rules out: the held check itself, which passed)
- 2026-12-02T02:54:54Z done
- 2026-12-02T02:55:09Z committed f2a385164d (3 files)
- 2026-12-02T03:31:59Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:09Z merged foreman/T-9797 in merge train
- 2026-12-02T05:05:27Z lane removed: ~/.claude/foreman.lanes/T-9797
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8403 [FIX M, active, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock…
- T-7060 [FEATURE M, active, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the …
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- decision 2026-12-02: [confidence: 70%] T-9685: a worker's exit with commits that a same-run resume will continue is not stamped returned (AC1's narrowing); the lane is r…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Why not caught
test_parallel had no case with two kept tasks in one lane path
## Lessons
- the lane path is the unit of exclusion: check one-live-worker-per-path wherever a resume or start can reach it
## Plan gaps
- failed first: step 1 Failing tests in test_serve class OneWorkerPerLane on a fixture project: three briefs whose run_kep…
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
