---
id: T-7655
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T10:10:37Z
updated: 2026-11-29T23:26:58Z
asked: derived
inferred_deps: [T-5584]
inferred_why: T-5584: named in its request
batched_in: T-8373
---
# FIX: the claude -p start scan (T-5584 test) misses a starred argv: pilotsig.py:1076…
## Raw request
> FIX: the claude -p start scan (T-5584 test) misses a starred argv: pilotsig.py:1076 builds [*claude_cmd(), "-p", ...] and no test sees it; extend claude_p_argv to any list holding a "-p" literal beside a starred element
> (a follow-up captured on T-6188)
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
- 2026-11-28T10:10:37Z created
- 2026-11-29T23:26:58Z batched into T-8373
## Follow-ups captured
