---
id: T-9253
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/foldpage.py, plugin/tests/test_concerns_hold.py, plugin/tests/test_stop_fixes.py]
depends_on: []
source: user
created: 2026-12-01T05:04:51Z
updated: 2026-12-01T05:55:40Z
asked: derived
lane: ~/.claude/foreman.lanes/T-4483
lane_branch: foreman/T-4483
base: 99974f61d06baa106df7947ecbf9d565a45f79bd
base_tree: 6d68d7f66fe22de1996d536e4703db613149eed7
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-01T05:04:55Z
plan0_scope: []
plan_verify: [python3 -m unittest plugin.tests.test_concerns_hold, python3 plugin/tests/run.py test_stop_fixes test_fold_check, python3 plugin/tests/run.py test_fold_page]
lane_started: 2026-12-01T05:05:13Z
run_kept: ~/.claude/foreman.lanes/T-4483
recoveries: [run_unfinished@2026-12-01T05:41:35Z]
builder_model: haiku
paused_tree: 0c5ff3954934e71aded443e9c693ff775865caa7
---
# FIX: hold's full fold is never cached when the Stop hook passes its briefs (T-4483 review)
## Raw request
> FIX: hold's full fold is never cached when the Stop hook passes its briefs (T-4483 review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the FoldOnce tests pass with the hook's briefs list — verify with `python3 -m unittest discover -s plugin/tests -p test_concerns_hold.py -k FoldOnce`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] key the full-fold cache on the briefs list too, and test the hook-style call
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_concerns_hold && python3 plugin/tests/run.py test_stop_fixes test_fold_check && python3 plugin/tests/run.py test_fold_page` → exit 0 · Ran 18 tests in 10.7s (6 jobs, 14 at a time; slowest: FoldSet 3s, FoldCounts 2s, FoldPage 1s; cpu 5.3 s; waited 7 s of 11 s wall for a slot (68%), 23 s summed over jobs) / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:44:32Z)
- (step 1) `python3 -m unittest plugin.tests.test_concerns_hold.FoldOnce` → ✗ exit 1 · Ran 4 tests in 12.4s (1 jobs, 14 at a time; slowest: FoldOnce 0s; cpu 6.9 s) / FAILED (1 classes: test_concerns_hold.FoldOnce) (start tree + this task's tests) [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:45:10Z)
- (step 1) `python3 -m unittest plugin.tests.test_concerns_hold.FoldOnce` → exit 0 · Ran 4 tests in 6.4s (1 jobs, 14 at a time; slowest: FoldOnce 1s; cpu 1.6 s) / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:45:10Z)
- (audit self) `Re-read c96bf595f7: _fold_key adds a sha256 of each brief's path, meta and sections when briefs is passed; _full_fold keys on that list and keeps the disk key for None; a digest failure returns None (no cache, folds). Mutation: restored the old briefs-uncached line, and FoldOnce's two briefs tests failed (2 != 1, 3 != 1); reverted via git checkout. Hook-style hold (briefs from load_briefs, 3 holds) folds once.` → clean: the cache serves only the fold of the same briefs; the digest reads every brief's text per call, a known ceiling noted in the docstring [tree 0c5ff3954934] (2026-12-01T05:45:16Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_concerns_hold.py -k FoldOnce` → exit 0 · Ran 4 tests in 0.365s / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:45:40Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_concerns_hold.py -k FoldOnce` → exit 0 · Ran 4 tests in 0.474s / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:46:30Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_concerns_hold.py -k FoldOnce` → exit 0 · Ran 4 tests in 0.332s / OK [ran] [tree 0c5ff3954934] [world c30dcdb9a4] (2026-12-01T05:46:32Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_concerns_hold.py -k FoldOnce` → exit 0 · Ran 5 tests in 0.454s / OK [ran] [tree 532a0eb5cdb7] [world c30dcdb9a4] (2026-12-01T05:53:03Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_concerns_hold.py -k FoldOnce` → exit 0 · Ran 5 tests in 0.448s / OK [ran] [tree 532a0eb5cdb7] [world c30dcdb9a4] (2026-12-01T05:53:05Z)
- (audit self) `the briefs key is the T-4483 round-1 fix: digest of each brief's path, meta and sections; the Stop hook's list is cached, a caller's list gets its own fold; the test-first case is in test_concerns_hold; no findings` → no findings [tree 532a0eb5cdb7] (2026-12-01T05:54:31Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 32 tests in 15.4s (7 jobs, 14 at a time; slowest: Applied 4s, Release 2s, Hold 2s; cpu 10.4 s; waited 12 s of 15 s wall for a slot (75%), 33 s summed over jobs) / OK [ran] [tree 532a0eb5cdb7] [world c30dcdb9a4] (2026-12-01T05:55:21Z)
## Log
- 2026-12-01T05:04:51Z created
- 2026-12-01T05:04:55Z focused
- 2026-12-01T05:04:55Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-01T05:05:01Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/foldpage.py, plugin/tests/test_concerns_hold.py, plugin/tests/test_stop_fixes.py
- 2026-12-01T05:05:05Z focused
- 2026-12-01T05:44:47Z scope: concerns.py holds _fold_key and _full_fold, the cache key the brief names; the hook's hold path (concerns.hold) is there too, so the fix cannot live in hooks.py alone (committed c96bf595f7)
- 2026-12-01T05:46:23Z blocked: Work is done and committed (c96bf595f7): the briefs digest in _fold_key, mutation-checked, step and criterion evidence green (unittest chain and FoldOnce), red→green proof, self audit, scope reason logged. The close is refused only by a capability miss on a stale 'python3 -m pytest … -k FoldOnce' command from an earlier session: pytest is not installed here, and pip cannot be bootstrapped (ensurepip --user fails), so that exact command cannot run green. Needs: pytest on this machine, or the miss cleared by the operator; then finish with --changelog.
- 2026-12-01T05:54:45Z scope: CHANGELOG.md and concerns.py: the same T-4483 round-2 changes, landed in the T-4483 close (f0b395e41f); this task's fix is in c96bf595f7
- 2026-12-01T05:55:40Z dropped: folded into T-4483's close (f0b395e41f): the briefs-keyed cache and its FoldOnce test are in that commit and green; its leftover pytest attempt can't run here (no pytest)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- T-6741 [CLEAN M, done, 2 steps] Batch: CLEAN: big.py (T-4221) keeps its own is…; CLEAN: one reader for a big task's chil… — lesson: every reader of a parent's children m…
- T-6184 [FIX M, done, 3 steps] Baseline red: `python3 plugin/tests/run.py -j 6` fails… — lesson: A dead pid passed to a process-identity check must read as not alive, nev…
- decision 2026-11-30: T-8339: the hooks.py base and my change both fail the same test_hooks classes (PluginPins, StopOnlyWaits) and test_lanes (BaseTree, LaneRecovery, Ta…
