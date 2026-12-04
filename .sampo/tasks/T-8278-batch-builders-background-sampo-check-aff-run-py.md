---
id: T-8278
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/run.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_recover.py, plugin/tests/test_fast_equiv.py, plugin/lib/sampo/foresight.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:06Z
updated: 2026-12-02T19:10:09Z
asked: derived
batch: [T-3925, T-6138, T-6425, T-7263, T-7682, T-7683, T-7877, T-8256]
inferred_deps: [T-5501, T-6736, T-7909]
inferred_why: T-5501: named in its request; T-6736: named in its request; T-7909: named in its request
---
# Batch: Builders' background 'sampo check --aff…; run.py matches module arguments against…; Planner mis-sizes repo-wide …
## Raw request
> T-3925: Builders' background 'sampo check --affected --evidence ID' runs end with only their first stderr line and no result line, no process left (T-3270, T-3907 on 2026-11-08), so builders rerun them; find what kills or silences the run (harness teardown of a builder's background shell, run_command timeout, the CPU slot pool) and make the check always end with its ✓/✗ line or a reason
> T-6138: run.py matches module arguments against test names by substring: test_live test_live_page also runs test_readme_claims.test_live_sources_are_found (T-5549 builder), so criteria pull in unrelated tests; match module names exactly
> (a follow-up captured on T-5107)
> T-6425: Planner mis-sizes repo-wide mechanical renames: T-5501 (6 agent renames, 143 files) was M with predict_minutes 5; it ran 3 days of conflicts/resolves and a ~1 h lane whose gate runs almost the full suite. Size by touched-file count from a dry grep (over ~40 files → L, scripted sed + one commit, landed alone at a quiet point, gate = touched modules' tests not the linked full set).
> T-7263: FIX: sampo check --affected counts 0 changed files in a lane whose task's 'sampo lane start' ran over uncommitted edits: lanes.start records base_tree as the dirty tree, so the lane's own edits, committed later, read as unchanged (seen on a lane: base 78b719df9 + 3 committed files → 'No tests linked to the 0 changed file(s)'); a lane's dirty tree at start is its own work, so base_tree should be the base commit's tree there
> T-7682: the test run's state-marker check (T-4941) covers only the XDG and ~/.local/state names; the temp-dir fallbacks (core.py ~558, fastbuild.py ~267) and an os._exit path (run.py ~3351) skip it
> (a follow-up captured on T-6736)
> T-7683: test_core.LazyPatterns and test_speed_promises.SharedRunner are red at HEAD too (core.py _NO_FINDING at module level; speed budgets 150 vs 450 ms under load 27); not from T-6686
> (a follow-up captured on T-6736)
> T-7877: FIX: sampo check --affected in a lane worktree reports 0 changed files and runs nothing, so a lane cannot refresh its affected run (land says rerun it after the last commit).
> T-8256: the inherited-test hygiene check is red on trunk: test_recover.py RecoverFixture holds test_ methods (commit 211d529d7c, T-7793) so Recover and StuckRevert rerun them, and test_fast_equiv.py Own(Passthrough) lacks a 'reruns:' docstring (T-3815 test_inherited_test_methods_run_only_where_the_docstring_says_reruns)
> (a follow-up captured on T-7909)
## Interpretation
Eight batch members: T-3925 (a builder's background check --affected --evidence run ends without its verdict line), T-6138 (run.py matches module arguments by substring, so test_live also runs test_live_page), T-6425 (the planner sizes a repo-wide rename as M by hand), T-7263 (a lane started over uncommitted edits records the dirty tree as base_tree, so its own edits read as unchanged), T-7682 (the state-marker check covers only the XDG and ~/.local/state names, not the temp fallbacks or the os._exit path), T-7683 (test_core.LazyPatterns and test_speed_promises.SharedRunner red at HEAD), T-7877 (check --affected in a lane worktree counts 0 changed files), T-8256 (the inherited-test hygiene check is red on trunk). Reading 1: one batch, one plan read, one gate run and one review at close; each keeps its own criterion. Reading 2 (each alone) is ruled out: T-7263 and T-7877 share the check --affected changed-file path, and T-7682 and T-6138 share run.py, so separate lanes would collide in run.py and core.py.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3925: a background check --affected --evidence run always ends with its verdict line or a reason, also when its shell is torn down — verify with `python3 plugin/tests/run.py test_verify_check -k AlwaysEndsWithVerdict`
- [ ] T-6138: run.py matches a module argument against module names exactly, so test_live does not run test_live_page or test_readme_claims — verify with `python3 plugin/tests/run.py test_run -k ModuleArgsExact`
- [ ] T-6425: a repo-wide mechanical rename over about 40 or more files is sized L by a dry grep of touched files, not M by a hand estimate — verify with `python3 plugin/tests/run.py test_planning -k RenameSizedByFiles`
- [ ] T-7263: a lane started over uncommitted edits records the base commit's tree as base_tree, so its own committed edits count as changed — verify with `python3 plugin/tests/run.py test_lanes -k DirtyStartBaseTree`
- [ ] T-7682: the state-marker check also covers the temp-dir fallback names and the os._exit path — verify with `python3 plugin/tests/run.py test_run -k MarkerTmpFallbacks`
- [ ] T-7683: test_core.LazyPatterns and test_speed_promises.SharedRunner pass at HEAD under the same load — verify with `python3 plugin/tests/run.py test_core -k LazyPatterns`
- [ ] T-7877: sampo check --affected in a lane worktree counts the lane's changed files and runs their tests — verify with `python3 plugin/tests/run.py test_verify_check -k LaneWorktreeCountsFiles`
- [ ] T-8256: test_recover's RecoverFixture holds no test_ methods, and Own(Passthrough) in test_fast_equiv carries its reruns docstring, so the hygiene check passes on trunk — verify with `python3 plugin/tests/run.py test_suite_hygiene -k inherited_test_methods`
## Non-goals
## Approach (options → choice → why)
1. One lane, one builder pass over the eight members: a failing test per member first, then the fixes in brief order (the hygiene and run.py members first, since they are cheap and turn the gate's own output honest; then T-7263 and T-7877 on the affected path; T-6425 last). Fails if: the pass budget runs out with the run.py and hygiene members green and the sizing and affected-path members red, so the batch-overflow split must cut it. 2. Two lanes: lane A takes run.py and the test modules (T-3925, T-6138, T-7682, T-7683, T-8256), lane B takes lanes.py and the check --affected path (T-7263, T-7877, T-6425). Fails if: T-3925's verdict fix and T-7877 both touch the check --affected output, so the second merge needs a resolver pass. 3. Reuse what exists: run.py already has the substring-with-near-miss note (the fold in the -k check) and _marker_paths/real_markers (T-4941), and lanes._new_lane already reads HEAD and HEAD^{tree} as the start point (T-7390); extend those instead of new code. Likely outcome: T-6138 and T-7682 are a few lines each, and T-7263 is the HEAD^{tree} read applied on the dirty-start path. Choice 3 (66%): it reuses the start-point and marker code already tested. 4. Do less: fix only the gate-honesty members (T-3925, T-6138, T-7682, T-8256) and capture the lane-affected members (T-7263, T-7877, T-6425). Likely outcome: lanes keep reporting 0 changed files and the planner keeps sizing renames as M. 5. Do nothing: keep the batch planned. Likely outcome: builders keep rerunning checks that end silent, and the gate keeps running linked tests that are not the change's. Choice 3 (66%).
## Risks and rollback
run.py is the test runner every gate uses: a change to -k matching or to the marker check changes which tests run for every task, so the full gate must run once at close. lanes._new_lane start point is read by focus, prove and evidence (core.py 1030, 1911): a base_tree change alters what every lane's check diffs against. The hygiene fix (T-8256) edits two test classes and must not drop a rerun the docstring names. Rollback: git revert of the single merge commit; no state migration. Scope is 6 files; the check --affected verdict path (T-3925, T-7877) and the sizing code (T-6425) may lie outside it, so the builder must name the file it actually edits before it edits it.
## Execution prompt
## Steps
1. [ ] T-3925: failing test in test_verify_check -k AlwaysEndsWithVerdict: a torn-down background run prints its verdict or a reason; then the verdict print in the check --affected path  <- CURRENT
2. [ ] T-6138: failing test in test_run -k ModuleArgsExact; then run.py module matching compares whole module names (the -k fold near-miss stays for test names)
3. [ ] T-8256: failing run of test_suite_hygiene -k inherited_test_methods; then remove the test_ methods from test_recover.py RecoverFixture and add the reruns: docstring to Own(Passthrough) in test_fast_equiv.py
4. [ ] T-7682: failing test in test_run -k MarkerTmpFallbacks; then _marker_paths and real_markers in run.py cover the temp-dir names and the os._exit path
5. [ ] T-7683: failing run of test_core -k LazyPatterns; then move _NO_FINDING in core.py out of module-level lazy setup, and give SharedRunner's budget the load-aware margin
6. [ ] T-7263: failing test in test_lanes -k DirtyStartBaseTree; then lanes._new_lane takes base_tree from the base commit when the tree is dirty
7. [ ] T-7877 and T-3925: failing tests (test_verify_check -k LaneWorktreeCountsFiles, -k AlwaysEndsWithVerdict); then the changed-file list and the verdict line on the affected path
8. [ ] T-6425: failing test in test_planning -k RenameSizedByFiles; then the sizing rule in foresight.py counts touched files from a dry grep
9. [ ] Full gate and one fm-reviewer pass once at close
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:06Z created
- 2026-12-01T03:30:17Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_fast_equiv.py', 'plugin/lib/sampo/foresight.py']
## Follow-ups captured
- [ ] FIX: movemod.py:242 sets res["run"] unconditionally; check its caller gates the runner on plugin/tests/run.py existing (T-6432 class: kith repos get 'No such file') (f-52b5e8ca discovered)
