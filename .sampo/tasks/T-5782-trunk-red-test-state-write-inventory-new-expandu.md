---
id: T-5782
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/jobsreg.py, plugin/lib/sampo/claims.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/tests/state_write_pins.json, plugin/tests/test_claims.py]
depends_on: []
source: user
created: 2026-11-22T09:06:47Z
updated: 2026-11-30T03:59:41Z
builder_model: haiku
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T09:07:23Z
plan0_scope: []
pilot_for: 2026-11-29T22:57:50Z
ptier: risky
ptier_why: sensitive: os.system(, sha1(, shell=True
resolves: [merge_conflict@2026-11-22T15:23:34Z, merge_conflict@2026-11-22T18:08:55Z]
resolve_reported: cap
plan_verify: [python3 plugin/tests/test_state_write_inventory.py, python3 plugin/tests/test_claims.py]
review_freed: 2026-11-29T04:53:16Z
lane_branch: foreman/T-5782
verified: strong
builder_returned: 2026-11-29T22:57:50Z
returned_tip: d7ba2f5fae36c5b32957e78b8b6262a8dd375a20
review_tree: 7a4575e40e9b
pilot_tip: d7ba2f5fae36c5b32957e78b8b6262a8dd375a20
pilot_inputs: 4a5273250f9d36c3d01e49ca55cdc50b127bd4481caf0a1b31784114cce790ba
pilot_code: f763ae50c11c
pilot_ok: [adversary:d7ba2f5fae36c5b32957e78b8b6262a8dd375a20, edge:d7ba2f5fae36c5b32957e78b8b6262a8dd375a20, maintainer:d7ba2f5fae36c5b32957e78b8b6262a8dd375a20]
pilot_escalated: 1 fix round made no commit: intent, operator
pilot_reason: reviewed at d7ba2f5fae36, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-11-30T03:36:37Z
pilot_exc_tip: d7ba2f5fae36c5b32957e78b8b6262a8dd375a20
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:36:37Z
pilot_done_for: 2026-11-29T22:57:50Z
pilot_done_tip: d7ba2f5fae36c5b32957e78b8b6262a8dd375a20
pilot_outcome: exception
---
# Trunk red: test_state_write_inventory (new expanduser reads in budget._wf_read/_wf_named, hooks._big_read_rewrite, jobsreg.is_secret/log_ok) and test_claims (lane take-over message now names the task)
## Raw request
> Trunk red: test_state_write_inventory (new expanduser reads in budget._wf_read/_wf_named, hooks._big_read_rewrite, jobsreg.is_secret/log_ok) and test_claims (lane take-over message now names the task)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] Every real-home derivation the inventory finds is routed through the state home or reviewed into REVIEWED with its reason — verify with `python3 plugin/tests/run.py test_state_write_inventory`
- [x] The lane take-over test reads the message T-5519 now prints (overlaps task T-N (session S)) — verify with `python3 plugin/tests/run.py test_claims`
- [x] the trunk-red note and the pulse ended-job line say what they cut (and N left out) instead of cutting silently — verify with `python3 plugin/tests/run.py test_left_out`
- [x] the state_env_run patterns in fmguard compile on first use, not at import — verify with `python3 plugin/tests/run.py test_core.LazyPatterns`
- [x] every env name Sampo reads is classified as an operator switch or a harness name — verify with `python3 plugin/tests/run.py test_run.EnvClassified`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] For each flagged expanduser read: route it through FOREMAN_HOME/XDG_STATE_HOME when it reads Sampo state, else add a REVIEWED entry naming why it must read the real home (secrets path, the user's own files)
2. [x] Update test_claims' take-over assertion to the new wording, keeping the session named
## Resume here
## Docs impact
none: no behaviour documented changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 25.1s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 12s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_reviewed_function_cannot_gain_a_home_use 0s; cpu 15.7 s; waited 14 s of 25 s wall for a slot (57%), 35 s summed over jobs) / OK [ran] [tree fc81a4c2c1a9] [world c30dcdb9a4] [rewound] (2026-11-22T09:11:16Z)
- (step 2) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 26 tests in 131.1s (24 jobs, 16 at a time; slowest: Stop 3s, Claims.test_a_file_named_drop_keeps_another_tasks_leases_in_the_same_session 2s, Claims.test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases 1s; cpu 39.8 s; waited 89 s of 131 s wall for a slot (68%), 397 s summed over jobs); 15 more green in the cache / OK [ran] [tree fc81a4c2c1a9] [world c30dcdb9a4] [rewound] (2026-11-22T09:13:40Z)
- (ac 3) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 4 tests in 8.2s (1 jobs, 16 at a time; slowest: LeftOut 0s; cpu 6.2 s) / OK [ran] [tree c80f860c111f] [world c30dcdb9a4] (2026-11-22T09:15:48Z)
- (ac 4) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 3 tests in 9.7s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 7.6 s) / OK [ran] [tree c80f860c111f] [world c30dcdb9a4] (2026-11-22T09:15:59Z)
- (ac 5) `python3 plugin/tests/run.py test_run.EnvClassified` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 1 more green in the cache / OK [ran] [tree c80f860c111f] [world c30dcdb9a4] (2026-11-22T09:16:03Z)
- `python3 plugin/tests/run.py test_state_write_inventory test_claims.Claims test_left_out test_core.LazyPatterns test_run.EnvClassified` → ✗ exit 1 · Ran 36 tests in 87.7s (25 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, ClaimsReview 3s, Claims.test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases 1s; cpu 36.4 s; waited 57 s of 88 s wall for a slot (65%), 533 s summed over jobs) / FAILED (4 classes: test_left_out.LeftOut, test_core.LazyPatterns, test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed, test_run.EnvClassified) (start tree + this task's tests) [ran] [tree c80f860c111f] [world c30dcdb9a4] (2026-11-22T09:18:18Z)
- `python3 plugin/tests/run.py test_state_write_inventory test_claims.Claims test_left_out test_core.LazyPatterns test_run.EnvClassified` → exit 0 · Ran 28 tests in 35.2s (22 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 13s, ClaimsReview 6s, Claims.test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases 2s; cpu 29.4 s; waited 14 s of 35 s wall for a slot (40%), 108 s summed over jobs); 8 more green in the cache / OK [ran] [tree c80f860c111f] [world c30dcdb9a4] (2026-11-22T09:18:18Z)
- (audit intent) `lead read of aed909e3d` → five trunk reds cleared: inventory reviews, take-over wording, two cuts say what they dropped, three lazy fmguard patterns, five env names classified [tree c80f860c111f] (2026-11-22T09:19:14Z)
- (audit adversary) `read the REVIEWED reasons and the fmguard change` → the five reads only read or compare the user's own named paths, never write the real home; lazy() keeps the same patterns and flags; test_guard -k state 17 OK [tree c80f860c111f] (2026-11-22T09:19:14Z)
- (audit edge) `builder ran each criterion; prove red on the start tree, green now` → GateKeepsFirstClaim passed on trunk (load flake, not red) [tree c80f860c111f] (2026-11-22T09:19:14Z)
- (audit operator) `the cut wording read` → pulse and the trunk-red note now say 'K left out' instead of a silent cut [tree c80f860c111f] (2026-11-22T09:19:14Z)
- (audit maintainer) `8 files, 49 insertions; pins added in state_write_pins.json` → WHY-NOT-CAUGHT: originating lanes' affected checks never selected repo-wide scans (T-5791 makes the behind verify run them first) [tree c80f860c111f] (2026-11-22T09:19:15Z)
- (audit intent) `read the lane diff against trunk after the merge and the fix round` → pass: real-home read pins, test_claims wording, three lazy fmguard patterns; trunk's T-5796 cuts kept [tree 0170a2eb3389] (2026-11-22T11:17:09Z)
- (audit adversary) `checked the env sets for a name in two classes` → pass: run.py and test_run.py now equal trunk; CARD_ORIGIN only in OPERATOR_SWITCHES [tree 0170a2eb3389] (2026-11-22T11:17:09Z)
- (audit edge) `checked lazy() on the three patterns` → pass: same regex text and flags, compiled on first use; test_core.LazyPatterns green [tree 0170a2eb3389] (2026-11-22T11:17:10Z)
- (audit operator) `ran the five modules after the merge` → pass: EnvClassified, state_write_inventory, left_out, LazyPatterns, Claims green [tree 0170a2eb3389] (2026-11-22T11:17:10Z)
- (audit maintainer) `read the pins and REVIEWED entries` → pass: each new real-home read has a reviewed reason; no code path changed [tree 0170a2eb3389] (2026-11-22T11:17:10Z)
- (audit intent) `trunk's tree alone (uncached) fails test_state_write_inventory (5 unreviewed real-home reads) and test_claims; merged tip: test_state_write_inventory 7 OK, test_claims 41 OK, test_left_out test_docs OK, test_core.LazyPatterns 3 OK, test_run -k EnvClassified OK` → pass: five trunk reds cleared: the new real-home reads reviewed, the take-over wording matched, two silent cuts say what they dropped, three fmguard patterns lazy, five env names classified [tree 6178bfa6abdf] (2026-11-22T14:54:53Z)
- (audit adversary) `read the reviewed entries (paths only) and the lazy() wrapping` → pass: no behaviour added; hooks._big_read_rewrite reviewed as mixed: reads the user's own named file, writes only session state [tree 6178bfa6abdf] (2026-11-22T14:54:53Z)
- (audit edge) `checked a bad lazy pattern` → pass: fails on first use, LazyPatterns test pins import-time compiles [tree 6178bfa6abdf] (2026-11-22T14:54:54Z)
- (audit operator) `checked cost` → pass: regex wrapping and test expectations only [tree 6178bfa6abdf] (2026-11-22T14:54:54Z)
- (audit maintainer) `read the merge of the kept branch` → pass: test_claims overlaps T-5858's same assertion; whichever lands second takes the other's line [tree 6178bfa6abdf] (2026-11-22T14:54:54Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 16.7s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 7s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 16.6 s) / OK [ran] [tree d89e42194d3e] [world c30dcdb9a4] (2026-11-26T22:46:23Z)
- (ac 2) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 41 tests in 23.5s (19 jobs, 16 at a time; slowest: ClaimsReview 3s, Stop 2s, Take 1s; cpu 33.1 s) / OK [ran] [tree d89e42194d3e] [world c30dcdb9a4] (2026-11-26T22:46:23Z)
- (ac 3) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 1 tests in 9.5s (1 jobs, 16 at a time; slowest: BuilderChores 0s; cpu 8.9 s); 4 more green in the cache / OK [ran] [tree d89e42194d3e] [world c30dcdb9a4] (2026-11-26T22:46:23Z)
- (ac 4) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 3 tests in 8.7s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 7.9 s) / OK [ran] [tree d89e42194d3e] [world c30dcdb9a4] (2026-11-26T22:46:23Z)
- (ac 5) `python3 plugin/tests/run.py test_run.EnvClassified` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 1 more green in the cache / OK [ran] [tree d89e42194d3e] [world c30dcdb9a4] (2026-11-26T22:46:23Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 11.6s (1 jobs, 16 at a time; slowest: StateWriteInventory 6s; cpu 11.2 s) / OK [ran] [tree d6ec4674278f] [world c30dcdb9a4] (2026-11-26T23:13:35Z)
- (ac 2) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 41 tests in 28.1s (6 jobs, 16 at a time; slowest: Claims 6s, ClaimsReview 3s, Stop 2s; cpu 32.3 s) / OK [ran] [tree d6ec4674278f] [world c30dcdb9a4] (2026-11-26T23:13:35Z)
- (ac 3) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 5 tests in 17.2s (2 jobs, 16 at a time; slowest: BuilderChores 1s, LeftOut 0s; cpu 15.2 s) / OK [ran] [tree d6ec4674278f] [world c30dcdb9a4] (2026-11-26T23:13:35Z)
- (ac 4) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 3 tests in 6.5s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 6.1 s) / OK [ran] [tree d6ec4674278f] [world c30dcdb9a4] (2026-11-26T23:13:35Z)
- (ac 5) `python3 plugin/tests/run.py test_run.EnvClassified` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 1.9 s); 1 more green in the cache / OK [ran] [tree d6ec4674278f] [world c30dcdb9a4] (2026-11-26T23:13:35Z)
- (audit adversary) `Closer read the T-5782 fix merge d52a61aa3 (lane commits 5d2b58efa, 0544a5028, aed909e3d): fmguard.py regexes wrapped in lazy() with the same patterns, a test_claims assertion reworded, and two REVIEWED entries plus pins added to test_state_write_inventory. Criteria passed on HEAD per the brief.` → the fmguard change only wraps existing regexes in lazy(); it adds no shell, exec or unsafe input path and no allow path. Held. [tree d6ec4674278f] (2026-11-26T23:13:35Z)
- (audit self) `Closer read the T-5782 fix merge d52a61aa3 (lane commits 5d2b58efa, 0544a5028, aed909e3d): fmguard.py regexes wrapped in lazy() with the same patterns, a test_claims assertion reworded, and two REVIEWED entries plus pins added to test_state_write_inventory. Criteria passed on HEAD per the brief.` → no findings [tree d6ec4674278f] (2026-11-26T23:13:35Z)
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 7 more green in the cache / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] [rewound] (2026-11-29T04:45:13Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 8.2s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 7s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s; cpu 8.5 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] [rewound] (2026-11-29T04:45:25Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_claims` → exit 0 · Ran 41 tests in 6.5s (6 jobs, 16 at a time; slowest: Claims 5s, ClaimsReview 2s, Stop 2s; cpu 11.1 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] [rewound] (2026-11-29T04:45:35Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 5 tests in 1.4s (2 jobs, 16 at a time; slowest: BuilderChores 0s, LeftOut 0s; cpu 1.5 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:45:47Z)
- (ac 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 1.3 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:45:51Z)
- (ac 5) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run.EnvClassified` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:45:53Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 7.2s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 6s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s; cpu 7.5 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:46:06Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_claims` → exit 0 · Ran 41 tests in 2.9s (19 jobs, 16 at a time; slowest: ClaimsReview 2s, Stop 1s, Take 1s; cpu 12.9 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:46:09Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 12.1s (1 jobs, 16 at a time; slowest: StateWriteInventory 7s; cpu 11.7 s) / OK (start tree + this task's tests) [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:46:33Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 7.2s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 6s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s; cpu 7.5 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:46:33Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_state_write_inventory test_claims 2>&1 | tail -80` → exit 0 · Ran 49 tests in 14.0s (27 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, ClaimsReview 3s, Stop 2s; cpu 28.5 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:25:14Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_state_write_inventory test_claims 2>&1 | tail -80` → exit 0 · Ran 49 tests in 14.0s (27 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, ClaimsReview 3s, Stop 2s; cpu 28.5 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:25:14Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 timeout 300 python3 plugin/tests/run.py test_state_write_inventory test_claims 2>&1 | tail -80` → exit 0 · Ran 49 tests in 14.0s (27 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, ClaimsReview 3s, Stop 2s; cpu 28.5 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:25:14Z)
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 18.7s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s; cpu 18.2 s) / OK [ran] [tree d778fdd35462] [world c30dcdb9a4] (2026-11-29T22:26:50Z)
- (step 2) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 42 tests in 44.6s (20 jobs, 16 at a time; slowest: ClaimsReview 3s, Stop 2s, Take 2s; cpu 48.9 s; waited 10 s of 45 s wall for a slot (22%), 87 s summed over jobs; left free slots to others: a priority run 1 s of 45 s wall) / OK [ran] [tree d778fdd35462] [world c30dcdb9a4] (2026-11-29T22:27:36Z)
- `python3 plugin/tests/run.py test_core.LazyPatterns` → ✗ exit 1 · Ran 3 tests in 7.4s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 7.1 s) / FAILED (1 classes: test_core.LazyPatterns) (start tree + this task's tests) [ran] [tree d778fdd35462] [world c30dcdb9a4] (2026-11-29T22:28:22Z)
- `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 3 tests in 7.8s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 6.7 s) / OK [ran] [tree d778fdd35462] [world c30dcdb9a4] (2026-11-29T22:28:22Z)
- (audit adversary) `self: diff re-read; the 8 regex constructors changed, patterns and flags byte-identical; no caller passes them to re.* or reads .pattern (grep)` → wrapped 8 module-level re.compile calls in lazy() (core _QUOTED/_MID_HASH, fmguard _GRANT/_WAIVER_VALUE, hooks _ASSIGN_LITERAL/_VAR_USE/_STATEMENT_SPLIT/_SAMPO_STATEMENT). Tried: identical patterns and flags; no isinstance Pattern, re.* or .pattern use of them; lazy delegates split/match/sub/search/finditer/fullmatch. Ran test_guard (934 run: 2 classes red, also red on base 6f55c5dc8d, captured T-8254), test_guard_mine/debris, test_evidence (149 OK), test_state_write_inventory, test_claims, test_left_out, test_run.EnvClassified, LazyPatterns red->green. Held: no behaviour change; a bad pattern would now fail on first use not import, but these compile today and the same patterns already run lazy elsewhere. [tree d778fdd35462] (2026-11-29T22:36:43Z)
- (audit self) `self: diff re-read; the 8 regex constructors changed, patterns and flags byte-identical; no caller passes them to re.* or reads .pattern (grep)` → no findings [tree d778fdd35462] (2026-11-29T22:36:43Z)
- (audit adversary) `self: diff re-read; the 8 regex constructors changed, patterns and flags byte-identical; no caller passes them to re.* or reads .pattern (grep)` → wrapped 8 module-level re.compile calls in lazy() (core _QUOTED/_MID_HASH, fmguard _GRANT/_WAIVER_VALUE, hooks _ASSIGN_LITERAL/_VAR_USE/_STATEMENT_SPLIT/_SAMPO_STATEMENT). Tried: identical patterns and flags; no isinstance Pattern, re.* or .pattern use of them; lazy delegates split/match/sub/search/finditer/fullmatch. Ran test_guard (934 run: 2 classes red, also red on base 6f55c5dc8d, captured T-8254), test_guard_mine/debris, test_evidence (149 OK), test_state_write_inventory, test_claims, test_left_out, test_run.EnvClassified, LazyPatterns red->green. Held: no behaviour change; a bad pattern would now fail on first use not import, but these compile today and the same patterns already run lazy elsewhere. [tree d778fdd35462] (2026-11-29T22:56:48Z)
- (audit self) `self: diff re-read; the 8 regex constructors changed, patterns and flags byte-identical; no caller passes them to re.* or reads .pattern (grep)` → no findings [tree d778fdd35462] (2026-11-29T22:56:48Z)
- (audit adversary) `self: diff re-read; the 8 regex constructors changed, patterns and flags byte-identical; no caller passes them to re.* or reads .pattern (grep)` → wrapped 8 module-level re.compile calls in lazy() (core _QUOTED/_MID_HASH, fmguard _GRANT/_WAIVER_VALUE, hooks _ASSIGN_LITERAL/_VAR_USE/_STATEMENT_SPLIT/_SAMPO_STATEMENT). Tried: identical patterns and flags; no isinstance Pattern, re.* or .pattern use of them; lazy delegates split/match/sub/search/finditer/fullmatch. Ran test_guard (934 run: 2 classes red, also red on base 6f55c5dc8d, captured T-8254), test_guard_mine/debris, test_evidence (149 OK), test_state_write_inventory, test_claims, test_left_out, test_run.EnvClassified, LazyPatterns red->green. Held: no behaviour change; a bad pattern would now fail on first use not import, but these compile today and the same patterns already run lazy elsewhere. [tree d778fdd35462] (2026-11-29T22:57:18Z)
- (audit self) `self: diff re-read; the 8 regex constructors changed, patterns and flags byte-identical; no caller passes them to re.* or reads .pattern (grep)` → no findings [tree d778fdd35462] (2026-11-29T22:57:18Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 7 more green in the cache / OK [ran] [tree 7a4575e40e9b5fc0703bbd265389344a3fe69887] [world c30dcdb9a4] (2026-11-29T22:59:07Z)
- (ac 2) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 27 tests in 35.7s (25 jobs, 16 at a time; slowest: Stop 2s, Claims.test_a_lane_take_over_a_sibling_lanes_hold_notes_it_and_takes_the_lease 1s, Claims.test_drop_releases_only_the_callers_leases_and_force_names_a_foreign_one 1s; cpu 38.0 s; waited 12 s of 36 s wall for a slot (34%), 136 s summed over jobs); 15 more green in the cache / OK [ran] [tree 7a4575e40e9b5fc0703bbd265389344a3fe69887] [world c30dcdb9a4] (2026-11-29T22:59:07Z)
- (ac 3) `python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 5 tests in 21.3s (2 jobs, 16 at a time; slowest: BuilderChores 1s, LeftOut 0s; cpu 20.4 s) / OK [ran] [tree 7a4575e40e9b5fc0703bbd265389344a3fe69887] [world c30dcdb9a4] (2026-11-29T22:59:07Z)
- (ac 4) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 16 at a time; slowest: ; cpu 4.0 s); 3 more green in the cache / OK [ran] [tree 7a4575e40e9b5fc0703bbd265389344a3fe69887] [world c30dcdb9a4] (2026-11-29T22:59:07Z)
- (ac 5) `python3 plugin/tests/run.py test_run.EnvClassified` → exit 0 · Ran 1 tests in 8.7s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 8.2 s) / OK [ran] [tree 7a4575e40e9b5fc0703bbd265389344a3fe69887] [world c30dcdb9a4] (2026-11-29T22:59:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7a4575e40e9b] (2026-11-29T23:02:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7a4575e40e9b] (2026-11-29T23:02:25Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7a4575e40e9b] (2026-11-29T23:02:25Z)
## Log
- 2026-11-22T09:06:47Z created
- 2026-11-22T09:06:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5782.builder.md
- 2026-11-22T09:07:23Z focused
- 2026-11-22T09:07:23Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T09:18:39Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T11:05:56Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py, plugin/lib/sampo/pulse.py
- 2026-11-22T11:12:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T11:16:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T14:44:41Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-acb30aef299ba38e7 removed, work kept on worktree-agent-acb30aef299ba38e7 (forced: resolved in place after a park; stop_causes still reads the stale park as a conflict (fix going into T-5765))
- 2026-11-22T14:44:55Z set priority=urgent
- 2026-11-22T14:44:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5782.builder.md
- 2026-11-22T14:51:24Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ad95d0085e393ab6e: its start point is now this checkout's (was 189f8e34c); work done in the other is not in this diff
- 2026-11-22T14:51:24Z focused
- 2026-11-22T14:54:39Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T15:23:33Z land: parked: conflicts with an earlier lane in the train: plugin/tests/test_claims.py
- 2026-11-22T18:09:29Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:58:32Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad95d0085e393ab6e removed, work kept on worktree-agent-ad95d0085e393ab6e — recovery 1 of 2: merge conflict
- 2026-11-22T18:58:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5782.builder.md
- 2026-11-27T09:58:37Z planning pass: scope plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/jobsreg.py, plugin/lib/sampo/claims.py, plugin/tests/state_write_pins.json, plugin/tests/test_claims.py
- 2026-11-29T04:44:22Z lane: ~/.claude/foreman.lanes/T-5782 on foreman/T-5782
- 2026-11-29T04:44:22Z focused
- 2026-11-29T04:44:27Z rewind: the working files (tree d63d9d454b0d) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T04:44:31Z focused
- 2026-11-29T04:46:54Z verified on HEAD eacc49327b: test_state_write_inventory 7 OK, test_claims 41 OK, test_left_out 5 OK, test_core.LazyPatterns 3 OK, test_run.EnvClassified 1 OK; evidence recorded per step and criterion; close needs main thread (builder task)
- 2026-11-29T04:47:05Z lane removed: ~/.claude/foreman.lanes/T-5782
- 2026-11-29T04:47:09Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-29T04:53:23Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-29T22:24:40Z lane: ~/.claude/foreman.lanes/T-5782 on foreman/T-5782
- 2026-11-29T22:24:41Z focused
- 2026-11-29T22:24:51Z rewind: the working files (tree 40241e8bdea4) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T22:26:11Z scope widened to plugin/lib/sampo/core.py and plugin/lib/fmguard.py: test_core.LazyPatterns flags 8 module-level re.compile calls there (core _QUOTED/_MID_HASH, fmguard _GRANT/_WAIVER_VALUE) plus 5 in hooks.py; each now lazy(), like its neighbours
- 2026-11-29T22:28:04Z set scope=['plugin/lib/sampo/budget.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/jobsreg.py', 'plugin/lib/sampo/claims.py', 'plugin/lib/sampo/core.py', 'plugin/lib/fmguard.py', 'plugin/tests/state_write_pins.json', 'plugin/tests/test_claims.py']
- 2026-11-29T22:28:04Z scope: core.py and fmguard.py widened after the last edit: test_core.LazyPatterns (its own criterion 4) fails on their module-level re.compile calls; the change is the same patterns under lazy()
- 2026-11-29T22:28:24Z follow-ups settled: f-0d64a89f captured T-8246
- 2026-11-29T22:28:24Z follow-ups settled: f-6ef4328b captured T-8247
- 2026-11-29T22:28:24Z follow-ups settled: f-a30cb6cf captured T-8248
- 2026-11-29T22:28:24Z follow-ups settled: f-216df9b2 captured T-8249
- 2026-11-29T22:57:31Z done
- 2026-11-29T22:57:35Z committed 706bf84938 (4 files)
- 2026-11-29T22:57:50Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T00:14:24Z lane pilot: reviewed at d7ba2f5fae36, changes needed: waiting for the builder's next commit
- 2026-11-30T01:18:42Z lane pilot: reviewed at d7ba2f5fae36, changes needed: waiting for the builder's next commit
- 2026-11-30T02:32:34Z lane pilot: reviewed at d7ba2f5fae36, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:38Z lane pilot: reviewed at d7ba2f5fae36, changes needed: waiting for the builder's next commit
- 2026-11-30T03:59:41Z lane removed: ~/.claude/foreman.lanes/T-5782 (branch foreman/T-5782 kept: not merged)
## Follow-ups captured
- [captured T-8246] FIX: the PreToolUse watchdog marks at 4.5 s though the harness kill is 20 s: every call past 4.5 s writes and removes a marker; re-tune it (hooks.py HOOK_WATCH_S) (f-0d64a89f followup)
- [captured T-8247] FIX: the lanes stall check (lanes.py ~5766), the local-run made check (lanes.py ~7849) and the close hook (hooks.py ~10125) still diff against main HEAD, not the lane's base (T-4348's class) (f-6ef4328b discovered)
- [captured T-8248] FIX: FIX: friction's digest hides every by-design note when hooks.py fails to import (friction.py:471, except Exception sets by_design to empty): catch ImportError and print the error, so a broken hooks.py reads as broken, not as five repeats (… (f-a30cb6cf discovered) — whole text: audits/T-5782.finding-a30cb6cf.md
- [captured T-8249] FIX: FIX: lanes.recover (lanes.py ~2853) calls remove() on any open task stamped 'merged' with a lane folder, so a reopened task with new off-trunk work loses its lane; same stale-stamp class as T-8015 (sibling reads: lanes.py:5898, 1574, trigg… (f-216df9b2 discovered) — whole text: audits/T-5782.finding-216df9b2.md
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5553 [FIX M, active, 4 steps] Trunk red in four more places: test_core.LazyPatterns (hooks.py:7514 _REVIEW_BRIEF compiled at import, from T-5516), test_map_room (MASTE…
- T-5682 [PERFORMANCE M, active, 4 steps] Code-start card in the builder contract and brief: the brief carries the outline of each…
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) may land: on its current head the guard reads all 726 real scripts on this machine and 381 user-owned ones …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Cleared five trunk reds: reviewed the new real-home reads, matched the lane take-over wording, made two silent cuts say what they dropped, made three fmguard patterns lazy and classified five env names (T-5782).
TITLE: Clear five trunk reds (T-5782)
LESSON: A new expanduser read, silent cut, module-level compile or env name fails a repo-wide scan the day it lands: run that scan's module before landing.
NUMBERS: none: test-only and small fixes
DOCS: none: no behaviour documented changed
WHY-NOT-CAUGHT: the affected check of each originating lane did not select these repo-wide scan modules
## Measurements
none: test-only and small fixes
## Why not caught
the affected check of each originating lane did not select these repo-wide scan modules
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/budget.py, plugin/lib/sampo/claims.py, plugin/lib/sampo/hooks.py, plugin/tests/state_write_pins.json, plugin/tests/test_claims.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A new expanduser read, silent cut, module-level compile or env name fails a repo-wide scan the day it lands: run that scan's module before landing.
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/fmguard.py
