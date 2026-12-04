---
id: T-6016
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T22:30:11Z
updated: 2026-11-26T01:51:30Z
asked: derived
inferred_deps: [T-4880, T-5965]
inferred_why: T-4880: named in its request; T-5965: named in its request
batched_in: T-6810
---
# PERF: agent definition changes (fm-builder.md, fm-reviewer.md) reach only sessions…
## Raw request
> PERF: agent definition changes (fm-builder.md, fm-reviewer.md) reach only sessions started after them — T-5963/T-5965's builder cuts did nothing for the running lead's builders; detect a changed agents/*.md against the running session's start and restart the lead at its next idle (session_refresh), saying so in the status line
> (a follow-up captured on T-4880)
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
- 2026-11-22T22:30:11Z created
- 2026-11-26T01:51:30Z batched into T-6810
## Follow-ups captured
