---
id: T-5733
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T07:28:56Z
updated: 2026-11-27T00:53:28Z
builder_model: haiku
base: d590945f5837807253ce5c9905137112cd9aa3ff
base_tree: 6bd785f3625b817559c8af737d0c6a225ff439b5
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T08:29:18Z
plan0_scope: []
pilot_for: 2026-11-26T23:39:06Z
review_tree: ac067c834dee
lane_stop_tip: 394b072997f273e3ff79d07155166ff0c6b2aac5
resolves: [merge_conflict@2026-11-22T16:18:34Z, merge_conflict@2026-11-22T18:06:42Z]
resolve_reported: cap
recoveries: [merge_conflict@2026-11-22T18:58:23Z]
deferred_to: T-6992
deferred_tree: 54b677a1c27b
pilot_tip: 412a23474b99c3f2c573f19801f84a10670bce95
pilot_code: 3667daf8bcc3
pilot_ok: [adversary:412a23474b99c3f2c573f19801f84a10670bce95]
changes_asked: lane-pilot
changes_asked_tree: e238f1a4e7f5
pilot_done_for: 2026-11-26T23:39:06Z
pilot_done_tip: 36bde9504cf8774234be77a74418465f6c1755ab
pilot_outcome: exception
builder_returned: 2026-11-26T23:39:06Z
returned_tip: 36bde9504cf8774234be77a74418465f6c1755ab
lane_stop: merged 2026-11-27T00:52:53Z
ptier: normal
ptier_why: claimed M; 4 files; 293 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/train.py
verified: strong
---
# Only one land runs: every `sampo lane land` / `fm lane land` path, close sweep included,…
## Raw request
> FIX!: Only one land runs: every `sampo lane land` / `fm lane land` path, close sweep included, exits at once while another process holds the land lock. Find how pid 2763341 ran 12 minutes beside the holder (spawn_land from an accept, the restart's execv window, or a path that closes before taking the lock), and add a test that a second land started during the first one's close sweep exits within a second.
> CONTEXT: the user 2026-11-22: "Why is load so high? I thought stuff was more performant and efficient now". Measured at 01:25: load 49 on 16 cores. About 10 cores were test runs: builders' module runs, the land's close sweep (132 closes in 15 minutes, each rerunning its task's verify commands, about 200 s, for tasks as old as T-1048), and the post-merge suite verify. Kith's Rust build used 2-3 cores and the Claude sessions 1.3. A second land process (pid 2763341, `fm lane land`, started 01:14) ran the same close sweep for 12 minutes beside the lock holder 2307825. With it stopped, load fell to 26.
## Interpretation
Reading 1: only one land runs per project at any time. Every entry (`sampo lane land`, `fm lane land`, spawn_land from accept, the restart's execv, the close sweep) takes the land lock before any work and exits at once when another process holds it. A test shows a second land started during the first one's close sweep exiting within a second. Reading 2: only fix the accept spawn. Chosen: Reading 1. On 2026-11-22 two lands ran together for 12 minutes, and the cause is unknown, so every entry gets the same guard.
## Assumptions (confidence)
## Acceptance criteria
- [x] A second land started while the first is in its close sweep exits within 1 s, and the execv handoff keeps the lock with no window — verify with `python3 plugin/tests/run.py test_land_refused_active -k single_land`
## Non-goals
## Approach (options → choice → why)
1) use what exists: c.lock(p.dir/'land') and landing(p). Outcome: the lock exists. Fails because some path does work (the close sweep, or old code before re-exec) before taking it, or spawn_land's check races. 2) do less: kill duplicates from a watcher. Outcome: symptomatic. Fails because the duplicate's work is already done and can conflict. 3) one entry function that takes the land lock non-blocking first, before the close sweep or any train. The execv handoff keeps the lock fd open across exec (inheritable) so there is no window. spawn_land checks the lock, not a pid file. A test starts a land, holds it in the close sweep, starts a second, and asserts exit within 1 s with 'a land is already running'. Outcome: never two. Fails if an old-code land without the change is running; the new entry also refuses when the lock is held by any process. Choice 3 (85%): one guard at one entry, no exec window.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Write red tests for a second land during the close sweep and across the execv handoff
2. [x] Add the single entry lock-first, the inheritable fd across execv, and spawn_land checking the lock
## Resume here
<!-- auto -->
- 2026-11-26T23:34:34Z steps 2/2 done
- git: worktree-agent-aa640de149325b5e9; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_land_refused_active.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_land_refused_active.py
## Docs impact
none: an internal lock; the refusal text says what to do
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → ✗ exit 1 · Ran 4 tests in 14.9s (1 jobs, 16 at a time; slowest: SingleLand 5s; cpu 6.2 s) / FAILED (1 classes: test_land_refused_active.SingleLand) [ran] [tree 7f09bb6072b8] [world c30dcdb9a4] (2026-11-22T08:33:25Z)
- (step 1) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 4 tests in 17.5s (4 jobs, 16 at a time; slowest: SingleLand.test_single_land_a_second_one_exits_within_a_second_during_the_close_sweep 9s, SingleLand.test_single_land_spawn_land_starts_nothing_while_the_lock_is_held 1s, SingleLand.test_single_land_the_exec_d_process_adopts_the_inherited_lock 1s; cpu 3.7 s; waited 14 s of 17 s wall for a slot (80%), 19 s summed over jobs) / OK [ran] [tree 0ed73c447617] [world c30dcdb9a4] (2026-11-22T08:36:36Z)
- (step 2) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 4 tests in 11.3s (4 jobs, 16 at a time; slowest: SingleLand.test_single_land_a_second_one_exits_within_a_second_during_the_close_sweep 6s, SingleLand.test_single_land_the_exec_d_process_adopts_the_inherited_lock 1s, SingleLand.test_single_land_the_execv_handoff_holds_the_lock_with_no_window 0s; cpu 3.6 s; waited 6 s of 11 s wall for a slot (56%), 10 s summed over jobs) / OK [ran] [tree 0ed73c447617] [world c30dcdb9a4] (2026-11-22T08:36:50Z)
- `python3 plugin/tests/run.py test_land_refused_active -k single_land` → ✗ exit 1 · Ran 4 tests in 33.8s (4 jobs, 16 at a time; slowest: SingleLand.test_single_land_a_second_one_exits_within_a_second_during_the_close_sweep 5s, SingleL … over jobs) / FAILED (4 classes: test_land_refused_active.SingleLand.test_single_land_a_second_one_exits_within_a_second_during_the_close_sweep, test_land_refused_active.SingleLand.test_single_land_the_exec_d_process_adopts_the_inherited_lock, test_land_refused_active.SingleLand.test_single_land_the_execv_handoff_holds_the_lock_with_no_window, test_land_refused_active.SingleLand.test_single_land_spawn_land_starts_nothing_while_the_lock_is_held) (start tree + this task's tests) [ran] [tree 0ed73c447617] [world c30dcdb9a4] (2026-11-22T08:37:53Z)
- `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 4 tests in 22.1s (4 jobs, 16 at a time; slowest: SingleLand.test_single_land_a_second_one_exits_within_a_second_during_the_close_sweep 5s, SingleLand.test_single_land_spawn_land_starts_nothing_while_the_lock_is_held 0s, SingleLand.test_single_land_the_exec_d_process_adopts_the_inherited_lock 0s; cpu 3.5 s; waited 20 s of 22 s wall for a slot (91%), 31 s summed over jobs) / OK [ran] [tree 0ed73c447617] [world c30dcdb9a4] (2026-11-22T08:37:53Z)
- (step 2) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 6 tests in 15.8s (6 jobs, 16 at a time; slowest: SingleLand.test_single_land_a_second_one_exits_within_a_second_during_the_close_sweep 6s, SingleLand.test_single_land_a_real_exec_keeps_the_lock_held_throughout 1s, SingleLand.test_single_land_the_exec_d_process_adopts_the_inherited_lock 1s; cpu 4.5 s; waited 14 s of 16 s wall for a slot (86%), 55 s summed over jobs) / OK [ran] [tree 084056996e55] [world c30dcdb9a4] (2026-11-22T09:01:12Z)
- (audit intent) `round-2 lead read of 52bc6a4d2 against the round-1 findings` → every land entry takes the land lock first and exits at once when held; execv handoff keeps the lock; spawn_land checks the lock [tree 084056996e55] (2026-11-22T09:01:48Z)
- (audit adversary) `probe-collision test read: 300 lock takes beside a landing() loop with 1e-6 s switch interval` → red with grace 0 (87 refusals), green with 0.25 s; a real held land still refused inside 1 s [tree 084056996e55] (2026-11-22T09:01:49Z)
- (audit edge) `real-exec test: sampler probes landing() from before exec until adoption` → every sample reads held; adopted fd set non-inheritable after adoption [tree 084056996e55] (2026-11-22T09:01:49Z)
- (audit operator) `duplicate refusal blocks merged into one running() helper` → one 'A land is already running' message; test_land_refused_active 10 green [tree 084056996e55] (2026-11-22T09:01:49Z)
- (audit maintainer) `weakest link noted: the real-exec test mirrors _land_run's sequence` → the mocked-execv test covers _land_run itself; drift risk accepted for an S-size guard [tree 084056996e55] (2026-11-22T09:01:49Z)
- (step 2) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 6 tests in 9.7s (6 jobs, 16 at a time; slowest: SingleLand.test_single_land_a_second_one_exits_within_a_second_during_the_close_sweep 6s, SingleLand.test_single_land_a_real_exec_keeps_the_lock_held_throughout 1s, SingleLand.test_single_land_the_exec_d_process_adopts_the_inherited_lock 1s; cpu 4.7 s; waited 7 s of 10 s wall for a slot (69%), 22 s summed over jobs) / OK [ran] [tree d38f2cd74b02] [world c30dcdb9a4] (2026-11-22T11:20:19Z)
- (audit intent) `read the merge resolution and report; 317 tests green incl. 6 single_land` → pass: one land per project; T-5791's lanes import kept, duplicate held_by_active dropped [tree d38f2cd74b02] (2026-11-22T11:20:57Z)
- (audit adversary) `checked land entries after the merge for a lock bypass` → pass: remaining direct c.lock calls on the land lock are non-exclusive probes [tree d38f2cd74b02] (2026-11-22T11:20:57Z)
- (audit edge) `checked a probe beside the land's lock attempt` → pass: short grace so a probe's instant is not read as a rival land [tree d38f2cd74b02] (2026-11-22T11:20:58Z)
- (audit operator) `checked the restart path` → pass: execv carries the lock in an inherited descriptor; spawn_land checks it [tree d38f2cd74b02] (2026-11-22T11:20:58Z)
- (audit maintainer) `read land_merged and _land_lock` → pass: one lock helper; real-exec test mirrors _land_run, the mocked execv test covers it directly [tree d38f2cd74b02] (2026-11-22T11:20:58Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → ✗ exit 1 · run.py: no test matches test_land_refused_active with -k single_land [ran] [world c30dcdb9a4] (2026-11-26T22:45:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f2de680d58bb] (2026-11-26T23:09:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f2de680d58bb] (2026-11-26T23:11:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54b677a1c27b] (2026-11-26T23:12:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54b677a1c27b] (2026-11-26T23:12:11Z)
- (audit intent) `fm audit run (findings deferred to T-6992)` → ok [tree 54b677a1c27b] (2026-11-26T23:12:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54b677a1c27b] (2026-11-26T23:13:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e238f1a4e7f5] (2026-11-26T23:16:57Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 8 tests in 8.1s (1 jobs, 16 at a time; slowest: SingleLand 2s; cpu 6.5 s) / OK [ran] [tree 12a7db8e4602] [world c30dcdb9a4] (2026-11-26T23:31:43Z)
- `python3 plugin/tests/run.py test_land_refused_active -k single_land` → ✗ exit 1 · Ran 8 tests in 10.7s (1 jobs, 16 at a time; slowest: SingleLand 2s; cpu 7.1 s) / FAILED (1 classes: test_land_refused_active.SingleLand) (start tree + this task's tests) [ran] [tree 12a7db8e4602] [world c30dcdb9a4] (2026-11-26T23:34:22Z)
- `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 8 tests in 3.4s (1 jobs, 16 at a time; slowest: SingleLand 2s; cpu 2.5 s) / OK [ran] [tree 12a7db8e4602] [world c30dcdb9a4] (2026-11-26T23:34:22Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 8 tests in 3.8s (1 jobs, 16 at a time; slowest: SingleLand 2s; cpu 2.6 s) / OK [ran] [tree 12a7db8e4602] [world c30dcdb9a4] (2026-11-26T23:35:25Z)
- `python3 plugin/tests/run.py test_land_refused_active -k single_land` → ✗ exit 1 · Ran 8 tests in 10.4s (1 jobs, 16 at a time; slowest: SingleLand 2s; cpu 7.1 s) / FAILED (1 classes: test_land_refused_active.SingleLand) (start tree + this task's tests) [ran] [tree ac067c834dee] [world c30dcdb9a4] (2026-11-26T23:38:45Z)
- `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 8 tests in 4.3s (1 jobs, 16 at a time; slowest: SingleLand 2s; cpu 2.6 s) / OK [ran] [tree ac067c834dee] [world c30dcdb9a4] (2026-11-26T23:38:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ac067c834dee] (2026-11-26T23:41:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ac067c834dee] (2026-11-26T23:41:35Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree ac067c834dee] (2026-11-26T23:48:05Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree ac067c834dee] (2026-11-26T23:48:06Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree ac067c834dee] (2026-11-26T23:48:06Z)
- (ac 1) `python3 plugin/tests/run.py test_land_refused_active -k single_land` → exit 0 · Ran 8 tests in 2.6s (1 jobs, 16 at a time; slowest: SingleLand 1s; cpu 2.2 s) / OK [ran] [tree e035ea9d7add] [world c30dcdb9a4] (2026-11-27T00:53:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36bde9504)` → as recorded before the merge, after lane tip 36bde9504 [tree e035ea9d7add] (2026-11-27T00:53:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36bde9504)` → as recorded before the merge, after lane tip 36bde9504 [tree e035ea9d7add] (2026-11-27T00:53:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36bde9504)` → as recorded before the merge, after lane tip 36bde9504 [tree e035ea9d7add] (2026-11-27T00:53:05Z)
## Log
- 2026-11-22T07:28:56Z created
- 2026-11-22T08:24:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5733.builder.md
- 2026-11-22T08:29:18Z focused
- 2026-11-22T08:29:18Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T08:49:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T09:01:37Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:20:28Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:27:47Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-22T16:14:54Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-22T18:07:41Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:23Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-abed0aab00b9bbcc8 removed, work kept on worktree-agent-abed0aab00b9bbcc8 — recovery 1 of 2: merge conflict
- 2026-11-22T18:58:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5733.builder.md
- 2026-11-26T22:45:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5733.builder.md
- 2026-11-26T22:49:33Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a0b6fe9bd8e1585e6: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-26T22:49:33Z focused
- 2026-11-26T22:49:39Z focused
- 2026-11-26T23:12:13Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T23:20:52Z lane pilot: reviewed at 412a23474b99, changes needed: waiting for the builder's next commit
- 2026-11-26T23:21:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a0b6fe9bd8e1585e6 removed, work kept on worktree-agent-a0b6fe9bd8e1585e6
- 2026-11-26T23:21:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5733.builder.md
- 2026-11-26T23:28:07Z builder stopped: lane None removed (forced: builder returned (SubagentStop notification); in-process builders share the lead pid, the T-6982 bug)
- 2026-11-26T23:28:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5733.builder.md
- 2026-11-26T23:30:51Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aa640de149325b5e9: its start point is now this checkout's (was d3e8267c9); work done in the other is not in this diff
- 2026-11-26T23:30:51Z focused
- 2026-11-26T23:31:01Z focused
- 2026-11-26T23:41:48Z lane pilot: Next: sampo next
- 2026-11-27T00:52:53Z merged worktree-agent-aa640de149325b5e9 in merge train
- 2026-11-27T00:53:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T00:53:19Z done
- 2026-11-27T00:53:19Z land: close commit pending
- 2026-11-27T00:53:27Z committed 7ae7f0394 (1 file)
- 2026-11-27T00:53:28Z land: close committed
- 2026-11-27T00:53:28Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa640de149325b5e9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5732 [PERFORMANCE M, active, 3 steps] A close of a landed task takes its evidence from the green post-merge suite run on a…
- T-4789 [PERFORMANCE M, done, 1 steps] PERF: fair test slots (T-4688) cut the runs that gate everything to a crawl when several… — lesson: before reporting a scheduler ch…
- T-5485 [PERFORMANCE L, planned, 4 steps] One test budget for the machine: every automatic runner (the behind verify, a land's…
- decision 2026-11-17: Lifted the hold on new builder lanes: load fell from 14-19 to about 7 and no builder was working, so T-4404 (lane accept restart) starts in a builde…
- the similar finished task took 1 steps
## Close fields
CHANGELOG: Only one land runs per project: every land entry takes the land lock first without waiting and exits at once when it is held, the restart's execv carries the lock in an inherited descriptor, and spawn_land checks the lock (T-5733).
TITLE: Only one land runs per project (T-5733)
LESSON: a one-at-a-time rule needs one non-waiting lock taken first at every entry and handed across the exec, not a lock around the middle of the work.
NUMBERS: none: a guard, no metric moves
DOCS: none: an internal lock; the refusal text says what to do
WHY-NOT-CAUGHT: no test started a second land during the close sweep or between land() and the execv; every entry locked its own middle part at 1 s timeout
## Measurements
none: a guard, no metric moves
## Why not caught
no test started a second land during the close sweep or between land() and the execv; every entry locked its own middle part at 1 s timeout
## Lessons
- a one-at-a-time rule needs one non-waiting lock taken first at every entry and handed across the exec, not a lock around the middle of the work.
## Files touched
- plugin/tests/test_land_refused_active.py
- plugin/lib/sampo/train.py
- plugin/tests/run.py
- plugin/lib/sampo/core.py
