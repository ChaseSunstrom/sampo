---
id: T-8293
type: CLEAN
tier: M
status: done
priority: normal
scope: [docs/map/files-lib-1.md, docs/map/ops-1.md, plugin/lib/sampo/docs.py, plugin/lib/sampo/auditrun.py, docs/map/files-lib-4.md, plugin/tests/test_docs.py, plugin/tests/test_audit_prep.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-29T23:25:23Z
updated: 2026-12-01T02:20:21Z
asked: derived
batch: [T-5698, T-7383, T-7669]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: 69f6243d4edb2abb78c7c89095d9d44c4468ade8
base_tree: d816532e6aa6f57e71e98841d8040689f039779f
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-30T02:49:03Z
plan0_scope: [docs/map/files-lib-1.md, docs/map/ops-1.md, plugin/lib/sampo/docs.py, plugin/lib/sampo/auditrun.py]
builder_model: sonnet
review_tree: 404c09974126
ptier: normal
ptier_why: claimed M; 4 files; 152 changed lines; no linked test for plugin/lib/sampo/core.py
verified: strong
unproven: [docs]
pilot_tip: 70d23e8169bf89ac7e9c2f9a730f026637f87674
pilot_inputs: 529f1700411c335c9caa1a38b7ef352fe65c138306a9186339d0f4b6b627a8ff
pilot_code: c192014a5c17
pilot_ok: []
pilot_reason: 
pilot_for: 2026-11-30T19:19:28Z
pilot_done_at: 2026-11-30T20:51:13Z
pilot_exc_tip: 6afe06e21634ab780cdad530dd2a26c30b356904
pilot_exc_tries: 2
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T20:51:13Z
recoveries: [run_unfinished@2026-11-30T04:19:37Z, run_unfinished@2026-11-30T16:39:59Z, run_unfinished@2026-11-30T21:21:39Z]
pilot_started: 1796065524
resolves: [changes_asked@2026-11-30T19:05:26Z, changes_asked@2026-11-30T19:07:30Z]
pilot_done_for: 2026-11-30T19:19:28Z
pilot_done_tip: 6afe06e21634ab780cdad530dd2a26c30b356904
pilot_outcome: accepted
changes_asked: a3249eeab62b683ae
changes_asked_at: 2026-11-30T21:42:33Z
changes_asked_tree: 5928ae2a1e72
builder_returned: 2026-11-30T22:15:16Z
returned_tip: 219ac7b05ddae4d27765e72c5468c10938c5dff5
deferred_to: T-9103
deferred_tree: 404c09974126
reviewed_tip: b7dd4d6d76b463a826162d7dc96ba098c8284718
accepted_tip: b7dd4d6d76b463a826162d7dc96ba098c8284718
accepted_at: 1796077442.3
lane_stop: merged 2026-12-01T02:19:17Z
---
# Batch: CLEAN: docs/map keeps near-copies of on…; CLEAN: same-key module bullets in other…; CLEAN: audit prep diffs roun…
## Raw request
> T-5698: CLEAN: docs/map keeps near-copies of one module's bullet that merges leave (trunk has two fmselfcheck lines, one with T-3499 and one with T-4868; 2026-11-19 six lanes' trunk merges added stale fmkalevala, fmboard and fmselfcheck copies): merge trunk's two fmselfcheck lines into one, and have test_docs refuse two bullets of one module whose first 150 characters match
> T-7383: CLEAN: same-key module bullets in other map shards (files-lib-1/2/3/5/6, ops-5) that a keep-both merge could list twice; _twinned (T-6457) only refuses new twins at merge time, does not fix the existing pairs
> T-7669: CLEAN: audit prep diffs round-2 lanes against the stale local main ref (35e88800…) instead of the trunk foreman/build: the pre-audit warnings list 8,738 files and 'test file deleted' noise; diff against the trunk the lane merges into
## Interpretation
Reading 1: do T-5698, T-7383, T-7669 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8293. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5698: CLEAN: docs/map keeps near-copies of one module's bullet that merges leave (trunk has two fmselfcheck lines, one with T-3499 and one with T-4868; 2026-11-19 six lanes' trunk merges added stale fmkalevala, fmboard and fmselfcheck copies): merge trunk's two fmselfcheck lines into one, and have test_docs refuse two bullets of one module whose first 150 characters match works — verify with `python3 plugin/tests/run.py test_docs -k near_copy`
- [x] T-7383: CLEAN: same-key module bullets in other map shards (files-lib-1/2/3/5/6, ops-5) that a keep-both merge could list twice; _twinned (T-6457) only refuses new twins at merge time, does not fix the existing pairs works — verify with `python3 plugin/tests/run.py test_docs -k same_key_shards`
- [x] T-7669: CLEAN: audit prep diffs round-2 lanes against the stale local main ref (35e88800...) instead of the trunk foreman/build: the pre-audit warnings list 8,738 files and 'test file deleted' noise; diff against the trunk the lane merges into works — verify with `python3 plugin/tests/run.py test_audit_prep -k trunk_base`
## Non-goals
## Approach (options → choice → why)
1. use what exists: keep the merge-time _twinned check (T-6457) and extend test_docs; fails if: _twinned only refuses new twins, so the existing pairs in the shards stay and the next keep-both merge adds another. 2. do less: hand-merge the two fmselfcheck lines and dedupe the listed shards with no new test; likely outcome: the copies return on the next trunk merge and nothing refuses them. 3. extend test_docs to refuse two bullets of one module whose first 150 characters match, add one new -k test per member, and dedupe the listed bullets in the same change, keeping the first bullet's T-number; fails if: a deduped bullet carries a T-number another task relies on, which the keep-first rule prevents. Choice 3 (85%): it is the only option that fixes existing pairs and blocks new ones, and each criterion asks for a test. The module for T-7669 (test_audit_prep) is not named in the brief, so the plan creates it; its criterion fails until that module exists.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit_run.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py; past FIXes T-5845, T-6896, T-7418, T-7816.
## Execution prompt
## Steps
1. [x] T-5698: CLEAN: docs/map keeps near-copies of one module's bullet that merges leave (trunk has…
2. [x] T-7383: CLEAN: same-key module bullets in other map shards (files-lib-1/2/3/5/6, ops-5) that a…
3. [x] T-7669: CLEAN: audit prep diffs round-2 lanes against the stale local main ref (35e88800…)…
## Resume here
<!-- auto -->
- 2026-11-30T21:40:34Z steps 3/3 done
- git: foreman/T-8293; 0 uncommitted
- failures met: t-0: evidence recorded (✗ exit 0 · ran 0 tests in 0.0s (0 jobs, 0 at a time; slowest: aud…; t-0: evidence recorded (✗ exit 0 · ran 0 tests in 0.0s (0 jobs, 0 at a time; slowest: aud…; ls: cannot access 'andon.md': no such file or directory
## Docs impact
docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md: same-key bullets folded into continuation lines; CHANGELOG.md line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs -k near_copy` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.2 s) / OK [ran] [tree 66939bf16d5b] [world c30dcdb9a4] (2026-11-30T02:51:19Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k same_key_shards` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.1 s) / OK [ran] [tree 66939bf16d5b] [world c30dcdb9a4] (2026-11-30T02:51:25Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: AuditPrepTrunkBase 1s; cpu 2.0 s) / FAILED (1 classes: test_audit_prep.AuditPrepTrunkBase) [ran] [tree 0cb50bc54691] [world c30dcdb9a4] (2026-11-30T02:55:14Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: AuditPrepTrunkBase 1s; cpu 1.3 s) / OK [ran] [tree 095ce7f8132d] [world c30dcdb9a4] (2026-11-30T02:56:00Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base 2>&1 | tail -4` → exit 0 · Ran 2 tests in 3.9s (1 jobs, 16 at a time; slowest: AuditPrepTrunkBase 2s; cpu 2.6 s) / OK [ran] [tree 424741a31a53] [world c30dcdb9a4] (2026-11-30T03:05:31Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k near_copy` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.3 s) / OK [ran] [tree 424741a31a53] [world c30dcdb9a4] (2026-11-30T03:08:20Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k same_key_shards` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.2 s) / OK [ran] [tree 424741a31a53] [world c30dcdb9a4] (2026-11-30T03:08:20Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 16 at a time; slowest: AuditPrepTrunkBase 2s; cpu 2.6 s) / OK [ran] [tree 424741a31a53] [world c30dcdb9a4] (2026-11-30T03:08:20Z)
- (audit intent) `fm audit prep + one fm-reviewer pass (intent, adversary, edge); forged self-merge fixed and pinned; test_audit_prep, test_audit, test_docs green; test_lanes: BriefOversizeRefused and LaneRecovery next-in-full-autonomy red on untouched HEAD as well (BriefOversizeRefused is T-8486's)` → T-5698 met; T-7383 met by facet decision; T-7669 met [tree 424741a31a53] (2026-11-30T03:08:20Z)
- (audit adversary) `fm audit prep + one fm-reviewer pass (intent, adversary, edge); forged self-merge fixed and pinned; test_audit_prep, test_audit, test_docs green; test_lanes: BriefOversizeRefused and LaneRecovery next-in-full-autonomy red on untouched HEAD as well (BriefOversizeRefused is T-8486's)` → forged self-merge base fixed, pinned by test [tree 424741a31a53] (2026-11-30T03:08:20Z)
- (audit edge) `fm audit prep + one fm-reviewer pass (intent, adversary, edge); forged self-merge fixed and pinned; test_audit_prep, test_audit, test_docs green; test_lanes: BriefOversizeRefused and LaneRecovery next-in-full-autonomy red on untouched HEAD as well (BriefOversizeRefused is T-8486's)` → merged sibling tip as base accepted; fail-read falls back to task_base [tree 424741a31a53] (2026-11-30T03:08:20Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k near_copy` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.0 s) / OK [ran] [tree 0cf1d7ed17216e71aa6bca26d9b5511b65545138] [world c30dcdb9a4] (2026-11-30T03:17:20Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k same_key_shards` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.0 s) / OK [ran] [tree 0cf1d7ed17216e71aa6bca26d9b5511b65545138] [world c30dcdb9a4] (2026-11-30T03:17:20Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: AuditPrepTrunkBase 1s; cpu 1.9 s) / OK [ran] [tree 0cf1d7ed17216e71aa6bca26d9b5511b65545138] [world c30dcdb9a4] (2026-11-30T03:17:20Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k near_copy` → exit 0 · Ran 3 tests in 42.5s (1 jobs, 16 at a time; slowest: MapNearCopies 2s; cpu 7.5 s) / OK [ran] [tree cd8859aa7696c799048fa0f72df86b7d204096b7] [world c30dcdb9a4] (2026-11-30T03:39:17Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k same_key_shards` → exit 0 · Ran 1 tests in 22.9s (1 jobs, 16 at a time; slowest: MapNearCopies 3s; cpu 1.6 s) / OK [ran] [tree cd8859aa7696c799048fa0f72df86b7d204096b7] [world c30dcdb9a4] (2026-11-30T03:39:17Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 2 tests in 44.9s (1 jobs, 16 at a time; slowest: AuditPrepTrunkBase 17s; cpu 3.1 s; waited 15 s of 45 s wall for a slot (34%), 15 s summed over jobs) / OK [ran] [tree cd8859aa7696c799048fa0f72df86b7d204096b7] [world c30dcdb9a4] (2026-11-30T03:39:17Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 16 at a time; slowest: AuditPrepTrunkBase 2s; cpu 2.6 s) / OK [ran] [tree 603931d7183e] [world c30dcdb9a4] (2026-11-30T19:10:46Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep` → ✗ exit 1 · Ran 15 tests in 207.7s (11 jobs, 16 at a time; slowest: AuditPrepTrunkBase 10s, ImportCards.test_audit_prep_of_an_l_task_that_used_a_card_runs 3s, MergedTrunkLaneGates 3s; cpu 35.5 s; waited 166 s of 208 s wall for a slot (80%), 527 s summed over jobs; left free slots to others: a priority run 6 s of 208 s wall) / FAILED (1 classes: test_audit_prep.AuditPrepTrunkBase) [ran] [tree 603931d7183e] [world c30dcdb9a4] (2026-11-30T19:14:19Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep -k AuditPrepTrunkBase` → ✗ exit 1 · Ran 5 tests in 85.7s (5 jobs, 16 at a time; slowest: AuditPrepTrunkBase.test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing 5s … _a_self_merge_is_no_trunk_point 3s; cpu 6.6 s; waited 64 s of 86 s wall for a slot (75%), 125 s summed over jobs) / FAILED (3 classes: test_audit_prep.AuditPrepTrunkBase.test_a_branch_at_head_forging_a_self_merge_is_no_trunk_point, test_audit_prep.AuditPrepTrunkBase.test_a_builder_branch_holding_a_forged_merge_parent_is_no_trunk_point, test_audit_prep.AuditPrepTrunkBase.test_the_trunk_point_is_for_audit_prep_only_and_gates_keep_the_task_start) [ran] [tree 603931d7183e] [world c30dcdb9a4] (2026-11-30T19:15:58Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep -k AuditPrepTrunkBase` → ✗ exit 1 · Ran 5 tests in 28.2s (5 jobs, 16 at a time; slowest: AuditPrepTrunkBase.test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing 2s … ase_round_two_lane_diff_is_only_its_own_files 2s, AuditPrepTrunkBase.test_the_trunk_point_is_for_audit_prep_only_and_gates_keep_the_task_start 2s; cpu 6.0 s; waited 21 s of 28 s wall for a slot (74%), 55 s summed over jobs) / FAILED (2 classes: test_audit_prep.AuditPrepTrunkBase.test_a_branch_at_head_forging_a_self_merge_is_no_trunk_point, test_audit_prep.AuditPrepTrunkBase.test_a_builder_branch_holding_a_forged_merge_parent_is_no_trunk_point) [ran] [tree b2243f0e8ff7] [world c30dcdb9a4] (2026-11-30T19:16:46Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep -k AuditPrepTrunkBase` → exit 0 · Ran 5 tests in 28.0s (5 jobs, 16 at a time; slowest: AuditPrepTrunkBase.test_audit_prep_trunk_base_round_two_lane_diff_is_only_its_own_files 5s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing 5s, AuditPrepTrunkBase.test_a_builder_branch_holding_a_forged_merge_parent_is_no_trunk_point 5s; cpu 6.4 s; waited 20 s of 28 s wall for a slot (72%), 99 s summed over jobs) / OK [ran] [tree 575ed5203e82] [world c30dcdb9a4] (2026-11-30T19:17:26Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k MapNearCopies` → exit 0 · Ran 4 tests in 8.7s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.7 s) / OK [ran] [tree 575ed5203e82] [world c30dcdb9a4] (2026-11-30T19:17:40Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep -k AuditPrepTrunkBase` → exit 0 · Ran 5 tests in 15.9s (5 jobs, 16 at a time; slowest: AuditPrepTrunkBase.test_audit_prep_trunk_base_round_two_lane_diff_is_only_its_own_files 4s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing 3s, AuditPrepTrunkBase.test_a_branch_at_head_forging_a_self_merge_is_no_trunk_point 3s; cpu 6.1 s; waited 10 s of 16 s wall for a slot (66%), 29 s summed over jobs) / OK [ran] [tree 03df7b1b06ca] [world c30dcdb9a4] (2026-11-30T19:18:58Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k near_copy` → exit 0 · Ran 3 tests in 9.9s (1 jobs, 16 at a time; slowest: MapNearCopies 1s; cpu 1.7 s) / OK [ran] [tree 03df7b1b06ca9f59916e9404b4d65eebace9968f] [world c30dcdb9a4] (2026-11-30T19:20:40Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k same_key_shards` → exit 0 · Ran 1 tests in 20.6s (1 jobs, 16 at a time; slowest: MapNearCopies 1s; cpu 1.7 s; waited 14 s of 21 s wall for a slot (69%), 14 s summed over jobs) / OK [ran] [tree 03df7b1b06ca9f59916e9404b4d65eebace9968f] [world c30dcdb9a4] (2026-11-30T19:20:40Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 2 tests in 31.5s (2 jobs, 16 at a time; slowest: AuditPrepTrunkBase.test_audit_prep_trunk_base_round_two_lane_diff_is_only_its_own_files 5s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing 5s; cpu 3.9 s; waited 20 s of 31 s wall for a slot (64%), 40 s summed over jobs) / OK [ran] [tree 03df7b1b06ca9f59916e9404b4d65eebace9968f] [world c30dcdb9a4] (2026-11-30T19:20:40Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k near_copy` → exit 0 · Ran 3 tests in 23.7s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.6 s; waited 20 s of 24 s wall for a slot (85%), 20 s summed over jobs) / OK [ran] [tree a47fcd0eac3b] [world c30dcdb9a4] (2026-11-30T22:10:28Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k same_key_shards` → exit 0 · Ran 1 tests in 23.1s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.5 s; waited 20 s of 23 s wall for a slot (87%), 20 s summed over jobs) / OK [ran] [tree a47fcd0eac3b] [world c30dcdb9a4] (2026-11-30T22:10:56Z)
- (step 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 5 tests in 26.0s (5 jobs, 16 at a time; slowest: AuditPrepTrunkBase.test_audit_prep_trunk_base_a_non_main_trunk_the_checkout_sits_on 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_detached_checkout_reads_origins_default_branch 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_checkout_detached_between_start_and_the_merged_trunk_is_no_base 2s; cpu 6.4 s; waited 20 s of 26 s wall for a slot (78%), 100 s summed over jobs) / OK [ran] [tree a47fcd0eac3b] [world c30dcdb9a4] (2026-11-30T22:11:24Z)
- (audit intent) `sampo audit prep + one fm-reviewer pass (intent, adversary, edge) on round 3; its findings fixed test-first in round 4 (2 tests red on the old core.py); test_docs 101 OK, test_audit_prep 8 OK, MergedTrunkLaneGates OK` → T-5698 met (one fmselfcheck bullet); T-7383 met: files-lib-1/2/5/6 same-key bullets folded into continuation lines, files-lib-3 and ops-5 have none, test refuses any twin in every shard and MASTER.md; T-7669 met incl. a stale or detached checkout and a non-main trunk; changelog names audit prep only; decision record corrected to audit-only [tree a47fcd0eac3b] (2026-11-30T22:11:42Z)
- (audit adversary) `sampo audit prep + one fm-reviewer pass (intent, adversary, edge) on round 3; its findings fixed test-first in round 4 (2 tests red on the old core.py); test_docs 101 OK, test_audit_prep 8 OK, MergedTrunkLaneGates OK` → forged merges (self, branch at head, builder branch) pinned; only refs/heads/<trunk> holds a trunk point; a lane moving the trunk ref itself is T-5909's (already tracked) [tree a47fcd0eac3b] (2026-11-30T22:11:43Z)
- (audit edge) `sampo audit prep + one fm-reviewer pass (intent, adversary, edge) on round 3; its findings fixed test-first in round 4 (2 tests red on the old core.py); test_docs 101 OK, test_audit_prep 8 OK, MergedTrunkLaneGates OK` → a checkout detached between start and the merged trunk: trunk point wins when newer; detached checkout reads origin's default branch; a landed lane still takes the _landed_base path; a key with no closing backtick no longer IndexErrors [tree a47fcd0eac3b] (2026-11-30T22:11:44Z)
- (audit edge) `fm-reviewer pass on round 3 (intent, adversary, edge); findings fixed test-first in round 4` → stale/detached checkout and non-main trunk covered by red-then-green tests [tree a47fcd0eac3b] (2026-11-30T22:12:34Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k near_copy` → exit 0 · Ran 3 tests in 32.0s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 2.2 s; waited 20 s of 32 s wall for a slot (63%), 20 s summed over jobs) / OK [ran] [tree a47fcd0eac3b4fad5d7367a9e82218c02b32f66e] [world c30dcdb9a4] (2026-11-30T22:16:24Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k same_key_shards` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: MapNearCopies 0s; cpu 1.6 s) / OK [ran] [tree a47fcd0eac3b4fad5d7367a9e82218c02b32f66e] [world c30dcdb9a4] (2026-11-30T22:16:24Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep -k trunk_base` → exit 0 · Ran 5 tests in 25.1s (5 jobs, 16 at a time; slowest: AuditPrepTrunkBase.test_audit_prep_trunk_base_a_checkout_detached_between_start_and_the_merged_trunk_is_no_base 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_round_two_lane_diff_is_only_its_own_files 2s, AuditPrepTrunkBase.test_audit_prep_trunk_base_a_forged_self_merge_is_no_base_and_hides_nothing 2s; cpu 6.4 s; waited 20 s of 25 s wall for a slot (80%), 62 s summed over jobs) / OK [ran] [tree a47fcd0eac3b4fad5d7367a9e82218c02b32f66e] [world c30dcdb9a4] (2026-11-30T22:16:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a47fcd0eac3b] (2026-11-30T22:21:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a47fcd0eac3b] (2026-11-30T22:21:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 404c09974126] (2026-11-30T22:23:56Z)
- (audit adversary) `fm audit run (findings deferred to T-9103)` → ok [tree 404c09974126] (2026-11-30T22:23:56Z)
- (audit edge) `fm audit run (findings deferred to T-9103)` → ok [tree 404c09974126] (2026-11-30T22:23:58Z)
## Log
- 2026-11-29T23:25:23Z created
- 2026-11-30T02:48:20Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:48:52Z planning pass: scope docs/map/files-lib-1.md, docs/map/ops-1.md, plugin/lib/sampo/docs.py, plugin/lib/sampo/auditrun.py
- 2026-11-30T02:49:01Z lane: ~/.claude/foreman.lanes/T-8293 on foreman/T-8293
- 2026-11-30T02:49:03Z focused
- 2026-11-30T02:49:03Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-30T02:51:14Z set scope=['docs/map/files-lib-1.md', 'docs/map/ops-1.md', 'plugin/lib/sampo/docs.py', 'plugin/lib/sampo/auditrun.py', 'docs/map/files-lib-4.md', 'plugin/tests/test_docs.py']
- 2026-11-30T02:51:16Z scope widened: docs/map/files-lib-4.md holds the fmselfcheck bullets (T-5698 step 1); plugin/tests/test_docs.py holds the MapNearCopies tests
- 2026-11-30T02:55:19Z set scope=['docs/map/files-lib-1.md', 'docs/map/ops-1.md', 'plugin/lib/sampo/docs.py', 'plugin/lib/sampo/auditrun.py', 'docs/map/files-lib-4.md', 'plugin/tests/test_docs.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py']
- 2026-11-30T02:55:20Z scope widened for T-7669: new test_audit_prep.py and the lane_base fix in core.py
- 2026-11-30T03:08:37Z done
- 2026-11-30T03:08:46Z committed 47aeec781f (5 files)
- 2026-11-30T03:17:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:45:07Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T04:54:21Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T05:50:45Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:39Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:41Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:41Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:30Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T17:55:24Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:43Z lane pilot: reviewed at 70d23e8169bf, changes needed: waiting for the builder's next commit
- 2026-11-30T19:19:28Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T19:22:18Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T20:51:13Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T21:23:18Z steer: T-7383 intent finding: fold the same-key bullets in files-lib-1/2/5/6 into continuation lines; scope widened to docs/map/files-lib-{2,5,6}.md (the shards T-7383 names)
- 2026-11-30T21:23:22Z set scope=['docs/map/files-lib-1.md', 'docs/map/ops-1.md', 'plugin/lib/sampo/docs.py', 'plugin/lib/sampo/auditrun.py', 'docs/map/files-lib-4.md', 'plugin/tests/test_docs.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-2.md']
- 2026-11-30T21:23:24Z set scope=['docs/map/files-lib-1.md', 'docs/map/ops-1.md', 'plugin/lib/sampo/docs.py', 'plugin/lib/sampo/auditrun.py', 'docs/map/files-lib-4.md', 'plugin/tests/test_docs.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-2.md', 'docs/map/files-lib-5.md']
- 2026-11-30T21:23:26Z set scope=['docs/map/files-lib-1.md', 'docs/map/ops-1.md', 'plugin/lib/sampo/docs.py', 'plugin/lib/sampo/auditrun.py', 'docs/map/files-lib-4.md', 'plugin/tests/test_docs.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-2.md', 'docs/map/files-lib-5.md', 'docs/map/files-lib-6.md']
- 2026-11-30T21:26:00Z set scope=['docs/map/files-lib-1.md', 'docs/map/ops-1.md', 'plugin/lib/sampo/docs.py', 'plugin/lib/sampo/auditrun.py', 'docs/map/files-lib-4.md', 'plugin/tests/test_docs.py', 'plugin/tests/test_audit_prep.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'docs/map/files-lib-2.md', 'docs/map/files-lib-5.md', 'docs/map/files-lib-6.md', 'CHANGELOG.md']
- 2026-11-30T22:14:21Z done
- 2026-11-30T22:15:16Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T02:19:17Z merged foreman/T-8293 in merge train
- 2026-12-01T02:20:21Z lane removed: ~/.claude/foreman.lanes/T-8293
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- decision 2026-11-27: [confidence: 75%] T-6457 fix: a map merge is refused when the merged file lists a module key more often than trunk, not more than either side
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Behaviour lock
T-7669: test_audit_prep trunk_base (red before the fix, green after, plus the forged-merge case); T-5698/T-7383: the test_docs near_copy and same_key_shards guards
## Lessons
- A lane's base is the trunk point it last merged, held by another ref: never the main checkout's HEAD (stale when it is detached or behind) and never a merge parent only the lane holds
- A map shard's facets of one module are indented lines under its one bullet; a second '- `key`' bullet is a twin the keep-both merge can double
## Files touched
- plugin/tests/test_docs.py
- docs/map/files-lib-4.md
- plugin/tests/test_audit_prep.py
- plugin/lib/sampo/core.py
- CHANGELOG.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- plugin/lib/sampo/cli.py
