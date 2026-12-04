---
id: T-10253
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T23:06:33Z
updated: 2026-12-02T23:06:33Z
asked: derived
inferred_deps: [T-6625]
inferred_why: T-6625: named in its request
---
# FIX: Guard: the refusal for cd $X && python3 -c 'import yaml' says 'which the run folder…
## Raw request
> FIX: Guard: the refusal for cd $X && python3 -c 'import yaml' says 'which the run folder holds' when the folder is unknown; separate message (T-6625 audit, edge; test at test_guard_exec_vectors.py:2042)
> (a follow-up captured on T-6762)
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
- 2026-12-02T23:06:33Z created
## Follow-ups captured
