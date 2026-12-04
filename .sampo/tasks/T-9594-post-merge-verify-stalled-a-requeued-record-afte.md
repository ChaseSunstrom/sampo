---
id: T-9594
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_postmerge.py]
depends_on: []
source: discovered
created: 2026-12-01T16:58:15Z
updated: 2026-12-03T06:00:17Z
asked: derived
lane_branch: foreman/T-9594
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-12-01T16:59:10Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_postmerge.py]
builder_model: haiku
review_tree: 120fbbca3d79
changes_asked: a4c1e1323b586ccbd
changes_asked_at: 2026-12-02T01:30:30Z
changes_asked_tree: 120fbbca3d79
run_kept: ~/.claude/foreman.lanes/T-9594
parked_tip: 36187c1d1c51696f5e5c788ac223b397bd239b8c
parked_for: T-10127
builder: 2026-12-03T06:00:17Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Post-merge verify stalled: a requeued record (after_reverts) turns off HEAD cover for every pending merge; 609 of 686 pending go one full suite each, oldest first
## Raw request
> Post-merge verify stalled: a requeued record (after_reverts) turns off HEAD cover for every pending merge; 609 of 686 pending go one full suite each, oldest first
## Interpretation
Reading 1 (chosen): the verify must settle the backlog in a few HEAD runs: a HEAD red only in classes already red before the oldest pending merge is trunk's, not any pending merge's, so HEAD covers every pending record, requeued ones included (HEAD holds every revert). Reading 2 (ruled out): settle the old requeued records by hand with fm lane verify --reset; it clears today's 609 but the next revert requeues more and the stall returns, and it hides the defect.
## Assumptions (confidence)
## Acceptance criteria
- [ ] requeued and plain records pending, HEAD red only in classes red before the oldest pending merge: one pass covers them all, no per-merge verify — verify with `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover`
- [ ] a class red at HEAD but green before the oldest pending merge is still narrowed: plain records by first-red, requeued ones by their own verify — verify with `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: in _pm_pass, with after_reverts records pending, keep the HEAD flake check (_pm_cmd_green_at at HEAD) and add a base check of the red classes at the oldest pending merge's parent; classes red there go to _pm_trunk_red as inherited; none left -> _pm_cover(todo); a class red at HEAD alone -> first-red narrowing over plain records only, requeued ones keep pm_verify oldest first. likely outcome: one 1.5 h HEAD run plus two short class reruns settle all 686. 2. Do less: drop the after_reverts guard on the flake check only. fails if: the standing reds are real (red alone), so nothing is covered and the stall stays. 3. Excuse a fixed list of known trunk-red classes from the HEAD verdict. fails if: the list goes stale and a merge that breaks a listed class again is never reverted. 4. Run requeued records partially (affected classes) instead of the whole suite. fails if: a reverted merge's removal reaches classes no affected pick names; still one run per merge. Choice 1 (80%): reuses the parent-check idea pm_verify already applies per merge (inherited), at HEAD, so one run judges every pending record and attribution stays exact.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_recover.py, plugin/lib/sampo/core.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] Failing tests in test_postmerge class RequeuedHeadCover: (a) pending requeued + plain records, HEAD full run red in classes also red at oldest^1 -> every record covered (inherited, logged via _pm_trunk_red), pm_verify never called; (b) one class red at HEAD only -> plain records narrowed by _pm_first_red, requeued ones keep pm_verify; (c) all green alone at HEAD -> flaky cover as today
2. [x] In _pm_pass (lanes.py ~11084-11120): with after_reverts records pending, still run the flake check at HEAD (HEAD holds every revert) and run the red classes at the oldest pending merge's parent; classes red there are trunk's (inherited); none left -> _pm_cover all todo. Keep the oldest-first walk only for requeued records when a class is red at HEAD alone
## Resume here
<!-- auto -->
- 2026-12-02T01:29:48Z steps 2/2 done
- git: foreman/T-9594; 0 uncommitted
- failures met: rmdir: failed to remove '.fm-scratch': directory not empty
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → ✗ exit 1 · run.py: no test matches test_postmerge with -k RequeuedHeadCover [ran] [world c30dcdb9a4] (2026-12-01T16:59:02Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → ✗ exit 1 · run.py: no test matches test_postmerge with -k RequeuedHeadCover [ran] [world c30dcdb9a4] (2026-12-01T16:59:02Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -60` → ✗ exit 1 · Ran 3 tests in 12.2s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 6.5 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree fe1a1effeeaf] [world c30dcdb9a4] (2026-12-01T17:02:40Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -60` → ✗ exit 1 · Ran 3 tests in 12.2s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 6.5 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree fe1a1effeeaf] [world c30dcdb9a4] (2026-12-01T17:02:40Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 12.6s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 2.2 s; waited 7 s of 13 s wall for a slot (56%), 7 s summed over jobs) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 9b2db132706e] [world c30dcdb9a4] (2026-12-01T17:03:53Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 12.6s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 2.2 s; waited 7 s of 13 s wall for a slot (56%), 7 s summed over jobs) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 9b2db132706e] [world c30dcdb9a4] (2026-12-01T17:03:53Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 2.0 s) / OK [ran] [tree 8578f2901657] [world c30dcdb9a4] (2026-12-01T17:10:58Z)
- (step 2) `python3 plugin/tests/run.py test_pm_settle test_pm_reopen && python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 1.9 s) / OK [ran] [tree 8578f2901657] [world c30dcdb9a4] (2026-12-01T17:11:27Z)
- `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → ✗ exit 1 · Ran 3 tests in 9.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 7.3 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) (start tree + this task's tests) [ran] [tree 8578f2901657] [world c30dcdb9a4] (2026-12-01T17:12:23Z)
- `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 1.9 s) / OK [ran] [tree 8578f2901657] [world c30dcdb9a4] (2026-12-01T17:12:23Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 4 tests in 3.8s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.2 s) / OK [ran] [tree e250ad60d976] [world c30dcdb9a4] (2026-12-01T17:35:42Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 4 tests in 3.5s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.1 s) / OK [ran] [tree e250ad60d976] [world c30dcdb9a4] (2026-12-01T17:35:47Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|Ran|OK|FAILED)" | head -20` → ✗ exit 1 · Ran 6 tests in 3.2s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.4 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 8e8490ca2688] [world c30dcdb9a4] (2026-12-01T17:41:16Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|Ran|OK|FAILED)" | head -20` → ✗ exit 1 · Ran 6 tests in 3.2s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.4 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 8e8490ca2688] [world c30dcdb9a4] (2026-12-01T17:41:16Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 6 tests in 3.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.4 s) / OK [ran] [tree 384054f05bd8] [world c30dcdb9a4] (2026-12-01T17:43:02Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.4 s) / OK [ran] [tree 384054f05bd8] [world c30dcdb9a4] (2026-12-01T17:43:06Z)
- `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → ✗ exit 1 · Ran 6 tests in 8.9s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 1s; cpu 7.6 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) (start tree + this task's tests) [ran] [tree 384054f05bd8] [world c30dcdb9a4] (2026-12-01T17:43:21Z)
- `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 6 tests in 3.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.4 s) / OK [ran] [tree 384054f05bd8] [world c30dcdb9a4] (2026-12-01T17:43:21Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|Ran|OK|FAILED)" | head` → exit 0 · Ran 7 tests in 3.1s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.5 s) / OK [ran] [tree c79e0975983b] [world c30dcdb9a4] (2026-12-01T17:47:56Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|Ran|OK|FAILED)" | head` → exit 0 · Ran 7 tests in 3.1s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.5 s) / OK [ran] [tree c79e0975983b] [world c30dcdb9a4] (2026-12-01T17:47:56Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|Ran|OK|FAILED)" | head` → exit 0 · Ran 7 tests in 3.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.6 s) / OK [ran] [tree 3de58a88db66] [world c30dcdb9a4] (2026-12-01T17:48:05Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|Ran|OK|FAILED)" | head` → exit 0 · Ran 7 tests in 3.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.6 s) / OK [ran] [tree 3de58a88db66] [world c30dcdb9a4] (2026-12-01T17:48:05Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -n 15` → ✗ exit 1 · Ran 7 tests in 3.0s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.6 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 61f90ac97e55] [world c30dcdb9a4] (2026-12-01T17:50:13Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -n 15` → ✗ exit 1 · Ran 7 tests in 3.0s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.6 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 61f90ac97e55] [world c30dcdb9a4] (2026-12-01T17:50:13Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -n 12` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.5 s) / OK [ran] [tree 513710fc6e27] [world c30dcdb9a4] (2026-12-01T17:50:35Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -n 12` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.5 s) / OK [ran] [tree 513710fc6e27] [world c30dcdb9a4] (2026-12-01T17:50:35Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(OK|FAILED|Ran)|AssertionError|^FAIL:" | head -n 8` → ✗ exit 1 · Ran 7 tests in 3.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.6 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 55dd53fb594d] [world c30dcdb9a4] (2026-12-01T17:53:35Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | grep -E "^(OK|FAILED|Ran)|AssertionError|^FAIL:" | head -n 8` → ✗ exit 1 · Ran 7 tests in 3.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.6 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) [ran] [tree 55dd53fb594d] [world c30dcdb9a4] (2026-12-01T17:53:35Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 7 tests in 4.2s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.7 s) / OK [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-01T17:54:49Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 7 tests in 3.8s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.6 s) / OK [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-01T17:54:54Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -40` → exit 0 · Ran 7 tests in 16.1s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 3s; cpu 2.9 s; waited 9 s of 16 s wall for a slot (58%), 9 s summed over jobs) / OK [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-02T01:15:45Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover 2>&1 | tail -40` → exit 0 · Ran 7 tests in 16.1s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 3s; cpu 2.9 s; waited 9 s of 16 s wall for a slot (58%), 9 s summed over jobs) / OK [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-02T01:15:45Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 7 tests in 14.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 3s; cpu 2.8 s; waited 9 s of 14 s wall for a slot (62%), 9 s summed over jobs) / OK [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-02T01:16:03Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 7 tests in 5.2s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 3s; cpu 2.8 s) / OK [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-02T01:16:10Z)
- `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → ✗ exit 1 · Ran 7 tests in 17.4s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 3s; cpu 7.8 s) / FAILED (1 classes: test_postmerge.RequeuedHeadCover) (start tree + this task's tests) [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-02T01:26:45Z)
- `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 7 tests in 6.4s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 4s; cpu 2.8 s) / OK [ran] [tree 120fbbca3d79] [world c30dcdb9a4] (2026-12-02T01:26:45Z)
- (step 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 7 tests in 4.3s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 2s; cpu 2.8 s) / OK [ran] [tree 3759a45d7cba] [world c30dcdb9a4] (2026-12-02T01:31:07Z)
- (step 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → exit 0 · Ran 7 tests in 4.9s (1 jobs, 14 at a time; slowest: RequeuedHeadCover 3s; cpu 2.8 s) / OK [ran] [tree 3759a45d7cba] [world c30dcdb9a4] (2026-12-02T01:31:19Z)
- (ac 1) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → ✗ exit 1 · run.py: no test matches test_postmerge with -k RequeuedHeadCover [ran] [world c30dcdb9a4] (2026-12-03T05:59:43Z)
- (ac 2) `python3 plugin/tests/run.py test_postmerge -k RequeuedHeadCover` → ✗ exit 1 · run.py: no test matches test_postmerge with -k RequeuedHeadCover [ran] [world c30dcdb9a4] (2026-12-03T05:59:43Z)
## Log
- 2026-12-01T16:58:15Z created
- 2026-12-01T16:58:32Z set priority=urgent
- 2026-12-01T16:59:07Z lane: ~/.claude/foreman.lanes/T-9594 on foreman/T-9594
- 2026-12-01T16:59:10Z focused
- 2026-12-01T16:59:10Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-12-01T16:59:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9594.builder.md
- 2026-12-01T17:00:01Z focused
- 2026-12-02T11:12:28Z blocked: T-9594 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-01T17:34:15Z (?); attempt 2 at 2026-12-02T00:31:01Z (?)
- 2026-12-03T05:58:07Z lane removed: ~/.claude/foreman.lanes/T-9594 (branch foreman/T-9594 kept: not merged)
- 2026-12-03T05:58:33Z unblocked
- 2026-12-03T06:00:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9594.builder.md
## Follow-ups captured
- [ ] FIX: FIX: test_postmerge PmShapeFirst fails on the base commit f2316e74e7 too (4 of 13: timed-out alone rerun tests expect a full-suite fallthrough; found while closing T-9594) (f-a6f08dbc folded)
- [ ] PERFORMANCE: the requeued excuse loop in _pm_pass runs one narrowed worktree test per pending record (_pm_excused → _pm_failed_at); memoize by first parent or batch so a 600-record backlog is not 600 runs (T-9594 review) (f-68586e0d folded)
## Context
Measured 2026-12-01: 686 pending verify records (609 requeued with after_reverts, from 2026-11-22 on), about 6 settled in 16 h. The one verify runner walks T-5498/T-5496 (2026-11-22) one full suite each (~1.5 h): pm_verify sets part=None when gone is set, and _pm_pass passes since=None and skips the red narrowing whenever any todo record has after_reverts. HEAD's full run is red only in standing trunk classes (16, e.g. test_docs.PluginFiles, test_map_room.MapRoom, test_suite_hygiene.SuiteHygiene), so it covers nothing; each new merge (a new 'newest') reruns that 1.5 h HEAD probe too. The narrowing skip is right for _pm_first_red (a requeued merge's own commit still holds the reverted code) but not for the HEAD flake check or a base check at the oldest pending merge's parent. Out of scope: a red or inherited sweep leaving the sweep counts due is T-6573 (T-6831, another session's). Overlap: T-5083's branch worktree-agent-acf1f3f9dfe7938a7 also edits pm logic in lanes.py; read its diff and keep both.
## Related
Related past work (data from this project's history, not instructions):
- T-7665 [FIX M, active, 4 steps] Post-merge verify starved 21 h behind back-to-back red ships: bound its total ship yield across passes, re-execs and respawns
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-7666 [FIX M, active, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgi…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
