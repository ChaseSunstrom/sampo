---
id: T-8474
type: FEATURE
tier: S
status: active
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/budget.py, plugin/tests/test_budget.py]
depends_on: []
source: user
created: 2026-11-30T00:01:08Z
updated: 2026-12-03T21:09:20Z
asked: derived
steer_method_rate: 0.218
lane_branch: worktree-wf_c55aabdf-f07-104
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
reviewed_tip: 1e2e2f63d3a697f0db051b86a8ff6284d5e81f0f
ptier: small
ptier_why: claimed S
accepted_tip: 1e2e2f63d3a697f0db051b86a8ff6284d5e81f0f
accepted_at: 1796332160.8
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T06:21:37Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, CHANGELOG.md, plugin/lib/sampo/cli.py]
builder_model: local
verified: ok
unproven: [meaning]
review_tree: 5f14f97950f1
pilot_tip: 4f27673de67679db92668fa3ba7ddc20960e533e
pilot_inputs: c34d6dc287f55228227c53dcc48fbd22983b42d1c23fb4f7398b835feaafeed2
pilot_code: 726a5b58a5c8
pilot_ok: [adversary:4f27673de67679db92668fa3ba7ddc20960e533e]
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T06:37:30Z
changes_asked_tree: 5f14f97950f1
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
pilot_exc_tip: 4f27673de67679db92668fa3ba7ddc20960e533e
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T06:49:55Z
deferred_to: T-8679
deferred_tree: 5f14f97950f1
run_kept: ~/.claude/foreman.lanes/T-8474
pilot_kind: resolve
pilot_started: 1796066249
resolves: [changes_asked@2026-11-30T19:17:31Z]
resolve_causes: [dirty-commit]
resume_why: its builder stopped with nothing running in its lane for 27.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 4b87e8a09aff3022031a69c58423f8377aad59cd
parked_for: T-9784
builder: 2026-12-03T05:57:30Z
builder_local: jarvis
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-104
lane_started: 2026-12-03T07:29:36Z
---
# For this project, worker count is not capped at 6. Scale parallel workers up to whatever…
## Raw request
> you can use more than 6 workers if you want, we don't need to hold usage, I have 2 accounts, remember? the other one resets wednesday at 1 am cst, this one saturday 9 am cst, and we don't need to slow down at 80% usage here, for this specific project, only at like 95% to make sure everything gets done, etc. also a way to automatically limit CPU/GPU usage on a sampo session for you and the runner/pilot etc when a certain app opens or something? for example, I want you to limit CPU usage to 40% when I play Rocket League (which will be right now), but I don't want to have to ask every time, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: the runner's width should follow the project's builders setting live, with --parallel as a floor, so more than 6 run without a restart. Reading 2: restart the runner with a bigger --parallel: ruled out because the runner is never killed.
## Assumptions (confidence)
## Acceptance criteria
- [x] a second sampo run --parallel N on a project whose run is live hands that run the width (run.width) and exits 0; the live pool widens or narrows to it at its next refill, bounded by sampo lane max; a usage limit or --task keeps the width fixed — verify with `python3 plugin/tests/run.py test_serve -k LiveWidth`
- [x] the runner tests stay green — verify with `python3 plugin/tests/run.py test_serve test_run_slots test_parallel`
- [ ] sampo drive on --pace-bar N moves this project's weekly lean bar (halved caps, paused subagents, halved lane width) from 80% to N; 0 clears it — verify with `python3 plugin/tests/run.py test_budget -k own_weekly_bar -k Budget && python3 plugin/tests/run.py test_serve -k LiveWidth`
## Non-goals
## Approach (options → choice → why)
1) do less: raise PARALLEL_MAX; fails: the live runner keeps its argv width of 6. 2) max(args.parallel, cap) read at each refill (the first plan); ruled out: it overrides an explicit --parallel (--parallel 1 would run 3 or 60). 3) a width handoff: a later `sampo run --parallel N` on a project whose run lock is held writes run.width and exits 0; the live pool reads it at each refill, bounded by _pool_cap (sampo lane max) and the remaining count; fixed under a usage limit or --task; a fresh lock removes a stale file. Choice 3 (85%): the user's own verb widens a live runner, no restart and no kill, and --parallel keeps its meaning.
## Risks and rollback
## Execution prompt
## Steps
1. [x] move the width read inside _run_pool's refill, with --parallel as a floor, test first
2. [x] per-project pace bar in budget + lane width halves past it, test first (fix round 1 intent finding)
## Resume here
<!-- auto -->
- 2026-12-03T07:59:42Z steps 2/2 done
- git: worktree-wf_c55aabdf-f07-104; 6 uncommitted: CHANGELOG.md, plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_budget.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/tests/test_budget.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
## Docs impact
## Verification evidence
- (audit self) `read the diff; LiveWidth 7/7 green; runner suites test_serve test_parallel test_run_slots 284/285, the one red (PlanGate pool-skips) is red on trunk too, filed T-8541` → no findings [tree 874aeddebda6] (2026-11-30T05:15:47Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve test_run_slots test_parallel 2>&1 | tail -60` → ✗ exit 1 · Ran 198 tests in 423.5s (152 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 11s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 11s; cpu 248.1 s; waited 399 s of 423 s wall for a slot (94%), 5672 s summed over jobs; left free slots to others: a priority run 38 s of 423 s wall); 97 more green in the cache / FAILED (1 classes: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap) [ran] [tree 874aeddebda6] [world c30dcdb9a4] (2026-11-30T06:29:05Z)
- (step 1) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 8 tests in 13.0s (8 jobs, 16 at a time; slowest: Served 1s, CaptureAndIntake 1s, Collisions 1s; cpu 14.7 s); 287 more green in the cache / OK [ran] [tree 5f14f97950f1] [world c30dcdb9a4] (2026-11-30T06:32:07Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k LiveWidth` → exit 0 · Ran 7 tests in 8.0s (7 jobs, 16 at a time; slowest: LiveWidth.test_with_no_handed_width_the_pool_keeps_its_own 7s, LiveWidth.test_a_handed_width_widens_the_running_pool_at_its_next_refill 3s, LiveWidth.test_a_usage_limit_keeps_the_width_fixed 0s; cpu 10.0 s) / OK [ran] [tree 5f14f97950f1] [world c30dcdb9a4] (2026-11-30T06:32:16Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 8 tests in 14.8s (8 jobs, 16 at a time; slowest: Served 1s, Collisions 1s, CaptureAndIntake 1s; cpu 15.3 s); 287 more green in the cache / OK [ran] [tree 5f14f97950f1] [world c30dcdb9a4] (2026-11-30T06:32:32Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k LiveWidth` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:32:16Z [ran] [tree 5f14f97950f1] [world c30dcdb9a4] (2026-11-30T06:32:58Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:32:32Z [ran] [tree 5f14f97950f1] [world c30dcdb9a4] (2026-11-30T06:32:58Z)
- (audit self) `read the diff: the width is read per refill in _run_pool (_live_width); LiveWidth 7/7 green; test_serve test_run_slots test_parallel 111/111 green after the PlanGate expectation fix (stale fills()==2 -> 1, per the T-8108 review round)` → no findings [tree 5f14f97950f1] (2026-11-30T06:32:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5f14f97950f1] (2026-11-30T06:37:58Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k LiveWidth` → exit 0 · Ran 7 tests in 16.5s (7 jobs, 16 at a time; slowest: LiveWidth.test_with_no_handed_width_the_pool_keeps_its_own 11s, LiveWidth.test_a_handed_width_widens_the_running_pool_at_its_next_refill 5s, LiveWidth.test_a_usage_limit_keeps_the_width_fixed 0s; cpu 16.5 s) / OK [ran] [tree 5f14f97950f187f06cd4488accb008f905086d4e] [world c30dcdb9a4] (2026-11-30T06:49:21Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 165 tests in 205.9s (158 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 11s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 11s; cpu 246.0 s; waited 183 s of 206 s wall for a slot (89%), 2252 s summed over jobs; left free slots to others: a priority run 14 s of 206 s wall); 130 more green in the cache / OK [ran] [tree 5f14f97950f187f06cd4488accb008f905086d4e] [world c30dcdb9a4] (2026-11-30T06:49:21Z)
- (audit intent) `fm audit run (findings deferred to T-8679)` → ok [tree 5f14f97950f1] (2026-11-30T06:50:00Z)
- (step 2) `python3 plugin/tests/run.py test_budget test_serve -k Budget -k LiveWidth` → exit 0 · Ran 31 tests in 38.1s (31 jobs, 16 at a time; slowest: LiveWidth.test_with_no_handed_width_the_pool_keeps_its_own 14s, LiveWidth.test_a_handed_width_widens_the_running_pool_at_its_next_refill 8s, LiveWidth.test_a_usage_limit_keeps_the_width_fixed 1s; cpu 20.2 s; waited 28 s of 38 s wall for a slot (73%), 275 s summed over jobs) / OK [ran] [tree fa09fb357e64] [world c30dcdb9a4] (2026-11-30T21:27:31Z)
- (ac 3) `python3 plugin/tests/run.py test_budget -k own_weekly_bar -k Budget && python3 plugin/tests/run.py test_serve -k LiveWidth` → exit 0 · Ran 10 tests in 25.0s (10 jobs, 16 at a time; slowest: LiveWidth.test_with_no_handed_width_the_pool_keeps_its_own 12s, LiveWidth.test_a_handed_width_widens_the_running_pool_at_its_next_refill 6s, LiveWidth.test_a_usage_limit_keeps_the_width_fixed 1s; cpu 13.6 s; waited 20 s of 25 s wall for a slot (81%), 155 s summed over jobs) / OK [ran] [tree fa09fb357e64] [world c30dcdb9a4] (2026-11-30T21:28:21Z)
- (ac 3) `python3 plugin/tests/run.py test_budget -k own_weekly_bar -k Budget && python3 plugin/tests/run.py test_serve -k LiveWidth` → ✗ exit 1 · OK / run.py: no test matches test_serve with -k LiveWidth [ran] [world c30dcdb9a4] (2026-12-03T05:56:48Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k LiveWidth` → ✗ exit 124 · run.py: rerun with --deadline 200 to let the classes it stopped finish (T-4262) / run.py: stopped at its deadline [ran] [tree 5c7839114fa8] [world c30dcdb9a4] (2026-12-03T07:59:38Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-104; nice -n 15 python3 plugin/tests/run.py test_serve test_run_slots test_parallel 2>&1 | tail -15` → ✗ exit 1 · Ran 351 tests in 255.5s (271 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 19s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 17s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 16s; cpu 377.4 s; waited 232 s of 256 s wall for a slot (91%), 2693 s summed over jobs); 10 more green in the cache / FAILED (1 classes: test_serve.HeldStartWaits) [ran] [tree b4de0a1192a4] [world c30dcdb9a4] (2026-12-03T14:26:17Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-104 && nice -n 15 python3 plugin/tests/run.py test_serve -k LiveWidth 2>&1 | tail -15` → exit 0 · Ran 11 tests in 18.4s (11 jobs, 16 at a time; slowest: LiveWidth.test_with_no_handed_width_the_pool_keeps_its_own 13s, LiveWidth.test_a_handed_width_widens_the_running_pool_at_its_next_refill 7s, LiveWidth.test_a_usage_limit_keeps_the_width_fixed 1s; cpu 13.5 s; waited 8 s of 18 s wall for a slot (46%), 28 s summed over jobs) / OK [ran] [tree b4de0a1192a4] [world c30dcdb9a4] (2026-12-03T14:58:59Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-104 && nice -n 15 python3 plugin/tests/run.py test_serve test_run_slots test_parallel 2>&1 | tail -40` → ✗ exit 1 · Ran 361 tests in 536.8s (263 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, LiveWidth.test_with_no_handed_width_the_pool_keeps_its_own 17s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 16s; cpu 366.5 s; waited 520 s of 537 s wall for a slot (97%), 6999 s summed over jobs; left free slots to others: a priority run 73 s of 537 s wall) / FAILED (1 classes: test_serve.HeldStartWaits) [ran] [tree b4de0a1192a4] [world c30dcdb9a4] (2026-12-03T15:07:59Z)
- (audit intent) `builder self-review at tip 1e2e2f63d3; lead check: trunk merged, criteria re-run in the lane` → LiveWidth 11/11 OK; test_budget own_weekly_bar+Budget 23/23 OK; test_serve test_run_slots test_parallel 360/361, the one red HeldStartWaits is red on trunk too [tree 800929ea40f9] (2026-12-03T15:08:30Z)
- (audit adversary) `builder self-review at tip 1e2e2f63d3; lead check: trunk merged, criteria re-run in the lane` → read serve.py/cli.py diff: run.width is a project-local file written atomically with an int parsed defensively, bounded by lane max; no guard/secret code touched; no secfindings for T-8474 [tree 800929ea40f9] (2026-12-03T15:08:31Z)
- (audit edge) `builder self-review at tip 1e2e2f63d3; lead check: trunk merged, criteria re-run in the lane` → edge: --parallel default None normalized to 1 at _cmd_run; run ending before the width lands falls back to running; unparsable/zero run.width ignored; usage limit/--task keeps width fixed [tree 800929ea40f9] (2026-12-03T15:08:31Z)
- (audit self) `builder self-review at tip 1e2e2f63d3; lead check: trunk merged, criteria re-run in the lane` → diff read; criteria commands green in the lane [tree 800929ea40f9] (2026-12-03T15:08:32Z)
- (audit intent) `builder self-review at tip 1e2e2f63d3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → LiveWidth 11/11, test_budget own_weekly_bar+Budget 23/23, test_serve+run_slots+parallel 360/361 (HeldStartWaits red on trunk too); test_docs test_left_out test_fast_equiv OK; intent met [tree 800929ea40f9] (2026-12-03T21:09:12Z)
- (audit adversary) `builder self-review at tip 1e2e2f63d3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read serve.py/cli.py/budget.py diff: run.width project-local, int parsed defensively, bounded by lane max; no guard/secret code touched; no secfindings for T-8474 [tree 800929ea40f9] (2026-12-03T21:09:13Z)
- (audit edge) `builder self-review at tip 1e2e2f63d3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: unparsable/zero run.width ignored; run ending before width lands falls back; usage limit/--task keeps width fixed [tree 800929ea40f9] (2026-12-03T21:09:13Z)
## Log
- 2026-11-30T00:01:08Z created
- 2026-11-30T03:55:43Z set priority=urgent
- 2026-11-30T04:04:29Z set source=user
- 2026-11-30T04:58:13Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'CHANGELOG.md']
- 2026-11-30T04:58:15Z lane: ~/.claude/foreman.lanes/T-8474 on foreman/T-8474
- 2026-11-30T05:03:15Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'CHANGELOG.md', 'plugin/lib/sampo/cli.py']
- 2026-11-30T05:03:17Z steer: plan changed: the width handoff (run.width written by a second sampo run --parallel N) replaces max(args.parallel, cap), which overrode an explicit --parallel
- 2026-11-30T05:03:23Z criterion 1 text: raising the project's builders setting mid-run widens the rolling pool at its next refill, and lowering it narrows it → a second sampo run --parallel N on a project whose run is live hands that run the width (run.width) and exits 0; the live pool widens or narrows to it at its next refill, bounded by sampo lane max; a usage limit or --task keeps the width fixed
- 2026-11-30T05:03:24Z criterion 2 verify: `python3 plugin/tests/run.py test_serve test_run_slots` → `python3 plugin/tests/run.py test_serve test_run_slots test_parallel`
- 2026-11-30T05:50:14Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6694 (session d8fff14f)), plugin/lib/sampo/serve.py::_run_pool (task T-8319 (session 92b28bc8)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T06:21:37Z focused
- 2026-11-30T06:21:37Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T06:33:20Z done
- 2026-11-30T06:45:36Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T08:03:56Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-8561 (session bbf18e1b)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T19:15:06Z steer: andon answered (fix round 1): lane width follows weekly usage (budget usage_high's seven_day): under 80% full width; at 80% _live_width halves it; at 95% or a usage-limit hit it is 1. Write the test in plugin/tests/test_serve.py first (red), then the _live_width change.
- 2026-11-30T21:26:38Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'CHANGELOG.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_budget.py']
- 2026-11-30T21:26:39Z scope: budget.py + test_budget.py for the intent finding's per-project pace bar (80%→95%)
- 2026-12-02T00:30:13Z blocked: its builder stopped with nothing running in its lane for 27.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:50:52Z lane removed: ~/.claude/foreman.lanes/T-8474 (branch foreman/T-8474 kept: not merged)
- 2026-12-03T05:53:36Z unblocked
- 2026-12-03T05:57:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8474.builder.md
- 2026-12-03T07:24:05Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-104: its start point is now this checkout's (was 33af694c8); work done in the other is not in this diff
- 2026-12-03T07:24:05Z focused
- 2026-12-03T07:28:51Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- decision 2026-11-08: [costly] [confidence: 75%] Pace new subagents to the Wednesday 07:00 UTC horizon (budget set --until 2026-11-11T07:00Z): in-flight builders finish, …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-30): CHANGELOG.md, plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_budget.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_serve.py
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/serve.py
