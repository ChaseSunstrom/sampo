---
id: T-6238
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T07:09:02Z
updated: 2026-11-27T00:27:34Z
asked: derived
rival_at: 2026-11-25T07:53:44Z
rival_split: true
builder_model: haiku
base: 482a059daf0995c4720cdb3de8b257f99c39f25e
base_tree: 98a266363f055e889df5f12c91ce4bcd3233d9dc
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T07:55:54Z
plan0_scope: []
pilot_for: 2026-11-26T23:46:23Z
review_tree: dec0990d8b44
pilot_tip: ec23d7ed07696ba215ad2675f8411e5ece5dfe2d
pilot_code: 3667daf8bcc3
pilot_ok: [edge:ec23d7ed07696ba215ad2675f8411e5ece5dfe2d]
changes_asked: lane-pilot
changes_asked_tree: c6266cd9a50b
ptier: normal
ptier_why: claimed M; 6 files; 402 changed lines; no linked test for plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py
resolves: [merge_conflict@2026-11-25T09:49:29Z, merge_conflict@2026-11-25T12:58:17Z]
deferred_to: T-7025
deferred_tree: dec0990d8b44
resolve_reported: cap
recoveries: [uncommitted@2026-11-26T22:49:20Z]
pilot_outcome: accepted
pilot_done_for: 2026-11-26T23:46:23Z
pilot_done_tip: 6f8f6fc73254a3469dbdf000212f146a50882c37
builder_returned: 2026-11-26T23:46:23Z
returned_tip: 6f8f6fc73254a3469dbdf000212f146a50882c37
pilot_done_at: 2026-11-27T00:00:43Z
pilot_exc_tip: 6f8f6fc73254a3469dbdf000212f146a50882c37
pilot_exc_tries: 1
reviewed_tip: f2dffaec9feaa8d6c2861d7efbf5d52efe5f7a4d
accepted_tip: f2dffaec9feaa8d6c2861d7efbf5d52efe5f7a4d
accepted_at: 1795737714.7
lane_stop: merged 2026-11-27T00:26:45Z
verified: strong
unproven: [docs, meaning]
---
# A pilot fix session for task X is refused edits on symbols leased by task X itself…
## Raw request
> A pilot fix session for task X is refused edits on symbols leased by task X itself (T-6227 07:08: its fix session cc257edc denied lanepilot.py::_clear_pycache, held 'task T-6227 (session e43fecc5)' by the returned builder): a lease is not held against another session working the same task's lane, and a builder's leases are released when it returns (builder_returned), not left for LEASE_S 20 min; this blocked the first live fix round after T-6229
## Interpretation
bus.conflict (bus.py:722) refuses an edit when any lease on the file is held by another session. A pilot fix session (claude -p, its own session id) working task X's lane is therefore refused by task X's own leases, which its returned builder took under the lead's session (in-process subagents share it). On 2026-11-25 07:40-07:52 this refused five fix rounds (T-6158, T-5716, T-6237, T-5960, T-6303); two ended partial with an ANDON. The T-6237 ANDON also saw the leases 're-leased for about 5 more minutes' after the builder had returned. Reading 1 (chosen): a lease never blocks a session working the same task's lane, and a builder's leases go when its return is recorded. Reading 2: exempt every pilot session from leases. Ruled out: a fix session for task Y must still respect task X's leases, which is what leases are for.
## Assumptions (confidence)
## Acceptance criteria
- [x] a pilot fix session editing task X's lane is not refused by task X's own lease, and a session working task Y still is — verify with `python3 plugin/tests/run.py test_bus -k SameTaskLease`
- [x] a builder's leases are released when its return is recorded, and nothing renews them after — verify with `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases`
## Non-goals
## Approach (options → choice → why)
1) Task-aware conflict: skip a lease whose task is the task of the lane the edited path lies in (the lane worktree that holds the path, read from the briefs' lane meta) or the editing session's own task (the pilot env of a fix session); send no holder note for it. Plus: at builder_returned (hooks.py ~8915) drop that task's leases, and find what renews a returned builder's leases. Likely outcome: no fix round is refused by its own task, cross-task blocks stay. 2) Release at return only. Fails if: a fix session starts while a resumed builder's fresh leases stand, or the renewal source re-takes them. 3) Do less: a shorter LEASE_S. Fails if: blocks still happen inside the window and cross-lane protection weakens. 4) Use what exists: bus.drop for the release, the builder_returned stamp in hooks.py, each brief's lane path, the pilot's FOREMAN_PILOT_* env (T-5960 reads it in core.caller_is_lane), T-6158's same-session-other-task rule in the same function (merge after it lands). Likely outcome: no new mechanism, only a task check and a release call. Choice 1 built on 4 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: SameTaskLease (test_bus) and ReturnReleasesLeases (test_hooks) red on trunk
2. [x] bus.conflict skips a lease whose task is the edited lane's task or the editing session's pilot task, with no holder note for it
3. [x] at builder_returned drop the task's leases; find and remove what renews a returned builder's leases; docs/map line
## Resume here
<!-- auto -->
- 2026-11-26T23:43:14Z steps 3/3 done
- git: worktree-agent-a99ef4afe6f1e2c0c; 6 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/tests/test_builder_mark.py, plugin/tests/test_bus.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py, plugin/tests/test_builder_mark.py, plugin/tests/test_hooks.py, plugin/tests/test_bus.py, plugin/lib/sampo/bus.py
- ruled out: `python3 plugin/tests/run.py test_bus -k SameTaskLease` ×3 on step 1, failing the same way
- ruled out: `python3 plugin/tests/run.py test_bus -k SameTaskLease` ×4 on step 1, failing the same way
- failures met: failed class: test_bus.sametasklease.test_a_lane_builders_lease_take_is_tagged_lane_even_…
## Docs impact
docs/map/files-lib-1.md (fmbus line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 3 tests in 5.5s (1 jobs, 16 at a time; slowest: SameTaskLease 1s; cpu 5.1 s) / FAILED (1 classes: test_bus.SameTaskLease) [ran] [tree b7eefa6729d9] [world c30dcdb9a4] (2026-11-25T07:58:07Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → ✗ exit 1 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 0s; cpu 1.3 s) / FAILED (1 classes: test_hooks.ReturnReleasesLeases) [ran] [tree b7eefa6729d9] [world c30dcdb9a4] (2026-11-25T07:58:09Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 0s; cpu 1.4 s) / FAILED (1 classes: test_hooks.ReturnReleasesLeases) [ran] [tree 8c02d49c8613] [world c30dcdb9a4] (2026-11-25T07:58:35Z)
- (step 2) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: SameTaskLease 1s; cpu 1.9 s) / FAILED (1 classes: test_bus.SameTaskLease) [ran] [tree 8c02d49c8613] [world c30dcdb9a4] (2026-11-25T07:58:39Z)
- (step 2) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 3 tests in 3.8s (1 jobs, 16 at a time; slowest: SameTaskLease 1s; cpu 2.0 s) / FAILED (1 classes: test_bus.SameTaskLease) [ran] [tree cd01ffd9c4ce] [world c30dcdb9a4] (2026-11-25T07:59:43Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 0s; cpu 1.4 s) / OK [ran] [tree cd01ffd9c4ce] [world c30dcdb9a4] (2026-11-25T07:59:46Z)
- (step 2) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 3 tests in 11.7s (1 jobs, 16 at a time; slowest: SameTaskLease 1s; cpu 2.0 s; waited 9 s of 12 s wall for a slot (79%), 9 s summed over jobs) / OK [ran] [tree 3aa3d23a6834] [world c30dcdb9a4] (2026-11-25T08:00:11Z)
- (step 2) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: SameTaskLease 1s; cpu 1.9 s) / OK [ran] [tree 21ce21b7a681] [world c30dcdb9a4] (2026-11-25T08:01:05Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 0s; cpu 1.4 s) / OK [ran] [tree 21ce21b7a681] [world c30dcdb9a4] (2026-11-25T08:01:08Z)
- (step 4) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 90 tests in 64.5s (23 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, DocsProof 4s, DocsImpactResolve 3s; cpu 40.4 s; waited 44 s of 64 s wall for a slot (68%), 440 s summed over jobs; left free slots to others: a priority run 27 s of 64 s wall); 62 more green in the cache / OK [ran] [tree 21ce21b7a681] [world c30dcdb9a4] (2026-11-25T08:02:14Z)
- (step 5) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.1 s) / OK [ran] [tree 21ce21b7a681] [world c30dcdb9a4] (2026-11-25T08:02:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 21ce21b7a681] (2026-11-25T08:29:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 463feb61a4b7] (2026-11-25T08:36:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 463feb61a4b7] (2026-11-25T08:36:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 463feb61a4b7] (2026-11-25T08:36:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 463feb61a4b7] (2026-11-25T08:36:40Z)
- (step 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 7 tests in 13.6s (1 jobs, 16 at a time; slowest: SameTaskLease 3s; cpu 7.2 s) / FAILED (1 classes: test_bus.SameTaskLease) [ran] [tree c5979dcecab7] [world c30dcdb9a4] (2026-11-25T08:40:23Z)
- (step 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 7 tests in 8.4s (1 jobs, 16 at a time; slowest: SameTaskLease 3s; cpu 3.4 s) / FAILED (1 classes: test_bus.SameTaskLease) [ran] [tree d183bbcf3317] [world c30dcdb9a4] (2026-11-25T08:41:16Z)
- (step 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 7 tests in 6.0s (1 jobs, 16 at a time; slowest: SameTaskLease 2s; cpu 2.9 s) / FAILED (1 classes: test_bus.SameTaskLease) [ran] [tree 9e59cbfe824d] [world c30dcdb9a4] (2026-11-25T08:41:34Z)
- (step 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 7 tests in 24.6s (1 jobs, 16 at a time; slowest: SameTaskLease 3s; cpu 3.3 s; waited 20 s of 25 s wall for a slot (81%), 20 s summed over jobs) / OK [ran] [tree c05055cf6387] [world c30dcdb9a4] (2026-11-25T08:42:15Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → exit 0 · Ran 2 tests in 6.4s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 1s; cpu 1.6 s) / OK [ran] [tree c05055cf6387] [world c30dcdb9a4] (2026-11-25T08:42:25Z)
- (step 3) `python3 plugin/tests/run.py test_builder_mark` → ✗ exit 1 · Ran 8 tests in 22.0s (1 jobs, 16 at a time; slowest: BuilderMark 3s; cpu 12.7 s) / FAILED (1 classes: test_builder_mark.BuilderMark) [ran] [tree c05055cf6387] [world c30dcdb9a4] (2026-11-25T08:42:51Z)
- (step 3) `python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 8 tests in 26.1s (1 jobs, 16 at a time; slowest: BuilderMark 3s; cpu 18.6 s) / OK [ran] [tree 85e21f3125d8] [world c30dcdb9a4] (2026-11-25T08:43:28Z)
- (step 3) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 67 tests in 47.7s (41 jobs, 16 at a time; slowest: Approvals 4s, SameTaskLease 4s, Conductor 3s; cpu 55.7 s; waited 6 s of 48 s wall for a slot (12%), 55 s summed over jobs) / OK [ran] [tree 85e21f3125d8] [world c30dcdb9a4] (2026-11-25T08:44:18Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 91 tests in 35.4s (51 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s, Site 3s; cpu 41.9 s); 56 more green in the cache / OK [ran] [tree 85e21f3125d8] [world c30dcdb9a4] (2026-11-25T08:44:57Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree 85e21f3125d8] [world c30dcdb9a4] (2026-11-25T08:45:02Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 30.9s (43 jobs, 16 at a time; slowest: DocsProof 13s, Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, DocsImpactResolve 10s; cpu 22.3 s; waited 15 s of 31 s wall for a slot (49%), 177 s summed over jobs) / OK [ran] [tree 85e21f3125d8] [world c30dcdb9a4] (2026-11-25T08:46:45Z)
- (step 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 7 tests in 4.9s (1 jobs, 16 at a time; slowest: SameTaskLease 3s; cpu 3.3 s) / OK [ran] [tree 383e5f82f22e] [world c30dcdb9a4] (2026-11-25T08:47:45Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 1s; cpu 1.6 s) / OK [ran] [tree 383e5f82f22e] [world c30dcdb9a4] (2026-11-25T08:47:50Z)
- (step 3) `python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 0 tests in 15.3s (0 jobs, 16 at a time; slowest: ; cpu 11.8 s); 8 more green in the cache / OK [ran] [tree 383e5f82f22e] [world c30dcdb9a4] (2026-11-25T08:48:07Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 8 tests in 3.9s (1 jobs, 16 at a time; slowest: BuilderMark 3s; cpu 1.6 s) / OK [ran] [tree 383e5f82f22e] [world c30dcdb9a4] (2026-11-25T08:48:15Z)
- (step 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_bus` → exit 0 · Ran 67 tests in 5.6s (35 jobs, 16 at a time; slowest: Watch 4s, Approvals 4s, SameTaskLease 4s; cpu 20.7 s) / OK [ran] [tree 383e5f82f22e] [world c30dcdb9a4] (2026-11-25T08:48:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3283bf01f283] (2026-11-25T09:02:00Z)
- (step 3) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 13 tests in 17.3s (1 jobs, 16 at a time; slowest: SameTaskLease 6s; cpu 8.9 s) / FAILED (1 classes: test_bus.SameTaskLease) [ran] [tree cb1cd4a8b6a9] [world c30dcdb9a4] (2026-11-25T09:05:33Z)
- (step 3) `python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 8 tests in 24.2s (1 jobs, 16 at a time; slowest: BuilderMark 3s; cpu 18.5 s) / OK [ran] [tree cb1cd4a8b6a9] [world c30dcdb9a4] (2026-11-25T09:06:04Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → ✗ exit 1 · Ran 3 tests in 3.9s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 1s; cpu 1.9 s) / FAILED (1 classes: test_hooks.ReturnReleasesLeases) [ran] [tree cb1cd4a8b6a9] [world c30dcdb9a4] (2026-11-25T09:06:09Z)
- (step 3) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 13 tests in 7.1s (1 jobs, 16 at a time; slowest: SameTaskLease 6s; cpu 5.2 s) / OK [ran] [tree 5312ea68a74c] [world c30dcdb9a4] (2026-11-25T09:06:45Z)
- (step 3) `python3 plugin/tests/run.py test_builder_mark` → exit 0 · Ran 8 tests in 25.6s (1 jobs, 16 at a time; slowest: BuilderMark 3s; cpu 18.0 s) / OK [ran] [tree 5312ea68a74c] [world c30dcdb9a4] (2026-11-25T09:07:13Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 1s; cpu 1.8 s) / OK [ran] [tree 5312ea68a74c] [world c30dcdb9a4] (2026-11-25T09:07:17Z)
- (step 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_bus` → exit 0 · Ran 73 tests in 37.6s (35 jobs, 16 at a time; slowest: SameTaskLease 6s, Watch 4s, Approvals 4s; cpu 22.7 s; waited 35 s of 38 s wall for a slot (94%), 166 s summed over jobs) / OK [ran] [tree 5312ea68a74c] [world c30dcdb9a4] (2026-11-25T09:07:59Z)
- (step 4) `python3 plugin/tests/run.py test_claims -k ClaimsReview` → exit 0 · Ran 7 tests in 4.8s (1 jobs, 16 at a time; slowest: ClaimsReview 3s; cpu 3.1 s) / OK [ran] [tree 5312ea68a74c] [world c30dcdb9a4] (2026-11-25T09:08:05Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 45.6s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsImpactResolve 3s, DocsProof 3s; cpu 43.6 s; waited 23 s of 46 s wall for a slot (51%), 208 s summed over jobs) / OK [ran] [tree 5312ea68a74c] [world c30dcdb9a4] (2026-11-25T09:08:55Z)
- (step 5) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 5312ea68a74c] [world c30dcdb9a4] (2026-11-25T09:08:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b54b26f4b98d] (2026-11-25T09:16:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b54b26f4b98d] (2026-11-25T09:16:11Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b54b26f4b98d] (2026-11-25T09:16:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2e44ce6614ad] (2026-11-25T09:20:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2e44ce6614ad] (2026-11-25T09:20:48Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2e44ce6614ad] (2026-11-25T09:20:48Z)
- (audit intent) `pilot intent lens, 4 reviews over 2 pilot rounds` → MEDIUM: non-active lane briefs take no lease; LOW 20 s hook stall; deferred to T-6339 under the round-cap rule [tree 2e44ce6614ad] (2026-11-25T09:22:27Z)
- (audit adversary) `pilot adversary lens` → MEDIUM sibling brief shadowing in _task_of_lane; LOW env-var pilot exemption and take tag; no security hole (leases coordinate, they guard nothing); deferred to T-6339 [tree 2e44ce6614ad] (2026-11-25T09:22:27Z)
- (audit edge) `pilot edge lens` → MEDIUM plain git worktree read as a lane; deferred to T-6339 [tree 2e44ce6614ad] (2026-11-25T09:22:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 595e436497da] (2026-11-25T13:05:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 595e436497da] (2026-11-25T13:05:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 595e436497da] (2026-11-25T13:05:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 77642ab877f4] (2026-11-25T13:11:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 77642ab877f4] (2026-11-25T13:11:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 77642ab877f4] (2026-11-25T13:11:35Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 77642ab877f4] (2026-11-25T19:30:26Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 77642ab877f4] (2026-11-25T19:30:26Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 77642ab877f4] (2026-11-25T19:30:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6bbb2756726d] (2026-11-25T19:36:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6bbb2756726d] (2026-11-25T19:36:28Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 6bbb2756726d] (2026-11-25T21:03:58Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 6bbb2756726d] (2026-11-25T21:03:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 26bf4c1ba075] (2026-11-25T21:11:49Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 26bf4c1ba075] (2026-11-25T22:02:55Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ba8e749d6cd8] (2026-11-25T22:09:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ab5dde52a12e] (2026-11-26T04:23:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ab5dde52a12e] (2026-11-26T04:23:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ab5dde52a12e] (2026-11-26T04:23:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ab5dde52a12e] (2026-11-26T04:23:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 56196220231b] (2026-11-26T04:29:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 56196220231b] (2026-11-26T04:29:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 56196220231b] (2026-11-26T04:29:01Z)
- (audit intent) `fm audit run (findings deferred to T-6897)` → ok [tree 56196220231b] (2026-11-26T04:29:01Z)
- (audit adversary) `fm audit run (findings deferred to T-6897)` → ok [tree 56196220231b] (2026-11-26T04:29:02Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 56196220231b] (2026-11-26T22:37:57Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 56196220231b] (2026-11-26T22:37:57Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 56196220231b] (2026-11-26T22:37:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 04a46fe50533] (2026-11-26T23:13:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 04a46fe50533] (2026-11-26T23:13:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 04a46fe50533] (2026-11-26T23:13:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7d481b63a186] (2026-11-26T23:18:48Z)
- (audit intent) `fm audit run (findings deferred to T-6997)` → ok [tree 7d481b63a186] (2026-11-26T23:18:48Z)
- (audit adversary) `fm audit run (findings deferred to T-6997)` → ok [tree 7d481b63a186] (2026-11-26T23:18:49Z)
- (audit edge) `fm audit run (findings deferred to T-6997)` → ok [tree 7d481b63a186] (2026-11-26T23:18:49Z)
- (audit maintainer) `fm audit run (findings deferred to T-6997)` → ok [tree 7d481b63a186] (2026-11-26T23:18:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7d481b63a186] (2026-11-26T23:19:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7d481b63a186] (2026-11-26T23:19:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7d481b63a186] (2026-11-26T23:19:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ac697bbece6c] (2026-11-26T23:26:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ac697bbece6c] (2026-11-26T23:29:11Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · Ran 33 tests in 9.7s (33 jobs, 16 at a time; slowest: SameTaskLease.test_a_closed_task_on_the_lane_names_no_task_for_its_open_successor 1s, SameTaskLease.test_a_session_of_another_task_is_refused_by_the_lane_tasks_lease 1s, SameTaskLease.test_a_take_from_the_main_checkout_is_the_persons_while_a_builder_holds_a_lease 1s; cpu 20.6 s) / FAILED (2 classes: test_bus.SameTaskLease.test_a_lane_take_after_its_builder_returned_claims_nothing_under_its_task, test_bus.SameTaskLease.test_a_lead_take_from_the_main_checkout_is_not_refused_by_its_live_builders_scope_lease) [ran] [tree c74e89355146] [world c30dcdb9a4] (2026-11-26T23:40:44Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → ✗ exit 1 · run.py: no test matches test_bus with -k SameTaskLease [ran] [tree c503eb6703e0] [world c30dcdb9a4] (2026-11-26T23:43:12Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 33 tests in 5.0s (33 jobs, 16 at a time; slowest: SameTaskLease.test_a_session_of_another_task_is_refused_by_the_lane_tasks_lease 1s, SameTaskLease.test_a_closed_task_on_the_lane_names_no_task_for_its_open_successor 1s, SameTaskLease.test_a_pilot_take_in_the_lane_is_not_refused_by_its_tasks_builder_lease 1s; cpu 16.8 s) / OK [ran] [tree 139aa6374c74] [world c30dcdb9a4] (2026-11-26T23:43:55Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → exit 0 · Ran 5 tests in 3.1s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 2s; cpu 2.3 s) / OK [ran] [tree 139aa6374c74] [world c30dcdb9a4] (2026-11-26T23:43:57Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 33 tests in 3.2s (33 jobs, 16 at a time; slowest: SameTaskLease.test_a_closed_task_on_the_lane_names_no_task_for_its_open_successor 1s, SameTaskLease.test_a_session_of_another_task_is_refused_by_the_lane_tasks_lease 1s, SameTaskLease.test_a_lane_builders_take_goes_with_its_return_and_a_persons_take_stays 1s; cpu 16.9 s) / OK [ran] [tree 9365d950b9a3] [world c30dcdb9a4] (2026-11-26T23:46:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9365d950b9a3] (2026-11-26T23:56:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9365d950b9a3] (2026-11-26T23:56:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9365d950b9a3] (2026-11-26T23:56:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9365d950b9a3] (2026-11-27T00:00:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dec0990d8b44] (2026-11-27T00:00:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree dec0990d8b44] (2026-11-27T00:01:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dec0990d8b44] (2026-11-27T00:01:49Z)
- (audit adversary) `fm audit run (findings deferred to T-7025)` → ok [tree dec0990d8b44] (2026-11-27T00:01:49Z)
- (audit operator) `fm audit run (findings deferred to T-7025)` → ok [tree dec0990d8b44] (2026-11-27T00:01:50Z)
- (audit maintainer) `fm audit run (findings deferred to T-7025)` → ok [tree dec0990d8b44] (2026-11-27T00:01:51Z)
- (ac 1) `python3 plugin/tests/run.py test_bus -k SameTaskLease` → exit 0 · Ran 34 tests in 4.5s (34 jobs, 16 at a time; slowest: SameTaskLease.test_a_closed_task_on_the_lane_names_no_task_for_its_open_successor 1s, SameTaskLease.test_a_session_of_another_task_is_refused_by_the_lane_tasks_lease 1s, SameTaskLease.test_a_return_whose_bus_lock_stays_busy_says_so_in_the_pilots_log 1s; cpu 21.3 s) / OK [ran] [tree cc41030e0b5f] [world c30dcdb9a4] (2026-11-27T00:27:04Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k ReturnReleasesLeases` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 16 at a time; slowest: ReturnReleasesLeases 1s; cpu 2.3 s) / OK [ran] [tree cc41030e0b5f] [world c30dcdb9a4] (2026-11-27T00:27:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f2dffaec9)` → as recorded before the merge, after lane tip f2dffaec9 [tree cc41030e0b5f] (2026-11-27T00:27:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f2dffaec9)` → as recorded before the merge, after lane tip f2dffaec9 [tree cc41030e0b5f] (2026-11-27T00:27:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f2dffaec9)` → as recorded before the merge, after lane tip f2dffaec9 [tree cc41030e0b5f] (2026-11-27T00:27:04Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f2dffaec9)` → as recorded before the merge, after lane tip f2dffaec9 [tree cc41030e0b5f] (2026-11-27T00:27:04Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f2dffaec9)` → as recorded before the merge, after lane tip f2dffaec9 [tree cc41030e0b5f] (2026-11-27T00:27:04Z)
## Log
- 2026-11-23T07:09:02Z created
- 2026-11-25T07:45:02Z recurrence 4 (2026-11-25 07:44): T-5716's pilot fix session refused train.py::accept held by T-5716's returned builder; lead force-dropped
- 2026-11-25T07:49:59Z set priority=urgent
- 2026-11-25T07:49:59Z 2026-11-25 07:40-07:50: 4 pilot fix rounds (T-6158, T-5716, T-6237, T-5960) refused edits by their own task's leases; 2 wrote ANDONs and ended partial. Urgent: launch the moment T-6158 lands
- 2026-11-25T07:55:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6238.builder.md
- 2026-11-25T07:55:54Z focused
- 2026-11-25T07:55:54Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T08:03:36Z lane pilot: tip moved during review (lane was at 0ac7ee0070b5, now 85c611a2c1de); nothing accepted, rerun the pilot
- 2026-11-25T08:37:18Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T08:37:46Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad2259bf8357d9fa0 removed, work kept on worktree-agent-ad2259bf8357d9fa0 (forced: pilot fix round blocked by its own previous fix session's leases (the bug this lane fixes))
- 2026-11-25T08:37:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6238.builder.md
- 2026-11-25T08:38:03Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a4bdabca73335f61b: its start point is now this checkout's (was 6d43406ce); work done in the other is not in this diff
- 2026-11-25T08:38:03Z focused
- 2026-11-25T08:41:16Z tried: `python3 plugin/tests/run.py test_bus -k SameTaskLease` ×3 on step 1, failing the same way
- 2026-11-25T08:41:34Z tried: `python3 plugin/tests/run.py test_bus -k SameTaskLease` ×4 on step 1, failing the same way
- 2026-11-25T08:48:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T09:02:02Z lane pilot: changes needed: intent, adversary, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T09:02:21Z steer: final round. Rule (decided): return drops only tags scope/edit/lane; a take survives. Fix the MEDIUMs: test_builder_mark test asserting drop of an untagged main lease must match the rule; a person's take must not be re-tagged edit by after_edit (keep the stronger tag); _own_task uses core.headless_lane() (validated, pinned) not raw FOREMAN_PILOT_LANE, and memoizes its brief read per process; a lane builder's lease take is tagged lane (test it); after_edit with no active brief takes no lease (or resolves the task from the lane path); CHANGELOG Unreleased T-6238 line; docs/map and _claim docstrings match. LOWs: fix if one line, else list them in the report as not done
- 2026-11-25T09:02:22Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a4bdabca73335f61b removed, work kept on worktree-agent-a4bdabca73335f61b (forced: builder returned; pilot ended changes_asked and holds nothing)
- 2026-11-25T09:02:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6238.builder.md
- 2026-11-25T09:02:36Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a8d7cabf970ce0eb2: its start point is now this checkout's (was ecd01c9b6); work done in the other is not in this diff
- 2026-11-25T09:02:36Z focused
- 2026-11-25T09:10:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-25T09:20:49Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T09:49:27Z land: parked: conflicts with foreman/build: plugin/lib/sampo/bus.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-25T09:49:30Z focused
- 2026-11-25T12:59:52Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-25T12:59:54Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T14:34:56Z lane pilot: reviewed at 331ab5e43656, changes needed: waiting for the builder's next commit
- 2026-11-25T15:34:15Z steer: the interim leasefix loop (dropped any lease idle 6+ min with --force) took live builders' leases ~1049 times under the lead's session id; stopped 09:34. The real release must check that the holder session/process has ended, never idle time alone.
- 2026-11-25T19:34:43Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T21:12:43Z lane pilot: reviewed at e3dd5acd4613, changes needed: waiting for the builder's next commit
- 2026-11-25T23:28:25Z lane pilot: reviewed at b2f8c1218cf3, changes needed: waiting for the builder's next commit
- 2026-11-26T03:47:30Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-26T07:01:03Z lane pilot: reviewed at a9e8382949b0, changes needed: waiting for the builder's next commit
- 2026-11-26T22:48:55Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-26T22:49:20Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8d7cabf970ce0eb2 removed, work kept on worktree-agent-a8d7cabf970ce0eb2 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-26T22:49:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6238.builder.md
- 2026-11-26T22:49:49Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ae1a9e2137624668e: its start point is now this checkout's (was 78f2f5e64); work done in the other is not in this diff
- 2026-11-26T22:49:49Z focused
- 2026-11-26T22:49:54Z lane pilot: its builder has not returned
- 2026-11-26T22:49:55Z focused
- 2026-11-26T23:29:12Z lane pilot: tip moved during review (lane was at ec23d7ed0769, now ec23d7ed0769); nothing accepted, rerun the pilot
- 2026-11-26T23:35:10Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ae1a9e2137624668e removed, work kept on worktree-agent-ae1a9e2137624668e (forced: builder returned (SubagentStop notification); in-process builders share the lead pid, the T-6982 bug)
- 2026-11-26T23:35:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6238.builder.md
- 2026-11-26T23:36:36Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a99ef4afe6f1e2c0c: its start point is now this checkout's (was d3e8267c9); work done in the other is not in this diff
- 2026-11-26T23:36:36Z focused
- 2026-11-26T23:36:44Z focused
- 2026-11-27T00:00:43Z lane pilot: tip moved during review (lane was at 6f8f6fc73254, now f2dffaec9fea); nothing accepted, rerun the pilot
- 2026-11-27T00:26:45Z merged worktree-agent-a99ef4afe6f1e2c0c in merge train
- 2026-11-27T00:27:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T00:27:22Z done
- 2026-11-27T00:27:22Z land: close commit pending
- 2026-11-27T00:27:33Z committed 5641cceb1 (1 file)
- 2026-11-27T00:27:34Z land: close committed
- 2026-11-27T00:27:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a99ef4afe6f1e2c0c
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Lease check ignores task identity.** The symbol-lease check (likely in `plugin/lib/fmguard.py`, called from `fmhooks.py` on edit) denies a session when the holder is a different session ID, even if the holder's task matches the requester's task. The fix: if the lease's task equals the caller's ta…
- **Builder return doesn't release leases.** On `builder_returned` the leases are not released and wait out `LEASE_S` (20 min). The fix is to release every lease held by the returning builder's session in that handler, so the pilot fix session isn't blocked at all. Two separate defects could be at pl…
- **Narrow reading: only the pilot-fix path needs it.** The exemption applies only to pilot fix sessions (`lanepilot.py`), and the generic lease logic stays as is.
- **Stale-lease display only.** The denial message is wrong or misleading, but the underlying behaviour is intended. This is unlikely given the "blocked the first live fix round" wording.
Approaches:
- **Fix both at the source.** In the lease acquire/check function in `fmguard.py`, treat a same-task holder as non-conflicting (the pilot fix session takes over or shares the lease). In the `builder_returned` handler (`fmcore.py`/`fmhooks.py`), call the release for that session's leases. Add a regres…
- **Release only, no same-task rule.** Release on `builder_returned` and leave the cross-session check strict. This is smaller, but it doesn't cover a builder still running while the pilot fixes in the same lane.
- **Same-task rule only, as a lane-aware check.** Compare the lease's task to the session's task, using the session-to-task mapping the hooks already keep. This leaves release timing alone, so stale leases persist for other tasks until `LEASE_S` expires.
- **Transfer on return.** At `builder_returned`, reassign the builder's leases to the task's pilot or fix session instead of dropping them. This keeps the protection against other tasks but needs a defined owner for the transfer.
Failure modes:
- **Task lookup fails in the fix session.** If the fix session's task can't be resolved in the guard (e.g. it is only known by session ID, or the task field is absent in the hook payload), the same-task rule never matches and the denial persists. That would need a test with a real `cc257edc`-style pa…
- **Release hits other sessions' leases.** If release keys on task rather than session ID, returning builder A would drop leases held by a concurrent builder B on the same task, or leases a different task took over. That would reopen cross-session edit races.
- **Return event not delivered.** `builder_returned` may not fire on crash, kill or restart, so leases are still held until `LEASE_S`. A fix that relies only on release would miss these cases, and a same-task rule would still be needed.
- **Same-task exemption weakens true concurrency.** Two live builders on the same task would stop blocking each other on a symbol, and conflicting edits to `_clear_pycache` would silently land. The exemption needs a liveness or lane check, or it undoes the lease's purpose.
## Dissent
- [x] rival reading: **Lease check ignores task identity.** The symbol-lease check (likely in `plugin/lib/fmguard.py`, called from `fmhooks.py` on edit) denies a session when the holder is a different session ID, even if the holder's task matches the requester's task. The fix: if the lease's task equals the caller's ta… — answered: adopted: the chosen reading (same-task holder never conflicts, in bus.conflict, not fmguard)
- [x] rival reading: **Builder return doesn't release leases.** On `builder_returned` the leases are not released and wait out `LEASE_S` (20 min). The fix is to release every lease held by the returning builder's session in that handler, so the pilot fix session isn't blocked at all. Two separate defects could be at pl… — answered: adopted: release at builder_returned is step 3
- [x] rival reading: **Narrow reading: only the pilot-fix path needs it.** The exemption applies only to pilot fix sessions (`lanepilot.py`), and the generic lease logic stays as is. — answered: rejected: any session working the task's lane (a resumed builder, a headless builder) hits the same block; the rule is per task, not per pilot path
- [x] rival reading: **Stale-lease display only.** The denial message is wrong or misleading, but the underlying behaviour is intended. This is unlikely given the "blocked the first live fix round" wording. — answered: rejected: five fix rounds were refused on 2026-11-25, the behaviour is the bug
- [x] rival approach: **Fix both at the source.** In the lease acquire/check function in `fmguard.py`, treat a same-task holder as non-conflicting (the pilot fix session takes over or shares the lease). In the `builder_returned` handler (`fmcore.py`/`fmhooks.py`), call the release for that session's leases. Add a regres… — answered: adopted: same as the chosen 1, located in bus.conflict and the hooks.py builder_returned stamp
- [x] rival approach: **Release only, no same-task rule.** Release on `builder_returned` and leave the cross-session check strict. This is smaller, but it doesn't cover a builder still running while the pilot fixes in the same lane. — answered: rejected: does not cover a resumed builder's fresh leases (option 2 in the plan)
- [x] rival approach: **Same-task rule only, as a lane-aware check.** Compare the lease's task to the session's task, using the session-to-task mapping the hooks already keep. This leaves release timing alone, so stale leases persist for other tasks until `LEASE_S` expires. — answered: rejected: stale leases of a returned builder still block other tasks for 20 min
- [x] rival approach: **Transfer on return.** At `builder_returned`, reassign the builder's leases to the task's pilot or fix session instead of dropping them. This keeps the protection against other tasks but needs a defined owner for the transfer. — answered: rejected: after return the lane has no editor to hand them to until a fix starts; dropping is simpler and the fix session re-takes on its first edit
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- T-6229 [FIX S, done, 2 steps] Pilot fix rounds can never edit a lane under ~/.claude: fix_rules denies Edit/Write on… — lesson: A deny rule must cover what it names: wid…
- T-5519 [FIX S, done, 3 steps] FIX: a builder's whole-module lease (lanes.py::*, cli.py::*) blocks every other builder… — lesson: A guard against module-wide claims belon…
- decision 2026-11-25: [confidence: 85%] After the 2026-11-25 reset two copies of conversation e43fecc5 run: the reset-started one in tmux sampo (pid 2440935, driving the …
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: A pilot fix session is no longer refused by its own task's leases, and a builder's return drops every lease of its task (T-6238).
TITLE: Pilot fix sessions and returned builders' leases (T-6238)
LESSON: A lease rule that exempts one session needs the rule's scope written down, and a retry at a lock must log its final loss.
NUMBERS: none: a lease-rule fix checked by its tests (test_bus 67 of 67, test_builder_mark 8 of 8, ReturnReleasesLeases 2 of 2).
DOCS: docs/map/files-lib-1.md (fmbus line)
LENSES: cost: one extra load_briefs per conflict call under a pilot env x per edit x ~100 agents, not measured; error: a LockTimeout at return is retried once, then logged, and the leases stand until they lapse (fails closed); races: brief reads sit outside the lock and release sits inside it with a wait, no late capture found; test: test_a_returned_builder_drops_every_lease_of_its_task (fails under the old by="scope" narrowing, because the edit-tagged lease survives); input: the pilot lane path comes from the launcher env, the edited path is normalized, and no outside text is parsed.
## Measurements
none: a lease-rule fix checked by its tests (test_bus 67 of 67, test_builder_mark 8 of 8, ReturnReleasesLeases 2 of 2).
## Lessons
- A lease rule that exempts one session needs the rule's scope written down, and a retry at a lock must log its final loss.
## Files touched
- plugin/tests/test_bus.py
- plugin/tests/test_hooks.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/hooks.py
- ANDON.md
- docs/map/files-lib-1.md
- plugin/tests/test_builder_mark.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/pilotsig.py
- docs/map/ops-1.md
- plugin/tests/test_localruns.py
- plugin/lib/sampo/serve.py
- .fm-scratch/strip.json
