---
id: T-8101
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus.py]
depends_on: []
source: discovered
created: 2026-11-29T17:07:24Z
updated: 2026-11-29T18:20:05Z
asked: derived
builder_model: local
builder_local: jarvis
base: 6210503bf3c63c9d8daf267a1490d48c5b948114
base_tree: b5ae4b72bb925793dd46898dea42ff5ecdaa7af3
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-29T17:11:48Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus.py]
builder_returned: 2026-11-29T17:19:38Z
returned_tip: 3e195443c14cb4255ee5b1f47721e6523fb2248e
pilot_for: 2026-11-29T17:19:38Z
review_tree: c7ac32c0e638
reviewed_tip: 3e195443c14cb4255ee5b1f47721e6523fb2248e
ptier: small
ptier_why: claimed S
accepted_tip: 3e195443c14cb4255ee5b1f47721e6523fb2248e
accepted_at: 1795973185.5
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T17:19:38Z
pilot_done_tip: 1f5107be0cffb4d59fcde1190a63101e3193ed3a
pilot_done_at: 2026-11-29T17:26:27Z
lane_stop: merged 2026-11-29T18:17:40Z
verified: strong
---
# FIX: a file lease never blocks a lane from resolving its own merge conflict: an edit to a file unmerged in the editing worktree's index passes, and takes no lease
## Raw request
> FIX: a file lease never blocks a lane from resolving its own merge conflict: an edit to a file unmerged in the editing worktree's index passes, and takes no lease
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane mid-merge edits (Edit and Write) a file unmerged in its own index while another task's lease covers it: allowed; a file not unmerged is still refused; after_edit takes no lease on an unmerged file — verify with `python3 plugin/tests/run.py test_bus -k unmerged`
- [x] existing lease tests stay green — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: in plugin/tests/test_bus.py, a repo with a real conflicted merge (git merge leaving the file unmerged, git ls-files -u non-empty); another task holds a symbol lease and a ::* lease on it; conflict() returns None for that path, and a clean file in the same tree is still refused
2. [x] fix in plugin/lib/sampo/bus.py conflict(): only after held is non-empty (no subprocess on the common path), drop the block when git -C p.root ls-files -u -- rel lists the path; same check in after_edit so a merge resolution takes no lease
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_bus -k unmerged` → ✗ exit 1 · run.py: no test matches test_bus with -k unmerged [ran] [world c30dcdb9a4] (2026-11-29T17:08:37Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k unmerged` → exit 0 · Ran 4 tests in 8.7s (1 jobs, 16 at a time; slowest: UnmergedLease 2s; cpu 6.8 s) / OK [ran] [tree c7ac32c0e638] [world c30dcdb9a4] (2026-11-29T17:12:32Z)
- (step 2) `python3 plugin/tests/run.py test_bus -k unmerged` → exit 0 · Ran 4 tests in 8.7s (1 jobs, 16 at a time; slowest: UnmergedLease 2s; cpu 6.8 s) / OK [ran] [tree c7ac32c0e638] [world c30dcdb9a4] (2026-11-29T17:12:32Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k unmerged` → ✗ exit 1 · Ran 4 tests in 30.3s (1 jobs, 16 at a time; slowest: UnmergedLease 2s; cpu 2.5 s; waited 25 s of 30 s wall for a slot (83%), 25 s summed over jobs) / FAILED (1 classes: test_bus.UnmergedLease) [ran] [tree 9d059c824c92] [world c30dcdb9a4] (2026-11-29T17:13:10Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k unmerged` → exit 0 · Ran 4 tests in 23.9s (1 jobs, 16 at a time; slowest: UnmergedLease 2s; cpu 2.6 s; waited 20 s of 24 s wall for a slot (84%), 20 s summed over jobs) / OK [ran] [tree c7ac32c0e638] [world c30dcdb9a4] (2026-11-29T17:13:38Z)
- (step 1) `python3 plugin/tests/run.py test_bus -k unmerged` → exit 0 · Ran 4 tests in 23.9s (1 jobs, 16 at a time; slowest: UnmergedLease 2s; cpu 2.6 s; waited 20 s of 24 s wall for a slot (84%), 20 s summed over jobs) / OK [ran] [tree c7ac32c0e638] [world c30dcdb9a4] (2026-11-29T17:13:38Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 97 tests in 158.4s (75 jobs, 16 at a time; slowest: Approvals 4s, Conductor 4s, Bus 3s; cpu 82.6 s; waited 120 s of 158 s wall for a slot (75%), 1000 s summed over jobs); 31 more green in the cache / OK [ran] [tree c7ac32c0e638] [world c30dcdb9a4] (2026-11-29T17:16:19Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k unmerged` → exit 0 · Ran 4 tests in 28.7s (1 jobs, 16 at a time; slowest: UnmergedLease 4s; cpu 2.7 s; waited 20 s of 29 s wall for a slot (70%), 20 s summed over jobs) / OK [ran] [tree c7ac32c0e63898468326484b84a42073af98e12c] [world c30dcdb9a4] (2026-11-29T17:22:57Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 88 tests in 164.9s (67 jobs, 16 at a time; slowest: Watch 14s, Conductor 11s, UnmergedLease 9s; cpu 85.5 s; waited 79 s of 165 s wall for a slot (48%), 997 s summed over jobs; left free slots to others: a priority run 1 s of 165 s wall); 40 more green in the cache / OK [ran] [tree c7ac32c0e63898468326484b84a42073af98e12c] [world c30dcdb9a4] (2026-11-29T17:22:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c7ac32c0e638] (2026-11-29T17:26:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c7ac32c0e638] (2026-11-29T17:26:17Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k unmerged` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: UnmergedLease 1s; cpu 2.0 s) / OK [ran] [tree 6eb65d93a204] [world c30dcdb9a4] (2026-11-29T18:19:42Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 100 tests in 96.2s (85 jobs, 16 at a time; slowest: Bus 19s, UnmergedLease 11s, SameTaskLease.test_a_persons_take_from_a_linked_worktree_no_brief_names_is_tagged_take 9s; cpu 83.7 s; waited 46 s of 96 s wall for a slot (48%), 323 s summed over jobs); 9 more green in the cache / OK [ran] [tree 6eb65d93a204] [world c30dcdb9a4] (2026-11-29T18:19:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e195443c1)` → as recorded before the merge, after lane tip 3e195443c1 [tree 6eb65d93a204] (2026-11-29T18:19:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e195443c1)` → as recorded before the merge, after lane tip 3e195443c1 [tree 6eb65d93a204] (2026-11-29T18:19:42Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e195443c1)` → as recorded before the merge, after lane tip 3e195443c1 [tree 6eb65d93a204] (2026-11-29T18:19:42Z)
## Log
- 2026-11-29T17:07:24Z created
- 2026-11-29T17:08:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8101.builder.md
- 2026-11-29T17:11:48Z focused
- 2026-11-29T17:11:48Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-29T17:11:59Z focused
- 2026-11-29T18:17:40Z merged worktree-agent-a1fe45e1cb825a498 in merge train
- 2026-11-29T18:19:48Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T18:19:52Z done
- 2026-11-29T18:19:52Z land: close commit pending
- 2026-11-29T18:20:03Z committed 20d40050e8 (1 file)
- 2026-11-29T18:20:04Z land: close committed
- 2026-11-29T18:20:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1fe45e1cb825a498
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-5859 [PERFORMANCE M, active, 3 steps] A land resolves small merge conflicts in the train with a local model instead of parking the lane
- T-6238 [FEATURE M, done, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself… — lesson: A lease rule that exempts one session nee…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bus.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/bus.py
- plugin/tests/test_bus.py
