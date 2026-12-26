---
id: T-6196
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T05:45:28Z
updated: 2026-11-27T21:24:44Z
asked: derived
---
# A ship reruns the whole suite after every land while trunk is known red (22:50 and 23:45 both refused on the same classes, about 15 min of full-suite CPU each at load 40): wait for a landed commit that touches a red class's files or its open baseline task
## Raw request
> A ship reruns the whole suite after every land while trunk is known red (22:50 and 23:45 both refused on the same classes, about 15 min of full-suite CPU each at load 40): wait for a landed commit that touches a red class's files or its open baseline task
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] with an open baseline-red task whose failing classes are recorded, a ship request runs only those classes first (minutes, not the suite) and refuses at once if any is still red; the full suite runs only when they all pass — verify with `python3 plugin/tests/run.py test_train -k ShipRedFirst`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: ShipRedFirst red on trunk; train._ship runs the recorded red classes before the full suite and refuses on the first red; NUMBERS: wall and CPU of a refused ship before and after  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:45:28Z created
## Follow-ups captured
