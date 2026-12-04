---
id: T-5562
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/budget.py, plugin/tests/test_hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_budget.py, plugin/native/crates/sampo-fast/src/main.rs, docs/map/ops-2.md]
depends_on: []
source: user
created: 2026-11-22T04:53:38Z
updated: 2026-11-22T17:58:34Z
builder_model: sonnet
base: 6cf53e3bf2d8cf4622d58e1f4533d81ebf8241b7
base_tree: 432b2845adb4d32b6fb0074ea60e60daa5ab003a
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T05:01:09Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/budget.py, plugin/tests/test_hooks.py]
reviewed_tip: e9dd6d280cb691efd225858b74f83da271b92986
accepted_at: 1795349908.2
lane_stop_tip: cac13dee81ab2f549b9e31d7defbe774bbcffc69
recoveries: [merge_conflict@2026-11-22T10:58:30Z]
pilot_for: 2026-11-22T12:10:10Z
review_tree: de0bb398c3ee
builder_returned: 2026-11-22T12:10:10Z
lane_stop: merged 2026-11-22T14:04:46Z
ptier: risky
ptier_why: sensitive: plugin/hooks/hooks.json, sha1(; hook, guard, schema or migration path: plugin/hooks/hooks.json
verified: strong
unproven: [docs, perf-typed]
---
# Every session's Claude subagents follow the weekly usage horizon: while sampo budget's pace holds (recent rate over 1.5x the allowance to the horizon), an Agent launch runs on haiku and a Workflow launch waits, so usage lasts to the reset the user names (user 2026-11-21: make usage last until Wednesday 1 am CST on all sessions while maximizing throughput)
## Raw request
> Every session's Claude subagents follow the weekly usage horizon: while sampo budget's pace holds (recent rate over 1.5x the allowance to the horizon), an Agent launch runs on haiku and a Workflow launch waits, so usage lasts to the reset the user names (user 2026-11-21: make usage last until Wednesday 1 am CST on all sessions while maximizing throughput)
## Interpretation
Reading 1 (chosen): a hook-level governor in every session that loads the Sampo plugin (foreman, kith, parlor here; JARVIS through its own install): while the horizon's pace holds, new Claude subagents run on the cheapest model and Workflow fan-outs wait, so throughput continues on haiku while the burn falls toward the allowance. Reading 2 (ruled out): lower each session's model or effort in settings; the user chose Opus 5.5 high/xhigh for sessions on 2026-11-20, and a settings change needs a restart and stays after the horizon passes.
## Assumptions (confidence)
## Acceptance criteria
- [x] While budget.subagent_pause holds (any reason: the horizon pace, the weekly floor rule, the 5-hour window), a PreToolUse Agent or Task call not already on haiku is allowed with hookSpecificOutput updatedInput (the full tool_input with model "haiku") and a one-line reason naming the hold; with no hold the call passes with no output, as now — verify with `python3 plugin/tests/run.py test_hooks -k subagent_route`
- [x] While held, at most budget.HELD_AGENTS (3) subagents run per session, counted as subagent_start minus subagent_stop events for the payload session_id in the newest 2 MB of events.jsonl within 6 h; a further Agent call is denied naming the count and the cap; a fork (subagent_type "fork") and a Workflow call are denied while held, since both run on the session model; "Workflow" joins the first PreToolUse matcher in plugin/hooks/hooks.json — verify with `python3 plugin/tests/run.py test_hooks -k subagent_route`
- [x] sampo lane brief no longer refuses while held: it writes the brief and prints the Agent call with model "haiku", plus a warning line naming the hold — verify with `python3 plugin/tests/run.py test_lanes -k held_haiku`
- [x] the native fast path stays equivalent (every held case still goes to Python) and the old refusal tests now expect the haiku rewrite — verify with `python3 plugin/tests/run.py test_fast_equiv test_budget test_usage_age`
- [x] nothing near it broke — verify with `python3 plugin/tests/run.py test_hooks test_budget test_guard_overrefusal`
## Non-goals
## Approach (options → choice → why)
1) Rewrite on hold: PreToolUse for Agent returns allow with updatedInput model haiku while budget.pace holds; Workflow is denied with the reason. Fails if: the harness ignores updatedInput for Agent; check how hooks.py already returns updatedInput, and fall back to a deny that says to relaunch with model haiku. 2) Deny every subagent on hold. Fails: throughput stops, against the user's 'maximizing throughput'. 3) Do less: notes only, a reminder line per turn while held. Fails: advisory text was ignored before (T-1800); usage ran at 3x the allowance on 2026-11-21. 4) Use what exists: budget.pace and weekly_lean already compute the hold and the per-project opt-out; this adds only the hook branch. Failure mode: a stale or missing snapshot must never hold (pace returns None when the week is unknown). Choice: 1 with 4 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/native/crates/sampo-fast/src/main.rs, docs/map/ops-2.md; past FIXes T-3609, T-3707, T-4021.
## Execution prompt
## Steps
1. [x] red tests: test_hooks (held Agent rewritten to haiku, cap deny, fork and Workflow deny, no hold passes), test_lanes (held brief prints haiku), test_budget/test_usage_age expectations updated
2. [x] budget.py: HELD_AGENTS, live_subagents(session_id), check_subagent kept for callers that refuse; hooks.py PreToolUse Agent/Task/Workflow branch returns the rewrite or the deny; hooks.json matcher gains Workflow; lanes.py brief forces haiku while held; run the criteria
## Resume here
<!-- auto -->
- 2026-11-22T11:48:12Z step 1/2: red tests: test_hooks (held Agent rewritten to haiku, cap deny, fork and Workflow deny, no hold passes), test_lanes (held brief prints haiku), test_budget/test_usage_age expectations updated
- git: worktree-agent-aefe9145ae70195b4; 6 uncommitted: plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_budget.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/tests/test_budget.py
## Docs impact
docs/map/ops-2.md (the Budget line: the subagent gate)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k subagent_route` → ✗ exit 1 · Ran 6 tests in 46.3s (1 jobs, 16 at a time; slowest: SubagentRoute 1s; cpu 4.7 s; waited 40 s of 46 s wall for a slot (87%), 40 s summed over jobs) / FAILED (1 classes: test_hooks.SubagentRoute) [ran] [tree c9cca88a3e6a] [world c30dcdb9a4] (2026-11-22T05:05:36Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k held_haiku` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.2 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree c9cca88a3e6a] [world c30dcdb9a4] (2026-11-22T05:05:41Z)
- (step 1) `python3 plugin/tests/run.py test_budget -k subagent` → ✗ exit 1 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: Budget 1s; cpu 1.2 s) / FAILED (1 classes: test_budget.Budget) [ran] [tree c9cca88a3e6a] [world c30dcdb9a4] (2026-11-22T05:05:47Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k subagent_route` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: SubagentRoute 1s; cpu 1.6 s) / OK [ran] [tree 45dd2b695480] [world c30dcdb9a4] (2026-11-22T05:07:21Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k held_haiku` → exit 0 · Ran 1 tests in 16.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.2 s; waited 14 s of 16 s wall for a slot (89%), 14 s summed over jobs) / OK [ran] [tree 45dd2b695480] [world c30dcdb9a4] (2026-11-22T05:07:40Z)
- (step 2) `python3 plugin/tests/run.py test_fast_equiv -k mirrored_python_is_unchanged` → ✗ exit 1 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: Passthrough 2s; cpu 1.4 s) / FAILED (1 classes: test_fast_equiv.Passthrough) [ran] [tree 45dd2b695480] [world c30dcdb9a4] (2026-11-22T05:07:49Z)
- (step 2) `python3 plugin/tests/run.py test_fast_equiv -k mirrored` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 16 at a time; slowest: Passthrough.test_mirrored_constants_match_python 2s, Passthrough.test_mirrored_python_is_unchanged 0s; cpu 3.8 s) / OK [ran] [tree bd30ed329c23] [world c30dcdb9a4] (2026-11-22T05:08:06Z)
- (ac 4) `python3 plugin/tests/run.py test_fast_equiv test_budget test_usage_age` → exit 0 · Ran 94 tests in 420.9s (66 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 29s, Outward.test_schedulers_and_guarded_tools_defer 22s, Recorded 15s; cpu 250.1 s; waited 390 s of 421 s wall for a slot (93%), 3337 s summed over jobs) / OK [ran] [tree bd30ed329c23] [world c30dcdb9a4] (2026-11-22T05:15:47Z)
- (ac 5) `python3 plugin/tests/run.py test_hooks test_budget test_guard_overrefusal` → exit 0 · Ran 530 tests in 399.2s (298 jobs, 16 at a time; slowest: Stop 59s, PreToolUse 23s, Agents 13s; cpu 302.0 s; waited 311 s of 399 s wall for a slot (78%), 4400 s summed over jobs); 40 more green in the cache / OK [ran] [tree bd30ed329c23] [world c30dcdb9a4] (2026-11-22T05:18:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k subagent_route` → exit 0 · Ran 6 tests in 2.7s (1 jobs, 16 at a time; slowest: SubagentRoute 1s; cpu 1.5 s) / OK [ran] [tree bd30ed329c23] [world c30dcdb9a4] (2026-11-22T05:18:36Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k subagent_route` → exit 0 · Ran 6 tests in 3.5s (1 jobs, 16 at a time; slowest: SubagentRoute 1s; cpu 1.4 s) / OK [ran] [tree bd30ed329c23] [world c30dcdb9a4] (2026-11-22T05:18:41Z)
- (step 2) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 86 tests in 42.9s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 31.2 s; waited 27 s of 43 s wall for a slot (62%), 266 s summed over jobs); 38 more green in the cache / OK [ran] [tree bd30ed329c23] [world c30dcdb9a4] (2026-11-22T05:19:27Z)
- (audit intent) `main thread (Opus) read the lane diff cac13dee8 (hooks._subagent_gate, budget.live_subagents, hooks.json matcher, lanes brief, native MIRRORS hash, tests) on 2026-11-22, read-only; checked 94 recent subagent_start events all carry agent_id` → approve: held Agent/Task rewritten to haiku via updatedInput, fork and Workflow denied, cap 3 live per session, lane brief writes haiku instead of refusing; no hold passes silently [tree 7a52de3451e2] (2026-11-22T05:20:48Z)
- (audit adversary) `main thread (Opus) read the lane diff cac13dee8 (hooks._subagent_gate, budget.live_subagents, hooks.json matcher, lanes brief, native MIRRORS hash, tests) on 2026-11-22, read-only; checked 94 recent subagent_start events all carry agent_id` → approve: a cost pace, fails open by design; reason text holds only the budget figures; no shell or path from the payload [tree 7a52de3451e2] (2026-11-22T05:20:48Z)
- (audit edge) `main thread (Opus) read the lane diff cac13dee8 (hooks._subagent_gate, budget.live_subagents, hooks.json matcher, lanes brief, native MIRRORS hash, tests) on 2026-11-22, read-only; checked 94 recent subagent_start events all carry agent_id` → approve with nits: parallel Agent calls in one turn can pass the cap (start logged after PreToolUse); updatedInput for Agent not yet observed live [tree 7a52de3451e2] (2026-11-22T05:20:48Z)
- (audit operator) `main thread (Opus) read the lane diff cac13dee8 (hooks._subagent_gate, budget.live_subagents, hooks.json matcher, lanes brief, native MIRRORS hash, tests) on 2026-11-22, read-only; checked 94 recent subagent_start events all carry agent_id` → approve with nits: a 2 MB tail read per Agent call only while held; the native binary needs a rebuild after the land (MIRRORS hash moved) or PreToolUse defers to Python [tree 7a52de3451e2] (2026-11-22T05:20:48Z)
- (audit maintainer) `main thread (Opus) read the lane diff cac13dee8 (hooks._subagent_gate, budget.live_subagents, hooks.json matcher, lanes brief, native MIRRORS hash, tests) on 2026-11-22, read-only; checked 94 recent subagent_start events all carry agent_id` → approve: docstrings and the ops-2 map line name the gate; held builds tagged route_held, out of route history [tree 7a52de3451e2] (2026-11-22T05:20:49Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k subagent_route 2>&1 | tail -30` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: PreToolUse 0s; cpu 3.0 s) / OK [ran] [tree 9c124495eb42] [world c30dcdb9a4] (2026-11-22T11:47:12Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k subagent_route 2>&1 | tail -30` → exit 0 · Ran 3 tests in 3.2s (1 jobs, 16 at a time; slowest: PreToolUse 0s; cpu 3.0 s) / OK [ran] [tree 9c124495eb42] [world c30dcdb9a4] (2026-11-22T11:47:12Z)
- (ac 5) `python3 plugin/tests/run.py test_hooks test_budget test_guard_overrefusal 2>&1 | tail -15` → ✗ exit 1 · Ran 518 tests in 110.8s (286 jobs, 16 at a time; slowest: Stop 43s, SessionStart 19s, Agents 12s; cpu 302.9 s; waited 48 s of 111 s wall for a slot (43%), 422 s summed over jobs); 96 more green in the cache / FAILED (1 classes: test_hooks.ModelSwitchBack) [ran] [tree fd617c068f5f] [world c30dcdb9a4] (2026-11-22T11:51:18Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k subagent_route` → exit 0 · Ran 3 tests in 1.0s (3 jobs, 16 at a time; slowest: PreToolUse.test_subagent_route_caps_a_held_session_and_denies_fork_and_workflow 0s, PreToolUse.test_subagent_route_held_agent_is_rewritten_to_haiku 0s, PreToolUse.test_subagent_route_matcher_names_workflow 0s; cpu 1.1 s) / OK [ran] [tree fd617c068f5f] [world c30dcdb9a4] (2026-11-22T11:51:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k held_haiku` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / OK [ran] [tree fd617c068f5f] [world c30dcdb9a4] (2026-11-22T11:52:01Z)
- (step 3) `python3 plugin/tests/run.py test_budget test_usage_age` → exit 0 · Ran 3 tests in 24.3s (3 jobs, 16 at a time; slowest: Agents 7s, RustMirror 7s, Yield 0s; cpu 29.0 s); 68 more green in the cache / OK [ran] [tree fd617c068f5f] [world c30dcdb9a4] (2026-11-22T11:52:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k subagent_route 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)"` → ✗ exit 1 · Ran 6 tests in 1.4s (6 jobs, 16 at a time; slowest: PreToolUse.test_subagent_route_a_pace_off_project_is_never_held_whatever_the_hook_cwd 0s, PreToolU … low 0s, PreToolUse.test_subagent_route_five_back_to_back_launches_allow_three 0s; cpu 1.9 s) / FAILED (4 classes: test_hooks.PreToolUse.test_subagent_route_a_pace_off_project_is_never_held_whatever_the_hook_cwd, test_hooks.PreToolUse.test_subagent_route_five_back_to_back_launches_allow_three, test_hooks.PreToolUse.test_subagent_route_five_parallel_launches_allow_three, test_hooks.PreToolUse.test_subagent_route_held_agent_is_rewritten_to_haiku) [ran] [tree 91f704011308] [world c30dcdb9a4] (2026-11-22T12:02:02Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k subagent_route 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)"` → ✗ exit 1 · Ran 6 tests in 1.4s (6 jobs, 16 at a time; slowest: PreToolUse.test_subagent_route_a_pace_off_project_is_never_held_whatever_the_hook_cwd 0s, PreToolU … low 0s, PreToolUse.test_subagent_route_five_back_to_back_launches_allow_three 0s; cpu 1.9 s) / FAILED (4 classes: test_hooks.PreToolUse.test_subagent_route_a_pace_off_project_is_never_held_whatever_the_hook_cwd, test_hooks.PreToolUse.test_subagent_route_five_back_to_back_launches_allow_three, test_hooks.PreToolUse.test_subagent_route_five_parallel_launches_allow_three, test_hooks.PreToolUse.test_subagent_route_held_agent_is_rewritten_to_haiku) [ran] [tree 91f704011308] [world c30dcdb9a4] (2026-11-22T12:02:02Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k subagent_route 2>&1 | grep -vE "^\s*$" | tail -30` → ✗ exit 1 · Ran 6 tests in 1.3s (1 jobs, 16 at a time; slowest: PreToolUse 0s; cpu 1.2 s) / FAILED (1 classes: test_hooks.PreToolUse) [ran] [tree cc477fadfb82] [world c30dcdb9a4] (2026-11-22T12:02:37Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k subagent_route 2>&1 | grep -vE "^\s*$" | tail -30` → ✗ exit 1 · Ran 6 tests in 1.3s (1 jobs, 16 at a time; slowest: PreToolUse 0s; cpu 1.2 s) / FAILED (1 classes: test_hooks.PreToolUse) [ran] [tree cc477fadfb82] [world c30dcdb9a4] (2026-11-22T12:02:37Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k subagent_route` → exit 0 · Ran 6 tests in 2.9s (6 jobs, 16 at a time; slowest: PreToolUse.test_subagent_route_five_back_to_back_launches_allow_three 1s, PreToolUse.test_subagent_route_a_pace_off_project_is_never_held_whatever_the_hook_cwd 1s, PreToolUse.test_subagent_route_caps_a_held_session_and_denies_fork_and_workflow 0s; cpu 2.5 s) / OK [ran] [tree 9ff270d72691] [world c30dcdb9a4] (2026-11-22T12:10:03Z)
- (audit intent) `test_hooks -k subagent_route 6 OK after fix round 1` → pass: a held Agent launch is rerouted to haiku and capped while usage holds; the reason names the model change [tree 9ff270d72691] (2026-11-22T12:18:25Z)
- (audit adversary) `reviewer hunted the cap race; fix round reserves a slot under lock_hold with an O_EXCL marker per tool_use_id` → pass: five back-to-back and five parallel launches allow 3; a repeated call holds one slot; a denied launch reserves nothing [tree 9ff270d72691] (2026-11-22T12:18:26Z)
- (audit edge) `checked a pace-off project from another cwd, a missing tool_use_id and stale markers` → pass: the hook resolves the project from the payload cwd; no id hashes the input; markers expire after 120 s or on subagent_start [tree 9ff270d72691] (2026-11-22T12:18:26Z)
- (audit operator) `checked HELD_SPAN and the docs line` → pass: held span 1 h, documented; old sessions' empty marker folders remain (minor, noted) [tree 9ff270d72691] (2026-11-22T12:18:26Z)
- (audit maintainer) `read reserve_subagent, _subagent_route and _workflow_held` → pass: lock_hold avoids the pid write that broke RustMirror; mirror hash unchanged (test_fast_equiv -k Agents OK) [tree 9ff270d72691] (2026-11-22T12:18:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k subagent_route` → exit 0 · Ran 7 tests in 2.6s (7 jobs, 16 at a time; slowest: PreToolUse.test_subagent_route_five_back_to_back_launches_allow_three 0s, PreToolUse.test_subagent_route_a_pace_off_project_is_never_held_whatever_the_hook_cwd 0s, PreToolUse.test_subagent_route_held_agent_is_rewritten_to_haiku 0s; cpu 2.6 s) / OK [ran] [tree e54a62c27943] [world c30dcdb9a4] (2026-11-22T17:58:01Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k subagent_route` → exit 0 · Ran 7 tests in 2.6s (7 jobs, 16 at a time; slowest: PreToolUse.test_subagent_route_five_back_to_back_launches_allow_three 0s, PreToolUse.test_subagent_route_a_pace_off_project_is_never_held_whatever_the_hook_cwd 0s, PreToolUse.test_subagent_route_held_agent_is_rewritten_to_haiku 0s; cpu 2.6 s) / OK [ran] [tree e54a62c27943] [world c30dcdb9a4] (2026-11-22T17:58:01Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k held_haiku` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree e54a62c27943] [world c30dcdb9a4] (2026-11-22T17:58:01Z)
- (ac 4) `python3 plugin/tests/run.py test_fast_equiv test_budget test_usage_age` → exit 0 · Ran 87 tests in 67.4s (59 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 34s, Passthrough.test_watched_covers_every_file_the_hook_loads 12s, RustMirror 12s; cpu 153.5 s; waited 12 s of 67 s wall for a slot (17%), 70 s summed over jobs; left free slots to others: fair share 4 s of 67 s wall); 9 more green in the cache / OK [ran] [tree e54a62c27943] [world c30dcdb9a4] (2026-11-22T17:58:01Z)
- (ac 5) `python3 plugin/tests/run.py test_hooks test_budget test_guard_overrefusal` → exit 0 · Ran 610 tests in 63.5s (361 jobs, 16 at a time; slowest: FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 9s, HeredocFilterTail 9s, HeredocAfterALead 9s; cpu 302.8 s; waited 30 s of 64 s wall for a slot (47%), 120 s summed over jobs; left free slots to others: fair share 10 s of 64 s wall); 44 more green in the cache / OK [ran] [tree e54a62c27943] [world c30dcdb9a4] (2026-11-22T17:58:01Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9dd6d280)` → as recorded before the merge, after lane tip e9dd6d280 [tree e54a62c27943] (2026-11-22T17:58:01Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9dd6d280)` → as recorded before the merge, after lane tip e9dd6d280 [tree e54a62c27943] (2026-11-22T17:58:01Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9dd6d280)` → as recorded before the merge, after lane tip e9dd6d280 [tree e54a62c27943] (2026-11-22T17:58:01Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9dd6d280)` → as recorded before the merge, after lane tip e9dd6d280 [tree e54a62c27943] (2026-11-22T17:58:01Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9dd6d280)` → as recorded before the merge, after lane tip e9dd6d280 [tree e54a62c27943] (2026-11-22T17:58:01Z)
## Log
- 2026-11-22T04:53:38Z created
- 2026-11-22T05:00:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5562.builder.md
- 2026-11-22T05:01:09Z focused
- 2026-11-22T05:01:09Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T05:20:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:22:20Z land: parked: conflicts with foreman/build: plugin/lib/sampo/hooks.py
- 2026-11-22T10:58:30Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a4d22195d61fcf16b removed, work kept on worktree-agent-a4d22195d61fcf16b — recovery 1 of 2: merge conflict
- 2026-11-22T11:00:25Z set priority=urgent
- 2026-11-22T11:44:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5562.builder.md
- 2026-11-22T11:44:18Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aefe9145ae70195b4: its start point is now this checkout's (was bd1d02d37); work done in the other is not in this diff
- 2026-11-22T11:44:18Z focused
- 2026-11-22T11:46:38Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_budget.py', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-11-22T11:49:21Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_budget.py', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-11-22T11:54:29Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_budget.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'docs/map/ops-2.md']
- 2026-11-22T11:54:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T14:04:46Z merged worktree-agent-aefe9145ae70195b4 in merge train
- 2026-11-22T17:52:26Z scope: widened by the lane diff reviewed and merged at tip e9dd6d280 (land)
- 2026-11-22T17:58:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T17:58:21Z done
- 2026-11-22T17:58:21Z land: close commit pending
- 2026-11-22T17:58:32Z committed dc756326d (1 file)
- 2026-11-22T17:58:34Z land: close committed
- 2026-11-22T17:58:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aefe9145ae70195b4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5449 [FEATURE M, done, 1 steps] Restart or continue the Claude sessions (this one, kith, JARVIS's) at a good stopping… — lesson: /effort saves its level as the user de…
- T-3902 [PERFORMANCE M, done, 2 steps] Usage governor across machines: pace by the projected end-of-week usage (used + the last… — lesson: A sample stamped and then compa…
- decision 2026-11-08: [costly] [confidence: 75%] Pace new subagents to the Wednesday 07:00 UTC horizon (budget set --until 2026-11-11T07:00Z): in-flight builders finish, …
- T-5504 [FIX M, done, 3 steps] A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop — lesson: A user's stop must…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_budget.py, plugin/tests/test_hooks.py
## Close fields
CHANGELOG: Subagents follow the usage pace: while it holds, an Agent launch runs on haiku, a Workflow or a fork waits, and a session caps its live subagents at three (T-5562)
TITLE: Subagents run on haiku while usage is ahead of pace (T-5562)
LESSON: When a governor can't stop a launch without stopping the work, rewrite the one knob it controls (the model) and refuse only what can't be rewritten.
NUMBERS: none: a behaviour change verified by tests; no timed or counted metric was measured.
DOCS: docs/map/ops-2.md (the Budget line: the subagent gate)
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py; re-ground the plan against them before editing
## Measurements
none: a behaviour change verified by tests; no timed or counted metric was measured.
## Lessons
- When a governor can't stop a launch without stopping the work, rewrite the one knob it controls (the model) and refuse only what can't be rewritten.
## Files touched
- plugin/tests/test_hooks.py
- plugin/tests/test_budget.py
- plugin/tests/test_lanes.py
- plugin/tests/test_usage_age.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/hooks.py
- plugin/hooks/hooks.json
- plugin/lib/sampo/lanes.py
- plugin/native/crates/sampo-fast/src/main.rs
- docs/map/ops-2.md
- .fm-scratch/hash.py
