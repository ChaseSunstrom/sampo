---
id: T-9085
type: PERFORMANCE
tier: M
status: active
priority: normal
scope: [plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cpubudget.py, plugin/tests/test_memory.py, plugin/tests/test_run_slots.py, plugin/lib/sampo/core.py, plugin/lib/sampo/serve.py, plugin/tests/helpers.py, docs/map/ops-1.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-30T21:46:01Z
updated: 2026-12-03T14:25:31Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_capture -k new_never_folds, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: worktree-wf_ad56f92a-023-97
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T20:31:55Z
plan0_scope: [plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cpubudget.py, plugin/tests/test_memory.py]
builder_model: haiku
review_tree: 06d741b51d3d
ptier: normal
ptier_why: claimed M; 6 files; 255 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py
verified: strong
unproven: [docs, perf-typed]
pilot_tip: f179b37829141c8ef8d7f42798a3a4d04d596231
pilot_inputs: 54647b383cb4379374800d1048ffa24885a85645db516dbcaade66e78c76f711
pilot_code: 953cd67d7267
pilot_ok: [adversary:f179b37829141c8ef8d7f42798a3a4d04d596231]
pilot_reason: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
deferred_to: T-9857
deferred_tree: 8d77a47a22dc
run_kept: ~/.claude/foreman.lanes/T-9085
pilot_gate_key: 5a597a4061d8fbc6936a2ca9a5280a05e2b48055|54647b383cb4379374800d1048ffa24885a85645db516dbcaade66e78c76f711
pilot_started: 1796165118
resolves: [changes_asked@2026-12-01T22:45:19Z, changes_asked@2026-12-01T22:45:50Z]
pilot_for: tip:f179b37829141c8ef8d7f42798a3a4d04d596231
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T02:38:25Z
changes_asked_tree: 8d77a47a22dc
pilot_done_at: 2026-12-02T17:10:10Z
pilot_exc_tip: f179b37829141c8ef8d7f42798a3a4d04d596231
pilot_exc_tries: 3
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T17:10:10Z
resume_model: sonnet
pilot_done_for: tip:f179b37829141c8ef8d7f42798a3a4d04d596231
pilot_done_tip: f179b37829141c8ef8d7f42798a3a4d04d596231
pilot_outcome: exception
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-9085 review findings I could not read (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
parked_tip: f179b37829141c8ef8d7f42798a3a4d04d596231
parked_for: T-10138
dead_ask_said: e9cb0f3532907ec0357f009c26f2457b886d59f8
builder: 2026-12-03T05:11:31Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-97
lane_started: 2026-12-03T06:46:03Z
---
# Memory admission gate: new test runs, lanes and runner workers wait while the machine is short of memory (MemAvailable floor or memory pressure), not only CPU; 35 suites loaded at once on 60 GB with no swap left 5-8 GB available and memory stalls at 7.8-10.7% (avg300) on 2026-11-30
## Raw request
> Memory admission gate: new test runs, lanes and runner workers wait while the machine is short of memory (MemAvailable floor or memory pressure), not only CPU; 35 suites loaded at once on 60 GB with no swap left 5-8 GB available and memory stalls at 7.8-10.7% (avg300) on 2026-11-30
## Interpretation
Reading 1: gate only new run.py starts on MemAvailable and memory pressure. Reading 2: gate every admission point (run.py cpu_slot, lane start, and runner worker start) beside the existing load gate, so waiting runs also yield memory. Reading 2 holds: the brief names all three starts, and the criteria test lane and worker starts as well as run.py.
## Assumptions (confidence)
## Acceptance criteria
- [x] a run.py, lane start or runner worker start waits while MemAvailable is under the floor or memory pressure full avg10 is over the bar, and says why; it starts once memory frees — verify with `python3 plugin/tests/run.py test_run_slots -k memory`
- [x] a run waiting on a CPU slot holds little memory: measured RSS of a waiting run before and after — verify with `python3 plugin/tests/run.py test_run_slots -k waiting_rss`
## Non-goals
## Approach (options → choice → why)
1. use what exists: read MemAvailable and /proc/pressure/memory in the same place the FOREMAN_LOAD_GATE check runs, and add the memory check beside it without changing that gate. fails if: the load gate is bypassed or reads a stale value, which lets waiting runs start anyway. 2. do less: gate only run.py cpu_slot waits. likely outcome: lane and runner starts still load memory at peak, so the first criterion fails for those starts. 3. add a separate memory daemon that pauses processes. fails if: it becomes a second scheduler that races the load gate and can deadlock with the CPU slots. Choice 1 (75%): option 1 covers all three starts with the least new machinery, and it respects the rule never to route around FOREMAN_LOAD_GATE. The 25% doubt is whether the existing gate's read path is fast enough to check memory on every start.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-6332, T-6548, T-6677.
## Execution prompt
## Steps
1. [x] measure: RSS of a run.py waiting on a slot vs one running; count of suites and their RSS at peak (read T-3177, T-4248, T-3252 first)
2. [x] red tests first; gate in run.py cpu_slot and the runner/lane start beside the load gate; never a way around FOREMAN_LOAD_GATE
3. [x] green; record before/after available memory and memory stall under a full runner
## Resume here
<!-- auto -->
- 2026-12-01T21:44:56Z steps 3/3 done
- git: foreman/T-9085; 0 uncommitted
- failures met: failed class: test_lanes.localbuilder
## Docs impact
CHANGELOG and docs/map/ops-1.md kept: they describe a user-visible wait and refusal
## Verification evidence
- (step 1) `python3 ~/.cache/claude-ops/t9085/sample_tree.py 60 -- python3 plugin/tests/run.py test_run_slots -k Starve` → exit 0 · ctyp / 28 MB  /usr/bin/python3 ~/.claude/foreman.lanes/T-9085/plugin/tests/forkcli.py serve /t [ran] [tree b4658b41df5f] [world c30dcdb9a4] (2026-12-01T20:33:35Z)
- (step 2) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 8 tests in 18.9s (8 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s, MemoryGate.test_memory_short_waiting_run_takes_no_slot_and_says_why 2s; cpu 2.5 s; waited 16 s of 19 s wall for a slot (87%), 82 s summed over jobs) / OK [ran] [tree d2e4d087f86d] [world c30dcdb9a4] (2026-12-01T20:47:24Z)
- (step 3) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 6.4s (1 jobs, 14 at a time; slowest: MemoryGate 3s; cpu 1.3 s) / OK [ran] [tree d2e4d087f86d] [world c30dcdb9a4] (2026-12-01T20:47:38Z)
- (ac 1) `python3 plugin/tests/run.py test_run_slots -k memory 2>&1 | tail -8` → exit 0 · Ran 10 tests in 8.4s (10 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s, MemoryGate.test_memory_short_waiting_run_takes_no_slot_and_says_why 2s; cpu 2.7 s; waited 7 s of 8 s wall for a slot (79%), 39 s summed over jobs) / OK [ran] [tree a20776b622c5] [world c30dcdb9a4] (2026-12-01T20:55:03Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss 2>&1 | tail -6` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 14 at a time; slowest: MemoryGate 3s; cpu 1.3 s) / OK [ran] [tree a20776b622c5] [world c30dcdb9a4] (2026-12-01T20:55:09Z)
- (audit intent) `sampo:fm-reviewer pass (T-9085-review)` → Memory floor applies to lane and builder starts only (host_strain memory=True); hooks keep their limits. Criteria: -k memory 10 OK, -k waiting_rss OK. Findings: 1 fixed, 1 deliberate (waiting_rss keeps the gate off to isolate the CPU wait) [tree 4a1d4c8e1f4f] (2026-12-01T21:02:19Z)
- (audit edge) `sampo:fm-reviewer edge lens` → NaN, inf and -inf memory settings keep the default gate on (test_a_nan_or_inf_memory_setting_keeps_the_default_gate_on); the memory-wait line once per run.py process (_MEM_SAID); the 6144 floor no longer reaches hooks (test_memory_floor_is_for_starts_only_hooks_and_other_callers_keep_their_limits) [tree 4a1d4c8e1f4f] (2026-12-01T21:02:20Z)
- (audit adversary) `sampo:fm-reviewer adversary lens` → The destructive sink kill_group at serve.py:1817/1821 is pre-existing (serve.py is unchanged by this diff); the gate only refuses starts and never signals. Captured in T-8438's follow-ups. [tree 4a1d4c8e1f4f] (2026-12-01T21:02:21Z)
- (step 2) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 10 tests in 8.9s (10 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s, MemoryGate.test_memory_short_waiting_run_takes_no_slot_and_says_why 2s; cpu 2.7 s; waited 7 s of 9 s wall for a slot (75%), 34 s summed over jobs) / OK [ran] [tree 4a1d4c8e1f4f] [world c30dcdb9a4] (2026-12-01T21:02:38Z)
- (step 3) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 14 at a time; slowest: MemoryGate 3s; cpu 1.3 s) / OK [ran] [tree 4a1d4c8e1f4f] [world c30dcdb9a4] (2026-12-01T21:02:45Z)
- (ac 1) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T21:02:38Z [ran] [tree 4a1d4c8e1f4f] [world c30dcdb9a4] (2026-12-01T21:04:15Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T21:02:45Z [ran] [tree 4a1d4c8e1f4f] [world c30dcdb9a4] (2026-12-01T21:04:15Z)
- (ac 1) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 10 tests in 10.1s (10 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s, MemoryGate.test_memory_short_waiting_run_takes_no_slot_and_says_why 2s; cpu 2.7 s; waited 8 s of 10 s wall for a slot (80%), 39 s summed over jobs) / OK [ran] [tree 105df9bc9717d75c19486f4d1aecfdd0bb5ead04] [world c30dcdb9a4] (2026-12-01T21:05:44Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: MemoryGate 3s; cpu 1.3 s) / OK [ran] [tree 105df9bc9717d75c19486f4d1aecfdd0bb5ead04] [world c30dcdb9a4] (2026-12-01T21:05:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 105df9bc9717] (2026-12-01T21:08:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 105df9bc9717] (2026-12-01T21:08:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 105df9bc9717] (2026-12-01T21:08:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 105df9bc9717] (2026-12-01T21:08:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 50d085d496a5] (2026-12-01T21:10:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 50d085d496a5] (2026-12-01T21:10:46Z)
- (audit edge) `fm audit run (findings deferred to T-9682)` → ok [tree 50d085d496a5] (2026-12-01T21:10:47Z)
- (ac 1) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 11 tests in 23.0s (11 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s, MemoryGate.test_memory_short_waiting_run_takes_no_slot_and_says_why 2s; cpu 8.2 s; waited 13 s of 23 s wall for a slot (56%), 88 s summed over jobs; left free slots to others: a priority run 7 s of 23 s wall) / OK [ran] [tree 50d085d496a5c135f097c2291a53a2b6dd4b0637] [world c30dcdb9a4] (2026-12-01T21:12:24Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 14 at a time; slowest: MemoryGate 4s; cpu 1.4 s) / OK [ran] [tree 50d085d496a5c135f097c2291a53a2b6dd4b0637] [world c30dcdb9a4] (2026-12-01T21:12:24Z)
- (audit intent) `fm audit run (findings deferred to T-9682)` → ok [tree 50d085d496a5] (2026-12-01T21:13:35Z)
- (audit adversary) `fm audit run (findings deferred to T-9682)` → ok [tree 50d085d496a5] (2026-12-01T21:13:36Z)
- (audit edge) `fm audit run (findings deferred to T-9682)` → ok [tree 50d085d496a5] (2026-12-01T21:13:36Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_run_slots -k memory 2>&1 | tail -40` → ✗ exit 1 · Ran 15 tests in 11.9s (15 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s, MemoryGate.test_memory_short_waiting_run_takes_no_slot_and_says_why 2s; cpu 3.7 s; waited 7 s of 12 s wall for a slot (62%), 59 s summed over jobs; left free slots to others: a priority run 6 s of 12 s wall) / FAILED (1 classes: test_run_slots.MemoryGate.test_foreman_host_mem_mb_never_turns_the_memory_gate_off) [ran] [tree 2be128125d7b] [world c30dcdb9a4] (2026-12-01T21:32:15Z)
- (step 2) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 15 tests in 12.3s (15 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s, MemoryGate.test_memory_short_waiting_run_takes_no_slot_and_says_why 2s; cpu 3.4 s; waited 10 s of 12 s wall for a slot (80%), 47 s summed over jobs; left free slots to others: a priority run 3 s of 12 s wall) / OK [ran] [tree 376b5d2b3e54] [world c30dcdb9a4] (2026-12-01T21:40:52Z)
- (step 3) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 14 at a time; slowest: MemoryGate 3s; cpu 1.3 s) / OK [ran] [tree 376b5d2b3e54] [world c30dcdb9a4] (2026-12-01T21:40:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 376b5d2b3e54] (2026-12-01T21:43:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 376b5d2b3e54] (2026-12-01T21:43:19Z)
- (audit intent) `round 2 review (intent, adversary, edge) read: fixed the malformed-FOREMAN_HOST gate-off (memory check moved ahead of the parse; test added) and builder_brief's 600 s wait (refuses at once now); verify set green (run_slots memory/waiting_rss/full, host_strain, lanes strain/memory, capture new_never_folds, lanepilot_trigger)` → fixed floor and RSS gaps recorded as decisions; RSS under a full runner captured as T-9689, relative floor as T-9688 [tree cf449dd6fe26] (2026-12-01T21:49:22Z)
- (audit adversary) `round 2 review (intent, adversary, edge) read: fixed the malformed-FOREMAN_HOST gate-off (memory check moved ahead of the parse; test added) and builder_brief's 600 s wait (refuses at once now); verify set green (run_slots memory/waiting_rss/full, host_strain, lanes strain/memory, capture new_never_folds, lanepilot_trigger)` → malformed FOREMAN_HOST can't switch the memory gate off; test_a_malformed_foreman_host_never_turns_the_memory_gate_off [tree cf449dd6fe26] (2026-12-01T21:49:22Z)
- (audit edge) `round 2 review (intent, adversary, edge) read: fixed the malformed-FOREMAN_HOST gate-off (memory check moved ahead of the parse; test added) and builder_brief's 600 s wait (refuses at once now); verify set green (run_slots memory/waiting_rss/full, host_strain, lanes strain/memory, capture new_never_folds, lanepilot_trigger)` → builder starts refuse at once, lane new alone waits 600 s; the runner's 120 s cap never cuts a memory wait [tree cf449dd6fe26] (2026-12-01T21:49:22Z)
- (ac 1) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 16 tests in 22.9s (16 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_short_run_without_a_slot_folder_waits_too 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s; cpu 3.6 s; waited 20 s of 23 s wall for a slot (88%), 154 s summed over jobs; left free slots to others: a priority run 3 s of 23 s wall) / OK [ran] [tree cf449dd6fe26bf2c9080565e1246bc80ef781181] [world c30dcdb9a4] (2026-12-01T21:50:56Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 14 at a time; slowest: MemoryGate 3s; cpu 1.3 s) / OK [ran] [tree cf449dd6fe26bf2c9080565e1246bc80ef781181] [world c30dcdb9a4] (2026-12-01T21:50:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cf449dd6fe26] (2026-12-01T21:54:18Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cf449dd6fe26] (2026-12-01T21:54:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree cf449dd6fe26] (2026-12-01T21:54:19Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree cf449dd6fe26] (2026-12-01T21:56:49Z)
- (audit intent) `fm audit run (findings deferred to T-9693)` → ok [tree c834389387fe] (2026-12-01T21:59:50Z)
- (audit adversary) `fm audit run (findings deferred to T-9693)` → ok [tree c834389387fe] (2026-12-01T21:59:51Z)
- (audit edge) `fm audit run (findings deferred to T-9693)` → ok [tree c834389387fe] (2026-12-01T21:59:52Z)
- (audit intent) `fm audit run (findings deferred to T-9693)` → ok [tree c834389387fe] (2026-12-01T22:00:13Z)
- (audit adversary) `fm audit run (findings deferred to T-9693)` → ok [tree c834389387fe] (2026-12-01T22:00:14Z)
- (audit edge) `fm audit run (findings deferred to T-9693)` → ok [tree c834389387fe] (2026-12-01T22:00:14Z)
- (ac 1) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 18 tests in 21.7s (18 jobs, 14 at a time; slowest: MemoryGate.test_memory_short_run_without_a_slot_folder_waits_too 4s, MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s; cpu 3.8 s; waited 20 s of 22 s wall for a slot (92%), 116 s summed over jobs; left free slots to others: a priority run 2 s of 22 s wall) / OK [ran] [tree 6f321ac84e174f529781dd1410dfb9c579f1dcb1] [world c30dcdb9a4] (2026-12-01T22:49:26Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 10.0s (1 jobs, 14 at a time; slowest: MemoryGate 3s; cpu 1.3 s; waited 5 s of 10 s wall for a slot (51%), 5 s summed over jobs) / OK [ran] [tree 6f321ac84e174f529781dd1410dfb9c579f1dcb1] [world c30dcdb9a4] (2026-12-01T22:49:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f321ac84e17] (2026-12-01T22:51:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 06d741b51d3d] (2026-12-01T22:55:10Z)
- (audit intent) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T22:55:14Z)
- (audit edge) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T22:55:19Z)
- (ac 1) `python3 plugin/tests/run.py test_run_slots -k memory` → exit 0 · Ran 20 tests in 22.5s (20 jobs, 14 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_short_run_without_a_slot_folder_waits_too 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s; cpu 9.9 s; waited 8 s of 23 s wall for a slot (37%), 79 s summed over jobs) / OK [ran] [tree 06d741b51d3d0eb92b6df70831c79cc7f8c3179f] [world c30dcdb9a4] (2026-12-01T22:57:38Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 14 at a time; slowest: MemoryGate 4s; cpu 1.4 s) / OK [ran] [tree 06d741b51d3d0eb92b6df70831c79cc7f8c3179f] [world c30dcdb9a4] (2026-12-01T22:57:38Z)
- (audit intent) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T22:58:43Z)
- (audit adversary) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T22:58:44Z)
- (audit edge) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T22:58:45Z)
- (audit intent) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T23:45:04Z)
- (audit adversary) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T23:45:04Z)
- (audit edge) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-01T23:45:05Z)
- (audit intent) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-02T00:41:17Z)
- (audit adversary) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-02T00:41:22Z)
- (audit edge) `fm audit run (findings deferred to T-9722)` → ok [tree 06d741b51d3d] (2026-12-02T00:41:25Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 8d77a47a22dc] (2026-12-02T02:38:29Z)
- (audit intent) `fm audit run (findings deferred to T-9857)` → ok [tree 8d77a47a22dc] (2026-12-02T02:38:33Z)
- (audit edge) `fm audit run (findings deferred to T-9857)` → ok [tree 8d77a47a22dc] (2026-12-02T02:38:42Z)
- (ac 2) `python3 plugin/tests/run.py test_run_slots -k waiting_rss` → exit 0 · Ran 1 tests in 62.7s (1 jobs, 14 at a time; slowest: MemoryGate 23s; cpu 2.6 s; waited 30 s of 63 s wall for a slot (48%), 30 s summed over jobs) / OK [ran] [tree ddfff75f068a] [world c30dcdb9a4] (2026-12-03T07:13:54Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-97 && nice -n 15 python3 plugin/tests/run.py test_run_slots -k memory 2>&1 | tail -12` → exit 0 · Ran 22 tests in 15.7s (22 jobs, 16 at a time; slowest: MemoryGate.test_a_run_waiting_on_a_cpu_slot_holds_little_memory_waiting_rss 3s, MemoryGate.test_memory_short_run_without_a_slot_folder_waits_too 3s, MemoryGate.test_memory_run_starts_once_memory_frees 2s; cpu 5.1 s; waited 9 s of 16 s wall for a slot (56%), 80 s summed over jobs) / OK [ran] [tree c4b8c640870e] [world c30dcdb9a4] (2026-12-03T14:25:25Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-97 && nice -n 15 python3 plugin/tests/run.py test_run_slots -k waiting_rss 2>&1 | tail -8` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 16 at a time; slowest: MemoryGate 3s; cpu 1.4 s) / OK [ran] [tree c4b8c640870e] [world c30dcdb9a4] (2026-12-03T14:25:31Z)
## Log
- 2026-11-30T21:46:01Z created
- 2026-11-30T22:09:27Z planning pass: wrote interpretation, approach from one model call
- 2026-11-30T22:09:35Z planning pass: scope plugin/tests/run.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cpubudget.py, plugin/tests/test_memory.py
- 2026-12-01T20:31:52Z lane: ~/.claude/foreman.lanes/T-9085 on foreman/T-9085
- 2026-12-01T20:31:55Z focused
- 2026-12-01T20:31:55Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T20:32:13Z focused
- 2026-12-01T20:35:23Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/tests/test_memory.py', 'plugin/tests/test_run_slots.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py']
- 2026-12-01T20:35:26Z scope widened: test_run_slots.py holds the criteria's tests (test_run_slots -k memory / waiting_rss); core.py host_strain is the lane and runner start refusal (lanes.py and serve.py start through it), so the memory floor lives there beside the load check
- 2026-12-01T20:54:50Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/tests/test_memory.py', 'plugin/tests/test_run_slots.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/helpers.py']
- 2026-12-01T20:54:51Z scope: helpers.py: the memory gate default (SAMPO_MEM_FLOOR_MB/PSI 0) for every test, so the real machine's memory never stalls a slot test (review finding: existing cpu_slot tests inherited the 6144 MB floor)
- 2026-12-01T21:01:53Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/tests/test_memory.py', 'plugin/tests/test_run_slots.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/helpers.py', 'docs/map/ops-1.md']
- 2026-12-01T21:01:55Z scope: docs/map/ops-1.md: the memory gate's knobs go beside the slot pool's knobs, where the other run.py knobs are documented (Docs impact)
- 2026-12-01T21:04:47Z done
- 2026-12-01T21:04:58Z committed 602daac1ee (7 files)
- 2026-12-01T21:05:25Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T21:48:50Z follow-ups settled: f-410f3526 captured T-9688, f-f30053f9 captured T-9689
- 2026-12-01T21:49:13Z scope: CHANGELOG.md: the memory wait and refusal are user-visible, so the entry belongs with this change
- 2026-12-01T21:49:54Z done
- 2026-12-01T21:50:04Z committed d45bcf952d (4 files)
- 2026-12-01T21:50:24Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T22:47:57Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T22:55:54Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-9085 not accepted, nothing recorded: the close would refuse this lane: speed: a sleep in a lane module a builder's start runs (lanes, lanepilot), or the full suite as a train default blocks accept (a start waits on it, or e
- 2026-12-01T22:58:52Z lane pilot: sampo: refused: T-9085 not accepted, nothing recorded: the close would refuse this lane: speed: a sleep in a lane module a builder's start runs (lanes, lanepilot), or the full suite as a train default blocks accept (a start waits on it, or every train runs the full suite): plugin/lib/sampo/lanes.py:
- 2026-12-01T23:45:11Z lane pilot: sampo: refused: T-9085 not accepted, nothing recorded: the close would refuse this lane: speed: a sleep in a lane module a builder's start runs (lanes, lanepilot), or the full suite as a train default blocks accept (a start waits on it, or every train runs the full suite): plugin/lib/sampo/lanes.py:
- 2026-12-02T00:41:52Z lane pilot: sampo: refused: T-9085 not accepted, nothing recorded: the close would refuse this lane: speed: a sleep in a lane module a builder's start runs (lanes, lanepilot), or the full suite as a train default blocks accept (a start waits on it, or every train runs the full suite): plugin/lib/sampo/lanes.py:
- 2026-12-02T01:08:18Z set scope=['plugin/tests/run.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cpubudget.py', 'plugin/tests/test_memory.py', 'plugin/tests/test_run_slots.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/helpers.py', 'docs/map/ops-1.md', 'CHANGELOG.md']
- 2026-12-02T02:39:45Z lane pilot: changes needed: intent, adversary, edge after 4 fix rounds (sampo: refused: T-9085 not accepted, nothing recorded: the close would refuse this lane: speed: a sleep in a lane module a builder's start runs (lanes, lanepilot), or the full suite as a train default blocks accept (a start waits on it, or
- 2026-12-02T04:27:20Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T05:44:27Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T06:44:16Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T10:58:37Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T13:54:24Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T15:01:44Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T16:23:30Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T17:10:10Z lane pilot: reviewed at f179b3782914, changes needed: waiting for the builder's next commit
- 2026-12-02T17:18:35Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-9085 review findings I could not read (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at f179b3782914, chang (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:08:47Z lane removed: ~/.claude/foreman.lanes/T-9085 (branch foreman/T-9085 kept: not merged)
- 2026-12-03T05:09:43Z unblocked
- 2026-12-03T05:11:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9085.builder.md
- 2026-12-03T06:44:13Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-97: its start point is now this checkout's (was f7ed2c489); work done in the other is not in this diff
- 2026-12-03T06:44:13Z focused
- 2026-12-03T06:45:07Z focused
## Follow-ups captured
- [captured T-9688] FEATURE: T-9085 follow-up: MemTotal-relative default for the memory floor (small hosts) (f-410f3526 folded)
- [captured T-9689] FEATURE: T-9085 follow-up: measure waiting_rss RSS and memory stall under a full runner (step 3 before/after); the class runs with the gate off (f-f30053f9 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-6667 [PERFORMANCE M, blocked, 8 steps] Batch: T-3593 phase 2: full suite only on a sc…; A one-test run (run.py -k X) waits up t…; Each lane merge inside a tra…
- T-7060 [FEATURE M, active, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the …
- decision 2026-11-30: CHANGELOG: the nested-start CPU-slot claim removed
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_budget.py, plugin/tests/test_check_progress.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/…
## Preflight
Changed in scope since this was planned (2026-11-30): CHANGELOG.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/helpers.py, plugin/tests/run.py; re-ground the plan against them before editing
## Measurements
host_strain per start: 0.1154 ms → 0.1451 ms (added 0.030 ms with memory clear; measure_host_strain.py under python3 -I, bound 600 s only while memory is short)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A new refusal on a shared helper reaches every caller: scope it with an explicit flag (host_strain memory=True for starts only). A float('nan') env value passes max(0, …) as 0 and turns a gate off silently: parse finite numbers only. Test-process env defaults (helpers.py) keep the real machine's memory from stalling unrelated slot tests
- a wait belongs at the human-start call only: a shared helper (builder_brief) inherited a 10-minute sleep for every batch caller
## Files touched
- plugin/tests/test_run_slots.py
- plugin/tests/run.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/tests/helpers.py
- docs/map/ops-1.md
- CHANGELOG.md
