---
id: T-6145
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:34:50Z
updated: 2026-11-23T04:33:07Z
asked: derived
builder_model: haiku
base: 017486b794e4bd9fa85092ac316edddd6c94d6c1
base_tree: 2bc0b2a8df9d11e280b6960c767e510f984f3b58
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:39:12Z
plan0_scope: []
builder_returned: 2026-11-23T03:54:32Z
pilot_for: 2026-11-23T03:54:32Z
pilot_done_for: 2026-11-23T03:54:32Z
pilot_done_tip: 89d587e174e1062b4609bf26fdac695310d881fd
pilot_outcome: exception
reviewed_tip: 89d587e174e1062b4609bf26fdac695310d881fd
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/lanes.py, plugin/lib/sampo/louhi.py, plugin/web/live/board.js
accepted_tip: 89d587e174e1062b4609bf26fdac695310d881fd
accepted_at: 1795406088.7
lane_stop: merged 2026-11-23T04:01:38Z
verified: strong
---
# Baseline red on trunk HEAD (part 2 of T-6129): test_exam.LanesKind, test_exam_gap.Gap, test_piped_gate_hint.BriefShowsTheUnpipedGate, test_native_decisions.AgentCalls
## Raw request
> Baseline red on trunk HEAD (part 2 of T-6129): test_exam.LanesKind, test_exam_gap.Gap, test_piped_gate_hint.BriefShowsTheUnpipedGate, test_native_decisions.AgentCalls
## Interpretation
Part 2 of the trunk HEAD red (see T-6129): test_exam.LanesKind (the lanes drill recovers 2 of 3 stops by cause: lanes_recovered/kept/dup and the stop cause mapping louhi.STOPS), test_exam_gap.Gap (the gap chart draws outside its box for empty, one-point or negative gaps), test_piped_gate_hint.BriefShowsTheUnpipedGate (the builder brief no longer names the builder's own command unpiped with its reason on one line: likely the T-5963/T-6106 brief changes), test_native_decisions.AgentCalls (agent_ok no longer defers a call with no type or a general-purpose one). Reading 1 (chosen): bisect each to its merge, fix the wrong side. Reading 2: skip slow test_exam; ruled out, the full suite runs it.
## Assumptions (confidence)
## Acceptance criteria
- [x] the four classes pass on the lane tip merged with trunk with no test's intent weakened — verify with `python3 plugin/tests/run.py test_exam.LanesKind test_exam_gap test_piped_gate_hint test_native_decisions`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: run.py's run-cache records (which tree first failed each class), git log -S on the asserted string, and each culprit merge's brief. Bisect each class to its merge, fix the side that is wrong per that merge's brief, one commit per class. fails if: the brief change (T-6106: the final message is the report) removed the line on purpose: then the hint moves to where the brief still speaks to the builder, and the test follows with the reason. 2) Revert the culprit merges. fails if: they carry wanted features. 3) Do less: fix the three fast classes and leave test_exam. fails if: the ship stays red. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] for each class: run it on trunk, find the culprit merge, read its brief
2. [x] fix each, one commit per class naming the culprit task; run the four classes plus test_left_out test_docs
## Resume here
<!-- auto -->
- 2026-11-23T03:43:44Z step 1/2: for each class: run it on trunk, find the culprit merge, read its brief
- git: worktree-agent-a58f2ed07677a655d; 1 uncommitted: plugin/lib/sampo/louhi.py
- touched since last checkpoint: plugin/lib/sampo/louhi.py
## Docs impact
none: the drill's docstring names the stand-in review; no user doc changes
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_exam.LanesKind test_exam_gap test_piped_gate_hint test_native_decisions` → ✗ exit 1 · Ran 22 tests in 51.8s (8 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 41s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 51.0 s); 13 more green in the cache / FAILED (4 classes: test_piped_gate_hint.BriefShowsTheUnpipedGate, test_native_decisions.AgentCalls, test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept, test_exam_gap.Gap) [ran] [tree 5c317a44a446] [world c30dcdb9a4] (2026-11-23T03:40:10Z)
- (step 1) `python3 plugin/tests/run.py test_exam_gap.Gap` → ✗ exit 1 · Ran 11 tests in 9.9s (1 jobs, 16 at a time; slowest: Gap 3s; cpu 8.4 s) / FAILED (1 classes: test_exam_gap.Gap) [ran] [tree 5b73a38c283a] [world c30dcdb9a4] (2026-11-23T03:44:51Z)
- (step 1) `python3 plugin/tests/run.py test_exam_gap.Gap` → exit 0 · Ran 11 tests in 20.3s (1 jobs, 16 at a time; slowest: Gap 3s; cpu 13.3 s) / OK [ran] [tree 90e34d069282] [world c30dcdb9a4] (2026-11-23T03:45:34Z)
- (step 2) `python3 plugin/tests/run.py test_piped_gate_hint` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 16 at a time; slowest: BriefShowsTheUnpipedGate 0s; cpu 9.4 s); 2 more green in the cache / OK [ran] [tree 2d5d2ccb13e7] [world c30dcdb9a4] (2026-11-23T03:46:12Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape.ContractRepoRules test_lane_brief` → exit 0 · Ran 61 tests in 18.2s (34 jobs, 16 at a time; slowest: SizeCap 2s, WorkingSet 2s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 2s; cpu 37.1 s) / OK [ran] [tree 2d5d2ccb13e7] [world c30dcdb9a4] (2026-11-23T03:46:34Z)
- (step 3) `python3 plugin/tests/run.py test_exam.LanesKind -k the_drill_recovers` → ✗ exit 1 · Ran 1 tests in 34.5s (1 jobs, 16 at a time; slowest: LanesKind 34s; cpu 19.1 s) / FAILED (1 classes: test_exam.LanesKind) [ran] [tree 4e9b9183b9cc] [world c30dcdb9a4] (2026-11-23T03:48:00Z)
- (step 3) `python3 plugin/tests/run.py test_exam.LanesKind -k the_drill_recovers` → ✗ exit 1 · Ran 1 tests in 30.7s (1 jobs, 16 at a time; slowest: LanesKind 30s; cpu 16.7 s) / FAILED (1 classes: test_exam.LanesKind) [ran] [tree 88595d0c7ac6] [world c30dcdb9a4] (2026-11-23T03:49:04Z)
- (step 3) `python3 plugin/tests/run.py test_exam.LanesKind -k the_drill_recovers` → exit 0 · Ran 1 tests in 24.6s (1 jobs, 16 at a time; slowest: LanesKind 24s; cpu 11.6 s) / OK [ran] [tree 36d752341a42] [world c30dcdb9a4] (2026-11-23T03:49:43Z)
- (step 3) `python3 plugin/tests/run.py test_exam.LanesKind` → exit 0 · Ran 5 tests in 38.7s (5 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 27s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 5s; cpu 35.5 s) / OK [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:50:33Z)
- (step 4) `python3 plugin/tests/run.py test_exam.LanesKind test_exam_gap test_piped_gate_hint test_native_decisions` → ✗ exit 1 · Ran 21 tests in 49.3s (7 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 36s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 44.5 s); 14 more green in the cache / FAILED (1 classes: test_native_decisions.AgentCalls) [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:51:31Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 98 tests in 29.9s (32 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 4s, DocsImpactResolve 3s; cpu 38.1 s; waited 7 s of 30 s wall for a slot (23%), 48 s summed over jobs); 44 more green in the cache / OK [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:52:04Z)
- (step 6) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:52:08Z)
- (step 5) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 142 tests in 12.1s (42 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, DocsImpactResolve 2s; cpu 21.1 s) / OK [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:52:23Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief` → exit 0 · Ran 72 tests in 19.8s (13 jobs, 16 at a time; slowest: Lanes 18s, LaneRecovery 2s, LocalBuilder 1s; cpu 22.2 s) / OK [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:52:47Z)
- `python3 plugin/tests/run.py test_exam.LanesKind test_exam_gap test_piped_gate_hint` → ✗ exit 1 · Ran 17 tests in 59.9s (7 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 48s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 56.0 s); 2 more green in the cache / FAILED (3 classes: test_piped_gate_hint.BriefShowsTheUnpipedGate, test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept, test_exam_gap.Gap) (start tree + this task's tests) [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:54:03Z)
- `python3 plugin/tests/run.py test_exam.LanesKind test_exam_gap test_piped_gate_hint` → exit 0 · Ran 0 tests in 11.3s (0 jobs, 16 at a time; slowest: ; cpu 10.2 s); 19 more green in the cache / OK [ran] [tree d8707c76f80f] [world c30dcdb9a4] (2026-11-23T03:54:03Z)
- (audit intent) `read the three fixes: board.js guards d.native, brief_contract always emits the unpiped own-command line, the lanes drill records a stand-in self audit before merge` → each restores its test's intent per the culprit brief [tree d8707c76f80f] (2026-11-23T03:54:47Z)
- (audit edge) `stand-in audit only in the drill's throwaway home; trunk gate still refuses the red merge` → confined to the exam drill [tree d8707c76f80f] (2026-11-23T03:54:47Z)
- (ac 1) `python3 plugin/tests/run.py test_exam.LanesKind test_exam_gap test_piped_gate_hint test_native_decisions` → exit 0 · Ran 25 tests in 60.4s (9 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 43s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 45.6 s); 11 more green in the cache / OK [ran] [tree 38623f1b7119] [world c30dcdb9a4] (2026-11-23T04:04:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 89d587e17)` → as recorded before the merge, after lane tip 89d587e17 [tree 38623f1b7119] (2026-11-23T04:04:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 89d587e17)` → as recorded before the merge, after lane tip 89d587e17 [tree 38623f1b7119] (2026-11-23T04:04:22Z)
## Log
- 2026-11-23T03:34:50Z created
- 2026-11-23T03:38:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6145.builder.md
- 2026-11-23T03:39:12Z focused
- 2026-11-23T03:39:12Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:54:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T03:54:33Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:01:38Z merged worktree-agent-a58f2ed07677a655d in merge train
- 2026-11-23T04:04:30Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:04:35Z done
- 2026-11-23T04:04:35Z land: close commit pending
- 2026-11-23T04:33:06Z committed 51f1592ac (1 file)
- 2026-11-23T04:33:07Z land: close committed
- 2026-11-23T04:33:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a58f2ed07677a655d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- T-5903 [FIX M, done, 7 steps] After an unexplained session loss, sampo recover names the likely cause before anything is relaunched: the kill in the user journal and the…
- T-6129 [FIX M, active, 2 steps] Baseline red: `python3 plugin/tests/run.py -j 6` fails…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- the similar finished task took 7 steps
## Close fields
CHANGELOG: The gap chart, the lane brief's unpiped evidence line and the lanes exam drill's review hold are green on trunk again (T-6145)
TITLE: Turn three baseline-red test classes green on trunk (T-6145)
LESSON: A gate added to every path must be satisfied by every harness that drives that path, and a guard on a panel's input belongs where the panel reads it.
NUMBERS: none: three test classes made green, no measured quantity
DOCS: none: the drill's docstring names the stand-in review; no user doc changes
WHY-NOT-CAUGHT: Each class went red on trunk after its culprit merged because its test was not run in that culprit's lane; a run of the named classes there would have caught all three.
LENSES: cost: one extra audit call per drilled lane, ~0 in production; error: the audit fails inside the drill's throwaway home only, fails open for the drill; races: none, the audit text is constant; test: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept fails without the review call; input: no untrusted text, the audit fields are literals and ids are Sampo's own T-numbers.
## Measurements
none: three test classes made green, no measured quantity
## Why not caught
Each class went red on trunk after its culprit merged because its test was not run in that culprit's lane; a run of the named classes there would have caught all three.
## Lessons
- A gate added to every path must be satisfied by every harness that drives that path, and a guard on a panel's input belongs where the panel reads it.
## Plan gaps
- failed first: step 1 for each class: run it on trunk, find the culprit merge, read its brief
## Files touched
- plugin/lib/sampo/louhi.py
- plugin/web/live/board.js
- plugin/tests/test_exam_gap.py
- plugin/lib/sampo/lanes.py
