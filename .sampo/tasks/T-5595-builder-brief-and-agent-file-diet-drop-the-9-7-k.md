---
id: T-5595
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/agents/fm-builder.md]
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T18:18:41Z
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:28:36Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/agents/fm-builder.md]
review_tree: 2f12d7c47c54
builder_returned: 2026-11-22T07:17:05Z
reviewed_tip: 87403e3c16f25cc9f65f59fa92880bc9cc5dce74
accepted_at: 1795357204.2
lane_stop_tip: 009d0191f8eddcb987bc6fc923d62e3f6525a085
recoveries: [merge_conflict@2026-11-22T08:49:51Z]
pilot_for: 2026-11-22T07:17:05Z
lane_stop: merged 2026-11-22T15:10:10Z
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md, plugin/agents/fm-reproducer.md
verified: strong
unproven: [docs, perf-typed]
---
# Builder brief and agent file diet: drop the 9.7 KB copy of the builder contract the…
## Raw request
> PERFORMANCE: Builder brief and agent file diet: drop the 9.7 KB copy of the builder contract the agent definition already carries (lanes.py:671), and split fm-builder.md so the 3.76 KB that is specific to the Sampo repo loads only in it (225 kith builder spawns carry it) (~1.4M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1: the brief Your contract section (CONTRACT_HEADING, lanes.py:671; written by contract() lanes.py:988 at lanes.py:3310) stops repeating the 9.7 KB of rules the sampo:fm-builder definition already loads as its system prompt: it keeps the heading, the sentence start() parses for the base (BRIEF_BASE lanes.py:672, read at :693-696) and a legend giving the real ID, BASE and MAIN; and the Sampo-repo-only rules leave fm-builder.md for a block the brief adds only in a project that has plugin/tests/run.py (the test lanes.py:3939 already uses). Reading 2: drop the whole section and put the ids in the launch prompt. Ruled out: start() would find no heading and skip the base check, and Resume or recovery text points at the rules. Measured: the Sampo-repo-only text is about 1.3 KB (rule 3 tail about plugin/bin, rule 4 run.py and --deadline sentences, rule 6 the repo-shape modules), not the 3.76 KB the request counts, so that half is smaller.
## Assumptions (confidence)
## Acceptance criteria
- [x] the builder brief Your contract section holds the base line start() parses and the real ids, not the agent definition rules (the 9.7 KB copy is dropped) — verify with `python3 plugin/tests/run.py test_builder -k test_the_brief_points_at_the_agent_contract`
- [x] when the agent definition lacks the rules the brief still carries the whole contract (conditional omit) and contract() output is unchanged — verify with `python3 plugin/tests/run.py test_builder -k test_the_brief_carries_the_full_contract_when_the_agent_lacks_it`
- [x] sampo lane start still reads the base from the shortened contract — verify with `python3 plugin/tests/run.py test_lanes -k test_start_reads_the_base_from_the_short_contract`
- [x] the Sampo-repo-only rules reach a builder only in a project with plugin/tests/run.py and the agent file shrinks by them (kith builders carry less) — verify with `python3 plugin/tests/run.py test_accept_shape -k repo_rules`
- [x] the pinned contract tests still pass (T-1290 every rule is in the agent, T-1151 copy in step) — verify with `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent`
## Non-goals
Not the rules themselves (their wording stays; only where they are carried changes). Not the passing-shapes block (also in hooks.py:7375 PASSING_SHAPES). Not the agent rename of T-5501. Not the leases, prompt or opening (T-5594).
## Approach (options → choice → why)
1) Delete the section: the brief ends at Standing rules. Fails if start() finds no heading (lanes.py:693) and skips the base check, and builders lose the real ID, BASE and MAIN values the rules name as placeholders.
2) Use what exists: contract() already reads fm-builder.md; add brief_contract(id, base, main) beside it that returns heading + the first rule base sentence + an id legend when the agent file carries the rules (the marker break none of it: is present), else the whole contract() text; contract() itself stays unchanged so the pinned tests stay green (T-1290 test_lanes.py:1719, T-1151 note at fm-builder.md:18, test_builder.py:52, test_accept_shape.py:39, test_close_fields_trailer.py:248, test_close_fields_why.py:74). builder_brief (lanes.py:3310) calls brief_contract; a REPO_RULES constant next to CONTRACT_HEADING holds the repo-only rules and builder_brief appends it when plugin/tests/run.py exists in main. Fails if a test that reads the brief for rule text is not repointed to the agent file (test_builder.py:80-88, :112-120, :128-137, :680; test_lanes.py:1477 reads only the Resume line).
3) Do less: only the repo split, keep the copy. Saves about 1.3 KB per kith builder, none of the 9.7 KB copy that every builder re-reads about 74 turns; fails the main goal.
Choice 2 (85%): one renderer, one place that decides, the fallback keeps the old text whenever the agent file lacks the rules.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-3994, T-3995, T-4826, T-5444, T-5471.
## Execution prompt
## Steps
1. [x] Tests first (red): in plugin/tests/test_builder.py Brief class (:62 onward) add test_the_brief_points_at_the_agent_contract (the brief holds CONTRACT_HEADING once, the Start from the main checkout commit line with the real base, a legend of ID, BASE, MAIN, and none of the rules text such as Never run the repo-shape modules) and test_the_brief_carries_the_full_contract_when_the_agent_lacks_it (monkeypatch the agent file read so the marker is absent); in plugin/tests/test_lanes.py LaneStart (:4030) add test_start_reads_the_base_from_the_short_contract; in plugin/tests/test_accept_shape.py ContractShape (:30) add a repo_rules test
2. [x] lanes.py: next to CONTRACT_HEADING (:671) add REPO_RULES (the Sampo-repo-only rule text moved out of fm-builder.md: rule 3 last sentence about plugin/bin/sampo, rule 4 sentences naming python3 plugin/tests/run.py with --deadline and the T-4399 note, rule 6 the repo-shape modules; keep Never run sampo check --affected in the agent, test_accept_check.py:627 reads it there) and brief_contract(id, base, main) beside contract() (:988): short form when the agent file has the marker, contract() otherwise; builder_brief (:3310) uses brief_contract and appends REPO_RULES when os.path.exists(os.path.join(main, plugin, tests, run.py)) as :3939 does
3. [x] plugin/agents/fm-builder.md: cut the moved sentences (measure before and after in bytes; at least 1,000 fewer); keep the T-1151 note line (:18) true; leave every other rule as it is
4. [x] Repoint the tests that read the brief for rule text to the agent file or to REPO_RULES: test_builder.py:80-88, :112-120 (the fast-forward line, isolated in the worktree, main checkout line, pwd), :128-137 (Edit and Write tools, CHANGELOG), :680 (passing shapes), test_accept_shape.py:39-46 (repo-shape text now in REPO_RULES); grep the tests for reads of the generated brief before closing
5. [x] Run test_builder, test_accept_shape, test_close_fields_trailer, test_close_fields_why, test_claims -k builder, and test_lanes -k BuilderContractOneSource and LaneStart; then measure one real brief size before and after with sampo lane brief on a scratch task and note it as the NUMBERS line
## Resume here
<!-- auto -->
- 2026-11-22T07:08:04Z step 1/5: Tests first (red): in plugin/tests/test_builder.py Brief class (:62 onward) add test_the_brief_points_at_the_agent_contract (the brief holds CONTRACT_HEADING once, the Start from the main checkout commit line with the real base, a legend of ID, BASE, MAIN, and none of the rules text such as Never run the repo-shape modules) and test_the_brief_carries_the_full_contract_when_the_agent_lacks_it (monkeypatch the agent file read so the marker is absent); in plugin/tests/test_lanes.py LaneStart (:4030) add test_start_reads_the_base_from_the_short_contract; in plugin/tests/test_accept_shape.py ContractShape (:30) add a repo_rules test
- git: worktree-agent-aed8b2fad5f4f04a7; 0 uncommitted
- touched since last checkpoint: .fm-scratch/measure.py, plugin/agents/fm-builder.md
## Docs impact
none: the agent definition documents its own rules; no MASTER.md, docs/map or hooks.json change
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_builder -k test_the_brief_points_at_the_agent_contract` → ✗ exit 1 · Ran 1 tests in 10.5s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 4.6 s) / FAILED (1 classes: test_builder.Brief) [ran] [tree 337de86f48f8] [world c30dcdb9a4] (2026-11-22T06:32:20Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k test_the_brief_carries_the_full_contract_when_the_agent_lacks_it` → ✗ exit 1 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / FAILED (1 classes: test_builder.Brief) [ran] [tree 337de86f48f8] [world c30dcdb9a4] (2026-11-22T06:32:26Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_start_reads_the_base_from_the_short_contract` → ✗ exit 1 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: LaneStart 0s; cpu 1.3 s) / FAILED (1 classes: test_lanes.LaneStart) [ran] [tree 337de86f48f8] [world c30dcdb9a4] (2026-11-22T06:32:36Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape -k repo_rules` → ✗ exit 1 · Ran 1 tests in 13.9s (1 jobs, 16 at a time; slowest: ContractRepoRules 0s; cpu 1.1 s; waited 12 s of 14 s wall for a slot (87%), 12 s summed over jobs) / FAILED (1 classes: test_accept_shape.ContractRepoRules) [ran] [tree 337de86f48f8] [world c30dcdb9a4] (2026-11-22T06:32:54Z)
- (step 2) `python3 plugin/tests/run.py test_builder -k test_the_brief_carries_the_full_contract_when_the_agent_lacks_it` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.2 s) / OK [ran] [tree 922b63b4d23c] [world c30dcdb9a4] (2026-11-22T06:35:02Z)
- (step 2) `python3 plugin/tests/run.py test_builder -k test_the_brief_points_at_the_agent_contract` → exit 0 · Ran 1 tests in 6.6s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.2 s) / OK [ran] [tree 922b63b4d23c] [world c30dcdb9a4] (2026-11-22T06:35:11Z)
- (step 3) `python3 plugin/tests/run.py test_accept_shape -k repo_rules` → exit 0 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: ContractRepoRules 0s; cpu 1.1 s) / OK [ran] [tree 3cb5d291b536] [world c30dcdb9a4] (2026-11-22T06:36:01Z)
- (step 4) `python3 plugin/tests/run.py test_builder` → ✗ exit 1 · Ran 78 tests in 187.6s (38 jobs, 16 at a time; slowest: EvidenceForms 4s, Brief 4s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s; cpu 44.3 s; waited 164 s of 188 s wall for a slot (88%), 1399 s summed over jobs); 20 more green in the cache / FAILED (2 classes: test_builder.Brief, test_builder.PassingShapes) [ran] [tree d208d730dfe3] [world c30dcdb9a4] (2026-11-22T06:39:29Z)
- (step 4) `python3 plugin/tests/run.py test_builder -k Brief` → ✗ exit 1 · Ran 12 tests in 12.8s (1 jobs, 16 at a time; slowest: Brief 3s; cpu 3.0 s) / FAILED (1 classes: test_builder.Brief) [ran] [tree d208d730dfe3] [world c30dcdb9a4] (2026-11-22T06:42:28Z)
- (step 4) `python3 plugin/tests/run.py test_builder -k Brief` → exit 0 · Ran 12 tests in 5.8s (1 jobs, 16 at a time; slowest: Brief 3s; cpu 2.9 s) / OK [ran] [tree ad370d7d20be] [world c30dcdb9a4] (2026-11-22T06:44:29Z)
- (step 4) `python3 plugin/tests/run.py test_builder -k PassingShapes` → exit 0 · Ran 4 tests in 4.0s (1 jobs, 16 at a time; slowest: PassingShapes 1s; cpu 1.5 s) / OK [ran] [tree ad370d7d20be] [world c30dcdb9a4] (2026-11-22T06:44:35Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent` → exit 0 · Ran 1 tests in 7.4s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s; waited 5 s of 7 s wall for a slot (71%), 5 s summed over jobs) / OK [ran] [tree ad370d7d20be] [world c30dcdb9a4] (2026-11-22T06:44:53Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k LaneStart` → ✗ exit 1 · Ran 11 tests in 10.4s (1 jobs, 16 at a time; slowest: LaneStart 5s; cpu 3.6 s) / FAILED (1 classes: test_lanes.LaneStart) [ran] [tree ad370d7d20be] [world c30dcdb9a4] (2026-11-22T06:45:11Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k LaneStart` → exit 0 · Ran 11 tests in 10.3s (1 jobs, 16 at a time; slowest: LaneStart 5s; cpu 3.6 s) / OK [ran] [tree 47979c954097] [world c30dcdb9a4] (2026-11-22T06:45:44Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k BuilderContractOneSource` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree 47979c954097] [world c30dcdb9a4] (2026-11-22T06:45:52Z)
- (step 5) `python3 plugin/tests/run.py test_accept_shape` → exit 0 · Ran 38 tests in 59.6s (7 jobs, 16 at a time; slowest: ShapeBatch 28s, AcceptShape 5s, ShapeQueued 4s; cpu 27.6 s; waited 20 s of 60 s wall for a slot (34%), 62 s summed over jobs) / OK [ran] [tree 47979c954097] [world c30dcdb9a4] (2026-11-22T06:47:35Z)
- (step 5) `python3 plugin/tests/run.py test_builder` → exit 0 · Ran 72 tests in 67.3s (23 jobs, 16 at a time; slowest: BuilderHook 11s, EvidenceForms 4s, Brief 3s; cpu 37.4 s; waited 45 s of 67 s wall for a slot (67%), 293 s summed over jobs); 26 more green in the cache / OK [ran] [tree 47979c954097] [world c30dcdb9a4] (2026-11-22T06:48:48Z)
- (step 5) `python3 plugin/tests/run.py test_close_fields_trailer test_close_fields_why` → exit 0 · Ran 30 tests in 43.6s (22 jobs, 16 at a time; slowest: CloseFieldsTrailer.test_brief_fields_win 3s, CloseFieldsTrailer.test_a_session_trailer_after_the_close_lines_is_no_obstacle 3s, CloseFieldsTrailer.test_a_newer_trailer_commit_replaces_the_earlier_one 3s; cpu 36.4 s; waited 29 s of 44 s wall for a slot (66%), 249 s summed over jobs) / OK [ran] [tree 47979c954097] [world c30dcdb9a4] (2026-11-22T06:49:36Z)
- (step 5) `python3 plugin/tests/run.py test_claims -k builder` → ✗ exit 1 · run.py: no test matches test_claims with -k builder [ran] [tree 47979c954097] [world c30dcdb9a4] (2026-11-22T06:49:40Z)
- (step 5) `python3 plugin/tests/run.py test_claims` → ✗ exit 1 · Ran 40 tests in 38.4s (18 jobs, 16 at a time; slowest: ClaimsReview 3s, Stop 2s, Take 2s; cpu 23.5 s; waited 25 s of 38 s wall for a slot (66%), 183 s summed over jobs) / FAILED (1 classes: test_claims.Claims.test_a_lane_brief_preclaims_its_concrete_scope_and_names_the_command) [ran] [tree 47979c954097] [world c30dcdb9a4] (2026-11-22T06:50:26Z)
- (step 5) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 25 tests in 38.8s (16 jobs, 16 at a time; slowest: ClaimsReview 3s, Stop 2s, Claims.test_a_file_named_drop_keeps_another_tasks_leases_in_the_same_session 1s; cpu 22.2 s; waited 20 s of 39 s wall for a slot (51%), 121 s summed over jobs); 15 more green in the cache / OK [ran] [tree 8c5cbb15bdb2] [world c30dcdb9a4] (2026-11-22T06:51:25Z)
- (step 5) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · Ran 17 tests in 30.6s (2 jobs, 16 at a time; slowest: BuilderHook 12s, SecondCheck 2s; cpu 18.3 s); 1 more green in the cache / OK [ran] [tree 8c5cbb15bdb2] [world c30dcdb9a4] (2026-11-22T06:52:01Z)
- (step 5) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_roles` → exit 0 · Ran 423 tests in 393.6s (230 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 47s, Outward.test_schedulers_and_guarded_tools_defer 38s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 35s; cpu 644.2 s; waited 365 s of 394 s wall for a slot (93%), 4030 s summed over jobs); 308 more green in the cache; joined 1 (5 tests green in a run beside this one) / OK [ran] [tree 8c5cbb15bdb2] [world c30dcdb9a4] (2026-11-22T06:59:14Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k BuilderContractOneSource` → exit 0 · Ran 3 tests in 4.4s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.0 s) / OK [ran] [tree 2f12d7c47c54] [world c30dcdb9a4] (2026-11-22T07:02:24Z)
- (step 5) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_roles` → exit 0 · Ran 343 tests in 315.9s (222 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 30s, Outward.test_schedulers_and_guarded_tools_defer 22s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 21s; cpu 490.8 s; waited 286 s of 316 s wall for a slot (90%), 3271 s summed over jobs); 316 more green in the cache; joined 16 (77 tests green in a run beside this one) / OK [ran] [tree 2f12d7c47c54] [world c30dcdb9a4] (2026-11-22T07:03:07Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_the_reproducer_carries_the_worktree_rules` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s) / FAILED (1 classes: test_lanes.BuilderContractOneSource) [ran] [tree d8baa4ce44ce] [world c30dcdb9a4] (2026-11-22T07:09:16Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape -k ContractShape` → ✗ exit 1 · Ran 3 tests in 3.8s (1 jobs, 16 at a time; slowest: ContractShape 0s; cpu 1.1 s) / FAILED (1 classes: test_accept_shape.ContractShape) [ran] [tree f2e44a592fac] [world c30dcdb9a4] (2026-11-22T07:10:18Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape -k ContractRepoRules` → ✗ exit 1 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: ContractRepoRules 0s; cpu 1.0 s) / FAILED (1 classes: test_accept_shape.ContractRepoRules) [ran] [tree f2e44a592fac] [world c30dcdb9a4] (2026-11-22T07:10:24Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_the_reproducer_carries_the_worktree_rules` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.2 s) / FAILED (1 classes: test_lanes.BuilderContractOneSource) [ran] [tree 6b0ca80738c8] [world c30dcdb9a4] (2026-11-22T07:11:17Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape -k ContractShape` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: ContractShape 0s; cpu 1.1 s) / OK [ran] [tree 6b0ca80738c8] [world c30dcdb9a4] (2026-11-22T07:11:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_the_reproducer_carries_the_worktree_rules` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.0 s) / FAILED (1 classes: test_lanes.BuilderContractOneSource) [ran] [tree 5d235a1c525d] [world c30dcdb9a4] (2026-11-22T07:11:32Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape -k ContractRepoRules` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: ContractRepoRules 0s; cpu 1.0 s) / OK [ran] [tree 5d235a1c525d] [world c30dcdb9a4] (2026-11-22T07:11:35Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_the_reproducer_carries_the_worktree_rules` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:11:44Z)
- (step 3) `python3 plugin/tests/run.py test_builder -k test_a_brief_in_a_project_with_the_test_runner_carries_the_repo_rules` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.2 s) / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:11:47Z)
- (step 3) `python3 plugin/tests/run.py test_claims -k test_a_lane_brief_preclaims_its_concrete_scope_and_names_the_command` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Claims 1s; cpu 1.5 s) / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:11:55Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k BuilderContractOneSource` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:12:25Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k LaneStart` → exit 0 · Ran 11 tests in 7.6s (11 jobs, 16 at a time; slowest: LaneStart.test_start_focuses_the_task_and_prints_the_brief_path_and_steps 1s, LaneStart.test_start_says_to_merge_a_base_the_lane_lacks_and_does_not_focus 1s, LaneStart.test_start_reads_the_base_from_the_contract_not_from_task_text_that_quotes_one 1s; cpu 5.2 s; waited 6 s of 8 s wall for a slot (73%), 32 s summed over jobs) / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:12:33Z)
- (step 4) `python3 plugin/tests/run.py test_accept_shape` → exit 0 · Ran 40 tests in 47.1s (15 jobs, 16 at a time; slowest: ShapeBatch 28s, ShapeQueued 4s, AcceptShape.test_a_retry_runs_no_module_again 1s; cpu 29.7 s; waited 20 s of 47 s wall for a slot (43%), 132 s summed over jobs) / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:13:23Z)
- (step 4) `python3 plugin/tests/run.py test_builder` → exit 0 · Ran 76 tests in 120.1s (37 jobs, 16 at a time; slowest: EvidenceForms 4s, Brief 4s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s; cpu 40.7 s; waited 103 s of 120 s wall for a slot (85%), 538 s summed over jobs); 23 more green in the cache / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:15:27Z)
- (step 4) `python3 plugin/tests/run.py test_claims test_builder_wide_check test_close_fields_trailer test_close_fields_why` → exit 0 · Ran 69 tests in 33.4s (50 jobs, 16 at a time; slowest: FinishPassesItOn 4s, ClaimsReview 4s, CloseFieldsTrailer.test_brief_fields_win 3s; cpu 58.2 s; waited 17 s of 33 s wall for a slot (50%), 174 s summed over jobs); 19 more green in the cache / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:16:02Z)
- (step 5) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 74 tests in 31.2s (21 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 32.3 s; waited 9 s of 31 s wall for a slot (30%), 88 s summed over jobs); 50 more green in the cache / OK [ran] [tree 4e7c7f8b5134] [world c30dcdb9a4] (2026-11-22T07:16:38Z)
- (audit intent) `measured on the tree` → brief contract 9,824 to 1,444 B; agent 10,741 to 9,738 B [tree 4e7c7f8b5134] (2026-11-22T07:20:28Z)
- (audit adversary) `a reproducer brief` → the reproducer agent carries the worktree rules itself (test) [tree 4e7c7f8b5134] (2026-11-22T07:20:28Z)
- (audit edge) `a project without the test runner` → 423 B contract, no repo rules [tree 4e7c7f8b5134] (2026-11-22T07:20:28Z)
- (audit operator) `read the brief` → points at the agent contract by name [tree 4e7c7f8b5134] (2026-11-22T07:20:28Z)
- (audit maintainer) `repo_rules() from repo_shape_modules` → one source; the heading wording in a reproducer brief is a residual [tree 4e7c7f8b5134] (2026-11-22T07:20:29Z)
- (audit intent) `recovery merged the accepted branch (009d0191f), carried trunk's newer heavy-module rule into repo_rules(), kept BUILT_ON beside CONTRACT_MARK; test_builder test_accept_shape 127 OK; contract-one-source tests OK; shape trio green` → pass: the builder brief points at the agent's contract instead of repeating 9.7 KB; repo-only rules reach a builder only where plugin/tests/run.py exists [tree cdb4791f4b91] (2026-11-22T14:20:02Z)
- (audit adversary) `checked an agent file with no rules marker` → pass: brief_contract returns the whole contract (fails to the full rules) [tree cdb4791f4b91] (2026-11-22T14:20:02Z)
- (audit edge) `checked kith (no run.py)` → pass: repo-only text dropped there [tree cdb4791f4b91] (2026-11-22T14:20:02Z)
- (audit operator) `checked bytes` → pass: brief contract 9,824 -> 1,444 B per spawn (branch measure); fm-builder.md 12,998 -> 11,692 B [tree cdb4791f4b91] (2026-11-22T14:20:02Z)
- (audit maintainer) `read repo_rules, brief_contract, fm-builder.md` → pass: one source per rule; trunk wording kept; reds it saw are trunk's (filed) [tree cdb4791f4b91] (2026-11-22T14:20:03Z)
- (ac 1) `python3 plugin/tests/run.py test_builder -k test_the_brief_points_at_the_agent_contract` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / OK [ran] [tree d5514effef26] [world c30dcdb9a4] (2026-11-22T18:18:09Z)
- (ac 2) `python3 plugin/tests/run.py test_builder -k test_the_brief_carries_the_full_contract_when_the_agent_lacks_it` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.2 s) / OK [ran] [tree d5514effef26] [world c30dcdb9a4] (2026-11-22T18:18:09Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k test_start_reads_the_base_from_the_short_contract` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: LaneStart 0s; cpu 1.3 s) / OK [ran] [tree d5514effef26] [world c30dcdb9a4] (2026-11-22T18:18:09Z)
- (ac 4) `python3 plugin/tests/run.py test_accept_shape -k repo_rules` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: ContractRepoRules 0s; cpu 1.1 s) / OK [ran] [tree d5514effef26] [world c30dcdb9a4] (2026-11-22T18:18:09Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree d5514effef26] [world c30dcdb9a4] (2026-11-22T18:18:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 87403e3c1)` → as recorded before the merge, after lane tip 87403e3c1 [tree d5514effef26] (2026-11-22T18:18:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 87403e3c1)` → as recorded before the merge, after lane tip 87403e3c1 [tree d5514effef26] (2026-11-22T18:18:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 87403e3c1)` → as recorded before the merge, after lane tip 87403e3c1 [tree d5514effef26] (2026-11-22T18:18:09Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 87403e3c1)` → as recorded before the merge, after lane tip 87403e3c1 [tree d5514effef26] (2026-11-22T18:18:09Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 87403e3c1)` → as recorded before the merge, after lane tip 87403e3c1 [tree d5514effef26] (2026-11-22T18:18:09Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:19:56Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/agents/fm-builder.md']
- 2026-11-22T06:20:12Z planned: it has criteria and steps
- 2026-11-22T06:20:19Z step 4 text: Repoint the tests that read the brief for rule text to the agent file or to REPO_RULES: test_builder.py:80-88, :112-120 (merge --ff-only, isolated in the worktree, main checkout line, pwd), :128-137 (Edit and Write tools, CHANGELOG), :680 (passing shapes), test_accept_shape.py:39-46 (repo-shape text now in REPO_RULES); grep the tests for builder.md reads before closing → Repoint the tests that read the brief for rule text to the agent file or to REPO_RULES: test_builder.py:80-88, :112-120 (the fast-forward line, isolated in the worktree, main checkout line, pwd), :128-137 (Edit and Write tools, CHANGELOG), :680 (passing shapes), test_accept_shape.py:39-46 (repo-shape text now in REPO_RULES); grep the tests for builder.md reads before closing
- 2026-11-22T06:20:36Z step 4 text: Repoint the tests that read the brief for rule text to the agent file or to REPO_RULES: test_builder.py:80-88, :112-120 (the fast-forward line, isolated in the worktree, main checkout line, pwd), :128-137 (Edit and Write tools, CHANGELOG), :680 (passing shapes), test_accept_shape.py:39-46 (repo-shape text now in REPO_RULES); grep the tests for builder.md reads before closing → Repoint the tests that read the brief for rule text to the agent file or to REPO_RULES: test_builder.py:80-88, :112-120 (the fast-forward line, isolated in the worktree, main checkout line, pwd), :128-137 (Edit and Write tools, CHANGELOG), :680 (passing shapes), test_accept_shape.py:39-46 (repo-shape text now in REPO_RULES); grep the tests for reads of the generated brief before closing
- 2026-11-22T06:20:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5595.builder.md
- 2026-11-22T06:28:36Z focused
- 2026-11-22T06:28:36Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T07:02:55Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:17:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:21Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/lanes.py
- 2026-11-22T08:49:51Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aed8b2fad5f4f04a7 removed, work kept on worktree-agent-aed8b2fad5f4f04a7 — recovery 1 of 2: merge conflict
- 2026-11-22T14:05:11Z set priority=urgent
- 2026-11-22T14:05:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5595.builder.md
- 2026-11-22T14:06:49Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3fe598b3bd8c23ba: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T14:06:49Z focused
- 2026-11-22T14:17:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:10:10Z merged worktree-agent-a3fe598b3bd8c23ba in merge train
- 2026-11-22T18:17:09Z scope: widened by the lane diff reviewed and merged at tip 87403e3c1 (land)
- 2026-11-22T18:18:19Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:18:32Z done
- 2026-11-22T18:18:32Z land: close commit pending
- 2026-11-22T18:18:40Z committed 09b97174a (1 file)
- 2026-11-22T18:18:41Z land: close committed
- 2026-11-22T18:18:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3fe598b3bd8c23ba
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5594 [PERFORMANCE M, planned, 5 steps] SubagentStart package for builders: the hook inlines the brief and base-check result,…
- T-5592 [PERFORMANCE M, active, 4 steps] Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns…
- T-5598 [PERFORMANCE M, active, 4 steps] Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_audi…
## Close fields
CHANGELOG: The builder brief now points at the agent definition's contract instead of repeating its 9.7 KB, and the Sampo-repo-only rules reach a builder only in a project with the test runner (T-5595).
TITLE: Builder brief points at the agent contract instead of repeating it (T-5595)
LESSON: A rule a builder already loads from its agent definition is not copied into the brief; the brief carries only this task's values for it.
NUMBERS: brief contract section ~9.8 KB → 1.44 KB in a repo project (contract()/brief_contract() bytes on this tree); agent definition 10,741 → 9,738 bytes (wc -c, base vs now)
DOCS: none: the agent definition documents its own rules; no MASTER.md, docs/map or hooks.json change
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measurements
brief contract section ~9.8 KB → 1.44 KB in a repo project (contract()/brief_contract() bytes on this tree); agent definition 10,741 → 9,738 bytes (wc -c, base vs now)
## Lessons
- A rule a builder already loads from its agent definition is not copied into the brief; the brief carries only this task's values for it.
## Plan gaps
- failed first: step 1 Tests first (red): in plugin/tests/test_builder.py Brief class (:62 onward) add test_the_brief_poin…
- failed first: step 4 Repoint the tests that read the brief for rule text to the agent file or to REPO_RULES: test_builde…
## Files touched
- plugin/tests/test_builder.py
- plugin/tests/test_lanes.py
- plugin/tests/test_accept_shape.py
- plugin/lib/sampo/lanes.py
- plugin/agents/fm-builder.md
- plugin/tests/test_claims.py
- .fm-scratch/measure.py
- plugin/agents/fm-reproducer.md
- plugin/tests/test_close_fields_trailer.py
- .fm-scratch/measure2.py
