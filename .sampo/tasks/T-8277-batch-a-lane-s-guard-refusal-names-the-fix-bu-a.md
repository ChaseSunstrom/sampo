---
id: T-8277
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/edit.py, plugin/lib/sampo/editverdict.py, plugin/tests/test_editverdict.py, plugin/tests/test_plan_gate.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard.py, plugin/tests/test_cli.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:05Z
updated: 2026-12-03T06:01:26Z
asked: derived
batch: [T-3904, T-7187, T-7355, T-7671]
plan_verify: [python3 -m pytest plugin/tests/test_editverdict.py -q, python3 -m pytest plugin/tests/test_plan_gate.py -q]
rival_at: 2026-12-02T11:17:26Z
rival_split: true
planned_by: run-plan
lane_branch: foreman/T-8277
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:39:42Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T17:39:50Z
plan0_scope: [plugin/lib/sampo/edit.py, plugin/lib/sampo/editverdict.py, plugin/tests/test_editverdict.py, plugin/tests/test_plan_gate.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T18:40:17Z]
run_kept: ~/.claude/foreman.lanes/T-8277
review_tree: 12b7ee0f351e
changes_asked: a87fd29410b809531
changes_asked_at: 2026-12-02T18:57:55Z
changes_asked_tree: 12b7ee0f351e
---
# Batch: A lane's guard refusal names the fix bu…; A hook's lock-wait budget: hooks._fm_in…; Task new --brief is ignored …
## Raw request
> T-3904: A lane's guard refusal names the fix but leaves it to the agent: on the JARVIS box 2026-11-08 07:36 a subagent in .claude/worktrees/agent-af41… hit 'no active task in lane …; the lane's task is T-0639: cd … && sampo focus T-0639, then retry' four times in a row; when the lane has exactly one task and nothing else is active, focus it itself (log it) and let the edit through
> T-7187: FIX: a hook's lock-wait budget: hooks._fm_inline's task call and focus each wait up to SLACK s, so a 3-request hook under a held lock can reach ~5.2 s against the 5 s harness kill; pass the remaining budget and skip focus under ~1.2 s
> T-7355: task new --brief is ignored without --focus or under --json: honour it on its own, with the JSON shape
> T-7671: Edit guard refuses .fm-scratch/plans/*.PLANS.json with no active task, although the lane brief plan-gate refusal writes it and says to fill it
## Interpretation
Four guard and hook members of one batch: T-3904 (a subagent's refused edit in its own worktree should focus the lane's one task itself), T-7187 (the first-request queue in a hook must not overrun its 5 s budget on the focus call), T-7355 (task new's --brief handling under --focus and --json), T-7671 (a Write of .fm-scratch/plans/T-ID.PLANS.json with no active task is allowed). Reading 1: one batch, one plan read, one gate run and one review at close, each member keeping its own criterion. Reading 2 (each alone) is ruled out: all four edit the guard and hook path, so one review covers them and separate lanes would collide in hooks.py. Open point: task new has no --brief flag in its parser (cli.py task new arguments, _Parser rejects unknown flags), so T-7355's described behaviour is not reproducible from the code as it stands; the builder must confirm the intended flag before it edits.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3904: a subagent's refused edit in its own worktree with exactly one runnable task and nothing else active focuses that task itself and the edit goes ahead, logged as auto_focus — verify with `python3 plugin/tests/run.py test_guard -k SubagentWorktreeFocusesOwnTask`
- [ ] T-7187: the first-request queue skips its focus call when under 1.2 s of the hook budget is left, and the note says the request is queued but not focused — verify with `python3 plugin/tests/run.py test_hooks -k QueueFocusSkippedOnSpentBudget`
- [ ] T-7355: task new honours its --brief on its own, with and without --focus and under --json, in the JSON shape — verify with `python3 plugin/tests/run.py test_cli -k TaskNewBriefHonoured`
- [ ] T-7671: with no active task, a Write to .fm-scratch/plans/T-ID.PLANS.json is allowed while a code path is still refused — verify with `python3 plugin/tests/run.py test_guard -k plans`
## Non-goals
## Approach (options → choice → why)
1. One lane, one builder pass over the four members: failing test per member first, then the fixes in brief order (T-7671 in fmguard.py brief classification, T-3904 in hooks._lane_focus, T-7187 in hooks._queue_requests, T-7355 once its flag is confirmed). Fails if: the pass budget runs out with T-7671 and T-3904 green and T-7355 open, leaving a half-merged batch the batch-overflow split must cut by hand. 2. Two lanes split by file: lane A takes fmguard.py and test_guard (T-7671, T-3904), lane B takes hooks._queue_requests and cli.py task new (T-7187, T-7355). Fails if: both lanes touch test_guard or hooks.py, so the second merge needs a resolver pass for no gain on a four-member batch. 3. Reuse what exists: the brief gate already exempts paths in a briefed lane (_in_briefed_lane) and the report-file rule (hooks._report_write_deny) shows the .fm-scratch path test shape; copy that shape for plans, and reuse hooks._lane_focus for the subagent case instead of a new focus path. Likely outcome: T-7671 and T-3904 are a few lines each in code already tested. Choice 3 (68%): it reuses the lane focus and the exemption shape already on trunk. 4. Do less: fix only T-7671 and T-3904, the two guard refusals an agent hits every day, and capture T-7187 and T-7355. Likely outcome: the queue hook can still overrun the 5 s limit, and the --brief question stays unanswered. 5. Do nothing: keep the batch planned. Likely outcome: subagents keep stopping on the no-active-task refusal and PLANS.json fills stay refused. Choice 3 (68%): it touches the fewest new code paths, and the one-lane pass is small enough to close in one gate run.
## Risks and rollback
The brief gate in fmguard.py decides every Write under an unbriefed root, so an exemption that is too wide (any .PLANS.json anywhere) would let an unbriefed file write through; the exemption must be limited to the project's .fm-scratch/plans folder. The lane focus in hooks._lane_focus runs on every refused edit in a lane, so a change there can focus the wrong task; the test must cover a lane with two or more tasks, which must still refuse. The queue hook has a 5 s harness limit: skipping focus when under 1.2 s leaves the first request unfocused, which the note must say. Rollback: git revert of the single merge commit; no state migration. Scope note: the current scope entries (edit.py, editverdict.py, test_editverdict.py, test_plan_gate.py) are not the files these fixes edit; the builder should not touch them.
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_guard.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_lanes.py; past FIXes T-3538, T-6188, T-6441, T-6668, T-6677.
## Execution prompt
## Steps
1. [x] T-7671: failing guard test in test_guard -k plans: a Write to .fm-scratch/plans/T-8277.PLANS.json with no active task is allowed and a Write to a code path is still refused; then in fmguard.py brief classification (the root block near line 1758) exempt exactly the project's .fm-scratch/plans/*.PLANS.json
2. [x] T-3904: failing test in test_guard -k SubagentWorktreeFocusesOwnTask: an agent worktree under .claude/worktrees with one task focuses it on the refused edit; then in hooks._lane_focus, check that _lane_tasks reads the subagent's lane (the case the brief's four refusals hit) and that a two-task lane still refuses
3. [x] T-7187: failing test in test_hooks -k QueueFocusSkippedOnSpentBudget: queued requests with the budget spent before focus; then in hooks._queue_requests pass the remaining budget to the focus and skip focus under 1.2 s
4. [x] T-7355: confirm the intended task new --brief flag (the parser has none), then failing test in test_cli -k TaskNewBriefHonoured; then the fix in cli.py task_new
5. [ ] Full gate and one fm-reviewer pass once at close  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-02T18:56:35Z step 5/5: Full gate and one fm-reviewer pass once at close
- git: foreman/T-8277; 6 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_cli.py, plugin/tests/test_guard.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/tests/test_cli.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k PlansFolderNoTask` → exit 0 · Ran 4 tests in 30.0s (1 jobs, 14 at a time; slowest: PlansFolderNoTask 1s; cpu 1.8 s; waited 15 s of 30 s wall for a slot (50%), 15 s summed over jobs) / OK [ran] [tree bd89e1c5b0c4] [world c30dcdb9a4] (2026-12-02T17:45:18Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k SubagentWorktreeFocusesOwnTask 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 18.6s (1 jobs, 14 at a time; slowest: LaneAutoFocus 4s; cpu 2.6 s; waited 5 s of 19 s wall for a slot (28%), 5 s summed over jobs) / FAILED (1 classes: test_guard.LaneAutoFocus) [ran] [tree 306ee9813b46] [world c30dcdb9a4] (2026-12-02T17:47:50Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k SubagentWorktreeFocusesOwnTask` → exit 0 · Ran 1 tests in 39.0s (1 jobs, 14 at a time; slowest: LaneAutoFocus 10s; cpu 3.8 s; waited 20 s of 39 s wall for a slot (51%), 20 s summed over jobs) / OK [ran] [tree caf29e9c95f3] [world c30dcdb9a4] (2026-12-02T17:51:47Z)
- (ac 2) `timeout 110 python3 plugin/tests/run.py test_hooks -k QueueFocusSkippedOnSpentBudget 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 33.8s (1 jobs, 14 at a time; slowest: NoTaskGateMulti 2s; cpu 2.0 s; waited 20 s of 34 s wall for a slot (60%), 20 s summed over jobs) / FAILED (1 classes: test_hooks.NoTaskGateMulti) [ran] [tree a3aa8b8c55f8] [world c30dcdb9a4] (2026-12-02T17:54:26Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k QueueFocusSkippedOnSpentBudget` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 14 at a time; slowest: NoTaskGateMulti 1s; cpu 1.6 s) / OK [ran] [tree e317f7fc9a73] [world c30dcdb9a4] (2026-12-02T17:55:28Z)
- (ac 3) `timeout 110 python3 plugin/tests/run.py test_cli -k TaskNewBriefHonoured 2>&1 | tail -1` → exit 0 · OK [ran] [tree fe7d3bbce3a2] [world c30dcdb9a4] (2026-12-02T17:57:49Z)
- (step 4) `timeout 110 python3 plugin/tests/run.py test_cli -k TaskNewBriefHonoured 2>&1 | tail -1` → exit 0 · OK [ran] [tree fe7d3bbce3a2] [world c30dcdb9a4] (2026-12-02T17:57:49Z)
- (step 4) `python3 plugin/tests/run.py test_cli -k TaskNewBriefHonoured` → exit 0 · Ran 4 tests in 24.1s (1 jobs, 14 at a time; slowest: TaskNewBriefHonoured 3s; cpu 2.1 s; waited 15 s of 24 s wall for a slot (60%), 15 s summed over jobs) / OK [ran] [tree fe7d3bbce3a2] [world c30dcdb9a4] (2026-12-02T17:58:16Z)
- (ac 4) `python3 plugin/tests/run.py test_guard -k plans 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 45.2s (1 jobs, 14 at a time; slowest: PlansFolderNoTask 0s; cpu 1.7 s; waited 40 s of 45 s wall for a slot (89%), 40 s summed over jobs) / FAILED (1 classes: test_guard.PlansFolderNoTask) [ran] [tree a71af1b34150] [world c30dcdb9a4] (2026-12-02T19:00:27Z)
## Log
- 2026-11-29T23:25:05Z created
- 2026-12-01T03:29:06Z set scope=['plugin/lib/sampo/edit.py', 'plugin/lib/sampo/editverdict.py', 'plugin/tests/test_editverdict.py', 'plugin/tests/test_plan_gate.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/cli.py']
- 2026-12-02T16:32:46Z planning pass: wrote dissent from one model call
- 2026-12-02T17:39:42Z lane: ~/.claude/foreman.lanes/T-8277 on foreman/T-8277
- 2026-12-02T17:39:50Z focused
- 2026-12-02T17:39:50Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T17:44:31Z set scope=['plugin/lib/sampo/edit.py', 'plugin/lib/sampo/editverdict.py', 'plugin/tests/test_editverdict.py', 'plugin/tests/test_plan_gate.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_guard.py']
- 2026-12-02T17:44:42Z scope widened: plugin/tests/test_guard.py (T-7671 failing tests PlansFolderNoTask; the guard's test table lives there)
- 2026-12-02T17:57:25Z set scope=['plugin/lib/sampo/edit.py', 'plugin/lib/sampo/editverdict.py', 'plugin/tests/test_editverdict.py', 'plugin/tests/test_plan_gate.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_hooks.py']
- 2026-12-02T17:57:33Z scope widened to cli.py, hooks.py, test_cli.py, test_hooks.py for T-7187 and T-7355 (the fix and their tests)
- 2026-12-03T06:01:26Z lane removed: ~/.claude/foreman.lanes/T-8277 (branch foreman/T-8277 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Four independent tickets in one batch, likeliest reading: each is a separate small fix. T-3904 touches the guard refusal path in `plugin/lib/fmguard.py` (and `lanes.py` for "lane has exactly one task"). T-7187 touches `hooks._fm_inline` in `plugin/lib/sampo/hooks.py`. T-7355 touches the `task new` …
- T-3904 could mean auto-focus only on the single-task case, or any case where the guard can name exactly one candidate. The ticket text says "exactly one task and nothing else active", so the narrow reading is the likelier one. The wider reading would also auto-focus when a lane has several tasks bu…
- T-7671 could mean exempting `.fm-scratch/plans/*.PLANS.json` from the no-active-task check altogether, or only when the lane-brief plan gate has just asked for it to be written. The ticket complains about the refusal contradicting the gate's own instruction, so the plain path exemption is the likel…
- T-7187 could mean a shared deadline passed down through `_fm_inline` (task call and focus both draw from one budget), or just lowering SLACK. The ticket says "pass the remaining budget and skip focus under ~1.2 s", so it wants a shared deadline.
Approaches:
- T-3904: in the guard's no-active-task branch, ask `lanes.py` for the lane's tasks. If there is exactly one and no other task is active, call the same focus function `sampo focus` uses, write a log line, and return allow. Reuse the focus code path rather than shelling out to `sampo focus`, which avo…
- T-7187: compute `deadline = start + budget` at the top of `_fm_inline`. Each of the three requests gets `min(SLACK, deadline - now)`. Skip the focus call when the remaining time is below 1.2 s. Put the 1.2 s in a named constant next to SLACK.
- T-7355: pull `--brief` handling out of the focus-only branch in the `task new` handler so it runs whenever the flag is given. Add a `brief` field to the JSON output object, and keep the existing key order so current `--json` consumers are unaffected.
- T-7671: add a path matcher in `fmguard.py` for `.fm-scratch/plans/*.PLANS.json` that is checked before the active-task requirement. Anchor it to the repo or worktree root so `.claude/worktrees/agent-*/.fm-scratch/plans/` matches too.
Failure modes:
- T-3904: the auto-focus fires in a worktree whose lane is resolved wrongly (for example from the agent worktree path `.claude/worktrees/agent-…` versus the main checkout). That focuses the wrong task silently. The "nothing else active" check could also race with a parallel subagent that focuses a di…
- T-7187: the budget is measured from when `_fm_inline` starts, not from process start, so interpreter startup and import time are not counted. The total could still pass 5 s. `plugin/tests/bench_hooks.py --runs 20` would have to be run under a held lock to show this.
- T-7355: adding `brief` to the `--json` output changes the shape that `plugin/tests/` fixtures or the `mods/` UI parse. Tests that compare the whole object will fail, and strict consumers may reject the new key.
- T-7671: a glob that is too loose, such as `*.PLANS.json` in any directory or a path with `..`, would let edits through the guard with no active task. Symlinked or relative paths need resolving before the match, or the exemption can be bypassed.
## Dissent
- [x] rival reading: T-3904 could mean auto-focus only on the single-task case, or any case where the guard can name exactly one candidate. The ticket text says "exactly one task and nothing else active", so the narrow reading is the likelier one. The wider reading would also auto-focus when a lane has several tasks bu… — answered: adopted: the narrow reading. The ticket says exactly one task and nothing else active, and the wider reading would auto-focus in lanes the ticket does not describe. (Rival #1: auto-focus only in the …
- [x] rival reading: T-7671 could mean exempting `.fm-scratch/plans/*.PLANS.json` from the no-active-task check altogether, or only when the lane-brief plan gate has just asked for it to be written. The ticket complains about the refusal contradicting the gate's own instruction, so the plain path exemption is the likel… — answered: adopted: a plain path exemption for .fm-scratch/plans/*.PLANS.json. The ticket says the refusal contradicts the gate's own instruction, and a path exemption also matches the existing report-file rule…
- [x] rival reading: T-7187 could mean a shared deadline passed down through `_fm_inline` (task call and focus both draw from one budget), or just lowering SLACK. The ticket says "pass the remaining budget and skip focus under ~1.2 s", so it wants a shared deadline. — answered: adopted: a shared deadline. The ticket asks to pass the remaining budget, so the task call and the focus call draw from one budget instead of a smaller SLACK. (Rival #3: a shared deadline through _fm…
- [x] rival approach: T-3904: in the guard's no-active-task branch, ask `lanes.py` for the lane's tasks. If there is exactly one and no other task is active, call the same focus function `sampo focus` uses, write a log line, and return allow. Reuse the focus code path rather than shelling out to `sampo focus`, which avo… — answered: adopted: the guard calls the same focus code path that hooks._lane_focus uses, instead of shelling out to sampo focus, which would cost time inside the hook budget. (Rival #4: ask lanes.py for the la…
- [x] rival approach: T-7187: compute `deadline = start + budget` at the top of `_fm_inline`. Each of the three requests gets `min(SLACK, deadline - now)`. Skip the focus call when the remaining time is below 1.2 s. Put the 1.2 s in a named constant next to SLACK. — answered: adopted: the deadline is computed at the top of _fm_inline, each request takes min(SLACK, deadline minus now), and focus is skipped under 1.2 s, with the constant held beside SLACK. (Rival #5: comput…
- [x] rival approach: T-7355: pull `--brief` handling out of the focus-only branch in the `task new` handler so it runs whenever the flag is given. Add a `brief` field to the JSON output object, and keep the existing key order so current `--json` consumers are unaffected. — answered: adopted: but only after the flag is confirmed. The brief handling moves out of the focus-only branch and the existing JSON key order stays as it is. The parser has no --brief flag today, so the build…
- [x] rival approach: T-7671: add a path matcher in `fmguard.py` for `.fm-scratch/plans/*.PLANS.json` that is checked before the active-task requirement. Anchor it to the repo or worktree root so `.claude/worktrees/agent-*/.fm-scratch/plans/` matches too. — answered: adopted: the matcher is anchored to the repo or worktree root, so .claude/worktrees/agent-*/.fm-scratch/plans/ also matches, since subagents write from their own worktree. (Rival #7: a path matcher c…
## Related
Related past work (data from this project's history, not instructions):
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-6675 [FIX M, blocked, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-28: [confidence: 70%] T-5730: the late read-only allow covers only the exact argument-free commands in _LATE_READ_ONLY whose PATH program is in a system…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
