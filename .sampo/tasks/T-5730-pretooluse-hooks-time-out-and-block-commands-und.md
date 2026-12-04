---
id: T-5730
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cpu.py, plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/measure.py]
depends_on: []
source: user
created: 2026-11-22T07:18:26Z
updated: 2026-12-03T13:53:24Z
builder_model: haiku
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T08:29:09Z
plan0_scope: []
pilot_for: tip:f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
plan_verify: [python3 plugin/tests/test_bench_hooks.py, python3 plugin/tests/bench_hooks.py]
lane_branch: worktree-wf_d25c2ce3-6ea-134
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
pilot_started: 1795856012
resolves: [uncommitted@2026-11-28T08:53:32Z, uncommitted@2026-11-28T08:54:37Z]
review_tree: 5693370dcd42
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T22:05:35Z
changes_asked_tree: 5693370dcd42
pilot_reason: 
pilot_done_at: 2026-11-29T05:03:23Z
pilot_exc_tip: f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
pilot_exc_tries: 3
run_kept: ~/.claude/foreman.lanes/T-5730
pilot_tip: f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
pilot_code: 6c6e5872a31c
pilot_ok: []
pilot_inputs: 9b12560bf8ce87d3edda4ab39ffc8be86979e9650fb24b55c0a7d31dd0322399
pilot_exc_code: 4daa2c3614ed
pilot_exc_at: 2026-11-29T05:03:23Z
resume_why: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: plugin/lib/sampo/core.py is outside this task's lease scope (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane)
pilot_done_for: tip:f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
pilot_done_tip: f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
pilot_outcome: accepted
deferred_to: T-7872
deferred_tree: 5693370dcd42
reviewed_tip: f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
ptier: normal
ptier_why: claimed M; 6 files; 530 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py
accepted_tip: f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
accepted_at: 1795930949.3
resume_model: sonnet
parked_tip: f5b30a2079d5fa9f1c1a82655b302b2671a0b6ba
parked_for: T-9486
dead_ask_said: ca866ac298a237123b4234c0c5fadf945433c446
builder: 2026-12-03T13:50:37Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_d25c2ce3-6ea-134
lane_started: 2026-12-03T13:51:16Z
---
# PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
## Raw request
> FIX!: PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at load 48, make the PreToolUse path fit its timeout with margin (fast path for read-only commands, no heavy imports, no ledger scans), and on a timeout fail open for read-only commands while guarded categories stay closed
> CONTEXT: the user 2026-11-22: "And also fixing stuff like that that costs extra turns, where you just failed a command, and keep having to create scripts that waste context and time, etc." and "And again, nothing should sacrifice quality, super super cheap, fast, efficient and performant, etc." Seen this hour: four plans took five lane-brief rounds (each refusal surfaced the next gap: Interpretation, confidence, use-what-exists, do-less, then a separate cold rival read), `sampo task plan --file` existed but `sampo which "fill a whole plan in one call"` did not find it, the guard's pgrep self-match and computed-target refusals forced scratch scripts, and a PreToolUse hook timed out under load 48 on 16 cores ("PreToolUse:Bash hook error: timed out; blocking because onFailure is block").
## Interpretation
Reading 1: a PreToolUse hook never blocks a command because the machine is busy. Its p50 and p99 are measured under load. Its hot path does no work that scales with load (imports, subprocesses, state reads beyond a cached tail). On its own deadline it fails open for non-guard notes, and fails closed only for the guard's own deny rules, which are quick. Reading 2: just raise the timeout further. Chosen: Reading 1. T-5533 raised the timeout, and a timeout that scales with load still blocks at the next load peak.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Under the hook's internal deadline the guard decision is still made, notes are skipped with a ledger line, and the call is never blocked by a timeout — verify with `python3 plugin/tests/run.py test_hooks -k deadline`
- [ ] The loaded hook bench records p50/p99 under 16 busy loops and fails above the budget — verify with `python3 plugin/tests/run.py test_bench_hooks -k loaded`
## Non-goals
## Approach (options → choice → why)
1) use what exists: T-5533's higher timeout in hooks.json and the hook bench (test_bench_hooks). Outcome: fewer timeouts. Fails at load above 40, as seen at 01:30. 2) do less: measure only. Outcome: numbers. Fails because the blocking stays. 3) an internal deadline inside the hook (default 70% of the hooks.json timeout). The guard's deny check runs first (pure, quick). Notes, ledger writes and advisories run after it and are skipped once the deadline is near, with a 'skipped: load' ledger line. The bench gains a loaded mode (16 busy loops niced to 0) that records p50 and p99 and fails above the budget. Outcome: no blocked command, and the guard is still enforced. Fails if the guard itself is slow under load; the loaded bench catches it. Choice 3 (80%): enforced guard, best-effort notes, and a measured loaded budget.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/fmguard.py; past FIXes T-6441, T-6706, T-6756, T-7358.
## Execution prompt
## Steps
1. [x] Write red tests for the deadline ordering and the loaded bench
2. [x] Add the internal deadline with guard-first ordering
3. [x] Add the loaded bench mode and record the numbers
## Resume here
<!-- auto -->
- 2026-12-03T08:15:35Z steps 3/3 done
- git: worktree-wf_26d65610-899-97; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, ANDON.md
- ruled out: `python3 plugin/tests/run.py test_hooks` ×3 on step 1, failing the same way
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k nonexistent_red_marker` → ✗ exit 1 · run.py: no test matches test_bench_hooks with -k nonexistent_red_marker [ran] [tree ff81cb035ed4] [world c30dcdb9a4] (2026-11-22T08:32:16Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → ✗ exit 1 · Ran 3 tests in 4.3s (1 jobs, 16 at a time; slowest: LoadedBench 0s; cpu 1.2 s) / FAILED (1 classes: test_bench_hooks.LoadedBench) [ran] [tree ff81cb035ed4] [world c30dcdb9a4] (2026-11-22T08:32:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline 2>&1 | tail -25` → exit 0 · Ran 10 tests in 5.1s (1 jobs, 16 at a time; slowest: HookDeadline 4s; cpu 1.4 s) / OK [ran] [tree bd27dc07dc1f] [world c30dcdb9a4] (2026-11-22T08:33:41Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 3 tests in 7.0s (1 jobs, 16 at a time; slowest: LoadedBench 5s; cpu 13.0 s) / OK [ran] [tree b0a2be8444f6] [world c30dcdb9a4] (2026-11-22T08:34:07Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 32.4s (1 jobs, 16 at a time; slowest: LoadedBench 14s; cpu 94.5 s; waited 17 s of 32 s wall for a slot (51%), 17 s summed over jobs) / OK [ran] [tree 09e9b0cc2acd] [world c30dcdb9a4] (2026-11-22T08:37:49Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 10 tests in 7.5s (1 jobs, 16 at a time; slowest: HookDeadline 4s; cpu 1.4 s) / OK [ran] [tree 09e9b0cc2acd] [world c30dcdb9a4] (2026-11-22T08:37:59Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 10 tests in 12.2s (1 jobs, 16 at a time; slowest: HookDeadline 4s; cpu 1.4 s; waited 7 s of 12 s wall for a slot (57%), 7 s summed over jobs) / OK [ran] [tree 09e9b0cc2acd] [world c30dcdb9a4] [rewound] (2026-11-22T08:38:56Z)
- (step 3) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 21.6s (1 jobs, 16 at a time; slowest: LoadedBench 13s; cpu 87.4 s; waited 7 s of 22 s wall for a slot (32%), 7 s summed over jobs) / OK [ran] [tree 09e9b0cc2acd] [world c30dcdb9a4] [rewound] (2026-11-22T08:39:20Z)
- `python3 plugin/tests/run.py test_hooks -k deadline` → ✗ exit 1 · Ran 10 tests in 20.9s (1 jobs, 16 at a time; slowest: HookDeadline 1s; cpu 5.4 s; waited 13 s of 21 s wall for a slot (60%), 13 s summed over jobs) / FAILED (1 classes: test_hooks.HookDeadline) (start tree + this task's tests) [ran] [tree 09e9b0cc2acd] [world c30dcdb9a4] (2026-11-22T08:39:54Z)
- `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 10 tests in 6.0s (1 jobs, 16 at a time; slowest: HookDeadline 4s; cpu 1.4 s) / OK [ran] [tree 09e9b0cc2acd] [world c30dcdb9a4] (2026-11-22T08:39:54Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → ✗ exit 1 · Ran 11 tests in 16.6s (1 jobs, 16 at a time; slowest: HookDeadline 7s; cpu 1.5 s) / FAILED (1 classes: test_hooks.HookDeadline) [ran] [tree 6b4885b258c5] [world c30dcdb9a4] (2026-11-22T08:48:50Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k HookDeadline` → exit 0 · Ran 24 tests in 10.0s (1 jobs, 16 at a time; slowest: HookDeadline 8s; cpu 1.6 s) / OK [ran] [tree 9b52bfd58a93] [world c30dcdb9a4] [rewound] (2026-11-22T08:51:08Z)
- (step 3) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 17.6s (1 jobs, 16 at a time; slowest: LoadedBench 16s; cpu 103.3 s) / OK [ran] [tree 9b52bfd58a93] [world c30dcdb9a4] [rewound] (2026-11-22T08:51:38Z)
- `python3 plugin/tests/run.py test_hooks -k HookDeadline` → ✗ exit 1 · Ran 24 tests in 24.5s (1 jobs, 16 at a time; slowest: HookDeadline 4s; cpu 5.7 s; waited 5 s of 24 s wall for a slot (21%), 5 s summed over jobs) / FAILED (1 classes: test_hooks.HookDeadline) (start tree + this task's tests) [ran] [tree 9b52bfd58a93] [world c30dcdb9a4] (2026-11-22T08:52:47Z)
- `python3 plugin/tests/run.py test_hooks -k HookDeadline` → exit 0 · Ran 24 tests in 32.7s (1 jobs, 16 at a time; slowest: HookDeadline 26s; cpu 1.6 s) / OK [ran] [tree 9b52bfd58a93] [world c30dcdb9a4] (2026-11-22T08:52:47Z)
- (audit intent) `fm-reviewer round 1 (security review) plus lead check of round 2` → guard has its own 14 s deadline under the 20 s kill; late calls refused with a retry reason; loaded bench records p50/p99 [tree 9b52bfd58a93] (2026-11-22T08:53:59Z)
- (audit adversary) `automated security review found the late read-only allow (HIGH denylist bypass, MEDIUM no verdict); round 2 read by the lead` → _late_read_only and _LATE_SECRET removed (grep 0); _pre_guarded returns 2 with a deny on the deadline; never 0 without a verdict [tree 9b52bfd58a93] (2026-11-22T08:53:59Z)
- (audit edge) `builder tests: read-only, globs, .., /proc, .netrc, .aws, symlink names at the deadline` → all denied; hook_slow row once per session per 30 s [tree 9b52bfd58a93] (2026-11-22T08:54:00Z)
- (audit operator) `loaded bench beside 16 busy loops at load ~30` → p50 92 ms, p99 351 ms, budget 1000 ms [tree 9b52bfd58a93] (2026-11-22T08:54:00Z)
- (audit maintainer) `docs bullet in files-lib-5` → describes the closed refusal; SIGALRM main-thread only noted [tree 9b52bfd58a93] (2026-11-22T08:54:00Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 11 tests in 11.1s (1 jobs, 16 at a time; slowest: HookDeadline 7s; cpu 4.4 s) / OK [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:53:01Z)
- (step 3) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 11.8s (1 jobs, 16 at a time; slowest: LoadedBench 11s; cpu 109.6 s) / OK [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:53:15Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k HookDeadline` → exit 0 · Ran 25 tests in 8.7s (1 jobs, 16 at a time; slowest: HookDeadline 8s; cpu 1.5 s) / OK [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:53:29Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks` → ✗ exit 1 · Ran 31 tests in 74.9s (16 jobs, 16 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 35s, LoadedBench 21s, HotPathImports 17s; cpu 387.0 s) / FAILED (1 classes: test_bench_hooks.HotPathImports) [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:54:48Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 11 tests in 12.2s (1 jobs, 16 at a time; slowest: HookDeadline 9s; cpu 1.8 s) / OK [ran] [tree ce20157cbce508512d80ca3f7ad50fc7beb76956] [world c30dcdb9a4] (2026-11-28T08:57:14Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 69.6s (4 jobs, 16 at a time; slowest: LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 24s, LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 20s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 1s; cpu 138.1 s; waited 5 s of 70 s wall for a slot (7%), 11 s summed over jobs) / OK [ran] [tree ce20157cbce508512d80ca3f7ad50fc7beb76956] [world c30dcdb9a4] (2026-11-28T08:57:14Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 690 tests in 170.7s (324 jobs, 16 at a time; slowest: Stop 72s, PreToolUse 30s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 12s; cpu 378.0 s; waited 66 s of 171 s wall for a slot (39%), 649 s summed over jobs; left free slots to others: a priority run 2 s of 171 s wall) / FAILED (1 classes: test_hooks.ScopeCoversOwnTests) [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:57:47Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 2 tests in 3.1s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 1.9 s) / FAILED (1 classes: test_hooks.ScopeCoversOwnTests) [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:57:59Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 11 tests in 5.9s (11 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_a_note_builder_stuck_past_the_deadline_is_cut_and_named 1s, HookDeadline.test_deadline_in_the_guard_records_a_hook_slow_row_naming_the_tool 1s; cpu 2.8 s) / OK [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:58:36Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 11 tests in 6.0s (11 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_a_note_builder_stuck_past_the_deadline_is_cut_and_named 1s, HookDeadline.test_deadline_in_the_guard_records_a_hook_slow_row_naming_the_tool 1s; cpu 3.0 s) / OK [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:58:43Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 10.7s (4 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 9s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 6s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 0s; cpu 119.7 s) / OK [ran] [tree ce20157cbce5] [world c30dcdb9a4] (2026-11-28T08:58:55Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 12 tests in 14.2s (12 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_deadline_in_the_guard_lets_through_only_the_exact_read_only_commands 3s, HookDeadline.test_a_note_builder_stuck_past_the_deadline_is_cut_and_named 1s; cpu 3.8 s; waited 12 s of 14 s wall for a slot (87%), 94 s summed over jobs) / OK [ran] [tree d55e690ddefc] [world c30dcdb9a4] (2026-11-28T09:03:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k cut_off` → exit 0 · Ran 2 tests in 3.0s (2 jobs, 16 at a time; slowest: HookSmoke 1s, HookDeadline 0s; cpu 1.6 s) / OK [ran] [tree d3be24b5f4b8] [world c30dcdb9a4] (2026-11-28T09:03:38Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 16.1s (4 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 10s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 4s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 0s; cpu 140.1 s) / OK [ran] [tree d3be24b5f4b8] [world c30dcdb9a4] (2026-11-28T09:03:57Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 674 tests in 311.8s (467 jobs, 16 at a time; slowest: Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 10s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s; cpu 411.5 s; waited 274 s of 312 s wall for a slot (88%), 3900 s summed over jobs; left free slots to others: a priority run 19 s of 312 s wall); 17 more green in the cache / FAILED (1 classes: test_hooks.ScopeCoversOwnTests) [ran] [tree d3be24b5f4b8] [world c30dcdb9a4] (2026-11-28T09:09:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree ce20157cbce5] (2026-11-28T09:10:21Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 12 tests in 10.5s (12 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_deadline_in_the_guard_lets_through_only_the_exact_read_only_commands 3s, HookDeadline.test_a_note_builder_stuck_past_the_deadline_is_cut_and_named 1s; cpu 3.7 s) / OK [ran] [tree 5b7b7daed41c] [world c30dcdb9a4] (2026-11-28T09:12:39Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k cut_off` → exit 0 · Ran 2 tests in 2.9s (2 jobs, 16 at a time; slowest: HookSmoke 1s, HookDeadline 0s; cpu 1.5 s) / OK [ran] [tree 5b7b7daed41c] [world c30dcdb9a4] (2026-11-28T09:12:43Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 14.4s (4 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 9s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 4s, LoadedBench.test_loaded_budget_leaves_margin_under_the_pretool_timeout 0s; cpu 116.4 s; waited 13 s of 14 s wall for a slot (89%), 29 s summed over jobs) / OK [ran] [tree 5b7b7daed41c] [world c30dcdb9a4] (2026-11-28T09:12:59Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k planted` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: HookDeadline 1s; cpu 1.4 s) / OK [ran] [tree 5b7b7daed41c] [world c30dcdb9a4] (2026-11-28T09:13:47Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 12 tests in 5.9s (12 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_deadline_in_the_guard_lets_through_only_the_exact_read_only_commands 3s, HookDeadline.test_a_note_builder_stuck_past_the_deadline_is_cut_and_named 1s; cpu 3.1 s) / OK [ran] [tree 5b7b7daed41cd0528e357d8f44bb9f664d325d8a] [world c30dcdb9a4] (2026-11-28T09:20:03Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 17.3s (4 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 16s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 9s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 0s; cpu 119.8 s) / OK [ran] [tree 5b7b7daed41cd0528e357d8f44bb9f664d325d8a] [world c30dcdb9a4] (2026-11-28T09:20:03Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → ✗ exit 1 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 2.2 s) / FAILED (1 classes: test_hooks.ScopeCoversOwnTests) [ran] [tree 5b7b7daed41c] [world c30dcdb9a4] (2026-11-28T09:40:52Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ScopeCoversOwnTests` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 16 at a time; slowest: ScopeCoversOwnTests 1s; cpu 2.5 s) / OK [ran] [tree 508988d6c630] [world c30dcdb9a4] (2026-11-28T09:41:46Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 692 tests in 99.2s (395 jobs, 16 at a time; slowest: PreToolUse 29s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, HookDeadline 12s; cpu 389.8 s; waited 52 s of 99 s wall for a slot (52%), 359 s summed over jobs) / FAILED (1 classes: test_hooks.LockBusy) [ran] [tree 508988d6c630] [world c30dcdb9a4] (2026-11-28T09:43:28Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k LockBusy` → exit 0 · Ran 5 tests in 2.3s (1 jobs, 16 at a time; slowest: LockBusy 1s; cpu 2.0 s) / OK [ran] [tree 508988d6c630] [world c30dcdb9a4] (2026-11-28T09:43:34Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 11 tests in 35.6s (7 jobs, 16 at a time; slowest: LockBusy 1s, PromptLock 1s, ReviewNits 1s; cpu 35.6 s); 681 more green in the cache; flaky 1 (red before on these inputs, green now) / OK [ran] [tree 508988d6c630] [world c30dcdb9a4] (2026-11-28T09:44:13Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 12 tests in 8.7s (12 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_deadline_in_the_guard_lets_through_only_the_exact_read_only_commands 3s, HookDeadline.test_a_note_builder_stuck_past_the_deadline_is_cut_and_named 1s; cpu 3.5 s; waited 7 s of 9 s wall for a slot (77%), 27 s summed over jobs) / OK [ran] [tree 508988d6c630] [world c30dcdb9a4] (2026-11-28T09:44:25Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 14.3s (4 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 10s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 4s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 1s; cpu 137.8 s; waited 9 s of 14 s wall for a slot (64%), 25 s summed over jobs) / OK [ran] [tree 508988d6c630] [world c30dcdb9a4] (2026-11-28T09:44:41Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k deadline` → exit 0 · Ran 13 tests in 6.3s (13 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_deadline_in_the_guard_lets_through_only_the_exact_read_only_commands 3s, HookDeadline.test_a_note_builder_stuck_past_the_deadline_is_cut_and_named 1s; cpu 3.7 s) / OK [ran] [tree e120639310ea] [world c30dcdb9a4] (2026-11-28T09:49:38Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 676 tests in 117.6s (356 jobs, 16 at a time; slowest: Stop 61s, PreToolUse 31s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 11s; cpu 372.9 s; waited 49 s of 118 s wall for a slot (42%), 346 s summed over jobs); 17 more green in the cache / OK [ran] [tree e120639310ea] [world c30dcdb9a4] (2026-11-28T09:51:52Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 4 tests in 10.6s (4 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 9s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 5s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 0s; cpu 122.7 s) / OK [ran] [tree e120639310ea] [world c30dcdb9a4] (2026-11-28T09:52:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e120639310ea] (2026-11-28T10:57:08Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5693370dcd42] (2026-11-29T05:42:25Z)
- (audit intent) `fm audit run (findings deferred to T-7872)` → ok [tree 5693370dcd42] (2026-11-29T05:42:25Z)
- (audit adversary) `fm audit run (findings deferred to T-7872)` → ok [tree 5693370dcd42] (2026-11-29T05:42:25Z)
- (audit edge) `fm audit run (findings deferred to T-7872)` → ok [tree 5693370dcd42] (2026-11-29T05:42:26Z)
- (audit operator) `fm audit run (findings deferred to T-7872)` → ok [tree 5693370dcd42] (2026-11-29T05:42:26Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → ✗ exit 1 · run.py: no test matches test_bench_hooks with -k loaded [ran] [world c30dcdb9a4] (2026-12-03T05:34:33Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-97 && nice -n 15 python3 plugin/tests/run.py test_hooks -k deadline 2>&1 | tail -25` → exit 0 · Ran 13 tests in 23.3s (13 jobs, 16 at a time; slowest: HookDeadline.test_deadline_in_the_guard_lets_through_read_only_commands_and_refuses_the_rest 9s, HookDeadline.test_deadline_in_the_guard_denies_a_read_of_anything_secret_looking 5s, HookDeadline.test_deadline_in_the_guard_lets_a_read_inside_the_project_through_and_refuses_a_secret 2s; cpu 4.7 s; waited 20 s of 23 s wall for a slot (85%), 181 s summed over jobs) / OK [ran] [tree 77de9d0f1ded] [world c30dcdb9a4] (2026-12-03T13:12:23Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-97 && nice -n 15 python3 plugin/tests/run.py test_bench_hooks -k loaded 2>&1 | tail -25` → exit 0 · Ran 5 tests in 21.6s (5 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 13s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 5s, LoadedBench.test_loaded_budget_leaves_margin_under_the_pretool_timeout 0s; cpu 119.2 s; waited 20 s of 22 s wall for a slot (90%), 53 s summed over jobs) / OK [ran] [tree 77de9d0f1ded] [world c30dcdb9a4] (2026-12-03T13:12:45Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → ✗ exit 1 · run.py: no test matches test_bench_hooks with -k loaded [ran] [world c30dcdb9a4] (2026-12-03T13:40:59Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_bench_hooks -k loaded` → exit 0 · Ran 5 tests in 26.7s (5 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 25s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 16s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 1s; cpu 119.6 s) / OK [ran] [tree 25131a34f91f] [world c30dcdb9a4] (2026-12-03T13:46:32Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_d25c2ce3-6ea-127 && nice -n 15 python3 plugin/tests/run.py test_bench_hooks -k loaded 2>&1 | tail -15` → exit 0 · Ran 5 tests in 31.6s (5 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 28s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 20s, LoadedBench.test_loaded_verdict_fails_above_the_budget_only 1s; cpu 119.9 s; waited 18 s of 32 s wall for a slot (56%), 24 s summed over jobs) / OK [ran] [tree 61de901e80b7] [world c30dcdb9a4] (2026-12-03T13:48:35Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks -k loaded` → ✗ exit 1 · run.py: no test matches test_bench_hooks with -k loaded [ran] [world c30dcdb9a4] (2026-12-03T13:50:23Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_bench_hooks -k loaded 2>&1 | tail -8` → exit 0 · Ran 5 tests in 25.1s (5 jobs, 16 at a time; slowest: LoadedBench.test_loaded_hook_beside_sixteen_busy_loops_is_within_the_budget_at_p99 23s, LoadedBench.test_loaded_bench_records_p50_and_p99_and_stops_its_busy_loops 16s, LoadedBench.test_the_loops_flag_raises_the_busy_loops_the_loaded_bench_makes 0s; cpu 123.7 s) / OK [ran] [tree e7b696d02ad8] [world c30dcdb9a4] (2026-12-03T13:53:24Z)
## Log
- 2026-11-22T07:18:26Z created
- 2026-11-22T07:20:31Z scope: T-5533 (finished lane, 20 s timeout + hook_slow) lands first; this task splits the PreToolUse work into a fast guard hook (onFailure block) and the slow notes part (fails open), sized from hook_slow records
- 2026-11-22T08:24:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5730.builder.md
- 2026-11-22T08:29:09Z focused
- 2026-11-22T08:29:09Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T08:45:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T08:53:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:34Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:58:13Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a88774a9191d47a70 removed, work kept on worktree-agent-a88774a9191d47a70 — recovery 1 of 2: red after merge
- 2026-11-22T18:58:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5730.builder.md
- 2026-11-27T09:58:37Z planning pass: scope plugin/hooks/hooks.json, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cpu.py, plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/lib/sampo/measure.py
- 2026-11-28T08:51:58Z lane: ~/.claude/foreman.lanes/T-5730 on foreman/T-5730
- 2026-11-28T08:51:59Z focused
- 2026-11-28T08:52:06Z rewind: the working files (tree eccc153b82bd) are back to before the proof of step(s) 2, 3: reopened, their proofs kept as rewound
- 2026-11-28T08:52:10Z focused
- 2026-11-28T08:55:47Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-28T09:10:22Z lane pilot: tip moved during review (lane was at 10ee61877034, now 01785e1385a4); nothing accepted, rerun the pilot
- 2026-11-28T09:20:05Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T09:43:28Z tried: `python3 plugin/tests/run.py test_hooks` ×3 on step 1, failing the same way
- 2026-11-28T09:52:45Z worker: fm-reviewer pass (intent, adversary, edge, maintainer, operator) on f101b9966; fixed in f5b30a207 (late path checks block rules); intent: AC1 literal wording not met for guarded calls past the deadline, decided and captured; bench at load ~30 not 48, captured; audits not recorded from the lane: main thread records them with sampo task audit before finish
- 2026-11-28T11:01:45Z lane pilot: changes needed: intent, adversary, edge, operator after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T11:48:34Z lane pilot: reviewed at f5b30a2079d5, changes needed: waiting for the builder's next commit
- 2026-11-28T12:33:50Z lane pilot: reviewed at f5b30a2079d5, changes needed: waiting for the builder's next commit
- 2026-11-28T22:07:36Z lane pilot: reviewed at f5b30a2079d5, changes needed: waiting for the builder's next commit
- 2026-11-28T22:52:48Z lane pilot: reviewed at f5b30a2079d5, changes needed: waiting for the builder's next commit
- 2026-11-29T00:15:38Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: plugin/lib/sampo/core.py is outside this task's lease scope (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T03:18:09Z lane pilot: reviewed at f5b30a2079d5, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:17Z lane pilot: reviewed at f5b30a2079d5, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:23Z lane pilot: reviewed at f5b30a2079d5, changes needed: waiting for the builder's next commit
- 2026-11-29T06:33:50Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-29T06:35:19Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-30T04:00:17Z reopened: plugin/lib/sampo/core.py changed since it was blocked
- 2026-11-30T04:21:46Z blocked: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: plugin/lib/sampo/core.py is outside this task's lease scope (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:29:55Z lane removed: ~/.claude/foreman.lanes/T-5730 (branch foreman/T-5730 kept: not merged)
- 2026-12-03T05:31:17Z unblocked
- 2026-12-03T05:35:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5730.builder.md
- 2026-12-03T07:06:17Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-97: its start point is now this checkout's (was 6e5f75357); work done in the other is not in this diff
- 2026-12-03T07:06:17Z focused
- 2026-12-03T07:07:27Z focused
- 2026-12-03T13:40:39Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-97 (branch foreman/T-5730, worktree-wf_26d65610-899-97 kept: not merged)
- 2026-12-03T13:41:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5730.builder.md
- 2026-12-03T13:41:57Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_d25c2ce3-6ea-127: its start point is now this checkout's (was 2b73589b7); work done in the other is not in this diff
- 2026-12-03T13:41:57Z focused
- 2026-12-03T13:42:09Z focused
- 2026-12-03T13:50:07Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_d25c2ce3-6ea-127 (branch foreman/T-5730, worktree-wf_d25c2ce3-6ea-127 kept: not merged)
- 2026-12-03T13:50:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5730.builder.md
- 2026-12-03T13:50:58Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_d25c2ce3-6ea-134: its start point is now this checkout's (was 07c561eaa); work done in the other is not in this diff
- 2026-12-03T13:50:58Z focused
- 2026-12-03T13:51:11Z focused
## Follow-ups captured
- [ ] FIX: FIX: hook_timeout marker lost when a killed call's PID is reused by a live process: sweep markers older than 60 s regardless of the PID check (hooks.py _sweep_killed, ~7240) (f-1cb199a8 discovered)
- [ ] FIX: FIX: a leftover .claimed watch file from a crash between rename and remove is never swept (hooks.py ~7247) (f-bdf3a9f7 discovered)
- [ ] FIX: FIX: test_bench_hooks HotPathImports red: the T-5731 watchdog's lazy import threading (hooks.py:7315) loads on every PreToolUse:Bash, so the hot-path test fails with or without T-5584 (f-daa1f617 discovered)
- [ ] FIX: widen the late read-only allow beyond the 15 exact commands to the guard's read-only classification (T-5730 AC1: a call is never blocked by a timeout) (f-4f629a33 folded)
- [ ] FIX: re-measure the loaded hook bench at the user's load 48 (16 loops reproduce ~30) and set the p99 budget there (T-5730 bench) (f-c52d67bd folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5729 [FIX M, dropped, 0 steps] Guard refusals that force a scratch script become rewrites or static resolution: a…
- T-5731 [FEATURE M, planned, 3 steps] Turn-cost ledger: count each refused Sampo command, guard refusal, hook timeout and…
- T-5728 [FIX M, planned, 3 steps] Plan refusals in one round: `sampo lane brief` and `sampo task plan` print every gap at…
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
## Close fields
CHANGELOG: The PreToolUse guard now has its own 14 s deadline inside the hook's 20 s timeout: a guard still running then lets a read-only Bash command through and refuses everything else with a reason, instead of the harness killing the hook and blocking even ls, and bench_hooks has a loaded mode (16 busy loops, wall p99 judged against a 1000 ms budget) (T-5730).
TITLE: PreToolUse guard deadline with read-only fail-open, loaded hook bench (T-5730)
LESSON: A hook whose host kills it and fails closed needs its own deadline below the kill, with an explicit open side for what is provably safe and a closed side for the rest; a bench that runs beside load is what shows the margin.
NUMBERS: loaded hook wall p99: none recorded before → 351 ms (p50 92 ms) beside 16 busy loops at host load ~30, budget 1000 ms (bench_hooks.loaded_bench via test_bench_hooks LoadedBench)
DOCS: docs/map/files-lib-5.md (the guard's own deadline bullet)
WHY-NOT-CAUGHT: none: the T-5076 deadline covered only the optional notes, and no test or bench ran the hook beside load, so the guard's unbounded time was never exercised.
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/hooks/hooks.json, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/measure.py, plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py; re-ground the plan against them before editing
