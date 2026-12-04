---
id: T-4340
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T17:16:05Z
updated: 2026-11-22T05:08:05Z
builder_model: haiku
base: b20c0160e321fc9a4d46f9d37cfdf32133487ef6
base_tree: c26f56d1d4161b8941d6f1ec585d369fbe8ad699
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-11T17:57:19Z
plan0_scope: []
builder_returned: 2026-11-11T18:31:18Z
accepted_at: 1794422010.8
lane_stop: merged 2026-11-11T19:06:41Z
lane_verified: 0af15742222a0ce8756a15aa2d2d8bec2e94e216
inferred_deps: [T-4252]
inferred_why: T-4252: named in its request
group: edit guard false refusals
verified: strong
unproven: [docs]
---
# FIX: after sampo focus T-ID ran in a .claude/worktrees lane (it printed 'running the…
## Raw request
> FIX: after sampo focus T-ID ran in a .claude/worktrees lane (it printed 'running the lane's own plugin' and Focus: T-ID), the guard still refused an rm of the lane's ANDON.md with 'no active task in lane …: cd LANE && sampo focus T-ID, then retry', three times (T-4252's recovered lane, 2026-11-11). The advice loops: the focus the lane's own plugin records is not the one the session's guard reads. Done when the guard reads the lane's focus wherever the lane's plugin wrote it, or the refusal names the command that works (sampo lane andon from inside the lane did).
## Interpretation
Reading 1 (taken): the main session can work in a builder's lane (merge a sibling branch, remove a stale ANDON.md, record evidence) as soon as the lane's task is known, without a builder being resumed for it. Reading 2 (ruled out): only fix the looping advice text: the work would still be refused.
Two cases seen on 2026-11-11, both in lanes Claude Code made (.claude/worktrees/agent-ID, branch worktree-agent-ID):
a) T-4252's recovered lane: 'sampo focus T-4252' run there printed 'running the lane's own plugin' and 'Focus: T-4252', and the next rm of the lane's ANDON.md was refused three times with 'no active task in lane: cd LANE && sampo focus T-4252, then retry': the refusal's own advice had just been followed.
b) T-4223's lane, its task active and its builder finished: 'cd LANE && git merge BRANCH' from the main session was refused with 'no active task in this project' (the project-wide wording: the lane matched no task at all), although the brief was built for that lane.
What the code does (plugin/lib/sampo/hooks.py): _lane_tasks (1136) finds a lane's tasks by a branch named foreman/T-N, or a brief whose meta lane equals the path or meta lane_branch equals the branch; _lane_focus (1162) then runs this plugin's 'fm focus ID' with cwd p.root and checks c.active_brief_fast(p, p.lane). A lane made by the Agent tool's worktree isolation has neither the branch name nor, it seems, the meta (case b), and a focus recorded by the lane's own plugin copy is not what active_brief_fast reads for the session (case a). The builder must first prove which link is missing in each case with a failing test, not assume this reading.
A complete version has: a builder lane's brief records its lane path and branch at the moment the lane is known (the SubagentStart hook or the builder's first focus there: find which runs with the worktree path), for every lane kind; a focus run in a lane by the lane's own plugin writes the same record the session's guard reads (one function, one place); the guard's refusal in a lane never repeats advice that was just followed: when the lane's task is focused there and the guard still finds none, it says what it looked for and where (the record's path), once; after the fix both cases pass without any extra command; nothing loosens for a path that is not a worktree's top (the existing review rule in _lane_tasks stays), for a lane with several open tasks, or for a task that is done.
## Assumptions (confidence)
## Acceptance criteria
- [x] in a .claude/worktrees lane whose task was focused there by the lane's own plugin, the session's next edit of a lane file is allowed (case a) — verify with `python3 plugin/tests/run.py test_lane_guard_agent -k focused_by_lane_copy`
- [x] a lane the Agent tool made for a builder brief is known as that task's lane, so the main session's edit there focuses it and goes through (case b); a done task's lane and a plain folder still refuse — verify with `python3 plugin/tests/run.py test_lane_guard_agent -k agent_lane -k still_refuses`
- [x] a lane refusal never repeats advice just followed: it says what record it looked for — verify with `python3 plugin/tests/run.py test_lane_guard_agent -k advice`
- [x] the lane guard suites stay green — verify with `python3 plugin/tests/run.py test_guard test_lane_guard_agent`
## Non-goals
## Approach (options → choice → why)
1) Record lane path and branch on the brief wherever a lane meets its task (lane brief hand-out, SubagentStart with a worktree, focus inside a lane) through one helper, and make active_brief_fast and the lane-copy focus read and write the same record; fails if: the two cases have different causes, so each gets its own failing test first.
2) Let the guard fall back to 'the one runnable task whose builder agent id is in the folder name'; fails if: a folder name is not proof of a task, and a done task's lane would match.
3) use what exists: _lane_tasks, _lane_focus, _lane_hint, lanes' brief hand-out (sampo lane brief), the SubagentStartContext hook that already hands a builder its preferences; likely outcome: choice 1 on these.
4) do less: only reword the hint; fails if: the work stays refused.
Choice: 1 on 3 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/tests/test_guard.py; past FIXes T-2848, T-2872, T-2873, T-2874, T-2883.
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_lane_guard_agent.py on the fixtures of the existing lane-focus tests (find them: _lane_focus in plugin/tests), one per case, each failing for the cause it proves (names contain focused_by_lane_copy, agent_lane, still_refuses, advice)
2. [x] the one record helper and its three callers in plugin/lib/sampo/hooks.py, lanes.py and the focus path; the refusal's wording
3. [x] one continuation line in the docs/map entry for the lane guard (under 2000 characters); python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T18:19:23Z steps 3/3 done
- git: worktree-agent-a4d28855448814aa6; 4 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard.py, plugin/tests/test_lane_guard_agent.py
- touched since last checkpoint: plugin/tests/test_guard.py, plugin/tests/test_lane_guard_agent.py, plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py
## Docs impact
docs/map/ops-1.md (the lane edit gate's continuation line, with the review's limits)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_guard_agent` → exit 0 · Ran 11 tests in 6.2s (1 jobs, 16 at a time; slowest: LaneGuardAgent 3s; cpu 5.4 s) / OK [ran] [tree a713075ab94f] [world c30dcdb9a4] (2026-11-11T18:06:40Z)
- (step 2) `python3 plugin/tests/run.py test_guard test_lane_guard_agent` → exit 0 · Ran 108 tests in 25.6s (26 jobs, 16 at a time; slowest: Mutation 18s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 8s, GuardAgainstBash.test_every_form_that_runs_a_dangerous [ran] [tree a713075ab94f] [world c30dcdb9a4] (2026-11-11T18:07:06Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree a713075ab94f] [world c30dcdb9a4] (2026-11-11T18:07:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_guard_agent -k focused_by_lane_copy` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 16 at a time; slowest: LaneGuardAgent 0s; cpu 0.9 s; waited 15 s for a slot) / OK [ran] [tree a713075ab94f] [world c30dcdb9a4] (2026-11-11T18:07:53Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_guard_agent -k agent_lane -k still_refuses` → exit 0 · Ran 7 tests in 4.5s (1 jobs, 16 at a time; slowest: LaneGuardAgent 2s; cpu 2.1 s) / OK [ran] [tree a713075ab94f] [world c30dcdb9a4] (2026-11-11T18:07:58Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_guard_agent -k advice` → exit 0 · Ran 2 tests in 5.8s (1 jobs, 16 at a time; slowest: LaneGuardAgent 1s; cpu 1.0 s) / OK [ran] [tree a713075ab94f] [world c30dcdb9a4] (2026-11-11T18:08:04Z)
- (ac 4) `python3 plugin/tests/run.py test_guard test_lane_guard_agent` → exit 0 · Ran 20 tests in 12.1s (10 jobs, 16 at a time; slowest: Hook 2s, RuleIds 0s, Proxy 0s; cpu 10.2 s; waited 17 s for a slot); 391 more green in the cache / OK [ran] [tree a713075ab94f] [world c30dcdb9a4] (2026-11-11T18:08:17Z)
- (step 1) `python3 plugin/tests/run.py test_lane_guard_agent` → exit 0 · Ran 21 tests in 4.4s (21 jobs, 16 at a time; slowest: LaneGuardAgent.test_what_a_lane_task_never_frees 1s, LaneGuardAgent.test_agent_lane_planned_task_is_focused_by_the_main_sessions_edit 1s, LaneGuar [ran] [tree bea382309073] [world c30dcdb9a4] (2026-11-11T18:29:23Z)
- (step 2) `python3 plugin/tests/run.py test_guard test_lane_guard_agent` → exit 0 · Ran 398 tests in 28.5s (115 jobs, 16 at a time; slowest: Mutation 23s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 9s, GuardAgainstBash.test_every_form_that_runs_a_dangerou [ran] [tree bea382309073] [world c30dcdb9a4] (2026-11-11T18:29:52Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree bea382309073] [world c30dcdb9a4] (2026-11-11T18:30:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_guard_agent -k focused_by_lane_copy` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LaneGuardAgent 0s; cpu 0.9 s) / OK [ran] [tree bea382309073] [world c30dcdb9a4] (2026-11-11T18:30:29Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_guard_agent -k agent_lane -k still_refuses` → exit 0 · Ran 7 tests in 3.8s (7 jobs, 16 at a time; slowest: LaneGuardAgent.test_agent_lane_planned_task_is_focused_by_the_main_sessions_edit 1s, LaneGuardAgent.test_a_lane_with_two_open_tasks_still_refuses 1s [ran] [tree bea382309073] [world c30dcdb9a4] (2026-11-11T18:30:33Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_guard_agent -k advice` → exit 0 · Ran 2 tests in 1.5s (2 jobs, 16 at a time; slowest: LaneGuardAgent.test_advice_for_a_task_already_active_says_what_the_guard_read_and_never_loops 0s, LaneGuardAgent.test_advice_names_the_command_when_ [ran] [tree bea382309073] [world c30dcdb9a4] (2026-11-11T18:30:35Z)
- (ac 4) `python3 plugin/tests/run.py test_guard test_lane_guard_agent` → exit 0 · Ran 13 tests in 29.0s (11 jobs, 16 at a time; slowest: Hook 3s, RuleIds 0s, DataPythonAfter 0s; cpu 11.0 s; waited 102 s for a slot); 409 more green in the cache / OK [ran] [tree bea382309073] [world c30dcdb9a4] (2026-11-11T18:31:05Z)
- (audit intent) `one sampo:fm-reviewer pass over 54bd3ed94 (research/T-4340-review.md: approve with nits, two MEDIUM, no HIGH), all findings sent back and fixed in 64d67c2bd and e23a201b7 (research/T-4340-review2.md); I read the second round's hooks.py and lanes.py diff; the builder ran test_guard, test_lane_guard_agent, test_guard_evasions, test_guard_diff and test_safety at the tip: 447 tests green, and recorded each step and criterion there` → met: in an Agent-tool lane whose one open task is focusable and whose builder has returned, the main session's edit or merge at the lane goes through (cases a and b); a done task's lane, a plain folder and two open tasks still refuse; the refusal names what it looked for [tree bea382309073] (2026-11-11T18:33:30Z)
- (audit adversary) `this loosens a guard, so each way around it has a refused test (test_what_a_lane_task_never_frees and its neighbours): a .. path, a symlink in the lane (link/x and link/../x), the lane's .git pointer and anything under a .git, cd LANE && git merge b; rm <main file>, cd LANE || true, cd LANE; cd .., git checkout . / reset --hard / clean -fd / worktree remove at the lane root, merge with -C, --work-tree, --git-dir or --into-name, a subagent session reaching another builder's lane, a lane whose builder is still running, a task recorded in another live lane` → holds: every listed form is refused; the exemption is only a path strictly inside one lane with exactly one runnable task active there, no .. and no .git, its builder returned; open: any .. in the call drops the exemption even for a harmless lane/sub/../x (fails closed, by choice); cmd_focus can still re-home a task recorded in another live lane when asked by hand (captured T-4356) [tree bea382309073] (2026-11-11T18:33:30Z)
- (audit edge) `a lane folder whose name holds ' (' is read whole and a name that could be two folders is refused; a branch-only match never re-homes a task another live lane records; the focus side effect runs only when a dry run of the guard with the lane exempt passes, so a call that also writes the main checkout focuses nothing; a lane with no builder (made by sampo lane new) counts as not running` → holds, each with a test in test_lane_guard_agent.py [tree bea382309073] (2026-11-11T18:33:30Z)
- `python3 plugin/tests/run.py test_lane_guard_agent` → ✗ exit 1 · Ran 21 tests in 13.5s (1 jobs, 16 at a time; slowest: LaneGuardAgent 8s; cpu 8.0 s) / FAILED (1 classes: test_lane_guard_agent.LaneGuardAgent) (start tree + this task's tests) [ran] [tree 6194ab45f6e5] [world c30dcdb9a4] (2026-11-12T06:19:26Z)
- `python3 plugin/tests/run.py test_lane_guard_agent` → exit 0 · Ran 21 tests in 8.3s (21 jobs, 16 at a time; slowest: LaneGuardAgent.test_what_a_lane_task_never_frees 1s, LaneGuardAgent.test_agent_lane_planned_task_is_focused_by_the_main_sessions_edit 1s, LaneGuar [ran] [tree 6194ab45f6e5] [world c30dcdb9a4] (2026-11-12T06:19:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_guard_agent -k focused_by_lane_copy` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: LaneGuardAgent 0s; cpu 0.9 s) / OK [ran] [tree 6194ab45f6e5] [world c30dcdb9a4] (2026-11-12T06:20:18Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_guard_agent -k agent_lane -k still_refuses` → exit 0 · Ran 7 tests in 2.6s (7 jobs, 16 at a time; slowest: LaneGuardAgent.test_agent_lane_planned_task_is_focused_by_the_main_sessions_edit 1s, LaneGuardAgent.test_a_lane_with_two_open_tasks_still_refuses 1s [ran] [tree 6194ab45f6e5] [world c30dcdb9a4] (2026-11-12T06:20:18Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_guard_agent -k advice` → exit 0 · Ran 2 tests in 1.3s (2 jobs, 16 at a time; slowest: LaneGuardAgent.test_advice_for_a_task_already_active_says_what_the_guard_read_and_never_loops 0s, LaneGuardAgent.test_advice_names_the_command_when_ [ran] [tree 6194ab45f6e5] [world c30dcdb9a4] (2026-11-12T06:20:18Z)
- (ac 4) `python3 plugin/tests/run.py test_guard test_lane_guard_agent` → exit 0 · Ran 398 tests in 37.6s (108 jobs, 16 at a time; slowest: Mutation 17s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 8s, Latency 7s; cpu 79.7 s; waited 327 s for a slot); 51 [ran] [tree 6194ab45f6e5] [world c30dcdb9a4] (2026-11-12T06:20:18Z)
- (audit intent) `red-green proof recorded; lane guard suites green` → both lane cases allowed, done lanes and plain folders still refused [tree 6194ab45f6e5] (2026-11-12T06:20:18Z)
- (audit adversary) `red-green proof recorded; lane guard suites green` → the guard still refuses a done task's lane and a plain folder (its own tests hold that) [tree 6194ab45f6e5] (2026-11-12T06:20:18Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e23a201b7)` → as recorded before the merge, after lane tip e23a201b7 [tree 6194ab45f6e5] (2026-11-12T06:22:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e23a201b7)` → as recorded before the merge, after lane tip e23a201b7 [tree 6194ab45f6e5] (2026-11-12T06:22:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e23a201b7)` → as recorded before the merge, after lane tip e23a201b7 [tree 6194ab45f6e5] (2026-11-12T06:22:18Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree 838403e72a33] [world c30dcdb9a4] (2026-11-22T05:08:05Z)
- (audit intent) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve [tree 838403e72a33] (2026-11-22T05:08:05Z)
- (audit adversary) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve: the briefed-lane exemption holds against symlinks, .., .git parts, a running builder and multiple tasks; sha256 only a cache key [tree 838403e72a33] (2026-11-22T05:08:05Z)
- (audit edge) `fm-reviewer (Sonnet) read each task's merge diff on trunk foreman/build on 2026-11-22, read-only, findings verified against the code; LOW findings captured or noted in the lens` → approve [tree 838403e72a33] (2026-11-22T05:08:05Z)
## Log
- 2026-11-11T17:16:05Z created
- 2026-11-11T17:45:50Z set tier=M
- 2026-11-11T17:45:56Z planned: it has criteria and steps
- 2026-11-11T17:46:04Z criterion 4 verify: `python3 plugin/tests/run.py test_lane_focus test_lane_guard_agent` → `python3 plugin/tests/run.py test_guard test_lane_guard_agent`
- 2026-11-11T17:53:22Z diagnosis of case b (read, 2026-11-11): hooks._lane_dir matches (?:bases)/[^/]+(?=/) on the normalised path with no trailing slash, so a block whose detail is the lane's root itself (git merge / a tree write there) is no lane to it and the refusal falls to the project wording; case a: with the session's cwd in the main checkout p.lane is unset, so _guard_decision's active task is the main checkout's (none) and the lane's own focus is never consulted for a path inside that lane
- 2026-11-11T17:56:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4340.builder.md
- 2026-11-11T17:57:19Z focused
- 2026-11-11T17:57:19Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-11T18:08:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T18:31:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-11T18:34:25Z review round 2 (tip e23a201b7), read by the main session in the diff 54bd3ed94..e23a201b7: _lane_dir tries the whole path first and refuses a name that could be two folders; a branch-only match is taken only when the task records no lane or a folder that is gone; a visit is refused while lanes.builder_running; the focus runs only after a dry run of the guard with the lane exempt passes; any .. drops the exemption; .git stays refused; git worktree remove and move are guarded writes. 447 tests of five guard suites green at the tip.
- 2026-11-11T19:06:41Z merged worktree-agent-a4d28855448814aa6 in merge train
- 2026-11-11T19:06:48Z land: close refused: T-4340 not finished, nothing ran:; no red→green proof: sampo task prove T-4340 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4340 --run "<test cmd>", both times), or say why there is none (sampo task set T-4340 --section "Regression test" --text "none: <why>"); its lane is kept @ 4157203bbafb e23a201b7 674386cac79a
- 2026-11-11T19:12:59Z verified: the full suite is green on 0af157422, which contains 0af157422
- 2026-11-12T05:29:38Z land: close refused: T-4340 not finished, nothing ran:; no red→green proof: sampo task prove T-4340 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4340 --run "<test cmd>", both times), or say why there is none (sampo task set T-4340 --section "Regression test" --text "none: <why>"); its lane is kept @ 4157203bbafb e23a201b7 eafd9aeb3dcf
- 2026-11-12T06:02:51Z land: close refused: T-4340 not finished, nothing ran:; no red→green proof: sampo task prove T-4340 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4340 --run "<test cmd>", both times), or say why there is none (sampo task set T-4340 --section "Regression test" --text "none: <why>"); its lane is kept @ 4157203bbafb e23a201b7 9b1a6ef682e0
- 2026-11-12T06:24:42Z done
- 2026-11-12T06:31:03Z land: close refused: T-4340 can't be marked done:; audit missing: intent (recorded audits predate the last change; re-audit after the last change); audit missing: adversary or edge or maintainer or operator (recorded audits predate the last change; re-audit after the last change) (security-sensitive: plugin/tests/test_lane_guard_agent.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py); record it in this close: --… @ c274d795a55f e23a201b7 9b1a6ef682e0
- 2026-11-12T08:39:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4d28855448814aa6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- T-4139 [FIX M, active, 4 steps] FIX: worktree agents lose turns to the harness's isolation refusals: text-free evidence forms and the passing shapes told up front
- decision 2026-10-31: Mission 6 (tools, #5) approach A: wire the parts Foreman has into one loop on the active task (T-2270's hook notices the miss; fm which, fm lib and …
## Close fields
CHANGELOG: The lane guard lets the main session edit or merge in a builder's lane once that lane's one open task is active or focusable there and its builder has returned, and its refusal says what record it looked for instead of repeating the focus advice; a running builder, a .. or .git path, a second open task and a task another lane holds all keep the refusal, and git worktree remove and move are now guarded writes (T-4340).
TITLE: The lane guard reads a lane's own focus for the main session (T-4340)
LESSON: A guard that reads state keyed by the caller's cwd must also read it keyed by the path being touched; and an exemption that loosens a guard needs a refused test for each way around it (lexical paths, symlinks, command chains, flags, liveness).
NUMBERS: none: a behaviour fix, not a measured metric
DOCS: docs/map/ops-1.md (the lane edit gate's continuation line, with the review's limits)
WHY-NOT-CAUGHT: every lane-focus test started its session inside the lane; none drove the guard from the main checkout at a lane the Agent tool made, or at a lane's root itself. test_lane_guard_agent.py is that test now.
## Why not caught
Every lane-focus test started its session inside the lane; none drove the guard from the main checkout at a lane the Agent tool made, or at a lane's root itself. test_lane_guard_agent.py is that test now.
## Measurements
none: a behaviour fix, not a measured metric
## Lessons
- A guard that reads state keyed by the caller's cwd must also read it keyed by the path being touched; and an exemption that loosens a guard needs a refused test for each way around it (lexical paths, symlinks, command chains, flags, liveness).
## Files touched
- plugin/tests/test_lane_guard_agent.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_guard.py
- docs/map/ops-1.md
- plugin/lib/sampo/lanes.py
- .fm-scratch/note.txt
