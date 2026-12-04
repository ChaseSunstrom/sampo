---
id: T-3679
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T17:42:01Z
updated: 2026-11-08T20:36:15Z
base: 9d8dfff0dd12918dbdf3637b24a703de7f115e3a
base_tree: 05c23103dc92b2dbb8fd0869adcc23821213590b
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T17:43:00Z
plan0_scope: []
lane_stop: merged 2026-11-07T18:12:40Z
lane_verified: 6de123df3dff70a62fda7ccd10b6323f6b106cd9
inferred_deps: [T-3670]
inferred_why: T-3670: named in its request
verified: strong
---
# Forward fix: test_firewall.OutlineFirst still expects the old outline's 'def handler_0'; T-3670's compact outline drops the def prefix, and its train's affected gate (15 modules) didn't pick test_firewall, so build went red
## Raw request
> Forward fix: test_firewall.OutlineFirst still expects the old outline's 'def handler_0'; T-3670's compact outline drops the def prefix, and its train's affected gate (15 modules) didn't pick test_firewall, so build went red
## Interpretation
Reading 1 (chosen): the test pins the old outline row format; T-3670 deliberately packs names without the def prefix, so the assertion moves to the new format and also checks the line cap. Reading 2 (ruled out): restore the def prefix: it widens every packed cell for no reader's gain.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_firewall.OutlineFirst passes on the compact outline — verify with `python3 plugin/tests/run.py test_firewall test_outline_first`
## Non-goals
## Approach (options → choice → why)
1) update the assertion to 'handler_0' and the packed form; likely outcome: green, still pins that names are listed; fails if: another test pins the old rows. 2) use what exists: test_outline_first already pins the new format; drop the duplicate assertion; fails if: test_firewall's end-to-end hook path loses its check. 3) do less: delete the test; fails if: the hook's end-to-end path goes unpinned. Choice 1 (90%)
## Risks and rollback
## Execution prompt
## Steps
1. [x] update the assertion to the packed outline's names
## Resume here
## Docs impact
none: the diff touches no README, MASTER.md or docs/ file.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_firewall test_outline_first` → exit 0 · Ran 7 tests in 2.7s (3 jobs, 16 at a time; slowest: OutlineFirst 0s, OutlineFirst 0s, ReadHookSafety 0s) / OK [ran] [tree 420343dd81e5] [world 2f1906870a] (2026-11-07T17:43:18Z)
- (audit self) `Read the lane's net diff (foreman/T-3679 tip 12229cf87): test_firewall.OutlineFirst now asserts the packed row '1 handler_0 · ', a 'more' count and at most 8 lines, replacing the old 'def handler_0/79' asserts; re-landed T-3670 hooks._outline_first (OUTLINE_ROWS 6, def prefix stripped, allow_large skips the outline) and the sampo-fast hash for it; test_outline_first.py pins the 8-line cap, 160-char lines and allow_large. Checked the pack loop edge cases (break on full rows, 'N more' count), the exact-sid regex guard is unchanged, and the evidence run (test_firewall test_outline_first, 7 tests OK) matches the acceptance command.` → no issues [tree 281b9f00f686] (2026-11-08T04:21:54Z)
- `python3 plugin/tests/run.py test_firewall` → ✗ exit 1 · Ran 5 tests in 206.4s (2 jobs, 16 at a time; slowest: OutlineFirst 5s, ReadHookSafety 2s) / FAILED (1 classes: test_firewall.OutlineFirst) (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T15:56:37Z)
- `python3 plugin/tests/run.py test_firewall` → exit 0 · Ran 5 tests in 61.5s (2 jobs, 16 at a time; slowest: OutlineFirst 5s, ReadHookSafety 1s; cpu 4.5 s) / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T15:56:37Z)
- `python3 plugin/tests/run.py test_outline_first test_firewall` → ✗ exit 1 · Ran 7 tests in 6.7s (3 jobs, 16 at a time; slowest: OutlineFirst 0s, OutlineFirst 0s, ReadHookSafety 0s) / FAILED (2 classes: test_firewall.OutlineFirst, test_outline_first.OutlineFirst) (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:04Z)
- `python3 plugin/tests/run.py test_outline_first test_firewall` → exit 0 · Ran 4 tests in 2.6s (4 jobs, 16 at a time; slowest: OutlineFirst.test_a_compaction_resets_it 0s, OutlineFirst.test_a_range_a_small_file_or_another_agent_reads 0s, OutlineFirst.test_a_first_full_read_o [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:04Z)
- (ac 1) `python3 plugin/tests/run.py test_firewall test_outline_first` → exit 0 · Ran 5 tests in 86.6s (2 jobs, 16 at a time; slowest: OutlineFirst 1s, ReadHookSafety 0s; cpu 4.6 s); 2 more green in the cache / OK [ran] [tree 8b8aeef4074a] [world 3c28630d6b] (2026-11-08T20:35:11Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 8b8aeef4074a] [world 3c28630d6b] (2026-11-08T20:35:11Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 12229cf87)` → as recorded before the merge, after lane tip 12229cf87 [tree 8b8aeef4074a] (2026-11-08T20:35:11Z)
## Log
- 2026-11-07T17:42:01Z created
- 2026-11-07T17:42:09Z set approved=True
- 2026-11-07T17:42:55Z lane: ~/.claude/foreman.lanes/T-3679 on foreman/T-3679
- 2026-11-07T17:43:00Z focused
- 2026-11-07T17:43:00Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T18:12:40Z merged foreman/T-3679 in merge train
- 2026-11-07T18:21:05Z verified: the full suite is green on 56e12bdb8, which contains 6de123df3
- 2026-11-08T17:55:06Z close-prep: recorded red-green proof (test_outline_first + test_firewall)
- 2026-11-08T20:35:23Z done
- 2026-11-08T20:36:15Z lane removed: ~/.claude/foreman.lanes/T-3679
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-2748 [CLEAN M, done, 4 steps] Internals become Sampo (T-2742 step 4): plugin/lib/fmX.py moves to the package plugin/lib/sampo/ under the decided map, each old fmX.py s…
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: The big-file read outline test now checks the short packed outline (names several per line, at most 8 lines), so the build stays green after the outline was shortened. (T-3679)
TITLE: test_firewall: pin the packed big-file outline, not the old def rows (T-3679)
LESSON: When a change alters an output format, grep the tests that pin the old format across all modules, not only the ones the affected gate picks.
NUMBERS: none: test fix, not a performance change; the brief's evidence is 7 tests OK.
DOCS: none: the diff touches no README, MASTER.md or docs/ file.
## Measurements
none: test fix, not a performance change; the brief's evidence is 7 tests OK.
## Lessons
- When a change alters an output format, grep the tests that pin the old format across all modules, not only the ones the affected gate picks.
## Files touched
- plugin/tests/test_firewall.py
- plugin/tests/test_outline_first.py
