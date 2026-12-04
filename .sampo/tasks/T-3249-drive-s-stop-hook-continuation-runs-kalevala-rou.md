---
id: T-3249
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_kalevala.py, CHANGELOG.md, plugin/tests/test_kalevala_fleet.py]
depends_on: [T-3163, T-3265]
source: followup
created: 2026-11-05T21:26:45Z
updated: 2026-12-03T06:22:23Z
builder_model: haiku
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-25T21:25:41Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_kalevala.py, CHANGELOG.md]
resolves: [uncommitted@2026-11-25T21:33:19Z, uncommitted@2026-11-25T21:51:18Z]
review_tree: c4015e8848be
pilot_for: 2026-12-01T16:13:52Z
changes_asked: lane-pilot
changes_asked_tree: c4015e8848be
pilot_tip: 7d907815742999d98f114e8ffbea0bc0af35ef40
pilot_code: c6d3dc977504
pilot_ok: [edge:7d907815742999d98f114e8ffbea0bc0af35ef40]
run_kept: ~/.claude/foreman.lanes/T-3249
predict_noted: 2026-11-25T23:40:31Z
resolve_reported: cap
pilot_outcome: exception
pilot_done_for: 2026-12-01T16:13:52Z
pilot_done_tip: 7da2671aa4b0e97966d8752a3fffc8ec8496af22
deferred_to: T-9591
deferred_tree: c4015e8848be
ptier: normal
ptier_why: claimed M; 7 files; 643 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py
resume_why: the lane pilot gave up resolving its park; its andon: # ANDON: T-3249 review finding (operator, MEDIUM): tower session steps in the user's Stop (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-3249 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_kalev
resume_model: sonnet
parked_tip: 7d907815742999d98f114e8ffbea0bc0af35ef40
parked_for: T-9464
lane_branch: worktree-agent-a3319b516465f8fee
builder_returned: 2026-12-01T16:13:52Z
returned_tip: 2c0353a29f62978b1903e34ca2fa0f9d3b5e7f8f
verify_gaps: []
dead_ask_said: 7d907815742999d98f114e8ffbea0bc0af35ef40
pilot_inputs: 8051b2e62788cd3c4b8fd29abcb86f0da687bd6e618b7ff2b7cc2490e37b1168
changes_asked_at: 2026-12-01T18:19:14Z
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-3249 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_kalev
pilot_done_at: 2026-12-01T16:50:14Z
pilot_exc_tip: 7da2671aa4b0e97966d8752a3fffc8ec8496af22
pilot_exc_tries: 1
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:50:14Z
pilot_gate_key: 7d907815742999d98f114e8ffbea0bc0af35ef40|8051b2e62788cd3c4b8fd29abcb86f0da687bd6e618b7ff2b7cc2490e37b1168
builder: 2026-12-03T06:22:23Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Drive's Stop-hook continuation runs Kalevala rounds too (T-3082 criterion 3's drive…
## Raw request
> Drive's Stop-hook continuation runs Kalevala rounds too (T-3082 criterion 3's drive half: hooks.py _drive, after T-3163 merges since it edits test_hooks.py); and check night's Kalevala loop has a wall-clock cap, not only spend
## Interpretation
Reading 1 (chosen): Kalevala's towers move forward while other work goes on (T-2902: genesis and moons run alongside the main task). Each tower's next step is either a job (spec, seed 2+, select: kalevala.step runs them) or session work (gen-1's seed, each Mission's doc, briefs and critique: rune.step names the command). The drive's Stop-hook continuation names one tower's next session action as a lane-sized item beside the queue's work, and starts a background round when a tower's next stage is a job. Reading 2 (ruled out): the drive only calls kalevala.loop. Ruled out because on 2026-11-06 all 26 towers sat at gen 0: after spec, every tower's gen-1 seed is session work, so job rounds alone never move them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] With towers open and Kalevala not paused, the drive's continuation names one tower's next session action (its rune.step command with --tower) beside the queue's work, a different tower each time, and nothing when Kalevala is paused or the drive is off — verify with `python3 plugin/tests/run.py test_hooks test_kalevala`
- [ ] When a tower's next stage is a job, the drive starts one background kalevala step at idle CPU priority, never two rounds at once and at most one per 15 minutes — verify with `python3 plugin/tests/run.py test_hooks test_kalevala`
## Non-goals
## Approach (options → choice → why)
1) use what exists: kalevala.tower_rows/_tower_state and rune.step(p) already name each tower next command (rune.py:928), kalevala.job_argv (kalevala.py:274) already says which are jobs, kalevala.step (kalevala.py:354) already runs a round with halt/budget checks, steermeter.spawn_detached (steermeter.py:648) is the stamp-file single-flight pattern to copy; hooks._drive_push (hooks.py:6461) has no Kalevala line today. Add a small kalevala.drive_action(p, sid_state) returning the next tower session action (rotating) and a kalevala.spawn_round_detached(p) with a 15-minute stamp, called from _drive_push. likely outcome: towers advance every drive cycle; one extra line. 2) do less: night only (night._kalevala_rounds): fails if towers need gen-1 seeds, which are session work. 3) capture each tower step as a queue task: fails if 26 towers bury user tasks. Choice 1 (85%): only option moving session-work stages and keeping the queue clean.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md; past FIXes T-2895, T-2949, T-3130, T-3265, T-3364.
## Execution prompt
## Steps
1. [x] drive line: next tower session action, rotated
2. [x] background job round from the drive: idle class, single-flight, 15-minute floor
## Resume here
<!-- auto -->
- 2026-12-01T15:54:38Z steps 2/2 done
- git: worktree-agent-a3319b516465f8fee; 6 uncommitted: README.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_kalevala.py, plugin/tests/test_night.py
- touched since last checkpoint: plugin/tests/test_kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_night.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/hooks.py, README.md
- ruled out: drive_round logic, _headless, stage data
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 546 tests in 139.9s (349 jobs, 16 at a time; slowest: FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 9s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 9s, PromptApprovals 9s; cpu 328.8 s; waited 106 s of 140 s wall for a slot (76%), 1313 s summed over jobs); 261 more green in the cache / OK [ran] [tree 0c4f268bd3a9] [world c30dcdb9a4] (2026-11-25T21:43:18Z)
- (step 2) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 6 tests in 28.1s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 26.8 s); 801 more green in the cache / OK [ran] [tree 0c4f268bd3a9] [world c30dcdb9a4] (2026-11-25T21:43:52Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 406 tests in 97.6s (210 jobs, 16 at a time; slowest: Stop 45s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 9s, PluginPins 7s; cpu 250.6 s; waited 31 s of 98 s wall for a slot (32%), 235 s summed over jobs); 418 more green in the cache / OK [ran] [tree 0c4f268bd3a9] [world c30dcdb9a4] (2026-11-25T21:45:39Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → ✗ exit 1 · Ran 621 tests in 208.0s (333 jobs, 16 at a time; slowest: Stop 50s, PreToolUse 22s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_ … lot (37%), 837 s summed over jobs); 196 more green in the cache / FAILED (56 classes: test_hooks.NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s, test_hooks.NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together, test_hooks.ScopeCoversOwnTests, test_hooks.DriveTaskLane, test_hooks.FmSwitchPrompt.test_fm_switch_forge_write_then_run_a_file_that_types_stamps_at_the_write, +51 more) [ran] [tree ff426652b497] [world c30dcdb9a4] (2026-11-25T21:55:48Z)
- (step 1) `env FOREMAN_PILOT_HEADLESS= python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 367 tests in 67.3s (270 jobs, 16 at a time; slowest: NoTaskGateMulti 11s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 9s, NoTaskGateClose 8s; cpu 269.2 s; waited 35 s of 67 s wall for a slot (52%), 271 s summed over jobs); 450 more green in the cache; flaky 2 (red before on these inputs, green now) / OK [ran] [tree ff426652b497] [world c30dcdb9a4] (2026-11-25T21:57:29Z)
- (step 2) `env FOREMAN_PILOT_HEADLESS= python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 5 tests in 26.2s (5 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, PluginFiles 0s; cpu 25.4 s); 812 more green in the cache / OK [ran] [tree ff426652b497] [world c30dcdb9a4] (2026-11-25T21:57:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ff426652b497] (2026-11-25T22:05:52Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ff426652b497] (2026-11-25T22:05:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ff426652b497] (2026-11-25T22:06:15Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ff426652b497] (2026-11-25T22:06:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d5f8bbeb6006] (2026-11-25T22:12:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d5f8bbeb6006] (2026-11-25T22:12:48Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → ✗ exit 1 · Ran 669 tests in 112.5s (231 jobs, 16 at a time; slowest: Stop 48s, PreToolUse 23s, KalevalaStep 21s; cpu 315.1 s; waited 32 s of 113 s wall for a slot (29%), 223 s summed over jobs); 161 more green in the cache / FAILED (3 classes: test_kalevala_fleet.KalevalaFleet, test_hooks.DriveKalevala, test_kalevala.KalevalaDrive) [ran] [tree 3e1d0f5a1f2c] [world c30dcdb9a4] (2026-11-25T22:20:24Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_hooks test_kalevala 2>&1 | tail -80` → ✗ exit 1 · Ran 31 tests in 33.1s (8 jobs, 16 at a time; slowest: KalevalaFleet 6s, DriveKalevala 4s, KalevalaDrive 2s; cpu 34.2 s); 791 more green in the cache / FAILED (3 classes: test_kalevala_fleet.KalevalaFleet, test_hooks.DriveKalevala, test_kalevala.KalevalaDrive) [ran] [tree 3e1d0f5a1f2c] [world c30dcdb9a4] (2026-11-25T22:26:15Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_hooks test_kalevala 2>&1 | tail -80` → ✗ exit 1 · Ran 31 tests in 33.1s (8 jobs, 16 at a time; slowest: KalevalaFleet 6s, DriveKalevala 4s, KalevalaDrive 2s; cpu 34.2 s); 791 more green in the cache / FAILED (3 classes: test_kalevala_fleet.KalevalaFleet, test_hooks.DriveKalevala, test_kalevala.KalevalaDrive) [ran] [tree 3e1d0f5a1f2c] [world c30dcdb9a4] (2026-11-25T22:26:15Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 6 tests in 23.6s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 23.1 s); 807 more green in the cache / OK [ran] [tree fa1e12b9efe0] [world c30dcdb9a4] (2026-11-25T22:34:12Z)
- (step 2) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 6 tests in 24.1s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 23.7 s); 807 more green in the cache / OK [ran] [tree fa1e12b9efe0] [world c30dcdb9a4] (2026-11-25T22:34:37Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 6 tests in 25.5s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 25.1 s); 807 more green in the cache / OK [ran] [tree fa1e12b9efe0] [world c30dcdb9a4] (2026-11-25T22:35:06Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 6 tests in 23.4s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Checks 0s; cpu 22.7 s); 807 more green in the cache / OK [ran] [tree fa1e12b9efe0] [world c30dcdb9a4] (2026-11-25T22:35:30Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 86591ccf1a3e] (2026-11-25T23:34:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 86591ccf1a3e] (2026-11-25T23:34:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 86591ccf1a3e] (2026-11-25T23:34:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 84ce391d325f] (2026-11-25T23:40:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 84ce391d325f] (2026-11-25T23:40:41Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 423 tests in 88.2s (281 jobs, 16 at a time; slowest: PreToolUse 24s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s, NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together 6s; cpu 267.3 s; waited 54 s of 88 s wall for a slot (61%), 501 s summed over jobs); 396 more green in the cache / OK [ran] [tree 5cab4e8b2104] [world c30dcdb9a4] (2026-11-25T23:46:54Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 6 tests in 25.9s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 24.4 s); 813 more green in the cache / OK [ran] [tree 5cab4e8b2104] [world c30dcdb9a4] (2026-11-25T23:47:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5cab4e8b2104] (2026-11-26T00:27:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5cab4e8b2104] (2026-11-26T00:27:49Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5cab4e8b2104] (2026-11-26T00:27:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 40c584fdc91d] (2026-11-26T00:35:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 40c584fdc91d] (2026-11-26T00:35:39Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 40c584fdc91d] (2026-11-26T02:59:35Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 40c584fdc91d] (2026-11-26T02:59:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c9b879f1c8d1] (2026-11-26T03:05:37Z)
- (audit intent) `fm audit run (findings deferred to T-6877)` → ok [tree c9b879f1c8d1] (2026-11-26T03:05:37Z)
- (audit adversary) `fm audit run (findings deferred to T-6877)` → ok [tree c9b879f1c8d1] (2026-11-26T03:05:38Z)
- (audit edge) `fm audit run (findings deferred to T-6877)` → ok [tree c9b879f1c8d1] (2026-11-26T03:05:38Z)
- (audit operator) `fm audit run (findings deferred to T-6877)` → ok [tree c9b879f1c8d1] (2026-11-26T03:05:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → ✗ exit 1 · Ran 967 tests in 126.7s (542 jobs, 14 at a time; slowest: KalevalaStep 23s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 11s; cpu 483.0 s; waited 94 s of 127 s wall for a slot (74%), 679 s summed over jobs); 26 more green in the cache / FAILED (2 classes: test_kalevala.KalevalaDrive, test_hooks.DriveKalevala.test_a_scoped_wait_on_a_background_job_names_no_tower) [ran] [tree 787295aacbc4] [world c30dcdb9a4] (2026-12-01T15:49:05Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks test_kalevala` → ✗ exit 1 · Ran 967 tests in 126.7s (542 jobs, 14 at a time; slowest: KalevalaStep 23s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 11s; cpu 483.0 s; waited 94 s of 127 s wall for a slot (74%), 679 s summed over jobs); 26 more green in the cache / FAILED (2 classes: test_kalevala.KalevalaDrive, test_hooks.DriveKalevala.test_a_scoped_wait_on_a_background_job_names_no_tower) [ran] [tree 787295aacbc4] [world c30dcdb9a4] (2026-12-01T15:49:05Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 29 s [ran] [tree 8587e7f11930] [world c30dcdb9a4] (2026-12-01T15:58:42Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 29 s [ran] [tree 8587e7f11930] [world c30dcdb9a4] (2026-12-01T15:58:42Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 990 tests in 1110.2s (555 jobs, 14 at a time; slowest: PreToolUse 41s, KalevalaStep 27s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s; cpu 529.1 s; waited 1054 s of 1110 s wall for a slot (95%), 13418 s summed over jobs; left free slots to others: a priority run 198 s of 1110 s wall); 10 more green in the cache / OK [ran] [tree 3530007c086ca3c85dd0ba2fbb4b4e02ae55b137] [world c30dcdb9a4] (2026-12-01T16:33:27Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks test_kalevala` → exit 0 · Ran 6 tests in 60.0s (6 jobs, 14 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 31.1 s; waited 14 s of 60 s wall for a slot (24%), 55 s summed over jobs); 985 more green in the cache / OK [ran] [tree 3530007c086ca3c85dd0ba2fbb4b4e02ae55b137] [world c30dcdb9a4] (2026-12-01T16:33:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3530007c086c] (2026-12-01T16:42:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3530007c086c] (2026-12-01T16:42:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c4015e8848be] (2026-12-01T16:50:04Z)
- (audit intent) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T16:50:04Z)
- (audit adversary) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T16:50:06Z)
- (audit operator) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T16:50:06Z)
- (audit maintainer) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T16:50:07Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree c4015e8848be] (2026-12-01T18:19:15Z)
- (audit intent) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T18:19:16Z)
- (audit adversary) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T18:19:17Z)
- (audit operator) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T18:19:17Z)
- (audit maintainer) `fm audit run (findings deferred to T-9591)` → ok [tree c4015e8848be] (2026-12-01T18:19:18Z)
## Log
- 2026-11-05T21:26:45Z created
- 2026-11-06T02:25:07Z set tier=M, depends_on=['T-3163', 'T-3265'], scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/kalevala.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_kalevala.py', 'CHANGELOG.md']
- 2026-11-06T02:25:09Z planned: it has criteria and steps
- 2026-11-18T21:00:01Z criterion 1 verify: `python3 plugin/tests/run.py test_hooks` → `python3 plugin/tests/run.py test_hooks test_kalevala`
- 2026-11-19T03:39:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3249.builder.md
- 2026-11-25T21:25:29Z lane: ~/.claude/foreman.lanes/T-3249 on foreman/T-3249
- 2026-11-25T21:25:41Z focused
- 2026-11-25T21:25:41Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-25T21:25:47Z focused
- 2026-11-25T21:31:05Z scope widened: plugin/lib/sampo/cli.py adds the --jobs-only flag to kalevala step; drive_round's background child runs that argv, so the flag is required by step 2
- 2026-11-25T21:33:27Z hypothesis: the hook tests fail only because the two _drive_push edits (spawn call, rider) were refused by T-6311's lease; the probe showed drive_round works when called directly. Ruled out: drive_round logic, _headless, stage data
- 2026-11-25T21:44:45Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T21:49:18Z lane pilot: tip moved during review (lane was at 2b60bc590c6d, now 2b60bc590c6d); nothing accepted, rerun the pilot
- 2026-11-25T22:00:43Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-25T22:08:19Z lane pilot: changes needed: adversary, edge, operator after 1 fix round (the fix session left a git-ignored file (.fm-scratch/kalevala-plan.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T22:32:01Z hypothesis: the round-1 step() lock makes a second same-home 'machine' in test_kalevala_fleet busy; fix the test to give each machine its own lock (scope widened to test_kalevala_fleet.py, the test the round-1 lock change broke)
- 2026-11-25T22:32:04Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/kalevala.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_kalevala.py', 'CHANGELOG.md', 'plugin/tests/test_kalevala_fleet.py']
- 2026-11-25T23:40:42Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T23:44:39Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-25T23:48:14Z handback: review round 2 findings fixed in 72e0b37b4 (6 tests red then green); test_hooks test_kalevala test_kalevala_fleet test_kalevala_landed test_night green; finish refused from the lane (builder's task): main thread reviews, merges, closes. Lesson: a lock fd handed to a child by env var must be checked against the lock file's inode and held. Accepted lows: a daemonizing grandchild keeps drive.lock; session-only towers are re-read each drive Stop; claims test patches internals
- 2026-11-26T00:35:39Z lane pilot: changes needed: adversary, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T03:19:00Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-26T03:20:47Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T05:46:43Z blocked: the land parked the lane: red_after_merge (resumed 2 times by the queue runner: no more resumes)
- 2026-11-30T04:00:07Z reopened: its dependencies are closed
- 2026-11-30T04:21:40Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T15:43:44Z builder stopped: lane ~/.claude/foreman.lanes/T-3249 removed, work kept on foreman/T-3249
- 2026-12-01T15:43:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3249.builder.md
- 2026-12-01T15:46:17Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a3319b516465f8fee: its start point is now this checkout's (was cf9751cfd); work done in the other is not in this diff
- 2026-12-01T15:46:17Z focused
- 2026-12-01T15:46:26Z focused
- 2026-12-01T16:50:14Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-3249 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_kalev
- 2026-12-01T16:59:48Z blocked: the lane pilot gave up resolving its park; its andon: # ANDON: T-3249 review finding (operator, MEDIUM): tower session steps in the user's Stop (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-3249 not accepted, nothing recorded: (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T06:12:02Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3319b516465f8fee (branch foreman/T-3249, worktree-agent-a3319b516465f8fee kept: not merged)
- 2026-12-03T06:13:06Z unblocked
- 2026-12-03T06:22:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3249.builder.md
## Follow-ups captured
- [ ] FEATURE: Thread p.root through stage and next_action (~15 callers: board.py, live.py, cli.py, hooks.py 937/7834) so plan_gaps/waits_on_user never fall back to os.getcwd() for a git read's folder (T-5916 follow-up) (f-68c21797 discovered)
- [ ] FEATURE: Headless builders skip the haiku-mode rewrite the hook applies (hooks.py:4340); and usage --agents' events read-back drops older spawn events once a busy log passes 400k lines (cost.py _agents) (f-416bd2fc discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-3843 [FEATURE L, done, 4 steps] FEATURE: Kalevala climbs unattended: after T-3841 every tower is past spec and waits on… — lesson: An engine with a step only a person …
- T-5182 [FEATURE S, done, 3 steps] The Moons page filters by grounding and badges a drawn moon
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- decision 2026-11-06: T-3082 closes with the drive's Stop hook not running Kalevala rounds; night runs them. Wiring the drive (and handing gen-1 seeds to sessions) is T-3…
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py, plugin/tests/test_kalevala.py, plugin/tests/test_kalevala_landed.py
## Preflight
Changed in scope since this was planned (2026-11-05): CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_hooks.py, plugin/tests/test_kalevala.py, plugin/tests/test_kalevala_fleet.py; re-ground the plan against them before editing
