---
id: T-8631
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:01:25Z
updated: 2026-11-30T06:01:25Z
asked: derived
inferred_deps: [T-8339]
inferred_why: T-8339: named in its request
---
# core.trim_gate runs its rmtree before the command's timeout, and its except Exception:…
## Raw request
> FIX: core.trim_gate runs its rmtree before the command's timeout, and its except Exception: return is silent: a failed trim leaves no trace (T-8339 review)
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
- 2026-11-30T06:01:25Z created
## Follow-ups captured
