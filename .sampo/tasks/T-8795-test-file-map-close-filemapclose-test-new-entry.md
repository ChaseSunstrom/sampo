---
id: T-8795
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T11:15:17Z
updated: 2026-12-03T18:37:21Z
asked: derived
---
# test_file_map_close.FileMapClose.test_new_entry_without_row_is_refused red on trunk:…
## Raw request
> FIX: test_file_map_close.FileMapClose.test_new_entry_without_row_is_refused red on trunk: _file_map_gaps returns [] (lane_base has no base in a non-git temp root after the T-8742 reflog change)
## Interpretation
Reading 1 (chosen): test_file_map_close.FileMapClose.test_new_entry_without_row_is_refused is red because the test fakes the task's start with mock task_base, but cli._file_map_gaps now reads c.lane_base (T-7297), which in a non-git temp root finds no start and returns None, so the gate returns [] early; the test's fixture is stale, the gate is right. Reading 2 (ruled out): the gate should fall back to task_base when lane_base answers None in a non-git root, because a close in a real repo always has a git root (the gate already skips with no git root) and lane_base's own last line already falls back to _task_start; changing core.lane_base for a test fixture would widen a gate used by every close.
## Assumptions (confidence)
## Acceptance criteria
- [ ] FileMapClose.test_new_entry_without_row_is_refused passes and its three siblings stay green — verify with `python3 plugin/tests/run.py test_file_map_close -k FileMapClose`
- [ ] The gate still ignores a plugin entry only trunk added in a real lane — verify with `python3 plugin/tests/run.py test_close_gates -k test_the_file_map_gate_ignores_a_plugin_entry_only_trunk_added`
## Non-goals
## Approach (options → choice → why)
Option 1: patch cli.c.lane_base in the test's gaps() helper next to the task_base patch, so the helper stands in for the base the gate really reads; likely outcome: the red test passes, the other three stay green, no product code touched. Option 2: use-what-exists: build a real git repo in the fixture (git init, one commit, meta base) so lane_base answers truthfully; likely outcome: passes but spawns git in every test and is slower and more fragile on a loaded box. Option 3: do-less: delete the test; fails if: it drops the only proof a new plugin entry without a map row is refused. Option 4: make _file_map_gaps call c.task_base; fails if: it reverts T-7297, where a lane that merged trunk must read its own change only, and the sibling test in test_close_gates would go red. Choice 1 (80%): smallest change, product behaviour unchanged, fixture matches what the code reads.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Confirm red: run test_file_map_close and read the AssertionError 0 != 1; trace _file_map_gaps to c.lane_base returning None in the non-git temp root  <- CURRENT
2. [ ] In plugin/tests/test_file_map_close.py gaps(), patch cli.c.lane_base to return a base beside the task_base patch, with a one-line comment naming the reason (T-7297 reads lane_base)
3. [ ] Run test_file_map_close and the test_close_gates file-map test; confirm green, then close with the audit
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_file_map_close -k FileMapClose` → ✗ exit 1 · Ran 4 tests in 9.9s (1 jobs, 16 at a time; slowest: FileMapClose 0s; cpu 7.0 s) / FAILED (1 classes: test_file_map_close.FileMapClose) [ran] [world c30dcdb9a4] (2026-12-03T18:37:21Z)
## Log
- 2026-11-30T11:15:17Z created
## Follow-ups captured
