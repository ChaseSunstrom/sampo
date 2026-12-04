---
id: T-5905
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:38:09Z
updated: 2026-12-02T05:54:32Z
asked: derived
inferred_deps: [T-5898]
inferred_why: T-5898: named in its request
done_in: T-6828
---
# A lane session's prompt events and steer expansions stay out of the main project's ledger and steer models, like its intake (T-5898)
## Raw request
> A lane session's prompt events and steer expansions stay out of the main project's ledger and steer models, like its intake (T-5898)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a prompt from a session in a lane worktree or a headless pilot run writes no prompt event or steer expansion to the main project — verify with `python3 plugin/tests/run.py test_hooks -k HeadlessNoIntake`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Apply hooks._not_intake to the prompt event log and the steer expansion in user_prompt_submit; extend HeadlessNoIntake  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T17:38:09Z created
- 2026-11-26T01:51:40Z batched into T-6828
- 2026-12-02T05:54:32Z done in T-6828 (batch)
## Follow-ups captured
