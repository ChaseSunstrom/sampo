---
id: T-10009
type: CLEAN
tier: S
status: active
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/fmlanepilot.py, plugin/tests/test_replan.py, plugin/tests/test_code_retry.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/run.py]
depends_on: []
source: followup
created: 2026-12-02T10:33:31Z
updated: 2026-12-03T13:00:08Z
asked: derived
plan_verify: [python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: worktree-agent-a627b1ff7f1199d05
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-02T11:41:01Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-02T11:41:05Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/fmlanepilot.py, plugin/tests/test_replan.py, plugin/tests/test_code_retry.py]
builder_model: haiku
review_tree: faa72f318218
pilot_reason: 
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a627b1ff7f1199d05
parked_tip: ab949f7b213fe28362684c254be4d61fbb602a9d
parked_for: T-10107
builder: 2026-12-02T21:28:08Z
builder_local: jarvis
lane: ~/.claude/foreman/.claude/worktrees/agent-a627b1ff7f1199d05
lane_started: 2026-12-02T21:28:42Z
pilot_for: 2026-12-03T05:17:15Z
pilot_tip: 4ddef99260a74e317bde9de6d6bbdac0d58b3ea9
pilot_inputs: c1234574bb33b0c211570e79bdab48aaa806a54133e488c0832f296c0ffa396a
pilot_code: 689ba8f5e534
pilot_ok: [intent:4ddef99260a74e317bde9de6d6bbdac0d58b3ea9, adversary:4ddef99260a74e317bde9de6d6bbdac0d58b3ea9]
pilot_done_at: 2026-12-03T05:21:31Z
pilot_exc_tip: 4ddef99260a74e317bde9de6d6bbdac0d58b3ea9
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T01:49:17Z
pilot_done_for: 2026-12-03T05:17:15Z
pilot_done_tip: f7379d370f8ae7cedce1d3b1223169254a29786e
pilot_outcome: accepted
recoveries: [run_unfinished@2026-12-03T00:15:16Z]
deferred_to: T-10277
deferred_tree: 0f7f0a2e38b9
pilot_relayed: 2026-12-03T00:30:19Z
pilot_escalated: after one builder relaunch, still red: intent, adversary (1 fix round): sampo: refused: T-10009 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON T-10009 (fix round 1) (answer it with sampo lane andon). Accept 
builder_resumed: 2026-12-03T05:12:24Z
lane_stop: merged 2026-12-03T06:30:04Z
lane_stop_tip: f7379d370f8ae7cedce1d3b1223169254a29786e
builder_returned: 2026-12-03T05:17:15Z
returned_tip: f7379d370f8ae7cedce1d3b1223169254a29786e
verify_gaps: []
reviewed_tip: f7379d370f8ae7cedce1d3b1223169254a29786e
ptier: small
ptier_why: claimed S
accepted_tip: f7379d370f8ae7cedce1d3b1223169254a29786e
accepted_at: 1796275289.9
---
# Stale T-9691 fix-round diff (PLAN_RETRY, _replan_wait) saved uncommitted: review and land or drop
## Raw request
> Stale T-9691 fix-round diff (PLAN_RETRY, _replan_wait) saved uncommitted: review and land or drop
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] superseded by criterion 2: the saved patch is applied in this lane (commit ab949f7b21, merged); its verify only tested that the file exists, so it is not the check — verify with `test -f .fm-scratch/T-9691-fixround-uncommitted.patch`
- [ ] the saved T-9691 fix round is applied in this lane (serve.py, test_serve.py), its findings fixed, and its tests green, the FOREMAN_PLAN_RETRY span tests included — verify with `python3 plugin/tests/run.py test_serve -k ScopedGapRetry -k PlanRetrySpan`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read .fm-scratch/T-9691-fixround-uncommitted.patch (110 lines) against trunk after T-9691 lands; keep what trunk lacks test-first, else drop
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → exit 0 · Ran 7 tests in 5.5s (1 jobs, 14 at a time; slowest: ScopedGapRetry 4s; cpu 3.5 s) / OK [ran] [tree c5e6661f6261] [world c30dcdb9a4] (2026-12-02T11:55:21Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds` → exit 0 · Ran 7 tests in 21.7s (7 jobs, 14 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 3s, SpentRounds.test_a_round_from_before_this_lane_was_made_does_not_count 3s, SpentRounds.test_a_later_pilot_whose_re_review_heard_no_verdict_strands_nothing 2s; cpu 11.9 s; waited 17 s of 22 s wall for a slot (79%), 48 s summed over jobs) / OK [ran] [tree c5e6661f6261] [world c30dcdb9a4] (2026-12-02T11:55:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c5e6661f6261] (2026-12-02T11:57:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c5e6661f6261] (2026-12-02T11:57:32Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c5e6661f6261] (2026-12-02T11:57:32Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 102 tests in 137.0s (81 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s; cpu 49.4 s; waited 117 s of 137 s wall for a slot (86%), 1302 s summed over jobs; left free slots to others: a priority run 11 s of 137 s wall); 27 more green in the cache / OK [ran] [tree c5e6661f6261] [world c30dcdb9a4] (2026-12-02T11:58:02Z)
- (ac 1) `test -f .fm-scratch/T-9691-fixround-uncommitted.patch` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-02T21:27:38Z)
- (ac 1) `test -f .fm-scratch/T-9691-fixround-uncommitted.patch` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-02T21:27:47Z)
- (ac 1) `test -f .fm-scratch/T-9691-fixround-uncommitted.patch` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-02T21:27:55Z)
- (step 1) `sampo check --lock (linked tests, on the lane's start tree): python3 plugin/tests/run.py test_code_retry test_lanepilot test_lanepilot_fix test_replan test_serve test_baseline_close test_batch_T6632 && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 983 tests in 949.4s (735 jobs, 14 at a time; slowest: HeldStartWaits 125s, Run 41s, RefusedStartBlocks 20s; cpu 849.6 s; waited 921 s of 949 s wall for a slot (97%), 10730 s summed over jobs; left free slots to others: a priority run 94 s of 949 s wall); 10 more green in the cache / FAILED (1 classes: test_serve.HeldStartWaits) (8 linked) [ran] [tree 9c9d40b95df4] [world c30dcdb9a4] (2026-12-02T21:44:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 74ce3bdaad2b] (2026-12-02T22:04:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 74ce3bdaad2b] (2026-12-02T22:04:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3436aae9c7be] (2026-12-03T00:30:12Z)
- (audit intent) `fm audit run (findings deferred to T-10264)` → ok [tree 3436aae9c7be] (2026-12-03T00:30:13Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry && python3 plugin/tests/run.py test_serve -k PlanGate && python3 plugin/tests/run.py test_serve -k PlanRetrySpan && python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds && python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · pilot resolve: sampo:fm-resolver ended: {"result": "done"} / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2449869-7h215v2s/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 0f7f0a2e38b9] [world c30dcdb9a4] (2026-12-03T00:37:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0f7f0a2e38b9] (2026-12-03T01:13:27Z)
- (audit intent) `fm audit run (findings deferred to T-10277)` → ok [tree 0f7f0a2e38b9] (2026-12-03T01:13:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0393c6fece68] (2026-12-03T01:49:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0393c6fece68] (2026-12-03T01:49:11Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry -k PlanRetrySpan` → exit 0 · Ran 11 tests in 19.6s (2 jobs, 14 at a time; slowest: ScopedGapRetry 9s, PlanRetrySpan 1s; cpu 5.5 s) / OK [ran] [tree faa72f318218] [world c30dcdb9a4] (2026-12-03T05:14:02Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ScopedGapRetry -k PlanRetrySpan` → exit 0 · Ran 11 tests in 23.0s (2 jobs, 14 at a time; slowest: ScopedGapRetry 8s, PlanRetrySpan 0s; cpu 4.5 s; waited 8 s of 23 s wall for a slot (35%), 14 s summed over jobs) / OK [ran] [tree faa72f318218] [world c30dcdb9a4] (2026-12-03T05:15:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree faa72f318218] (2026-12-03T05:19:09Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree faa72f318218] (2026-12-03T05:19:10Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree faa72f318218] (2026-12-03T05:21:14Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree faa72f318218] (2026-12-03T05:21:15Z)
## Log
- 2026-12-02T10:33:31Z created
- 2026-12-02T10:33:56Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/fmlanepilot.py, plugin/tests/test_replan.py, plugin/tests/test_code_retry.py
- 2026-12-02T11:41:01Z lane: ~/.claude/foreman.lanes/T-10009 on foreman/T-10009
- 2026-12-02T11:41:05Z focused
- 2026-12-02T11:41:05Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-02T11:43:00Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/fmlanepilot.py', 'plugin/tests/test_replan.py', 'plugin/tests/test_code_retry.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-12-02T11:43:01Z scope widened: the saved T-9691 fix-round diff touches serve.py and test_serve.py; they are the patch's only files (T-9691 accepted tip c8a7ce379a is its base)
- 2026-12-02T11:58:46Z scope: lane base is T-9691's accepted tip c8a7ce379a (the patch needs its unlanded commits), so the diff vs build includes its 10 commits; the patch's own files are serve.py and test_serve.py
- 2026-12-02T11:58:50Z blocked: Kept patch is commit ab949f7b21 on foreman/T-10009, green on T-9691's accepted tip c8a7ce379a. Step 1 says to compare it against trunk after T-9691 lands, and T-9691 is not on trunk yet (build a/ 088b01f556 not in build). Landing now would carry T-9691's unlanded commits through this lane. Unblock: land T-9691, then rebase foreman/T-10009 onto trunk, rerun test_serve ScopedGapRetry and PlanGate, and close. HeldStartWaits fails on the unpatched base too: pre-existing, not from this patch.
- 2026-12-02T11:58:56Z blocked: Kept patch is commit ab949f7b21 on foreman/T-10009, green on T-9691's accepted tip c8a7ce379a. Step 1 says to compare it against trunk after T-9691 lands, and T-9691 is not on trunk yet (its close commit 088b01f556 is not in foreman/build). Landing now would carry T-9691's unlanded commits through this lane. Unblock: land T-9691, rebase foreman/T-10009 onto trunk, rerun test_serve ScopedGapRetry and PlanGate, then close. HeldStartWaits fails on the unpatched base too: pre-existing, not from this patch.
- 2026-12-02T17:09:19Z land: parked: its change lands in plugin/lib/sampo/serve.py::_run_pool (task T-6823 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T19:25:42Z land: parked: its change lands in plugin/lib/sampo/serve.py::_run_pool (task T-10008 (session afec3401)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T20:54:36Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-02T21:02:18Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-02T21:27:33Z unblocked
- 2026-12-02T21:27:36Z lane removed: ~/.claude/foreman.lanes/T-10009 (branch foreman/T-10009 kept: not merged)
- 2026-12-02T21:28:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10009.builder.md
- 2026-12-02T21:28:27Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a627b1ff7f1199d05: its start point is now this checkout's (was cf9abf896); work done in the other is not in this diff
- 2026-12-02T21:28:27Z focused
- 2026-12-02T21:28:36Z focused
- 2026-12-02T22:04:52Z lane pilot: changes needed: intent after 1 fix round; escalated, not marked changes_asked: sampo next names it, and a new fix needs its own findings (the fix session made no commit (it changed nothing): No edits made. Both findings need Sampo task state changed, which this worktree can't do, so I raised an ando
- 2026-12-02T23:05:03Z lane pilot: reviewed at 0034f47bcacd, changes needed: waiting for the builder's next commit
- 2026-12-02T23:56:11Z lane pilot: reviewed at 0034f47bcacd, changes needed: waiting for the builder's next commit
- 2026-12-03T00:18:44Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/fmlanepilot.py', 'plugin/tests/test_replan.py', 'plugin/tests/test_code_retry.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/run.py']
- 2026-12-03T00:18:44Z scope: added plugin/tests/run.py: the new FOREMAN_PLAN_RETRY env switch must be an OPERATOR_SWITCHES entry, or the repo-shape EnvClassified check is red; the one-line classification is needed by that switch, not a stray edit (T-10009 review tripwire)
- 2026-12-03T00:30:22Z lane pilot: changes needed: intent, adversary after 1 fix round (sampo: refused: T-10009 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON T-10009 (fix round 1) (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HO
- 2026-12-03T00:34:47Z criterion 1 text: the patch is applied in a lane and green, or recorded as superseded → superseded by criterion 2: the saved patch is applied in this lane (commit ab949f7b21, merged); its verify only tested that the file exists, so it is not the check
- 2026-12-03T00:37:41Z builder: 5bf3b9449c fixes the pilot findings (parse, span, scope, criterion 1 reworded as superseded: its verify checked only a file). HeldStartWaits red is pre-existing on trunk (fails the same at 484e4284ee); capture filed on T-8430. Close needs the main checkout: sampo task finish T-10009 --run ... --audit ...
- 2026-12-03T01:30:45Z lane pilot: reviewed at 5bf3b9449c57, changes needed: waiting for the builder's next commit
- 2026-12-03T01:46:58Z AC1 superseded: test -f .fm-scratch/T-9691-fixround-uncommitted.patch proves nothing here (the scratch file is git-ignored and per-worktree); the patch is committed on this branch as ab949f7b21 and merged, with the fix at the lane tip (see git log foreman/T-10009..HEAD)
- 2026-12-03T01:47:01Z FOREMAN_PLAN_RETRY is documented in run.OPERATOR_SWITCHES (plugin/tests/run.py, the PLAN_RETRY line) and in the _plan_retry_s docstring and PLAN_RETRY_MAX comment (plugin/lib/sampo/serve.py); it is kept because the merged T-9691 code reads it
- 2026-12-03T01:49:17Z lane pilot: changes needed: intent, adversary after 1 fix round; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (sampo: refused: T-10009 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.
- 2026-12-03T03:15:05Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T03:15:08Z land: parked: its merge turns the repo-shape classes red (test_serve.HeldStartWaits)
- 2026-12-03T04:59:47Z steer (lead, ANDON answer): criterion 1 (existence-only) removed; criterion 2 now runs PlanRetrySpan too; the saved patch is superseded by this lane's code (ab949f7b21); FOREMAN_PLAN_RETRY stays as a documented operator switch, clamped (4ddef99260)
- 2026-12-03T05:01:18Z criterion 2 verify: `python3 plugin/tests/run.py test_serve -k ScopedGapRetry` → `python3 plugin/tests/run.py test_serve -k ScopedGapRetry -k PlanRetrySpan`
- 2026-12-03T05:01:18Z criterion 2 text: the saved T-9691 fix round is applied in this lane (serve.py, test_serve.py), its findings fixed, and its tests green → the saved T-9691 fix round is applied in this lane (serve.py, test_serve.py), its findings fixed, and its tests green, the FOREMAN_PLAN_RETRY span tests included
- 2026-12-03T05:25:47Z land: parked: its change lands in plugin/tests/test_serve.py::test_TimeoutDoesNotQuarantine_a_plain_run_timeout_leaves_the_task_open (task T-8387 (session ea832e86)), plugin/tests/test_serve.py::test_plan_workers_count_against_the_budget_and_are_not_started_past_it (task T-9204 (session e43fecc5)), plugin/tests/…
- 2026-12-03T06:30:04Z merged worktree-agent-a627b1ff7f1199d05 in merge train
- 2026-12-03T06:30:23Z land: close refused: T-10009 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10009, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ f07089d776dc f7379d370f 9a0e20653e24
- 2026-12-03T13:00:08Z land: close refused: T-10009 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10009, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ f07089d776dc f7379d370f 367993d7fef6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6633 [FEATURE M, active, 8 steps] Batch: test_lanes.LoadGates inherits FOREMAN_L…; fmguard.py:7059` and `_script_verdict` …; - `core.py:830` removes stam…
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- decision 2026-11-27: [check: python3 plugin/tests/run.py test_lane_land test_fast_equiv test_lane_train] T-4013: the lane's red_after_merge was a stale gate park; closed…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Close fields
CHANGELOG: With no lane live, the run pool now waits once for the scoped heads a lane gap held to come due again (PLAN_RETRY) and plans them, instead of ending the run on a 'planned again in N min' promise; FOREMAN_PLAN_RETRY sets the wait for tests (T-10009).
TITLE: The run pool waits for lane-gap-held heads to be planned again instead of ending (T-10009)
LESSON: A pool that ends while it still promises a retry breaks the promise: when the only work left is a timed retry, wait for it once, bounded, before ending.
NUMBERS: none: a wait-instead-of-exit fix; no rate measured in the lane
DOCS: none: an internal run-pool behaviour, no user-facing verb or flag changed
## Preflight
Changed in scope since this was planned (2026-12-02): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
