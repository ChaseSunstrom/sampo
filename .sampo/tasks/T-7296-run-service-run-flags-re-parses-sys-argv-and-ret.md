---
id: T-7296
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:25:01Z
updated: 2026-11-29T23:27:44Z
asked: derived
inferred_deps: [T-7051]
inferred_why: T-7051: named in its request
batched_in: T-8411
---
# Run --service _run_flags re-parses sys.argv and returns [] silently with no verb: build…
## Raw request
> FIX: run --service _run_flags re-parses sys.argv and returns [] silently with no verb: build the unit flags from the parsed args and refuse when the verb is missing (serve.py:380-396) (found in T-7051 audit)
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
- 2026-11-27T10:25:01Z created
- 2026-11-29T23:27:44Z batched into T-8411
## Follow-ups captured
