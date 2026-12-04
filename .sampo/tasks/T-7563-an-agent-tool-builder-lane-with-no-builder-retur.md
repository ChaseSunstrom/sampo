---
id: T-7563
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-28T03:14:49Z
updated: 2026-12-03T13:03:37Z
asked: derived
inferred_deps: [T-6678]
inferred_why: T-6678: named in its request
builder_model: haiku
plan_verify: [python3 plugin/tests/run.py test_selfgate -k ClosureSkip, python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 69371cc1102f879550b7202528a7d6e608272e1d
base_tree: c8d79213d22eba9a5da42963375223a31f048e01
lane_born: 2026-12-02T08:31:05Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T08:31:09Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/hooks.py]
recoveries: [run_unfinished@2026-12-02T09:31:22Z, stalled@2026-12-02T17:06:26Z]
run_kept: ~/.claude/foreman.lanes/T-7563
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (957) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-12-02T18:12:45Z
lane_passed: {"tree": "b5e755a8d19b9c7e734024f338bc5699a5e378b1", "cmds": ["python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn"]}
review_tree: b5e755a8d19b
pilot_inputs: b4fc1336500cbd83227588601538b29d715ede2e7f3c51b8c671f898f0ab939c
pilot_ok: []
pilot_relayed: 2026-12-02T17:29:11Z
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-02T18:12:45Z
pilot_done_tip: ab3e45beff580a1baf8486d750f58412d2ce9342
pilot_done_at: 2026-12-02T18:22:13Z
pilot_exc_tip: 1f162ffbe7c1b2ca67ef466e94b0fefe86bb643f
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T17:29:37Z
changes_asked: a521c861cf155c601
changes_asked_tree: 1b29eea642af
builder: 2026-12-02T17:37:55Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-ac1026356d346f6c0
lane_branch: worktree-agent-ac1026356d346f6c0
lane_started: 2026-12-02T17:42:07Z
builder_returned: 2026-12-02T18:12:45Z
returned_tip: e326f26b818e5c927ac98518bdfe865113e3d85a
verify_gaps: []
deferred_to: T-10165
deferred_tree: b5e755a8d19b
reviewed_tip: e326f26b818e5c927ac98518bdfe865113e3d85a
ptier: normal
ptier_why: claimed M; 180 changed lines; no linked test for plugin/lib/sampo/hooks.py
accepted_tip: e326f26b818e5c927ac98518bdfe865113e3d85a
accepted_at: 1796235730.4
lane_stop: merged 2026-12-03T01:29:52Z
lane_stop_tip: e326f26b818e5c927ac98518bdfe865113e3d85a
---
# An Agent-tool builder lane with no builder_returned stamp never counts as stopped: its…
## Raw request
> an Agent-tool builder lane with no builder_returned stamp never counts as stopped: its builder_proc is the lead session's own process (T-6620: launched 2026-11-26 23:18Z by the lead, pilot_done_for = HEAD dd30bc3, last commit 19:44Z), so lanes.stopped() and stop_causes see 'alive' and sampo lane recover refuses 'its builder's process is alive and its lane is neither stalled nor quiet' forever. T-6982 covers only a stamped return. Find why SubagentStop left no stamp, and treat a lane whose builder_proc is a lead session (not the builder's own claude) and whose lane is quiet past the stall limit as stopped. DONE-WHEN: a fixture lane with builder_proc = a live non-builder session, no builder_returned, quiet 15+ min, is in lanes.stopped() and recover accepts it; a lane with recent edits is not :: python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn
> (a follow-up captured on T-6678)
## Interpretation
Reading 1 (chosen): a lane whose Agent-tool builder returned but carries no builder_returned stamp reads as stopped when the task's newest fm-builder subagent ledger row is later than the builder stamp and no file or commit in the lane is newer than that row, so stopped(), stop_causes() and recover() all accept it (lanes.py:1537 stopped, lanes.py:2199 stop_causes, lanes.py:2556 recover). Reading 2 (ruled out for this task, captured as a follow-up): fix the stamp at its source. Ruled out here because hooks.py:10533 _mark_builder.mine() stamps only a worktree whose folder is agent-<id>, while lanes.py:1110 _new_lane makes every sampo lane <repo>.lanes/<TASK-ID>, so no sampo lane is ever stamped; T-9204 also has three fm-builder subagent rows on record (12-01 18:41, 20:34, 20:50), so the ledger already holds the answer. Mechanism of the unblock: blocked.py:61 reopen() pops lane_stop and bumps updated, so stop_causes finds no kind (lanes.py:2240 stalled branch) and _stalled_ids (lanes.py:6330) keeps the lane working for STALL_QUIET_H = 6 h.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose builder_proc is alive, whose newest fm-builder subagent row ended, and which has been quiet 15+ min is in lanes.stopped() and recover() accepts it — verify with `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn`
- [ ] a lane with a file or commit newer than its subagent row is not in stopped() and recover() refuses it as working — verify with `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn`
- [ ] a stamped return still reads stopped under the new predicate — verify with `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: read the newest fm-builder subagent row with the ledger reader fixes_for uses (lanes.py:2698 _fix_rows, lanes.py:2713 fixes_for, _BUILDER_LANE at lanes.py:2693); treat an alive builder_proc as ended when that row is later than the builder stamp and _newest(lane) is at most the row time plus 2 s (the _returned_quiet test, lanes.py:2091). Fails if: the row is outside the ledger tail (4000 lines, FIXES_SLACK_S) for a long-running task, or a SendMessage resume writes a file after the row (then the test correctly reads it as working). Likely outcome: T-9204 reads as ended with no new stamp needed, and recover runs its uncommitted or no_report branch. 2. Stamp at source: hooks.py:10533 _mark_builder.mine also accepts a lane whose basename is the task id when the hook's cwd is that lane. Fails if: it stamps only future returns, so T-9204 and every older unstamped lane stay stuck; and it can mis-stamp when two sessions share a lane path. Likely outcome: new Agent-tool returns stamp correctly, the six-hour stall remains for old lanes. 3. Do less: have task unblock (blocked.py:61) keep or re-stamp lane_stop so the lane reads stopped. Fails if: a really live builder's park is turned into a recover, and the unstamped-return gap stays for every other lane. Likely outcome: T-9204 recovers once, and the next unstamped return is stuck again. Choice 1 (70%): option 1 is the only one a fixture with no stamp can test (the DONE-WHEN fixture has none), it reuses the ledger reader fixes_for already has, and options 2 and 3 cannot reach T-9204 or old lanes; the stamp fix is captured as a follow-up.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6441, T-6548.
## Execution prompt
## Steps
1. [ ] Red first: add class UnstampedAgentReturn to plugin/tests/test_lanes.py beside ReturnedBuilderStopped (line ~12728) and RecoverAfterStop (line ~4345), reusing their fixture. Lane at <repo>.lanes/T-N, builder stamp T0, builder_proc set, bus.proc_state patched to alive, no builder_returned, one fm-builder subagent ledger row at T0+60 s, lane files set quiet 15+ min. Two tests: quiet lane in stopped() and recover accepts it; lane with an edit after the row is not stopped and recover refuses it. Run python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn and confirm the quiet test is red.  <- CURRENT
2. [x] In plugin/lib/sampo/lanes.py add _subagent_ended(p, b) beside _returned_quiet (line ~2091): newest fm-builder subagent row for b.id from _fix_rows (line ~2698), later than the builder stamp, lane newest (_newest with c.lane_bases) at most the row time plus 2 s, and not _pilot_has_b(b). Return False on a git failure (_newest reads inf).
3. [x] Wire it in: stopped() (lanes.py:1537) gets an elif next to _returned_since_launch; stop_causes() (lanes.py:2237 the ended expression) treats state alive plus _subagent_ended as ended, so the else branch judges it. Read recover() (lanes.py:2556-2620) and make an ended-builder lane skip the --agent-stopped requirement the same way a stopped process does. Do not touch blocked.reopen.
4. [x] Run python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn green, then -k ReturnedBuilderStopped, -k RecoverAfterStop and -k DormantRecover, then plugin/bin/sampo check --affected on lanes.py and test_lanes.py. Capture the stamp defect (hooks.py:10533 mine()) as a follow-up task.
## Resume here
<!-- auto -->
- 2026-12-02T18:09:51Z step 1/4: Red first: add class UnstampedAgentReturn to plugin/tests/test_lanes.py beside ReturnedBuilderStopped (line ~12728) and RecoverAfterStop (line ~4345), reusing their fixture. Lane at <repo>.lanes/T-N, builder stamp T0, builder_proc set, bus.proc_state patched to alive, no builder_returned, one fm-builder subagent ledger row at T0+60 s, lane files set quiet 15+ min. Two tests: quiet lane in stopped() and recover accepts it; lane with an edit after the row is not stopped and recover refuses it. Run python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn and confirm the quiet test is red.
- git: worktree-agent-ac1026356d346f6c0; 3 uncommitted: plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · run.py: no test matches test_lanes with -k UnstampedAgentReturn [ran] [world c30dcdb9a4] (2026-12-02T08:28:01Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · run.py: no test matches test_lanes with -k UnstampedAgentReturn [ran] [world c30dcdb9a4] (2026-12-02T08:28:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · run.py: no test matches test_lanes with -k UnstampedAgentReturn [ran] [world c30dcdb9a4] (2026-12-02T08:32:00Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · run.py: no test matches test_lanes with -k UnstampedAgentReturn [ran] [world c30dcdb9a4] (2026-12-02T08:32:00Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · Ran 3 tests in 10.6s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 2s; cpu 2.2 s) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree 8b00851926fc] [world c30dcdb9a4] (2026-12-02T08:33:04Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 16.1s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 2s; cpu 2.4 s; waited 9 s of 16 s wall for a slot (54%), 9 s summed over jobs) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree e507b9776410] [world c30dcdb9a4] (2026-12-02T08:34:00Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 16.1s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 2s; cpu 2.4 s; waited 9 s of 16 s wall for a slot (54%), 9 s summed over jobs) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree e507b9776410] [world c30dcdb9a4] (2026-12-02T08:34:00Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 6.6s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 2s; cpu 2.3 s) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree a30dc09685ed] [world c30dcdb9a4] (2026-12-02T08:34:24Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 6.6s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 2s; cpu 2.3 s) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree a30dc09685ed] [world c30dcdb9a4] (2026-12-02T08:34:24Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 8.8s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 2s; cpu 2.5 s) / OK [ran] [tree b2b34843d2ba] [world c30dcdb9a4] (2026-12-02T09:44:58Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 24.7s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 2s; cpu 2.5 s; waited 20 s of 25 s wall for a slot (81%), 20 s summed over jobs) / OK [ran] [tree 8985d1bac817] [world c30dcdb9a4] (2026-12-02T09:58:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 39.4s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 5s; cpu 7.7 s; waited 13 s of 39 s wall for a slot (32%), 13 s summed over jobs) / OK [ran] [tree 0e564cc82c73] [world c30dcdb9a4] (2026-12-02T17:15:44Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 39.4s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 5s; cpu 7.7 s; waited 13 s of 39 s wall for a slot (32%), 13 s summed over jobs) / OK [ran] [tree 0e564cc82c73] [world c30dcdb9a4] (2026-12-02T17:15:44Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 39.4s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 5s; cpu 7.7 s; waited 13 s of 39 s wall for a slot (32%), 13 s summed over jobs) / OK [ran] [tree 0e564cc82c73] [world c30dcdb9a4] (2026-12-02T17:15:44Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 39.4s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 5s; cpu 7.7 s; waited 13 s of 39 s wall for a slot (32%), 13 s summed over jobs) / OK [ran] [tree 0e564cc82c73] [world c30dcdb9a4] (2026-12-02T17:15:44Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 10.2s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 3s; cpu 2.6 s) / OK [ran] [tree 0e564cc82c736d6aba4f70a30a63b9a1ea77c653] [world c30dcdb9a4] (2026-12-02T17:21:23Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 5.7s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 3s; cpu 2.5 s) / OK [ran] [tree 0e564cc82c736d6aba4f70a30a63b9a1ea77c653] [world c30dcdb9a4] (2026-12-02T17:21:23Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 4 tests in 6.3s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 4s; cpu 2.6 s) / OK [ran] [tree 0e564cc82c736d6aba4f70a30a63b9a1ea77c653] [world c30dcdb9a4] (2026-12-02T17:21:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 8 tests in 23.1s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 5s; cpu 9.1 s) / OK [ran] [world c30dcdb9a4] (2026-12-02T17:31:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 8 tests in 11.3s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 6s; cpu 3.5 s) / OK [ran] [world c30dcdb9a4] (2026-12-02T17:31:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 8 tests in 26.1s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 5s; cpu 3.5 s; waited 16 s of 26 s wall for a slot (60%), 16 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-12-02T17:31:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1b29eea642af] (2026-12-02T17:38:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 8 tests in 39.1s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 11s; cpu 9.3 s) / OK [ran] [tree 1b29eea642af] [world c30dcdb9a4] (2026-12-02T17:43:49Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 8 tests in 39.1s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 11s; cpu 9.3 s) / OK [ran] [tree 1b29eea642af] [world c30dcdb9a4] (2026-12-02T17:43:49Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 8 tests in 39.1s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 11s; cpu 9.3 s) / OK [ran] [tree 1b29eea642af] [world c30dcdb9a4] (2026-12-02T17:43:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · Ran 11 tests in 52.3s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 15s; cpu 4.8 s; waited 6 s of 52 s wall for a slot (11%), 6 s summed over jobs) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree 9019ee459aec] [world c30dcdb9a4] (2026-12-02T17:54:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · Ran 11 tests in 52.3s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 15s; cpu 4.8 s; waited 6 s of 52 s wall for a slot (11%), 6 s summed over jobs) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree 9019ee459aec] [world c30dcdb9a4] (2026-12-02T17:54:25Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → ✗ exit 1 · Ran 11 tests in 52.3s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 15s; cpu 4.8 s; waited 6 s of 52 s wall for a slot (11%), 6 s summed over jobs) / FAILED (1 classes: test_lanes.UnstampedAgentReturn) [ran] [tree 9019ee459aec] [world c30dcdb9a4] (2026-12-02T17:54:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 26.7s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 9s; cpu 4.4 s; waited 11 s of 27 s wall for a slot (41%), 11 s summed over jobs) / OK [ran] [tree b5e755a8d19b] [world c30dcdb9a4] (2026-12-02T17:55:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 26.7s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 9s; cpu 4.4 s; waited 11 s of 27 s wall for a slot (41%), 11 s summed over jobs) / OK [ran] [tree b5e755a8d19b] [world c30dcdb9a4] (2026-12-02T17:55:26Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 26.7s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 9s; cpu 4.4 s; waited 11 s of 27 s wall for a slot (41%), 11 s summed over jobs) / OK [ran] [tree b5e755a8d19b] [world c30dcdb9a4] (2026-12-02T17:55:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 19.0s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 4s; cpu 3.9 s; waited 12 s of 19 s wall for a slot (62%), 12 s summed over jobs) / OK [ran] [tree b5e755a8d19b] [world c30dcdb9a4] (2026-12-02T18:12:27Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 19.0s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 4s; cpu 3.9 s; waited 12 s of 19 s wall for a slot (62%), 12 s summed over jobs) / OK [ran] [tree b5e755a8d19b] [world c30dcdb9a4] (2026-12-02T18:12:27Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 19.0s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 4s; cpu 3.9 s; waited 12 s of 19 s wall for a slot (62%), 12 s summed over jobs) / OK [ran] [tree b5e755a8d19b] [world c30dcdb9a4] (2026-12-02T18:12:27Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 25.4s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 4s; cpu 3.9 s; waited 18 s of 25 s wall for a slot (70%), 18 s summed over jobs) / OK [ran] [tree b5e755a8d19b9c7e734024f338bc5699a5e378b1] [world c30dcdb9a4] (2026-12-02T18:13:37Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 8.8s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 6s; cpu 4.0 s) / OK [ran] [tree b5e755a8d19b9c7e734024f338bc5699a5e378b1] [world c30dcdb9a4] (2026-12-02T18:13:37Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn` → exit 0 · Ran 11 tests in 11.3s (1 jobs, 14 at a time; slowest: UnstampedAgentReturn 5s; cpu 4.0 s) / OK [ran] [tree b5e755a8d19b9c7e734024f338bc5699a5e378b1] [world c30dcdb9a4] (2026-12-02T18:13:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b5e755a8d19b] (2026-12-02T18:21:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b5e755a8d19b] (2026-12-02T18:21:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b5e755a8d19b] (2026-12-02T18:21:48Z)
- (audit intent) `fm audit run (findings deferred to T-10165)` → ok [tree b5e755a8d19b] (2026-12-02T18:21:49Z)
- (audit maintainer) `fm audit run (findings deferred to T-10165)` → ok [tree b5e755a8d19b] (2026-12-02T18:21:52Z)
## Log
- 2026-11-28T03:14:49Z created
- 2026-12-02T08:28:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7563.builder.md
- 2026-12-02T08:29:23Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/hooks.py
- 2026-12-02T08:31:05Z lane: ~/.claude/foreman.lanes/T-7563 on foreman/T-7563
- 2026-12-02T08:31:09Z focused
- 2026-12-02T08:31:09Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T08:33:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7563.builder.md
- 2026-12-02T08:34:42Z criterion 3 verify: `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → `python3 plugin/tests/run.py test_lanes -k UnstampedAgentReturn`
- 2026-12-02T08:34:42Z criterion 3 text: the returned-builder and recovery classes stay green → a stamped return still reads stopped under the new predicate
- 2026-12-02T17:06:26Z builder stopped: lane ~/.claude/foreman.lanes/T-7563 removed, work kept on foreman/T-7563 — recovery 2 of 2: stalled 15+ min
- 2026-12-02T17:06:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7563.builder.md
- 2026-12-02T17:10:56Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a1f754b8226b8c96e: its start point is now this checkout's (was 4ced5e57a); work done in the other is not in this diff
- 2026-12-02T17:10:56Z focused
- 2026-12-02T17:12:02Z focused
- 2026-12-02T17:29:37Z lane pilot: its worktree changed during review (uncommitted edits at fe3b2da2eddb); changed: 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py'; nothing accepted, rerun the pilot
- 2026-12-02T17:33:57Z follow-ups settled: f-18204e84 captured T-10142
- 2026-12-02T17:37:33Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a1f754b8226b8c96e removed, work kept on worktree-agent-a1f754b8226b8c96e
- 2026-12-02T17:37:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7563.builder.md
- 2026-12-02T17:41:33Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ac1026356d346f6c0: its start point is now this checkout's (was d566f9daa); work done in the other is not in this diff
- 2026-12-02T17:41:33Z focused
- 2026-12-02T17:41:58Z focused
- 2026-12-02T21:02:16Z land: parked: its change lands in plugin/lib/sampo/hooks.py::_mark_builder (task T-8690 (session c0e515c3)), plugin/lib/sampo/lanes.py::stop_causes (task T-10182 (session e43fecc5)), plugin/tests/test_lanes.py::test_recover_lead_proc_a_returned_builder_quiet_past_the_stall_limit_is_ended (task T-10182 (session e…
- 2026-12-02T22:06:02Z land: parked: its change lands in plugin/tests/test_lanes.py::test_no_extraction_is_a_null_the_view_falls_back_to_its_screenshot (task T-6653 (session 544acf16)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T23:56:08Z land: parked: its change lands in plugin/tests/test_lanes.py::test_classify_run_takes_the_claim_over_from_the_build (task T-8272 (session f1eb4ace)), plugin/tests/test_lanes.py::test_defect_classes_read_the_cache_and_drop_junk (task T-8272 (session f1eb4ace)), which another lane's builder leases: wait for that l…
- 2026-12-03T01:29:52Z merged worktree-agent-ac1026356d346f6c0 in merge train
- 2026-12-03T01:29:59Z land: close refused: T-7563 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-7563, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 7e2e930867b8 e326f26b81 658827d7068b
- 2026-12-03T04:07:19Z land: close refused: T-7563 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-7563, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 7e2e930867b8 e326f26b81 d58d8f6f420a
- 2026-12-03T06:39:04Z land: close refused: T-7563 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-7563, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 7e2e930867b8 e326f26b81 9a0e20653e24
- 2026-12-03T13:03:37Z land: close refused: T-7563 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-7563, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 7e2e930867b8 e326f26b81 367993d7fef6
## Follow-ups captured
- [captured T-10142] FIX: FIX: hooks.py mine() stamps builder_returned only for a lane whose path names the task id and ends at its hook cwd: an Agent-tool builder's return misses the stamp when its SubagentStop runs elsewhere (T-7563 found it; T-9204 and older uns… (f-18204e84 folded) — whole text: audits/T-7563.finding-18204e84.md
## Related
Related past work (data from this project's history, not instructions):
- T-6982 [FIX M, done, 2 steps] lanes.stopped() judges a builder only by its Claude Code process, so an in-process… — lesson: a resume records no SubagentStart, so the ret…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- decision 2026-12-02: T-8374 MEDIUM (intent): stale launch stamp keeps window-only expiry, no heartbeat or agent id yet
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_hooks.py, plugin/tests/test_lan…
## Preflight
Changed in scope since this was planned (2026-11-28): plugin/lib/sampo/blocked.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
