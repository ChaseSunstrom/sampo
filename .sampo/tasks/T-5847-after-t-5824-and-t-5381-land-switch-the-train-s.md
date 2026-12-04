---
id: T-5847
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T12:25:57Z
updated: 2026-12-03T08:03:22Z
asked: derived
---
# After T-5824 and T-5381 land: switch the train's _union_tests and map-move writes to…
## Raw request
> After T-5824 and T-5381 land: switch the train's _union_tests and map-move writes to train._write_plain (T-5836's lstat + realpath + O_NOFOLLOW helper), with a symlink test for each
## Interpretation
Reading 1 (chosen): trunk already routes both train unions through train._write_plain (_union_map at train.py:669, _union_files at train.py:1120, T-5836); the map-move/_union_map side has symlink tests (test_lane_train.py test_union_symlink_*), but the .py union (_union_files, the old _union_tests) has none, so add the missing symlink tests for it and fix any write path that still bypasses _write_plain. Reading 2 (ruled out): rewrite the writers again, because grep shows both already call _write_plain and the map move (T-5381) has nothing else to switch.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose conflicted .py file is a symlink (leaf, or its parent folder) to a file outside the scratch tree is refused by _union_files and the outside file is unchanged — verify with `python3 plugin/tests/run.py test_lane_train -k union_files_symlink`
## Non-goals
## Approach (options → choice → why)
Option 1: add test_union_files_symlink_* tests to Train in plugin/tests/test_lane_train.py (leaf link, parent folder link, end-to-end lane with a linked .py), build a .py conflict like union_conflict does; likely outcome: pins the guard, green if _union_files is already safe. Option 2: use-what-exists: reuse union_conflict/_write_plain and the T-5836 test shapes; likely outcome: same as 1 with little new code. Option 3: do-less: close as done because T-5836 covered it; fails if: a later edit to _union_files drops the link check, nothing would turn red. Option 4: rewrite writers into one shared function; fails if: _union_map and _union_files already share _write_plain, so it is churn. Choice 2 (85%): add the missing tests on the existing helpers, touching train.py only if a test finds a bypass.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing-or-pinning tests test_union_files_symlink_leaf_is_refused_and_the_target_unchanged and _parent_folder_ in Train (plugin/tests/test_lane_train.py), with a helper building a three-stage .py insertion conflict in a temp worktree like union_conflict; call train._union_files(wt, [file]) and assert None and the outside file unchanged  <- CURRENT
2. [ ] Add test_union_files_symlink_a_lane_whose_py_file_is_a_link_parks_and_the_target_is_unchanged mirroring the map lane test (two lanes, plugin/tests/test_thing.py turned into links, self.train(...), outside files unchanged, lane not merged)
3. [ ] Run the -k union_files_symlink tests; if any is red fix _union_files in plugin/lib/sampo/train.py so every write goes through _write_plain, then run -k union_symlink to confirm the map tests stay green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k union_files_symlink` → ✗ exit 1 · run.py: no test matches test_lane_train with -k union_files_symlink [ran] [world c30dcdb9a4] (2026-12-03T08:03:22Z)
## Log
- 2026-11-22T12:25:57Z created
## Follow-ups captured
