---
id: T-4684
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T02:45:41Z
updated: 2026-11-16T08:37:53Z
builder_model: haiku
base: 222a57430793bede31fb86630a04c4f74290204c
base_tree: a481cde19b1d46e58d58397c7ae0c3283c2ddfbe
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-15T03:59:37Z
plan0_scope: []
builder_returned: 2026-11-15T04:11:53Z
lane_stop: merged 2026-11-15T08:31:08Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: 0c4ae84aeb00a3b1a79f6ffe66bca78fc9ae6ab3
---
# PERF: closing a change to ONE test file ran the linked tests of dozens of modules and…
## Raw request
> PERF: closing a change to ONE test file ran the linked tests of dozens of modules and timed out (T-4681, 2026-11-14: only plugin/tests/test_stale_git_lock.py changed; the close's affected step listed test_agents, test_away, test_board_hooks and more, about 25 minutes, then 'timed out'; hand closes after trains cost 13 minutes each in the same step): a changed test module affects itself only (no code imports a test), and a close after a train reuses the train's gate pass for files the train already gated
## Interpretation
Reading 1 (chosen): two separate wastes in a task's close (sampo task finish, its affected-tests step; find it from cmd_task_finish and the function that computes the affected test modules from changed files). (a) A change to a test module alone was treated as affecting every module linked to it through the map: on 2026-11-14 a close whose only changed file was one test module ran dozens of other test modules for about 25 minutes and timed out. No code imports a test module, so a changed test module affects itself only (plus modules that really import it as a helper: find those by a real import read of the tests folder, never by name shape). (b) A hand close right after a merge train re-runs the affected tests for files the train's own gate ran minutes earlier on the same tree: about 13 minutes per close. Wanted: the close reuses a gate pass recorded by the train when the tree content of the task's files is the same as what that gate ran (compare by content hash or the commit's tree, never by time alone), and says in its output that it reused it and which gate. Reading 2 (ruled out): skip the affected step in hand closes; it would close unverified work when the tree changed after the train. Reading 3 (ruled out): raise the timeout; the waste stays.
## Assumptions (confidence)
## Acceptance criteria
- [x] a change to one test module affects that module only (and real importers of a test helper), and a close after a gate pass on the same file content reuses it and says so, while a file changed after the gate is run again — verify with `python3 plugin/tests/run.py test_close_affected_narrow`
## Non-goals
No change to what a merge train or the ship gate runs; no change to the load gate or CPU slots (T-4685); the rules file is not touched; no reuse of a pass across different file content.
## Approach (options → choice → why)
1) use what exists: the affected-module computation and its cache of passes (grep for how run.py and the gate record a module's pass with a content key; the train already caches passes per tree), and the train's gate record in the ledger. Measure: failing tests first: a change set of one test module gives an affected set of that module only (red today); a test helper module imported by other tests still affects its importers; a close after a recorded gate pass on the same content runs no module again and prints the reuse; a file changed after the gate makes the close run its modules as now (the safety pin). Then report the affected-module count for the T-4681 change (one test module) before and after. Likely outcome: under 80 lines in the affected computation and the close; fails if: the gate's pass record does not carry a content key (then add one, small). 2) only part (a). Likely outcome: the 25 minute case gone; fails if: closes after trains still cost 13 minutes each. 3) do less: a note in the close's output naming the slow step. fails if: nothing gets faster. Choice 1 (85%).
## Risks and rollback
Risk: a wrong content key lets a close reuse a pass for changed code (pinned by the changed-after-gate test, and the key is the files' content, not a time). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests (test-only change, helper importers, reuse after a gate, changed after a gate); narrow the affected set; reuse by content key; before/after module count; map note
## Resume here
<!-- auto -->
- 2026-11-15T04:08:46Z steps 1/1 done
- git: worktree-agent-a493d15e7ccfd9427; 3 uncommitted: docs/map/ops-2.md, plugin/lib/sampo/cli.py, plugin/tests/test_close_affected_narrow.py
- touched since last checkpoint: plugin/tests/test_close_affected_narrow.py, plugin/lib/sampo/cli.py, plugin/tests/test_zz_probe.py, docs/map/ops-2.md
## Docs impact
docs/map/ops-2.md.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_affected_narrow` → ✗ exit 1 · Ran 6 tests in 10.9s (2 jobs, 8 at a time; slowest: Close 3s, Narrow 3s; cpu 4.7 s) / FAILED (2 classes: test_close_affected_narrow.Narrow, test_close_affected_narrow.Close) [ran] [tree 2621fb119d0c] [world c30dcdb9a4] (2026-11-15T04:03:35Z)
- (ac 1) `python3 plugin/tests/run.py test_close_affected_narrow` → exit 0 · Ran 6 tests in 11.2s (2 jobs, 8 at a time; slowest: Close 5s, Narrow 4s; cpu 8.3 s) / OK [ran] [tree 8c23e5f2cd87] [world c30dcdb9a4] (2026-11-15T04:04:14Z)
- (step 1) `python3 plugin/tests/run.py test_close_affected_narrow` → exit 0 · Ran 6 tests in 11.2s (2 jobs, 8 at a time; slowest: Close 5s, Narrow 4s; cpu 8.3 s) / OK [ran] [tree 8c23e5f2cd87] [world c30dcdb9a4] (2026-11-15T04:04:14Z)
- (step 1) `python3 plugin/tests/run.py test_close_affected_narrow` → exit 0 · Ran 4 tests in 9.2s (1 jobs, 8 at a time; slowest: Narrow 3s; cpu 5.3 s); 2 more green in the cache / OK [ran] [tree 3e3a240a5612] [world c30dcdb9a4] (2026-11-15T04:06:31Z)
- (audit self) `read the cli.py diff of 20c790330 (affected, _test_importers)` → a changed .py test no longer feeds run-cache records, co-change pairs, broke or hub lookups; importers come from an AST read of real imports (bounded 4000 files of 1 MB); a new test module still brings the rule modules; the lock path is untouched; nothing run by me [tree cd0e1ddbc242] (2026-11-15T04:11:13Z)
- (audit edge) `what a narrowed close no longer runs` → a changed existing test no longer brings test_suite_hygiene and the other rule modules at close (they run at the train and ship gates); dynamic imports (importlib) of a test helper are not seen; only .py tests are narrowed; the reuse-after-gate tests use a synthetic train row, no real train yet [tree cd0e1ddbc242] (2026-11-15T04:11:14Z)
- (ac 1) `python3 plugin/tests/run.py test_close_affected_narrow` → exit 0 · Ran 4 tests in 12.1s (1 jobs, 8 at a time; slowest: Narrow 4s; cpu 5.6 s); 2 more green in the cache / OK [ran] [tree 55dd51e907a5] [world c30dcdb9a4] (2026-11-15T08:37:47Z)
- (audit intent) `self: read the diff: cli.affected drops changed test .py files from the run-cache and co-change inputs and finds real importers by AST; ran test_close_affected_narrow in the lane and the train's gate passed with it` → the request was that closing a change to one test file stop running dozens of modules' linked tests; for a test_stale_git_lock.py-only change the affected set went 64 modules to 1, and T-4694's close just now ran one module in 36 s [tree 55dd51e907a5] (2026-11-15T08:37:47Z)
- (audit edge) `self: read the diff: cli.affected drops changed test .py files from the run-cache and co-change inputs and finds real importers by AST; ran test_close_affected_narrow in the lane and the train's gate passed with it` → a helper test module imported by other tests still pulls its importers (AST read); a changed non-test file is unaffected [tree 55dd51e907a5] (2026-11-15T08:37:47Z)
## Log
- 2026-11-15T02:45:41Z created
- 2026-11-15T03:59:15Z planned: it has criteria and steps
- 2026-11-15T03:59:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4684.builder.md
- 2026-11-15T03:59:37Z focused
- 2026-11-15T03:59:37Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-15T04:11:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T08:31:08Z merged worktree-agent-a493d15e7ccfd9427 in merge train
- 2026-11-15T08:31:21Z land: close refused: T-4684 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; its lane is kept @ c39f36f526a9 20c790330 c96bb9e24017
- 2026-11-15T09:05:09Z done
- 2026-11-15T09:21:57Z verified: green on 0c4ae84ae; test_train_machine_first.MachineLine failed only inside the full suite, green alone (flaky)
- 2026-11-16T08:37:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a493d15e7ccfd9427
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4600 [PERFORMANCE M, done, 1 steps] PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a… — lesson: A reuse key built from the whol…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4625 [PERFORMANCE M, done, 2 steps] A close's linked-test set is computed from the task's old base, so it counts code other… — lesson: A diff from a task's recorded ba…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: A changed test module now affects itself and its real importers only, instead of the dozens of modules the run cache listed (T-4684).
TITLE: A changed test module affects itself only (T-4684).
LESSON: A "file read whole" record says nothing about a test file, because no code imports a test; narrow by real imports, never by name shape or read records.
NUMBERS: affected modules for a change to only test_stale_git_lock.py: 64 → 1 (cli.affected only=…, measured in the lane); helpers.py: 559 → 548.
DOCS: docs/map/ops-2.md.
WHY-NOT-CAUGHT: no test pinned the affected set of a test-only change; test_close_own_change covered only the landed-range case (T-4625).
## Measurements
affected modules for a change to only test_stale_git_lock.py: 64 → 1 (cli.affected only=…, measured in the lane); helpers.py: 559 → 548.
## Why not caught
no test pinned the affected set of a test-only change; test_close_own_change covered only the landed-range case (T-4625).
## Lessons
- a test file is its own affected set unless another test imports it
## Files touched
- plugin/tests/test_zz_probe.py
- plugin/tests/test_close_affected_narrow.py
- plugin/lib/sampo/cli.py
- docs/map/ops-2.md
