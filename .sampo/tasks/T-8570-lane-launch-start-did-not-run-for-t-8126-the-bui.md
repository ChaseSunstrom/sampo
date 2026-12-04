---
id: T-8570
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T04:09:50Z
updated: 2026-12-03T18:43:00Z
asked: derived
---
# Lane launch start did not run for T-8126: the builder's first edit was refused with no…
## Raw request
> lane launch start did not run for T-8126: the builder's first edit was refused with no active task in lane until a manual sampo focus
> (a follow-up captured on T-8126)
## Interpretation
Reading 1 (chosen): a builder in a lane worktree whose auto lane start (hooks._lane_start_first, run from SubagentStart and from the first PreToolUse) leaves no active task for the lane, so its first Edit is denied 'no active task in lane' until the builder hand-runs sampo focus (seen on T-8126: Read of the brief, then the Edit refusal, then a 7.6 s manual focus). The fix makes the first edit pass, or refuse with the exact way out, in every start outcome. Reading 2 (ruled out): the 10 s start timeout under load, which T-8120 already handles by detaching the start and refusing calls in flight with a message naming the start; T-8126's builder base already contained T-8120, and its refusal was the plain 'no active task in lane' text, not the in-flight text. Also ruled out: changing the guard to let lane edits through without a task, because the focus is what takes the scope leases and the base check.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose task is open and not active after the start record is written (lane_started set, status planned) gets its first Edit passed after the hook refocuses it, never 'no active task in lane' — verify with `python3 plugin/tests/run.py test_guard.LaneAutoFocus -k first_edit_after_recorded_start`
- [ ] T-8120's detached-start and in-flight refusal behaviour and the existing lane auto-start tests stay green — verify with `python3 plugin/tests/run.py test_guard.LaneAutoFocus test_lane_guard_agent`
## Non-goals
## Approach (options → choice → why)
Option 1: find the silent pass-through in _lane_start_first (it returns empty with no start when the lane holds zero tasks, when the brief is missing, or when lane_started is set but the task is not active) and make a recorded start with a non-active open task refocus the lane's task through the same start child, with a regression test reproducing T-8126's order (SubagentStart, Read, Edit); likely outcome: first edit passes and nothing else changes. Option 2: use-what-exists: send the builder to run sampo focus when refused, by extending the lane refusal text (fmguard 'no active task in lane' already names cd LANE && sampo focus ID); likely outcome: the manual step stays and costs a turn plus 7 s per lane. Option 3: do-less: close as noise because T-8120 landed; fails if the T-8126 evidence (focus at 18:00:11 and a manual one at 18:00:22 on a base that held T-8120) shows the refusal still happens. Option 4: make SubagentStart the only start and drop the PreToolUse retry; fails if the SubagentStart payload cwd is not the lane (its own ASSUMPTION note says unconfirmed), which would leave no start at all. Choice 1 (70%): it removes the manual step at the source, keeps T-8120's detached start, and the test pins the order that failed.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reproduce T-8126's order in a test in test_guard.LaneAutoFocus (SubagentStart, a Read, then an Edit in a lane worktree with one planned task) and in the variant where lane_started is already recorded but the task is not active; read which branch of hooks._lane_start_first returns empty and log the cause in the task; red first (AC 1)  <- CURRENT
2. [ ] Fix hooks._lane_start_first so every outcome ends in an active task or a refusal naming the exact command: refocus when the start is recorded and the one open lane task is not active; keep T-8120's in-flight and retry paths untouched (AC 1)
3. [ ] Run test_guard.LaneAutoFocus, test_lane_guard_agent and test_hooks lane classes green; add a CHANGELOG line (AC 2)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard.LaneAutoFocus -k first_edit_after_recorded_start` → ✗ exit 1 · run.py: no test matches test_guard.LaneAutoFocus with -k first_edit_after_recorded_start [ran] [world c30dcdb9a4] (2026-12-03T18:43:00Z)
## Log
- 2026-11-30T04:09:50Z created
## Follow-ups captured
