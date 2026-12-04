---
id: T-6154
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:50:25Z
updated: 2026-11-23T04:33:00Z
asked: derived
builder_model: haiku
base: 479fdefa0485a992739e5f9c9bf13f1c4ca40311
base_tree: 38623f1b71197360d80e6454502ec4761abc9ef8
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T03:50:50Z
plan0_scope: []
builder_returned: 2026-11-23T03:55:21Z
pilot_for: 2026-11-23T03:55:21Z
pilot_done_for: 2026-11-23T03:55:21Z
pilot_done_tip: bb191ccfbb9b99e7acf447f2df435fb4edf8975e
pilot_outcome: exception
reviewed_tip: bb191ccfbb9b99e7acf447f2df435fb4edf8975e
ptier: small
ptier_why: claimed S
accepted_tip: bb191ccfbb9b99e7acf447f2df435fb4edf8975e
accepted_at: 1795406138.5
lane_stop: merged 2026-11-23T04:13:03Z
verified: strong
unproven: [docs]
---
# The self-change gate's guard replay runs in parallel chunks, so a loaded machine cannot time it out and refuse a ship
## Raw request
> The self-change gate's guard replay runs in parallel chunks, so a loaded machine cannot time it out and refuse a ship
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] _verdicts splits its commands into chunks of REPLAY_CHUNK run in at most REPLAY_JOBS processes at once, verdicts back in the original order and equal to the one-process result; a chunk that times out is run once more alone before the gate says it couldn't run — verify with `python3 plugin/tests/run.py test_selfgate -k ReplayChunks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ReplayChunks in the self-gate tests (order, equality with one process, a stubbed timeout retried once), red on trunk
2. [x] selfgate._verdicts: chunked concurrent runs with the existing per-run env and state folder per chunk, one retry per timed-out chunk; docs/map line
## Resume here
## Docs impact
docs/map/files-lib-4.md (the fmselfgate entry's T-6154 line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_selfgate -k ReplayChunks` → ✗ exit 1 · Ran 5 tests in 6.2s (1 jobs, 16 at a time; slowest: ReplayChunks 0s; cpu 5.0 s) / FAILED (1 classes: test_selfgate.ReplayChunks) [ran] [tree 6cd9fd29348c] [world c30dcdb9a4] (2026-11-23T03:52:07Z)
- (step 1) `python3 plugin/tests/run.py test_selfgate -k ReplayChunks` → exit 0 · Ran 5 tests in 2.3s (1 jobs, 16 at a time; slowest: ReplayChunks 1s; cpu 1.2 s) / OK [ran] [tree 204d2a5369e0] [world c30dcdb9a4] (2026-11-23T03:52:34Z)
- (step 2) `python3 plugin/tests/run.py test_selfgate -k ReplayChunks` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: ReplayChunks 1s; cpu 0.8 s) / OK [ran] [tree 5319550681da] [world c30dcdb9a4] (2026-11-23T03:52:48Z)
- (step 2) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 69 tests in 8.8s (11 jobs, 16 at a time; slowest: ReplayChunks 1s, MergedJudgment 0s, GateEndToEnd 0s; cpu 7.4 s) / OK [ran] [tree 5319550681da] [world c30dcdb9a4] (2026-11-23T03:53:01Z)
- (step 2) `python3 plugin/tests/run.py test_selfgate -k ReplayChunks` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: ReplayChunks 1s; cpu 1.2 s) / OK [ran] [tree 4a8624c3d77f] [world c30dcdb9a4] (2026-11-23T03:54:30Z)
- `python3 plugin/tests/run.py test_selfgate -k ReplayChunks` → ✗ exit 1 · Ran 6 tests in 6.8s (1 jobs, 16 at a time; slowest: ReplayChunks 0s; cpu 5.8 s) / FAILED (1 classes: test_selfgate.ReplayChunks) (start tree + this task's tests) [ran] [tree 4a8624c3d77f] [world c30dcdb9a4] (2026-11-23T03:54:44Z)
- `python3 plugin/tests/run.py test_selfgate -k ReplayChunks` → exit 0 · Ran 6 tests in 2.7s (1 jobs, 16 at a time; slowest: ReplayChunks 1s; cpu 1.6 s) / OK [ran] [tree 4a8624c3d77f] [world c30dcdb9a4] (2026-11-23T03:54:44Z)
- (audit intent) `read selfgate._run_chunk/_verdicts: 250-command chunks, 4 at once, order kept, a timed-out chunk retried once alone` → matches the criterion; per-chunk timeout 600 s now covers 250 commands, 8x headroom [tree 4a8624c3d77f] (2026-11-23T03:55:37Z)
- (audit adversary) `each chunk keeps the same -I runner, stripped env and its own empty state folder; a bad chunk output or second timeout raises and the gate still refuses (fails closed); commands go as JSON on stdin` → the judge stays the base's; no new path for a branch to pass the gate [tree 4a8624c3d77f] (2026-11-23T03:55:37Z)
- (audit operator) `at most 4 extra python processes for the gate's replay, only when a guard file changed` → bounded [tree 4a8624c3d77f] (2026-11-23T03:55:37Z)
- (ac 1) `python3 plugin/tests/run.py test_selfgate -k ReplayChunks` → exit 0 · Ran 6 tests in 2.5s (1 jobs, 16 at a time; slowest: ReplayChunks 1s; cpu 1.4 s) / OK [ran] [tree d32eb13be158] [world c30dcdb9a4] (2026-11-23T04:14:10Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bb191ccfb)` → as recorded before the merge, after lane tip bb191ccfb [tree d32eb13be158] (2026-11-23T04:14:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bb191ccfb)` → as recorded before the merge, after lane tip bb191ccfb [tree d32eb13be158] (2026-11-23T04:14:10Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bb191ccfb)` → as recorded before the merge, after lane tip bb191ccfb [tree d32eb13be158] (2026-11-23T04:14:10Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bb191ccfb)` → as recorded before the merge, after lane tip bb191ccfb [tree d32eb13be158] (2026-11-23T04:14:10Z)
## Log
- 2026-11-23T03:50:25Z created
- 2026-11-23T03:50:30Z found: ship of 50464aa95 refused at 21:48 because the replay of ~2000 corpus commands through f8b25661's guard passed its 600 s timeout at load 17 (selfgate.py:124); the base half was cached
- 2026-11-23T03:50:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6154.builder.md
- 2026-11-23T03:50:50Z focused
- 2026-11-23T03:50:50Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T03:55:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:55:22Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:13:03Z merged worktree-agent-add32a9edc7da1f1e in merge train
- 2026-11-23T04:14:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:14:22Z done
- 2026-11-23T04:14:22Z land: close commit pending
- 2026-11-23T04:32:58Z committed a6223096e (1 file)
- 2026-11-23T04:33:00Z land: close committed
- 2026-11-23T04:33:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-add32a9edc7da1f1e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4780 [FIX M, done, 1 steps] The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17… — lesson: a measurement added to a security hook m…
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- T-5935 [PERFORMANCE M, done, 1 steps] Slim the live front gate: the hook timing bench runs only when a lane in the train changes a file the hooks load, and the repo-shap…
- decision 2026-11-05: merge speed order: T-3118 (bench only the hook path) first, the biggest cut; then T-3109 (closes yield to a waiting merge), T-3120 (closes reuse a g…
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–1 steps
## Close fields
CHANGELOG: The self-change gate's guard replay runs in chunks of 250 commands, four processes at once, so a loaded machine can't time it out and refuse a ship (T-6154).
TITLE: Guard replay runs in chunks, a timed-out chunk runs once more (T-6154)
LESSON: A gate's single long subprocess is one timeout on a loaded machine; split the work into bounded chunks run in parallel, and give a timed-out chunk one retry alone before refusing.
NUMBERS: none: no timing run here; the bound is per process and the tests count runs, not seconds.
DOCS: docs/map/files-lib-4.md (the fmselfgate entry's T-6154 line)
LENSES: cost: up to ceil(n/4) processes per `_verdicts` (8 at 2000 commands) instead of 1, at most 4 at once, times ~100 agents; error: a chunk's bad output or a second timeout raises RuntimeError, fails closed; races: none, each chunk has its own state folder; test: test_a_timed_out_chunk_is_run_once_more_alone fails without the change; input: corpus commands reach each child as JSON on stdin, never a shell.
## Measurements
none: no timing run here; the bound is per process and the tests count runs, not seconds.
## Lessons
- A gate's single long subprocess is one timeout on a loaded machine; split the work into bounded chunks run in parallel, and give a timed-out chunk one retry alone before refusing.
## Plan gaps
- failed first: step 1 test-first: ReplayChunks in the self-gate tests (order, equality with one process, a stubbed timeou…
## Files touched
- plugin/tests/test_selfgate.py
- plugin/lib/sampo/selfgate.py
- docs/map/files-lib-4.md
