---
id: T-5593
type: PERFORMANCE
tier: M
status: blocked
priority: normal
scope: [.sampo/README.md]
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-27T08:19:01Z
builder_model: haiku
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:24:20Z
plan0_scope: []
review_tree: bd1fbe1c5f31
lane_stop_tip: 490eb79ebd640e015e6dc4e112a5e06fab0b2366
recoveries: [merge_conflict@2026-11-22T08:49:42Z, merge_conflict@2026-11-22T18:57:55Z]
pilot_for: 2026-11-22T11:18:59Z
pilot_kind: resolve
resolves: [merge_conflict@2026-11-22T16:16:19Z, merge_conflict@2026-11-22T18:03:04Z]
resolve_reported: cap
plan_verify: [sampo wait --help]
base: 78b719df9414a20c715e047b0a1aa5f54c3d5db4
base_tree: 3b918676af52ed3bec0145191a6b483ba01e1ef5
---
# One-call waits: a `sampo wait` verb (job id, pid or file condition, up to 570 s, returns…
## Raw request
> PERFORMANCE: One-call waits: a `sampo wait` verb (job id, pid or file condition, up to 570 s, returns on change), `sampo task wait` default 100 s to 570 s, and the PreToolUse hook rewrites a short `tail --pid` wait to 590 s through updatedInput. 547 builder waits were auto-backgrounded; waiting and polling is 3,645 calls in 3 days in kith (~3.9M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): all three parts. (a) A new verb `sampo wait` modelled on task_wait (plugin/lib/sampo/cli.py:4008): `sampo wait JOB` for a `sampo jobs` id (jobsreg.py:111), `--pid N`, or `--file PATH [--grep RE]`; `--timeout` default and cap 570 s; exit 0 when the condition changed or ended, 124 at the timeout. (b) `sampo task wait` --timeout default 100 to 570 (cli.py:9493). (c) a PreToolUse rewrite through updatedInput of a foreground Bash call whose command is `sampo wait ...`, `sampo task wait ...` or `timeout N tail --pid=PID -f /dev/null` with N under 590: N becomes 590 and the Bash tool_input.timeout becomes 600000, so the harness stops moving it to the background at 120 s. Reading 2: only (c), no new verb: ruled out, the user names the verb and the default.
## Assumptions (confidence)
## Acceptance criteria
- [ ] `sampo wait` waits on a job id, a pid or a file condition for up to 570 s and returns when it changes: exit 0 on change, 124 at the timeout, a usage error for an unknown job — verify with `python3 plugin/tests/run.py test_wait -k test_wait_verb`
- [ ] `sampo task wait` defaults to 570 s — verify with `python3 plugin/tests/run.py test_wait -k test_task_wait_default_is_570`
- [ ] the PreToolUse hook rewrites a short `tail --pid` wait (and a short sampo wait) to 590 s with the Bash timeout 600000 through updatedInput, in bypass mode only, and the rewritten call passes the guard — verify with `python3 plugin/tests/run.py test_wait -k test_pre_tool_use_rewrites_short_waits`
- [ ] no rewrite in other permission modes, for run_in_background calls, other commands, or a wait already at 590 s or more — verify with `python3 plugin/tests/run.py test_wait -k test_no_rewrite_elsewhere`
## Non-goals
No change to run_in_background calls or to the refusal of sleep loops in _wait_loop. The 547 auto-backgrounded builder waits and the 3,645 wait and poll calls in 3 days in kith (~3.9M a day) are the motive and the figure to re-measure, not a number a test asserts. Not a wait inside the Monitor tool.
## Approach (options → choice → why)
1) use what exists: put cmd_wait in jobsreg.py (it has _alive at :33, _find at :111 and cmd_jobs at :177) and register `wait` in cli.py beside `jobs` (cli.py:9773); copy task_wait's poll-and-124 loop (cli.py:4008-4075); the rewrite is one _wait_rewrite(pl) in plugin/lib/sampo/hooks.py beside _wait_loop (hooks.py:4192), emitted by the decision path (hooks.py:3459-3470) as a 3-tuple (allow, reason, updated_input) that prints permissionDecision allow plus updatedInput. fails if: Claude Code applies updatedInput only in bypass mode (T-0724 recorded it so), so (c) is gated on the payload's permission_mode being bypassPermissions (read already at hooks.py:2563 and :2622) and in other modes a wait keeps today's timeouts. 2) tell the models instead: put `sampo wait` and a 600000 ms timeout in the agent files and cards (fm-builder.md already names `timeout 590 tail --pid=PID -f /dev/null`). fails if: the 547 builder waits still auto-background, since text alone didn't stop them before. 3) do less: raise only the `sampo task wait` default and rewrite only `sampo task wait` calls. fails if: kith's 3,645 wait and poll calls in 3 days are mostly pid and file waits that the task verb never covers. Choice 1 (80%): the verb covers the three wait shapes, the gated rewrite removes the 120 s background hop without touching other modes, and the rewritten command is re-read by the same guard in the test.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py; past FIXes T-3707, T-4007, T-4015, T-4021, T-4026.
## Execution prompt
## Steps
1. [ ] failing tests first in a new plugin/tests/test_wait.py (HookCase, plugin/tests/test_hooks.py:261; self.hook('PreToolUse', {..., 'permission_mode': 'bypassPermissions'})): the four tests the criteria name  <- CURRENT
2. [ ] jobsreg.py: cmd_wait(args) (poll 0.5 s; job via _find/_alive, pid via _alive, file via exists or --grep; cli.out for --json) and the `wait` registration in cli.py beside `jobs` (cli.py:9773, tier Running elsewhere); `sampo task wait` --timeout default 100 to 570 and its help text (cli.py:9493)
3. [ ] hooks.py: _wait_rewrite(pl) beside _wait_loop (hooks.py:4192) and the 3-tuple (allow, reason, updated_input) print in the decision block (hooks.py:3465-3470); this is the first updatedInput in the code, so keep the print helper small and named for T-5596 and T-5597 to reuse
4. [ ] plugin/agents/fm-builder.md: the wait line (about line 44) names `sampo wait --pid PID`; MASTER.md: `sampo wait` beside `sampo jobs`; then run python3 plugin/tests/run.py test_docs once (MASTER.md changed)
## Resume here
<!-- auto -->
- 2026-11-22T06:52:40Z step 1/4: failing tests first in a new plugin/tests/test_wait.py (HookCase, plugin/tests/test_hooks.py:261; self.hook('PreToolUse', {..., 'permission_mode': 'bypassPermissions'})): the four tests the criteria name
- git: worktree-agent-a458739df54ef79d6; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_friction.py, plugin/tests/test_wait.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_wait` → ✗ exit 1 · Ran 30 tests in 71.6s (20 jobs, 16 at a time; slowest: Timer.test_a_job_that_ended_in_time_wakes_nothing 3s, Timer.test_it_sleeps_until_the_deadline_in_one_call 2s, Timer.test_a_newer_timer_ends_the_older_one 2s; cpu 24.4 s; waited 46 s of 72 s wall for a slot (65%), 387 s summed over jobs); 5 more green in the cache / FAILED (3 classes: test_wait.WaitDefaults, test_wait.WaitRewrite, test_wait.WaitVerb) [ran] [tree 4e1c635d00a6] [world c30dcdb9a4] [rewound] (2026-11-22T06:27:59Z)
- (step 2) `python3 plugin/tests/run.py test_wait -k test_wait_verb -k test_task_wait_default_is_570` → exit 0 · Ran 4 tests in 26.6s (2 jobs, 16 at a time; slowest: WaitVerb 5s, WaitDefaults 0s; cpu 1.8 s; waited 20 s of 27 s wall for a slot (75%), 37 s summed over jobs) / OK [ran] [tree 7e47a2860a54] [world c30dcdb9a4] [rewound] (2026-11-22T06:29:38Z)
- (step 3) `python3 plugin/tests/run.py test_wait -k test_pre_tool_use_rewrites_short_waits -k test_no_rewrite_elsewhere` → exit 0 · Ran 2 tests in 5.0s (1 jobs, 16 at a time; slowest: WaitRewrite 2s; cpu 2.2 s) / OK [ran] [tree 7e47a2860a54] [world c30dcdb9a4] [rewound] (2026-11-22T06:29:47Z)
- (step 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 118 tests in 153.0s (31 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 4s, Site 3s; cpu 38.0 s; waited 134 s of 153 s wall for a slot (88%), 1040 s summed over jobs); 6 more green in the cache / OK [ran] [tree 16318e85c619] [world c30dcdb9a4] [rewound] (2026-11-22T06:33:25Z)
- (step 2) `python3 plugin/tests/run.py test_wait` → exit 0 · Ran 31 tests in 169.8s (21 jobs, 16 at a time; slowest: WaitVerb 5s, Timer.test_a_job_that_ended_in_time_wakes_nothing 3s, WaitRewrite 3s; cpu 23.3 s; waited 143 s of 170 s wall for a slot (84%), 779 s summed over jobs); 1 more green in the cache / OK [ran] [tree 16318e85c619] [world c30dcdb9a4] [rewound] (2026-11-22T06:36:23Z)
- (step 2) `python3 plugin/tests/run.py test_jobsreg` → exit 0 · Ran 14 tests in 13.2s (1 jobs, 16 at a time; slowest: Jobsreg 1s; cpu 9.0 s) / OK [ran] [tree 16318e85c619] [world c30dcdb9a4] [rewound] (2026-11-22T06:36:42Z)
- (step 3) `python3 plugin/tests/run.py test_self_match_wait` → exit 0 · Ran 4 tests in 31.7s (2 jobs, 16 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 9.9 s; waited 17 s of 32 s wall for a slot (53%), 30 s summed over jobs) / OK [ran] [tree 16318e85c619] [world c30dcdb9a4] [rewound] (2026-11-22T06:37:56Z)
- (step 3) `python3 plugin/tests/run.py test_wait` → exit 0 · Ran 14 tests in 84.1s (10 jobs, 16 at a time; slowest: WaitRewrite 2s, ShapeBatch 2s, Background 2s; cpu 18.5 s; waited 64 s of 84 s wall for a slot (77%), 258 s summed over jobs); 18 more green in the cache / OK [ran] [tree bd1fbe1c5f31] [world c30dcdb9a4] [rewound] (2026-11-22T06:40:17Z)
- (step 3) `python3 plugin/tests/run.py test_self_match_wait` → exit 0 · Ran 1 tests in 29.2s (1 jobs, 16 at a time; slowest: SelfMatchWaitHook 1s; cpu 9.7 s; waited 9 s of 29 s wall for a slot (32%), 9 s summed over jobs); 3 more green in the cache / OK [ran] [tree bd1fbe1c5f31] [world c30dcdb9a4] [rewound] (2026-11-22T06:40:51Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k pre_tool` → ✗ exit 1 · run.py: no test matches test_hooks with -k pre_tool; did you mean -k test_pretooluse_carries_the_deny or -k PreToolUse? [ran] [tree bd1fbe1c5f31] [world c30dcdb9a4] [rewound] (2026-11-22T06:40:57Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k PreToolUse` → exit 0 · Ran 30 tests in 54.3s (1 jobs, 16 at a time; slowest: PreToolUse 33s; cpu 19.0 s; waited 20 s of 54 s wall for a slot (37%), 20 s summed over jobs) / OK [ran] [tree bd1fbe1c5f31] [world c30dcdb9a4] [rewound] (2026-11-22T06:41:55Z)
- (audit adversary) `sampo:fm-reviewer a261af9b1e1042320` → approve with nits, 2 findings [tree bd1fbe1c5f31] (2026-11-22T06:45:48Z)
- (audit operator) `sampo:fm-reviewer a261af9b1e1042320` → approve with nits, 6 findings [tree bd1fbe1c5f31] (2026-11-22T06:45:48Z)
- (audit maintainer) `sampo:fm-reviewer a261af9b1e1042320` → approve with nits, 2 findings [tree bd1fbe1c5f31] (2026-11-22T06:45:48Z)
- (step 1) `python3 plugin/tests/run.py test_wait` → ✗ exit 1 · Ran 19 tests in 204.8s (10 jobs, 16 at a time; slowest: WaitVerb 82s, WaitRewrite 4s, ShapeBatch 2s; cpu 19.3 s; waited 58 s of 205 s wall for a slot (28%), 132 s summed over jobs); 17 more green in the cache / FAILED (3 classes: test_wait.WaitVerb, test_wait.WaitRewrite, test_wait.WaitDefaults) [ran] [tree 16310c91bae8] [world c30dcdb9a4] [rewound] (2026-11-22T06:51:52Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k wait_still_running` → exit 0 · Ran 1 tests in 22.5s (1 jobs, 16 at a time; slowest: Friction 1s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 8d5990bb54eb] [world c30dcdb9a4] [rewound] (2026-11-22T07:04:59Z)
- (step 3) `python3 plugin/tests/run.py test_wait` → exit 0 · Ran 22 tests in 85.6s (12 jobs, 16 at a time; slowest: WaitVerb.test_wait_verb 5s, WaitRewrite 4s, ShapeBatch 2s; cpu 19.8 s; waited 64 s of 86 s wall for a slot (75%), 230 s summed over jobs); 14 more green in the cache / OK [ran] [tree 8d5990bb54eb] [world c30dcdb9a4] [rewound] (2026-11-22T07:06:28Z)
- (step 3) `python3 plugin/tests/run.py test_self_match_wait` → exit 0 · Ran 4 tests in 26.2s (2 jobs, 16 at a time; slowest: SelfMatchWaitHook 1s, SelfMatchWaitNote 0s; cpu 9.9 s; waited 14 s of 26 s wall for a slot (51%), 22 s summed over jobs) / OK [ran] [tree 8d5990bb54eb] [world c30dcdb9a4] [rewound] (2026-11-22T07:06:58Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k PreToolUse` → exit 0 · Ran 30 tests in 42.8s (1 jobs, 16 at a time; slowest: PreToolUse 30s; cpu 18.9 s; waited 11 s of 43 s wall for a slot (26%), 11 s summed over jobs) / OK [ran] [tree 8d5990bb54eb] [world c30dcdb9a4] [rewound] (2026-11-22T07:07:43Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_lanes` → exit 0 · Ran 414 tests in 138.2s (209 jobs, 16 at a time; slowest: LaneRecovery 35s, PostMergeVerify 11s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s; cpu 184.0 s; waited 114 s of 138 s wall for a slot (83%), 1488 s summed over jobs; left free slots to others: fair share 3 s of 138 s wall); 12 more green in the cache / OK [ran] [tree 8d5990bb54eb] [world c30dcdb9a4] [rewound] (2026-11-22T07:10:11Z)
- (step 3) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 453 tests in 226.2s (241 jobs, 16 at a time; slowest: Stop 67s, PreToolUse 30s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 11s; cpu 262.9 s; waited 199 s of 226 s wall for a slot (88%), 2241 s summed over jobs); 21 more green in the cache / OK [ran] [tree 8d5990bb54eb] [world c30dcdb9a4] [rewound] (2026-11-22T07:14:04Z)
- (step 2) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 25 tests in 72.3s (4 jobs, 16 at a time; slowest: Friction 10s, Mining 0s, BoardIdeas 0s; cpu 18.7 s; waited 58 s of 72 s wall for a slot (80%), 75 s summed over jobs); 20 more green in the cache / OK [ran] [tree 8d5990bb54eb] [world c30dcdb9a4] [rewound] (2026-11-22T07:15:22Z)
- (audit intent) `re-read criteria vs 0a8913c12` → task wait keeps 100 s; bypass gives a foreground wait 600000 ms and --timeout 570 [tree 8d5990bb54eb] (2026-11-22T07:20:25Z)
- (audit adversary) `argv parsing and guard order` → shlex, last --timeout wins; every guard decision precedes the rewrite [tree 8d5990bb54eb] (2026-11-22T07:20:25Z)
- (audit edge) `FIFO and exit 124` → a FIFO fails at the first check; 124 counts as an answer [tree 8d5990bb54eb] (2026-11-22T07:20:25Z)
- (audit operator) `the extension line` → names the real seconds [tree 8d5990bb54eb] (2026-11-22T07:20:26Z)
- (audit maintainer) `read _pre_emit` → one emit path for notes and rewrite; a live-session proof is still missing [tree 8d5990bb54eb] (2026-11-22T07:20:26Z)
- (step 1) `python3 plugin/tests/run.py test_wait` → exit 0 · Ran 9 tests in 57.6s (7 jobs, 16 at a time; slowest: ShapeBatch 3s, Background 2s, Journey 2s; cpu 26.1 s; waited 5 s of 58 s wall for a slot (10%), 21 s summed over jobs); 28 more green in the cache / OK [ran] [tree d02dade307bc] [world c30dcdb9a4] [rewound] (2026-11-22T08:57:26Z)
- (ac 1) `python3 plugin/tests/run.py test_wait -k test_wait_verb` → exit 0 · Ran 4 tests in 7.2s (2 jobs, 16 at a time; slowest: WaitVerb 5s, WaitDefaults 0s; cpu 1.7 s) / OK [ran] [tree d02dade307bc] [world c30dcdb9a4] (2026-11-22T08:57:35Z)
- (ac 2) `python3 plugin/tests/run.py test_wait -k test_task_wait_default_is_570` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: WaitDefaults 0s; cpu 1.2 s) / OK [ran] [tree d02dade307bc] [world c30dcdb9a4] (2026-11-22T08:57:40Z)
- (ac 3) `python3 plugin/tests/run.py test_wait -k test_pre_tool_use_rewrites_short_waits` → exit 0 · Ran 1 tests in 6.7s (1 jobs, 16 at a time; slowest: WaitRewrite 1s; cpu 1.7 s) / OK [ran] [tree d02dade307bc] [world c30dcdb9a4] (2026-11-22T08:57:48Z)
- (ac 4) `python3 plugin/tests/run.py test_wait -k test_no_rewrite_elsewhere` → exit 0 · Ran 1 tests in 14.4s (1 jobs, 16 at a time; slowest: WaitRewrite 2s; cpu 1.9 s; waited 11 s of 14 s wall for a slot (79%), 11 s summed over jobs) / OK [ran] [tree d02dade307bc] [world c30dcdb9a4] (2026-11-22T08:58:03Z)
- (audit intent) `lead re-read of recovery 9b5fe5cb1+575f43e02 and the four criteria runs` → sampo wait blocks up to 570 s; task wait defaults to 570; bypass hook lifts short foreground waits to the 600000 ms Bash limit [tree d02dade307bc] (2026-11-22T09:00:57Z)
- (audit adversary) `read _wait_rewrite in hooks.py` → only bypassPermissions, only two whole-command shapes (no chains or newlines), guard deny runs first, the 'allow' adds nothing in bypass mode; only timeout N is rewritten [tree d02dade307bc] (2026-11-22T09:00:58Z)
- (audit edge) `builder ran test_wait (criteria 1-4) after the merge` → explicit --timeout 590+ or unparsable left alone; second pass changes nothing; run_in_background untouched [tree d02dade307bc] (2026-11-22T09:00:58Z)
- (audit operator) `default change read` → task wait default 570 s matches the hook's limit, so one call waits instead of re-polling; docs/map ops pages and fm-builder updated [tree d02dade307bc] (2026-11-22T09:00:58Z)
- (audit maintainer) `conflicts in cli.py and jobsreg.py read` → both imports kept; wait registered at tier 1299 beside pulse 1298; _TASK_WAIT_S removed [tree d02dade307bc] (2026-11-22T09:00:58Z)
- (audit intent) `read the merge resolution and report; test_wait, test_roles, test_left_out, test_docs green` → pass: sampo wait and the 570 s task wait kept; trunk's T-5817 shape-scan paragraph kept verbatim [tree a85d68465f65] (2026-11-22T11:20:23Z)
- (audit adversary) `checked the hook rewrite is gated on bypass mode` → pass: updatedInput only in the mode that applies it; the builder's session ran trunk's hook, so its 180 s background is not evidence against the lane [tree a85d68465f65] (2026-11-22T11:20:24Z)
- (audit edge) `checked the contract after merge` → pass: no markers; fm-builder.md 12,777 chars; a combined cap breach with T-5724 would show in the train's test_roles [tree a85d68465f65] (2026-11-22T11:20:24Z)
- (audit operator) `read the wait forms` → pass: sampo wait --pid up to 570 s, timeout 590 tail --pid as the alternative [tree a85d68465f65] (2026-11-22T11:20:24Z)
- (audit maintainer) `read the docs lines` → pass: MASTER.md and the map shards name the verb [tree a85d68465f65] (2026-11-22T11:20:24Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:22:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5593.builder.md
- 2026-11-22T06:24:20Z focused
- 2026-11-22T06:24:20Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:42:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:15:47Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:21Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/cli.py, plugin/lib/sampo/jobsreg.py
- 2026-11-22T08:49:42Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a458739df54ef79d6 removed, work kept on worktree-agent-a458739df54ef79d6 — recovery 1 of 2: merge conflict
- 2026-11-22T08:49:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5593.builder.md
- 2026-11-22T08:50:47Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-af49ee8aedc36644e: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T08:50:47Z focused
- 2026-11-22T09:00:35Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:18:59Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T11:27:47Z land: parked: conflicts with foreman/build: plugin/agents/fm-builder.md
- 2026-11-22T16:14:56Z land: parked: conflicts with foreman/build: docs/map/ops-1.md, plugin/agents/fm-builder.md
- 2026-11-22T18:04:33Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:57:55Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-af49ee8aedc36644e removed, work kept on worktree-agent-af49ee8aedc36644e — recovery 2 of 2: merge conflict
- 2026-11-27T08:17:08Z planning pass: scope .sampo/README.md
- 2026-11-27T08:17:37Z lane: ~/.claude/foreman.lanes/T-5593 on foreman/T-5593
- 2026-11-27T08:17:50Z focused
- 2026-11-27T08:18:07Z rewind: the working files (tree 3b918676af52) are back to before the proof of step(s) 1, 2, 3, 4: reopened, their proofs kept as rewound
- 2026-11-27T08:18:57Z lane removed: ~/.claude/foreman.lanes/T-5593
- 2026-11-27T08:19:01Z blocked: fm run: no progress in its lane (exit 0)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5591 [PERFORMANCE M, planned, 3 steps] Sampo pulse: one call shows load, disk, builders, lane land/train/verify/check/finish…
- T-5596 [PERFORMANCE M, planned, 4 steps] Self-healing refusals: when the guard or a gate refuses a call it names the exact…
- T-5597 [PERFORMANCE M, planned, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: `sampo wait` blocks in one call on a job, a pid or a file for up to 570 s, and a foreground wait in bypass mode gets a 600 s Bash limit so the harness stops moving it to the background at 120 s (T-5593)
TITLE: One-call waits: sampo wait, a 570 s task wait, and a bypass-mode rewrite to a 600 s Bash limit (T-5593)
LESSON: A PreToolUse hook that rewrites a call's input returns allow with updatedInput beside the notes the call would otherwise get; a decision that returns early silently drops them.
NUMBERS: none: the 547 auto-backgrounded waits and 3,645 calls are the brief's motivation and no test asserts them
DOCS: MASTER.md, docs/map/files-lib-2.md, docs/map/ops-1.md, docs/map/ops-2.md, plugin/agents/fm-builder.md
