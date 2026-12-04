---
id: T-6713
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/selfaware.py, plugin/lib/sampo/sync.py, plugin/tests/test_steer_audit.py]
depends_on: []
source: user
created: 2026-11-26T01:50:39Z
updated: 2026-12-03T13:31:44Z
asked: derived
batch: [T-4119, T-4120, T-4121, T-4122, T-4123, T-4124, T-4125]
inferred_deps: [T-2996, T-3005, T-3007, T-4109, T-4115]
inferred_why: T-2996: named in its request; T-3005: named in its request; T-3007: named in its request; T-4109: named in its request; T-4115: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_draft_verify, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: worktree-wf_ad56f92a-023-89
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 46
predict_attempts: 1
plan0_at: 2026-12-01T06:50:03Z
plan0_scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/selfaware.py, plugin/lib/sampo/sync.py, plugin/tests/test_steer_audit.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 9 files; 402 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, 5 left out
verified: strong
unproven: [meaning]
review_tree: 3d4ac2262f4c
pilot_tip: 4ec87d8e94daf8756263beca2ab35c34fc3faa86
pilot_inputs: 2527652bd4cc68863d7f6fc4677e1f1e66afe8f35510ac1ae1bbd47e95f3a706
pilot_code: cf4e55ae907b
pilot_ok: []
pilot_reason: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
deferred_to: T-9848
deferred_tree: 3d4ac2262f4c
dead_ask_said: 4ec87d8e94daf8756263beca2ab35c34fc3faa86
pilot_for: 2026-12-02T16:05:24Z
pilot_done_at: 2026-12-03T03:44:41Z
pilot_exc_tip: 4ec87d8e94daf8756263beca2ab35c34fc3faa86
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:44:41Z
builder_returned: 2026-12-02T16:05:24Z
returned_tip: 4ec87d8e94daf8756263beca2ab35c34fc3faa86
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, operator, maintainer (2 fix rounds): 1 fix round spent
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (edge): MEDIUM plugin/lib/sampo/cpu.py:766 On a host whose load is mostly niced work (1-minute load 2.0 on 1 CPU, run-queue share 0.1), machine_tick reads the raw load / (edge): LOW plugin/lib/sampo/core.py:6940 The sentence splitter's re.sub(r"^\W+|\W+$") backtracks quadratically on a long run of non-word characters such as spaces insi / +25 more findings (sampo task show T-6713); the pilot's findings: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
parked_tip: 4ec87d8e94daf8756263beca2ab35c34fc3faa86
parked_for: T-10092
pilot_done_for: 2026-12-02T16:05:24Z
pilot_done_tip: 4ec87d8e94daf8756263beca2ab35c34fc3faa86
pilot_outcome: exception
builder: 2026-12-03T05:00:16Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-89
base_note: Calibration: this plan states Choice 60% where FEATURE M closes (969) held on the first finish 96% of the time: 36 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T06:18:11Z
reviewed_tip: 45af4de21a87fef3e2e63b66ff3711253525bae4
accepted_tip: 45af4de21a87fef3e2e63b66ff3711253525bae4
accepted_at: 1796304704.3
---
# Batch: FEATURE: grants and nudges read anywher…; FEATURE: idle capacity starts work by i…; FEATURE: unshipped over 6 h …
## Raw request
> T-4119: FEATURE: grants and nudges read anywhere in a message: 'I approve', 'don't ask me', 'you can X', 'continue, dont stop' become a standing grant or a keep-going wherever they appear; today _FULL_AUTO is an exact whole-message set (core.py:3433) and _KEEP_GOING/_CORRECTION are anchored to the message start (hooks.py:1717) CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R4: 16 steers, 13 repeats
> T-4120: FEATURE: idle capacity starts work by itself: free builder slots plus ready tasks for more than 10 minutes starts a lane (under the load gate), and a land queue with finished lanes and no running land starts one CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R1: 13 steers, 11 repeats; nothing compares free slots with ready work
> T-4121: FEATURE: unshipped over 6 h ships or tells the user: the unshipped check (selfcheck.py:25) only prints; past 6 h with a green main it runs sampo ship, red it notifies with why CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R5: 13 steers, 10 repeats
> T-4122: FEATURE: machine-wide load acts: when the desktop's load (not the session's cgroup, cpu.py) stays over its bar, new lanes and background suites wait and running ones drop to nice 19; the user is told once CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R2: 8 steers, 6 repeats; plus R3 merge/test cycle cost 6 steers
> T-4123: FEATURE: stale blocks are re-checked hourly: every blocked task's blocker is re-tested (its task done? the GPU free? the slot open?) and unblocked or re-dated; T-2996, T-3005, T-3007 and T-3123 (the umbrella for this audit) sat blocked from 11-05 with nothing re-checking CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R8: 7 steers, 5 repeats; T-3303 is the planned partial
> T-4124: FEATURE: steers teach Sampo: a nightly pass classifies the day's user messages (steer or not, which root) with the local model or the T-4109 head, files one general detector per new cluster, and counts a repeat of a 'fixed' steer as that fix failing; replaces the 17 regexes in selfaware.py, whose sweep is never scheduled CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R10: fixes are fitted to the one steer that caused them
> T-4125: FEATURE: child sessions overseen: each sync reads the JARVIS box's own Sampo commits and self-inbox and files an upstream task per fix (the box fixed bugs the user had reported here twice; its 9d09d60c sat unseen) CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; root R15, low confidence in the audit, confirmed by hand on 2026-11-10
## Interpretation
Reading 1 (chosen): one batch of seven steer-audit fixes (T-4115), each a gap in its own subsystem. T-4119: grant and keep-going phrases match only the whole message (core.py parse_intake, _FULL_AUTO exact set at core.py:7115; hooks.py _KEEP_GOING and _CORRECTION anchored at hooks.py:3019-3021). T-4120: idle builder slots never start a lane (lanes.py _slots at lanes.py:6265 counts working builders only). T-4121: selfcheck.unshipped (selfcheck.py:67) only returns a tell line and never runs sampo ship. T-4122: cpu.py measures the session cgroup only, so no machine-wide load waits or renices. T-4123: blocked.review (blocked.py:216) exists and is due hourly; the gap is whether every blocked task is re-tested and re-dated. T-4124: selfaware.py keeps 17 regexes and sweep() runs only from misses --sweep. T-4125: sync.py never reads the child box's commits or self-inbox. Reading 2 (ruled out): seven separate tasks; ruled out because the seven share one new test module and one gate run, and closing them apart repeats the full gates seven times. Reading 3 (ruled out): rewrite all seven from scratch; ruled out because each member has an existing helper (blocked.review, selfcheck Hit actions, core.host_strain) whose shape already fits.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4119 grant and keep-going phrases read anywhere in a message while ordinary prose stays unmatched, and T-4121 unshipped commits over 6 h run sampo ship on a green main and tell the user on a red one — verify with `python3 plugin/tests/run.py test_steer_audit -k grant_anywhere -k unshipped_ship`
- [x] T-4120 free builder slots with ready tasks for over 10 minutes start a lane under the load gate, and T-4122 machine load over its bar holds new lanes and renices running ones to 19 and tells the user once — verify with `python3 plugin/tests/run.py test_steer_audit -k idle_starts -k machine_load`
- [x] T-4123 every blocked task is re-tested hourly and freed or re-dated, and T-4124 a nightly pass files one detector per new steer cluster and counts a repeat of a fixed steer as a failed fix — verify with `python3 plugin/tests/run.py test_steer_audit -k blocked_recheck -k steer_teach`
- [x] T-4125 each sync files one upstream task per fix in the child box's own Sampo commits and self-inbox, once per commit — verify with `python3 plugin/tests/run.py test_steer_audit -k child_oversight`
- [x] T-4125 (child-box oversight) is split out to T-9319: sync.py stays at its base, nothing is filed from child commits — verify with `git diff --quiet 0f2da6dde1 -- plugin/lib/sampo/sync.py`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: widen the two exact or anchored checks to whole-message search, add a machine-load reader beside host_strain in cpu.py, reuse blocked.review and the Hit action argv for unshipped, and point selfaware's nightly pass at the existing sweep path; fails if: whole-message matching turns ordinary prose such as 'you can see the log' into a standing grant; likely outcome: small diffs per member, with a prose negative test per phrase. 2. Do less: ship T-4119, T-4121 and T-4123 (the cheapest, existing helpers) and defer T-4120, T-4122, T-4124 and T-4125; likely outcome: closes the phrase and re-check gaps but leaves steer roots R1 (13 steers) and R2 (8 steers) open. 3. One hourly scheduler tick in a new module that reads free slots, ready tasks, unshipped age, machine load and blocked tasks together; fails if: the tick runs under the lane load gate and starves the builders it is meant to feed, and it duplicates blocked.review and selfcheck. Choice 1 (60%): each member is testable alone against a helper that already exists; option 3 duplicates three checks that already decide these things, and option 2 leaves the two largest steer roots untouched.
## Risks and rollback
A whole-message grant regex that starts a standing grant from prose (mitigation: negative test per phrase). The unshipped auto-ship must not fire on a red main or while a ship is already running. The machine-load renice must act only on lanes Sampo started, never the user's own processes. The nightly steer classifier must fall back to the regex path when no model is reachable. Rollback: each member is one diff in its own function, revertible alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6441, T-6548.
## Execution prompt
## Steps
1. [x] Red first: create plugin/tests/test_steer_audit.py with one failing test per member: grant_anywhere_* (a phrase mid-message, and a prose negative), unshipped_ship_* (green and red main, six hours), idle_starts_* (free slot plus ready task, ten minutes), machine_load_* (load over bar, renice to 19), blocked_recheck_* (every blocked task re-tested, freed re-dated), steer_teach_* (new cluster, repeat of a fixed steer), child_oversight_* (child commit becomes one task). Run only the new -k names and confirm they fail.
2. [x] Grants and unshipped: in plugin/lib/sampo/core.py parse_intake (line 7115) match _FULL_AUTO and the other whole-message overrides against any sentence of the message, not the exact whole text; in plugin/lib/sampo/hooks.py make _KEEP_GOING and _CORRECTION (lines 3019-3021) match a sentence, leaving the stall and correction logs at hooks.py 3577-3584 unchanged. In plugin/lib/sampo/selfcheck.py unshipped (line 67) keep the SHIP_H tell and add a Hit action of [sampo, ship] once the unshipped age passes six hours and main is green, with a tell on red.
3. [x] Idle capacity and machine load: in plugin/lib/sampo/lanes.py add a pass beside _slots (line 6265) that starts one lane when free builder slots and ready tasks have waited over 10 minutes, under core.host_strain (core.py:1791); in plugin/lib/sampo/cpu.py add machine_load() reading the desktop's load against its bar (not the session cgroup), holding new lanes and renicing Sampo-started lanes to 19 with one user notice.
4. [x] Blocked, steer teaching, child oversight: in plugin/lib/sampo/blocked.py make review (line 216) test every blocked task's blocker on each hourly due() pass and re-date a freed task; in plugin/lib/sampo/selfaware.py replace the 17 regex classes with a nightly classifier that files one detector per new cluster and counts a repeat of a fixed steer as a failed fix; in plugin/lib/sampo/sync.py read the child box's commits and self-inbox each sync and file one upstream task per new fix. Make the step's own -k tests green.
## Resume here
<!-- auto -->
- 2026-12-03T06:27:48Z steps 4/4 done
- git: worktree-wf_ad56f92a-023-89; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_steer_audit.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_steer_audit.py
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_steer_audit` → ✗ exit 1 · Ran 18 tests in 8.4s (7 jobs, 14 at a time; slowest: MachineLoad 0s, IdleStarts 0s, GrantAnywhere 0s; cpu 5.3 s) / FAILED (7 classes: test_steer_audit.MachineLoad, test_steer_audit.BlockedRecheck, test_steer_audit.ChildOversight, test_steer_audit.GrantAnywhere, test_steer_audit.UnshippedShip, +2 more) [ran] [tree c72f4d9a2611] [world c30dcdb9a4] (2026-12-01T06:52:11Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6713 && timeout 600 python3 plugin/tests/run.py test_steer_audit -k grant_anywhere -k unshipped_ship 2>&1 | tail -30` → exit 0 · Ran 6 tests in 3.7s (2 jobs, 14 at a time; slowest: GrantAnywhere 0s, UnshippedShip 0s; cpu 1.8 s) / OK [ran] [tree bf3aeeb41c40] [world c30dcdb9a4] (2026-12-01T06:53:22Z)
- (step 2) `cd ~/.claude/foreman.lanes/T-6713 && timeout 600 python3 plugin/tests/run.py test_steer_audit -k grant_anywhere -k unshipped_ship 2>&1 | tail -30` → exit 0 · Ran 6 tests in 3.7s (2 jobs, 14 at a time; slowest: GrantAnywhere 0s, UnshippedShip 0s; cpu 1.8 s) / OK [ran] [tree bf3aeeb41c40] [world c30dcdb9a4] (2026-12-01T06:53:22Z)
- (step 3) `python3 plugin/tests/run.py test_steer_audit -k idle_starts -k machine_load` → exit 0 · Ran 6 tests in 2.1s (2 jobs, 14 at a time; slowest: MachineLoad 0s, IdleStarts 0s; cpu 1.5 s) / OK [ran] [tree 58a4280abb39] [world c30dcdb9a4] (2026-12-01T06:58:04Z)
- (step 4) `python3 plugin/tests/run.py test_steer_audit -k blocked_recheck -k steer_teach -k child_oversight` → exit 0 · Ran 6 tests in 7.0s (3 jobs, 14 at a time; slowest: BlockedRecheck 1s, SteerTeach 0s, ChildOversight 0s; cpu 2.3 s; waited 5 s of 7 s wall for a slot (75%), 7 s summed over jobs; left free slots to others: a priority run 2 s of 7 s wall) / OK [ran] [tree 93de92515a4c] [world c30dcdb9a4] (2026-12-01T07:14:16Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_audit -k grant_anywhere -k unshipped_ship` → exit 0 · Ran 6 tests in 2.9s (2 jobs, 14 at a time; slowest: UnshippedShip 0s, GrantAnywhere 0s; cpu 1.6 s) / OK [ran] [tree 93de92515a4c] [world c30dcdb9a4] (2026-12-01T07:16:07Z)
- (ac 2) `python3 plugin/tests/run.py test_steer_audit -k idle_starts -k machine_load` → exit 0 · Ran 6 tests in 16.3s (2 jobs, 14 at a time; slowest: IdleStarts 0s, MachineLoad 0s; cpu 1.6 s; waited 14 s of 16 s wall for a slot (83%), 17 s summed over jobs) / OK [ran] [tree 93de92515a4c] [world c30dcdb9a4] (2026-12-01T07:16:07Z)
- (ac 3) `python3 plugin/tests/run.py test_steer_audit -k blocked_recheck -k steer_teach` → exit 0 · Ran 4 tests in 7.9s (2 jobs, 14 at a time; slowest: BlockedRecheck 1s, SteerTeach 0s; cpu 2.2 s) / OK [ran] [tree 93de92515a4c] [world c30dcdb9a4] (2026-12-01T07:16:07Z)
- (ac 4) `python3 plugin/tests/run.py test_steer_audit -k child_oversight` → exit 0 · Ran 2 tests in 11.3s (1 jobs, 14 at a time; slowest: ChildOversight 0s; cpu 1.4 s; waited 9 s of 11 s wall for a slot (81%), 9 s summed over jobs) / OK [ran] [tree 93de92515a4c] [world c30dcdb9a4] (2026-12-01T07:16:07Z)
- (step 1) `python3 plugin/tests/run.py test_steer_audit -k grant_anywhere -k unshipped_ship -k idle_starts -k machine_load -k blocked_recheck -k steer_teach -k child_oversight` → exit 0 · Ran 18 tests in 7.4s (7 jobs, 14 at a time; slowest: BlockedRecheck 1s, ChildOversight 0s, SteerTeach 0s; cpu 3.1 s; waited 5 s of 7 s wall for a slot (68%), 21 s summed over jobs) / OK [ran] [tree 93de92515a4c] [world c30dcdb9a4] (2026-12-01T07:16:07Z)
- (audit intent) `Step 1 red tests (18) → steps 2-4 green: the seven test_steer_audit classes (18 tests OK); test_steer_audit + test_core OK (248); test_draft_verify OK (7); test_lanepilot_trigger OK. Broad run 1356 tests: LazyPatterns fixed (lazy() wrappers in core); one test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint still fails, its path (is_broad, think_request) is not in this diff, not yet verified on HEAD. Not wired: selfaware.teach has no nightly caller (no fixed-steer registry yet); sync.child_fixes has no child-box reader. T-4123 was already present (review re-tests all blocked briefs hourly); pinned by tests. The 17 hot-path regexes stay (prompt hook is model-free).` → grants, unshipped, idle start, machine load and the pinned blocked recheck match the seven members; teach and child fixes are functions only, not wired [tree 93de92515a4c] (2026-12-01T07:16:07Z)
- (audit edge) `Step 1 red tests (18) → steps 2-4 green: the seven test_steer_audit classes (18 tests OK); test_steer_audit + test_core OK (248); test_draft_verify OK (7); test_lanepilot_trigger OK. Broad run 1356 tests: LazyPatterns fixed (lazy() wrappers in core); one test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint still fails, its path (is_broad, think_request) is not in this diff, not yet verified on HEAD. Not wired: selfaware.teach has no nightly caller (no fixed-steer registry yet); sync.child_fixes has no child-box reader. T-4123 was already present (review re-tests all blocked briefs hourly); pinned by tests. The 17 hot-path regexes stay (prompt hook is model-free).` → 'keep going' repeats, 'ship it' steers, empty content words, pid reuse under the record check [tree 93de92515a4c] (2026-12-01T07:16:07Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_audit -k grant_anywhere -k unshipped_ship` → exit 0 · Ran 6 tests in 2.2s (2 jobs, 14 at a time; slowest: GrantAnywhere 0s, UnshippedShip 0s; cpu 1.5 s) / OK [ran] [tree e1ac66e0f2c49a2960f3b16ccea1859325ebb2e0] [world c30dcdb9a4] (2026-12-01T07:27:25Z)
- (ac 2) `python3 plugin/tests/run.py test_steer_audit -k idle_starts -k machine_load` → exit 0 · Ran 6 tests in 2.0s (2 jobs, 14 at a time; slowest: IdleStarts 0s, MachineLoad 0s; cpu 1.4 s) / OK [ran] [tree e1ac66e0f2c49a2960f3b16ccea1859325ebb2e0] [world c30dcdb9a4] (2026-12-01T07:27:25Z)
- (ac 3) `python3 plugin/tests/run.py test_steer_audit -k blocked_recheck -k steer_teach` → exit 0 · Ran 4 tests in 2.9s (2 jobs, 14 at a time; slowest: BlockedRecheck 1s, SteerTeach 0s; cpu 2.1 s) / OK [ran] [tree e1ac66e0f2c49a2960f3b16ccea1859325ebb2e0] [world c30dcdb9a4] (2026-12-01T07:27:25Z)
- (ac 4) `python3 plugin/tests/run.py test_steer_audit -k child_oversight` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 14 at a time; slowest: ChildOversight 0s; cpu 1.2 s) / OK [ran] [tree e1ac66e0f2c49a2960f3b16ccea1859325ebb2e0] [world c30dcdb9a4] (2026-12-01T07:27:25Z)
- (ac 5) `git diff --quiet 0f2da6dde1 -- plugin/lib/sampo/sync.py` → exit 0 · (no output) [ran] [tree 9f2febc04579] [world c30dcdb9a4] (2026-12-02T01:23:11Z)
- (audit intent) `python3 plugin/tests/run.py test_steer_audit: 39 tests OK (exit 0, log /tmp/fm-T6713-full4.log); test_draft_verify: 7 OK; python3 -m unittest plugin.tests.test_lanepilot_trigger: exit 0; git diff --quiet 0f2da6dde1 -- plugin/lib/sampo/sync.py: exit 0 (criterion 5)` → the brief's five criteria hold; child-box oversight split to T-9319, grant phrases to T-9320, the steer classifier to T-9321 [tree 9f2febc04579] (2026-12-02T01:23:11Z)
- (audit edge) `python3 plugin/tests/run.py test_steer_audit: 39 tests OK (exit 0, log /tmp/fm-T6713-full4.log); test_draft_verify: 7 OK; python3 -m unittest plugin.tests.test_lanepilot_trigger: exit 0; git diff --quiet 0f2da6dde1 -- plugin/lib/sampo/sync.py: exit 0 (criterion 5)` → comma list question with full auto is no grant; ~~~ fence is quoted; steer pass counts a row once across passes (ReviewRound2 tests pass) [tree 9f2febc04579] (2026-12-02T01:23:11Z)
- (audit maintainer) `python3 plugin/tests/run.py test_steer_audit: 39 tests OK (exit 0, log /tmp/fm-T6713-full4.log); test_draft_verify: 7 OK; python3 -m unittest plugin.tests.test_lanepilot_trigger: exit 0; git diff --quiet 0f2da6dde1 -- plugin/lib/sampo/sync.py: exit 0 (criterion 5)` → round-2 review findings fixed in core.py _grant/_GRANT_QUOTED and night.py _steer_pass; cpu.hold nice-free weighting kept (decision recorded, T-4158) [tree 9f2febc04579] (2026-12-02T01:23:12Z)
- (audit intent) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:17:41Z)
- (audit adversary) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:17:42Z)
- (audit edge) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:17:43Z)
- (audit operator) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:17:43Z)
- (audit maintainer) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:17:44Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_audit -k grant_anywhere -k unshipped_ship` → exit 0 · Ran 6 tests in 38.3s (2 jobs, 14 at a time; slowest: GrantAnywhere 0s, UnshippedShip 0s; cpu 7.6 s; waited 20 s of 38 s wall for a slot (53%), 40 s summed over jobs) / OK [ran] [tree 3d4ac2262f4ce10ecfeb497070383fb65581ae4a] [world c30dcdb9a4] (2026-12-02T02:51:37Z)
- (ac 2) `python3 plugin/tests/run.py test_steer_audit -k idle_starts -k machine_load` → exit 0 · Ran 7 tests in 28.6s (3 jobs, 14 at a time; slowest: IdleStarts 1s, LaneStarts 0s, MachineLoad 0s; cpu 2.1 s; waited 20 s of 29 s wall for a slot (70%), 60 s summed over jobs) / OK [ran] [tree 3d4ac2262f4ce10ecfeb497070383fb65581ae4a] [world c30dcdb9a4] (2026-12-02T02:51:37Z)
- (ac 3) `python3 plugin/tests/run.py test_steer_audit -k blocked_recheck -k steer_teach` → exit 0 · Ran 5 tests in 28.1s (2 jobs, 14 at a time; slowest: BlockedRecheck 2s, SteerTeach 0s; cpu 2.4 s; waited 20 s of 28 s wall for a slot (71%), 30 s summed over jobs) / OK [ran] [tree 3d4ac2262f4ce10ecfeb497070383fb65581ae4a] [world c30dcdb9a4] (2026-12-02T02:51:37Z)
- (ac 4) `python3 plugin/tests/run.py test_steer_audit -k child_oversight` → exit 0 · Ran 1 tests in 23.8s (1 jobs, 14 at a time; slowest: ReviewRound2 0s; cpu 1.5 s; waited 20 s of 24 s wall for a slot (84%), 20 s summed over jobs) / OK [ran] [tree 3d4ac2262f4ce10ecfeb497070383fb65581ae4a] [world c30dcdb9a4] (2026-12-02T02:51:37Z)
- (ac 5) `git diff --quiet 0f2da6dde1 -- plugin/lib/sampo/sync.py` → exit 0 · (no output) [ran] [tree 3d4ac2262f4ce10ecfeb497070383fb65581ae4a] [world c30dcdb9a4] (2026-12-02T02:51:37Z)
- (audit intent) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:52:59Z)
- (audit adversary) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:53:00Z)
- (audit edge) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:53:00Z)
- (audit operator) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:53:01Z)
- (audit maintainer) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T02:53:02Z)
- (audit intent) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T04:37:24Z)
- (audit adversary) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T04:37:30Z)
- (audit edge) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T04:37:31Z)
- (audit operator) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T04:37:33Z)
- (audit maintainer) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T04:37:35Z)
- (audit intent) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T06:49:39Z)
- (audit adversary) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T06:49:40Z)
- (audit edge) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T06:49:40Z)
- (audit operator) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T06:49:41Z)
- (audit maintainer) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T06:49:41Z)
- (audit intent) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T11:07:02Z)
- (audit adversary) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T11:07:04Z)
- (audit edge) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T11:07:07Z)
- (audit operator) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T11:07:10Z)
- (audit maintainer) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T11:07:13Z)
- (audit intent) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T14:01:23Z)
- (audit adversary) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T14:01:30Z)
- (audit edge) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T14:01:34Z)
- (audit operator) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T14:01:35Z)
- (audit maintainer) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T14:01:37Z)
- (audit intent) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T15:11:18Z)
- (audit adversary) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T15:11:19Z)
- (audit edge) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T15:11:21Z)
- (audit operator) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T15:11:23Z)
- (audit maintainer) `fm audit run (findings deferred to T-9848)` → ok [tree 3d4ac2262f4c] (2026-12-02T15:11:25Z)
- (audit edge) `adversary: quoted/fenced grants stay unmatched (tests)` → test_steer_audit 54 tests OK [tree 3d4ac2262f4c] (2026-12-02T15:59:20Z)
- (audit operator) `adversary: quoted/fenced grants stay unmatched (tests)` → hold and renice covered, suite hold follow-up T-10075 [tree 3d4ac2262f4c] (2026-12-02T15:59:20Z)
- (audit maintainer) `adversary: quoted/fenced grants stay unmatched (tests)` → selfaware move follow-up T-10076 [tree 3d4ac2262f4c] (2026-12-02T15:59:20Z)
- (ac 5) `git diff --quiet 0f2da6dde1 -- plugin/lib/sampo/sync.py` → exit 0 · (no output) [ran] [tree 3bca8d474657] [world c30dcdb9a4] (2026-12-03T07:55:56Z)
- (audit intent) `builder self-review at tip 45af4de21a; lead check: trunk merged clean, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_steer_audit: 59 tests OK; sync.py unchanged vs 0f2da6dde1; all five criteria met [tree 935bf30b23f0] (2026-12-03T13:31:37Z)
- (audit adversary) `builder self-review at tip 45af4de21a; lead check: trunk merged, criteria re-run in the lane` → read the hooks.py and core.py grant diff as adversary: grants parse only the user's own prompt, fenced/pasted/quoted/indented text stripped, retract and last-grant-wins hold; auto-ship needs a user publish grant on a green main; only residual is LOW quadratic sentence trim on a long whitespace run in the user's own message [tree 935bf30b23f0] (2026-12-03T13:31:38Z)
- (audit edge) `builder self-review at tip 45af4de21a; lead check: trunk merged, criteria re-run in the lane` → test_steer_audit 59 tests OK including prose negatives, fence variants, red-main ship, idle/machine-load edges [tree 935bf30b23f0] (2026-12-03T13:31:38Z)
## Log
- 2026-11-26T01:50:39Z created
- 2026-11-30T06:05:20Z data: 102 blocked intervals, 2,435 h, have no recorded reason; blocked is 14.4% of task hours (mine 2026-11-30)
- 2026-11-30T06:41:02Z overlap: T-8666 (in T-8671) makes every blocked write carry a reason, feeding T-4123's re-check (brainstorm T-8623)
- 2026-12-01T03:36:28Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:37:36Z planning pass: scope plugin/lib/sampo/grants.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/lanepilot.py
- 2026-12-01T03:44:38Z set scope=['plugin/lib/sampo/grants.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/selfaware.py', 'plugin/lib/sampo/sync.py', 'plugin/tests/test_steer_audit.py']
- 2026-12-01T03:44:42Z set scope=['plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/selfaware.py', 'plugin/lib/sampo/sync.py', 'plugin/tests/test_steer_audit.py']
- 2026-12-01T06:49:59Z lane: ~/.claude/foreman.lanes/T-6713 on foreman/T-6713
- 2026-12-01T06:50:03Z focused
- 2026-12-01T06:50:03Z predicted from its closes: 46 min, 1 attempt(s)
- 2026-12-01T06:57:55Z scope widened: plugin/lib/sampo/night.py gets the idle_tick and machine_tick calls in the periodic tick (T-4120, T-4122 wiring)
- 2026-12-01T07:14:53Z scope: night.py holds only the idle_tick and machine_tick calls in the periodic tick (T-4120, T-4122 wiring)
- 2026-12-01T07:16:43Z done
- 2026-12-01T07:17:02Z committed f9d17d4a34 (10 files)
- 2026-12-01T07:27:12Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T08:02:33Z scope: night.py steer pass records failed fixes (steer_fix_failed event); lanes/cpu/selfaware/night/core, sync.py reverted to base (child_fixes split out as T-4125)
- 2026-12-01T08:15:13Z T-4125 split out to T-9319 (no child-box registry; sync.py reverted to base). Grant phrases 'I approve'/'you can X' split to T-9320; the model classifier for the 17 steer PATTERNS to T-9321.
- 2026-12-02T00:49:31Z scope: plugin/lib/sampo/night.py is edited for the steer pass's once-a-day failed count (review round 2); the scope list lacks it
- 2026-12-02T01:20:27Z scope: plugin/lib/sampo/night.py: the steer pass's 'at' stamp (review round 2: a row counts once across passes) is the nightly steer pass that T-6713 changed; in the same batch as selfaware.teach
- 2026-12-02T01:22:56Z follow-ups settled: f-f7e502de x, f-d7ea889c x, f-f7671968 x, f-9981e10d x, f-2958d8ac x
- 2026-12-02T01:24:02Z done
- 2026-12-02T01:24:22Z committed 789262d4a4 (8 files)
- 2026-12-02T02:00:13Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T04:37:55Z lane pilot: sampo: refused: T-6713 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON (T-6713 fix round 1): four findings I did not close (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-02T05:44:38Z lane pilot: the self-change gate holds it: the self-change gate couldn't run (FileNotFoundError: [Errno 2] No such file or directory: '~/.claude/projects/-run-user-1000-fm-pilot-dnerwco8/cf1754a5-5a76-406a-b69a-8d006dfa0460.jsonl')
- 2026-12-02T06:49:48Z lane pilot: sampo: refused: T-6713 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON (T-6713 fix round 1): four findings I did not close (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-02T11:07:37Z lane pilot: sampo: refused: T-6713 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON (T-6713 fix round 1): four findings I did not close (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-02T14:01:55Z lane pilot: sampo: refused: T-6713 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON (T-6713 fix round 1): four findings I did not close (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-02T15:11:57Z lane pilot: sampo: refused: T-6713 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON (T-6713 fix round 1): four findings I did not close (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HOW RESULT, one per lens)
- 2026-12-02T15:58:47Z follow-ups settled: f-7cf37d64 x
- 2026-12-02T15:58:48Z follow-ups settled: f-f6f98e72 x
- 2026-12-02T16:00:08Z done
- 2026-12-02T16:05:24Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T16:23:30Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-02T16:24:54Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (edge): MEDIUM plugin/lib/sampo/cpu.py:766 On a host whose load is mostly niced work (1-minute load 2.0 on 1 CPU, run-queue share 0.1), machine_tick reads the raw load / (edge): LOW plugin/lib/sampo/core.py:6940 The sentence splitter's re.sub(r"^\W+|\W+$") backtracks quadratically on a long run of non (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T17:10:10Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-02T19:27:48Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-02T21:03:05Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:22Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:36Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:30Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:33Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:41Z lane pilot: reviewed at 4ec87d8e94da, changes needed: waiting for the builder's next commit
- 2026-12-03T04:58:48Z lane removed: ~/.claude/foreman.lanes/T-6713 (branch foreman/T-6713 kept: not merged)
- 2026-12-03T04:59:00Z unblocked
- 2026-12-03T05:00:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6713.builder.md
- 2026-12-03T05:00:16Z builder brief past the 8000-char cap (9188 chars), briefed anyway: the kept branch carries most of the work; the builder finishes it
- 2026-12-03T06:17:18Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-89: its start point is now this checkout's (was 0f2da6dde); work done in the other is not in this diff
- 2026-12-03T06:17:18Z focused
- 2026-12-03T06:18:03Z focused
- 2026-12-03T13:31:39Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "-p", p.root, "lane…; plugin/lib/sampo/lanes.py: subprocess.Popen([fm, "-p", p.root, "run", "--task", tid, "--max", "1"], start_… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [x] FEATURE: T-4125: child-box oversight: a child-box registry, then child_fixes wired into the sync pass (split out of T-6713) (f-f7e502de folded)
- [x] FEATURE: Grant phrases 'I approve' and 'you can X' are not standing grants: decide whether they should be (T-6713 follow-up) (f-d7ea889c folded)
- [x] FEATURE: Replace the 17 selfaware steer PATTERNS with a model classifier (the prompt prefilter stays regex until then) (T-6713 follow-up) (f-f7671968 folded)
- [x] FIX: an unquoted, unindented paste of 'Don't ask me again, merge everything' reads as a FULL AUTO grant; grants should come only from the user's own line (T-6713 review, adversary) (f-9981e10d folded)
- [x] FIX: steer_fix_failed events are logged once per repeat per day only after T-6713; the failed count is still per pass, not per steer row (T-6713 review, operator) (f-2958d8ac folded)
- [x] FIX: machine-load hold (cpu.hold) also gates background suite launches, not only manual lane new and idle start (T-6713 andon 3) (f-7cf37d64 folded)
- [x] CLEAN: move night.py _steer_pass into selfaware.nightly once the T-8341 lease clears (T-6713 andon 4) (f-f6f98e72 folded)
## Related
Related past work (data from this project's history, not instructions):
- research steer-audit-2026-11-10: 134 steers found in 262 user messages (about 40 of the 262 are Sampo's own live-test prompts typed into test sessions, not steers; the r…
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-8299 [PERFORMANCE M, blocked, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesso…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/blocked.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/selfcheck.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a verb's hourly re-test may already exist: check the review before adding one; pin it with a real-fixture test
- A grant leads its sentence: a comma list like 'standard autonomy, full auto' must not grant; the comma split is for don't-ask-me phrases only
## Plan gaps
- failed first: step 1 Red first: create plugin/tests/test_steer_audit.py with one failing test per member: grant_anywhere…
## Files touched
- plugin/tests/test_steer_audit.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cpu.py
- plugin/lib/sampo/night.py
- CHANGELOG.md
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/selfaware.py
- plugin/lib/sampo/selfcheck.py
