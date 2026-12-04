---
id: T-7123
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_speed.py]
depends_on: []
source: discovered
created: 2026-11-27T04:24:25Z
updated: 2026-11-30T06:05:23Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_lanepilot.py, python3 -m pytest -q plugin/tests/test_speed.py]
batched_in: T-8389
---
# FIX: a refused accept reads as a review failure: the pilot hands back passed lenses as stuck, the speed refusal names an impossible --audit speed remedy, the speed check is per file not per call path, and lane recover --dry is destructive
## Raw request
> FIX: a refused accept reads as a review failure: the pilot hands back passed lenses as stuck, the speed refusal names an impossible --audit speed remedy, the speed check is per file not per call path, and lane recover --dry is destructive
## Interpretation
Reading 1: fix all four defects in the brief, each with its own red test: the accept hand-back, the speed remedy text, the per-function speed check, and the dry-run purity of lane recover. Reading 2: fix only the hand-back defect now and defer the other three to follow-ups. Reading 1 holds, because each of the four is a checkbox in this task with its own verify command.
## Assumptions (confidence)
## Acceptance criteria
- [ ] after sampo lane accept refuses at a tip whose review lenses all passed, the pilot hand-back names the refused line as the reason, names no passed lens as stuck, and sends the refusal to the fix round as a finding — verify with `python3 plugin/tests/run.py test_lanepilot -k AcceptRefusedHandBack`
- [ ] the accept speed refusal names a remedy that runs: never --audit speed, which accept rejects as an unknown lens — verify with `python3 plugin/tests/run.py test_lanes -k SpeedRemedyRuns`
- [ ] a child process added in a hook-reached module inside a function no hook entry calls (only a CLI verb) does not block accept; one a hook entry reaches still does — verify with `python3 plugin/tests/run.py test_lanes -k SpeedReachPerFunction`
- [ ] sampo lane recover ID --dry writes nothing: worktree, status, builder brief and builder fields stay as they were; recover never records the calling session pid as the builder — verify with `python3 plugin/tests/run.py test_recover -k RecoverDryPure`
## Non-goals
## Approach (options → choice → why)
1. use what exists: change the accept-refusal branch in lanepilot.py to reuse its existing finding and fix-round path, so the refused line becomes the why and no passed lens is named. fails if: the fix-round path expects a lens name and receives none. 2. do less: fix only the hand-back text and the speed remedy string. likely outcome: the per-function speed check and recover --dry stay wrong, so two criteria fail. 3. rewrite speed_blocks as a full call-graph analysis. fails if: the reachability analysis is slow enough to change accept timing. Choice 1 (60%): reusing the existing fix-round path is the smallest change that meets the hand-back criterion; the other three fixes are scoped to their own functions and need no new analysis.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first: test_lanepilot -k AcceptRefusedHandBack, test_lanes -k SpeedRemedyRuns and SpeedReachPerFunction, test_recover -k RecoverDryPure  <- CURRENT
2. [ ] lanepilot.py: after _accept_busy refuses, take the refused line as why, hand back no passed lens, route the refusal to the fix round
3. [ ] lanes.py speed_blocks: reach per enclosing function, remedy text names a runnable path
4. [ ] lane recover --dry: print the plan only; builder_proc is the launched builder pid, never the caller
5. [ ] docs: MASTER.md line, CHANGELOG
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T04:24:25Z created
- 2026-11-27T14:13:43Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:13:51Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_speed.py
- 2026-11-29T23:27:18Z batched into T-8389
- 2026-11-30T06:05:23Z data: passed but not landed: USD 42.40 over 97 review runs (mine 2026-11-30)
## Follow-ups captured
