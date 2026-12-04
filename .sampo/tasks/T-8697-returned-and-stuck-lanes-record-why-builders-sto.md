---
id: T-8697
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/session.py, research/T-8641-builder-returns-and-tail.md, plugin/lib/sampo/pilotsig.py, plugin/tests/test_recover.py, plugin/tests/test_pilotsig.py, CHANGELOG.md, plugin/tests/test_lanes.py, plugin/tests/test_session.py, plugin/tests/test_watchdog.py, docs/map/files-lib-4.md]
depends_on: []
source: user
created: 2026-11-30T07:12:43Z
updated: 2026-12-03T15:12:57Z
asked: derived
batch: [T-8695, T-8696, T-8641]
planned_by: run-plan
rival_at: 2026-11-30T08:33:15Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_stall]
lane: ~/.claude/foreman.lanes/T-8697
lane_branch: foreman/T-8697
base: 4a2e62349752af91154b680f69c7a7e80476e851
base_tree: b1b152c35d85f30356e89d1d04bd4381b047f0d8
predict_minutes: 60
predict_attempts: 1
plan0_at: 2026-11-30T12:44:15Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/session.py]
lane_started: 2026-11-30T12:44:19Z
builder_model: sonnet
review_tree: b406a2433bea
recoveries: [run_unfinished@2026-11-30T13:44:22Z, run_unfinished@2026-11-30T16:40:05Z, run_unfinished@2026-11-30T21:21:47Z]
ptier: risky
ptier_why: claimed L; sensitive: plugin/lib/sampo/session.py, plugin/tests/test_session.py
verified: strong
unproven: [docs, meaning]
lane_passed: {"tree": "327de0cc66d3cae144cefcc37683d6c91267cead", "cmds": ["python3 plugin/tests/run.py test_session test_lanes", "python3 plugin/tests/run.py test_watchdog", "sampo research list"]}
pilot_tip: b051e7a205a3b485c6be2274d4a0cc3b5cb2d031
pilot_inputs: 430908bd13193f2e3b354eb1359f5cd3f3ecb24cbc89b25840307893d13d9685
pilot_code: a17b29229de6
pilot_ok: []
pilot_reason: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit
pilot_for: tip:b051e7a205a3b485c6be2274d4a0cc3b5cb2d031
pilot_done_at: 2026-11-30T21:51:33Z
pilot_exc_tip: b051e7a205a3b485c6be2274d4a0cc3b5cb2d031
pilot_exc_tries: 3
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T21:51:33Z
pilot_started: 1796079707
resolves: [changes_asked@2026-11-30T19:05:34Z, changes_asked@2026-11-30T20:03:36Z, merge_conflict@2026-11-30T23:01:48Z, merge_conflict@2026-11-30T23:02:51Z]
changes_asked: a3315a99055fc844c
changes_asked_at: 2026-11-30T22:30:28Z
changes_asked_tree: 182d3b2514ae
resolve_causes: [no-commit, no-commit, no-commit]
resolve_reported: cap
pilot_done_for: tip:b051e7a205a3b485c6be2274d4a0cc3b5cb2d031
pilot_done_tip: b051e7a205a3b485c6be2274d4a0cc3b5cb2d031
pilot_outcome: exception
lane_stop: conflict 2026-11-30T23:01:45Z
lane_stop_tip: aae9d816aa3dfd0fd7f409f5fb45f43952783fac
pilot_kind: resolve
resolve_shape: same-line
resolve_sides: docs/map/files-lib-4.md (main L12; lane L12); plugin/lib/sampo/watchdog.py (main L19-20, L92-94, L113 +9 more; lane L9-10, L18-23, L41 +12 more)
builder_returned: 2026-11-30T23:13:38Z
returned_tip: aae9d816aa3dfd0fd7f409f5fb45f43952783fac
resume_why: the land parked the lane: merge_conflict; the pilot's findings: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit; conflict shape: same-line
inferred_deps: [T-5960, T-6187, T-8327, T-8379]
inferred_why: T-5960: named in its request; T-6187: named in its request; T-8327: named in its request; T-8379: named in its request
parked_tip: aae9d816aa3dfd0fd7f409f5fb45f43952783fac
parked_for: T-9559
reviewed_tip: 5223dc1af341ecc2d84fbdfd178e263436367206
accepted_tip: 5223dc1af341ecc2d84fbdfd178e263436367206
accepted_at: 1796310777.6
---
# Returned-and-stuck lanes: record why builders stop, measure the backlog honestly
## Raw request
> T-8695: FIX: Builder exits record why the builder stopped: turn limit, API error, killed, timeout
>   381 builder reports never returned (205 tasks), and every one reads as no_report or uncommitted, so the lane gets the same generic recovery whatever happened.
>   Cause: plugin/lib/sampo/session.py:153-156 turns the stream's result event into ok and text only and drops its subtype (error_max_turns, error_during_execution); a process killed by a signal or a timeout writes no result event at all; STOP_CAUSES (plugin/lib/sampo/lanes.py:1670) has only git-state causes (uncommitted, no_report, merge_conflict, red_after_merge, guard_refused, changes_asked, usage_limit, stalled).
>   Fix: keep the result subtype, the exit code and the signal on the session's result or exit event; add stop causes turn_limit, api_error, killed and timeout, each with its own recovery_text and route: a tip whose commits already pass verify goes to review instead of a rebuild, a turn limit resumes with a larger turn budget or a split, an API error or a kill resumes the same session once. stop_causes and resume_cause read the new fields; an old event without them keeps today's reading.
>   Overlaps: T-8641 (builder report from the tool log: batch with it), T-6966, T-2354 (the stop-cause table), T-6982 (done).
>   DONE-WHEN: a fake stream ending in result subtype error_max_turns gives the lane stop cause turn_limit with its recovery text, a process killed by SIGKILL gives killed, and an event with no subtype still reads no_report :: python3 plugin/tests/run.py test_session test_lanes
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 3 of brainstorm T-8623 (lens answers: research/brainstorm-20261130-005644). Round 3 is dry (2 grounded new items, under the stop line of 3): of 42 ideas, 2 survive, the rest were already built (T-6064 Read dedupe: Read repeats fell from about 40% to 1-3% a day after 2026-11-23), already filed, or measured and skipped (ready-queue aging: last acceptance to landed is median 0.3 h, p90 1.5 h). Both survivors serve the returned-and-not-landed backlog (62 lanes), which is where builder-done-to-trunk time goes.
> T-8696: FIX: The watchdog's throughput alarm separates landed-lane hours from the age of returned lanes still open
>   The alarm says builder-done to on trunk median 58.37 h, p90 180.5 h, but for lanes that landed, first builder return to landed is median 1.0 h, p90 52.6 h (372 lanes, 2026-11-22..11-29), and 73.9% of landed lanes had one builder start; the big number is the open backlog's age mixed into the same median, so the alarm points at the land when the time is in returned lanes that never reach acceptance.
>   Cause: outcome_of (plugin/lib/sampo/watchdog.py:86) appends now minus return for every returned-open lane into the same hours list as landed lanes' return-to-landed hours, and tick (:331) reports one median and p90 over both.
>   Fix: outcome_of returns landed_median_h and landed_p90_h over landed lanes, and open_median_age_h, open_p90_age_h and returned_open over open ones; verdict judges each against its own bar; the alarm line names which half regressed and, for the open half, the census stage holding most of those lanes (parked, review, verify), so the advice goes to that stage. The old median_h key stays for readers until they move.
>   Overlaps: T-6859, T-7121 (closed briefs' returns, a different outcome_of finding), T-8327, T-8379.
>   DONE-WHEN: with 3 landed lanes at 1 h each and 2 open lanes returned 100 h ago, outcome_of reports a landed median of 1 h and an open median age of 100 h, and the alarm line names the open backlog, not the land :: python3 plugin/tests/run.py test_watchdog
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 3 of brainstorm T-8623 (lens answers: research/brainstorm-20261130-005644). Round 3 is dry (2 grounded new items, under the stop line of 3): of 42 ideas, 2 survive, the rest were already built (T-6064 Read dedupe: Read repeats fell from about 40% to 1-3% a day after 2026-11-23), already filed, or measured and skipped (ready-queue aging: last acceptance to landed is median 0.3 h, p90 1.5 h). Both survivors serve the returned-and-not-landed backlog (62 lanes), which is where builder-done-to-trunk time goes.
> T-8641: RESEARCH: Why 381 builder reports never returned (205 tasks) and why 174 tasks spent over 1 h between landing and done (5,243 h)
>   "its builder has not returned" 261 pilot outcomes and 9 repeat andons; the landed-to-done tail has no established cause.
>   Find: for each, the share caused by Agent-tool builders whose report the lead never read, headless runs that died, lanes remade under a running builder, and closes queued behind a land; name the fix per share.
>   Overlaps: T-5960 T-6966 T-6187.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a research note splits both counts by cause with ledger evidence and files one fix per cause :: sampo research list
## Interpretation
Reading 1: do T-8695, T-8696, T-8641 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8697. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8695: a fake stream ending in result subtype error_max_turns gives the lane stop cause turn_limit with its recovery text, a process killed by SIGKILL gives killed, and an event with no subtype still reads no_report — verify with `python3 plugin/tests/run.py test_session test_lanes`
- [x] T-8696: with 3 landed lanes at 1 h each and 2 open lanes returned 100 h ago, outcome_of reports a landed median of 1 h and an open median age of 100 h, and the alarm line names the open backlog, not the land — verify with `python3 plugin/tests/run.py test_watchdog`
- [x] T-8641: a research note splits both counts by cause with ledger evidence and files one fix per cause — verify with `sampo research list`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the result event already read in plugin/lib/sampo/session.py and the STOP_CAUSES table in lanes.py; fails if the stream drops the subtype before session.py reads it. 2. do less: record the result subtype only, with no new stop causes; likely outcome: the returned-and-stuck backlog still gets the generic recovery and T-8696 is not reached. 3. a new stop cause for every exit kind: fails if events from before the change lack the new fields and read differently from today. Choice 1 (65%): it reuses the existing event and table, and the old-event fallback keeps today's reading.
## Risks and rollback
If the new causes misclassify a real git-state stall, a lane may resume when it should rebuild; undo by removing the four new causes from STOP_CAUSES, which restores today's generic recovery. Events without the new fields keep today's reading, so no stored data changes.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] T-8695: Builder exits record why the builder stopped: turn limit, API error, killed, timeout
2. [x] T-8696: The watchdog's throughput alarm separates landed-lane hours from the age of returned…
3. [x] T-8641: Why 381 builder reports never returned (205 tasks) and why 174 tasks spent over 1 h…
## Resume here
<!-- auto -->
- 2026-11-30T22:28:52Z steps 3/3 done
- git: foreman/T-8697; 1 uncommitted: plugin/lib/sampo/watchdog.py
- touched since last checkpoint: plugin/lib/sampo/watchdog.py
- failures met: tail: option used in invalid context -- 0; sampo: refused: t-0 is l: a builder takes an s or m task; an l task stays in the main thr…; python0: no module named pytest
## Docs impact
none: stop causes are internal to lanes; no user doc describes the run cap
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 20 tests in 15.3s (3 jobs, 16 at a time; slowest: Ticks 1s, Census 0s, Gauges 0s; cpu 13.9 s); 39 more green in the cache / OK [ran] [tree 637ab6ec6e73] [world c30dcdb9a4] (2026-11-30T13:12:01Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 36 tests in 69.9s (27 jobs, 16 at a time; slowest: Land 8s, RefusedStartBlocks 2s, Due 2s; cpu 52.8 s; waited 39 s of 70 s wall for a slot (55%), 314 s summed over jobs; left free slots to others: a priority run 9 s of 70 s wall); 1058 more green in the cache / OK [ran] [tree 637ab6ec6e73] [world c30dcdb9a4] (2026-11-30T13:13:14Z)
- (step 3) `sampo research list` → exit 0 · wave3-intent  2026-09-26  708B  Wave 3 intent audit (fm-reviewer, read-only) over wave3.diff + wave3-stages-ear… / claude-code-capabilities-2026-09-26  2026-09-26  1497B  Claude Code 2.1.280 capabilities for T-0009/T-0012..T-0016 (claude-code-guide a… [ran] [tree 637ab6ec6e73] [world c30dcdb9a4] (2026-11-30T13:13:14Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → ✗ exit 1 · Ran 32 tests in 25.2s (4 jobs, 16 at a time; slowest: Ticks 1s, Census 0s, Gauges 0s; cpu 19.0 s; waited 5 s of 25 s wall for a slot (21%), 11 s summed over jobs; left free slots to others: a priority run 3 s of 25 s wall); 27 more green in the cache / FAILED (1 classes: test_watchdog.Outcome) (start tree + this task's tests) [ran] [tree 637ab6ec6e73] [world c30dcdb9a4] (2026-11-30T13:14:20Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 6.2s (0 jobs, 16 at a time; slowest: ; cpu 5.7 s); 59 more green in the cache / OK [ran] [tree 637ab6ec6e73] [world c30dcdb9a4] (2026-11-30T13:14:20Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes` → ✗ exit 1 · Ran 1054 tests in 469.9s (628 jobs, 16 at a time; slowest: Session 34s, BuilderChores 21s, Land 12s; cpu 584.3 s; waited 424 s of 470 s wall for a slot (90%), 6081 s summed over jobs; left free slots to others: a priority run 87 s of 470 s wall); 81 more green in the cache / FAILED (2 classes: test_session.Session, test_lanes.LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it) (start tree + this task's tests) [ran] [tree 637ab6ec6e73] [world c30dcdb9a4] (2026-11-30T13:23:35Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 36 tests in 80.2s (28 jobs, 16 at a time; slowest: Land 7s, RefusedStartBlocks 2s, UserPromptSubmit 2s; cpu 51.2 s; waited 51 s of 80 s wall for a slot (64%), 539 s summed over jobs; left free slots to others: a priority run 23 s of 80 s wall); 1058 more green in the cache / OK [ran] [tree 637ab6ec6e73] [world c30dcdb9a4] (2026-11-30T13:23:35Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-8697 && timeout 600 python3 plugin/tests/run.py test_watchdog 2>&1 | tail -25` → exit 0 · Ran 61 tests in 14.4s (9 jobs, 16 at a time; slowest: Ticks 1s, Census 0s, Gauges 0s; cpu 13.9 s; left free slots to others: a priority run 1 s of 14 s wall) / OK [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:26:08Z)
- (ac 1) `timeout 1500 python3 plugin/tests/run.py test_session test_lanes test_recover test_watchdog test_lane_stall 2>&1 | tail -40` → exit 0 · Ran 1183 tests in 116.2s (720 jobs, 16 at a time; slowest: RaceEvidence 22s, DesignRace 14s, Land 13s; cpu 614.9 s; waited 81 s of 116 s wall for a slot (70%), 449 s summed over jobs; left free slots to others: a priority run 9 s of 116 s wall); 106 more green in the cache / OK [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:28:40Z)
- (ac 2) `timeout 1500 python3 plugin/tests/run.py test_session test_lanes test_recover test_watchdog test_lane_stall 2>&1 | tail -40` → exit 0 · Ran 1183 tests in 116.2s (720 jobs, 16 at a time; slowest: RaceEvidence 22s, DesignRace 14s, Land 13s; cpu 614.9 s; waited 81 s of 116 s wall for a slot (70%), 449 s summed over jobs; left free slots to others: a priority run 9 s of 116 s wall); 106 more green in the cache / OK [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:28:40Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 36 tests in 25.6s (27 jobs, 16 at a time; slowest: Land 4s, RefusedStartBlocks 2s, Due 1s; cpu 40.4 s); 1060 more green in the cache / OK [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:29:28Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 61 more green in the cache / OK [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:29:34Z)
- (step 3) `sampo research list` → exit 0 · wave3-intent  2026-09-26  708B  Wave 3 intent audit (fm-reviewer, read-only) over wave3.diff + wave3-stages-ear… / claude-code-capabilities-2026-09-26  2026-09-26  1497B  Claude Code 2.1.280 capabilities for T-0009/T-0012..T-0016 (claude-code-guide a… [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:29:35Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes -k run_cause -k a_run_ -k stop -k turn_limit -k killed -k no_report -k headless` → ✗ exit 1 · Ran 63 tests in 19.8s (49 jobs, 16 at a time; slowest: Session 16s, LocalBuilderTimeRun 5s, RefusedStartBlocks 4s; cpu 37.9 s) / FAILED (4 classes: test_lanes.LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it, test_session.Session, test_lanes.LaneRecovery.test_a_run_whose_start_is_megabytes_back_still_reads_its_stop, test_lanes.LaneRecovery.test_a_run_that_wrote_no_exit_line_was_killed_with_its_group) (start tree + this task's tests) [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:30:05Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes -k run_cause -k a_run_ -k stop -k turn_limit -k killed -k no_report -k headless` → exit 0 · Ran 63 tests in 6.3s (49 jobs, 16 at a time; slowest: LocalBuilderTimeRun 5s, RefusedStartBlocks 4s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s; cpu 33.7 s) / OK [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:30:05Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → ✗ exit 1 · Ran 61 tests in 12.9s (9 jobs, 16 at a time; slowest: Ticks 1s, Census 0s, Advice 0s; cpu 13.4 s) / FAILED (2 classes: test_watchdog.Outcome, test_watchdog.Verdict) (start tree + this task's tests) [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:30:25Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 61 more green in the cache / OK [ran] [tree 8fa3c5192777] [world c30dcdb9a4] (2026-11-30T13:30:25Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 36 tests in 43.6s (27 jobs, 16 at a time; slowest: Land 11s, RefusedStartBlocks 2s, UserPromptSubmit 2s; cpu 48.7 s; waited 15 s of 44 s wall for a slot (34%), 140 s summed over jobs); 1062 more green in the cache / OK [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:41:17Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 61 more green in the cache / OK [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:41:24Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes -k run_cause -k a_run_ -k stop -k turn_limit -k killed -k no_report -k headless -k a_start_marker -k relaunched` → ✗ exit 1 · Ran 65 tests in 65.2s (50 jobs, 16 at a time; slowest: Session.test_a_run_records_why_it_stopped 15s, LocalBuilderTimeRun 5s, RefusedStartBlocks 4s; c … l) / FAILED (6 classes: test_lanes.LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it, test_session.Session.test_a_run_records_why_it_stopped, test_lanes.LaneRecovery.test_a_run_whose_start_is_megabytes_back_still_reads_its_stop, test_lanes.LaneRecovery.test_a_run_that_wrote_no_exit_line_was_killed_with_its_group, test_lanes.LaneRecovery.test_a_start_marker_cut_by_a_read_chunk_edge_is_still_found, +1 more) (start tree + this task's tests) [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:43:01Z)
- (step 1) `python3 plugin/tests/run.py test_session test_lanes -k run_cause -k a_run_ -k stop -k turn_limit -k killed -k no_report -k headless -k a_start_marker -k relaunched` → exit 0 · Ran 65 tests in 29.3s (50 jobs, 16 at a time; slowest: RefusedStartBlocks 6s, LocalBuilderTimeRun 5s, LaneRecovery.test_every_stop_cause_has_one_recovery_and_a_scenario_that_classifies_to_it 4s; cpu 38.1 s; waited 27 s of 29 s wall for a slot (91%), 240 s summed over jobs) / OK [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:43:01Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → ✗ exit 1 · Ran 21 tests in 13.0s (2 jobs, 16 at a time; slowest: Outcome 0s, Verdict 0s; cpu 11.5 s); 40 more green in the cache / FAILED (2 classes: test_watchdog.Outcome, test_watchdog.Verdict) (start tree + this task's tests) [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:43:24Z)
- (step 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 61 more green in the cache / OK [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:43:24Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_session test_lanes test_watchdog test_recover 2>&1 | tail -40` → exit 0 · Ran 42 tests in 43.1s (30 jobs, 16 at a time; slowest: Land 12s, RefusedStartBlocks 3s, Due 2s; cpu 54.8 s; waited 12 s of 43 s wall for a slot (27%), 141 s summed over jobs); 1244 more green in the cache / OK [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:45:16Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_session test_lanes test_watchdog test_recover 2>&1 | tail -40` → exit 0 · Ran 42 tests in 43.1s (30 jobs, 16 at a time; slowest: Land 12s, RefusedStartBlocks 3s, Due 2s; cpu 54.8 s; waited 12 s of 43 s wall for a slot (27%), 141 s summed over jobs); 1244 more green in the cache / OK [ran] [tree 7ad3c27a154c] [world c30dcdb9a4] (2026-11-30T13:45:16Z)
- (audit intent) `fm-reviewer pass over the diff (research T-8697-review)` → changes needed: turn_limit relaunch keeps its budget (captured follow-up); the stage-naming LOW is captured as T-8837 [tree 5f63781c3635] (2026-11-30T13:55:21Z)
- (audit adversary) `fm-reviewer pass, adversary lens over session.py and lanes.py run tail` → no HIGH; the $0 command check is clear; 11 destructive sinks are pre-existing outside this diff, not read [tree 5f63781c3635] (2026-11-30T13:55:22Z)
- (audit edge) `fm-reviewer pass, edge lens; cap case fixed test-first (test_a_run_whose_start_is_past_the_read_cap_still_reads_its_stop)` → 8 MiB cap fixed; exit 127 with no subtype: nit, captured as T-8837 [tree 5f63781c3635] (2026-11-30T13:55:23Z)
- (audit operator) `fm-reviewer pass, operator lens; NUMBERS logged` → run-log read: 224.7 ms → 10.6 ms on an 8 MiB capped log; typical 0.3 ms; per-call cache captured as T-8837 [tree 5f63781c3635] (2026-11-30T13:55:23Z)
- (audit maintainer) `fm-reviewer pass, maintainer lens` → one LOW: relaunch test substring check left as is (nit) [tree 5f63781c3635] (2026-11-30T13:55:24Z)
- `python3 plugin/tests/run.py test_lanes -k a_run_whose_start_is_past_the_read_cap` → ✗ exit 1 · Ran 1 tests in 7.6s (1 jobs, 16 at a time; slowest: LaneRecovery 0s; cpu 7.2 s) / FAILED (1 classes: test_lanes.LaneRecovery) (start tree + this task's tests) [ran] [tree 5f63781c3635] [world c30dcdb9a4] (2026-11-30T14:01:19Z)
- `python3 plugin/tests/run.py test_lanes -k a_run_whose_start_is_past_the_read_cap` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneRecovery 0s; cpu 1.6 s) / OK [ran] [tree 5f63781c3635] [world c30dcdb9a4] (2026-11-30T14:01:19Z)
- (ac 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 36 tests in 43.1s (27 jobs, 16 at a time; slowest: Land 11s, RefusedStartBlocks 3s, UserPromptSubmit 2s; cpu 52.7 s; waited 13 s of 43 s wall for a slot (31%), 122 s summed over jobs); 1063 more green in the cache / OK [ran] [tree 5f63781c3635] [world c30dcdb9a4] (2026-11-30T14:02:40Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 16 at a time; slowest: ; cpu 6.0 s); 61 more green in the cache / OK [ran] [tree 5f63781c3635] [world c30dcdb9a4] (2026-11-30T14:02:40Z)
- (ac 3) `sampo research list` → exit 0 · wave3-intent  2026-09-26  708B  Wave 3 intent audit (fm-reviewer, read-only) over wave3.diff + wave3-stages-ear… / claude-code-capabilities-2026-09-26  2026-09-26  1497B  Claude Code 2.1.280 capabilities for T-0009/T-0012..T-0016 (claude-code-guide a… [ran] [tree 5f63781c3635] [world c30dcdb9a4] (2026-11-30T14:02:40Z)
- (audit intent) `fm-reviewer round 1 (5 lenses, research T-8697-review); cap case test-first (red then green); test_session test_lanes test_recover test_watchdog test_lane_stall green (840 + 1127 tests, OK); T-8641 note present in research list` → turn_limit relaunch budget deferred and captured (T-8841) [tree 5f63781c3635] (2026-11-30T14:02:40Z)
- (audit adversary) `fm-reviewer round 1 (5 lenses, research T-8697-review); cap case test-first (red then green); test_session test_lanes test_recover test_watchdog test_lane_stall green (840 + 1127 tests, OK); T-8641 note present in research list` → no HIGH; destructive sinks pre-existing, outside the diff [tree 5f63781c3635] (2026-11-30T14:02:40Z)
- (audit edge) `fm-reviewer round 1 (5 lenses, research T-8697-review); cap case test-first (red then green); test_session test_lanes test_recover test_watchdog test_lane_stall green (840 + 1127 tests, OK); T-8641 note present in research list` → 8 MiB cap fixed test-first (test_a_run_whose_start_is_past_the_read_cap_still_reads_its_stop); exit 127 captured (T-8837) [tree 5f63781c3635] (2026-11-30T14:02:40Z)
- (audit operator) `fm-reviewer round 1 (5 lenses, research T-8697-review); cap case test-first (red then green); test_session test_lanes test_recover test_watchdog test_lane_stall green (840 + 1127 tests, OK); T-8641 note present in research list` → capped scan 224.7 ms -> 10.6 ms; typical 0.3 ms; per-call cache captured (T-8837) [tree 5f63781c3635] (2026-11-30T14:02:40Z)
- (audit maintainer) `fm-reviewer round 1 (5 lenses, research T-8697-review); cap case test-first (red then green); test_session test_lanes test_recover test_watchdog test_lane_stall green (840 + 1127 tests, OK); T-8641 note present in research list` → relaunch test substring check left as a nit [tree 5f63781c3635] (2026-11-30T14:02:40Z)
- (ac 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 683 tests in 215.7s (545 jobs, 16 at a time; slowest: Land 14s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 6s; cpu 475.8 s; waited 180 s of 216 s wall for a slot (83%), 2106 s summed over jobs; left free slots to others: a priority run 22 s of 216 s wall); 416 more green in the cache / OK [ran] [tree 29d37c6fcc50afe320382292507b6594de7768bf] [world c30dcdb9a4] (2026-11-30T14:07:23Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 61 more green in the cache / OK [ran] [tree 29d37c6fcc50afe320382292507b6594de7768bf] [world c30dcdb9a4] (2026-11-30T14:07:23Z)
- (ac 3) `sampo research list` → exit 0 · wave3-intent  2026-09-26  708B  Wave 3 intent audit (fm-reviewer, read-only) over wave3.diff + wave3-stages-ear… / claude-code-capabilities-2026-09-26  2026-09-26  1497B  Claude Code 2.1.280 capabilities for T-0009/T-0012..T-0016 (claude-code-guide a… [ran] [tree 29d37c6fcc50afe320382292507b6594de7768bf] [world c30dcdb9a4] (2026-11-30T14:07:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 29d37c6fcc50] (2026-11-30T14:18:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 29d37c6fcc50] (2026-11-30T14:18:52Z)
- (ac 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 1055 tests in 121.7s (699 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 9s, FoldFollowUp 6s; cpu 557.9 s; waited 94 s of 122 s wall for a slot (77%), 876 s summed over jobs; left free slots to others: a priority run 20 s of 122 s wall); 43 more green in the cache / OK [ran] [tree 5e9a202eedbfd992afcba181dbf8ee6ff7a37994] [world c30dcdb9a4] (2026-11-30T14:21:45Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 61 more green in the cache / OK [ran] [tree 5e9a202eedbfd992afcba181dbf8ee6ff7a37994] [world c30dcdb9a4] (2026-11-30T14:21:45Z)
- (ac 3) `sampo research list` → exit 0 · wave3-intent  2026-09-26  708B  Wave 3 intent audit (fm-reviewer, read-only) over wave3.diff + wave3-stages-ear… / claude-code-capabilities-2026-09-26  2026-09-26  1497B  Claude Code 2.1.280 capabilities for T-0009/T-0012..T-0016 (claude-code-guide a… [ran] [tree 5e9a202eedbfd992afcba181dbf8ee6ff7a37994] [world c30dcdb9a4] (2026-11-30T14:21:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5e9a202eedbf] (2026-11-30T14:28:16Z)
- (ac 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 1051 tests in 1297.5s (741 jobs, 16 at a time; slowest: Land 20s, LaneSay 16s, RaceEvidence.test_pick_is_a_decision_a_ledger_row_and_a_note_in_the_winners_approach 13s; cpu 1130.0 s; waited 1268 s of 1298 s wall for a slot (98%), 17551 s summed over jobs; left free slots to others: a priority run 82 s of 1298 s wall); 30 more green in the cache / OK [ran] [tree dde7ef3c6a751e7d919c7c54d8412cc4bbca4aea] [world c30dcdb9a4] (2026-11-30T19:33:03Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 62 tests in 50.1s (9 jobs, 16 at a time; slowest: Ticks 2s, Census 1s, Gauges 0s; cpu 15.6 s; waited 31 s of 50 s wall for a slot (62%), 130 s summed over jobs; left free slots to others: a priority run 3 s of 50 s wall) / OK [ran] [tree dde7ef3c6a751e7d919c7c54d8412cc4bbca4aea] [world c30dcdb9a4] (2026-11-30T19:33:03Z)
- (ac 3) `sampo research list` → exit 0 · wave3-intent  2026-09-26  708B  Wave 3 intent audit (fm-reviewer, read-only) over wave3.diff + wave3-stages-ear… / claude-code-capabilities-2026-09-26  2026-09-26  1497B  Claude Code 2.1.280 capabilities for T-0009/T-0012..T-0016 (claude-code-guide a… [ran] [tree dde7ef3c6a751e7d919c7c54d8412cc4bbca4aea] [world c30dcdb9a4] (2026-11-30T19:33:03Z)
- (step 3) `python3 plugin/tests/run.py test_lane_stall` → exit 0 · Ran 5 tests in 58.0s (5 jobs, 16 at a time; slowest: LaneStall.test_a_live_lane_with_nothing_new_is_stalled_and_a_fresh_edit_clears_it 6s, LaneStall.test_a_stopped_lane_keeps_its_own_label 6s, LaneStall.test_a_returned_builder_with_commits_and_a_clean_worktree_is_not_stalled 6s; cpu 22.5 s; waited 20 s of 58 s wall for a slot (35%), 100 s summed over jobs) / OK [ran] [tree b406a2433bea] [world c30dcdb9a4] (2026-11-30T22:28:00Z)
- (step 2) `pytest -q -p no:cacheprovider plugin/tests/test_watchdog.py` → exit 0 · .................................................................        [100%] / 65 passed in 2.09s [ran] [tree 182d3b2514ae] [world c30dcdb9a4] (2026-11-30T22:29:12Z)
- (audit intent) `fm-reviewer five-lens pass (research T-8697-review)` → median_h drop recorded as a decision, map updated; turn_limit relaunch bounded by RECOVERIES_MAX, routed to T-8841; AC2 now holds with 2 open lanes (OPEN_MIN_N) [tree 327de0cc66d3] (2026-11-30T22:34:03Z)
- (audit adversary) `fm-reviewer five-lens pass (research T-8697-review)` → none: killpg only on our Popen pid; running runs guarded [tree 327de0cc66d3] (2026-11-30T22:34:04Z)
- (audit edge) `fm-reviewer five-lens pass (research T-8697-review)` → exit line merge fixed with a leading newline + real-wrapper test; stderr past cap filed T-9118 [tree 327de0cc66d3] (2026-11-30T22:34:06Z)
- (audit operator) `fm-reviewer five-lens pass (research T-8697-review)` → stop_causes read cost filed T-9119; no blocking subprocess added on hook paths [tree 327de0cc66d3] (2026-11-30T22:34:07Z)
- (audit maintainer) `fm-reviewer five-lens pass (research T-8697-review)` → fallback result now precedes exit; map entry names the split keys [tree 327de0cc66d3] (2026-11-30T22:34:08Z)
- (step 1) `pytest -q -p no:cacheprovider plugin/tests/test_session.py plugin/tests/test_recover.py plugin/tests/test_lanes.py -k 'LaneRecovery or Session or Recover or run_cause'` → exit 0 · .........                                                                [100%] / 153 passed, 945 deselected in 91.17s (0:01:31) [ran] [tree 327de0cc66d3] [world c30dcdb9a4] (2026-11-30T22:35:45Z)
- (step 3) `python3 plugin/tests/run.py test_lane_stall` → exit 0 · Ran 5 tests in 42.5s (5 jobs, 14 at a time; slowest: LaneStall.test_a_live_lane_with_nothing_new_is_stalled_and_a_fresh_edit_clears_it 5s, LaneStall.test_a_stopped_lane_keeps_its_own_label 5s, LaneStall.test_a_returned_builder_with_commits_and_a_clean_worktree_is_not_stalled 5s; cpu 22.7 s; waited 16 s of 43 s wall for a slot (37%), 33 s summed over jobs) / OK [ran] [tree 327de0cc66d3] [world c30dcdb9a4] (2026-11-30T22:36:29Z)
- (step 2) `pytest plugin/tests/test_watchdog.py -q -p no:cacheprovider -k "backlog or throughput or open_backlog or regression or verdict"` → exit 0 · ................                                                         [100%] / 16 passed, 49 deselected in 0.38s [ran] [tree 327de0cc66d3] [world c30dcdb9a4] (2026-11-30T22:36:49Z)
- (step 2) `python3 -m unittest plugin.tests.test_watchdog` → exit 0 · Ran 65 tests in 40.6s (9 jobs, 14 at a time; slowest: Ticks 2s, Census 1s, Outcome 0s; cpu 15.5 s; waited 24 s of 41 s wall for a slot (58%), 112 s summed over jobs) / OK [ran] [tree 327de0cc66d3] [world c30dcdb9a4] (2026-11-30T22:37:51Z)
- (step 2) `ls -d .venv 2>/dev/null; python3 -m pytest --version 2>&1; python3 -m pytest plugin/tests/test_watchdog.py -q -k "backlog or throughput or open_backlog or regression or verdict" 2>&1` → exit 0 · ................                                                         [100%] / 16 passed, 49 deselected in 0.40s [ran] [tree 327de0cc66d3] [world 3b9327e902] (2026-11-30T22:38:11Z)
- (audit edge) `three review rounds; round 3: exit line kept on its own line (real-wrapper test), fallback result before exit, backlog floor OPEN_MIN_N=2 per AC2, map entry updated; LOWs filed T-9118, T-9119` → merged exit/result line fixed and tested [tree 327de0cc66d3] (2026-11-30T22:38:25Z)
- (audit intent) `three review rounds; round 3: exit line kept on its own line (real-wrapper test), fallback result before exit, backlog floor OPEN_MIN_N=2 per AC2, map entry updated; LOWs filed T-9118, T-9119` → median_h drop recorded; AC2 2-lane backlog met [tree 327de0cc66d3] (2026-11-30T22:38:25Z)
- (ac 1) `python3 plugin/tests/run.py test_session test_lanes` → exit 0 · Ran 1077 tests in 170.5s (769 jobs, 14 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 9s, Say 8s; cpu 589.4 s; waited 113 s of 170 s wall for a slot (66%), 834 s summed over jobs); 7 more green in the cache / OK [ran] [tree 327de0cc66d3cae144cefcc37683d6c91267cead] [world c30dcdb9a4] (2026-11-30T23:16:40Z)
- (ac 2) `python3 plugin/tests/run.py test_watchdog` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 65 more green in the cache / OK [ran] [tree 327de0cc66d3cae144cefcc37683d6c91267cead] [world c30dcdb9a4] (2026-11-30T23:16:40Z)
- (ac 3) `sampo research list` → exit 0 · wave3-intent  2026-09-26  708B  Wave 3 intent audit (fm-reviewer, read-only) over wave3.diff + wave3-stages-ear… / claude-code-capabilities-2026-09-26  2026-09-26  1497B  Claude Code 2.1.280 capabilities for T-0009/T-0012..T-0016 (claude-code-guide a… [ran] [tree 327de0cc66d3cae144cefcc37683d6c91267cead] [world c30dcdb9a4] (2026-11-30T23:16:40Z)
- (audit intent) `builder self-review at tip 5223dc1af3 (three review rounds); lead check: trunk merged, criteria re-run in the lane` → test_watchdog 87 OK; test_lane_stall 5 OK; test_session+test_lanes targeted classes 76 OK; research list shows T8641 note; AC1/AC2/AC3 met [tree 6977f45fb85f] (2026-12-03T15:12:51Z)
- (audit adversary) `builder self-review at tip 5223dc1af3; lead check: trunk merged, criteria re-run in the lane` → read session.py/pilotsig.py/lanes.py diffs as adversary: sh -c wrapper passes argv as positional args (no injection), killpg only on own Popen pid, log marker parse affects only own lane's stop cause; no HIGH/MEDIUM [tree 6977f45fb85f] (2026-12-03T15:12:52Z)
- (audit edge) `builder self-review at tip 5223dc1af3; lead check: trunk merged, criteria re-run in the lane` → exit line on own line, 8 MiB cap, no-exit-line reads killed, OSError start writes 127; tests pass [tree 6977f45fb85f] (2026-12-03T15:12:52Z)
- (audit operator) `builder self-review at tip 5223dc1af3; lead check: trunk merged, criteria re-run in the lane` → capped log scan 224.7 ms to 10.6 ms; no blocking subprocess on hook paths [tree 6977f45fb85f] (2026-12-03T15:12:52Z)
- (audit maintainer) `builder self-review at tip 5223dc1af3; lead check: trunk merged, criteria re-run in the lane` → map entry names the split keys; LOWs filed T-9118, T-9119, T-8837, T-8841 [tree 6977f45fb85f] (2026-12-03T15:12:53Z)
## Log
- 2026-11-30T07:12:43Z created
- 2026-11-30T08:31:01Z planning pass: wrote approach, risks from one model call
- 2026-11-30T09:38:41Z planning pass: wrote dissent from one model call
- 2026-11-30T09:38:55Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/watchdog.py, plugin/lib/sampo/session.py
- 2026-11-30T12:44:13Z lane: ~/.claude/foreman.lanes/T-8697 on foreman/T-8697
- 2026-11-30T12:44:15Z focused
- 2026-11-30T12:44:15Z predicted from its closes: 60 min, 1 attempt(s)
- 2026-11-30T12:49:46Z scope: T-8695's tests live in plugin/tests/test_session.py and test_lanes.py (the stop-cause table test)
- 2026-11-30T12:54:23Z step 2 (T-8696): watchdog outcome_of splits landed hours (landed_median_h) from open backlog age (open_median_h, open_max_h); throughput_note names the open backlog first; scope note: plugin/lib/sampo/watchdog.py and plugin/tests/test_watchdog.py added by this step; test_recover.py also changed for step 1 (HEADLESS_EXIT_SCRIPT assertions) and is logged here
- 2026-11-30T13:29:02Z NUMBERS: none: stop_causes reads at most 1 MiB (then up to the 8 MiB cap) per stopped builder lane, only when no other cause applies
- 2026-11-30T13:35:47Z NUMBERS: _run_tail on an 8 MiB log with no start marker: 63.7 ms per read (5 reads, this machine), only for a stopped lane with no other cause; before the chunk-edge fix each 64 KiB step re-searched the whole buffer (about 528 MiB scanned, computed, not timed)
- 2026-11-30T13:52:54Z NUMBERS: run-log read for a stopped lane (run_stop_of → _run_scan): typical 0.3 ms → 0.3 ms; capped 8 MiB log with no start 224.7 ms → 10.6 ms (synthetic logs, this machine; scan now joins once, not per chunk)
- 2026-11-30T13:52:54Z decision: turn_limit relaunch keeps its argv (the bigger budget or split is the captured follow-up, reviewer's intent finding)
- 2026-11-30T13:52:55Z decision: timeout keeps its cause; no writer yet (exit 124 only), captured as a follow-up
- 2026-11-30T14:01:36Z follow-ups settled: f-840a14f4 captured T-8841
- 2026-11-30T14:01:37Z scope: plugin/tests/test_recover.py changed for T-8695's HEADLESS_EXIT_SCRIPT assertions (step 1); it is a test file for the same stop-cause path
- 2026-11-30T14:03:04Z done
- 2026-11-30T14:03:20Z committed 1bc1ee7874 (8 files)
- 2026-11-30T14:03:38Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T14:29:30Z lane pilot: reviewed at 24b2132f43fc, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:21Z lane pilot: reviewed at 24b2132f43fc, changes needed: waiting for the builder's next commit
- 2026-11-30T17:54:57Z lane pilot: reviewed at 24b2132f43fc, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:21Z lane pilot: reviewed at 24b2132f43fc, changes needed: waiting for the builder's next commit
- 2026-11-30T19:10:32Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T19:48:26Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T20:01:48Z lane pilot: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit
- 2026-11-30T20:03:59Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, unknown): the lane waits for a person
- 2026-11-30T21:04:42Z lane pilot: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit
- 2026-11-30T21:51:35Z lane pilot: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit
- 2026-11-30T21:52:46Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/session.py', 'research/T-8641-builder-returns-and-tail.md']
- 2026-11-30T21:52:48Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/session.py', 'research/T-8641-builder-returns-and-tail.md', 'plugin/lib/sampo/pilotsig.py']
- 2026-11-30T21:52:49Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/session.py', 'research/T-8641-builder-returns-and-tail.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_recover.py']
- 2026-11-30T21:52:50Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/session.py', 'research/T-8641-builder-returns-and-tail.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_pilotsig.py']
- 2026-11-30T21:52:50Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/session.py', 'research/T-8641-builder-returns-and-tail.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_pilotsig.py', 'CHANGELOG.md']
- 2026-11-30T21:52:51Z scope: research note copied into the repo so the review sees T-8641's criterion; pilotsig + its tests for the run-stop relaunch
- 2026-11-30T22:07:46Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/session.py', 'research/T-8641-builder-returns-and-tail.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_pilotsig.py', 'CHANGELOG.md', 'plugin/tests/test_lanes.py', 'plugin/tests/test_session.py', 'plugin/tests/test_watchdog.py']
- 2026-11-30T22:07:48Z scope: the stop-cause and watchdog tests change with the code under review
- 2026-11-30T22:33:29Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/watchdog.py', 'plugin/lib/sampo/session.py', 'research/T-8641-builder-returns-and-tail.md', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_pilotsig.py', 'CHANGELOG.md', 'plugin/tests/test_lanes.py', 'plugin/tests/test_session.py', 'plugin/tests/test_watchdog.py', 'docs/map/files-lib-4.md']
- 2026-11-30T22:33:31Z scope: docs/map/files-lib-4.md — its watchdog entry named the dropped median_h keys (review finding)
- 2026-11-30T22:33:45Z follow-ups settled: f-2e3d4f34 x
- 2026-11-30T22:33:46Z follow-ups settled: f-bf4948c6 x
- 2026-11-30T22:38:54Z done
- 2026-11-30T23:01:46Z land: parked: conflicts with foreman/build: docs/map/files-lib-4.md, plugin/lib/sampo/watchdog.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T23:13:38Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T00:03:08Z blocked: the land parked the lane: merge_conflict; the pilot's findings: reviewed at b051e7a205a3, changes needed: waiting for the builder's next commit; conflict shape: same-line (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T15:12:40Z scope: plugin/tests/test_context_tax.py and plugin/tests/test_parallel.py differ from the lane base only through the trunk merge (foreman/build commits a839afdf9a, 47e03b8fc1); the lane has no net edit to them
## Follow-ups captured
- [captured T-8841] FIX: turn_limit, api_error, killed and timeout stops get their own route (a verify-pass review, one resume for api_error/killed, a bigger turn budget for turn_limit); until then they take the uncommitted recovery (T-8697 decision) (f-840a14f4 folded)
- [x] FEATURE: Builder logs take stderr and stdout alike: past RUN_LOG_CAP (8 MiB) after the start the run's cause reads None; write only the result and exit lines to the scanned log, or cap stderr (T-8697 review) (f-2e3d4f34 folded)
- [x] FEATURE: stop_causes reads up to 8 MiB backward per stopped lane each pass (hooks, triggers): cache run_stop_of by log size and mtime (T-8697 review) (f-bf4948c6 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: build T-8695 alone.** T-8696 is a second, separate brief that was pasted in with it. The change records why a builder stopped. In `plugin/lib/sampo/session.py:153-156`, the result event keeps its `subtype`; the exit event gains `returncode` and `signal`, plus a timeout flag. `STOP_CAUS…
- **Build both T-8695 and T-8696 as one batch.** They come from the same brainstorm round (T-8623). T-8696 splits `outcome_of` in `plugin/lib/sampo/watchdog.py:86` into `landed_median_h`, `landed_p90_h`, `open_median_age_h`, `open_p90_age_h` and `returned_open`. `tick` (`:331`) and `verdict` then jud…
- **Recording-only reading of T-8695.** Persist the subtype, exit code and signal, and map them to the new causes. Leave the routing (review-if-verify-passes, larger turn budget, resume same session once) to T-2354 or T-6966, which own the stop-cause table. The DONE-WHEN tests only the cause and its …
- **Batch with T-8641.** The brief says to batch it with T-8641, the builder report from the tool log. Both touch how `no_report` is derived, so this reading changes the same `stop_causes` branch in one pass.
Approaches:
- **Capture at the source in `session.py`.** When the stream yields `type == "result"`, store `subtype` next to `ok` and `text`. After `proc.wait()`, write an exit event with `returncode`. Derive `signal = -returncode` when it is negative, so SIGKILL gives `signal: 9`. Set `timeout: true` when the se…
- **Classify in `lanes.py` by priority.** In `stop_causes`, check the new evidence first: `error_max_turns` → `turn_limit`, `error_during_execution` or an API error → `api_error`, timeout flag → `timeout`, signal set → `killed`. Fall through to the existing git-state checks (`uncommitted`, `no_report…
- **Add new rows to `STOP_CAUSES` with fields, not branches.** Give each new cause `recovery_text` plus route data: `resume_same_session_once` for `api_error`, `killed` and `timeout`, and `turn_budget_multiplier` or `split` for `turn_limit`. `resume_cause` reads the data. Separately, a verify-passing…
- **Tests.** In `test_session`, add a fake stream ending in `{"type":"result","subtype":"error_max_turns"}` and a fake process with `returncode = -9`. In `test_lanes`, assert `turn_limit` with its text, `killed`, and a subtype-less event still reading `no_report`.
Failure modes:
- **Killed sessions never get an exit event.** A SIGKILL or a timeout raised inside the stream loop can skip the code after the loop. Emitting the exit event in a `finally` around `proc.wait()` prevents this; without it `killed` never appears.
- **Wrong priority order hides the new causes.** If the existing `uncommitted` or `no_report` check runs before the new-field check, the new causes stay invisible. That breaks DONE-WHEN even though the fields are stored.
- **Resume loops.** "Resume the same session once" needs a counter persisted on the lane, for example a `resumed_for` cause in the events. Without it, `api_error` or `killed` can loop forever through `resume_cause`. A `turn_limit` resume that doesn't raise `max_turns` hits the same limit again.
- **Distorted counts.** `error_during_execution` is not always an API error, and it can coexist with a usage limit. Mapping it blindly to `api_error` can shadow the existing `usage_limit` cause. Separately, the review-instead-of-rebuild route can send an uncommitted dirty tree to review if it checks …
## Dissent
- [x] rival reading: **Likeliest: build T-8695 alone.** T-8696 is a second, separate brief that was pasted in with it. The change records why a builder stopped. In `plugin/lib/sampo/session.py:153-156`, the result event keeps its `subtype`; the exit event gains `returncode` and `signal`, plus a timeout flag. `STOP_CAUS… — answered: rejected: T-8695 and T-8696 sit under one returned-and-stuck heading in the task's own brief, and the batch reading is chosen. T-8696 has its own criterion, so it can be split out without touching T-…
- [x] rival reading: **Build both T-8695 and T-8696 as one batch.** They come from the same brainstorm round (T-8623). T-8696 splits `outcome_of` in `plugin/lib/sampo/watchdog.py:86` into `landed_median_h`, `landed_p90_h`, `open_median_age_h`, `open_p90_age_h` and `returned_open`. `tick` (`:331`) and `verdict` then jud… — answered: adopted: they come from the same brainstorm round (T-8623), and T-8696 changes outcome_of, the watchdog's throughput reading, which the same stop-cause work feeds. Rival reading: Build both T-8695 an…
- [x] rival reading: **Recording-only reading of T-8695.** Persist the subtype, exit code and signal, and map them to the new causes. Leave the routing (review-if-verify-passes, larger turn budget, resume same session once) to T-2354 or T-6966, which own the stop-cause table. The DONE-WHEN tests only the cause and its … — answered: rejected: the brief's fix includes routing (review when verify passes, resume once), and DONE-WHEN reads the recovery text, so routing stays in this change; T-2354 and T-6966 are recorded as overlaps…
- [x] rival reading: **Batch with T-8641.** The brief says to batch it with T-8641, the builder report from the tool log. Both touch how `no_report` is derived, so this reading changes the same `stop_causes` branch in one pass. — answered: adopted: both touch how no_report is derived, so doing them in one pass changes the same stop_causes branch once. Rival reading: Batch with T-8641. The brief says to batch it with T-8641, the builder…
- [x] rival approach: **Capture at the source in `session.py`.** When the stream yields `type == "result"`, store `subtype` next to `ok` and `text`. After `proc.wait()`, write an exit event with `returncode`. Derive `signal = -returncode` when it is negative, so SIGKILL gives `signal: 9`. Set `timeout: true` when the se… — answered: adopted: session.py:153-156 is where the subtype is dropped today, and the signal has to be derived from the negative returncode, or SIGKILL never reaches the lane. Rival approach: Capture at the sou…
- [x] rival approach: **Classify in `lanes.py` by priority.** In `stop_causes`, check the new evidence first: `error_max_turns` → `turn_limit`, `error_during_execution` or an API error → `api_error`, timeout flag → `timeout`, signal set → `killed`. Fall through to the existing git-state checks (`uncommitted`, `no_report… — answered: adopted: checking the new evidence first means an old event with no new fields falls through to today's git-state reading, which the brief requires. Rival approach: Classify in lanes.py by priority. …
- [x] rival approach: **Add new rows to `STOP_CAUSES` with fields, not branches.** Give each new cause `recovery_text` plus route data: `resume_same_session_once` for `api_error`, `killed` and `timeout`, and `turn_budget_multiplier` or `split` for `turn_limit`. `resume_cause` reads the data. Separately, a verify-passing… — answered: adopted: the brief asks each cause to carry recovery_text and a route, and data rows keep STOP_CAUSES as the single source that stop_causes and resume_cause both read. Rival approach: Add new rows to…
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- T-8672 [FIX L, blocked, 6 steps] Batch: escapes caught in the lane: class sweeps, scanner registry, drift lints
- decision 2026-11-30: Recommendation: build the round-3 slate (T-8695 builder stop causes, T-8696 watchdog split) in one host with T-8641 (T-8697), and stop brainstorming…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
no test ran a run longer than RUN_LOG_CAP; test_a_run_whose_start_is_past_the_read_cap_still_reads_its_stop now does
## Lessons
- A read cap that ends the start search must not also end the stop read: the run's result and exit are at its end, so read the end when the start is out of reach
## Files touched
- plugin/lib/sampo/session.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_session.py
- plugin/tests/test_lanes.py
- plugin/tests/test_recover.py
- plugin/tests/test_watchdog.py
- plugin/lib/sampo/watchdog.py
- CHANGELOG.md
- plugin/lib/sampo/pilotsig.py
- research/T-8641-builder-returns-and-tail.md
- docs/map/files-lib-4.md
