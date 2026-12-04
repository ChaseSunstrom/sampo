---
id: T-9588
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T16:48:53Z
updated: 2026-12-01T19:24:04Z
asked: derived
base: d5715ab9743458fcf2531bdaf5cf6d454d35ee33
base_tree: 01a21726bd01d4a30f195d5b4b4c269cbba77979
reviewed_tip: f06a555f29c00a56a3959e246afe8e5486ad80fa
ptier: small
ptier_why: claimed S
accepted_tip: f06a555f29c00a56a3959e246afe8e5486ad80fa
accepted_at: 1796145021.3
lane_stop: merged 2026-12-01T18:25:48Z
verified: strong
unproven: [meaning]
---
# Trunk red test_core.LazyPatterns: core.py:12392 _UT_RUN is a module-level re.compile…
## Raw request
> FIX: trunk red test_core.LazyPatterns: core.py:12392 _UT_RUN is a module-level re.compile from T-8419 (use c.lazy); 4th time this class landed (T-5888, T-6067, T-7358): find why the train's gates let a LazyPatterns red merge
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_core.LazyPatterns is green: no module-level re.compile at import — verify with `python3 plugin/tests/run.py test_core -k LazyPatterns`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] core.py _UT_RUN becomes c.lazy(...) like the other deferred patterns
2. [x] Read the T-8419 train's gate record: why LazyPatterns did not stop the merge; capture the gap
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → ✗ exit 1 · Ran 3 tests in 9.2s (1 jobs, 14 at a time; slowest: LazyPatterns 0s; cpu 6.8 s) / FAILED (1 classes: test_core.LazyPatterns) (start tree + this task's tests) [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T16:50:00Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 8.4s (1 jobs, 14 at a time; slowest: LazyPatterns 0s; cpu 6.2 s) / OK [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T16:50:00Z)
- (step 1) `python3 plugin/tests/run.py test_core -k LazyPatterns test_verify_command` → ✗ exit 1 · run.py: no test matches test_verify_command with -k LazyPatterns [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T16:50:03Z)
- (step 1) `python3 plugin/tests/run.py test_core -k LazyPatterns && python3 plugin/tests/run.py test_verify_command` → exit 0 · Ran 15 tests in 23.4s (2 jobs, 14 at a time; slowest: BuilderReturnGaps 1s, VerifyCommandGaps 1s; cpu 13.5 s) / OK [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T16:50:39Z)
- (step 2) `jq -r 'select(.state=="pending") | if .after_reverts then "requeued" else "plain" end' ~/.claude/foreman/state/projects/foreman-4a056f/postmerge/*.json | sort | uniq -c` → exit 0 · 78 plain / 611 requeued [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T17:00:13Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → ✗ exit 1 · Ran 3 tests in 11.0s (1 jobs, 14 at a time; slowest: LazyPatterns 0s; cpu 6.9 s) / FAILED (1 classes: test_core.LazyPatterns) (start tree + this task's tests) [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T17:07:24Z)
- `python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 24.3s (1 jobs, 14 at a time; slowest: LazyPatterns 0s; cpu 1.6 s; waited 20 s of 24 s wall for a slot (80%), 20 s summed over jobs) / OK [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T17:07:24Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 5.8s (1 jobs, 14 at a time; slowest: LazyPatterns 2s; cpu 1.6 s) / OK [ran] [tree d9aba956aac9] [world c30dcdb9a4] (2026-12-01T17:09:58Z)
- (audit self) `read the one-line diff: re.compile to core.lazy, same pattern text; its one user _ut_misses calls finditer, which lazy proxies; ran test_core -k LazyPatterns (red on start tree, green now) and test_verify_command (OK)` → no findings [tree d9aba956aac9] (2026-12-01T17:10:16Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k LazyPatterns` → exit 0 · Ran 3 tests in 3.8s (1 jobs, 14 at a time; slowest: LazyPatterns 0s; cpu 1.8 s) / OK [ran] [tree db5a0b9d47c1] [world c30dcdb9a4] (2026-12-01T18:26:15Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f06a555f29)` → as recorded before the merge, after lane tip f06a555f29 [tree db5a0b9d47c1] (2026-12-01T18:26:15Z)
## Log
- 2026-12-01T16:48:53Z created
- 2026-12-01T16:49:17Z planned: it has criteria and steps
- 2026-12-01T16:49:19Z set tier=S
- 2026-12-01T16:49:22Z lane: ~/.claude/foreman.lanes/T-9588 on foreman/T-9588
- 2026-12-01T17:00:16Z step 2: the train's gate deferred test_core to the post-merge verify; that verify is stalled (686 pending, 609 requeued with after_reverts walk one full suite each, ~6 settled in 16 h), so the LazyPatterns red was never judged. Gap filed as T-9594 (urgent, builder out).
- 2026-12-01T18:25:48Z merged foreman/T-9588 in merge train
- 2026-12-01T18:26:30Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T18:26:38Z done
- 2026-12-01T18:26:38Z land: close commit pending
- 2026-12-01T19:24:01Z committed f7ed2c4897 (1 file)
- 2026-12-01T19:24:03Z land: close committed
- 2026-12-01T19:24:04Z lane removed: ~/.claude/foreman.lanes/T-9588
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 core.py _UT_RUN becomes c.lazy(...) like the other deferred patterns
## Files touched
- plugin/lib/sampo/core.py
