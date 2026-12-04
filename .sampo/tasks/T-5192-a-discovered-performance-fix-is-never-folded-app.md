---
id: T-5192
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/triggers.py, plugin/tests/test_express_fold.py]
depends_on: [T-5023]
source: user
created: 2026-11-19T06:11:41Z
updated: 2026-11-25T17:42:25Z
parent: T-4310
big_key: fold
big_sig: b9ff40f2
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5192
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T16:51:09Z
plan0_scope: [plugin/lib/sampo/triggers.py, plugin/tests/test_express_fold.py]
review_tree: fcb8ed07d670
changes_asked: adbacb919b0d7710f
changes_asked_at: 2026-11-25T16:59:29Z
changes_asked_tree: fcb8ed07d670
ptier: small
ptier_why: claimed S
verified: strong
---
# A discovered performance fix is never folded, appended or held
## Raw request
> Child fold of T-4310 (The express lane): A discovered performance fix is never folded, appended or held
## Interpretation
T-4310's Design, the interfaces this child touches:
- decision: the express rule is one predicate, train.is_express(b) in train.py: type PERFORMANCE or SECURITY, or priority urgent (T-5023); triggers.py exempt holds fields, not a brief, so it keeps the same terms and a test pins it to train.is_express for the discovered and followup sources
## Assumptions (confidence)
## Acceptance criteria
- [x] a discovered PERFORMANCE capture naming a file in an open task scope is filed as its own task, never held past the allowance, and for the discovered and followup sources triggers.exempt equals train.is_express for every type and priority — verify with `python3 plugin/tests/run.py test_express_fold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] triggers.exempt returns True for type PERFORMANCE as it does for SECURITY and urgent; its docstring and the fold docstring name the express rule
2. [x] tests in plugin/tests/test_express_fold.py: the append the fold would make, the hold past the allowance, the agreement with train.is_express
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_express_fold` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 5 more green in the cache / OK [ran] [tree fcb8ed07d670] [world c30dcdb9a4] (2026-11-25T16:56:49Z)
- (step 2) `python3 plugin/tests/run.py test_express_fold` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.2 s); 5 more green in the cache / OK [ran] [tree fcb8ed07d670] [world c30dcdb9a4] (2026-11-25T16:57:02Z)
- (step 1) `python3 plugin/tests/run.py test_express_fold test_discovered_fold test_express_lane test_triggers` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 11.3 s); 90 more green in the cache / OK [ran] [tree 1c3ad1a60108] [world c30dcdb9a4] (2026-11-25T17:01:40Z)
- (step 2) `python3 plugin/tests/run.py test_express_fold` → exit 0 · Ran 0 tests in 10.8s (0 jobs, 16 at a time; slowest: ; cpu 10.0 s); 7 more green in the cache / OK [ran] [tree 1c3ad1a60108] [world c30dcdb9a4] (2026-11-25T17:01:51Z)
- (audit intent) `sampo:fm-reviewer pass, intent lens` → MEDIUM foldable() folded PERFORMANCE into a lane round; fixed (foldable excludes it; lane-fold test pins it) [tree 1c3ad1a60108] (2026-11-25T17:02:09Z)
- (audit adversary) `sampo:fm-reviewer pass, adversary lens` → ok: held-list removal bounded to HELD_FILE; source and type normalized before fold [tree 1c3ad1a60108] (2026-11-25T17:02:09Z)
- (audit self) `self re-read after the fixes` → triggers exempt/foldable/fold docstrings agree; tests pin fold, file, lane and is_express agreement [tree 1c3ad1a60108] (2026-11-25T17:02:09Z)
- (ac 1) `python3 plugin/tests/run.py test_express_fold` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:01:51Z [ran] [tree 1c3ad1a60108] [world c30dcdb9a4] (2026-11-25T17:02:51Z)
- `python3 plugin/tests/run.py test_express_fold test_discovered_fold test_express_lane test_triggers test_fold_check test_followup_lane` → exit 0 · Ran 8 tests in 14.9s (1 jobs, 16 at a time; slowest: FoldCheck 3s; cpu 13.6 s); 136 more green in the cache / OK [ran] [tree 1c3ad1a60108] [world c30dcdb9a4] (2026-11-25T17:02:51Z)
- (audit self) `sampo:fm-reviewer pass (intent, adversary) and self; the MEDIUM it found (foldable folded PERFORMANCE into a lane round) fixed and pinned in test_lanes` → no findings [tree 1c3ad1a60108] (2026-11-25T17:02:51Z)
- `python3 plugin/tests/run.py test_express_fold test_discovered_fold test_express_lane test_triggers test_fold_check test_followup_lane` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:02:51Z [ran] [tree 1c3ad1a60108] [world c30dcdb9a4] (2026-11-25T17:03:19Z)
- (audit self) `sampo:fm-reviewer pass (intent, adversary) and self; the MEDIUM it found (foldable folded PERFORMANCE into a lane round) fixed and pinned in test_lanes` → no findings [tree 1c3ad1a60108] (2026-11-25T17:03:19Z)
## Log
- 2026-11-19T06:11:41Z created
- 2026-11-19T06:19:05Z set depends_on=['T-5023']
- 2026-11-25T16:50:55Z lane: ~/.claude/foreman.lanes/T-5192 on foreman/T-5192
- 2026-11-25T16:51:09Z focused
- 2026-11-25T16:51:09Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T16:51:14Z focused
- 2026-11-25T17:00:00Z scope: plugin/tests/test_lanes.py, the lane-fold test (test_urgent_security_and_other_sources_are_filed_never_folded): a PERFORMANCE capture with --parent must file, as the review found foldable() still folded it; the same regression is pinned where the lane fold is tested
- 2026-11-25T17:01:58Z follow-ups settled: f-4e065aa3 captured T-6452
- 2026-11-25T17:03:24Z affected tests waived: sampo run worker: the affected set is 141 test files, too many for a close; the run's merge gate runs the full check on this lane (T-6441)
- 2026-11-25T17:03:29Z done
- 2026-11-25T17:03:37Z committed eb2755769 (4 files)
- 2026-11-25T17:42:25Z lane removed: ~/.claude/foreman.lanes/T-5192 (branch foreman/T-5192 kept: not merged)
## Follow-ups captured
- [captured T-6452] CLEAN: cli.py --parent help still says only SECURITY or --urgent files a task; PERFORMANCE now does too (T-5192) (f-4e065aa3 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5194 [FEATURE S, planned, 2 steps] Land train events name their express lanes and the train start
- research T-4743-review: return to builder
- research T-4743-review2: Verdict: approve with fixes.** Both earlier blockers are fixed. Two small loss paths remain (bulk `--done`, batch close), plus a lost-text path …
- decision 2026-11-17: Correction to the last decision: T-3857 keeps normal priority (priority is only normal or urgent, and urgent is for security and baseline breaks); i…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_followup_lane.py, plugin/tests/test_triggers.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/triggers.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/triggers.py
- plugin/tests/test_express_fold.py
- plugin/tests/test_lanes.py
