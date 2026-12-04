---
id: T-4846
type: SECURITY
tier: M
status: captured
priority: normal
scope: [plugin/lib/fmguard.py]
depends_on: []
source: followup
created: 2026-11-17T01:27:46Z
updated: 2026-11-26T01:50:00Z
batched_in: T-6645
---
# Guard: a script that writes a file and then runs it (echo … > "$0"; bash "$0", or any…
## Raw request
> guard: a script that writes a file and then runs it (echo … > "$0"; bash "$0", or any target the guard reads as unresolvable) runs text no rule judged; fmguard drops $-targets (fmguard.py ~7219-7223). Applies to typed bash FILE and to evidence --run-file alike: refuse a script whose write target is also a later run target, or judge the written text where it is a literal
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
- 2026-11-17T01:27:46Z created
- 2026-11-26T01:50:00Z batched into T-6645
## Follow-ups captured
