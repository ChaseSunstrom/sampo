---
id: T-8364
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/landlock.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_landlock.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:46Z
updated: 2026-12-01T06:05:34Z
asked: derived
batch: [T-6971, T-7716]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k BuilderChecklist, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
base: 968cb0bc57565f1b0be480fd864299d6b548bb80
base_tree: a75771d4d4a339bc7dd10267ac54d5142b535507
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T11:57:40Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/landlock.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_landlock.py]
builder_model: sonnet
review_tree: a23bd58d31a7
changes_asked: a9c5c9678d46d420e
changes_asked_at: 2026-11-30T21:31:49Z
changes_asked_tree: 2b4648d0c4af
recoveries: [run_unfinished@2026-11-30T12:57:46Z, run_unfinished@2026-11-30T16:40:02Z, run_unfinished@2026-11-30T21:21:43Z]
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
verified: strong
pilot_for: 2026-11-30T22:24:04Z
pilot_reason: 
pilot_done_at: 2026-12-01T02:26:41Z
pilot_exc_tip: bedbc3fd9f72dcc66f32b8a5ca078798a9dfeb0e
pilot_exc_tries: 2
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T22:31:47Z
builder_returned: 2026-11-30T22:24:04Z
returned_tip: e022927c92f8723cda143c9a591c8a910e41e2a5
deferred_to: T-9197
deferred_tree: a23bd58d31a7
reviewed_tip: 7eecb35d173d95023acb1821caea25daabb00a1a
accepted_tip: 7eecb35d173d95023acb1821caea25daabb00a1a
accepted_at: 1796092000.1
lane_stop: merged 2026-12-01T04:07:31Z
lane_stop_tip: 7b953d6dd2acd5c64d018f2a8a2d09be60283271
pilot_started: 1796077925
resolves: [merge_conflict@2026-11-30T22:32:06Z, merge_conflict@2026-11-30T22:34:11Z]
resolve_causes: [sensitive-file, unmerged]
resolve_shape: same-line
resolve_sides: plugin/tests/test_lanes.py (main L4886-4911, L6162-6180, L11926-11934 +1 more; lane L13326-13529); plugin/tests/test_train.py (main L66-123, L1606-1635, L2139-2149 +2 more; lane L2827)
resolve_reported: cap
resume_why: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: tip moved during review (lane was at e022927c92f8, now 7b953d6dd2ac); nothing accepted, rerun the pilot; conflict shape: same-line
pilot_outcome: accepted
pilot_done_for: 2026-11-30T22:24:04Z
pilot_done_tip: 7eecb35d173d95023acb1821caea25daabb00a1a
---
# Batch: An andon when finished lanes sit at 'no…; Land holds lanes as 'not reviewed at th…
## Raw request
> T-6971: FEATURE: an andon when finished lanes sit at 'not reviewed at this tip' longer than one land cycle (count and oldest age per stall cause in sampo next and the pane), so a new pilot stall class shows up at 3 lanes, not 32
> T-7716: Land holds lanes as 'not reviewed at this tip' when the tip is only a merge of trunk over audited work: audits should carry across a trunk-merge tip
## Interpretation
Reading 1: do T-6971, T-7716 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8364. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6971: An andon when finished lanes sit at 'not reviewed at this tip' longer than one land… works — verify with `python3 plugin/tests/run.py test_lanes -k T6971`
- [x] T-7716: Land holds lanes as 'not reviewed at this tip' when the tip is only a merge of trunk… works — verify with `python3 plugin/tests/run.py test_lanes -k T7716`
## Non-goals
## Approach (options → choice → why)
1. use what exists: count stalled lanes and their oldest age in the existing andon output of sampo next and the pane, grouped by stall cause; fails if: the pane does not render the andon, so the signal stays hidden. 2. do less: add the count to the log only; likely outcome: a new stall class is logged but not surfaced. 3. carry audits across a trunk-merge tip by comparing the diff with trunk-merge hunks removed; fails if: a merge hides real unaudited edits. Choice 1 (60%): surfacing through the existing andon meets the brief directly, and the merge fix is limited to diffs that are only a trunk merge.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] T-6971: An andon when finished lanes sit at 'not reviewed at this tip' longer than one land…
2. [x] T-7716: Land holds lanes as 'not reviewed at this tip' when the tip is only a merge of trunk…
## Resume here
<!-- auto -->
- 2026-11-30T12:45:33Z steps 2/2 done
- git: foreman/T-8364; 4 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py
- touched since last checkpoint: ~/.cache/t8364/measure_stalls.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_train.py
- ruled out: the 6 base reds (fail with lanes.py reverted).
## Docs impact
none: the internal land hold and the next_for andon line are named in no user docs; CHANGELOG.md is the only doc touched.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 7 tests in 5.5s (1 jobs, 16 at a time; slowest: T6971HeldStallsAndon 4s; cpu 3.7 s) / OK [ran] [tree 1620dd101b82] [world c30dcdb9a4] (2026-11-30T12:11:16Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 16 at a time; slowest: T7716TrunkMergeTipCarriesReview 2s; cpu 3.0 s) / OK [ran] [tree 1620dd101b82] [world c30dcdb9a4] (2026-11-30T12:11:23Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 7 tests in 4.6s (1 jobs, 16 at a time; slowest: T6971HeldStallsAndon 3s; cpu 3.4 s) / OK [ran] [tree cd5073afa519] [world c30dcdb9a4] (2026-11-30T12:24:22Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 16 at a time; slowest: T7716TrunkMergeTipCarriesReview 2s; cpu 2.9 s) / OK [ran] [tree cd5073afa519] [world c30dcdb9a4] (2026-11-30T12:24:27Z)
- (audit intent) `one sampo:fm-reviewer pass on the review brief (pre-fix tree)` → no findings: T-7716 carry met for the tested cases; T-6971 and T-7716 criteria covered [tree 2b4648d0c4af] (2026-11-30T12:35:12Z)
- (audit edge) `one sampo:fm-reviewer pass on the review brief (pre-fix tree)` → no findings: empty tip, no land, unreadable lane and missing git fail closed or skip [tree 2b4648d0c4af] (2026-11-30T12:35:13Z)
- (audit adversary) `one sampo:fm-reviewer pass; 2 findings fixed with regression tests (pilot ask on merge tip; mode-only merge change)` → fixed: test_a_pilot_changes_ask_on_the_merge_tip_holds_it_though_the_parent_is_reviewed, test_a_mode_only_change_in_the_merge_is_a_hand_edit_not_carried [tree 2b4648d0c4af] (2026-11-30T12:35:13Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 7 tests in 4.4s (1 jobs, 16 at a time; slowest: T6971HeldStallsAndon 3s; cpu 3.5 s) / OK [ran] [tree 2b4648d0c4af] [world c30dcdb9a4] (2026-11-30T12:46:32Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 7 tests in 4.9s (1 jobs, 16 at a time; slowest: T7716TrunkMergeTipCarriesReview 3s; cpu 3.7 s) / OK [ran] [tree 2b4648d0c4af] [world c30dcdb9a4] (2026-11-30T12:46:38Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 7 tests in 14.0s (1 jobs, 16 at a time; slowest: T6971HeldStallsAndon 6s; cpu 3.9 s) / OK [ran] [tree 2b4648d0c4af] [world c30dcdb9a4] (2026-11-30T21:26:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 7 tests in 11.9s (1 jobs, 16 at a time; slowest: T7716TrunkMergeTipCarriesReview 5s; cpu 3.9 s) / OK [ran] [tree 2b4648d0c4af] [world c30dcdb9a4] (2026-11-30T21:27:26Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 8 tests in 9.4s (1 jobs, 16 at a time; slowest: T6971HeldStallsAndon 6s; cpu 4.2 s) / OK [ran] [tree 788e3074a3a6] [world c30dcdb9a4] (2026-11-30T21:48:30Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 9 tests in 10.1s (1 jobs, 16 at a time; slowest: T7716TrunkMergeTipCarriesReview 6s; cpu 4.6 s) / OK [ran] [tree 788e3074a3a6] [world c30dcdb9a4] (2026-11-30T21:48:42Z)
- (audit intent) `fm-reviewer pass on the diff; andon gate moved to max(tip commit, builder_returned)` → fixed: test_a_lane_that_finished_after_the_newest_land_waits_its_turn [tree 788e3074a3a6] (2026-11-30T21:48:56Z)
- (audit adversary) `fm-reviewer pass: bare trunk-name anchor and unchecked diff exit in the merge carry` → fixed: anchor = main checkout HEAD; failed diff fails closed; red-first tests [tree 788e3074a3a6] (2026-11-30T21:48:56Z)
- (audit edge) `fm-reviewer pass: hand-edit test bypassed the content check; slow git on next path` → fixed: edit amended into the merge; timeout captured [tree 788e3074a3a6] (2026-11-30T21:48:59Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T21:48:30Z [ran] [tree 788e3074a3a6] [world c30dcdb9a4] (2026-11-30T21:49:52Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T21:48:42Z [ran] [tree 788e3074a3a6] [world c30dcdb9a4] (2026-11-30T21:49:52Z)
- (audit edge) `one fm-reviewer pass (intent, adversary, edge) on the diff; its 4 findings fixed red-first (main-checkout trunk anchor, failed diff fails closed, hand edit amended into the merge, andon gated on max(tip commit, builder_returned)); the 120 s git timeout filed as T-9086; test_lane_land, EveryPathToTrunkIsReviewed and test_lanepilot_trigger green` → a hand edit amended into the trunk merge is held; a failed diff holds; a lane returned after the land is not an andon [tree 788e3074a3a6] (2026-11-30T21:49:52Z)
- (audit adversary) `one fm-reviewer pass (intent, adversary, edge) on the diff; its 4 findings fixed red-first (main-checkout trunk anchor, failed diff fails closed, hand edit amended into the merge, andon gated on max(tip commit, builder_returned)); the 120 s git timeout filed as T-9086; test_lane_land, EveryPathToTrunkIsReviewed and test_lanepilot_trigger green` → a lane-written master/trunk ref no longer vouches for a merged commit [tree 788e3074a3a6] (2026-11-30T21:49:52Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 75cd8ecdd9bb] (2026-11-30T21:58:29Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 8 tests in 26.5s (1 jobs, 16 at a time; slowest: T6971HeldStallsAndon 5s; cpu 4.2 s; waited 19 s of 26 s wall for a slot (73%), 19 s summed over jobs) / OK [ran] [tree 75cd8ecdd9bb7d36010f6854c2c4961a373ea7b9] [world c30dcdb9a4] (2026-11-30T22:25:08Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 9 tests in 26.5s (1 jobs, 16 at a time; slowest: T7716TrunkMergeTipCarriesReview 5s; cpu 4.8 s; waited 19 s of 26 s wall for a slot (72%), 19 s summed over jobs) / OK [ran] [tree 75cd8ecdd9bb7d36010f6854c2c4961a373ea7b9] [world c30dcdb9a4] (2026-11-30T22:25:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 8 tests in 34.3s (1 jobs, 16 at a time; slowest: T6971HeldStallsAndon 24s; cpu 4.3 s; waited 5 s of 34 s wall for a slot (15%), 5 s summed over jobs) / OK [ran] [tree 75cd8ecdd9bb7d36010f6854c2c4961a373ea7b9] [world c30dcdb9a4] (2026-11-30T22:26:47Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 9 tests in 84.7s (1 jobs, 16 at a time; slowest: T7716TrunkMergeTipCarriesReview 62s; cpu 5.0 s) / OK [ran] [tree 75cd8ecdd9bb7d36010f6854c2c4961a373ea7b9] [world c30dcdb9a4] (2026-11-30T22:26:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 75cd8ecdd9bb] (2026-11-30T22:29:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f504251bdf4] (2026-11-30T22:31:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6f504251bdf4] (2026-11-30T22:31:40Z)
- (audit intent) `fm audit run (findings deferred to T-9112)` → ok [tree 6f504251bdf4] (2026-11-30T22:31:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 75cd8ecdd9bb] (2026-11-30T22:31:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 8 tests in 46.9s (1 jobs, 14 at a time; slowest: T6971HeldStallsAndon 35s; cpu 4.4 s) / OK [ran] [tree d9325c66b32bd6881683d5da85473a42aea5eb45] [world c30dcdb9a4] (2026-12-01T00:13:46Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 9 tests in 54.1s (1 jobs, 14 at a time; slowest: T7716TrunkMergeTipCarriesReview 25s; cpu 5.0 s; waited 20 s of 54 s wall for a slot (37%), 20 s summed over jobs) / OK [ran] [tree d9325c66b32bd6881683d5da85473a42aea5eb45] [world c30dcdb9a4] (2026-12-01T00:13:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d9325c66b32b] (2026-12-01T00:17:43Z)
- (audit intent) `fm audit run (findings deferred to T-9149)` → ok [tree d9325c66b32b] (2026-12-01T00:17:43Z)
- (audit edge) `fm audit run (findings deferred to T-9149)` → ok [tree d9325c66b32b] (2026-12-01T00:17:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k T6971` → exit 0 · Ran 8 tests in 22.8s (8 jobs, 14 at a time; slowest: T6971HeldStallsAndon.test_lanes_count_per_cause_and_keep_the_oldest_age 2s, T6971HeldStallsAndon.test_sampo_next_leads_with_the_andon_for_a_stall_past_a_land 2s, T6971HeldStallsAndon.test_only_the_lanes_read_as_done_are_asked 2s; cpu 11.9 s; waited 8 s of 23 s wall for a slot (34%), 33 s summed over jobs) / OK [ran] [tree a23bd58d31a756f33068dcd9d26db11aed728d31] [world c30dcdb9a4] (2026-12-01T02:21:55Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k T7716` → exit 0 · Ran 10 tests in 22.2s (10 jobs, 14 at a time; slowest: T7716TrunkMergeTipCarriesReview.test_a_clean_trunk_merge_over_audited_work_carries_the_review 6s, T7716TrunkMergeTipCarriesReview.test_a_hand_edit_in_the_trunk_merge_is_held 5s, T7716TrunkMergeTipCarriesReview.test_a_commit_a_lane_names_trunk_is_not_trunk 5s; cpu 7.5 s; waited 14 s of 22 s wall for a slot (63%), 76 s summed over jobs) / OK [ran] [tree a23bd58d31a756f33068dcd9d26db11aed728d31] [world c30dcdb9a4] (2026-12-01T02:21:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a23bd58d31a7] (2026-12-01T02:26:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a23bd58d31a7] (2026-12-01T02:26:33Z)
- (audit intent) `fm audit run (findings deferred to T-9197)` → ok [tree a23bd58d31a7] (2026-12-01T02:26:33Z)
- (audit intent) `fresh review by hand of the merged diff (e022927c92 and its review fix 7b953d6dd2: lanes.py, core.py, test_lanes.py, test_train.py): the held_stalls andon, the _reviewed_why and _trunk_merge_parent carry, and the review fixes; the audits recorded on the lane tip (intent, adversary, edge) are ok` → the andon counts held lanes per cause past one land and the carry applies only to clean trunk merges, as both criteria state: met [tree 63f13495e8fc] (2026-12-01T05:10:43Z)
- (audit adversary) `fresh review by hand of the merged diff (e022927c92 and its review fix 7b953d6dd2: lanes.py, core.py, test_lanes.py, test_train.py): the held_stalls andon, the _reviewed_why and _trunk_merge_parent carry, and the review fixes; the audits recorded on the lane tip (intent, adversary, edge) are ok` → a hand change in the merge is held (diff --quiet on the merge's own names), the trunk anchor is the main checkout HEAD, a failed diff carries nothing: no hole found [tree 63f13495e8fc] (2026-12-01T05:10:43Z)
- (audit edge) `fresh review by hand of the merged diff (e022927c92 and its review fix 7b953d6dd2: lanes.py, core.py, test_lanes.py, test_train.py): the held_stalls andon, the _reviewed_why and _trunk_merge_parent carry, and the review fixes; the audits recorded on the lane tip (intent, adversary, edge) are ok` → no land recorded means no andon; a builder that returned after the land is not an andon; the unbounded 120 s git timeout on this path is already filed as T-9086 [tree 63f13495e8fc] (2026-12-01T05:10:43Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7eecb35d17)` → as recorded before the merge, after lane tip 7eecb35d17 [tree e482c42ae474] (2026-12-01T05:50:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7eecb35d17)` → as recorded before the merge, after lane tip 7eecb35d17 [tree e482c42ae474] (2026-12-01T05:50:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7eecb35d17)` → as recorded before the merge, after lane tip 7eecb35d17 [tree e482c42ae474] (2026-12-01T05:50:48Z)
## Log
- 2026-11-29T23:26:46Z created
- 2026-11-30T08:37:01Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:37:11Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/landlock.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_landlock.py
- 2026-11-30T11:57:38Z lane: ~/.claude/foreman.lanes/T-8364 on foreman/T-8364
- 2026-11-30T11:57:40Z focused
- 2026-11-30T11:57:40Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T12:00:02Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/landlock.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_landlock.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T12:00:04Z scope widened: core.py holds sampo next's andon line (T-6971); test_lanes.py holds the T6971/T7716 tests the verify commands select by name
- 2026-11-30T12:18:47Z scope widened: plugin/tests/test_train.py (EveryPathToTrunkIsReviewed.ALLOWED needs held_stalls, the andon's read-only review_hold call, placed; the AST gate counts any call to review_hold as a trunk path)
- 2026-11-30T12:31:48Z review fixes: pilot ask on a merge tip and a mode-only merge change were carried (hypothesis: carry checked only parent review + blob content); accepted tips read the tree before the stamp check; held_stalls had no memo. Fixes: carry only for NO_REVIEW_WHY, one literal-pathspec diff (content and mode), stamp check first, _STALL_MEMO. Ruled out: the 6 base reds (fail with lanes.py reverted).
- 2026-11-30T12:46:17Z NUMBERS: held_stalls over 51 finished lanes: cold ~4.0 s per 30 s window, warm 0 ms (cache)
- 2026-11-30T21:49:09Z follow-ups settled: f-d56a6eac x
- 2026-11-30T21:49:17Z follow-ups settled: f-f8414c02 x
- 2026-11-30T21:49:18Z follow-ups settled: f-c0795929 x
- 2026-11-30T21:49:24Z NUMBERS: none: held_stalls runs at most once per REVIEW_MEMO_S (30 s) per land/done key, ~3 git calls per finished lane past a land; the carry adds one rev-parse of the main checkout per held merge tip; 120 s timeout on this path filed as T-9086
- 2026-11-30T21:49:42Z scope: test_train.py EveryPathToTrunkIsReviewed must place the new review_hold call site (lanes._held_stalls) as one that moves no commit
- 2026-11-30T21:50:35Z done
- 2026-11-30T21:50:58Z committed bedbc3fd9f (5 files)
- 2026-11-30T21:58:36Z lane pilot: the project lock stayed busy while the review was recorded (nothing re-run): rerun the pilot
- 2026-11-30T22:24:04Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T22:31:47Z lane pilot: tip moved during review (lane was at e022927c92f8, now 7b953d6dd2ac); nothing accepted, rerun the pilot
- 2026-11-30T22:32:04Z land: parked: conflicts with foreman/build: plugin/tests/test_lanes.py, plugin/tests/test_train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T22:35:27Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries (causes: sensitive-file, unmerged; conflict: same-line; hunks: plugin/tests/test_lanes.py (main L4886-4911, L6162-6180, L11926-11934 +1 more; lane L13326-13529); plugin/tests/test_train.py (main L66-123, L1606-1635, L2139-2149 +2 more; lane L2827)): the lane waits for a person
- 2026-12-01T00:03:07Z blocked: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: tip moved during review (lane was at e022927c92f8, now 7b953d6dd2ac); nothing accepted, rerun the pilot; conflict shape: same-line (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T02:19:16Z merged foreman/T-8364 in merge train
- 2026-12-01T02:26:37Z speed note: 5 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: subprocess.Popen([sys.executable, bin_, "lane", "verify"], cwd=main, start_new_…; plugin/lib/sampo/train.py: subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "lane", "pilot", "-…; plugin/lib/sampo/train.py: subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "friction", "--fail… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T04:07:31Z merged foreman/T-8364 in merge train
- 2026-12-01T05:51:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T05:51:10Z done
- 2026-12-01T05:51:10Z land: close commit pending
- 2026-12-01T06:05:32Z land: close committed
- 2026-12-01T06:05:34Z lane removed: ~/.claude/foreman.lanes/T-8364
## Follow-ups captured
- [x] FIX: ExcuseSitesKnownRed red on the base: cli._no_target_smoke takes an excuse ('forgiven') without the lane's own tests (c.is_own_test) and is not in ALLOW; predates T-8364 (f-f8414c02 folded)
- [x] FIX: six reds on the base, unrelated to T-8364 (each fails alone with lanes.py reverted): test_lane_train Train.test_map_union_follow_up, test_live_land_shape_base_red..., test_map_rewrite_on_both_sides..., Covered.test_a_green_owner_probe...; … (f-c0795929 folded) — whole text: audits/T-8364.finding-c0795929.md
- [x] FEATURE: next_for's andon path (lanes.held_stalls, _trunk_merge_parent) runs git with the 120 s default; awaiting_merge uses 10 s: pass a short timeout on the sampo next path (T-8364 review) (f-d56a6eac folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_landlock.py, plugin/tests/test_lane_behaviour_lock.py, plugin…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A carry of trust across a merge must anchor trunk to the main checkout's HEAD, not to a ref name any worktree can write
- A review carries over a merge only when the merge's second parent is trunk's current HEAD and the merge changes nothing by hand; an ancestor of trunk, or a failed diff, carries nothing.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
## Close fields
CHANGELOG: sampo next leads with an ANDON line when finished lanes sit held 'not reviewed at this tip' past a land, counted per cause; a lane tip that is only a clean merge of trunk over reviewed work now keeps that review instead of being held (T-8364).
TITLE: An andon for finished lanes held unreviewed past a land, and clean trunk-merge tips carry their parent's review (T-8364)
LESSON: A review carries over a merge only when the merge's second parent is trunk's current HEAD and the merge changes nothing by hand; an ancestor of trunk, or a failed diff, carries nothing.
NUMBERS: none: the andon counts held lanes and changes no speed; the only measured cost is held_stalls over 51 finished lanes, cold ~4.0 s per 30 s window, warm 0 ms (cache), logged 2026-11-30 12:46 before the review fixes.
DOCS: none: the internal land hold and the next_for andon line are named in no user docs; CHANGELOG.md is the only doc touched.
## Measurements
none: the andon counts held lanes and changes no speed; the only measured cost is held_stalls over 51 finished lanes, cold ~4.0 s per 30 s window, warm 0 ms (cache), logged 2026-11-30 12:46 before the review fixes.
