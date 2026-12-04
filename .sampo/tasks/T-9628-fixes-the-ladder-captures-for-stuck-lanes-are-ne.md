---
id: T-9628
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T18:28:32Z
updated: 2026-12-03T23:57:21Z
asked: derived
builder_model: haiku
lane_branch: worktree-wf_26d65610-899-108
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-02T05:03:23Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
review_tree: d86a5e3c3703
changes_asked: aeaacea6fef8a5b95
changes_asked_at: 2026-12-02T05:14:23Z
changes_asked_tree: d86a5e3c3703
run_kept: ~/.claude/foreman.lanes/T-9628
resume_model: sonnet
builder: 2026-12-03T06:00:44Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-108
lane_started: 2026-12-03T08:12:48Z
reviewed_tip: 3597b272e4d8cd8e42e21fe11d2935ad2b56c97d
ptier: normal
ptier_why: claimed M; 99 changed lines
accepted_tip: 3597b272e4d8cd8e42e21fe11d2935ad2b56c97d
accepted_at: 1796342241.1
---
# FIXes the ladder captures for stuck lanes are never run: they stay unplanned in the queue, so about 134 lanes stay blocked behind them
## Raw request
> FIXes the ladder captures for stuck lanes are never run: they stay unplanned in the queue, so about 134 lanes stay blocked behind them
## Interpretation
Reading 1 (chosen): the ladder parks a stuck lane and captures a FIX for why it is stuck; that FIX is what unblocks the lane, so the runner must plan and start it before ordinary queue work, otherwise the parked lane (and every task depending on it) waits forever. On 2026-12-01 about 134 lanes sat parked while their captured FIXes stayed unplanned. Reading 2 (ruled out): unpark the lanes by hand each time; it clears today's set but the next ladder park repeats the stall and keeps the lead in the loop.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a ladder-captured FIX for a parked lane is planned and started by the runner ahead of ordinary work — verify with `python3 plugin/tests/run.py test_serve -k LadderCaptureRuns`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the runner's pick order (serve.py) already ranks urgent/express work first; mark a ladder capture (source discovered, names a parked lane in its text or meta) as urgent-for-pick so the runner's planner fills its plan gap first and the builder starts it; likely outcome: ladder FIXes run within one runner cycle and their lanes unpark when they land. 2. Do less: only plan them (no priority); fails if: they still sit behind 100+ ordinary tasks for hours. 3. Fold the fix into the parked lane's own fixer round instead of a separate task; fails if: the cause is outside the lane (a trunk red, a pipeline defect) and the lane's fixer cannot reach it. Choice 1 (80%): one rank rule in the existing pick, no new process. Coordinate with T-9204 (planning workers): keep the edit to the pick/rank function small.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Failing test LadderCaptureRuns in test_serve: a queue with ordinary planned tasks and one unplanned ladder capture naming a parked lane; the runner's next pick plans the capture and starts it first
2. [x] In serve.py's pick/plan order, rank a ladder capture (how the ladder marks it: read lanes.py's park/capture code for its source and meta) ahead of ordinary work and plan it before other plan-gap tasks
## Resume here
<!-- auto -->
- 2026-12-02T05:09:20Z step 1/2: Failing test LadderCaptureRuns in test_serve: a queue with ordinary planned tasks and one unplanned ladder capture naming a parked lane; the runner's next pick plans the capture and starts it first
- git: foreman/T-9628; 2 uncommitted: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k LadderCaptureRuns` → ✗ exit 1 · run.py: no test matches test_serve with -k LadderCaptureRuns [ran] [world c30dcdb9a4] (2026-12-01T18:33:31Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_serve -k LadderCaptureRuns 2>&1 | tail -40` → ✗ exit 1 · Ran 3 tests in 4.8s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 1s; cpu 2.0 s) / FAILED (1 classes: test_serve.LadderCaptureRuns) [ran] [tree 6b5f8802af18] [world c30dcdb9a4] (2026-12-02T05:06:29Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_serve -k LadderCaptureRuns 2>&1 | tail -25` → ✗ exit 1 · Ran 3 tests in 4.9s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 2s; cpu 2.0 s) / FAILED (1 classes: test_serve.LadderCaptureRuns) [ran] [tree 65b0fc5db0ac] [world c30dcdb9a4] (2026-12-02T05:06:47Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_serve -k LadderCaptureRuns 2>&1 | tail -25` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 1s; cpu 2.0 s) / OK [ran] [tree d86a5e3c3703] [world c30dcdb9a4] (2026-12-02T05:06:57Z)
- (step 2) `timeout 500 python3 plugin/tests/run.py test_serve -k LadderCaptureRuns 2>&1 | tail -25` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 1s; cpu 2.0 s) / OK [ran] [tree d86a5e3c3703] [world c30dcdb9a4] (2026-12-02T05:06:57Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k LadderCaptureRuns` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 1s; cpu 2.0 s) / OK [ran] [tree d86a5e3c3703] [world c30dcdb9a4] (2026-12-02T05:10:10Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k LadderCaptureRuns` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 1s; cpu 2.0 s) / OK [ran] [tree d86a5e3c3703] [world c30dcdb9a4] (2026-12-02T05:10:17Z)
- `python3 plugin/tests/run.py test_serve -k LadderCaptureRuns` → ✗ exit 1 · Ran 3 tests in 10.7s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 1s; cpu 7.4 s) / FAILED (1 classes: test_serve.LadderCaptureRuns) (start tree + this task's tests) [ran] [tree d86a5e3c3703] [world c30dcdb9a4] (2026-12-02T05:10:34Z)
- `python3 plugin/tests/run.py test_serve -k LadderCaptureRuns` → exit 0 · Ran 3 tests in 3.1s (1 jobs, 14 at a time; slowest: LadderCaptureRuns 1s; cpu 2.0 s) / OK [ran] [tree d86a5e3c3703] [world c30dcdb9a4] (2026-12-02T05:10:34Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k LadderCaptureRuns` → ✗ exit 1 · run.py: no test matches test_serve with -k LadderCaptureRuns [ran] [world c30dcdb9a4] (2026-12-03T06:00:19Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-108 && nice -n 15 python3 plugin/tests/run.py test_serve -k LadderCaptureRuns 2>&1 | tail -15` → exit 0 · Ran 5 tests in 12.2s (1 jobs, 16 at a time; slowest: LadderCaptureRuns 2s; cpu 7.7 s) / OK [ran] [tree 44e48059242d] [world c30dcdb9a4] (2026-12-03T14:58:54Z)
- (audit intent) `intent: builder self-review at tip 3597b272e4; lead check: trunk merged (edfdf46c83), criterion re-run in the lane` → LadderCaptureRuns: test_serve -k run, 5 tests OK; plan step ranks urgent ladder FIX (trigger lane-stuck, stuck task open) ahead in _next_runnable, incl. fit sort [tree 44e48059242d] (2026-12-03T14:59:35Z)
- (audit adversary) `adversary: builder self-review at tip 3597b272e4; lead check: diff read, no guard/auth/exec code touched` → Read serve.py diff: regex anchored on line, only trigger=lane-stuck captures with open stuck task are planned, muted trigger respected, mutate under project lock with LockTimeout handled; no injection/secret/privacy surface; no secfindings for T-9628 [tree 44e48059242d] (2026-12-03T14:59:35Z)
- (audit edge) `edge: builder self-review at tip 3597b272e4; lead check: criteria re-run in the lane` → edge cases: moot capture (stuck task closed) stays captured, racing planner not double-reported, busy lock skipped to next pick; test_serve -k LadderCaptureRuns 5 OK [tree 44e48059242d] (2026-12-03T14:59:35Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-108 && nice -n 15 python3 plugin/tests/run.py test_serve -k LadderCaptureRuns 2>&1 | tail -15` → exit 0 · Ran 5 tests in 5.9s (1 jobs, 16 at a time; slowest: LadderCaptureRuns 2s; cpu 2.8 s) / OK [ran] [tree 44e48059242d] [world c30dcdb9a4] (2026-12-03T23:37:57Z)
- (audit intent) `builder self-review at tip 3597b272e4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → LadderCaptureRuns 5 tests OK; test_docs test_left_out test_fast_equiv 203 OK in the lane; the diff plans a lane-stuck capture whose stuck task is open and ranks it urgent in the pick, matching the criterion [tree 44e48059242d] (2026-12-03T23:57:12Z)
- (audit adversary) `builder self-review at tip 3597b272e4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read serve.py _plan_ladder_captures and pick change: not a guard file; the capture is selected by trigger meta plus a line-anchored regex on its own raw request, a muted trigger is honored, mutation goes through cli.mutate with a lock-timeout skip; no secrets, exec or injection path [tree 44e48059242d] (2026-12-03T23:57:12Z)
- (audit edge) `builder self-review at tip 3597b272e4; lead check: trunk merged, criteria and repo-shape re-run in the lane` → tests cover a closed stuck task (stays captured), muted trigger, fit-mode ordering, capture filed before the fix; a lock timeout or vanished capture is skipped to the next pick [tree 44e48059242d] (2026-12-03T23:57:13Z)
## Log
- 2026-12-01T18:28:32Z created
- 2026-12-01T18:33:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9628.builder.md
- 2026-12-02T05:03:21Z lane: ~/.claude/foreman.lanes/T-9628 on foreman/T-9628
- 2026-12-02T05:03:23Z focused
- 2026-12-02T05:03:23Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-02T05:03:41Z focused
- 2026-12-02T05:12:37Z docs: none: the runner's pick of ladder captures is internal; no doc describes capture status
- 2026-12-02T05:12:38Z why-not-caught: no test ever filed a ladder capture and asked the picker for it (LadderCaptureRuns now does)
- 2026-12-03T04:43:58Z blocked: T-9628 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T05:54:55Z (?); attempt 2 at 2026-12-02T17:15:47Z (?)
- 2026-12-03T05:58:25Z lane removed: ~/.claude/foreman.lanes/T-9628 (branch foreman/T-9628 kept: not merged)
- 2026-12-03T05:59:00Z unblocked
- 2026-12-03T06:00:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9628.builder.md
- 2026-12-03T08:09:16Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_26d65610-899-108: its start point is now this checkout's (was 0e5f001de); work done in the other is not in this diff
- 2026-12-03T08:09:16Z focused
- 2026-12-03T08:12:08Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- decision 2026-12-01: [confidence: 80%] [revisit: after 2026-12-15] T-9304: a queued task whose own merge is on trunk stays active for a hand close when its lane is remov…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: The runner now plans a FIX the ladder captured for a stuck lane and ranks it urgent at its next pick, so parked lanes no longer wait behind it unplanned (T-9628)
TITLE: Ladder-captured FIXes for parked lanes are planned and run first (T-9628)
LESSON: A capture the queue never reads is a dead letter: a filing path needs a matching pick path, tested end to end.
DOCS: none: runner internals only, no user-facing surface
WHY-NOT-CAUGHT: no test followed a ladder capture through the runner's next pick; test_serve.LadderCaptureRuns now does
