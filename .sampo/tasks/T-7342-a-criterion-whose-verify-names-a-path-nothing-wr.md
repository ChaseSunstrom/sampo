---
id: T-7342
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T12:57:43Z
updated: 2026-11-30T14:09:24Z
asked: derived
done_in: T-8273
---
# A criterion whose verify names a path nothing writes can never close its task, and sampo…
## Raw request
> A criterion whose verify names a path nothing writes can never close its task, and sampo task ac ID edit N --verify refuses the fix once the bad check has evidence, even when the replacement command already ran green under that criterion (T-6036: 'grep -q T-6036 .sampo/decisions.md', a stale sync copy last written 11-06; Decisions land in state/projects/<p>/decisions.md). Fix the class: plan-time lint of verify paths (refuse a verify reading a file that does not exist and is not produced by the task's steps), and let an edit swap in a check that already ran green under the criterion
> (a follow-up captured on T-2886)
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
- 2026-11-27T12:57:43Z created
- 2026-11-29T23:25:00Z batched into T-8273
- 2026-11-30T14:09:24Z done in T-8273 (batch)
## Follow-ups captured
