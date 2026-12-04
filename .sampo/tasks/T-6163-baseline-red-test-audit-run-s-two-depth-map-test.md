---
id: T-6163
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:10:31Z
updated: 2026-11-23T04:31:39Z
asked: derived
builder_model: haiku
base: 24d07327254b74f8ad1e8fe5668b947ee09ec79a
base_tree: 352da69b647cd165e2de66cf4cac75813213c1b1
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T04:11:19Z
plan0_scope: []
builder_returned: 2026-11-23T04:13:36Z
pilot_for: 2026-11-23T04:13:36Z
pilot_done_for: 2026-11-23T04:13:36Z
pilot_done_tip: 3965dcc8f589b703447f1f0fd3917757f6b7ad69
pilot_outcome: exception
reviewed_tip: 3965dcc8f589b703447f1f0fd3917757f6b7ad69
ptier: trivial
ptier_why: tests only
accepted_tip: 3965dcc8f589b703447f1f0fd3917757f6b7ad69
accepted_at: 1795407240.1
lane_stop: merged 2026-11-23T04:23:08Z
verified: strong
---
# Baseline red: test_audit_run's two depth-map tests expect sonnet and get haiku since T-6101 (protected path all five lenses; review depth full)
## Raw request
> Baseline red: test_audit_run's two depth-map tests expect sonnet and get haiku since T-6101 (protected path all five lenses; review depth full)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_audit_run passes on the lane tip merged with trunk, its expectation following T-6101's brief (Haiku default, Sonnet only to escalate) or the depth map restored where that brief kept Sonnet, with the reason in the commit — verify with `python3 plugin/tests/run.py test_audit_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] run it on trunk, read T-6101's brief and auditrun's depth map, decide which side is right
2. [x] fix that side, one commit naming T-6101; run test_audit_run test_lanepilot -k depth plus test_left_out test_docs
## Resume here
## Docs impact
none: no docs name the depth map's model
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_audit_run` → ✗ exit 1 · Ran 80 tests in 19.4s (78 jobs, 16 at a time; slowest: Replay 3s, AuditRun.test_depth_map_an_explicit_lens_or_model_wins 2s, AuditRun.test_a_spilled_briefs_context_and_checklists_are_in_each_reviewers_prompt 1s; cpu 69.8 s; waited 8 s of 19 s wall for a slot (39%), 51 s summed over jobs) / FAILED (2 classes: test_audit_run.AuditRun.test_depth_map_a_protected_path_runs_all_five_on_sonnet, test_audit_run.AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses) [ran] [tree 38623f1b7119] [world c30dcdb9a4] (2026-11-23T04:11:44Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 80 tests in 16.2s (78 jobs, 16 at a time; slowest: Replay 3s, AuditRun.test_depth_map_a_protected_path_runs_all_five_on_haiku 1s, AuditRun.test_a_spilled_briefs_context_and_checklists_are_in_each_reviewers_prompt 1s; cpu 67.1 s; waited 7 s of 16 s wall for a slot (45%), 50 s summed over jobs) / OK [ran] [tree 2e316e3e9410] [world c30dcdb9a4] (2026-11-23T04:12:37Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k depth` → exit 0 · Ran 3 tests in 1.9s (3 jobs, 16 at a time; slowest: MediumLane 1s, LensDepth.test_review_depth_full_gives_all_five 1s, LensDepth.test_the_lenses_are_the_depth_maps_own 1s; cpu 2.5 s) / OK [ran] [tree 2e316e3e9410] [world c30dcdb9a4] (2026-11-23T04:12:40Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 86 tests in 17.0s (23 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 4s, DocsProof 3s, DocsImpactResolve 3s; cpu 29.2 s); 61 more green in the cache / OK [ran] [tree 2e316e3e9410] [world c30dcdb9a4] (2026-11-23T04:13:01Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.9 s) / OK [ran] [tree 2e316e3e9410] [world c30dcdb9a4] (2026-11-23T04:13:03Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k protected` → exit 0 · Ran 2 tests in 1.7s (2 jobs, 16 at a time; slowest: LensDepth.test_a_protected_path_runs_all_five_on_sonnet 1s, LensDepth.test_a_small_lane_with_no_protected_or_sensitive_path_runs_intent_and_adversary_on_haiku 1s; cpu 1.9 s) / OK [ran] [tree 2e316e3e9410] [world c30dcdb9a4] (2026-11-23T04:13:05Z)
- `python3 plugin/tests/run.py test_audit_run -k depth_map` → ✗ exit 1 · Ran 4 tests in 6.8s (4 jobs, 16 at a time; slowest: AuditRun.test_depth_map_a_protected_path_runs_all_five_on_sonnet 1s, AuditRun.test_depth_map_an_explicit_lens_or_model_wins 1s, AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses 1s; cpu 9.1 s) / FAILED (2 classes: test_audit_run.AuditRun.test_depth_map_a_protected_path_runs_all_five_on_sonnet, test_audit_run.AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 2e316e3e9410] [world c30dcdb9a4] (2026-11-23T04:13:26Z)
- `python3 plugin/tests/run.py test_audit_run -k depth_map` → exit 0 · Ran 4 tests in 2.6s (4 jobs, 16 at a time; slowest: AuditRun.test_depth_map_an_explicit_lens_or_model_wins 1s, AuditRun.test_depth_map_a_protected_path_runs_all_five_on_haiku 1s, AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses 1s; cpu 4.9 s) / OK [ran] [tree 2e316e3e9410] [world c30dcdb9a4] (2026-11-23T04:13:26Z)
- (audit intent) `test-only: both depth-map tests now expect haiku, matching T-6101's DEPTH_MODEL at every tier (lanes.py:3105)` → the code side is T-6101's intended default [tree 2e316e3e9410] (2026-11-23T04:13:57Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 80 tests in 29.0s (78 jobs, 16 at a time; slowest: Replay 3s, AuditRun.test_review_cost_plain_text_output_records_zero_tokens 2s, AmbiguousReply.test_a_repair_header_never_overrides_the_json_the_original_held 2s; cpu 72.7 s; waited 13 s of 29 s wall for a slot (46%), 131 s summed over jobs; left free slots to others: fair share 5 s of 29 s wall) / OK [ran] [tree 7c93bf8b21ae] [world c30dcdb9a4] (2026-11-23T04:23:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3965dcc8f)` → as recorded before the merge, after lane tip 3965dcc8f [tree 7c93bf8b21ae] (2026-11-23T04:23:56Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3965dcc8f)` → as recorded before the merge, after lane tip 3965dcc8f [tree 7c93bf8b21ae] (2026-11-23T04:23:56Z)
## Log
- 2026-11-23T04:10:31Z created
- 2026-11-23T04:10:37Z set priority=urgent
- 2026-11-23T04:11:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6163.builder.md
- 2026-11-23T04:11:19Z focused
- 2026-11-23T04:11:19Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T04:13:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:13:36Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:23:08Z merged worktree-agent-af9e4aa06e73272b2 in merge train
- 2026-11-23T04:23:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:24:02Z done
- 2026-11-23T04:24:02Z land: close commit pending
- 2026-11-23T04:31:37Z committed f36a08948 (1 file)
- 2026-11-23T04:31:38Z land: close committed
- 2026-11-23T04:31:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af9e4aa06e73272b2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- T-6044 [PERFORMANCE M, done, 2 steps] The lane pilot picks review lenses from lanes.DEPTH_LENSES by tier and touched paths… — lesson: A review cache is keyed on every in…
- T-5767 [PERFORMANCE L, planned, 4 steps] Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
- decision 2026-11-08: Adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions (21/35 pass at $0.060 per pass vs all-Sonnet 16/35 at $0.129, and 17/35 at $…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The depth-map tests in test_audit_run expect haiku at full depth and on a protected path, as T-6101 set (T-6163)
TITLE: Depth-map tests expect haiku, as T-6101 set it (T-6163)
LESSON: when a default moves, the tests that pinned the old value move with it in the same change; a stale expectation reads as a red baseline
NUMBERS: none: a test expectation with no timed run
DOCS: none: no docs name the depth map's model
LENSES: cost: none (test-only); error: none, the test fails closed on a model change; races: none; test: test_depth_map_review_depth_full_runs_the_five_lenses fails on trunk with the old expectation; input: none, no untrusted text read
## Measurements
none: a test expectation with no timed run
## Lessons
- when a default moves, the tests that pinned the old value move with it in the same change; a stale expectation reads as a red baseline
## Plan gaps
- failed first: step 1 run it on trunk, read T-6101's brief and auditrun's depth map, decide which side is right
## Files touched
- plugin/tests/test_audit_run.py
