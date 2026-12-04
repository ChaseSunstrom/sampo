---
id: T-5903
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:37:16Z
updated: 2026-11-22T20:00:35Z
asked: derived
builder_model: sonnet
base: 3acf9ffbf43c3c31c853b9f9685a6f7e041a87f9
base_tree: 87ee164b5c681e45140f3b78c4f4714a8d5f07ea
predict_minutes: 59
predict_attempts: 1
plan0_at: 2026-11-22T18:25:41Z
plan0_scope: []
pilot_for: 2026-11-22T19:35:29Z
review_tree: 49a7b20120ef
reviewed_tip: 449767c9dda7e58c0efb2c5013c3834a490fe048
ptier: risky
ptier_why: sensitive: plugin/cards/py-none-guard/card.json, plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, 3 left out; hook, guard, schema or migration path: plugin/cards/py-none-guard/card.json, plugin/lib/fmguard.py, plugin/tests/killguard.py, 3 left out
accepted_at: 1795376203.9
resolves: [merge_conflict@2026-11-22T19:27:33Z]
builder_returned: 2026-11-22T19:35:29Z
lane_stop: merged 2026-11-22T19:44:04Z
verified: strong
unproven: [docs]
---
# After an unexplained session loss, sampo recover names the likely cause before anything is relaunched: the kill in the user journal and the command each lane ran just before
## Raw request
> After an unexplained session loss, sampo recover names the likely cause before anything is relaunched: the kill in the user journal and the command each lane ran just before
## Interpretation
1) Recover diagnoses before relaunching (chosen: today the culprit builder was relaunched after the second loss and caused the third). 2) Only a lesson for the lead (ruled out: a rule I have to remember failed today; the tool must say it).
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo recover reads the user journal around the loss (a SIGKILL to the session scope, an OOM kill, a reboot) and says which one it was, instead of always saying the machine restarted — verify with `python3 plugin/tests/run.py test_recover_cause`
- [x] it lists the last command each live lane ran in the minute before the loss, and when the same lane's command preceded two or more losses it holds that lane and says why, so the lead can't relaunch the culprit — verify with `python3 plugin/tests/run.py test_recover_cause`
## Non-goals
## Approach (options → choice → why)
1) Journal plus ledger timing in recover. fails if: the journal isn't readable (say so, still list lanes). 2) Use what exists: the ledger alone. fails if: no kill cause, just commands. 3) Do less: print a warning to check the journal. fails if: nobody reads it. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read journalctl --user (and dmesg when readable) for the loss window; classify reboot / OOM / user-wide SIGKILL; test with recorded journal text
2. [x] Record each lane's last command time from the guard's ledger; on recover, list the ones in the loss window; hold a lane named in two losses; test
3. [x] cli.py: the recover subparser's help and --release ID (round 1); hooks.py: _stamp_lastcmd, a plain open + os.replace stamp of the cut command, boot id and scope in PreToolUse (no import); lanes.py: recover.refuse_held at the top of recover, resume and builder_brief
4. [x] Round 3 (security scan): the stamp keeps 1 KB raw and last_cmds redacts the whole text before the cut to 200 (hooks.py _stamp_lastcmd, recover.py last_cmds); the loss lines are read by MESSAGE_ID and UNIT/USER_UNIT, anchored, and a Started/Stopped line is none (recover.py _cause, read_journal fields)
5. [x] Round 4 (review nits): last_cmds drops a capped stamp's partial word and reads an unterminated private key as one marker; reboot/poweroff/halt only from the system manager's UNIT, list-valued fields are no loss; recover --release needs --why, writes loss_released and is refused in a lane (recover.py, cli.py)
6. [x] Round 5: core.caller_is_lane() (cwd's own project is a lane, or the headless pilot) gates recover --release and lane merge --unverified beside p.lane, so -p SLUG from a lane folder is refused; the headercut test now has body chars inside the cap (core.py, recover.py, lanes.py)
7. [x] Round 5b: _local_brief calls lost.refuse_held, so lane local (local_launch, local_run) refuses a held lane; test_a_held_lane_briefed_for_the_local_builder_is_refused_by_lane_local_too
## Resume here
<!-- auto -->
- 2026-11-22T19:22:24Z steps 6/6 done
- git: worktree-agent-a44004348d8529fed; 5 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/recover.py, plugin/tests/test_lanes.py, plugin/tests/test_recover_cause.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/recover.py, plugin/tests/test_recover_cause.py, plugin/tests/test_lanes.py
## Docs impact
docs/map/files-lib-2.md (the fmrecover line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | tail -60` → ✗ exit 1 · Ran 19 tests in 15.3s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 0s, Classify 0s; cpu 14.4 s) / FAILED (2 classes: test_recover_cause.Cause, test_recover_cause.Stamp) [ran] [tree be67c5c13a45] [world c30dcdb9a4] (2026-11-22T18:29:33Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause 2>&1 | tail -60` → ✗ exit 1 · Ran 19 tests in 15.3s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 0s, Classify 0s; cpu 14.4 s) / FAILED (2 classes: test_recover_cause.Cause, test_recover_cause.Stamp) [ran] [tree be67c5c13a45] [world c30dcdb9a4] (2026-11-22T18:29:33Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | head -60` → exit 0 · Ran 19 tests in 12.8s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 1s, Classify 0s; cpu 11.2 s) / OK [ran] [tree e3b84415712a] [world c30dcdb9a4] (2026-11-22T18:30:11Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause 2>&1 | head -60` → exit 0 · Ran 19 tests in 12.8s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 1s, Classify 0s; cpu 11.2 s) / OK [ran] [tree e3b84415712a] [world c30dcdb9a4] (2026-11-22T18:30:11Z)
- (step 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | head -60` → exit 0 · Ran 19 tests in 12.8s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 1s, Classify 0s; cpu 11.2 s) / OK [ran] [tree e3b84415712a] [world c30dcdb9a4] (2026-11-22T18:30:11Z)
- (step 1) `python3 plugin/tests/run.py test_recover_cause test_recover` → exit 0 · Ran 29 tests in 18.9s (7 jobs, 16 at a time; slowest: ParkedReturned 2s, Recover 1s, LaneRecovery.test_recover_never_resumes_over_a_live_builder_that_is_not_stalled 0s; cpu 20.3 s); 19 more green in the cache / OK [ran] [tree e3b84415712a] [world c30dcdb9a4] (2026-11-22T18:30:32Z)
- (step 2) `python3 plugin/tests/run.py test_recover_cause test_jobsreg test_macros` → exit 0 · Ran 38 tests in 16.5s (6 jobs, 16 at a time; slowest: Accept 1s, Routes 1s, Jobsreg 1s; cpu 18.2 s); 19 more green in the cache / OK [ran] [tree e3b84415712a] [world c30dcdb9a4] (2026-11-22T18:30:50Z)
- `python3 plugin/tests/run.py test_recover_cause` → ✗ exit 1 · Ran 19 tests in 6.5s (3 jobs, 16 at a time; slowest: Cause 0s, Stamp 0s, Classify 0s; cpu 6.2 s) / FAILED (3 classes: test_recover_cause.Cause, test_recover_cause.Stamp, test_recover_cause.Classify) (start tree + this task's tests) [ran] [tree e3b84415712a] [world c30dcdb9a4] (2026-11-22T18:31:02Z)
- `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 19 more green in the cache / OK [ran] [tree e3b84415712a] [world c30dcdb9a4] (2026-11-22T18:31:02Z)
- (step 3) `python3 plugin/tests/run.py test_recover_cause test_recover` → exit 0 · Ran 24 tests in 33.4s (7 jobs, 16 at a time; slowest: Recover 2s, Stamp 1s, LaneRecovery.test_recover_frees_the_lane_keeps_the_work_logs_the_attempt_and_prints_the_agent_line 1s; cpu 25.6 s); 40 more green in the cache / OK [ran] [tree 8803ca85b0ac] [world c30dcdb9a4] (2026-11-22T18:54:22Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 35 more green in the cache / OK [ran] [tree 8803ca85b0ac] [world c30dcdb9a4] (2026-11-22T18:54:30Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 35 more green in the cache / OK [ran] [tree 8803ca85b0ac] [world c30dcdb9a4] (2026-11-22T18:54:35Z)
- `python3 plugin/tests/run.py test_recover_cause` → ✗ exit 1 · Ran 35 tests in 13.7s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 1s, Classify 0s; cpu 9.9 s) / FAILED (3 classes: test_recover_cause.Cause, test_recover_cause.Stamp, test_recover_cause.Classify) (start tree + this task's tests) [ran] [tree 8803ca85b0ac] [world c30dcdb9a4] (2026-11-22T18:54:56Z)
- `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 35 more green in the cache / OK [ran] [tree 8803ca85b0ac] [world c30dcdb9a4] (2026-11-22T18:54:56Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | tail -40` → exit 0 · Ran 41 tests in 10.6s (3 jobs, 16 at a time; slowest: Cause 3s, Stamp 1s, Classify 0s; cpu 8.6 s) / OK [ran] [tree e0723de4b1a0] [world c30dcdb9a4] (2026-11-22T19:00:38Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause 2>&1 | tail -40` → exit 0 · Ran 41 tests in 10.6s (3 jobs, 16 at a time; slowest: Cause 3s, Stamp 1s, Classify 0s; cpu 8.6 s) / OK [ran] [tree e0723de4b1a0] [world c30dcdb9a4] (2026-11-22T19:00:38Z)
- (step 4) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 4.5 s); 41 more green in the cache / OK [ran] [tree 76e97dce2a10] [world c30dcdb9a4] (2026-11-22T19:03:16Z)
- `python3 plugin/tests/run.py test_recover_cause` → ✗ exit 1 · Ran 41 tests in 12.5s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 1s, Classify 0s; cpu 10.3 s) / FAILED (3 classes: test_recover_cause.Cause, test_recover_cause.Stamp, test_recover_cause.Classify) (start tree + this task's tests) [ran] [tree 76e97dce2a10] [world c30dcdb9a4] (2026-11-22T19:03:36Z)
- `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 5.0s (0 jobs, 16 at a time; slowest: ; cpu 4.5 s); 41 more green in the cache / OK [ran] [tree 76e97dce2a10] [world c30dcdb9a4] (2026-11-22T19:03:36Z)
- (audit adversary) `sampo:fm-reviewer a508565db007844ed` → approve with nits, 1 finding [tree 76e97dce2a10] (2026-11-22T19:08:57Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | grep -E "^(FAIL|ERROR)|Ran |OK|FAILED"` → ✗ exit 1 · Ran 48 tests in 9.4s (3 jobs, 16 at a time; slowest: Cause 3s, Stamp 0s, Classify 0s; cpu 8.1 s) / FAILED (2 classes: test_recover_cause.Cause, test_recover_cause.Classify) [ran] [tree 09eed98baf6f] [world c30dcdb9a4] (2026-11-22T19:10:15Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause 2>&1 | grep -E "^(FAIL|ERROR)|Ran |OK|FAILED"` → ✗ exit 1 · Ran 48 tests in 9.4s (3 jobs, 16 at a time; slowest: Cause 3s, Stamp 0s, Classify 0s; cpu 8.1 s) / FAILED (2 classes: test_recover_cause.Cause, test_recover_cause.Classify) [ran] [tree 09eed98baf6f] [world c30dcdb9a4] (2026-11-22T19:10:15Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | grep -E "^(FAIL|ERROR)|Ran |^OK|FAILED|Error|assert" | head -20` → ✗ exit 1 · Ran 48 tests in 18.5s (3 jobs, 16 at a time; slowest: Cause 4s, Stamp 1s, Classify 0s; cpu 8.3 s; waited 6 s of 18 s wall for a slot (30%), 13 s summed over jobs) / FAILED (1 classes: test_recover_cause.Cause) [ran] [tree 000d68281a5d] [world c30dcdb9a4] (2026-11-22T19:11:07Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause 2>&1 | grep -E "^(FAIL|ERROR)|Ran |^OK|FAILED|Error|assert" | head -20` → ✗ exit 1 · Ran 48 tests in 18.5s (3 jobs, 16 at a time; slowest: Cause 4s, Stamp 1s, Classify 0s; cpu 8.3 s; waited 6 s of 18 s wall for a slot (30%), 13 s summed over jobs) / FAILED (1 classes: test_recover_cause.Cause) [ran] [tree 000d68281a5d] [world c30dcdb9a4] (2026-11-22T19:11:07Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | grep -E "^(FAIL|ERROR)|Ran |^OK|FAILED|Error" | head -20` → exit 0 · Ran 48 tests in 12.2s (3 jobs, 16 at a time; slowest: Cause 5s, Stamp 1s, Classify 0s; cpu 8.3 s) / OK [ran] [tree 6c4099cf174c] [world c30dcdb9a4] (2026-11-22T19:11:24Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause 2>&1 | grep -E "^(FAIL|ERROR)|Ran |^OK|FAILED|Error" | head -20` → exit 0 · Ran 48 tests in 12.2s (3 jobs, 16 at a time; slowest: Cause 5s, Stamp 1s, Classify 0s; cpu 8.3 s) / OK [ran] [tree 6c4099cf174c] [world c30dcdb9a4] (2026-11-22T19:11:24Z)
- (step 5) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 5 tests in 5.9s (1 jobs, 16 at a time; slowest: Stamp 1s; cpu 5.0 s); 43 more green in the cache / OK [ran] [tree f4be60b6bed4] [world c30dcdb9a4] (2026-11-22T19:12:50Z)
- `python3 plugin/tests/run.py test_recover_cause` → ✗ exit 1 · Ran 48 tests in 13.9s (3 jobs, 16 at a time; slowest: Cause 1s, Stamp 1s, Classify 0s; cpu 9.9 s) / FAILED (3 classes: test_recover_cause.Cause, test_recover_cause.Stamp, test_recover_cause.Classify) (start tree + this task's tests) [ran] [tree f4be60b6bed4] [world c30dcdb9a4] (2026-11-22T19:13:12Z)
- `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 48 more green in the cache / OK [ran] [tree f4be60b6bed4] [world c30dcdb9a4] (2026-11-22T19:13:12Z)
- (step 6) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 4.4 s); 50 more green in the cache / OK [ran] [tree 3fedd3bbeaf3] [world c30dcdb9a4] (2026-11-22T19:21:39Z)
- `python3 plugin/tests/run.py test_recover_cause` → ✗ exit 1 · Ran 50 tests in 36.2s (24 jobs, 16 at a time; slowest: Stamp 1s, Cause.test_a_loss_the_same_minutes_name_is_one_loss_whatever_its_cause 0s, Cause.test … ted 19 s of 36 s wall for a slot (51%), 224 s summed over jobs) / FAILED (24 classes: test_recover_cause.Stamp, test_recover_cause.Cause.test_a_builder_cannot_lift_its_hold_through_p_from_its_lane_folder, test_recover_cause.Cause.test_a_builder_cannot_lift_its_own_hold, test_recover_cause.Cause.test_a_closed_lanes_command_is_not_listed, test_recover_cause.Cause.test_a_command_a_few_seconds_after_the_loss_time_is_never_a_negative_age, +19 more) (start tree + this task's tests) [ran] [tree 3fedd3bbeaf3] [world c30dcdb9a4] (2026-11-22T19:22:23Z)
- `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 50 more green in the cache / OK [ran] [tree 3fedd3bbeaf3] [world c30dcdb9a4] (2026-11-22T19:22:23Z)
- (audit adversary) `fm-reviewer sonnet: full review + delta rounds 3-4; round 5 (28f5daa05) read by the lead` → approve: loss cause read by systemd MESSAGE_ID/UNIT fields, anchored; whole-command redaction before cuts; reboot only from the system manager; --release needs --why, writes loss_released, refused from a lane incl. via -p (caller_is_lane) [tree 3fedd3bbeaf3] (2026-11-22T19:23:42Z)
- (audit intent) `fm-reviewer sonnet rounds 1-4 (five-lens brief), round 5 by the lead` → ok after fixes; residual: caller_is_lane fails open on an unreadable cwd, folded into T-5942's lane-verb allow-list [tree 3fedd3bbeaf3] (2026-11-22T19:23:43Z)
- (audit edge) `fm-reviewer sonnet rounds 1-4 (five-lens brief), round 5 by the lead` → ok after fixes; residual: caller_is_lane fails open on an unreadable cwd, folded into T-5942's lane-verb allow-list [tree 3fedd3bbeaf3] (2026-11-22T19:23:43Z)
- (audit operator) `fm-reviewer sonnet rounds 1-4 (five-lens brief), round 5 by the lead` → ok after fixes; residual: caller_is_lane fails open on an unreadable cwd, folded into T-5942's lane-verb allow-list [tree 3fedd3bbeaf3] (2026-11-22T19:23:44Z)
- (audit maintainer) `fm-reviewer sonnet rounds 1-4 (five-lens brief), round 5 by the lead` → ok after fixes; residual: caller_is_lane fails open on an unreadable cwd, folded into T-5942's lane-verb allow-list [tree 3fedd3bbeaf3] (2026-11-22T19:23:44Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause test_recover test_left_out test_docs 2>&1 | tail -4` → exit 0 · Ran 187 tests in 85.2s (51 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, Cause 5s, ParkedReturned 3s; cpu 52.0 s; waited 59 s of 85 s wall for a slot (70%), 683 s summed over jobs); joined 1 (23 tests green in a run beside this one) / OK [ran] [tree 49a7b20120ef] [world c30dcdb9a4] (2026-11-22T19:29:20Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause test_recover test_left_out test_docs 2>&1 | tail -4` → exit 0 · Ran 187 tests in 85.2s (51 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, Cause 5s, ParkedReturned 3s; cpu 52.0 s; waited 59 s of 85 s wall for a slot (70%), 683 s summed over jobs); joined 1 (23 tests green in a run beside this one) / OK [ran] [tree 49a7b20120ef] [world c30dcdb9a4] (2026-11-22T19:29:20Z)
- (audit intent) `sampo:fm-reviewer ae7e523130fca5b41` → approve with nits, 1 finding [tree 49a7b20120ef] (2026-11-22T19:34:05Z)
- (audit adversary) `sampo:fm-reviewer ae7e523130fca5b41` → approve with nits, 0 findings [tree 49a7b20120ef] (2026-11-22T19:34:05Z)
- (audit maintainer) `sampo:fm-reviewer ae7e523130fca5b41` → approve with nits, 0 findings [tree 49a7b20120ef] (2026-11-22T19:34:05Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause 2>&1 | tail -6` → exit 0 · Ran 51 tests in 10.4s (3 jobs, 16 at a time; slowest: Cause 4s, Stamp 1s, Classify 0s; cpu 9.0 s) / OK [ran] [tree be7a4968f10a] [world c30dcdb9a4] (2026-11-22T19:34:41Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause 2>&1 | tail -6` → exit 0 · Ran 51 tests in 10.4s (3 jobs, 16 at a time; slowest: Cause 4s, Stamp 1s, Classify 0s; cpu 9.0 s) / OK [ran] [tree be7a4968f10a] [world c30dcdb9a4] (2026-11-22T19:34:41Z)
- `python3 plugin/tests/run.py test_recover_cause -k local_builder` → ✗ exit 1 · run.py: no test matches test_recover_cause with -k local_builder (start tree + this task's tests) [ran] [tree be7a4968f10a] [world c30dcdb9a4] (2026-11-22T19:34:50Z)
- `python3 plugin/tests/run.py test_recover_cause -k local_builder` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Cause 0s; cpu 1.2 s) / OK [ran] [tree be7a4968f10a] [world c30dcdb9a4] (2026-11-22T19:34:50Z)
- `python3 plugin/tests/run.py test_recover_cause` → ✗ exit 1 · Ran 0 tests in 5.2s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 4.2 s) / FAILED (1 classes: unittest.loader._FailedTest) (start tree + this task's tests) [ran] [tree be7a4968f10a] [world c30dcdb9a4] (2026-11-22T19:35:17Z)
- `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 16 at a time; slowest: ; cpu 4.2 s); 51 more green in the cache / OK [ran] [tree be7a4968f10a] [world c30dcdb9a4] (2026-11-22T19:35:17Z)
- (audit intent) `fm-reviewer re-audit of the trunk merge (6c97ca05a) plus my read of the fix diff 02988c78a..449767c9d` → builder_brief keeps refuse_held and the T-5884 local check; the MEDIUM (lane local skipped the hold) fixed in 449767c9d: _local_brief calls lost.refuse_held, new test covers lane local [tree be7a4968f10a] (2026-11-22T19:36:41Z)
- (audit adversary) `fm-reviewer: -p SLUG from a lane cwd, the headless pilot, recover --all, batch callers; then lane local on a held lane` → held: --unverified and --release gate on p.lane or caller_is_lane; lane local now refused on a held lane; lane rm --why gap is pre-existing, folded into T-5942 [tree be7a4968f10a] (2026-11-22T19:36:42Z)
- (audit maintainer) `fm-reviewer read tests test_recover_cause 295-333, 431-475 against the code` → clean; the 150-char inline comment moved to its own line in 449767c9d [tree be7a4968f10a] (2026-11-22T19:36:42Z)
- (ac 1) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 51 tests in 6.9s (3 jobs, 16 at a time; slowest: Cause 3s, Stamp 0s, Classify 0s; cpu 6.5 s) / OK [ran] [tree cbc47aa616b4] [world c30dcdb9a4] (2026-11-22T19:44:49Z)
- (ac 2) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 51 tests in 6.9s (3 jobs, 16 at a time; slowest: Cause 3s, Stamp 0s, Classify 0s; cpu 6.5 s) / OK [ran] [tree cbc47aa616b4] [world c30dcdb9a4] (2026-11-22T19:44:49Z)
- (step 7) `python3 plugin/tests/run.py test_recover_cause` → exit 0 · Ran 51 tests in 6.9s (3 jobs, 16 at a time; slowest: Cause 3s, Stamp 0s, Classify 0s; cpu 6.5 s) / OK [ran] [tree cbc47aa616b4] [world c30dcdb9a4] (2026-11-22T19:44:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 449767c9d)` → as recorded before the merge, after lane tip 449767c9d [tree cbc47aa616b4] (2026-11-22T19:44:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 449767c9d)` → as recorded before the merge, after lane tip 449767c9d [tree cbc47aa616b4] (2026-11-22T19:44:49Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 449767c9d)` → as recorded before the merge, after lane tip 449767c9d [tree cbc47aa616b4] (2026-11-22T19:44:49Z)
## Log
- 2026-11-22T17:37:16Z created
- 2026-11-22T18:25:22Z set priority=urgent
- 2026-11-22T18:25:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5903.builder.md
- 2026-11-22T18:25:41Z focused
- 2026-11-22T18:25:41Z predicted from its closes: 59 min, 1 attempt(s)
- 2026-11-22T18:33:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T18:55:22Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:03:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:13:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:23:24Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:27:32Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py
- 2026-11-22T19:29:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:29:57Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-22T19:35:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:44:04Z merged worktree-agent-a44004348d8529fed in merge train
- 2026-11-22T19:44:32Z steps settled (land): step 7 took criterion 1's run (python3 plugin/tests/run.py test_recover_cause)
- 2026-11-22T19:44:56Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:45:01Z done
- 2026-11-22T19:45:01Z land: close commit pending
- 2026-11-22T20:00:33Z committed ea79d5350 (1 file)
- 2026-11-22T20:00:35Z land: close committed
- 2026-11-22T20:00:35Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a44004348d8529fed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3926 [FEATURE M, done, 4 steps] sampo safe: one command puts everything in a safe state before a machine restart, and the next session picks it all back up — lesson: A…
- T-5516 [FEATURE M, done, 4 steps] FEATURE: automate the chores that cost agent turns, measured from one session's turns… — lesson: A chore that repeats per item should b…
- T-5707 [FEATURE M, planned, 4 steps] Lane pilot: headless fix round in the lane, at most 2
- decision 2026-10-30: [revisited: every capability genesis builds must be called] [cites: the user's steer 2026-10-30 (third): fm find unused by sessions] [check: python3…
- similar finished tasks took 4–4 steps
## Close fields
CHANGELOG: sampo recover now reads the user journal and kernel log first and names the likely cause of a session loss (OOM kill, reboot, user-wide SIGKILL) instead of assuming a restart, lists each open lane's last command from the guard's per-task stamp in the minute before it, and holds a lane that preceded two losses (not offered for relaunch, refused by lane recover until sampo recover --release) (T-5903).
TITLE: sampo recover names the cause of a session loss and holds the lane that preceded two (T-5903)
LESSON: A recovery tool must diagnose before it relaunches: relaunching what died without asking what killed it restarts the culprit.
NUMBERS: none: behaviour change, no measured metric
DOCS: docs/map/files-lib-2.md (the fmrecover line)
WHY-NOT-CAUGHT: none: recover was written for reboots only (T-3928); no test modelled a same-boot kill or a repeat culprit
LENSES: cost: one small atomic file write per Bash call x ~100 agents, plus a journalctl and dmesg read (20 s cap each) per recover run; error: a failed diagnosis or unreadable journal yields cause unknown with the reason and recovery proceeds, so it fails open; races: one stamp file per task needs no lock, and a loss lands in `losses.json` once by a CLUSTER_S dedupe; test: test_recover_cause.Cause.test_a_lane_named_in_two_losses_is_held_and_cannot_be_relaunched; input: journal text is only regex-matched, the task id in a stamp path is validated against `[A-Za-z0-9._-]{1,40}`, and commands are redacted and cut to 200 characters.
## Measurements
none: behaviour change, no measured metric
## Why not caught
none: recover was written for reboots only (T-3928); no test modelled a same-boot kill or a repeat culprit
## Lessons
- A recovery tool must diagnose before it relaunches: relaunching what died without asking what killed it restarts the culprit.
## Plan gaps
- added late: cli.py: the recover subparser's help and --release ID (round 1); hooks.py: _stamp_lastcmd, a plain open + os.replace st…
- added late: Round 3 (security scan): the stamp keeps 1 KB raw and last_cmds redacts the whole text before the cut to 200 (hooks.py …
- added late: Round 4 (review nits): last_cmds drops a capped stamp's partial word and reads an unterminated private key as one marke…
- added late: Round 5: core.caller_is_lane() (cwd's own project is a lane, or the headless pilot) gates recover --release and lane me…
- added late: Round 5b: _local_brief calls lost.refuse_held, so lane local (local_launch, local_run) refuses a held lane; test_a_held…
## Files touched
- plugin/lib/sampo/recover.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_recover.py
- plugin/tests/test_recover_cause.py
- docs/map/files-lib-2.md
- plugin/tests/test_zz_t5903_measure.py
- plugin/lib/sampo/core.py
- plugin/tests/test_lanes.py
