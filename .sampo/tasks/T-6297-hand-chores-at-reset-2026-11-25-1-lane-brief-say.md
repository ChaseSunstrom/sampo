---
id: T-6297
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T07:13:13Z
updated: 2026-11-25T09:02:47Z
asked: derived
builder_model: haiku
base: dd5c82727e5ba66ab538e79fd8bd2b335ba727dc
base_tree: c7ba86c0b4b35b4a74db5075d59563454b3757d6
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T08:06:56Z
plan0_scope: []
builder_returned: 2026-11-25T08:18:40Z
pilot_for: 2026-11-25T08:18:40Z
review_tree: f73f436c6870
pilot_ok: [adversary:0cf46b89e84612de8375f13fd265b398f1fcd0c6]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T08:19:48Z
changes_asked_tree: f73f436c6870
pilot_outcome: exception
pilot_done_for: 2026-11-25T08:18:40Z
pilot_done_tip: 0cf46b89e84612de8375f13fd265b398f1fcd0c6
lane_stop: merged 2026-11-25T08:30:54Z
ptier: small
ptier_why: claimed S
verified: strong
---
# Hand chores at reset 2026-11-25: (1) lane brief says 'fill every TODO in state/plans/ID.PLANS.json' but the Ward refuses every write there, so the lead copies it to the scratchpad; the brief writes the skeleton to a writable draft path and names that. (2) lane resume after changes_asked does not put the open review findings in the builder brief, so the lead pastes 'run sampo lane fixes ID' into each prompt; the resume brief carries them
## Raw request
> Hand chores at reset 2026-11-25: (1) lane brief says 'fill every TODO in state/plans/ID.PLANS.json' but the Ward refuses every write there, so the lead copies it to the scratchpad; the brief writes the skeleton to a writable draft path and names that. (2) lane resume after changes_asked does not put the open review findings in the builder brief, so the lead pastes 'run sampo lane fixes ID' into each prompt; the resume brief carries them
## Interpretation
Two hand chores the lead did at the 2026-11-25 reset. (1) `sampo lane brief` and `sampo task plan` (lanes.py:5415, cli.py:5210) say 'fill every TODO in state/.../plans/ID.PLANS.json', but the Ward refuses every Edit and interpreter write under state/, so the lead copies the file to a scratch path, edits it and passes that copy. (2) `sampo lane resume ID` after changes_asked writes a builder brief with no review findings, so the lead pastes them (from `sampo lane fixes`, cut at ~300 chars a line) into the Agent prompt by hand; a builder cannot run `sampo lane fixes` from its lane. Reading 1 (chosen): the skeleton is written to a draft path the guard lets the lead edit, and the resume brief carries the open findings in full. Reading 2: let the Ward allow the plans folder. Ruled out: state/ stays write-protected by design.
## Assumptions (confidence)
## Acceptance criteria
- [x] the plan hint names a path the lead may edit — verify with `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable`
- [x] a resume brief after changes_asked lists the open findings — verify with `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings`
## Non-goals
## Approach (options → choice → why)
1) The skeleton goes to a git-ignored draft path in the project (.fm-scratch/plans/ID.PLANS.json, which scope_drift already ignores) and both hints name it; `task plan --file` reads it as today. The resume brief gets a 'Review findings to fix' section from fixes_for (full text, lens, severity, file:line), the same list `sampo lane fixes` prints. Likely: the lead edits the named file in place and launches the printed Agent line unchanged. 2) A `sampo task plan ID --set field=...` verb instead of a file. Fails: plans are multi-field JSON; one file is the shape the lead already writes. 3) Do less: only print the findings beside the launch line. Fails: the lead still pastes them. 4) Use what exists: fixes_for (lanes.py:1974) already gathers a lane's findings after its builder's last return; _folded_block adds the folded follow-ups; the builder brief writer already has Resume and section blocks; .fm-scratch/ is already the builders' ignored draft folder. Choice 1 built on 4 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: PlanDraftWritable and ResumeCarriesFindings red on trunk
2. [x] plan skeleton written to .fm-scratch/plans/ID.PLANS.json (created git-ignored if missing), both hints (lanes.py and cli.py) name it, and the guard check that the lead's Edit there is allowed is in the test
3. [x] resume brief: a 'Review findings to fix' section from fixes_for plus _folded_block, full text with lens and severity; findings come from the ledger, not the 300-char print
## Resume here
<!-- auto -->
- 2026-11-25T08:16:33Z step 3/3: resume brief: a 'Review findings to fix' section from fixes_for plus _folded_block, full text with lens and severity; findings come from the ledger, not the 300-char print
- git: worktree-agent-a5a589b3a9fc2d5f5; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
none: the hints in lanes.py and cli.py name the new path; no doc describes the old state/plans path.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable` → ✗ exit 1 · Ran 2 tests in 6.9s (1 jobs, 16 at a time; slowest: PlanDraftWritable 1s; cpu 5.2 s) / FAILED (1 classes: test_lanes.PlanDraftWritable) [ran] [tree 9482d3419d6e] [world c30dcdb9a4] (2026-11-25T08:11:05Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings` → ✗ exit 1 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 0s; cpu 1.4 s) / FAILED (1 classes: test_lanes.ResumeCarriesFindings) [ran] [tree 9482d3419d6e] [world c30dcdb9a4] (2026-11-25T08:11:08Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings` → ✗ exit 1 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s; cpu 1.6 s) / FAILED (1 classes: test_lanes.ResumeCarriesFindings) [ran] [tree 2519087358e2] [world c30dcdb9a4] (2026-11-25T08:11:18Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable` → ✗ exit 1 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: PlanDraftWritable 0s; cpu 1.5 s) / FAILED (1 classes: test_lanes.PlanDraftWritable) [ran] [tree 2d06fb2d4210] [world c30dcdb9a4] (2026-11-25T08:11:47Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable` → ✗ exit 1 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: PlanDraftWritable 1s; cpu 1.5 s) / FAILED (1 classes: test_lanes.PlanDraftWritable) [ran] [tree 5b4bb3779074] [world c30dcdb9a4] (2026-11-25T08:11:57Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: PlanDraftWritable 1s; cpu 1.6 s) / OK [ran] [tree e3e4b0890ba6] [world c30dcdb9a4] (2026-11-25T08:12:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s; cpu 1.6 s) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:13:02Z)
- (step 4) `python3 plugin/tests/run.py test_plan_gate test_task_plan` → exit 0 · Ran 59 tests in 56.9s (9 jobs, 16 at a time; slowest: TaskPlanFile 2s, RivalSpawn 2s, DoorReadsWhatTheStepActsOn 1s; cpu 24.4 s; waited 37 s of 57 s wall for a slot (65%), 139 s summed over jobs) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:14:04Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k FoldFollowUp` → exit 0 · Ran 21 tests in 10.1s (21 jobs, 16 at a time; slowest: FoldFollowUp.test_urgent_security_and_other_sources_are_filed_never_folded 1s, FoldFollowUp.test_a_lane_takes_a_few_folded_items_then_the_rest_are_tasks 1s, FoldFollowUp.test_a_merged_lane_waiting_on_its_close_is_landed 1s; cpu 9.7 s; waited 8 s of 10 s wall for a slot (82%), 74 s summed over jobs; left free slots to others: a priority run 1 s of 10 s wall) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:14:18Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k Recover` → exit 0 · Ran 35 tests in 29.8s (31 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 3s, LaneRecovery.test_the_cap_never_blocks_a_task_whose_lane_is_being_worked 3s; cpu 20.4 s; waited 23 s of 30 s wall for a slot (78%), 234 s summed over jobs; left free slots to others: a priority run 5 s of 30 s wall) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:14:49Z)
- (step 4) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 24.3s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsProof 3s, DocsImpactResolve 3s; cpu 37.6 s) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:15:18Z)
- (step 4) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:15:22Z)
- `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable` → ✗ exit 1 · Ran 2 tests in 8.0s (1 jobs, 16 at a time; slowest: PlanDraftWritable 1s; cpu 6.1 s) / FAILED (1 classes: test_lanes.PlanDraftWritable) (start tree + this task's tests) [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:15:38Z)
- `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: PlanDraftWritable 1s; cpu 1.6 s) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:15:38Z)
- `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable -k ResumeCarriesFindings` → ✗ exit 1 · Ran 3 tests in 6.9s (2 jobs, 16 at a time; slowest: PlanDraftWritable 1s, ResumeCarriesFindings 1s; cpu 5.7 s) / FAILED (2 classes: test_lanes.PlanDraftWritable, test_lanes.ResumeCarriesFindings) (start tree + this task's tests) [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:15:55Z)
- `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable -k ResumeCarriesFindings` → exit 0 · Ran 3 tests in 2.1s (2 jobs, 16 at a time; slowest: PlanDraftWritable 1s, ResumeCarriesFindings 1s; cpu 2.0 s) / OK [ran] [tree 5758fd6196da] [world c30dcdb9a4] (2026-11-25T08:15:55Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings` → ✗ exit 1 · Ran 2 tests in 3.9s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s; cpu 2.0 s) / FAILED (1 classes: test_lanes.ResumeCarriesFindings) [ran] [tree dde2859aa956] [world c30dcdb9a4] (2026-11-25T08:16:27Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings` → ✗ exit 1 · Ran 2 tests in 17.2s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s; cpu 1.9 s; waited 13 s of 17 s wall for a slot (77%), 13 s summed over jobs) / FAILED (1 classes: test_lanes.ResumeCarriesFindings) [ran] [tree 2ed5e21225c1] [world c30dcdb9a4] (2026-11-25T08:17:37Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s; cpu 1.8 s) / OK [ran] [tree f73f436c6870] [world c30dcdb9a4] (2026-11-25T08:17:45Z)
- `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable -k ResumeCarriesFindings` → ✗ exit 1 · Ran 4 tests in 9.2s (2 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s, PlanDraftWritable 1s; cpu 6.7 s) / FAILED (2 classes: test_lanes.PlanDraftWritable, test_lanes.ResumeCarriesFindings) (start tree + this task's tests) [ran] [tree f73f436c6870] [world c30dcdb9a4] (2026-11-25T08:18:01Z)
- `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable -k ResumeCarriesFindings` → exit 0 · Ran 4 tests in 2.4s (2 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s, PlanDraftWritable 1s; cpu 2.2 s) / OK [ran] [tree f73f436c6870] [world c30dcdb9a4] (2026-11-25T08:18:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f73f436c6870] (2026-11-25T08:20:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k PlanDraftWritable` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: PlanDraftWritable 1s; cpu 1.6 s) / OK [ran] [tree 2c64f01df15f] [world c30dcdb9a4] (2026-11-25T08:56:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k ResumeCarriesFindings` → exit 0 · Ran 2 tests in 3.3s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 1s; cpu 1.9 s) / OK [ran] [tree 2c64f01df15f] [world c30dcdb9a4] (2026-11-25T08:56:45Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0cf46b89e)` → as recorded before the merge, after lane tip 0cf46b89e [tree 2c64f01df15f] (2026-11-25T08:56:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0cf46b89e)` → as recorded before the merge, after lane tip 0cf46b89e [tree 2c64f01df15f] (2026-11-25T08:56:45Z)
## Log
- 2026-11-25T07:13:13Z created
- 2026-11-25T08:06:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6297.builder.md
- 2026-11-25T08:06:56Z focused
- 2026-11-25T08:06:56Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T08:18:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-25T08:21:40Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits were made. Both the lanes.py edit and the ANDON.md write were refused by Sampo leases held by other sessions, so I stopped there.**Blocked:** `plugin/lib/sampo/lanes.py::_findings_section` is leas
- 2026-11-25T08:30:54Z merged worktree-agent-a5a589b3a9fc2d5f5 in merge train
- 2026-11-25T08:56:58Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T08:57:03Z done
- 2026-11-25T08:57:03Z land: close commit pending
- 2026-11-25T09:02:45Z committed 91d099e24 (1 file)
- 2026-11-25T09:02:46Z land: close committed
- 2026-11-25T09:02:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5a589b3a9fc2d5f5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-5963 [PERFORMANCE M, done, 1 steps] Builder and reviewer reports reach the lead as at most 6 lines: the report file write works and the land reads close lines from it …
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- decision 2026-11-25: [confidence: 85%] After the 2026-11-25 reset two copies of conversation e43fecc5 run: the reset-started one in tmux sampo (pid 2440935, driving the …
## Close fields
CHANGELOG: Plan skeletons are written to .fm-scratch/plans (git-ignored, writable under the Ward) and a resume brief carries the open review findings in full (T-6297).
TITLE: Plan draft path is writable; resume carries review findings in full (T-6297)
LESSON: A file the Ward guards cannot be the one a hint tells the lead to fill in; name a writable path, and carry the data a brief needs in the brief, not in a 300-character print.
NUMBERS: resume brief findings: 300-character print per finding → full text up to 6000 characters for the section (unit tests: ResumeCarriesFindings, PlanDraftWritable)
DOCS: none: the hints in lanes.py and cli.py name the new path; no doc describes the old state/plans path.
WHY-NOT-CAUGHT: the plan-refusal test asserted the state/plans path, so the hint and the Ward conflict were never exercised together; PlanDraftWritable now checks the Edit guard on the draft and the state file.
## Measurements
resume brief findings: 300-character print per finding → full text up to 6000 characters for the section (unit tests: ResumeCarriesFindings, PlanDraftWritable)
## Why not caught
the plan-refusal test asserted the state/plans path, so the hint and the Ward conflict were never exercised together; PlanDraftWritable now checks the Edit guard on the draft and the state file.
## Lessons
- A file the Ward guards cannot be the one a hint tells the lead to fill in; name a writable path, and carry the data a brief needs in the brief, not in a 300-character print.
## Plan gaps
- failed first: step 1 test-first: PlanDraftWritable and ResumeCarriesFindings red on trunk
- failed first: step 2 plan skeleton written to .fm-scratch/plans/ID.PLANS.json (created git-ignored if missing), both hin…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
