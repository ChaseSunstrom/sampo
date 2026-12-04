---
id: T-7705
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T14:47:50Z
updated: 2026-11-29T23:27:58Z
asked: derived
inferred_deps: [T-7678]
inferred_why: T-7678: named in its request
group: test-runner guard refusals
batched_in: T-8423
---
# The guard passes a state-name prefix on the test runner (FOREMAN_HOME=PATH python3…
## Raw request
> SECURITY: the guard passes a state-name prefix on the test runner (FOREMAN_HOME=PATH python3 plugin/tests/run.py, test_guard_sampo.py:329-331, predates T-7678): pin that run.py overrides it for every class, or ask when PATH is not a temp folder (T-7678 final lens review, adversary)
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
- 2026-11-28T14:47:50Z created
- 2026-11-29T23:27:58Z batched into T-8423
## Follow-ups captured
