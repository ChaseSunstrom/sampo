---
id: T-7385
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-11-27T14:57:10Z
updated: 2026-12-02T00:49:21Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_hooks.py -q, python3 -m pytest plugin/tests/test_lanepilot_fix.py -q]
done_in: T-7466
---
# A pilot fix round in a lane with no focused task can't edit (hooks refuse: no brief), so the round ends with no commit (seen on T-3935)
## Raw request
> A pilot fix round in a lane with no focused task can't edit (hooks refuse: no brief), so the round ends with no commit (seen on T-3935)
## Interpretation
Reading 1: when the pilot starts a fix round in a lane with no focused task, it focuses the lane's task before the builder edits, so the hooks accept the edits. Reading 2: the pilot leaves focus alone and reports that the round cannot edit. Reading 1 holds: the task title says the round ends with no commit because hooks refuse edits without a brief, so focus is the missing step.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fix round started by the pilot focuses the lane's task before the builder edits — verify with `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the same focus call the builder uses for a normal task, invoked at fix-round start; fails if: focus refuses to focus a task in a lane that has no brief. 2. do less: document the hook refusal and ask the user to focus the task by hand; likely outcome: fix rounds in unfocused lanes still end with no commit. 3. generate a brief from the finding before focusing; fails if: brief generation needs a human-written spec the pilot does not have. Choice 1 (70%): the focus call already exists and is what normal builds use, so only the call site moves, while option 3 adds a new spec dependency.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red test: fix round in an unfocused lane can edit  <- CURRENT
2. [ ] focus the task at fix-round start
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T14:57:10Z created
- 2026-11-27T15:26:17Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T15:26:25Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot_fix.py
- 2026-11-27T20:50:21Z batched into T-7466
- 2026-11-28T03:47:52Z set priority=urgent
- 2026-12-02T00:49:21Z done in T-7466 (batch)
## Follow-ups captured
