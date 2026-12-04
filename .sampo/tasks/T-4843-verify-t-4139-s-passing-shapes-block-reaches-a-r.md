---
id: T-4843
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/hooks.py]
depends_on: []
source: followup
created: 2026-11-17T01:22:34Z
updated: 2026-11-26T01:51:06Z
batched_in: T-6765
---
# Verify T-4139's passing-shapes block reaches a real worktree builder: after T-4139…
## Raw request
> verify T-4139's passing-shapes block reaches a real worktree builder: after T-4139 lands, the next isolation-worktree fm-builder's transcript carries the PASSING_SHAPES text in its SubagentStart context; if not, the SubagentStart payload's cwd is the parent's and _worktree_agent must identify the worktree another way (agent_id plus the lane's builder record)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-17T01:22:34Z created
- 2026-11-26T01:51:06Z batched into T-6765
## Follow-ups captured
- [ ] FIX: FIX: T-4218 review (MEDIUM): The skip uses sd['active'], which is lane-wide (the code comment and test_applied_the_skip_is_lane_wide say so): a session with no task of its own has its steer skipped because another session has an active tas… (f-a93230c4 followup) — whole text: audits/T-4843.finding-a93230c4.md
- [ ] FIX: FIX: T-4218 review (MEDIUM): the concern steer skip uses sd['active'], which is lane-wide, so a session with no task of its own has its steer skipped because another session has an active task (hooks.py ~6410). Fix: read the session's own … (f-7743acb2 followup) — whole text: audits/T-4843.finding-7743acb2.md
- [ ] FIX: test_outline_first reused cached green results after hooks.py's Read branch of _pre_tool_use changed (T-5597 builder): check the test cache's dependency key catches a change to a function the class exercises, or a cached green can hide a r… (f-a9ad26f7 discovered) — whole text: audits/T-4843.finding-a9ad26f7.md
- [ ] FIX: Affected selection misses test_context_tax: a change to anything SessionStart/UserPromptSubmit/PreToolUse inject (macros.py start_line, hooks.py notes) never selects it, so T-3923's WIP landed with it red and T-5819 had to fix it. Link the… (f-d5755cd4 discovered) — whole text: audits/T-4843.finding-d5755cd4.md
- [ ] FIX: A lane that edits fmguard.py or hooks.py runs test_core.LazyPatterns and test_bench_hooks.HotPathImports in its affected set: both went red on trunk because no lane touching the hook modules ran them (T-5888) (f-8bc461f6 discovered)
