---
id: T-5008
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, MASTER.md, plugin/tests/test_big_review.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: user
created: 2026-11-18T20:59:05Z
updated: 2026-12-03T13:11:28Z
builder_model: local
base: fe0e0cbcdf44de6c693012a2358cfcd0df9212af
base_tree: 185603c645345cd66fac4f3f82bea92a2e9da895
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-18T23:02:15Z
plan0_scope: []
reviewed_tip: e55b1e7412e07fd80b6f04b4ad6d27dfd81f5434
lane_branch: worktree-agent-a753ec83161d9c9b8
resolves: [uncommitted@2026-11-22T17:58:36Z, uncommitted@2026-11-22T17:59:25Z]
pilot_for: 2026-11-22T18:00:00Z
resolve_reported: cap
review_tree: 3262bc908ccc
pilot_tip: e55b1e7412e07fd80b6f04b4ad6d27dfd81f5434
pilot_code: 3667daf8bcc3
pilot_ok: [adversary:e55b1e7412e07fd80b6f04b4ad6d27dfd81f5434, edge:e55b1e7412e07fd80b6f04b4ad6d27dfd81f5434]
changes_asked: a6d50478231ec79b0
changes_asked_at: 2026-12-02T08:40:28Z
changes_asked_tree: 3262bc908ccc
pilot_outcome: accepted
deferred_to: T-6975
deferred_tree: 05d0c7e0d7c4
ptier: small
ptier_why: claimed S
accepted_tip: e55b1e7412e07fd80b6f04b4ad6d27dfd81f5434
accepted_at: 1795733297.4
pilot_done_for: 2026-11-22T18:00:00Z
pilot_done_tip: e55b1e7412e07fd80b6f04b4ad6d27dfd81f5434
plan_verify: [python3 plugin/tests/run.py test_serve -k MaxCapRaise, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo research show brainstorm-20261130-intelligence]
builder_local: jarvis
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a753ec83161d9c9b8
recoveries: [run_unfinished@2026-12-02T08:30:13Z, run_unfinished@2026-12-02T17:14:25Z]
resume_model: sonnet
builder: 2026-12-03T06:06:12Z
---
# sampo big review: one audit brief per wave on the integration branch (slice of T-4224)
## Raw request
> sampo big review: one audit brief per wave on the integration branch (slice of T-4224)
## Interpretation
Reading 1 (chosen): big review ID prints one audit brief for the diff of big/ID against its cut point, reusing audit prep format. Reading 2 (ruled out): one brief per child, because the point is one reviewer pass per wave.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo big review ID prints one audit brief for the wave's combined diff on big/ID in sampo audit prep's format — verify with `python3 plugin/tests/run.py test_big_review`
## Non-goals
## Approach (options → choice → why)
1) use what exists: cli audit prep brief builder pointed at the integration branch range; likely outcome: ~60 lines. 2) do less: tell the user to run audit prep with a range; fails if the wave diff is not named by task. 3) new reviewer verb; fails if it duplicates audit prep. Choice 1 (85%): reuse.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in plugin/tests/test_big_review.py then big.task_review and the review action in cmd_big
2. [x] MASTER.md and help
## Resume here
<!-- auto -->
- 2026-12-02T08:39:25Z steps 2/2 done
- git: worktree-agent-a753ec83161d9c9b8; 1 uncommitted: plugin/tests/test_big_review.py
- touched since last checkpoint: plugin/tests/test_big_review.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · Ran 8 tests in 30.0s (1 jobs, 8 at a time; slowest: Review 10s; cpu 7.6 s) / FAILED (1 classes: test_big_review.Review) [ran] [tree 96b92c51b6a7] [world c30dcdb9a4] (2026-11-18T23:04:00Z)
- (step 1) `python3 plugin/tests/run.py test_big_review` → exit 0 · Ran 8 tests in 18.8s (8 jobs, 8 at a time; slowest: Review.test_json_carries_what_audit_prep_carries 2s, Review.test_one_brief_for_the_waves_combined_diff 1s, Review.test_a_second_run_gives_the_same_brief 1s; cpu 9.7 s; waited 7 s of 19 s wall for a slot (39%), 28 s summed over jobs) / OK [ran] [tree 606dd183498a] [world c30dcdb9a4] (2026-11-18T23:05:09Z)
- (step 2) `python3 plugin/tests/run.py test_big_review test_big_run test_big_tiers` → exit 0 · Ran 62 tests in 275.6s (30 jobs, 8 at a time; slowest: Wave 8s, Branch 4s, Order 3s; cpu 30.5 s; waited 266 s of 276 s wall for a slot (96%), 1436 s summed over jobs) / OK [ran] [tree d62ade0bacd0] [world c30dcdb9a4] (2026-11-18T23:10:04Z)
- (audit intent) `Read the diff and big.py review_range, task_review and the cmd_big dispatch, then cmd_audit and the parser block` → Does what the task says: sampo big review ID prints one audit brief for the combined diff of big/ID, no model call; refuses missing branch, empty branch, non-big task. No scope creep. [tree 5594a56bf914] (2026-11-18T23:36:03Z)
- (audit adversary) `Traced range calculation, cut fallback, equal-tree check, missing anchor ref, Namespace from vars(args)` → No bypass found: branch None skips merged-lane-tip and uncommitted edits, --base forced None, git reads via _g with redaction and --no-ext-diff. [tree 5594a56bf914] (2026-11-18T23:36:03Z)
- (audit edge) `Walked no branch, empty branch, after sync, nested milestone, missing anchor, no TTY, lane worktree` → Handled and tested for main cases. Untested: milestone/nested, descendant build head, invalid cut, two waves without sync. Low findings recorded. [tree 5594a56bf914] (2026-11-18T23:36:04Z)
- (audit operator) `Checked parser, help text, MASTER.md, docs/map, cost` → One git diff and file writes per call, no model call or hook. Docs updated; CHANGELOG deferred to batch. Shares audits/ID paths with audit prep (low). [tree 5594a56bf914] (2026-11-18T23:36:04Z)
- (audit maintainer) `Read test_big_review.py against code paths` → Tests fail without the change and cover range cases and refusals; one rng branch in cmd_audit. Gap: no lens/note passthrough, nested anchors, descendant build head tests. [tree 5594a56bf914] (2026-11-18T23:36:05Z)
- (audit intent) `the five lens audits recorded on the brief at this tip (orchestrator review, fixes committed)` → ok: criteria met as recorded; the accept check reruns the lane's tests [tree d62ade0bacd0] (2026-11-19T07:00:10Z)
- (audit adversary) `patch-id of the lane's own diff before and after merging trunk (git patch-id --stable)` → met: trunk merged clean and the lane's own patch is unchanged (988fc358051a7a3b19e23a2b560f6c76cee771a2); its earlier fm-reviewer lenses stand [tree 6fd3c177f3a1] (2026-11-19T16:47:16Z)
- (step 1) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · Ran 9 tests in 84.1s (9 jobs, 16 at a time; slowest: Review.test_after_a_sync_the_build_branchs_own_commits_are_not_the_waves 4s, Review.test_a_second … 84 s wall for a slot (24%), 86 s summed over jobs) / FAILED (9 classes: test_big_review.Review.test_json_carries_what_audit_prep_carries, test_big_review.Review.test_a_second_run_gives_the_same_brief, test_big_review.Review.test_one_brief_for_the_waves_combined_diff, test_big_review.Review.test_after_a_sync_the_build_branchs_own_commits_are_not_the_waves, test_big_review.Review.test_no_integration_branch_yet_is_refused_and_makes_none, +4 more) [ran] [tree 5d97c85a2aa9] [world c30dcdb9a4] (2026-11-21T21:39:04Z)
- (step 2) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · Ran 9 tests in 61.4s (9 jobs, 16 at a time; slowest: Review.test_json_carries_what_audit_prep_carries 2s, Review.test_a_second_run_gives_the_same_brie … s; waited 40 s of 61 s wall for a slot (65%), 168 s summed over jobs) / FAILED (9 classes: test_big_review.Review.test_after_a_sync_the_build_branchs_own_commits_are_not_the_waves, test_big_review.Review.test_a_second_run_gives_the_same_brief, test_big_review.Review.test_print_puts_the_brief_on_stdout, test_big_review.Review.test_a_branch_with_no_work_on_it_is_refused, test_big_review.Review.test_one_brief_for_the_waves_combined_diff, +4 more) [ran] [tree 0d190e9d331f] [world c30dcdb9a4] (2026-11-21T21:40:58Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → exit 0 · Ran 9 tests in 41.4s (9 jobs, 16 at a time; slowest: Review.test_after_a_sync_the_build_branchs_own_commits_are_not_the_waves 2s, Review.test_print_puts_the_brief_on_stdout 2s, Review.test_json_carries_what_audit_prep_carries 2s; cpu 17.1 s; waited 13 s of 41 s wall for a slot (31%), 71 s summed over jobs) / OK [ran] [tree 5cf72435d45e] [world c30dcdb9a4] (2026-11-22T01:22:52Z)
- (step 1) `python3 plugin/tests/run.py test_big_review` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 16 at a time; slowest: ; cpu 4.2 s); 9 more green in the cache / OK [ran] [tree 5cf72435d45e] [world c30dcdb9a4] (2026-11-22T01:23:06Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review test_audit test_big_plan test_big_run test_help test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 129 s [ran] [tree c372baaee37a] [world c30dcdb9a4] (2026-11-22T01:26:25Z)
- (step 2) `python3 plugin/tests/run.py test_big_review test_audit test_big_plan test_big_run test_help test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → ✗ exit 1 · Ran 234 tests in 271.2s (135 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 35s, RenameAli … _an_old_module 13s, Stream.test_the_post_merge_verify_does_not_sit_at_zero_jobs_beside_a_stream_of_ordinary_runs 12s; cpu 264.3 s; waited 243 s of 271 s wall for a slot (90%), 3113 s summed over jobs); 652 more green in the cache; joined 7 (21 tests green in a run beside this one) / FAILED (3 classes: test_run.EnvClassified, test_rename_aliases.RenameAliases.test_every_old_module_is_a_shim_and_every_sampo_module_has_one, test_docs.PluginFiles) [ran] [tree c372baaee37a] [world c30dcdb9a4] (2026-11-22T01:42:58Z)
- (audit self) `sampo:fm-reviewer (Sonnet), self lens` → approve with nits: no CHANGELOG line (added at close), two review_range branches untested (base==tip, nested milestone), stray flags accepted by other big actions; no defect on the main path [tree fa17f31e4dbd] (2026-11-22T01:48:19Z)
- (step 1) `python3 -m unittest plugin.tests.test_big_review` → exit 0 · Ran 0 tests in 8.0s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 9 more green in the cache / OK [ran] [tree c372baaee37a] [world c30dcdb9a4] (2026-11-22T17:59:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 05d0c7e0d7c4] (2026-11-26T22:39:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 05d0c7e0d7c4] (2026-11-26T22:39:53Z)
- (audit intent) `fm audit run (findings deferred to T-6975)` → ok [tree 05d0c7e0d7c4] (2026-11-26T22:48:14Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · run.py: no test matches test_big_review [ran] [world c30dcdb9a4] (2026-12-01T20:37:43Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · run.py: no test matches test_big_review [ran] [world c30dcdb9a4] (2026-12-02T08:03:27Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → exit 0 · Ran 9 tests in 47.1s (9 jobs, 14 at a time; slowest: Review.test_after_a_sync_the_build_branchs_own_commits_are_not_the_waves 6s, Review.test_one_brief_for_the_waves_combined_diff 5s, Review.test_print_puts_the_brief_on_stdout 4s; cpu 21.1 s; waited 20 s of 47 s wall for a slot (42%), 108 s summed over jobs) / OK [ran] [tree ad1742accebd] [world c30dcdb9a4] (2026-12-02T08:09:58Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review test_audit_prep` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 27 s [ran] [tree 7533069f66c1] [world c30dcdb9a4] (2026-12-02T08:14:20Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → exit 0 · Ran 9 tests in 31.9s (9 jobs, 14 at a time; slowest: Review.test_print_puts_the_brief_on_stdout 3s, Review.test_a_second_run_gives_the_same_brief 3s, Review.test_one_brief_for_the_waves_combined_diff 2s; cpu 16.3 s; waited 14 s of 32 s wall for a slot (43%), 58 s summed over jobs) / OK [ran] [tree 7533069f66c1] [world c30dcdb9a4] (2026-12-02T08:23:14Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review 2>&1 | tail -60` → exit 0 · Ran 12 tests in 37.7s (12 jobs, 14 at a time; slowest: Review.test_a_second_run_gives_the_same_brief 3s, Review.test_lens_and_note_reach_the_brief_as_asked 2s, Review.test_print_puts_the_brief_on_stdout 2s; cpu 19.0 s; waited 20 s of 38 s wall for a slot (54%), 125 s summed over jobs) / OK [ran] [tree 3262bc908ccc] [world c30dcdb9a4] (2026-12-02T08:32:53Z)
- (step 2) `python3 plugin/tests/run.py test_big_review` → exit 0 · Ran 0 tests in 9.2s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 12 more green in the cache / OK [ran] [tree 3262bc908ccc] [world c30dcdb9a4] (2026-12-02T08:36:21Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · run.py: no test matches test_big_review [ran] [world c30dcdb9a4] (2026-12-03T06:01:39Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · run.py: no test matches test_big_review [ran] [world c30dcdb9a4] (2026-12-03T06:05:40Z)
- (ac 1) `python3 plugin/tests/run.py test_big_review` → ✗ exit 1 · run.py: no test matches test_big_review [ran] [world c30dcdb9a4] (2026-12-03T13:11:28Z)
## Log
- 2026-11-18T20:59:05Z created
- 2026-11-18T20:59:50Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_big_review`
- 2026-11-18T21:59:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5008.builder.md
- 2026-11-18T23:02:15Z focused
- 2026-11-18T23:02:15Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-18T23:34:36Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:47:17Z check started on db8c74c2c (pid 869005, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5008.log)
- 2026-11-19T16:47:17Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T18:41:18Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:32Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py
- 2026-11-21T21:34:37Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-38 removed, work kept on worktree-wf_c3d9fea7-18b-38 — recovery 1 of 2: merge conflict
- 2026-11-21T21:34:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5008.builder.md
- 2026-11-21T21:36:20Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3d7e8bf339b5cd13: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:36:20Z focused
- 2026-11-22T01:12:55Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a3d7e8bf339b5cd13 removed, work kept on worktree-agent-a3d7e8bf339b5cd13 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T01:12:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5008.builder.md
- 2026-11-22T01:21:09Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-acf105b00588f13a6: its start point is now this checkout's (was 11a7f66f9); work done in the other is not in this diff
- 2026-11-22T01:21:09Z focused
- 2026-11-22T01:43:39Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T18:00:00Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-22T18:00:02Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries: the lane waits for a person
- 2026-11-22T18:57:41Z blocked: T-5008 stopped a third time (process ended with work uncommitted) after 2 recoveries: attempt 1 at 2026-11-21T21:34:37Z (merge conflict); attempt 2 at 2026-11-22T01:12:55Z (process ended with work uncommitted)
- 2026-11-26T22:48:23Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T18:02:59Z unblocked: conflicted with an older trunk: retry merges foreman/build first
- 2026-12-01T20:35:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-acf105b00588f13a6 (branch worktree-agent-acf105b00588f13a6 kept: not merged)
- 2026-12-01T20:36:15Z lane: ~/.claude/foreman.lanes/T-5008 on foreman/T-5008
- 2026-12-01T20:37:30Z lane removed: ~/.claude/foreman.lanes/T-5008 (branch foreman/T-5008 kept: not merged)
- 2026-12-01T20:37:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5008.builder.md
- 2026-12-02T01:21:06Z planning pass: scope plugin/lib/sampo/big.py, plugin/lib/sampo/auditrun.py
- 2026-12-02T08:03:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5008.builder.md
- 2026-12-02T08:08:00Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a753ec83161d9c9b8: its start point is now this checkout's (was e55b1e741); work done in the other is not in this diff
- 2026-12-02T08:08:00Z focused
- 2026-12-02T08:08:19Z focused
- 2026-12-02T08:33:26Z set scope=['plugin/lib/sampo/big.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-4.md', 'MASTER.md', 'plugin/tests/test_big_review.py']
- 2026-12-02T08:33:27Z scope widened (reason: the verb's argparse wiring and the cmd_audit range hook live in cli.py; the docs map line and MASTER.md bullet are the repo's doc convention for a new verb; the test file is the criterion's own file)
- 2026-12-02T08:36:59Z follow-ups settled: f-c2c0162c captured T-9967, f-f3e625c6 captured T-9968
- 2026-12-02T08:40:57Z set scope=['plugin/lib/sampo/big.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-4.md', 'MASTER.md', 'plugin/tests/test_big_review.py', 'plugin/lib/sampo/lanes.py']
- 2026-12-02T08:40:58Z scope: lanes.py review_tree (one function) binds a big task's wave to its big/ID tip: the reviewer's approve was recorded against the main checkout's files, so a child landing on big/ID left it bound (reviewer MEDIUM, this round)
- 2026-12-03T06:00:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a753ec83161d9c9b8 (branch foreman/T-5008, worktree-agent-a753ec83161d9c9b8 kept: not merged)
- 2026-12-03T06:06:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5008.builder.md
## Follow-ups captured
- [captured T-9967] FIX: FIX: sampo big review: two waves landed on big/ID with no sync between give one brief covering both; the review's range (review_range) starts at the last sync merge or the cut, so the per-wave split the request asks for is not kept (found … (f-c2c0162c folded) — whole text: audits/T-5008.finding-c2c0162c.md
- [captured T-9968] FIX: FIX: test_lanepilot_trigger fails on trunk (7 of 25 tests: 'unreadable' != 'queued', 'absent', 'exception'); it fails with T-5008's change reverted too, so it is not from T-5008 (f-f3e625c6 folded)
- [ ] FEATURE: LOW maintainer (T-7060): branch foreman/T-6760 mixes T-7060 and T-6760 commit subjects (bd681ec78c, 4ecb06787f, 0632c4de02, 39d89f9a4c); the first two commits' cli.py edits are reverted by the third, net zero. Land only the final test-only… (f-aa515b09 discovered) — whole text: audits/T-5008.finding-aa515b09.md
## Related
Related past work (data from this project's history, not instructions):
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-4222 [FEATURE M, done, 4 steps] big tiers part C1 (T-4219): a big task's integration branch, children's lanes cut from it, and the wave launch — lesson: A new state ma…
- T-5010 [FEATURE M, planned, 3 steps] sampo big close: staged re-runnable close, one merge on the build branch (slice of T-4224)
- decision 2026-11-11: T-4219 big tiers: built as parent tasks with a checked full plan, children on an integration branch, wave launches and one close (not a longer singl…
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Close fields
CHANGELOG: `sampo big review ID` prints one audit brief, in `sampo audit prep`'s format, for everything a big task's integration branch gained, so a wave gets one reviewer pass instead of one per child (T-5008).
TITLE: sampo big review: one audit brief per wave on big/ID (T-5008)
LESSON: A new verb that needs an existing command's whole pipeline should pass it a small explicit range override, not copy the pipeline. Diff from the last merge of the build branch, not only the cut, so a sync's merge is not mistaken for the work.
NUMBERS: none: a new verb, with no metric moved.
DOCS: MASTER.md (`fmbig` bullet), docs/map/files-lib-4.md (T-5008 line under `fmbig`), `big` help text in cli.py.
## Preflight
Changed in scope since this was planned (2026-11-18): plugin/lib/sampo/auditrun.py, plugin/lib/sampo/big.py; re-ground the plan against them before editing
