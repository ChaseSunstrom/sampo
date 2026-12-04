---
id: T-9831
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T01:27:00Z
updated: 2026-12-02T01:27:00Z
asked: derived
inferred_deps: [T-9121]
inferred_why: T-9121: named in its request
---
# draft.py writes its own inline orphans_reaped log line, duplicating the ideas and keeper…
## Raw request
> draft.py writes its own inline orphans_reaped log line, duplicating the ideas and keeper loggers (T-9121): one shared helper in killsafe; also map.py json.load(open()) leaks a file handle (ResourceWarning in tests)
> (a follow-up captured on T-9121)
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
- 2026-12-02T01:27:00Z created
## Follow-ups captured
