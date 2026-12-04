---
id: T-9678
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T20:58:26Z
updated: 2026-12-03T05:53:45Z
asked: derived
builder_model: haiku
lane_branch: foreman/T-9678
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-02T04:38:49Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
review_tree: b5f63c4c1cc7
changes_asked: a0361c92dfb7443dc
changes_asked_at: 2026-12-02T05:17:19Z
changes_asked_tree: b5f63c4c1cc7
run_kept: ~/.claude/foreman.lanes/T-9678
resume_model: sonnet
builder: 2026-12-03T05:53:45Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Done-not-landed, stop it: lanes.remove and its sweeps drop the lane of a done task whose kept branch adds code the trunk lacks; keep it and hand it to the land instead (part of T-9670)
## Raw request
> Done-not-landed, stop it: lanes.remove and its sweeps drop the lane of a done task whose kept branch adds code the trunk lacks; keep it and hand it to the land instead (part of T-9670)
## Interpretation
Reading 1 (taken): a run worker finishes a task inside its lane (status done, commits on foreman/T-N), then lanes.remove (lanes.py:11451) drops the lane with 'branch kept: not merged' and no land ever takes it; 45 done tasks' code never reached the trunk this way. The removal must keep such a lane and hand it to the land. Reading 2 (ruled out): the in-lane close is the bug and should refuse until the land merges; ruled out as this task's fix because the close records evidence the land needs, and refusing it would stall run workers; the guard at removal covers every path that drops a lane.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Removing the lane of a done task whose branch adds content to the trunk is refused; the lane is kept and marked for the land — verify with `python3 plugin/tests/run.py test_lanes -k DoneUnlanded`
- [ ] A done task whose branch is already on the trunk (or adds nothing) still has its lane removed — verify with `python3 plugin/tests/run.py test_lanes -k DoneUnlanded`
## Non-goals
## Approach (options → choice → why)
1. Guard lanes.remove: when the task is done and git merge-tree --write-tree of trunk and branch differs from the trunk tree, refuse removal, keep the lane and mark it built so the land merges it; likely outcome: the next land takes these lanes like any other. 2. Use what exists: the land's --merged path already closes lanes whose tips are on the trunk; extend the land to also merge lanes of done tasks; fails if: removal still runs first and the lane is gone. 3. Make the in-lane close leave the task at built, not done, until the merge; fails if: other code reads done as the end of a run worker's job and stalls. 4. Do less: log a warning on removal; fails if: nobody reads it, as with the 80 lost now. Choice 1 (70%): one guard at the single removal point catches every caller.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6548, T-6559.
## Execution prompt
## Steps
1. [x] Failing tests on a fixture repo: a done task with a lane branch that adds a file, and one already merged
2. [x] Guard in lanes.remove (lanes.py:11451): git merge-tree --write-tree against the trunk decides adds vs no-op; adds keeps the lane, marks it built for the land and logs why
## Resume here
<!-- auto -->
- 2026-12-02T05:16:15Z steps 2/2 done
- git: foreman/T-9678; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → ✗ exit 1 · run.py: no test matches test_lanes with -k DoneUnlanded [ran] [world c30dcdb9a4] (2026-12-01T21:01:50Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → ✗ exit 1 · run.py: no test matches test_lanes with -k DoneUnlanded [ran] [world c30dcdb9a4] (2026-12-01T21:01:50Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -60` → exit 0 · Ran 3 tests in 12.4s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.5 s; waited 8 s of 12 s wall for a slot (65%), 8 s summed over jobs) / OK [ran] [tree 73e30116c3a9] [world c30dcdb9a4] (2026-12-02T04:41:22Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -60` → exit 0 · Ran 3 tests in 12.4s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.5 s; waited 8 s of 12 s wall for a slot (65%), 8 s summed over jobs) / OK [ran] [tree 73e30116c3a9] [world c30dcdb9a4] (2026-12-02T04:41:22Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -60` → exit 0 · Ran 3 tests in 12.4s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.5 s; waited 8 s of 12 s wall for a slot (65%), 8 s summed over jobs) / OK [ran] [tree 73e30116c3a9] [world c30dcdb9a4] (2026-12-02T04:41:22Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -40` → ✗ exit 1 · Ran 4 tests in 14.6s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.7 s; waited 7 s of 15 s wall for a slot (51%), 7 s summed over jobs) / FAILED (1 classes: test_lanes.DoneUnlanded) [ran] [tree 1f51d565c38e] [world c30dcdb9a4] (2026-12-02T04:42:13Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -40` → ✗ exit 1 · Ran 4 tests in 14.6s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.7 s; waited 7 s of 15 s wall for a slot (51%), 7 s summed over jobs) / FAILED (1 classes: test_lanes.DoneUnlanded) [ran] [tree 1f51d565c38e] [world c30dcdb9a4] (2026-12-02T04:42:13Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -30` → ✗ exit 1 · Ran 4 tests in 47.4s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 2.9 s; waited 40 s of 47 s wall for a slot (85%), 40 s summed over jobs) / FAILED (1 classes: test_lanes.DoneUnlanded) [ran] [tree 18ff7718f29c] [world c30dcdb9a4] (2026-12-02T04:43:06Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -30` → ✗ exit 1 · Ran 4 tests in 47.4s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 2.9 s; waited 40 s of 47 s wall for a slot (85%), 40 s summed over jobs) / FAILED (1 classes: test_lanes.DoneUnlanded) [ran] [tree 18ff7718f29c] [world c30dcdb9a4] (2026-12-02T04:43:06Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → ✗ exit 1 · Ran 4 tests in 7.4s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.6 s) / FAILED (1 classes: test_lanes.DoneUnlanded) [ran] [tree 18ff7718f29c] [world c30dcdb9a4] (2026-12-02T04:43:20Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: " | tail -8` → exit 0 · Ran 4 tests in 4.2s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.8 s) / OK [ran] [tree 6e2f9c0bed76] [world c30dcdb9a4] (2026-12-02T04:43:48Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: " | tail -8` → exit 0 · Ran 4 tests in 4.2s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.8 s) / OK [ran] [tree 6e2f9c0bed76] [world c30dcdb9a4] (2026-12-02T04:43:48Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | grep -v "^run.py: " | tail -8` → exit 0 · Ran 4 tests in 4.2s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.8 s) / OK [ran] [tree 6e2f9c0bed76] [world c30dcdb9a4] (2026-12-02T04:43:48Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → exit 0 · Ran 4 tests in 3.4s (1 jobs, 14 at a time; slowest: DoneUnlanded 2s; cpu 2.5 s) / OK [ran] [tree 6e2f9c0bed76] [world c30dcdb9a4] (2026-12-02T04:45:48Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 5.6s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 3.4 s) / FAILED (1 classes: test_lanes.DoneUnlanded) [ran] [tree ca2b7ad1e543] [world c30dcdb9a4] (2026-12-02T05:01:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 5.6s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 3.4 s) / FAILED (1 classes: test_lanes.DoneUnlanded) [ran] [tree ca2b7ad1e543] [world c30dcdb9a4] (2026-12-02T05:01:31Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → ✗ exit 1 · Ran 6 tests in 15.0s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 8.4 s) / FAILED (1 classes: test_lanes.DoneUnlanded) (start tree + this task's tests) [ran] [tree b5f63c4c1cc7] [world c30dcdb9a4] (2026-12-02T05:13:25Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → exit 0 · Ran 6 tests in 5.1s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 3.1 s) / OK [ran] [tree b5f63c4c1cc7] [world c30dcdb9a4] (2026-12-02T05:13:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → exit 0 · Ran 7 tests in 5.1s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 3.4 s) / OK [ran] [tree e99996464af1] [world c30dcdb9a4] (2026-12-02T05:31:40Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → exit 0 · Ran 7 tests in 4.9s (1 jobs, 14 at a time; slowest: DoneUnlanded 3s; cpu 3.3 s) / OK [ran] [tree e99996464af1] [world c30dcdb9a4] (2026-12-02T05:31:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → ✗ exit 1 · run.py: no test matches test_lanes with -k DoneUnlanded [ran] [world c30dcdb9a4] (2026-12-03T05:53:13Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k DoneUnlanded` → ✗ exit 1 · run.py: no test matches test_lanes with -k DoneUnlanded [ran] [world c30dcdb9a4] (2026-12-03T05:53:13Z)
## Log
- 2026-12-01T20:58:26Z created
- 2026-12-01T21:02:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9678.builder.md
- 2026-12-02T04:38:43Z lane: ~/.claude/foreman.lanes/T-9678 on foreman/T-9678
- 2026-12-02T04:38:49Z focused
- 2026-12-02T04:38:49Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-02T05:13:44Z NUMBERS: none: one rev-parse and at most one merge-tree per done lane at removal, not a hot path
- 2026-12-03T04:43:59Z blocked: T-9678 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T05:38:45Z (?); attempt 2 at 2026-12-02T17:15:48Z (?)
- 2026-12-03T05:48:17Z lane removed: ~/.claude/foreman.lanes/T-9678 (branch foreman/T-9678 kept: not merged)
- 2026-12-03T05:49:44Z unblocked
- 2026-12-03T05:53:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9678.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- decision 2026-12-01: [confidence: 80%] [revisit: after 2026-12-15] T-9304: a queued task whose own merge is on trunk stays active for a hand close when its lane is remov…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
