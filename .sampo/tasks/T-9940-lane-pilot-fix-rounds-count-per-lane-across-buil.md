---
id: T-9940
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-02T06:56:32Z
updated: 2026-12-02T09:16:56Z
asked: derived
base: fe0e0cbcdf44de6c693012a2358cfcd0df9212af
base_tree: 4193910aa2a34a95165e528dce9a27bf308a6c68
review_tree: 934aea02f403
changes_asked: a8dc8e845ae81d748
changes_asked_at: 2026-12-02T07:34:30Z
changes_asked_tree: 934aea02f403
reviewed_tip: cc905cf9508d1bf36fa99478bbfaf33109ab35d6
ptier: normal
ptier_why: claimed M; 5 files; 222 changed lines; no linked test for plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py
accepted_tip: cc905cf9508d1bf36fa99478bbfaf33109ab35d6
accepted_at: 1796197898.3
lane_stop: merged 2026-12-02T08:29:34Z
verified: strong
---
# Lane pilot: fix rounds count per lane across builder returns and recovers; one relaunch for an open HIGH, then escalate (user steer 11-29 on T-8420)
## Raw request
> Lane pilot: fix rounds count per lane across builder returns and recovers; one relaunch for an open HIGH, then escalate (user steer 11-29 on T-8420)
## Interpretation
Reading 1 (taken): the pilot's fix-round cap (MAX_FIX_ROUNDS=1, FIX_ROUNDS_CAP=2, the USD fix cap) is meant to bind per lane, but _prior_rounds counts pilot_fix events only since builder_returned, and every relay (changes_asked -> builder relaunch -> return) or lane recover (resume pops builder_returned and lane_started) resets it, so a lane with a stuck HIGH loops review -> fix -> hand back -> relaunch for hours (T-8478 3 rounds over 9 h, T-7934 4 over 10 h, T-8407 5); since T-5968 the mean build span went from 29 to 269-415 min and merges/day from 272 to about 55. The fix: count rounds since the lane's birth (a new lane_born stamp from lanes.new that resume keeps), and per the user's 11-29 steer give an open HIGH one builder relaunch, then escalate with a diagnosis instead of changes_asked again. Reading 2 (ruled out): lower MAX_FIX_ROUNDS or the relay's retry count; ruled out because the reset, not the limit, is the defect: any limit restarts at every return.
## Assumptions (confidence)
## Acceptance criteria
- [x] A fix round logged after the lane's birth counts against the cap even when a builder returned since, and a lane relayed once with a HIGH still open is escalated with a diagnosis, never marked changes_asked again — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds`
## Non-goals
## Approach (options → choice → why)
1) lane_born stamp in lanes.new's give(); _prior_rounds since = lane_born or lane_started or builder_returned (old lanes without lane_born fall back as today); _hand_back: when a lane-pilot changes_asked event for this task exists since lane birth and the stuck findings still hold a HIGH or worse, escalate (pilot_escalated with a diagnosis naming the lenses and rounds, changes_asked dropped) instead of asking again; MEDIUM/LOW-only lanes keep _defer_rest and accept. Likely outcome: no lane loops past one relay; build-span p90 back under 2 h.
2) Count builder returns in meta and cap them; fails if: a recover pops meta and the count restarts (the same reset).
3) Block the task outright after the cap; fails if: a blocked task waits for the lead, the chore this removes.
4) use what exists: pilot_escalated (T-7667) already parks a lane whose fix made no commit with a diagnosis; reuse that field and its sampo next line rather than a new state; fails if: used alone, nothing sets it for a lane whose fix did commit but left a HIGH.
5) do less: only the _prior_rounds since change, no relay cap; fails if: a lane whose one fix round leaves a HIGH is still handed back and relaunched every return (the relay half of the loop).
Choice 1 (80%): it removes the reset at its source and reuses option 4's field, so the cap holds across returns and recovers with no new state.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests in test_lanepilot_fix.py SpentRounds (per-lane count; relay cap)
2. [x] lanes.new stamps lane_born; _prior_rounds since lane_born/lane_started/builder_returned; _hand_back escalates a re-relayed HIGH
## Resume here
## Docs impact
none: internal pilot behaviour; the lane-pilot's fix-round and relay limits keep their documented meaning (one fix round, one builder relaunch), now counted per lane instead of per builder return
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds -k RelayCap` → exit 0 · Ran 9 tests in 13.5s (9 jobs, 14 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 5s, SpentRounds.test_a_round_from_before_this_lane_was_made_does_not_count 5s, RelayCap.test_a_lane_already_relayed_once_is_escalated_not_sent_back 4s; cpu 15.6 s; waited 9 s of 14 s wall for a slot (67%), 37 s summed over jobs; left free slots to others: a priority run 2 s of 14 s wall) / OK [ran] [tree 934aea02f403] [world c30dcdb9a4] (2026-12-02T07:26:38Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_lanes -k HeadStuckLane -k ResumeCauseChanges -k changes -k resume` → exit 0 · Ran 99 tests in 67.4s (67 jobs, 14 at a time; slowest: LocalBuilderTimeRun 6s, RefusedStartBlocks 5s, ReexecHandoff.test_a_handed_over_session_kept_for_resume_is_not_resumed_beside_itself 5s; cpu 52.4 s; waited 65 s of 67 s wall for a slot (96%), 759 s summed over jobs; left free slots to others: a priority run 10 s of 67 s wall) / OK [ran] [tree 934aea02f403] [world c30dcdb9a4] (2026-12-02T07:27:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds -k RelayCap` → exit 0 · Ran 9 tests in 21.3s (9 jobs, 14 at a time; slowest: SpentRounds.test_a_round_from_before_this_lane_was_made_does_not_count 6s, SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 5s, RelayCap.test_a_lane_already_relayed_once_is_escalated_not_sent_back 4s; cpu 15.9 s; waited 17 s of 21 s wall for a slot (78%), 77 s summed over jobs; left free slots to others: a priority run 5 s of 21 s wall) / OK [ran] [tree 934aea02f403] [world c30dcdb9a4] (2026-12-02T07:28:25Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds -k RelayCap` → ✗ exit 1 · Ran 9 tests in 40.5s (9 jobs, 14 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_co … test_a_round_from_before_this_lane_was_made_does_not_count 5s; cpu 22.3 s; waited 18 s of 41 s wall for a slot (44%), 71 s summed over jobs) / FAILED (3 classes: test_lanepilot_fix.RelayCap.test_a_lane_already_relayed_once_is_escalated_not_sent_back, test_lanepilot_fix.SpentRounds.test_a_round_an_earlier_builder_of_this_lane_ran_still_counts, test_lanepilot_fix.SpentRounds.test_a_lane_made_before_lane_born_was_stamped_reads_its_lane_new_event) (start tree + this task's tests) [ran] [tree 934aea02f403] [world c30dcdb9a4] (2026-12-02T07:29:31Z)
- `python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds -k RelayCap` → exit 0 · Ran 9 tests in 16.7s (9 jobs, 14 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 5s, SpentRounds.test_a_round_from_before_this_lane_was_made_does_not_count 5s, RelayCap.test_a_relay_from_before_this_lane_was_made_does_not_count 4s; cpu 15.8 s; waited 12 s of 17 s wall for a slot (75%), 59 s summed over jobs) / OK [ran] [tree 934aea02f403] [world c30dcdb9a4] (2026-12-02T07:29:31Z)
- (audit intent) `fm-reviewer intent lens on 013507711b..cc905cf950; verified each finding against lanepilot._hand_back/_defer_rest` → relay now counts only after a paid fix round (fix_rounds>0), so a 0-round exc relay or a LockTimeout/sensitive defer no longer uses up the one relaunch; RelayCap 5/5 OK [tree 41f2c74e96ab] (2026-12-02T07:51:31Z)
- (audit adversary) `fm-reviewer adversary lens: lost changes_asked event on LockTimeout` → relay stamped on the brief as pilot_relayed in mark(), _relayed reads it before the ledger; test_the_relay_is_stamped_on_the_brief_so_a_lost_ledger_event_still_counts OK [tree 41f2c74e96ab] (2026-12-02T07:51:31Z)
- (audit edge) `fm-reviewer edge lens: --retry, lane_born reset on a local_run re-make, zero-fix hand-back` → _retry pops pilot_escalated (test_retry_clears_the_escalation OK); re-make resets lane_born by design; zero-fix hand-back with no mark is pre-existing, captured [tree 41f2c74e96ab] (2026-12-02T07:51:32Z)
- (audit maintainer) `fm-reviewer perf finding: _lane_born fallback scanned the ledger per call` → 600 s memo per (project, task); 28 targeted tests OK; 9 test_lanepilot_trigger classes red identically on trunk fe0e0cbcdf (pre-existing since T-6966, filed) [tree 41f2c74e96ab] (2026-12-02T07:51:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k SpentRounds` → exit 0 · Ran 7 tests in 17.9s (7 jobs, 14 at a time; slowest: SpentRounds.test_a_round_logged_before_the_builders_return_is_an_earlier_builders_and_does_not_count 12s, SpentRounds.test_a_round_from_before_this_lane_was_made_does_not_count 10s, SpentRounds.test_a_later_pilot_whose_re_review_heard_no_verdict_strands_nothing 6s; cpu 12.7 s; waited 8 s of 18 s wall for a slot (42%), 19 s summed over jobs; left free slots to others: fair share 1 s of 18 s wall) / OK [ran] [tree 3487c7d70595] [world c30dcdb9a4] (2026-12-02T08:30:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc905cf950)` → as recorded before the merge, after lane tip cc905cf950 [tree 3487c7d70595] (2026-12-02T08:30:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc905cf950)` → as recorded before the merge, after lane tip cc905cf950 [tree 3487c7d70595] (2026-12-02T08:30:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc905cf950)` → as recorded before the merge, after lane tip cc905cf950 [tree 3487c7d70595] (2026-12-02T08:30:58Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip cc905cf950)` → as recorded before the merge, after lane tip cc905cf950 [tree 3487c7d70595] (2026-12-02T08:30:58Z)
## Log
- 2026-12-02T06:56:32Z created
- 2026-12-02T06:56:54Z lane: ~/.claude/foreman.lanes/T-9940 on foreman/T-9940
- 2026-12-02T07:31:20Z scope: lanepilot.py, lanes.py, serve.py and their tests: the round count, relay cap, take-back and file hold are one loop; fixing one alone leaves the lane cycling
- 2026-12-02T07:31:21Z NUMBERS: none: no new work on a hot path per call; _relayed and _lane_born read the ledger once per hand-back, which runs at most once per review round; serve's check reads one git HEAD file only for escalated lanes
- 2026-12-02T08:29:34Z merged foreman/T-9940 in merge train
- 2026-12-02T08:29:41Z follow-ups settled (land): f-e22e79d0 captured T-9955
- 2026-12-02T08:31:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T08:31:45Z done
- 2026-12-02T08:31:45Z land: close commit pending
- 2026-12-02T09:16:50Z committed 3844b4de3d (1 file)
- 2026-12-02T09:16:54Z land: close committed
- 2026-12-02T09:16:56Z lane removed: ~/.claude/foreman.lanes/T-9940
## Follow-ups captured
- [captured T-9955] FEATURE: Pilot hand-back with zero fix rounds and no HIGH writes no mark: _hand_back's mark() only stamps when asked, so a zero-fix hand-back leaves nothing on the brief to say the pilot handed it back (pre-existing, seen in T-9940 review) (f-e22e79d0 folded)
## Lesson
A per-attempt counter reset by the event it limits is no limit: count from the lane's birth, and test a cap across the reset event (a second builder return), not inside one attempt.
## Why not caught
SpentRounds only ran one builder per lane; no test crossed a second builder return or a runner take-back after escalation, so the per-return reset and the 3x relay passed every test. Now covered: SpentRounds.test_a_round_an_earlier_builder_of_this_lane_ran_still_counts, RelayCap, ResumeCauseChanges escalated case.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Files touched
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_serve.py
