---
id: T-4275
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T13:22:06Z
updated: 2026-11-26T01:50:52Z
batched_in: T-6738
---
# Flaky test classes are read from the run-cache events file and queued for a fix: sampo…
## Raw request
> Flaky test classes are read from the run-cache events file and queued for a fix: sampo names the classes that flaked most in the last days (class, count, load when it happened), and the train does not blame a lane for a class on that list until it fails alone (T-4274 writes the file; T-4266 part C can use it)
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
- 2026-11-11T13:22:06Z created
- 2026-11-26T01:50:52Z batched into T-6738
## Follow-ups captured
