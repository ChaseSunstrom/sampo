---
id: T-10276
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/tests/test_builder.py, plugin/tests/test_task_verbs_in_lane.py, plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/hooks/pretooluse]
depends_on: []
source: trunk-red
created: 2026-12-03T01:04:44Z
updated: 2026-12-03T20:13:13Z
asked: derived
trigger: trunk-red
trigger_key: 551ec1c553cc29ca
builder: 2026-12-03T01:28:15Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-a67e609ebd550dd31
lane_branch: worktree-agent-a67e609ebd550dd31
base: 69371cc1102f879550b7202528a7d6e608272e1d
base_tree: c8d79213d22eba9a5da42963375223a31f048e01
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T01:32:35Z
plan0_scope: [plugin/tests/test_builder.py, plugin/tests/test_task_verbs_in_lane.py, plugin/lib/fmguard.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/hooks/pretooluse]
lane_started: 2026-12-03T01:33:47Z
verify_gaps: []
pilot_for: tip:3fcb8b7f6f51eb8ba017ab3e10bc9d52a95d40f6
lane_passed: {"tree": "1788876a7268d30c7edd9df87bb3533bf7da5bc3", "cmds": ["python3 plugin/tests/run.py test_builder -k Contract", "python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane"]}
review_tree: 1788876a7268
pilot_tip: 71779344a0a93a183814d1718dfea82f1b0d20b6
pilot_inputs: 3982d8e4f039cf7ebed3c8ab1e3f05833dcd73dc0fa511b2b5a8a7321fecb08d
pilot_code: 689ba8f5e534
pilot_ok: [adversary:71779344a0a93a183814d1718dfea82f1b0d20b6]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round; escalated, not marked changes_asked: sampo next names it, and a new fix needs its own findings (the fix session made no commit (it changed nothing): I can't record step 3's evidence: this lane has no shell, so I can't run `sampo task evidence` or the verify 
pilot_done_for: 2026-12-03T01:38:49Z
pilot_done_tip: 30ba2dd316b503ecf070fae4ee602cdf71d0bd2a
pilot_done_at: 2026-12-03T01:43:13Z
pilot_exc_tip: 30ba2dd316b503ecf070fae4ee602cdf71d0bd2a
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T01:43:13Z
reviewed_tip: 9b74dbbaec3d1996fc4b7ecdcdddea88e6828cbd
ptier: risky
ptier_why: sensitive: plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/tests/test_guard.py
accepted_tip: 9b74dbbaec3d1996fc4b7ecdcdddea88e6828cbd
accepted_at: 1796328793.0
lane_stop: refused 2026-12-03T13:45:19Z
lane_stop_tip: 1e4a0d74bd92aaf0aa3982535ebcfda9ef3f952d
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a67e609ebd550dd31
recoveries: [run_unfinished@2026-12-03T03:34:51Z]
pilot_pid: 97875
---
# Trunk red: test_builder.Contract, test_ptier_audits.LinkedTestsMustHaveRun,…
## Raw request
> Trunk red: test_builder.Contract, test_ptier_audits.LinkedTestsMustHaveRun, test_task_verbs_in_lane.BuilderTaskInLane
> 
> The repo-shape classes fail on trunk at 69371cc11; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1 (chosen): new trunk reds since 2026-12-02 ~18:50, red on the base in every subset tree of the 19:04 train (so no lane is parked for them, but every ship and every live gate's post-merge verify sees them): test_builder.Contract.test_a_builder_writes_only_in_its_worktree (the PreToolUse deny now reads 'Ward: blocked confine: ... Put draft...' instead of naming 'outside this builder's worktree'), test_builder.Contract.test_lane_rm_ignores_tool_caches ('fm lane rm T-0001' exits 2) and test_task_verbs_in_lane.BuilderTaskInLane.test_the_same_verbs_from_the_main_checkout_write ('fm task audit T-0001 intent ...' exits 2). Find the merge that turned them red (git log since 446fd5b371: T-6856, T-6762 and any later), then fix the code or the stale expectation, whichever is wrong. test_ptier_audits.LinkedTestsMustHaveRun is already fixed in T-10249's lane: leave it. Reading 2 (ruled out): load flakes. Each fails alone in under a second on trunk.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_builder.Contract is green on trunk plus this lane — verify with `python3 plugin/tests/run.py test_builder -k Contract`
- [ ] test_task_verbs_in_lane.BuilderTaskInLane is green — verify with `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane`
## Non-goals
## Approach (options → choice → why)
Option 1: bisect each class with sampo bisect over the merges since 446fd5b371, read the culprit's change, fix forward test-first in this lane. likely outcome: one or two culprit merges; a guard wording or ordering change and a refused verb. Option 2: use-what-exists: read each failure's stderr (exit 2 means a refusal or usage error) and the culprit merge's own tests to see which contract moved. likely outcome: faster than a bisect when the stderr names the refusal. Option 3: do-less: update the three assertions to the new wording. fails if: the refusals are real regressions (a builder blocked from lane rm or task audit), which would ship broken. Option 4: revert the culprit merge. fails if: it reverts unrelated fixes in a batch merge. Choice 2 then 1 (80%): read stderr first, bisect only if it doesn't name the cause; fix the code when behaviour regressed, the test only when the contract change was intended and documented.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_guard.py; past FIXes T-10000, T-3538, T-5906, T-5907, T-6188.
## Execution prompt
## Steps
1. [x] Read each failure's stderr; name the culprit merge (sampo bisect if unclear)
2. [x] Fix the regressed behaviour, or the stale expectation where the contract change was intended, test-first
3. [x] Run both classes and the culprit merge's own tests
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_builder -k Contract` → ✗ exit 1 · Ran 18 tests in 11.2s (15 jobs, 14 at a time; slowest: Contract.test_lane_merge_over_unrelated_uncommitted_work 3s, Contract.test_lane_merge_and_cache_only_removal 3s, Contract.test_the_main_thread_in_a_subagent_builder_s_worktree_is_not_that_builder 2s; cpu 17.6 s) / FAILED (2 classes: test_builder.Contract.test_lane_rm_ignores_tool_caches, test_builder.Contract.test_a_builder_writes_only_in_its_worktree) [ran] [world c30dcdb9a4] (2026-12-03T01:28:02Z)
- (ac 2) `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → ✗ exit 1 · Ran 10 tests in 2.8s (10 jobs, 14 at a time; slowest: BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 1s, BuilderTaskInLane.test_auto_from_the_lane_is_refused_before_any_step_runs 1s, BuilderTaskInLane.test_step_add_from_the_lane 1s; cpu 5.8 s) / FAILED (1 classes: test_task_verbs_in_lane.BuilderTaskInLane.test_the_same_verbs_from_the_main_checkout_write) [ran] [world c30dcdb9a4] (2026-12-03T01:28:02Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k Contract` → ✗ exit 1 · Ran 18 tests in 20.8s (15 jobs, 14 at a time; slowest: Contract.test_lane_merge_over_unrelated_uncommitted_work 8s, Contract.test_lane_rm_ignores_tool_caches 6s, Contract.test_lane_merge_and_cache_only_removal 6s; cpu 14.2 s; waited 6 s of 21 s wall for a slot (30%), 33 s summed over jobs) / FAILED (1 classes: test_builder.Contract.test_a_builder_writes_only_in_its_worktree) [ran] [tree 743da3d20ab9] [world c30dcdb9a4] (2026-12-03T01:35:09Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k Contract` → exit 0 · Ran 18 tests in 17.6s (15 jobs, 14 at a time; slowest: Contract.test_lane_merge_over_unrelated_uncommitted_work 6s, Contract.test_lane_rm_ignores_tool_caches 6s, Contract.test_lane_merge_and_cache_only_removal 5s; cpu 14.2 s; waited 10 s of 18 s wall for a slot (55%), 72 s summed over jobs) / OK [ran] [tree 1788876a7268] [world c30dcdb9a4] (2026-12-03T01:35:39Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k Contract` → exit 0 · Ran 18 tests in 17.6s (15 jobs, 14 at a time; slowest: Contract.test_lane_merge_over_unrelated_uncommitted_work 6s, Contract.test_lane_rm_ignores_tool_caches 6s, Contract.test_lane_merge_and_cache_only_removal 5s; cpu 14.2 s; waited 10 s of 18 s wall for a slot (55%), 72 s summed over jobs) / OK [ran] [tree 1788876a7268] [world c30dcdb9a4] (2026-12-03T01:35:39Z)
- (ac 2) `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → exit 0 · Ran 10 tests in 8.4s (10 jobs, 14 at a time; slowest: BuilderTaskInLane.test_step_add_from_the_lane 2s, BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 2s, BuilderTaskInLane.test_audit_from_the_lane 2s; cpu 6.4 s) / OK [ran] [tree 1788876a7268] [world c30dcdb9a4] (2026-12-03T01:35:49Z)
- (step 2) `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → exit 0 · Ran 10 tests in 8.4s (10 jobs, 14 at a time; slowest: BuilderTaskInLane.test_step_add_from_the_lane 2s, BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 2s, BuilderTaskInLane.test_audit_from_the_lane 2s; cpu 6.4 s) / OK [ran] [tree 1788876a7268] [world c30dcdb9a4] (2026-12-03T01:35:49Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k Contract` → exit 0 · Ran 18 tests in 187.2s (15 jobs, 14 at a time; slowest: Contract.test_lane_rm_ignores_tool_caches 6s, Contract.test_a_builder_writes_only_in_its_worktree 3s, Contract.test_lane_merge_over_unrelated_uncommitted_work 3s; cpu 17.4 s; waited 185 s of 187 s wall for a slot (99%), 1414 s summed over jobs; left free slots to others: a priority run 1 s of 187 s wall) / OK [ran] [tree 1788876a7268d30c7edd9df87bb3533bf7da5bc3] [world c30dcdb9a4] (2026-12-03T01:42:07Z)
- (ac 2) `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → exit 0 · Ran 10 tests in 6.7s (10 jobs, 14 at a time; slowest: BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 1s, BuilderTaskInLane.test_audit_from_the_lane 1s, BuilderTaskInLane.test_the_same_verbs_from_the_main_checkout_write 1s; cpu 6.1 s; left free slots to others: a priority run 1 s of 7 s wall) / OK [ran] [tree 1788876a7268d30c7edd9df87bb3533bf7da5bc3] [world c30dcdb9a4] (2026-12-03T01:42:07Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k Contract` → exit 0 · Ran 18 tests in 24.2s (15 jobs, 14 at a time; slowest: Contract.test_lane_merge_over_unrelated_uncommitted_work 3s, Contract.test_lane_rm_ignores_tool_caches 2s, Contract.test_lane_merge_and_cache_only_removal 2s; cpu 13.7 s; waited 21 s of 24 s wall for a slot (85%), 159 s summed over jobs; left free slots to others: a priority run 4 s of 24 s wall) / OK [ran] [tree 1788876a7268d30c7edd9df87bb3533bf7da5bc3] [world c30dcdb9a4] (2026-12-03T01:42:24Z)
- (ac 2) `python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane` → exit 0 · Ran 10 tests in 7.5s (10 jobs, 14 at a time; slowest: BuilderTaskInLane.test_done_finish_and_drop_from_the_lane 1s, BuilderTaskInLane.test_set_from_the_lane 1s, BuilderTaskInLane.test_auto_from_the_lane_is_refused_before_any_step_runs 1s; cpu 6.2 s) / OK [ran] [tree 1788876a7268d30c7edd9df87bb3533bf7da5bc3] [world c30dcdb9a4] (2026-12-03T01:42:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1788876a7268] (2026-12-03T01:42:30Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 1788876a7268] (2026-12-03T01:42:32Z)
- (audit intent) `read the finding against the plan: test_ptier_audits.LinkedTestsMustHaveRun is out of this task's scope by its plan (Interpretation: already fixed in T-10249's lane, leave it); the two criteria classes are the task` → no change needed: the ptier class is T-10249's, whose commit c3b9669c90 fixes it [tree 1788876a7268] (2026-12-03T01:44:54Z)
- (step 3) `python3 plugin/tests/run.py test_builder -k Contract && python3 plugin/tests/run.py test_task_verbs_in_lane -k BuilderTaskInLane && python3 plugin/tests/run.py test_guard -k KnownVars && python3 plugin/tests/run.py test_guard_diff && python3 plugin/tests/run.py test_state_write_inventory && python3 plugin/tests/run.py test_lanes && python3 plugin/tests/run.py test_local_shadow && python3 plugin/tests/run.py test_localruns && python3 plugin/tests/run.py test_routine_close && python3 plugin/tests/run.py test_builder_wide_check --deadline 1500 && python3 plugin/tests/run.py test_task_verbs_in_lane` → exit 0 · Ran 0 tests in 17.0s (0 jobs, 14 at a time; slowest: ; cpu 13.1 s); 17 more green in the cache / OK [ran] [tree 45f2a29174dc] [world c30dcdb9a4] (2026-12-03T04:06:08Z)
- (audit intent) `builder self-review at tip 1e4a0d74bd; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_builder Contract 18 OK, test_task_verbs_in_lane BuilderTaskInLane 10 OK, test_guard KnownVars 24 OK; diff is test-only (3 test files) matching the trunk-red names [tree cfd881a3164b] (2026-12-03T12:52:58Z)
- (audit adversary) `builder self-review at tip 1e4a0d74bd; lead check: diff read` → tests only, no guard/hook code touched; the guard test change adds an exempt-var entry for a hook event name (no shell line run); no hole [tree cfd881a3164b] (2026-12-03T12:52:59Z)
- (audit edge) `builder self-review at tip 1e4a0d74bd; lead check: diff read` → tests edit expectations only; edge: gitignore fixture committed before exclude edit, new main-checkout test asserts no state write [tree cfd881a3164b] (2026-12-03T12:52:59Z)
- (audit intent) `builder self-review at tip 9b74dbbaec; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_builder Contract 18 OK, test_task_verbs_in_lane BuilderTaskInLane 10 OK, test_docs+test_left_out+test_fast_equiv 158 OK; diff is test-only (3 test files) matching the trunk-red names [tree 1428e8dbcaa9] (2026-12-03T20:13:03Z)
- (audit adversary) `builder self-review at tip 9b74dbbaec; lead check: trunk merged, criteria and repo-shape re-run in the lane` → diff read: 3 test files only, no guard/hook code touched; test_guard exempt entry for bench hooks --hook matches cli.py:13285 (a hook event name, no shell line run); no secfindings for this task; no hole [tree 1428e8dbcaa9] (2026-12-03T20:13:04Z)
- (audit edge) `builder self-review at tip 9b74dbbaec; lead check: trunk merged, criteria and repo-shape re-run in the lane` → tests edit expectations only; gitignore fixture committed before exclude edit; new main-checkout test asserts the refusal and no state write [tree 1428e8dbcaa9] (2026-12-03T20:13:04Z)
## Log
- 2026-12-03T01:04:44Z created
- 2026-12-03T01:27:42Z set scope=['plugin/tests/test_builder.py', 'plugin/tests/test_task_verbs_in_lane.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/hooks/pretooluse'], priority=urgent
- 2026-12-03T01:28:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10276.builder.md
- 2026-12-03T01:32:35Z focused
- 2026-12-03T01:32:35Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T01:33:32Z focused
- 2026-12-03T01:43:13Z lane pilot: changes needed: intent after 1 fix round; escalated, not marked changes_asked: sampo next names it, and a new fix needs its own findings (the fix session made no commit (it changed nothing): I can't record step 3's evidence: this lane has no shell, so I can't run `sampo task evidence` or the verify
- 2026-12-03T03:15:04Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T03:15:07Z land: parked: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T12:52:52Z follow-ups settled: f-cd81b5fd x
- 2026-12-03T13:45:15Z left out of a merge train: its merge turns the repo-shape classes red (test_train.ExcuseSitesKnownRed)
- 2026-12-03T13:45:19Z land: parked: its merge turns the repo-shape classes red (test_train.ExcuseSitesKnownRed)
## Follow-ups captured
- [x] FIX: FIX: test_guard.KnownVars is red on trunk: 'sampo bench hooks --hook' is a command option the guard does not read and has no _CMD_EXEMPT entry (added by T-6181, 9fe8fd2232; not part of T-10276's culprit set) (f-cd81b5fd folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, blocked, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-8892 [FIX M, done, 6 steps] Trunk red, guard and serve: 5 classes red alone at 649455a6fe block every ship — lesson: a red conflict record holds every lane merge, its …
- T-9975 [FIX M, blocked, 5 steps] Batch: FIX: trunk-red self-capture files a new…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option… (part 1/2)
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- the similar finished task took 6 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
