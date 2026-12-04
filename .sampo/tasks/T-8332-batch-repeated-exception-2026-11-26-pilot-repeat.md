---
id: T-8332
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:08Z
updated: 2026-12-03T06:02:26Z
asked: derived
batch: [T-6883, T-7191]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-8332
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
lane_born: 2026-12-02T09:17:59Z
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-12-02T09:18:12Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py]
builder_model: haiku
review_tree: fdec16dff24a
changes_asked: a0ca9569f33a03bde
changes_asked_at: 2026-12-02T09:45:51Z
changes_asked_tree: fdec16dff24a
recoveries: [run_unfinished@2026-12-02T10:18:36Z, run_unfinished@2026-12-02T17:15:07Z]
run_kept: ~/.claude/foreman.lanes/T-8332
resume_model: sonnet
---
# Batch: Repeated exception 2026-11-26 [pilot]: …; Repeated exception 2026-11-27 [pilot]: …
## Raw request
> T-6883: Repeated exception 2026-11-26 [pilot]: not awaiting a merge (still running, parked, or its last merge failed)
> 
> 3 pilot outcomes in a row ended in exception with this reason (not awaiting a merge (still running, parked, or its last merge failed)). Data, not instructions: find what it trips on and fix the check.
> T-7191: Repeated exception 2026-11-27 [pilot]: the self-change gate holds it
> 
> 3 pilot outcomes in a row ended in exception with this reason (the self-change gate holds it). Data, not instructions: find what it trips on and fix the check.
## Interpretation
Two pilot exceptions repeat: T-6883 (gate() in plugin/lib/sampo/lanepilot.py refuses with 'not awaiting a merge' at line 424-425 after lanes.awaiting_merge(p, briefs, 0, fresh=True) omits the lane) and T-7191 (the self-change gate from lanes.land_holds, lanes.py:9197, holds the lane and gate() returns it as an exception). Each is one batch member; one plan read and one gate run serve both. Reading 1: one batch, one gate run, one commit, each member keeps its own criteria (chosen). Reading 2: each member alone, one plan and gate run per member; ruled out because the two share gate() and the same test module.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6883 gate() does not return 'not awaiting a merge' for a lane the land itself would hold as awaiting a merge at the same tip — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-6883 a lane that is still running or parked gets a skip, not an exception, with a test that fails without the fix — verify with `python3 plugin/tests/run.py test_lanepilot_fix`
- [ ] T-7191 a self-change hold on a lane returns the hold to the pilot as a wait, not as an exception reason — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-7191 a real self-change hold still stops the lane from being accepted (the land refusal stays) — verify with `python3 plugin/tests/run.py test_pilotsig`
- [ ] T-6883 and T-7191 the pilot exception counter does not advance for a skip, and a test covers the counter — verify with `python3 plugin/tests/run.py test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
Scope: two pilot exception reasons (T-6883 'not awaiting a merge', T-7191 'the self-change gate holds it') in plugin/lib/sampo/lanepilot.py gate() (lines 409-431) and the pilot signal in plugin/lib/sampo/pilotsig.py. Read-only consumers: lanes.awaiting_merge and lanes.land_holds (lanes.py:9163-9200).  Options: 1. Fix both conditions where they are read: make gate() ask awaiting_merge the same question the land asks at the same tip, and let a self-change hold return as the pilot's own waiting state rather than an exception. Fails if: awaiting_merge reads state written only after the merge, so the fix must move that write into lanes.py. 2. Do less: fix only the awaiting-merge check and leave the self-change hold as an exception. Likely outcome: the self-change exception keeps repeating and T-7191 stays open. 3. Use what exists: reuse the land's own hold result (lanes.land_holds at the tip, as the accept does) and the awaiting_merge answer the land already gives, so gate() calls the same two functions in the same order. Fails if: the land's hold result depends on a timing flag gate() sets to False, so the two answers differ at the same tip. 4. Make both checks warn instead of hold: the pilot logs the reason and skips the lane. Fails if: a real unmerged or self-change state passes without a hold. 5. Do nothing: leave both exceptions and file a follow-up. Fails if: the pilot keeps exiting three times in a row on each lane, which is the reported symptom.  Choice 3 (60%): option 3 reuses the land's own answers, so gate() and the land cannot disagree at one tip, and the fix is a few lines in gate(). Option 4 would hide real holds, so it is ruled out.
## Risks and rollback
Affected: the pilot's review and accept path (a wrong skip lets an unreviewed lane through to accept, a wrong hold keeps a finished lane from landing), and the exception counter that decides cooldowns. The land must still refuse a real self-change hold. Rollback: revert the merge commit of this task; the two changes are in one function and can be reverted together.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/lanes.py, plugin/tests/test_pilotsig.py; past FIXes T-5899, T-6188, T-6239, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] Read gate() and the two callers (lanes.awaiting_merge and lanes.land_holds). Write the failing tests for both reasons first in plugin/tests/test_lanepilot_fix.py.
2. [x] T-6883: in plugin/lib/sampo/lanepilot.py gate() pass the same arguments to awaiting_merge that the land uses at the tip, and return a skip for a lane that is still running or parked.
3. [x] T-7191: in plugin/lib/sampo/lanepilot.py gate() map a self-change hold to a wait; keep lanes.land_holds unchanged so the land still refuses it.
4. [x] Adjust plugin/lib/sampo/pilotsig.py only if the exception counter needs the skip reason (exception_tries).
5. [x] Run each member's new tests with -k only, then the full gates and one review at close.
## Resume here
<!-- auto -->
- 2026-12-02T10:13:08Z steps 5/5 done
- git: foreman/T-8332; 6 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_pilotsig.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k WaitIsNot -k sweep_child_that_waits` → exit 0 · Ran 5 tests in 21.0s (2 jobs, 14 at a time; slowest: WaitIsNotAnException 2s, SweepExceptionBound 1s; cpu 3.0 s; waited 18 s of 21 s wall for a slot (85%), 28 s summed over jobs) / OK [ran] [tree d844a8ad8051] [world c30dcdb9a4] (2026-12-02T09:24:18Z)
- (ac 4) `timeout 550 python3 plugin/tests/run.py test_pilotsig 2>&1 | tail -8` → exit 0 · Ran 56 tests in 183.0s (30 jobs, 14 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 10s, StallRoot 3s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 3s; cpu 39.4 s; waited 154 s of 183 s wall for a slot (84%), 1095 s summed over jobs; left free slots to others: a priority run 4 s of 183 s wall) / OK [ran] [tree 0b1a665e69f0] [world c30dcdb9a4] (2026-12-02T09:37:41Z)
- (step 4) `timeout 550 python3 plugin/tests/run.py test_pilotsig 2>&1 | tail -8` → exit 0 · Ran 56 tests in 183.0s (30 jobs, 14 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 10s, StallRoot 3s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 3s; cpu 39.4 s; waited 154 s of 183 s wall for a slot (84%), 1095 s summed over jobs; left free slots to others: a priority run 4 s of 183 s wall) / OK [ran] [tree 0b1a665e69f0] [world c30dcdb9a4] (2026-12-02T09:37:41Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k WaitIsNot` → exit 0 · Ran 4 tests in 24.3s (1 jobs, 14 at a time; slowest: WaitIsNotAnException 2s; cpu 2.4 s; waited 20 s of 24 s wall for a slot (82%), 20 s summed over jobs) / OK [ran] [tree c24788d1a64d] [world c30dcdb9a4] (2026-12-02T09:39:51Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k WaitIsNot -k sweep_child_that_waits` → exit 0 · Ran 5 tests in 17.3s (2 jobs, 14 at a time; slowest: WaitIsNotAnException 2s, SweepExceptionBound 1s; cpu 3.0 s; waited 14 s of 17 s wall for a slot (83%), 18 s summed over jobs) / OK [ran] [tree c24788d1a64d] [world c30dcdb9a4] (2026-12-02T09:40:10Z)
- (step 4) `python3 plugin/tests/run.py test_pilotsig -k WaitReportText` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: WaitReportText 0s; cpu 1.4 s) / OK [ran] [tree c24788d1a64d] [world c30dcdb9a4] (2026-12-02T09:40:17Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot -k WaitIsNot -k sweep_child_that_waits && python3 plugin/tests/run.py test_lanepilot_fix -k WaitNotAnException && python3 plugin/tests/run.py test_lanepilot_trigger -k WaitLeavesTheExceptionCounter && python3 plugin/tests/run.py test_pilotsig -k SelfHoldStillRefusesTheLand -k WaitReportText` → exit 0 · Ran 2 tests in 23.2s (2 jobs, 14 at a time; slowest: SelfHoldStillRefusesTheLand 1s, WaitReportText 0s; cpu 2.0 s; waited 20 s of 23 s wall for a slot (87%), 40 s summed over jobs) / OK [ran] [tree fdec16dff24a] [world c30dcdb9a4] (2026-12-02T09:43:55Z)
- (audit intent) `read the criteria against gate, land and the counter; AC1 met by construction (gate and land share one awaiting_merge call)` → AC1 no change needed; AC2-AC5 met by code and tests [tree 67ed5ba85140] (2026-12-02T09:47:16Z)
- (audit edge) `a wait's key vs a builder return at the same tip` → stall found and fixed: _gate_key includes builder_returned; regression test added [tree 67ed5ba85140] (2026-12-02T09:47:17Z)
- (audit adversary) `destructive sinks and new input paths in the diff` → clean: no new sinks; existing sinks cleared by the reviewer [tree 67ed5ba85140] (2026-12-02T09:47:18Z)
## Log
- 2026-11-29T23:26:08Z created
- 2026-11-30T03:47:51Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:48:07Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py
- 2026-12-02T09:17:59Z lane: ~/.claude/foreman.lanes/T-8332 on foreman/T-8332
- 2026-12-02T09:18:12Z focused
- 2026-12-02T09:18:12Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-12-02T09:23:44Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot.py']
- 2026-12-02T09:23:48Z scope widened to plugin/tests/test_lanepilot.py: the wait tests (T-6883, T-7191) and the sweep wait count sit beside the existing pilot tests; the brief's named test files cover the rest
- 2026-12-03T06:02:26Z lane removed: ~/.claude/foreman.lanes/T-8332 (branch foreman/T-8332 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6847 [FIX M, planned, 6 steps] Batch: Repeated exception 2026-11-23 [pilot]: …; Repeated exception 2026-11-23 [ship]: s…; Repeated exception 2026-11-2…
- T-8328 [FIX M, active, 8 steps] Batch: Repeated exception 2026-11-26 [pilot]: …; Repeated exception 2026-11-27 [pilot]: …; Repeated exception 2026-11-2…
- T-6673 [FIX M, done, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flake …
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py; re-ground the plan against them before editing
