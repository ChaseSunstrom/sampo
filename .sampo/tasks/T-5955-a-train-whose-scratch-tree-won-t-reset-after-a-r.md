---
id: T-5955
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train_scratch.py, plugin/tests/test_train.py]
depends_on: [T-5935,T-5937]
source: discovered
created: 2026-11-22T19:43:24Z
updated: 2026-12-01T22:45:05Z
asked: derived
plan_verify: [python -m pytest plugin/tests/test_train_scratch.py -q, python -m pytest plugin/tests/test_train.py -q]
base: fc2feeb3ec0c95024c5a4a266a0dba0a097cf35b
base_tree: 04dc1c47bb26ca2bf24979e83cb6037c815a9567
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T22:05:31Z
plan0_scope: [plugin/lib/sampo/train.py, plugin/tests/test_train_scratch.py, plugin/tests/test_train.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: ok
builder_returned: 2026-12-01T22:17:29Z
returned_tip: d8198fde5f664629866d4af725f11319001f1516
review_tree: f0f0f1c3a3ce
reviewed_tip: d8198fde5f664629866d4af725f11319001f1516
accepted_tip: d8198fde5f664629866d4af725f11319001f1516
accepted_at: 1796163503.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T22:44:10Z
---
# A train whose scratch tree won't reset after a red union proof rebuilds it once and leaves out that lane, not abort (T-5937 item 3)
## Raw request
> A train whose scratch tree won't reset after a red union proof rebuilds it once and leaves out that lane, not abort (T-5937 item 3)
## Interpretation
T-5937 round-3 review (edge, LOW): when reset/clean fails but .git exists, _merge_in raises _Lost and build() catches only wt_gone, so the train aborts with nothing landed. Round 4 could not edit build() because T-5935 leased train.py::_run; the wedge test is skipped in test_train with a reason. Reading 1 (chosen): ensure_wt(wedged=True) plus a merge1 helper turning _Lost into a sentinel; build() retries once on a rebuilt tree, then leaves out that lane only; remove the skip.
## Assumptions (confidence)
## Acceptance criteria
- [x] a tree that will not reset after a red proof is rebuilt once and the lane left out, the rest of the train lands; the wedge test runs unskipped and passes — verify with `python3 plugin/tests/run.py test_train -k InsertionUnionLib`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] after T-5935 and T-5937 land: unskip the wedge test, add ensure_wt(wedged=True) and merge1, one retry in build()
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 31 tests in 21.3s (31 jobs, 14 at a time; slowest: InsertionUnionLib.test_two_lanes_that_each_append_a_function_to_a_lib_file_both_land 2s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 2s, InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 2s; cpu 29.6 s; waited 17 s of 21 s wall for a slot (81%), 153 s summed over jobs) / OK [ran] [tree afeb5705c621] [world c30dcdb9a4] (2026-12-01T22:16:55Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T22:16:55Z [ran] [tree afeb5705c621] [world c30dcdb9a4] (2026-12-01T22:17:22Z)
- (audit self) `No edit needed: the wedge handling (ensure_wt(wedged=True), merge1 sentinel, one retry in build(); a second wedge leaves that lane out) landed with T-5937 (ddffbf0c3a) and the wedge test is unskipped. Ran python3 plugin/tests/run.py test_train -k InsertionUnionLib: 31 OK. test_train_scratch.py: 1 passed. test_train.py: 237 passed, 1 failed: StandingShip marker test, pre-existing on base 6f0db4a2f5 (this lane's HEAD, no edits); its follow-up was filed (T-5955 follow-ups drained).` → no findings [tree afeb5705c621] (2026-12-01T22:17:22Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k InsertionUnionLib` → exit 0 · Ran 31 tests in 14.3s (31 jobs, 14 at a time; slowest: InsertionUnionLib.test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on 4s, InsertionUnionLib.test_a_lib_union_whose_affected_test_fails_parks_the_lane 3s, InsertionUnionLib.test_Resolve_two_lanes_that_each_add_the_same_import_beside_their_own_both_land 3s; cpu 30.3 s; waited 11 s of 14 s wall for a slot (75%), 57 s summed over jobs; left free slots to others: a priority run 2 s of 14 s wall) / OK [ran] [tree afeb5705c6211ee385eb75d32fb910ebd0b4caff] [world c30dcdb9a4] (2026-12-01T22:17:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f0f0f1c3a3ce] (2026-12-01T22:18:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f0f0f1c3a3ce] (2026-12-01T22:18:13Z)
## Log
- 2026-11-22T19:43:24Z created
- 2026-11-22T19:43:58Z fold in (T-5937 round-4 review): train.py:650 when the rerun falls back to the whole cmd and names only other classes, bad falls back to the original set and blames a class that passed: treat as flaky or blame only rerun-named classes; and name T-5955 in the skip text at test_train.py:722 until it is unskipped
- 2026-11-29T15:18:22Z planning pass: scope plugin/lib/sampo/train.py, plugin/tests/test_train_scratch.py, plugin/tests/test_train.py
- 2026-12-01T22:05:28Z lane: ~/.claude/foreman.lanes/T-5955 on foreman/T-5955
- 2026-12-01T22:05:31Z focused
- 2026-12-01T22:05:31Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T22:17:13Z follow-ups settled: f-83517a13 captured T-9705
- 2026-12-01T22:17:13Z follow-ups settled: f-48bd357a captured T-9706
- 2026-12-01T22:17:13Z follow-ups settled: f-648825b2 captured T-9707
- 2026-12-01T22:17:14Z follow-ups settled: f-f299cb62 captured T-9708
- 2026-12-01T22:17:14Z follow-ups settled: f-eff3ca0d captured T-9709
- 2026-12-01T22:17:14Z follow-ups settled: f-54f9ee35 captured T-9710
- 2026-12-01T22:17:14Z follow-ups settled: f-9fd837f3 captured T-9711
- 2026-12-01T22:17:14Z follow-ups settled: f-a02fcd9b captured T-9712
- 2026-12-01T22:17:14Z follow-ups settled: f-4b338923 captured T-9713
- 2026-12-01T22:17:14Z follow-ups settled: f-2e0a0ad6 captured T-9714
- 2026-12-01T22:17:25Z done
- 2026-12-01T22:17:29Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T22:17:34Z committed 852b89790c (1 file)
- 2026-12-01T22:44:10Z merged foreman/T-5955 in merge train
- 2026-12-01T22:45:05Z lane removed: ~/.claude/foreman.lanes/T-5955
## Follow-ups captured
- [captured T-9705] FIX: fm ship's suite sat 33 min 'waiting for the full suite running in fm-verify-*' (run.py waits on another full suite), then timed out at 7200 s and its refusal named no class (exit -15, 'no failing class named'). Ship should share or skip a … (f-83517a13 discovered) — whole text: audits/T-5955.finding-83517a13.md
- [captured T-9706] FIX: the train's merge lease check honours a lease held by a task that is already done: 16:40 2026-11-29 a whole land stopped with 0 of 37 lanes landed because one lane touched train.py::_run under T-5934's lease (session 8278119b) though T-593… (f-48bd357a discovered) — whole text: audits/T-5955.finding-48bd357a.md
- [captured T-9707] FIX: 25 lanes are held for good: their review fix rounds end with no commit (the fixer says it cannot read the task's audit brief and asks for a grant, e.g. T-6841; others stop at 60 turns), the pilot records the outcome as exception, and after… (f-648825b2 discovered) — whole text: audits/T-5955.finding-648825b2.md
- [captured T-9708] FIX: test_lane_train map follow-up tests fail on base (test_map_union_follow_up got 0 follow-ups, expected 1; 3 sibling classes) with base train.py too; test_lane_land reports 4 red classes (f-f299cb62 discovered)
- [captured T-9709] FIX: FIX: test_train.py StandingShip marker test and ExcuseSitesKnownRed fail on clean HEAD: SAMPO_LAND_STANDING_SHIP not in the ship env (fmguard.py _SAMPO_BASE) and cli._no_target_smoke not listed as a lane-owned excuse (T-5007 found, pre-exi… (f-eff3ca0d discovered) — whole text: audits/T-5955.finding-eff3ca0d.md
- [captured T-9710] FIX: trunk turns red past green lanes: LIVE_SCANS (train.py:7915) is a hand list missing test_killguard and test_context_tax; 112 land.log wall-ran-out extras left unrun; base-red forgiveness hides a growing regression (ContextTax 1200 to 1506)… (f-54f9ee35 discovered) — whole text: audits/T-5955.finding-54f9ee35.md
- [captured T-9711] FIX: selfgate PIPE_FILES omits core.py and eco.py so slowdowns in the core load and next path are never timed; also train.py merged-lane skip with a vanished branch prints nothing (T-9042 review) (f-9fd837f3 discovered)
- [captured T-9712] FIX: FIX: lock order: _pm_red_fix takes capture_once while the lock on p.dir is non-reentrant (lanes.py ~9186, 9275; train.py ~2561, 2667; big.py ~1348). Probe first, then fix or drop. (f-a02fcd9b discovered)
- [captured T-9713] FIX: train._dep_hold (train.py:1616) reads a git fault (124/127/128) as 'not held' (!= 1), so a stacked lane can land before its unlanded dependency (f-4b338923 discovered)
- [captured T-9714] FIX: trunk red: T-8849 andon tests expect an accepted close with an open ANDON.md, but T-9061's close gate (train.py andon gap) refuses it (f-2e0a0ad6 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-4349 [FEATURE M, blocked, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-27: [confidence: 9%] T-5042: the scratch tree is reset and cleaned with -x before the smoke; a failed reset refuses the train
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/train.py, plugin/tests/test_train.py, plugin/tests/test_train_scratch.py; re-ground the plan against them before editing
## Regression test
none: no code changed here; the wedge test (test_a_tree_that_wedges_under_a_red_proof_costs_that_lane_only_and_the_train_goes_on) came with T-5937 (ddffbf0c3a) and is unskipped and green on this HEAD (python3 plugin/tests/run.py test_train -k InsertionUnionLib: 31 OK).
