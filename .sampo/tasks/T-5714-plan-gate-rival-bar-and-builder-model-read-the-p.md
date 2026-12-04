---
id: T-5714
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/protocols.json, plugin/tests/test_ptier_plan_gate.py]
depends_on: [T-5713]
source: self
created: 2026-11-22T06:35:53Z
updated: 2026-11-23T02:53:46Z
builder_model: haiku
base: 5b9cdc67c4cd63311eac439663c6fb0773fb5497
base_tree: 19c7c5ff9a2b3180d0efe1ddb6fa1dc03436e5ae
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T08:35:38Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/protocols.json, plugin/tests/test_ptier_plan_gate.py]
pilot_for: 2026-11-22T14:43:33Z
review_tree: f9ab9817ddc3
builder_returned: 2026-11-22T14:43:33Z
reviewed_tip: 6a213b2ed2b408358869296a6ae439bc24f131dd
ptier: risky
ptier_why: hook, guard, schema or migration path: plugin/protocols.json
accepted_at: 1795358728.2
lane_stop: merged 2026-11-22T16:23:20Z
lane_stop_tip: 902797719eae6eec0aa187a77fe1e23e56f98cdf
inferred_deps: [T-5704]
inferred_why: T-5704: named in its request
verified: strong
unproven: [docs, perf-typed]
---
# Plan gate, rival bar and builder model read the process tier
## Raw request
> T-5704 part b: the plan-time consumers of the process tier (T-5713's ptier_of, scope only). plan_gaps asks trivial and small plans for criteria and steps only; the cold rival read uses a 60 percent bar for a normal plan and 80 for a risky one; the builder brief picks haiku for trivial and small. One-way steps and L still always ask for the read; FOREMAN_PROCESS_TIER=off restores today's gate.
## Interpretation
Reading 1 (chosen): the plan-time consumers read the tier from scope alone (no diff exists yet): plan_gaps asks trivial and small plans for criteria and steps only (S's gate), the cold rival read uses a 60 percent bar for a normal plan and the old 80 for a risky one, and the builder brief picks haiku for trivial and small. Reading 2: score the plan from its words (a classifier over the Approach text). Ruled out: that is a model or a regex judging prose, and the scope globs and the claimed tier are already stated facts; a plan with no scope stays at its claimed tier.
## Assumptions (confidence)
## Acceptance criteria
- [x] A docs-scope or tests-scope M plan with no readings or options passes the plan gate; a code-scope M plan still names its gaps; a normal plan with a 70 percent choice asks no rival read and one at 55 does; a sensitive-scope plan asks one at 70; a one-way step asks for it at every tier; trivial and small briefs name haiku; the off switch restores today's gate — verify with `python3 plugin/tests/run.py test_ptier_plan_gate`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: change the one plan gate, plan_gaps (core.py:6460), whose callers are focus (cli.py:5072), the builder brief (lanes.py:3174), the race check (lanes.py:1762) and stage(): replace its at_least(b.tier, "M") tests (core.py:6469, 6478, 6488) and the one in _content_gaps (core.py:6243, 6283) with the tier from ptier_of(b) (scope only), so trivial and small plans take S's path (criteria, steps, door_gaps, one-way steps) and normal and risky keep M's; rival_gap (core.py:6415) takes its confidence bar from a new RACE_BAR_NORMAL = 60 for normal and keeps RACE_BAR = 80 (core.py:6307) for risky; one-way steps and L still always ask for the read; the refusal text in _EMPTY_SHAPE (core.py:6455) and protocols.json's M line say 60. The builder model line (lanes.py:3335-3341) picks haiku, effort medium, for trivial and small unless --model is given, and records builder_model as the route does so lane rework is measured by _lanes (lanes.py:2503). Fails if: an existing test builds an M plan with docs-only scope and expects the M gaps (test_plan_gate_reads, test_core, test_lanes); the builder runs those and sets FOREMAN_PROCESS_TIER=off in a test that means today's gate.
2) Move the S/M/L tier itself: a task whose scope scores trivial is re-tiered to S at capture. Fails if: tier is read in 40+ places (audits, docs, lessons) so one silent re-tier changes gates this task does not mean to touch, and the user's tier is lost from the brief.
3) Do less: only lower RACE_BAR from 80 to 60 and leave the plan gate and the model alone. Fails if: a doc fix still needs two readings and three options, the main cost named in the request.
Choice 1 (80%): one gate function means every caller follows; the off switch and the one-way rule keep the risky end exactly as today.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, docs/map/files-lib-4.md; past FIXes T-3707, T-3994, T-3995, T-5444, T-5471.
## Execution prompt
## Steps
1. [x] Write plugin/tests/test_ptier_plan_gate.py first: docs-scope and tests-scope M plans with no sections pass, a code-scope M plan names its gaps, the rival bar at 70 and 55 and on a sensitive scope, a one-way step at every tier, the model choice as a small pure helper, the off switch; run it red
2. [x] Make plan_gaps and _content_gaps (core.py:6243, 6283, 6469, 6478, 6488) take the tier from ptier_of(b); add RACE_BAR_NORMAL = 60 and a bar picker in rival_gap (core.py:6415); update _EMPTY_SHAPE (core.py:6455) and the M line of protocols.json to say 60
3. [x] In builder_brief (lanes.py:3335-3341) pick haiku with effort medium for trivial and small unless --model is given and record builder_model; run test_ptier_plan_gate then sampo check --affected, and set FOREMAN_PROCESS_TIER=off in any older test that means today's gate
## Resume here
<!-- auto -->
- 2026-11-22T09:23:42Z step 1/3: Write plugin/tests/test_ptier_plan_gate.py first: docs-scope and tests-scope M plans with no sections pass, a code-scope M plan names its gaps, the rival bar at 70 and 55 and on a sensitive scope, a one-way step at every tier, the model choice as a small pure helper, the off switch; run it red
- git: worktree-agent-a0d643911f9ed21fb; 5 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/skills/intake/references/delegate.md, plugin/tests/test_lanes.py, plugin/tests/test_ptier_plan_gate.py
- touched since last checkpoint: plugin/tests/test_ptier_plan_gate.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/skills/intake/references/delegate.md
## Docs impact
protocols.json M line, plugin/skills/intake/references/planning.md Tiers and Brief lines, the Approach empty-shape text
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ptier_plan_gate` → ✗ exit 1 · Ran 18 tests in 41.3s (4 jobs, 16 at a time; slowest: BuilderModel 0s, RivalBar 0s, PlanGate 0s; cpu 3.4 s; waited 36 s of 41 s wall for a slot (87%), 43 s summed over jobs) / FAILED (4 classes: test_ptier_plan_gate.PlanTier, test_ptier_plan_gate.PlanGate, test_ptier_plan_gate.BuilderModel, test_ptier_plan_gate.RivalBar) [ran] [tree 29fc6acc01db] [world c30dcdb9a4] (2026-11-22T08:39:25Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_score` → exit 0 · Ran 29 tests in 11.1s (6 jobs, 16 at a time; slowest: ProcessTierTable 0s, RivalBar 0s, PlanGate 0s; cpu 8.0 s) / OK [ran] [tree 54bd110674cf] [world c30dcdb9a4] (2026-11-22T08:40:47Z)
- (step 3) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_score` → exit 0 · Ran 29 tests in 11.1s (6 jobs, 16 at a time; slowest: ProcessTierTable 0s, RivalBar 0s, PlanGate 0s; cpu 8.0 s) / OK [ran] [tree 54bd110674cf] [world c30dcdb9a4] (2026-11-22T08:40:47Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads test_second test_reasoning test_ptier_score test_ptier_plan_gate` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 54 s [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T08:45:01Z)
- (step 2) `python3 plugin/tests/run.py test_ptier_plan_gate test_plan_gate_reads` → exit 0 · Ran 9 tests in 17.3s (1 jobs, 16 at a time; slowest: DoorReadsWhatTheStepActsOn 2s; cpu 9.5 s); 35 more green in the cache / OK [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T08:48:22Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_core --deadline 1500` → ✗ exit 1 · Ran 542 tests in 146.7s (249 jobs, 16 at a time; slowest: LaneRecovery 35s, Land 20s, PostMergeVerify 12s; cpu 216.7 s; waited 101 s of 147 s wall for a slot (69%), 1181 s summed over jobs) / FAILED (18 classes: test_lanes.Lanes.test_brief_carries_the_outline_of_each_scope_file, test_lanes.Lanes.test_brief_code_redacts_a_key_before_it_is_cut, test_lanes.Lanes.test_brief_carries_code, test_lanes.Lanes.test_brief_carries_the_callers_of_the_named_functions, test_lanes.Lanes.test_overlap_warn_names_the_unlanded_lane_that_changes_a_function_the_scope_names, +13 more) [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T08:50:50Z)
- (step 3) `python3 plugin/tests/run.py test_lanes --deadline 900` → ✗ exit 1 · Ran 225 tests in 222.7s (187 jobs, 16 at a time; slowest: Land 31s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 5s, Lanes.test_another_l … reen in the cache / FAILED (17 classes: test_lanes.Lanes.test_brief_code_holds_its_fence_and_strips_escape_bytes, test_lanes.Lanes.test_overlap_warn_names_the_unlanded_lane_that_changes_a_function_the_scope_names, test_lanes.Lanes.test_the_outline_and_callers_sections_stay_under_their_caps, test_lanes.Lanes.test_brief_cards_is_absent_for_a_generic_title_sharing_one_word, test_lanes.Lanes.test_brief_code_reads_a_big_file_by_its_regex, +12 more) [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T09:09:21Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k haiku test_ptier_plan_gate test_plan_gate_reads test_ptier_score` → ✗ exit 1 · run.py: no test matches test_plan_gate_reads, test_ptier_score with -k haiku [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T09:09:37Z)
- (step 3) `python3 plugin/tests/run.py test_ptier_plan_gate test_plan_gate_reads test_ptier_score test_second test_reasoning` → exit 0 · Ran 11 tests in 53.4s (10 jobs, 16 at a time; slowest: Reviewed.test_second_look_a_claim_that_does_not_hold_is_dropped_and_journaled 5s, SigtermRun 2s, LensSkills 1s; cpu 32.1 s; waited 13 s of 53 s wall for a slot (24%), 57 s summed over jobs); 107 more green in the cache / OK [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T09:10:37Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k haiku` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.8 s) / OK [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T09:10:45Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_plan_gate` → exit 0 · Ran 7 tests in 18.6s (1 jobs, 16 at a time; slowest: RivalBar 0s; cpu 7.2 s; waited 6 s of 19 s wall for a slot (32%), 6 s summed over jobs); 11 more green in the cache / OK [ran] [tree f9ab9817ddc3] [world c30dcdb9a4] (2026-11-22T09:11:11Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_plan_gate 2>&1 | tail -40` → ✗ exit 1 · Ran 23 tests in 9.9s (4 jobs, 16 at a time; slowest: RivalBar 0s, BuilderModel 0s, PlanGate 0s; cpu 7.8 s) / FAILED (1 classes: test_ptier_plan_gate.PlanTier) [ran] [tree 683ccd88ca9a] [world c30dcdb9a4] (2026-11-22T09:25:47Z)
- (step 1) `python3 plugin/tests/run.py test_ptier_plan_gate` → exit 0 · Ran 2 tests in 9.6s (1 jobs, 16 at a time; slowest: BuilderModel 0s; cpu 7.1 s); 21 more green in the cache / OK [ran] [tree f4d8d6e13b7c] [world c30dcdb9a4] (2026-11-22T09:38:16Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_plan_gate` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 23 more green in the cache / OK [ran] [tree f4d8d6e13b7c] [world c30dcdb9a4] (2026-11-22T09:38:20Z)
- (audit intent) `lead read of round 2 (902797719) against the seven review items` → pass: scope entries normalized, only prose files read as docs, the 80% bar text at call time, a light lane skips the route; criterion 1 green [tree f4d8d6e13b7c] (2026-11-22T09:39:41Z)
- (audit adversary) `lead read of plan_ptier on hostile scope entries` → pass: absolute, ~, backslash and ..-escaping entries keep the claimed tier (fail safe, never the cheap one); one code path makes the plan non-light [tree f4d8d6e13b7c] (2026-11-22T09:39:41Z)
- (audit edge) `lead check of the one wider red` → pass: test_code_loop_break ForcedEdit is red on trunk too (ran it on foreman/build: same failure), not from this lane [tree f4d8d6e13b7c] (2026-11-22T09:39:41Z)
- (audit operator) `lead read of delegate.md/planning.md` → pass: the haiku light-lane row and the plan-gate paragraph match the code [tree f4d8d6e13b7c] (2026-11-22T09:39:41Z)
- (audit maintainer) `lead read: plan_ptier computed once per plan_gaps, helpers placed after the route helpers, the _UI_MORE slip reverted` → pass [tree f4d8d6e13b7c] (2026-11-22T09:39:42Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_plan_gate test_plan_gate_reads` → exit 0 · Ran 49 tests in 39.1s (7 jobs, 16 at a time; slowest: DoorReadsWhatTheStepActsOn 2s, PlanTier 0s, RivalBar 0s; cpu 14.9 s; waited 20 s of 39 s wall for a slot (52%), 123 s summed over jobs) / OK [ran] [tree cd6fd3d72bb6] [world c30dcdb9a4] (2026-11-22T14:31:29Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_audits test_ptier_score test_diff_gates test_ptier_plan_gate` → exit 0 · Ran 85 tests in 69.0s (15 jobs, 16 at a time; slowest: DiffGates 16s, Accept 4s, NextHint 3s; cpu 33.0 s; waited 38 s of 69 s wall for a slot (55%), 270 s summed over jobs); 34 more green in the cache / OK [ran] [tree 1e59962b77ec] [world c30dcdb9a4] (2026-11-22T14:38:45Z)
- (audit intent) `test_ptier_plan_gate, test_plan_gate_reads, test_ptier_audits, test_ptier_score, test_diff_gates, test_audit, test_accept_check, test_left_out, test_docs all OK after merging onto trunk with T-5715` → pass: the plan gate, the cold rival bar and the builder model read the process tier from the plan's scope; docs-only and tests-only M plans pass with no readings or options; trivial and small briefs name haiku [tree 1e59962b77ec] (2026-11-22T14:45:26Z)
- (audit adversary) `read the core.py conflict region (adjacent additions)` → pass: T-5715's audit-tier helpers and T-5714's plan-tier helpers both kept; nothing dropped [tree 1e59962b77ec] (2026-11-22T14:45:26Z)
- (audit edge) `checked the test base switch FOREMAN_PROCESS_TIER=off against T-5715's tier-on classes` → pass: a TierOn mixin pops the switch for the six classes that need it; both lanes' tests green [tree 1e59962b77ec] (2026-11-22T14:45:26Z)
- (audit operator) `checked builder model choice` → pass: trivial and small briefs name haiku, cutting builder cost on the commonest tier [tree 1e59962b77ec] (2026-11-22T14:45:27Z)
- (audit maintainer) `read the merge and the mixin` → pass: small; LESSON recorded about global switches in a test base [tree 1e59962b77ec] (2026-11-22T14:45:27Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_plan_gate` → exit 0 · Ran 23 tests in 4.8s (4 jobs, 16 at a time; slowest: BuilderModel 0s, RivalBar 0s, PlanGate 0s; cpu 4.8 s) / OK [ran] [tree f26e4da91190] [world c30dcdb9a4] (2026-11-23T02:50:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a213b2ed)` → as recorded before the merge, after lane tip 6a213b2ed [tree f26e4da91190] (2026-11-23T02:50:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a213b2ed)` → as recorded before the merge, after lane tip 6a213b2ed [tree f26e4da91190] (2026-11-23T02:50:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a213b2ed)` → as recorded before the merge, after lane tip 6a213b2ed [tree f26e4da91190] (2026-11-23T02:50:08Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a213b2ed)` → as recorded before the merge, after lane tip 6a213b2ed [tree f26e4da91190] (2026-11-23T02:50:08Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a213b2ed)` → as recorded before the merge, after lane tip 6a213b2ed [tree f26e4da91190] (2026-11-23T02:50:08Z)
## Log
- 2026-11-22T06:35:53Z created
- 2026-11-22T06:36:46Z set priority=urgent
- 2026-11-22T06:39:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5714.builder.md
- 2026-11-22T07:04:48Z from T-5713 review, fix when wiring: union ptier files with the diff paths from _changed_lines before the path floor; FOREMAN_PROCESS_TIER=off keeps the SECURITY and sensitive floors; normalise stored tier case; exclude whitespace-only changes in .py and Makefiles from trivial
- 2026-11-22T08:35:38Z focused
- 2026-11-22T08:35:38Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T09:12:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T09:38:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T14:28:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a0d643911f9ed21fb removed, work kept on worktree-agent-a0d643911f9ed21fb (forced: parked by the 08:05/08:24 train for a conflict with new trunk; a builder merges foreman/build and resolves)
- 2026-11-22T14:28:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5714.builder.md
- 2026-11-22T14:29:56Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-af863020933985fc7: its start point is now this checkout's (was 8bbc2c773); work done in the other is not in this diff
- 2026-11-22T14:29:56Z focused
- 2026-11-22T14:43:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T15:12:09Z land: parked: conflicts with foreman/build: plugin/lib/sampo/core.py
- 2026-11-22T16:23:20Z merged worktree-agent-af863020933985fc7 in merge train
- 2026-11-22T16:27:04Z scope: widened by the lane diff reviewed and merged at tip 6a213b2ed (land)
- 2026-11-22T16:27:13Z land: close refused: T-5714 not finished, nothing ran: 1 thing missing; docs impact names planning.md, which doesn't exist (plugin/skills/intake/references/planning.md?); its lane is kept @ b48b9ac66fbc 6a213b2ed 7feb5fa749b2
- 2026-11-22T18:46:27Z land: close refused: T-5714 not finished, nothing ran: 1 thing missing; docs impact names planning.md, which doesn't exist (plugin/skills/intake/references/planning.md?); its lane is kept @ b48b9ac66fbc 6a213b2ed d65d9c5423f1
- 2026-11-22T20:22:53Z land: close refused: T-5714 not finished, nothing ran: 1 thing missing; docs impact names planning.md, which doesn't exist (plugin/skills/intake/references/planning.md?); its lane is kept @ b48b9ac66fbc 6a213b2ed 43dedc7f8b7d
- 2026-11-22T21:12:49Z land: close refused: T-5714 not finished, nothing ran: 1 thing missing; docs impact names planning.md, which doesn't exist (plugin/skills/intake/references/planning.md?); its lane is kept @ b48b9ac66fbc 6a213b2ed 1b55ee0c5f21
- 2026-11-22T22:57:47Z land: close refused: T-5714 not finished, nothing ran: 1 thing missing; docs impact names planning.md, which doesn't exist (plugin/skills/intake/references/planning.md?); its lane is kept @ b48b9ac66fbc 6a213b2ed 3d5550044e75
- 2026-11-23T02:50:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:50:22Z done
- 2026-11-23T02:50:22Z land: close commit pending
- 2026-11-23T02:53:44Z committed 4f89dc7df (1 file)
- 2026-11-23T02:53:46Z land: close committed
- 2026-11-23T02:53:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af863020933985fc7
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5713 [PERFORMANCE M, done, 3 steps] Process tier: a model-free risk score for each change — lesson: Classify by the path and the diff, never by a name: a production fi…
- T-5704 [PERFORMANCE L, planned, 1 steps] Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely…
- T-5715 [PERFORMANCE M, planned, 3 steps] Close and accept audits read the process tier
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- the similar finished task took 3 steps
- start here (files T-5713 touched): plugin/tests/test_ptier_score.py, plugin/lib/sampo/core.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_close_one_view.py, p…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: An M plan whose scope is only docs or tests now pays S's plan gate (criteria and steps), the cold rival read is asked under 60% (80% on a sensitive scope) instead of a flat 80%, and a trivial or small brief names haiku at medium effort; FOREMAN_PROCESS_TIER=off restores the old gate (T-5714).
TITLE: Plan gate, rival bar and builder model read the process tier (T-5714)
LESSON: When a new tier signal arrives before the data it needs exists (no diff at plan time), score from what does exist (the scope) and make the off switch return the old behaviour exactly, bar included.
NUMBERS: none: a gate change; the rival bar moves from 80 to 60 for a normal plan and the tests pin each side
DOCS: protocols.json M line, planning.md Tiers and Brief lines, the Approach empty-shape text
## Measurements
none: a gate change; the rival bar moves from 80 to 60 for a normal plan and the tests pin each side
## Lessons
- When a new tier signal arrives before the data it needs exists (no diff at plan time), score from what does exist (the scope) and make the off switch return the old behaviour exactly, bar included.
## Files touched
- plugin/tests/test_ptier_plan_gate.py
- plugin/lib/sampo/core.py
- plugin/skills/intake/references/planning.md
- plugin/protocols.json
- plugin/lib/sampo/lanes.py
- plugin/tests/helpers.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
- plugin/skills/intake/references/delegate.md
- plugin/tests/test_ptier_audits.py
