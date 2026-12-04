---
id: T-5681
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-11-22T22:30:25Z
rival_at: 2026-11-22T06:19:29Z
rival_split: true
builder_model: haiku
base: 4c034332ed1169231e239d559d24506df60b69e1
base_tree: 773485d595b836404b5a35a86099f56a40383010
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:26:54Z
plan0_scope: []
review_tree: f2fedaf5f79e
builder_returned: 2026-11-22T07:06:44Z
reviewed_tip: 0405c2b950fb9f264f6f9f856d6a18016001bf31
accepted_at: 1795331222.7
lane_stop: merged 2026-11-22T07:30:10Z
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-fixer.md, plugin/agents/fm-resolver.md, plugin/skills/intake/references/delegate.md
verified: strong
unproven: [docs, perf-typed]
---
# Lean fixer and resolver agent types (sampo:fm-fixer, sampo:fm-resolver) replace the…
## Raw request
> PERFORMANCE: Lean fixer and resolver agent types (sampo:fm-fixer, sampo:fm-resolver) replace the general-purpose launches for conflict resolution and quick fixes: 75 general-purpose agents a day each carry 56k chars of skill listing and tool text per turn that the fm-* types skip (~8 Mtok a day)
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1 (chosen): two new agent files, plugin/agents/fm-fixer.md and plugin/agents/fm-resolver.md (called as sampo:fm-fixer, sampo:fm-resolver), modelled on fm-builder.md (frontmatter fm-builder.md:1-9: tools, model, effort, autoCompactWindow, omitClaudeMd) but each under ~2.5 KB (fm-builder.md is 10.7 KB): a fixer applies a reviewer's findings in the lane the prompt names (the 21 'Fix T-N (review findings)' and 10 'fix:T-N' launches), a resolver resolves merge conflicts in the worktree the prompt names (the 25 'resolve:T-N' launches). Both: tools Read, Grep, Glob, Edit, Write, Bash; omitClaudeMd true (that is what drops the 56k chars of skill and tool listing the mined general-purpose agents carry); maxTurns (fixer 40, resolver 30); effort medium; model haiku for the resolver (the lead passes sonnet on the Agent call when the diff is big), sonnet for the fixer. Each ends with a 'Noticed:' line (test_docs.py Noticed class requires it of every agent file), commits on its branch, never pushes, merges or closes tasks. Wiring so they are allowed and routed: the editing-agent allowlists (doctor.py:31 EDITING_AGENTS and the copy at test_docs.py:23), the delegate.md routing table (plugin/skills/intake/references/delegate.md:7-14), and the agent-name test lists (test_lanes.py:1738 omitClaudeMd, test_lane_land.py:96 non-building stops).
Reading 2 (ruled out): a 'sampo lane brief --fix ID' launch line that inlines review findings and names the new types (automation-builders.md proposal 2's second half, which also cuts 89 SendMessage relays). Ruled out: a larger lane-brief change in lanes.py (AGENT_HEAD :1086, brief :3147); separate capture.
Reading 3 (ruled out): rename the fm-* types to drop the prefix (the user's 2026-11-21 question in T-5497's context). Ruled out: a rename touches every ns_names("fm-builder") caller (hooks.py:3903, :7400, :7417) and the guard tables.
## Assumptions (confidence)
## Acceptance criteria
- [x] fm-fixer.md and fm-resolver.md exist with tools incl. Edit, omitClaudeMd true, a maxTurns, a Noticed: line, each under 3000 bytes; delegate.md routes fixes and merge conflicts to them — verify with `python3 plugin/tests/run.py test_roles`
- [x] doctor's frontmatter check, the Noticed test and the agent-name tests accept the new types — verify with `python3 plugin/tests/run.py test_docs test_lanes test_lane_land`
## Non-goals
OVERLAP with T-5680 and T-5497: they refuse or warn on Agent/Workflow launches with no type and name a fit; this task only creates the types they would name (fixer and resolver) and the routing doc. Whichever builds second reads the other's type table (budget.py, T-5680) and adds these two names. Not here: sampo lane brief --fix, the hooks that key on fm-builder (the wide-check deny at hooks.py:3903, the trailing-lines recorder at hooks.py:7459: a fixer's report is not recorded as a builder's), renaming types, any new lib module.
## Approach (options → choice → why)
Options:
A. Two new files in plugin/agents/ (each: frontmatter as fm-builder.md:1-9 plus maxTurns, a contract of about 15 lines, the Noticed: line), the two allowlist entries (doctor.py:31, test_docs.py:23), two delegate.md rows (delegate.md:7-14), and a new test class in plugin/tests/test_roles.py (style of its Reproducer class, lines 15-25) pinning: name, tools, omitClaudeMd true, maxTurns, body under 3000 bytes, the Noticed line, and the delegate.md names. Fails if: a hook or test enumerates agent files and expects a fixed set (test_lanes.py:1738, test_lane_land.py:96, doctor.py:1523 LANE_CLASSES), so run those.
B. One combined fm-fixer that also resolves conflicts. Fails if: the resolver wants Haiku and a different contract (no review findings, conflict markers), and the lead names the type to pick the model; one type blurs both.
C. use what exists: reuse fm-builder for fixes (it takes a brief). Fails if: a builder's 10.7 KB contract and lane-start dance are the cost the mined fix agents avoid, and it refuses work outside a briefed task.
D. do less: only the delegate.md rows saying 'general-purpose with model haiku'. Fails if: general-purpose still carries the 56k chars per turn (~8 Mtok a day), which is the saving.
Choice A (85%): the only option that removes the per-turn listing, with the smallest wiring. Tests: plugin/tests/test_roles.py, test_docs.py, test_lanes.py, test_lane_land.py green; sampo doctor's frontmatter check passes (doctor.py:470-487).
## Risks and rollback
Risk: doctor flags the new editing agents as 'not read-only' until EDITING_AGENTS has them: step 2 adds both and the test runs the check. Risk: an agent type is cached per session by Claude Code: the new names exist after a restart, not in the session that built them (say so in the task Log). Rollback: delete the two files and the allowlist and doc lines.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/lib/sampo/lanes.py, plugin/native/DECISIONS.json, plugin/tests/test_native_decisions.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] TEST first: a Lean class in plugin/tests/test_roles.py asserting the two files' frontmatter, size, Noticed line and the delegate.md rows (fails until the files exist).
2. [x] write plugin/agents/fm-fixer.md and fm-resolver.md (copy the frontmatter of fm-builder.md:1-9, cut the contract to: work only in the worktree the prompt names; read the findings or conflict list in the prompt; edit; run only the named tests unpiped; commit on its branch; never push, merge, close tasks or run the wide gate; end with Noticed:).
3. [x] wire: EDITING_AGENTS entries in doctor.py:31 and test_docs.py:23; two delegate.md rows (plugin/skills/intake/references/delegate.md:7-14); add both names to test_lanes.py:1738 and test_lane_land.py:96 lists; one line in docs/map/files-1.md:54.
4. [x] route the lead: plugin/rules/sampo.md:44 gains one short clause (fixes of review findings to sampo:fm-fixer, merge conflicts to sampo:fm-resolver) only if sampo doctor's always-on rules size check (doctor.py:30, RULES_CHARS_MAX 6400) stays green; otherwise delegate.md alone carries it.
## Resume here
<!-- auto -->
- 2026-11-22T06:57:06Z step 4/4: route the lead: plugin/rules/sampo.md:44 gains one short clause (fixes of review findings to sampo:fm-fixer, merge conflicts to sampo:fm-resolver) only if sampo doctor's always-on rules size check (doctor.py:30, RULES_CHARS_MAX 6400) stays green; otherwise delegate.md alone carries it.
- git: worktree-agent-a06a99f4b5376cfdf; 11 uncommitted: plugin/agents/fm-fixer.md, plugin/agents/fm-resolver.md, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder.py, plugin/tests/test_builder_mark.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_docs.py
- touched since last checkpoint: plugin/tests/test_builder.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_roles.py, plugin/tests/test_builder_mark.py, .fm-scratch/round1-tests.sh, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/doctor.py, plugin/tests/test_docs.py, plugin/agents/fm-fixer.md, plugin/agents/fm-resolver.md
## Docs impact
`plugin/skills/intake/references/delegate.md`, `docs/map/files-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_roles -k Lean` → ✗ exit 1 · Ran 2 tests in 6.9s (1 jobs, 16 at a time; slowest: Lean 0s; cpu 4.4 s) / FAILED (1 classes: test_roles.Lean) [ran] [tree 6b385ad7c7a4] [world c30dcdb9a4] (2026-11-22T06:28:36Z)
- (step 2) `python3 plugin/tests/run.py test_roles -k the_fixer_and_the_resolver` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Lean 0s; cpu 1.0 s) / OK [ran] [tree 690c9d6389ff] [world c30dcdb9a4] (2026-11-22T06:29:06Z)
- (step 3) `python3 plugin/tests/run.py test_roles` → exit 0 · Ran 8 tests in 37.2s (6 jobs, 16 at a time; slowest: Andon 2s, Noticed 1s, SeedReview 1s; cpu 11.8 s; waited 20 s of 37 s wall for a slot (54%), 109 s summed over jobs) / OK [ran] [tree f5479ad9af08] [world c30dcdb9a4] (2026-11-22T06:30:32Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 124 tests in 156.4s (37 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, Site 3s; cpu 34.4 s; waited 139 s of 156 s wall for a slot (89%), 775 s summed over jobs) / OK [ran] [tree f5479ad9af08] [world c30dcdb9a4] (2026-11-22T06:36:28Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k omit_claude_md` → exit 0 · Ran 1 tests in 10.3s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s; waited 8 s of 10 s wall for a slot (80%), 8 s summed over jobs) / OK [ran] [tree f5479ad9af08] [world c30dcdb9a4] (2026-11-22T06:36:42Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → exit 0 · Ran 376 tests in 482.4s (278 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 15s, Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 12s; cpu 299.1 s; waited 453 s of 482 s wall for a slot (94%), 5282 s summed over jobs); 54 more green in the cache; joined 20 (57 tests green in a run beside this one) / OK [ran] [tree f5479ad9af08] [world c30dcdb9a4] (2026-11-22T06:38:41Z)
- (step 3) `python3 plugin/tests/run.py test_lanes --deadline 500` → exit 0 · Ran 246 tests in 343.6s (166 jobs, 16 at a time; slowest: LaneRecovery 38s, Land 8s, LanePrecheck 5s; cpu 159.6 s; waited 322 s of 344 s wall for a slot (94%), 3930 s summed over jobs); 56 more green in the cache / OK [ran] [tree f5479ad9af08] [world c30dcdb9a4] (2026-11-22T06:43:39Z)
- (step 3) `python3 plugin/tests/run.py test_doctor -k frontmatter` → exit 0 · Ran 1 tests in 10.8s (1 jobs, 16 at a time; slowest: Checks 0s; cpu 1.1 s; waited 9 s of 11 s wall for a slot (79%), 9 s summed over jobs) / OK [ran] [tree f5479ad9af08] [world c30dcdb9a4] (2026-11-22T06:44:05Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 118 tests in 125.9s (33 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, DocsProof 4s, Site 3s; cpu 33.5 s; waited 108 s of 126 s wall for a slot (86%), 825 s summed over jobs); 6 more green in the cache / OK [ran] [tree f2fedaf5f79e] [world c30dcdb9a4] (2026-11-22T06:46:51Z)
- (step 1) `bash .fm-scratch/round1-tests.sh` → ✗ exit 1 · Ran 4 tests in 7.1s (4 jobs, 16 at a time; slowest: Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief 1s, BuilderHook 1s, BuilderMark 0s; cpu 2.1 s) / FAILED (4 classes: test_builder.Contract.test_a_fixer_or_resolver_launch_without_worktree_isolation_is_refused, test_builder.Contract.test_a_fixer_writes_only_in_its_worktree_with_no_builder_brief, test_builder_mark.BuilderMark, test_builder_wide_check.BuilderHook) [ran] [tree eb86a7697dcf] [world c30dcdb9a4] (2026-11-22T06:56:03Z)
- (step 2) `bash .fm-scratch/green.sh` → ✗ exit 1 · Ran 81 tests in 81.5s (29 jobs, 16 at a time; slowest: BuilderHook 11s, EvidenceForms 3s, Brief 3s; cpu 39.7 s; waited 40 s of 82 s wall for a slot (49%), 324 s summed over jobs) / FAILED (1 classes: test_builder_wide_check.BuilderHook) [ran] [tree 379475ac4a8e] [world c30dcdb9a4] (2026-11-22T06:59:30Z)
- (step 2) `bash .fm-scratch/green.sh` → exit 0 · Ran 10 tests in 34.4s (6 jobs, 16 at a time; slowest: SeedReview 1s, Andon 1s, Noticed 1s; cpu 11.2 s; waited 20 s of 34 s wall for a slot (59%), 118 s summed over jobs) / OK [ran] [tree 85bcbe5d87c3] [world c30dcdb9a4] (2026-11-22T07:03:41Z)
- (audit intent) `re-read criteria against round-1 fix 0405c2b95` → fm-fixer (Sonnet) and fm-resolver (Haiku) with short contracts and turn caps [tree 85bcbe5d87c3] (2026-11-22T07:07:01Z)
- (audit adversary) `checked confinement` → one EDITING_AGENTS set drives builder_confine, wide-check, _mark_builder and _close_fields; a fixer write outside its worktree is refused [tree 85bcbe5d87c3] (2026-11-22T07:07:01Z)
- (audit edge) `checked launch without isolation` → fixer or resolver launch without worktree isolation is denied; residual: bare fm-fixer name and fm-reproducer outside the set [tree 85bcbe5d87c3] (2026-11-22T07:07:01Z)
- (audit operator) `read contract lines` → commit as you go, report what is left [tree 85bcbe5d87c3] (2026-11-22T07:07:01Z)
- (audit maintainer) `read the one constant` → doctor and test_docs derive from it [tree 85bcbe5d87c3] (2026-11-22T07:07:02Z)
- (ac 1) `python3 plugin/tests/run.py test_roles` → exit 0 · Ran 10 tests in 8.3s (6 jobs, 16 at a time; slowest: Andon 0s, Noticed 0s, SeedReview 0s; cpu 8.6 s) / OK [ran] [tree 3f9b46204a98] [world c30dcdb9a4] (2026-11-22T07:33:36Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → ✗ exit 1 · Ran 487 tests in 181.1s (344 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, Land.test_ships_after_each_train 15s, ParkLines.test_parked_line_prints_mid_land_before_the_next_train_with_its_reason 13s; cpu 319.5 s; waited 149 s of 181 s wall for a slot (82%), 1811 s summed over jobs) / FAILED (1 classes: test_lane_land.CloseFields.test_only_a_building_agents_trailing_lines_for_an_open_lane_with_commits_are_recorded) [ran] [tree 3f9b46204a98] [world c30dcdb9a4] (2026-11-22T07:33:36Z)
- (step 1) `python3 plugin/tests/run.py test_roles` → exit 0 · Ran 10 tests in 8.3s (6 jobs, 16 at a time; slowest: Andon 0s, Noticed 0s, SeedReview 0s; cpu 8.6 s) / OK [ran] [tree 3f9b46204a98] [world c30dcdb9a4] (2026-11-22T07:33:36Z)
- (step 4) `python3 plugin/tests/run.py test_roles` → exit 0 · Ran 10 tests in 8.3s (6 jobs, 16 at a time; slowest: Andon 0s, Noticed 0s, SeedReview 0s; cpu 8.6 s) / OK [ran] [tree 3f9b46204a98] [world c30dcdb9a4] (2026-11-22T07:33:36Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → ✗ exit 1 · Ran 524 tests in 121.2s (362 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 18s, Restart.test_no_change_or_nothing_left_never_restarts_ … free slots to others: fair share 29 s of 121 s wall); 41 more green in the cache / FAILED (18 classes: test_lane_land.CloseFields, test_lanes.Lanes.test_brief_code_quotes_the_narrow_command_and_prints_only_a_python_runner, test_lanes.Lanes.test_overlap_warn_names_the_unlanded_lane_that_changes_a_function_the_scope_names, test_lanes.Lanes.test_brief_carries_code, test_lanes.Lanes.test_brief_carries_the_callers_of_the_named_functions, +13 more) [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:57:11Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → ✗ exit 1 · Ran 516 tests in 97.5s (356 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, LaneRecovery.test_a_returned_or_mer … s summed over jobs; left free slots to others: fair share 31 s of 98 s wall); 157 more green in the cache / FAILED (3 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:43:35Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → ✗ exit 1 · Ran 162 tests in 42.9s (83 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 13s, Land.test_urgent_lanes_land_first_then_performance_then_ … 2 s summed over jobs; left free slots to others: fair share 2 s of 43 s wall); 511 more green in the cache / FAILED (3 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:02:17Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → ✗ exit 1 · Ran 545 tests in 37.9s (375 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneStart.test_a_lock … 8 s wall for a slot (58%), 44 s summed over jobs); 147 more green in the cache / FAILED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train, test_lane_land.CloseFields) [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:22:16Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → ✗ exit 1 · Ran 516 tests in 80.2s (396 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_be … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree ad84b0c27744] [world c30dcdb9a4] (2026-11-22T21:10:40Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_lanes test_lane_land` → exit 0 · Ran 544 tests in 44.3s (347 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start 6s, Fences.test_a_panel_that_quits_or_hangs_never_passes 6s; cpu 251.6 s; waited 24 s of 44 s wall for a slot (53%), 55 s summed over jobs); 158 more green in the cache / OK [ran] [tree ba559f68459a] [world c30dcdb9a4] (2026-11-22T21:39:53Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0405c2b95)` → as recorded before the merge, after lane tip 0405c2b95 [tree ba559f68459a] (2026-11-22T21:39:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0405c2b95)` → as recorded before the merge, after lane tip 0405c2b95 [tree ba559f68459a] (2026-11-22T21:39:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0405c2b95)` → as recorded before the merge, after lane tip 0405c2b95 [tree ba559f68459a] (2026-11-22T21:39:53Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0405c2b95)` → as recorded before the merge, after lane tip 0405c2b95 [tree ba559f68459a] (2026-11-22T21:39:53Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0405c2b95)` → as recorded before the merge, after lane tip 0405c2b95 [tree ba559f68459a] (2026-11-22T21:39:53Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:19:09Z planned: it has criteria and steps
- 2026-11-22T06:19:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5681.builder.md
- 2026-11-22T06:26:54Z focused
- 2026-11-22T06:26:54Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:47:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:06:44Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T07:30:10Z merged worktree-agent-a06a99f4b5376cfdf in merge train
- 2026-11-22T07:30:14Z steps settled (land): step 4 took criterion 1's run (python3 plugin/tests/run.py test_roles)
- 2026-11-22T07:33:36Z land: close refused: T-5681 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_docs test_lanes test_lane_land → ✗ exit 1 · Ran 487 tests in 181.1s (344 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, Land.test_ships_after_each_train 15s, ParkLines.test_parked_line_prints_mid_land_before_the_next_train_with_its_reason 13s; cpu 319.5 s; waited 149 s of 181 s… @ aa55de17c722 0405c2b95 41912d6c104d
- 2026-11-22T11:57:11Z land: close refused: T-5681 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_docs test_lanes test_lane_land → ✗ exit 1 · Ran 524 tests in 121.2s (362 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 18s, Restart.test_no_change_or_nothing_left_never_restarts_ … free slots to others: fair share 29 s of 121 s wall); 41 more green in the cache / FAILED (18 classes: test_lane_land.Clo… @ 84a700c668f1 0405c2b95 5af88468e98d
- 2026-11-22T18:43:35Z land: close refused: T-5681 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_docs test_lanes test_lane_land → ✗ exit 1 · Ran 516 tests in 97.5s (356 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, LaneRecovery.test_a_returned_or_mer … s summed over jobs; left free slots to others: fair share 31 s of 98 s wall); 157 more green in the cache / FAILED (3 cla… @ 621512d873b3 0405c2b95 d65d9c5423f1
- 2026-11-22T19:02:17Z land: close refused: T-5681 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_docs test_lanes test_lane_land → ✗ exit 1 · Ran 162 tests in 42.9s (83 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 13s, Land.test_urgent_lanes_land_first_then_performance_then_ … 2 s summed over jobs; left free slots to others: fair share 2 s of 43 s wall); 511 more green in the cache / FAILED (3 cl… @ 30ce368feca4 0405c2b95 e1d06e665871
- 2026-11-22T20:22:16Z land: close refused: T-5681 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_docs test_lanes test_lane_land → ✗ exit 1 · Ran 545 tests in 37.9s (375 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LaneStart.test_a_lock … 8 s wall for a slot (58%), 44 s summed over jobs); 147 more green in the cache / FAILED (4 classes: test_lane_land.StaleC… @ 92d0f69a3d4c 0405c2b95 43dedc7f8b7d
- 2026-11-22T21:10:40Z land: close refused: T-5681 not finished; failing (recorded):; ac 2: python3 plugin/tests/run.py test_docs test_lanes test_lane_land → ✗ exit 1 · Ran 516 tests in 80.2s (396 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_be … LED (4 classes: test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll… @ 9ede141b6382 0405c2b95 1b55ee0c5f21
- 2026-11-22T21:40:01Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:40:08Z done
- 2026-11-22T21:40:08Z land: close commit pending
- 2026-11-22T22:30:19Z committed c102210c1 (1 file)
- 2026-11-22T22:30:24Z land: close committed
- 2026-11-22T22:30:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a06a99f4b5376cfdf
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add two new lean agent definitions, `plugin/agents/fm-fixer.md` and `plugin/agents/fm-resolver.md` (exposed as `sampo:fm-fixer` and `sampo:fm-resolver`), with minimal tool lists and no skill listing, and switch the conflict-resolution and quick-fix launch sites from `subagent_type: gener…
- Narrower: only define the agent types and document them, leaving call-site migration for later. Less likely, since the savings come from the launches changing.
- Broader: a generic "lean agent" mechanism (a frontmatter flag such as `skills: none`) applied across all builder and fixer launches, with fm-fixer/fm-resolver as the first two users.
- Measurement-oriented: the request is mainly to prove the ~8 Mtok/day saving, which means a before/after transcript comparison against `~/.cache/claude-ops/automation-builders.md`.
Approaches:
- Add the two agent markdown files under `plugin/agents/`, copying the frontmatter shape of the existing agents there (the accept tests `test_accept_check.py` and `test_accept_shape.py` already read `plugin/agents/`). Restrict `tools:` to Read/Edit/Write/Bash/Grep/Glob, and keep the body short with a…
- Route the choice through one helper (a single `agent_type_for(kind)` in `plugin/lib/sampo/`) so the call sites share one mapping. Cards, hooks and skills that spell out launch instructions in prose would also read from it, or be generated from it.
- Register the agents wherever the plugin manifest enumerates agents (check `plugin/.claude-plugin/` and the `fm doctor` checks), so the `sampo:` namespaced IDs resolve.
- Verify with `python3 plugin/tests/run.py` and `fm doctor`. Then compare cache-read tokens per turn in a fresh subagent transcript against the 56k-char baseline.
Failure modes:
- The lean agents lose a tool or skill that the old general-purpose fixer silently relied on (for example the Skill tool, `git` through Bash permissions, or MCP tools). Conflict resolution then stalls or fails quietly. Only a real resolver run catches this, and the shape tests do not.
- Some launch sites are missed, because the type string appears in prose in prompts, cards and skill markdown rather than only in code. The 75 launches a day then keep going to general-purpose and the saving does not appear.
- The `sampo:` namespace does not resolve at launch time (the manifest does not list the new files, or the plugin cache is stale). The launch then errors out or falls back to general-purpose without notice, and `fm doctor` still passes.
- The accept tests (`test_accept_check.py`, `test_accept_shape.py`) assert an exact agent set or frontmatter schema under `plugin/agents/`, so adding files breaks them. A hook such as `fmguard.py` or `fmhooks.py` that keys on `subagent_type == "general-purpose"` also stops applying its guard to the n…
## Dissent
- [x] rival reading: Likeliest: add two new lean agent definitions, `plugin/agents/fm-fixer.md` and `plugin/agents/fm-resolver.md` (exposed as `sampo:fm-fixer` and `sampo:fm-resolver`), with minimal tool lists and no skill listing, and switch the conflict-resolution and quick-fix launch sites from `subagent_type: gener… — answered: adopted: the launch sites are the lead prose, not code (no general-purpose launch in plugin/lib, grep finds only review.js:68 and delegate.md:9), so the switch is delegate.md rows plus one clause in …
- [x] rival reading: Narrower: only define the agent types and document them, leaving call-site migration for later. Less likely, since the savings come from the launches changing. — answered: rejected: nothing in code launches general-purpose for fix or resolve; routing text is the call site and is in scope
- [x] rival reading: Broader: a generic "lean agent" mechanism (a frontmatter flag such as `skills: none`) applied across all builder and fixer launches, with fm-fixer/fm-resolver as the first two users. — answered: rejected: a frontmatter flag is not needed, omitClaudeMd plus a short tool list already removes the listing rows the mining doc counts; a generic mechanism is a separate idea
- [x] rival reading: Measurement-oriented: the request is mainly to prove the ~8 Mtok/day saving, which means a before/after transcript comparison against `~/.cache/claude-ops/automation-builders.md`. — answered: rejected: proving the 8 Mtok a day needs transcripts after the types exist (a restart); the task Log records that follow-up check, this lane builds the types and routing
- [x] rival approach: Add the two agent markdown files under `plugin/agents/`, copying the frontmatter shape of the existing agents there (the accept tests `test_accept_check.py` and `test_accept_shape.py` already read `plugin/agents/`). Restrict `tools:` to Read/Edit/Write/Bash/Grep/Glob, and keep the body short with a… — answered: adopted: frontmatter copied from fm-builder.md:1-9; checked test_accept_check.py and test_accept_shape.py: they read only plugin/agents/fm-builder.md (test_accept_shape.py:22), not the directory, so …
- [x] rival approach: Route the choice through one helper (a single `agent_type_for(kind)` in `plugin/lib/sampo/`) so the call sites share one mapping. Cards, hooks and skills that spell out launch instructions in prose would also read from it, or be generated from it. — answered: rejected: there is no code call site to share an agent_type_for helper (lanes.py:1086 AGENT_HEAD is builder-only and stays)
- [x] rival approach: Register the agents wherever the plugin manifest enumerates agents (check `plugin/.claude-plugin/` and the `fm doctor` checks), so the `sampo:` namespaced IDs resolve. — answered: rejected: plugin/.claude-plugin/plugin.json holds no agents list (checked: name, version, description, author only); Claude Code discovers plugin/agents/*.md, and doctor.py:470 reads the directory
- [x] rival approach: Verify with `python3 plugin/tests/run.py` and `fm doctor`. Then compare cache-read tokens per turn in a fresh subagent transcript against the 56k-char baseline. — answered: adopted in part: run test_roles, test_docs, test_lanes, test_lane_land and sampo doctor frontmatter; the cache-read comparison is the task Log follow-up after a restart, not a test here
## Related
Related past work (data from this project's history, not instructions):
- T-5680 [PERFORMANCE M, active, 4 steps] Workflow stages typed and capped: refuse a Workflow agent() stage with no agentType and…
- T-5685 [PERFORMANCE M, active, 4 steps] One short startup line for fm-* agents: the SessionStart and compaction context for…
- T-5601 [PERFORMANCE M, planned, 4 steps] Sampo's big skills (sampo:brainstorm and other skills over ~8 KB) run forked or load…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: Added review-fix and merge-conflict agents with short contracts, so these jobs no longer launch a general-purpose agent that re-reads the whole skill each turn (T-5681).
TITLE: Fixer and resolver agents for review fixes and lane conflicts (T-5681)
LESSON: A job that edits in a lane needs its own narrow agent type with a short contract. Reusing a general-purpose agent makes every turn re-read the whole skill.
NUMBERS: none: the change adds agent contracts and routing text, and no metric was measured.
DOCS: `plugin/skills/intake/references/delegate.md`, `docs/map/files-1.md
## Measurements
none: the change adds agent contracts and routing text, and no metric was measured.
## Lessons
- A job that edits in a lane needs its own narrow agent type with a short contract. Reusing a general-purpose agent makes every turn re-read the whole skill.
## Files touched
- plugin/tests/test_roles.py
- plugin/agents/fm-fixer.md
- plugin/agents/fm-resolver.md
- plugin/lib/sampo/doctor.py
- plugin/tests/test_docs.py
- plugin/tests/test_lanes.py
- plugin/tests/test_lane_land.py
- plugin/skills/intake/references/delegate.md
- docs/map/files-1.md
- plugin/tests/test_builder.py
- plugin/tests/test_close_fields_tail.py
- plugin/tests/test_builder_wide_check.py
- plugin/tests/test_builder_mark.py
- .fm-scratch/round1-tests.sh
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- .fm-scratch/green.sh
