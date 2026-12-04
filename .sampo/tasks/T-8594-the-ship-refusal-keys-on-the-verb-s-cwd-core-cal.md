---
id: T-8594
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T05:32:04Z
updated: 2026-11-30T05:32:04Z
asked: derived
inferred_deps: [T-8319]
inferred_why: T-8319: named in its request
---
# The ship refusal keys on the verb's cwd (core.caller_is_lane reads os.getcwd): a builder…
## Raw request
> SECURITY: the ship refusal keys on the verb's cwd (core.caller_is_lane reads os.getcwd): a builder running cd <main checkout> && sampo ship is not refused; key it on the hook's cwd or agent (release.py:2171; same pattern lanes.py:2881, recover.py:920) (found by T-8319 review)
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
- 2026-11-30T05:32:04Z created
## Follow-ups captured
