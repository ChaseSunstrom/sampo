---
id: T-4400
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T21:37:18Z
updated: 2026-11-30T12:20:32Z
done_in: T-6668
---
# FIX: the guard's draft-heredoc exemption does not cover .fm-scratch/, the folder…
## Raw request
> FIX: the guard's draft-heredoc exemption does not cover .fm-scratch/, the folder fm-builder.md sends drafts to: ctx.scratch is the session scratchpad and the temp folders (hooks.py), so cat > .fm-scratch/edits.json with a body naming Sampo's modules is refused as interpreter code (4 of 11 guard blocks in the 2026-11-11 digest). One shared set of sanctioned draft folders, with the project's and the lane's .fm-scratch by realpath, read by every door; test in test_guard_diff FORMS with its refused twin (the draft later run as python). Loosens a guard: the self-change gate decides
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
- 2026-11-11T21:37:18Z created
- 2026-11-26T01:50:15Z batched into T-6668
- 2026-11-30T12:20:32Z done in T-6668 (batch)
## Follow-ups captured
