---
id: T-6966
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_lane_stall.py, plugin/tests/test_lanepilot.py, plugin/tests/test_pilotsig.py, plugin/lib/sampo/pilotsig.py]
depends_on: []
source: user
created: 2026-11-26T22:30:05Z
updated: 2026-12-02T02:32:17Z
asked: derived
base: 330b42a8f39dcbaeed4213f2ba52614128a91e76
base_tree: 52844cbfc6ef8e9d885bd285077c73585c6ff446
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T22:30:20Z
plan0_scope: []
builder_model: haiku
pilot_for: tip:a857713a6469fc4a2e8d209c5c94d525ac263d29
review_tree: fce5fd5747e6
pilot_tip: b7a47e006671db5885422a8e0fed01d40fe7d52d
pilot_code: 3667daf8bcc3
pilot_ok: [adversary:b7a47e006671db5885422a8e0fed01d40fe7d52d, edge:b7a47e006671db5885422a8e0fed01d40fe7d52d]
pilot_outcome: accepted
pilot_done_for: tip:a857713a6469fc4a2e8d209c5c94d525ac263d29
pilot_done_tip: a857713a6469fc4a2e8d209c5c94d525ac263d29
reviewed_tip: a857713a6469fc4a2e8d209c5c94d525ac263d29
ptier: normal
ptier_why: claimed M; 16 files; 1236 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, 3 left out
accepted_tip: a857713a6469fc4a2e8d209c5c94d525ac263d29
accepted_at: 1796172178.8
pilot_started: 1795751947
resolves: [changes_asked@2026-11-27T03:59:07Z]
pilot_done_at: 2026-12-02T00:43:09Z
plan_verify: [python3 -I plugin/tests/run.py test_finished_lanes_batch, python3 -I plugin/tests/run.py test_lane_stall, python3 -I plugin/tests/run.py test_lanes]
recoveries: [run_unfinished@2026-12-01T20:29:35Z, run_unfinished@2026-12-02T00:30:48Z]
verified: strong
deferred_to: T-9799
deferred_tree: fce5fd5747e6
pilot_reason: 
lane_stop: merged 2026-12-02T01:21:56Z
lane_stop_tip: bfdf72d7f058cb57375b4660a2e24e35914692e9
builder_returned: 2026-12-02T02:00:04Z
returned_tip: a857713a6469fc4a2e8d209c5c94d525ac263d29
---
# Finished lanes stall at 'not reviewed at this tip': gate/land disagree on returned, an exception at a tip is final, a changes_asked tip gets no relay
## Raw request
> Finished lanes stall at 'not reviewed at this tip': gate/land disagree on returned, an exception at a tip is final, a changes_asked tip gets no relay
## Interpretation
Reading 1 (chosen): the pilot and the land must agree on which lanes are reviewable, and every stall state must have an automatic exit (a retry after a cooldown, a stronger fix round, or a park that releases the land), so no finished lane waits on a hand step. Reading 2 (ruled out): retry the 33 held lanes by hand (sampo lane pilot --all --again); that clears today's queue but the same three states recur on the next land, which is what the user complained about.
## Assumptions (confidence)
## Acceptance criteria
- [x] a quiet finished lane with no builder_returned (or one relaunched after its return) passes the pilot gate and is stamped once per tip, and an exception outcome at an unchanged tip is re-asked after a cooldown up to a cap — verify with `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot`
## Non-goals
## Approach (options → choice → why)
1) use what exists: run sampo lane pilot --all --again from the drive on a timer. likely outcome: re-asks spend reviewers on unchanged tips and still never relays a changes_asked lane; fails if a HIGH finding stays stuck (it does). 2) do less: only align the gate with awaiting_merge (class B). likely outcome: frees ~10 lanes, leaves 16 changes_asked and the exception-final ones stalled. 3) fix each stall state at its source: gate uses awaiting_merge for no-return lanes with a tip-keyed served token; _review_ask re-asks an exception after a 45 min cooldown, max 3 per tip; the pilot runs one Sonnet-first relay fix round on a spent changes_asked tip, then parks the lane review_stuck so the land stops holding it. likely outcome: every held lane either lands, gets one stronger fix, or leaves the land's hold list with an andon. 4) remove the pilot from the land's hold path entirely (land unreviewed lanes). fails if: unreviewed code reaches trunk, which the review gate exists to stop. Choice 3 (75%): it closes all three observed classes with bounded spend (one relay per tip, three retries per tip) and keeps the review gate.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot_fix.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] red tests StallRoot for classes B and C
2. [x] gate and pilotsig: served token for no-return lanes
3. [x] train._review_ask: cooldown re-ask of exception outcomes, capped
## Resume here
<!-- auto -->
- 2026-12-01T20:07:26Z steps 3/3 done
- git: foreman/T-6966; 4 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot.py, plugin/tests/test_pilotsig.py
## Docs impact
docs/map/ops-1.md:94 and docs/map/files-lib-1.md:53 still name 'builder returned' as a gate condition; the one-line edit is pending for the lead (not made here: the main checkout is off limits).
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → ✗ exit 1 · run.py: no test matches test_lanepilot, test_pilotsig, test_lane_train with -k StallRoot [ran] [world c30dcdb9a4] (2026-11-26T22:39:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → ✗ exit 1 · run.py: no test matches test_lanepilot, test_pilotsig, test_lane_train with -k StallRoot [ran] [world c30dcdb9a4] (2026-11-26T22:40:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → ✗ exit 1 · run.py: no test matches test_lanepilot, test_pilotsig, test_lane_train with -k StallRoot [ran] [world c30dcdb9a4] (2026-11-26T22:40:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7011f35040d1] (2026-11-26T22:54:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7011f35040d1] (2026-11-26T22:54:09Z)
- `python3 plugin/tests/run.py test_pilotsig -k StallRoot && python3 plugin/tests/run.py test_lanepilot -k StallRoot && python3 plugin/tests/run.py test_lane_train -k StallRoot` → ✗ exit 1 · Ran 17 tests in 6.7s (1 jobs, 16 at a time; slowest: StallRoot 1s; cpu 6.3 s) / FAILED (1 classes: test_pilotsig.StallRoot) (start tree + this task's tests) [ran] [tree f5fbc2879385] [world c30dcdb9a4] (2026-11-26T23:13:19Z)
- `python3 plugin/tests/run.py test_pilotsig -k StallRoot && python3 plugin/tests/run.py test_lanepilot -k StallRoot && python3 plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 1.3 s) / OK [ran] [tree f5fbc2879385] [world c30dcdb9a4] (2026-11-26T23:13:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f5fbc2879385] (2026-11-26T23:15:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f5fbc2879385] (2026-11-26T23:15:37Z)
- `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → ✗ exit 1 · Ran 28 tests in 15.9s (20 jobs, 16 at a time; slowest: StallRoot 3s, StallRoot 3s, StallRoot.test_B_a_lane_with_no_return_is_served_by_its_tip_and_one_pilot_runs_per_tip 1s; cpu 20.0 s) / FAILED (16 classes: test_lanepilot.StallRoot, test_lane_train.StallRoot, test_pilotsig.StallRoot.test_B_a_lane_whose_builder_never_returned_and_not_awaiting_a_merge_says_so, test_pilotsig.StallRoot.test_B_a_lane_whose_builder_never_returned_passes_the_gate_when_it_awaits_a_merge, test_pilotsig.StallRoot.test_B_a_lane_with_no_return_and_no_readable_tip_starts_no_pilot, +11 more) (start tree + this task's tests) [ran] [tree c35f6a6e2d51] [world c30dcdb9a4] (2026-11-27T04:03:57Z)
- `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → exit 0 · Ran 28 tests in 11.1s (20 jobs, 16 at a time; slowest: StallRoot 3s, StallRoot 3s, StallRoot.test_C_an_exception_settle_stamps_when_it_was_made_and_counts_its_tries_at_the_tip 1s; cpu 24.9 s) / OK [ran] [tree c35f6a6e2d51] [world c30dcdb9a4] (2026-11-27T04:03:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c35f6a6e2d51] (2026-11-27T04:08:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c35f6a6e2d51] (2026-11-27T04:08:12Z)
- (audit intent) `read the four lane commits (2800c02947, e3141e7fd5, b7a47e0066, 1b52b14aa4) against the steer: class A out to T-6967, classes B and C here; the gate and the land now both use the awaiting predicate, lanepilot.gate no longer refuses a no-return lane early` → pass: a quiet no-return lane is held as awaiting in both places; class A is not in this diff [tree 1a93bd215ca8] (2026-11-29T02:38:21Z)
- (audit edge) `checked: a tip unreadable before the verb is stamped '' (lane_tip returns '' on failure, so the tip read after the verb is never stamped); a future exception stamp is no cooldown; a relaunched lane's return falls back to tip:<sha>; a legacy exception with no count is asked again` → pass: each case gives its documented outcome; test_pilotsig test_C and test_lane_train test_B cover the round 2 and round 1 cases [tree 1a93bd215ca8] (2026-11-29T02:38:22Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k StallRoot` → exit 0 · Ran 19 tests in 19.3s (1 jobs, 16 at a time; slowest: StallRoot 6s; cpu 3.2 s; waited 10 s of 19 s wall for a slot (50%), 10 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:38:49Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k StallRoot` → exit 0 · Ran 6 tests in 5.7s (1 jobs, 16 at a time; slowest: StallRoot 3s; cpu 2.0 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:38:58Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 5 tests in 4.4s (1 jobs, 16 at a time; slowest: StallRoot 1s; cpu 1.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:39:07Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k StallRoot && python3 plugin/tests/run.py test_lanepilot -k StallRoot && python3 plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 5 tests in 6.0s (1 jobs, 16 at a time; slowest: StallRoot 2s; cpu 1.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:39:36Z)
- `python3 plugin/tests/run.py test_lane_train -k test_B_a_quiet_lane_whose_builder_never_returned_gets_a_pilot_started_by_the_land` → exit 0 · Ran 1 tests in 17.4s (1 jobs, 16 at a time; slowest: StallRoot 1s; cpu 7.0 s) / OK (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:12Z)
- `python3 plugin/tests/run.py test_lane_train -k test_B_a_quiet_lane_whose_builder_never_returned_gets_a_pilot_started_by_the_land` → exit 0 · Ran 1 tests in 7.0s (1 jobs, 16 at a time; slowest: StallRoot 1s; cpu 1.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:12Z)
- `python3 plugin/tests/run.py test_pilotsig -k test_C_run_with_no_readable_tip_before_its_verb_stamps_no_tip_read_after_it` → ✗ exit 1 · Ran 1 tests in 11.3s (1 jobs, 16 at a time; slowest: StallRoot 1s; cpu 6.7 s) / FAILED (1 classes: test_pilotsig.StallRoot) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:36Z)
- `python3 plugin/tests/run.py test_pilotsig -k test_C_run_with_no_readable_tip_before_its_verb_stamps_no_tip_read_after_it` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:36Z)
- `python3 plugin/tests/run.py test_lanepilot -k test_B_a_lane_whose_builder_never_returned_passes_the_gate_when_it_awaits_a_merge` → exit 0 · Ran 1 tests in 8.2s (1 jobs, 16 at a time; slowest: StallRoot 1s; cpu 6.6 s) / OK (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:59Z)
- `python3 plugin/tests/run.py test_lanepilot -k test_B_a_lane_whose_builder_never_returned_passes_the_gate_when_it_awaits_a_merge` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:59Z)
- `python3 plugin/tests/run.py test_pilotsig -k test_C_run_with_no_readable_tip_before_its_verb_stamps_no_tip_read_after_it` → ✗ exit 1 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 6.3 s) / FAILED (1 classes: test_pilotsig.StallRoot) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:41:20Z)
- `python3 plugin/tests/run.py test_pilotsig -k test_C_run_with_no_readable_tip_before_its_verb_stamps_no_tip_read_after_it` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 16 at a time; slowest: StallRoot 0s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:41:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → exit 0 · Ran 30 tests in 3.5s (3 jobs, 14 at a time; slowest: StallRoot 2s, StallRoot 1s, StallRoot 1s; cpu 4.0 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:44:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → ✗ exit 1 · Ran 30 tests in 9.9s (3 jobs, 14 at a time; slowest: StallRoot 2s, StallRoot 1s, StallRoot 1s; cpu 8.2 s) / FAILED (2 classes: test_pilotsig.StallRoot, test_lanepilot.StallRoot) (start tree + this task's tests) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:44:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → exit 0 · Ran 30 tests in 3.1s (3 jobs, 14 at a time; slowest: StallRoot 2s, StallRoot 1s, StallRoot 1s; cpu 3.8 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:44:32Z)
- (audit intent) `read merge bfe4eb41a9 (pilotsig.py _settle: pilot_done_tip is '' when the tip was unreadable before the verb) and merge 9c1b87eaac (lanepilot.py drops the builder_returned check; train.py adds EXCEPTION_TRIES=3, EXCEPTION_COOLDOWN_S=45*60, _seconds_since, and the retry branch in the note)` → the gate and the land now share one awaiting predicate (lanepilot.py: no return check, awaiting only); a quiet no-return lane is served by tip:<sha>; an exception at an unchanged tip is re-asked after 45 min up to 3 tries, then parked with a note; the stated intent holds in the diff [tree 65396b14bba0] (2026-12-01T07:44:43Z)
- (audit edge) `train.py _seconds_since returns None for an absent or unreadable pilot_done_at, so the exception branch re-asks (bounded by exception_tries); a stamp ahead of the clock gives since<0 and is not treated as cooling (the 0 <= since guard); pilotsig.py _settle sets pilot_done_tip to '' rather than a post-verb tip when the tip was unread, so the land asks again instead of accepting an unreviewed commit; no edge found that re-asks forever: tries cap and pilot_done_for per tip bound it` → no defect found in the merged diff; the StallRoot tests cover the no-return served-by-tip path and the exception cap (test_lanepilot.py, test_lane_train.py, test_pilotsig.py StallRoot classes) [tree 65396b14bba0] (2026-12-01T07:44:44Z)
- (step 1) `python3 -I plugin/tests/run.py test_pilotsig -k StallRoot && python3 -I plugin/tests/run.py test_lanepilot -k StallRoot && python3 -I plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 1.8 s) / OK [ran] [tree b4658b41df5f] [world c30dcdb9a4] (2026-12-01T19:41:04Z)
- (step 2) `python3 -I plugin/tests/run.py test_pilotsig -k StallRoot && python3 -I plugin/tests/run.py test_lanepilot -k StallRoot` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 1.9 s) / OK [ran] [tree b4658b41df5f] [world c30dcdb9a4] (2026-12-01T19:41:23Z)
- (step 3) `python3 -I plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 5 tests in 3.0s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 1.8 s) / OK [ran] [tree b4658b41df5f] [world c30dcdb9a4] (2026-12-01T19:41:28Z)
- (ac 1) `python3 -I plugin/tests/run.py test_lanepilot -k StallRoot && python3 -I plugin/tests/run.py test_pilotsig -k StallRoot && python3 -I plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 1.8 s) / OK [ran] [tree b4658b41df5f] [world c30dcdb9a4] (2026-12-01T19:41:47Z)
- `python3 -I plugin/tests/run.py test_lanepilot -k StallRoot` → exit 0 · Ran 6 tests in 24.6s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 7.5 s; waited 14 s of 25 s wall for a slot (59%), 14 s summed over jobs) / OK (start tree + this task's tests) [ran] [tree b4658b41df5f] [world c30dcdb9a4] (2026-12-01T19:43:00Z)
- `python3 -I plugin/tests/run.py test_lanepilot -k StallRoot` → exit 0 · Ran 6 tests in 7.3s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 2.0 s) / OK [ran] [tree b4658b41df5f] [world c30dcdb9a4] (2026-12-01T19:43:00Z)
- (step 2) `python3 -I plugin/tests/run.py test_lanepilot -k StallRoot && python3 -I plugin/tests/run.py test_pilotsig -k StallRoot` → exit 0 · Ran 19 tests in 4.3s (1 jobs, 14 at a time; slowest: StallRoot 3s; cpu 3.0 s) / OK [ran] [tree ee256d3416ab] [world c30dcdb9a4] (2026-12-01T19:51:04Z)
- (step 3) `python3 -I plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 5 tests in 2.7s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 1.8 s) / OK [ran] [tree ee256d3416ab] [world c30dcdb9a4] (2026-12-01T19:51:08Z)
- (ac 1) `python3 -I plugin/tests/run.py test_lanepilot -k StallRoot && python3 -I plugin/tests/run.py test_pilotsig -k StallRoot && python3 -I plugin/tests/run.py test_lane_train -k StallRoot` → exit 0 · Ran 5 tests in 2.8s (1 jobs, 14 at a time; slowest: StallRoot 1s; cpu 1.8 s) / OK [ran] [tree ee256d3416ab] [world c30dcdb9a4] (2026-12-01T19:51:28Z)
- (audit intent) `sampo:fm-reviewer a5cb79310e1b0f599` → approve with nits, 1 finding [tree ee256d3416ab] (2026-12-01T19:54:46Z)
- (audit adversary) `sampo:fm-reviewer a5cb79310e1b0f599` → approve with nits, 0 findings [tree ee256d3416ab] (2026-12-01T19:54:46Z)
- (audit edge) `sampo:fm-reviewer a5cb79310e1b0f599` → approve with nits, 1 finding [tree ee256d3416ab] (2026-12-01T19:54:46Z)
- (audit intent) `sampo:fm-reviewer pass (research T-6966-review)` → no HIGH/MEDIUM; LOW stale gate comment fixed; the no-return gate check matches the land's awaiting rule [tree 91adbda87505] (2026-12-01T19:55:27Z)
- (audit adversary) `sampo:fm-reviewer pass (research T-6966-review)` → all destructive sinks cleared: os.remove guarded, kill refuses pid<=1, rmtree on mkdtemp; no new sink [tree 91adbda87505] (2026-12-01T19:55:27Z)
- (audit edge) `sampo:fm-reviewer pass (research T-6966-review)` → LOW gate-wait counts one try: decided (sampo decide), bounded because the cooldown outlasts the window; unreadable tip fails closed (test_C) [tree 91adbda87505] (2026-12-01T19:55:28Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → exit 0 · Ran 31 tests in 6.9s (3 jobs, 14 at a time; slowest: StallRoot 3s, StallRoot 1s, StallRoot 1s; cpu 4.5 s) / OK [ran] [tree 39415ed395ce] [world c30dcdb9a4] (2026-12-01T20:41:11Z)
- (step 3) `python3 -I plugin/tests/run.py test_finished_lanes_batch` → exit 0 · Ran 0 tests in 14.3s (0 jobs, 14 at a time; slowest: ; cpu 10.8 s); 12 more green in the cache / OK [ran] [tree 39415ed395ce] [world c30dcdb9a4] (2026-12-01T20:41:27Z)
- (step 3) `python3 -I plugin/tests/run.py test_lane_stall` → exit 0 · Ran 0 tests in 15.2s (0 jobs, 14 at a time; slowest: ; cpu 12.0 s); 5 more green in the cache / OK [ran] [tree 39415ed395ce] [world c30dcdb9a4] (2026-12-01T20:41:44Z)
- (step 3) `python3 -I plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 57.7s (7 jobs, 14 at a time; slowest: Land 15s, LaneList 1s, SelfCheck 1s; cpu 37.0 s; waited 23 s of 58 s wall for a slot (39%), 71 s summed over jobs; left free slots to others: a priority run 7 s of 58 s wall); 1032 more green in the cache / OK [ran] [tree 39415ed395ce] [world c30dcdb9a4] (2026-12-01T20:42:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T20:41:11Z [ran] [tree 39415ed395ce] [world c30dcdb9a4] (2026-12-01T20:43:15Z)
- (audit intent) `intent + adversary + edge: sampo:fm-reviewer passes at 19:55 (tree 91adbda87505); the later test_lanes.py finish() mock change is test-only (audits_figure=None); StallRoot 31/31, test_finished_lanes_batch 12/12, test_lane_stall 5/5, test_lanes 792/792 green` → the gate and the land share one awaiting predicate; a no-return lane is served by its tip; an exception re-asks after 45 min up to 3 tries per tip [tree 39415ed395ce] (2026-12-01T20:43:15Z)
- (audit adversary) `intent + adversary + edge: sampo:fm-reviewer passes at 19:55 (tree 91adbda87505); the later test_lanes.py finish() mock change is test-only (audits_figure=None); StallRoot 31/31, test_finished_lanes_batch 12/12, test_lane_stall 5/5, test_lanes 792/792 green` → no new destructive sink; kill and remove paths unchanged [tree 39415ed395ce] (2026-12-01T20:43:15Z)
- (audit edge) `intent + adversary + edge: sampo:fm-reviewer passes at 19:55 (tree 91adbda87505); the later test_lanes.py finish() mock change is test-only (audits_figure=None); StallRoot 31/31, test_finished_lanes_batch 12/12, test_lane_stall 5/5, test_lanes 792/792 green` → unreadable tip fails closed (no verb, no stamp, claim dropped); LOW gate-wait counts one try, bounded by the cooldown [tree 39415ed395ce] (2026-12-01T20:43:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 31a631d288f2] (2026-12-01T20:50:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 31a631d288f2] (2026-12-01T20:50:52Z)
- (audit intent) `fm audit run (findings deferred to T-9668)` → ok [tree 31a631d288f2] (2026-12-01T20:50:53Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → exit 0 · Ran 31 tests in 6.4s (3 jobs, 14 at a time; slowest: StallRoot 2s, StallRoot 1s, StallRoot 1s; cpu 4.4 s) / OK [ran] [tree 31a631d288f2542eb0d93cd61c52a529db7426dd] [world c30dcdb9a4] (2026-12-01T20:53:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fce5fd5747e6] (2026-12-02T00:42:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fce5fd5747e6] (2026-12-02T00:42:06Z)
- (audit intent) `fm audit run (findings deferred to T-9799)` → ok [tree fce5fd5747e6] (2026-12-02T00:42:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a857713a64)` → as recorded before the merge, after lane tip a857713a64 [tree fce5fd5747e6] (2026-12-02T01:22:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a857713a64)` → as recorded before the merge, after lane tip a857713a64 [tree fce5fd5747e6] (2026-12-02T01:22:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a857713a64)` → as recorded before the merge, after lane tip a857713a64 [tree fce5fd5747e6] (2026-12-02T01:22:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot test_pilotsig test_lane_train -k StallRoot` → exit 0 · Ran 31 tests in 6.4s (3 jobs, 14 at a time; slowest: StallRoot 2s, StallRoot 1s, StallRoot 1s; cpu 4.3 s) / OK [ran] [tree fce5fd5747e6e3dfa42b8ca4fac8c87dc3b28111] [world c30dcdb9a4] (2026-12-02T02:00:13Z)
## Log
- 2026-11-26T22:30:05Z created
- 2026-11-26T22:30:20Z focused
- 2026-11-26T22:30:20Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T22:38:25Z steer: class A (changes_asked hand-backs get no fix round) split to T-6967; this lane does B (gate/land disagree on returned) and C (an exception at a tip is final)
- 2026-11-26T22:39:32Z set status=planned
- 2026-11-26T22:39:54Z set priority=urgent
- 2026-11-26T22:40:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6966.builder.md
- 2026-11-26T22:40:31Z criterion 1 text: a quiet finished lane with no builder_returned passes the pilot gate and is stamped once per tip; an exception outcome is re-asked after a cooldown up to a cap; a spent changes_asked tip gets one Sonnet relay round, then parks review_stuck → a quiet finished lane with no builder_returned (or one relaunched after its return) passes the pilot gate and is stamped once per tip, and an exception outcome at an unchanged tip is re-asked after a cooldown up to a cap
- 2026-11-26T22:40:31Z step 4 removed: lanepilot: one relay fix round on a spent changes_asked tip, then park review_stuck
- 2026-11-26T22:40:31Z step 1 text: red tests StallRoot for the three classes → red tests StallRoot for classes B and C
- 2026-11-26T22:40:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6966.builder.md
- 2026-11-26T22:43:38Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ad6c2bcc231b488d8: its start point is now this checkout's (was cd3811154); work done in the other is not in this diff
- 2026-11-26T22:43:38Z focused
- 2026-11-26T22:43:45Z focused
- 2026-11-26T22:54:33Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made. The one finding conflicts with this lane's steer, so I left it alone.- **Finding (intent, MEDIUM, lanepilot.py:2023, changes_asked gets no relay):** Not fixed here. The brief's steer says "c
- 2026-11-26T23:05:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad6c2bcc231b488d8 removed, work kept on worktree-agent-ad6c2bcc231b488d8 (forced: builder ad6c2bcc returned 22:51:54 (SubagentStop stamped builder_returned); its proc is the lead's own, the T-6982 stopped() bug)
- 2026-11-26T23:05:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6966.builder.md
- 2026-11-26T23:06:25Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aade37319717ddad4: its start point is now this checkout's (was cd3811154); work done in the other is not in this diff
- 2026-11-26T23:06:25Z focused
- 2026-11-26T23:06:35Z focused
- 2026-11-26T23:15:53Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made for this round. The one MEDIUM finding (intent: "a changes_asked tip gets no relay") is out of this lane's scope by the brief's steer on line 24: "class A (changes_asked hand-backs get no fix
- 2026-11-26T23:29:03Z follow-ups settled: f-79004c55 captured T-7004
- 2026-11-26T23:45:44Z merged worktree-agent-aade37319717ddad4 in merge train
- 2026-11-27T04:06:39Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T04:30:24Z merged worktree-agent-aade37319717ddad4 in merge train
- 2026-11-29T00:16:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aade37319717ddad4
- 2026-11-29T02:38:20Z lesson: two gates that decide the same lane must share one predicate; a stricter private check in one parks a lane the other holds, and a terminal outcome needs a retry bound and cooldown.
- 2026-11-29T02:38:21Z scope: scope globs are empty; the edits are the lane pilot's own modules (lanepilot.py, pilotsig.py, train.py) and their StallRoot tests, the change the stall fix needs.
- 2026-11-29T10:33:59Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_lane_stall.py
- 2026-11-30T05:48:55Z stale: its fix 2800c02947 (2026-11-26) is on foreman/build and every live pilot started after it; close at the next hand-close pass once land 2209130 ends
- 2026-11-30T06:05:24Z data: waiting spend continued after this fix landed (2026-11-26 22:50Z): 778 runs, USD 192.02 after vs 223, USD 125.68 before; class moved to T-8633 (mine 2026-11-30)
- 2026-11-30T07:12:58Z overlap: T-8695 (in T-8697) keeps the stream's result subtype, exit code and signal and adds stop causes turn_limit, api_error, killed and timeout; 381 builder reports never returned (205 tasks) and all read as no_report or uncommitted today (brainstorm T-8623)
- 2026-12-01T19:29:23Z lane: ~/.claude/foreman.lanes/T-6966 on foreman/T-6966
- 2026-12-01T19:29:25Z focused
- 2026-12-01T19:29:37Z rewind: the working files (tree b4658b41df5f) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-12-01T19:47:57Z scope: plugin/tests/test_lanepilot.py (StallRoot class B: the gate's new 30-minute check for a lane with no return, review finding) and plugin/lib/sampo/pilotsig.py + plugin/tests/test_pilotsig.py (run() fails closed on an unreadable pre-verb tip, review finding); the tests of the changed behaviour live beside them
- 2026-12-01T19:47:58Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/gatemap.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/tests/test_lane_stall.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_pilotsig.py', 'plugin/lib/sampo/pilotsig.py']
- 2026-12-01T19:48:21Z follow-ups settled: f-0d9bae0d x
- 2026-12-01T19:48:22Z follow-ups settled: f-da8b5b79 x
- 2026-12-01T20:18:02Z scope widened: plugin/tests/test_lanes.py finish() helper mock gets audits_figure=None (a real run gets None by default; smith.py getattr returned a truthy Mock). Cause: 2b341fd835 (T-8318, on this branch, not main) added the read; test_lanes.LocalBuilder.test_the_commit_names_the_docs_... went red in the full run (exit 1, 1 class). Alone: red before, green after. The assertion is unchanged.
- 2026-12-01T20:43:31Z done
- 2026-12-01T20:43:46Z committed bfdf72d7f0 (6 files)
- 2026-12-01T20:53:06Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T21:17:42Z land: parked: conflicts with foreman/build: plugin/tests/test_lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T01:21:56Z merged foreman/T-6966 in merge train
- 2026-12-02T01:22:51Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T01:23:20Z done
- 2026-12-02T01:23:20Z land: close commit pending
- 2026-12-02T02:00:04Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T02:32:16Z land: close committed
- 2026-12-02T02:32:17Z lane removed: ~/.claude/foreman.lanes/T-6966
## Follow-ups captured
- [captured T-7004] FIX: T-6966 review round 2 leftovers (accepted after 2 rounds): (1) MEDIUM the changes_asked relay in cli.py _changes_relay (~10127) still re-asks on a pilot exception, T-6966 did not cover it; (2) LOW pilotsig.py:360 falls back to a tip read t… (f-79004c55 folded) — whole text: audits/T-6966.finding-79004c55.md
- [x] FIX: FIX: _served and _review_ask key a relaunched lane on the raw builder_returned stamp, not lanes._builder_returned: a relaunch is served by its stale return, not its tip (docstring says tip; re-asks still happen since the tip moves). Use _b… (f-0d9bae0d folded) — whole text: audits/T-6966.finding-0d9bae0d.md
- [x] FIX: FIX: the sweep's exception (lanepilot put) stamps pilot_exc_* but not pilot_done_at, so the land's 45 min cooldown cannot see a sweep exception and re-asks at once; the shared try count still caps it (T-6966 review) (f-da8b5b79 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6238 [FEATURE M, active, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself…
- T-6226 [PERFORMANCE S, done, 2 steps] Pilot retries a round its own bug spent: a lane stamped changes_asked after a fix round… — lesson: A retry must spend itself before…
- decision 2026-11-01: [cites: user steer 2026-11-01: standing rule (3): never block on the user for a question about rules, gates or process; decide by gen-0 and the stan…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: A finished lane whose builder never returned now gets its lane pilot started, and a pilot exception at an unchanged tip is asked again after a cooldown, up to three tries (T-6966).
TITLE: Finished lanes stall: a quiet no-return lane gets its pilot; exceptions are re-asked after a cooldown
LESSON: Two gates that decide the same lane must share one predicate: a stricter private check in one parks the lane the other holds, and nothing moves it.
NUMBERS: none: a stall fix with no throughput metric; the checks are the StallRoot tests in test_pilotsig, test_lanepilot and test_lane_train.
DOCS: docs/map/ops-1.md:94 and docs/map/files-lib-1.md:53 still name 'builder returned' as a gate condition; the one-line edit is pending for the lead (not made here: the main checkout is off limits).
WHY-NOT-CAUGHT: the pilot and land tests only covered finished lanes with a builder return; no test held a quiet lane whose builder never returned, nor an exception at an unchanged tip, so the gate/land disagreement and the final exception passed every test.
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_finished_lanes_batch.py; re-ground the plan against them before editing
## Measurements
none: a stall fix with no throughput metric; the checks are the StallRoot tests in test_pilotsig, test_lanepilot and test_lane_train.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_lanepilot StallRoot test_B (no-return lane and commit in last 30 min) and test_pilotsig StallRoot test_C (unreadable tip runs no verb)
## Lessons
- A gate and the land that acts on the same state must read one predicate; a stamp keyed to an unknown value (tip '') makes a cooldown and cap never match, so fail closed instead
- Two gates that decide the same lane must share one predicate: a stricter private check in one parks the lane the other holds, and nothing moves it.
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/pilotsig.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_pilotsig.py
