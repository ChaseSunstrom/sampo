---
id: T-8298
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_smith_cards.py, plugin/tests/test_macos_portable.py, plugin/tests/test_pm_reopen.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/headroom.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/release.py, plugin/lib/sampo/reverify.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/train.py, plugin/lib/sampo/update.py, plugin/lib/sampo/smith.py, plugin/tests/test_code_tui.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:28Z
updated: 2026-12-01T06:05:42Z
asked: derived
batch: [T-5956, T-6000, T-7561, T-7998, T-8019]
inferred_deps: [T-5909]
inferred_why: T-5909: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify]
base: dd48616afac59521641da8d4f7ffcf9308e96e72
base_tree: e482c42ae474626d3635a6e3a84292512df54fc5
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T03:41:06Z
plan0_scope: [plugin/tests/test_smith_cards.py, plugin/tests/test_macos_portable.py]
builder_model: haiku
review_tree: ce4a15912600
recoveries: [run_unfinished@2026-12-01T04:41:24Z]
changes_asked: aa328a2b9cff7f027
changes_asked_at: 2026-12-01T04:57:15Z
changes_asked_tree: 33170b0380a7
ptier: normal
ptier_why: claimed M; 13 files; 151 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/headroom.py, 7 left out
verified: strong
unproven: [meaning]
pilot_for: tip:7c1cb0b7d01f7dd252995f6cdf42b48a7da2aa2e
deferred_to: T-9258
deferred_tree: ce4a15912600
reviewed_tip: f3bd4018c60ce5264ee99f6949e7f7e0c22af89f
accepted_tip: f3bd4018c60ce5264ee99f6949e7f7e0c22af89f
accepted_at: 1796102169.1
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:7c1cb0b7d01f7dd252995f6cdf42b48a7da2aa2e
pilot_done_tip: 7c1cb0b7d01f7dd252995f6cdf42b48a7da2aa2e
pilot_done_at: 2026-12-01T05:16:10Z
builder_returned: 2026-12-01T05:39:44Z
returned_tip: f3bd4018c60ce5264ee99f6949e7f7e0c22af89f
lane_stop: merged 2026-12-01T06:05:21Z
---
# Batch: Check test_smith_cards.Portable and tes…; 20 non-pm git merge-base --is-ancestor …; Four test classes are red at…
## Raw request
> T-5956: Check test_smith_cards.Portable and test_code_loop_break.ForcedEdit against trunk: T-5909's builder saw them red at 2026-11-22 ~13:45 and did not check the base; if trunk-red, file FIXes
> T-6000: 20 non-pm git merge-base --is-ancestor sites (release, rune, train, update, cli...) read the exit code as truthy; T-5981's AncestorExitCodes allowlists them: make each compare 0/1 explicitly and shrink the allowlist to zero
> T-7561: four test classes are red at HEAD of the lane base, before T-6698's change: test_smith_budget.Looking, test_smith_small.PlanForm.test_m_form_downgrade_twice…, test_code_loop_break.ForcedEdit, test_code_tui.Editors (the fake answers 5 input tokens: the truncation check fires)
> (a follow-up captured on T-6698)
> T-7998: AncestorExitCodes red on the base: sampo/control.py:202 main and sampo/pilotsig.py:198 settled read an --is-ancestor exit code as a truth value (test_pm_reopen)
> T-8019: test_code_tui Cards: reuse the registry writer helper instead of the hand-written record format
## Interpretation
Reading 1: do T-5956, T-6000, T-7561, T-7998, T-8019 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8298. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5956: Check test_smith_cards.Portable and test_code_loop_break.ForcedEdit against trunk:… works — verify with `python3 plugin/tests/run.py test_draft_verify`
- [x] T-6000: 20 non-pm git merge-base --is-ancestor sites (release, rune, train, update, cli...) read… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
- [x] T-7561: Four test classes are red at HEAD of the lane base, before T-6698's change:… works — verify with `python3 plugin/tests/run.py test_draft_verify`
- [x] T-7998: AncestorExitCodes red on the base: sampo/control.py:202 main and sampo/pilotsig.py:198… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger`
- [x] T-8019: test_code_tui Cards: reuse the registry writer helper instead of the hand-written record… works — verify with `python3 plugin/tests/run.py test_draft_verify`
## Non-goals
## Approach (options → choice → why)
1. use what exists: compare each git merge-base --is-ancestor exit code explicitly to 0 or 1 with the existing AncestorExitCodes helper, and check each trunk-red class against trunk before fixing it; fails if: a site exits 128 on a missing commit and is read as false. 2. replace the allowlist with one shared ancestor helper; likely outcome: one change touches all 20 sites and adds review load. 3. do less: fix sampo/control.py and sampo/pilotsig.py only and keep the allowlist; likely outcome: 18 sites stay truthy. Choice 1 (60%): the explicit 0/1 compare keeps the exit-code meaning per site and lets the allowlist shrink to zero, and the trunk check files a FIX only where the red is already on the base.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_smith_cards.py, plugin/tests/test_macos_portable.py.
## Execution prompt
## Steps
1. [x] T-5956: Check test_smith_cards.Portable and test_code_loop_break.ForcedEdit against trunk:…
2. [x] T-6000: 20 non-pm git merge-base --is-ancestor sites (release, rune, train, update, cli...) read…
3. [x] T-7561: Four test classes are red at HEAD of the lane base, before T-6698's change:…
4. [x] T-7998: AncestorExitCodes red on the base: sampo/control.py:202 main and sampo/pilotsig.py:198…
5. [x] T-8019: test_code_tui Cards: reuse the registry writer helper instead of the hand-written record…
## Resume here
<!-- auto -->
- 2026-12-01T04:55:04Z steps 5/5 done
- git: foreman/T-8298; 13 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/control.py, plugin/lib/sampo/headroom.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/train.py, plugin/lib/sampo/update.py
- touched since last checkpoint: plugin/tests/test_headroom.py, plugin/lib/sampo/headroom.py
- failures met: nameerror: name '__file__' is not defined. did you mean: '__name__'?
## Docs impact
none: internal refactor, no user-facing docs change
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_draft_verify 2>&1 | tail -40` → exit 0 · Ran 0 tests in 22.8s (0 jobs, 14 at a time; slowest: ; cpu 7.2 s); 7 more green in the cache / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T03:43:17Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_draft_verify 2>&1 | tail -40` → exit 0 · Ran 0 tests in 22.8s (0 jobs, 14 at a time; slowest: ; cpu 7.2 s); 7 more green in the cache / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T03:43:17Z)
- (ac 5) `timeout 900 python3 plugin/tests/run.py test_draft_verify 2>&1 | tail -40` → exit 0 · Ran 0 tests in 22.8s (0 jobs, 14 at a time; slowest: ; cpu 7.2 s); 7 more green in the cache / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T03:43:17Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_draft_verify 2>&1 | tail -40` → exit 0 · Ran 0 tests in 22.8s (0 jobs, 14 at a time; slowest: ; cpu 7.2 s); 7 more green in the cache / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T03:43:17Z)
- (step 1) `python3 -m unittest plugin.tests.test_smith_cards.Portable plugin.tests.test_code_loop_break.ForcedEdit` → exit 0 · Ran 9 tests in 86.2s (9 jobs, 14 at a time; slowest: ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 11s, Portable 9s, ForcedEdit.test_forced_edit_a_step_that_already_edited_is_not_forced 8s; cpu 44.6 s; waited 20 s of 86 s wall for a slot (23%), 107 s summed over jobs; left free slots to others: a priority run 2 s of 86 s wall) / OK [ran] [tree a75771d4d4a3] [world c30dcdb9a4] (2026-12-01T03:44:48Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger plugin.tests.test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 87 tests in 351.8s (80 jobs, 14 at a time; slowest: AncestorExitCodes 12s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_a_sensitive_file_refusal 3s; cpu 64.2 s; waited 324 s of 352 s wall for a slot (92%), 4151 s summed over jobs; left free slots to others: a priority run 38 s of 352 s wall); 42 more green in the cache / OK [ran] [tree 0f8348f0a9fc] [world c30dcdb9a4] (2026-12-01T03:58:03Z)
- (step 3) `python3 -m unittest plugin.tests.test_smith_budget.Looking plugin.tests.test_smith_small.PlanForm plugin.tests.test_code_loop_break.ForcedEdit plugin.tests.test_code_tui.Editors` → exit 0 · Ran 55 tests in 265.8s (42 jobs, 14 at a time; slowest: Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 11s, ForcedEdit.test_forced_edit_a_routine_the_do_tool_runs_counts_as_a_look_against_the_budget 11s, Looking.test_looking_the_same_test_run_again_with_nothing_edited_is_a_look 10s; cpu 183.9 s; waited 241 s of 266 s wall for a slot (91%), 2456 s summed over jobs; left free slots to others: a priority run 11 s of 266 s wall); 2 more green in the cache / OK [ran] [tree 0f8348f0a9fc] [world c30dcdb9a4] (2026-12-01T04:05:49Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 16.4s (0 jobs, 14 at a time; slowest: ; cpu 12.6 s); 128 more green in the cache / OK [ran] [tree 0f8348f0a9fc] [world c30dcdb9a4] (2026-12-01T04:06:13Z)
- (step 5) `python3 -m unittest plugin.tests.test_code_tui.Cards` → exit 0 · Ran 10 tests in 15.3s (1 jobs, 14 at a time; slowest: Cards 1s; cpu 7.7 s) / OK [ran] [tree 2360710db5d9] [world c30dcdb9a4] (2026-12-01T04:07:45Z)
- (step 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 11 at a time; slowest: ; cpu 2.5 s); 7 more green in the cache / OK [ran] [tree 2360710db5d9] [world c30dcdb9a4] (2026-12-01T04:42:59Z)
- (step 3) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 7 more green in the cache / OK [ran] [tree 2360710db5d9] [world c30dcdb9a4] (2026-12-01T04:43:05Z)
- (step 5) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 14 at a time; slowest: ; cpu 2.4 s); 7 more green in the cache / OK [ran] [tree 2360710db5d9] [world c30dcdb9a4] (2026-12-01T04:43:10Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 17.7s (0 jobs, 12 at a time; slowest: ; cpu 12.4 s); 128 more green in the cache / OK [ran] [tree 2360710db5d9] [world c30dcdb9a4] (2026-12-01T04:43:30Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 17.9s (0 jobs, 14 at a time; slowest: ; cpu 12.4 s); 128 more green in the cache / OK [ran] [tree 2360710db5d9] [world c30dcdb9a4] (2026-12-01T04:43:51Z)
- (step 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 1.3 s) / OK [ran] [tree 33170b0380a7] [world c30dcdb9a4] (2026-12-01T04:51:26Z)
- (step 3) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 1.3 s) / OK [ran] [tree 33170b0380a7] [world c30dcdb9a4] (2026-12-01T04:51:30Z)
- (step 5) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 7 tests in 1.8s (1 jobs, 14 at a time; slowest: DraftVerify 0s; cpu 1.3 s) / OK [ran] [tree 33170b0380a7] [world c30dcdb9a4] (2026-12-01T04:51:33Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger plugin.tests.test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 129 tests in 35.5s (87 jobs, 14 at a time; slowest: AncestorExitCodes 10s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 41.1 s; waited 33 s of 36 s wall for a slot (94%), 372 s summed over jobs; left free slots to others: a priority run 12 s of 36 s wall) / OK [ran] [tree 33170b0380a7] [world c30dcdb9a4] (2026-12-01T04:52:09Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger plugin.tests.test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 129 tests in 34.8s (87 jobs, 14 at a time; slowest: AncestorExitCodes 10s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s; cpu 39.9 s; waited 32 s of 35 s wall for a slot (93%), 336 s summed over jobs; left free slots to others: a priority run 10 s of 35 s wall) / OK [ran] [tree 33170b0380a7] [world c30dcdb9a4] (2026-12-01T04:52:46Z)
- (audit intent) `fm-reviewer pass 1+2 (AC, scope, intent); T-5956/T-7561 classes run on lane` → AC verify green; AncestorExitCodes OK; 5 trunk-red classes OK (56 tests). Pre-existing items captured T-9246, T-9250, T-9245 and train._dep_hold (in T-5955). NUMBERS: none: behaviour-preserving compare rewrites + helper arg; no runtime path change [tree d535cf2d349f] (2026-12-01T04:57:35Z)
- (audit edge) `fm-reviewer pass 1+2` → headroom._git_rc GIT_* fixed (GitRcTest, assertEqual 1); smith._register silent except pre-existing -> T-9244. No in-diff finding open [tree d535cf2d349f] (2026-12-01T04:57:35Z)
- (audit adversary) `/security-review` → destructive sinks cleared (killsafe refuses pid<=1); landlock fault path pre-existing -> T-9250 urgent [tree d535cf2d349f] (2026-12-01T04:57:35Z)
- (audit adversary) `fm-reviewer adversary pass (pass 1+2); /security-review not run` → destructive sinks cleared (killsafe refuses pid<=1); landlock fault path pre-existing -> T-9250 urgent [tree d535cf2d349f] (2026-12-01T04:57:39Z)
- `python3 -m unittest plugin.tests.test_pm_reopen.AncestorExitCodes` → ✗ exit 1 · Ran 1 tests in 13.7s (1 jobs, 14 at a time; slowest: AncestorExitCodes 7s; cpu 12.9 s) / FAILED (1 classes: test_pm_reopen.AncestorExitCodes) (start tree + this task's tests) [ran] [tree d535cf2d349f] [world c30dcdb9a4] (2026-12-01T04:58:14Z)
- `python3 -m unittest plugin.tests.test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 14 at a time; slowest: AncestorExitCodes 6s; cpu 10.6 s) / OK [ran] [tree d535cf2d349f] [world c30dcdb9a4] (2026-12-01T04:58:14Z)
- (ac 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 14 at a time; slowest: ; cpu 2.0 s); 7 more green in the cache / OK [ran] [tree d535cf2d349f] [world c30dcdb9a4] (2026-12-01T04:58:41Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 9.8s (0 jobs, 14 at a time; slowest: ; cpu 9.2 s); 128 more green in the cache / OK [ran] [tree d535cf2d349f] [world c30dcdb9a4] (2026-12-01T04:58:41Z)
- (ac 3) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 14 at a time; slowest: ; cpu 2.0 s); 7 more green in the cache / OK [ran] [tree d535cf2d349f] [world c30dcdb9a4] (2026-12-01T04:58:41Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 9.8s (0 jobs, 14 at a time; slowest: ; cpu 9.2 s); 128 more green in the cache / OK [ran] [tree d535cf2d349f] [world c30dcdb9a4] (2026-12-01T04:58:41Z)
- (ac 5) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 14 at a time; slowest: ; cpu 2.0 s); 7 more green in the cache / OK [ran] [tree d535cf2d349f] [world c30dcdb9a4] (2026-12-01T04:58:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3c0506c9837f] (2026-12-01T05:13:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ce4a15912600] (2026-12-01T05:15:51Z)
- (audit intent) `fm audit run (findings deferred to T-9258)` → ok [tree ce4a15912600] (2026-12-01T05:15:52Z)
- (audit adversary) `fm audit run (findings deferred to T-9258)` → ok [tree ce4a15912600] (2026-12-01T05:15:54Z)
- (ac 1) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 9.8s (0 jobs, 14 at a time; slowest: ; cpu 8.0 s); 7 more green in the cache / OK [ran] [tree ce4a15912600438ea9a1d9906abada4bfcf3ba76] [world c30dcdb9a4] (2026-12-01T05:40:41Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 15.7s (0 jobs, 14 at a time; slowest: ; cpu 12.5 s); 128 more green in the cache / OK [ran] [tree ce4a15912600438ea9a1d9906abada4bfcf3ba76] [world c30dcdb9a4] (2026-12-01T05:40:41Z)
- (ac 3) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 14 at a time; slowest: ; cpu 2.8 s); 7 more green in the cache / OK [ran] [tree ce4a15912600438ea9a1d9906abada4bfcf3ba76] [world c30dcdb9a4] (2026-12-01T05:40:41Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 17.2s (0 jobs, 14 at a time; slowest: ; cpu 12.6 s); 128 more green in the cache / OK [ran] [tree ce4a15912600438ea9a1d9906abada4bfcf3ba76] [world c30dcdb9a4] (2026-12-01T05:40:41Z)
- (ac 5) `python3 plugin/tests/run.py test_draft_verify` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 14 at a time; slowest: ; cpu 2.7 s); 7 more green in the cache / OK [ran] [tree ce4a15912600438ea9a1d9906abada4bfcf3ba76] [world c30dcdb9a4] (2026-12-01T05:40:41Z)
## Log
- 2026-11-29T23:25:28Z created
- 2026-12-01T03:39:47Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:40:34Z planning pass: scope plugin/tests/test_smith_cards.py, plugin/tests/test_macos_portable.py
- 2026-12-01T03:41:02Z lane: ~/.claude/foreman.lanes/T-8298 on foreman/T-8298
- 2026-12-01T03:41:06Z focused
- 2026-12-01T03:41:06Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T03:47:19Z set scope=['plugin/tests/test_smith_cards.py', 'plugin/tests/test_macos_portable.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/control.py', 'plugin/lib/sampo/headroom.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/reverify.py', 'plugin/lib/sampo/rune.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/update.py']
- 2026-12-01T03:47:26Z scope widened: test_pm_reopen.AncestorExitCodes (T-6000 allowlist to zero) needs its 13 lib files (the --is-ancestor sites it walks); T-7998's control.py/pilotsig.py sites are among them
- 2026-12-01T04:06:38Z set scope=['plugin/tests/test_smith_cards.py', 'plugin/tests/test_macos_portable.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/control.py', 'plugin/lib/sampo/headroom.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/reverify.py', 'plugin/lib/sampo/rune.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/update.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_code_tui.py']
- 2026-12-01T04:06:39Z scope widened: test_code_tui Cards (T-8019) uses smith._register, which gets an owner argument so a test can name its child as the owner
- 2026-12-01T04:50:29Z scope: plugin/tests/test_headroom.py: the new headroom._git_rc needs a test that GIT_DIR from a hook's env can't pick the repo (review finding, T-6000)
- 2026-12-01T04:59:04Z done
- 2026-12-01T04:59:17Z committed 7c1cb0b7d0 (14 files)
- 2026-12-01T05:16:03Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/rune.py: subprocess.run(g + ["merge-base", "--is-ancestor", rv, at], capture_output=True… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T05:39:44Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:05:21Z merged foreman/T-8298 in merge train
- 2026-12-01T06:05:42Z lane removed: ~/.claude/foreman.lanes/T-8298
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Measurements
none: behaviour-preserving compare rewrites and a helper arg; no runtime path change
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A fault must read as its own branch: compare git's exit code to 0 explicitly, and pin test assertions to the exact code (assertEqual 1), not assertNotEqual 0 which also passes on 124/127
## Files touched
- plugin/tests/test_pm_reopen.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/control.py
- plugin/lib/sampo/headroom.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/rune.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/update.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_code_tui.py
- plugin/tests/test_headroom.py
