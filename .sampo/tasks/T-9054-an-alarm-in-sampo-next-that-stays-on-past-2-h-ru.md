---
id: T-9054
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T20:18:02Z
updated: 2026-11-30T20:18:02Z
asked: derived
inferred_deps: [T-7047]
inferred_why: T-7047: named in its request
---
# An alarm in sampo next that stays on past 2 h runs its remedy or files one FIX task with…
## Raw request
> FIX: an alarm in sampo next that stays on past 2 h runs its remedy or files one FIX task with its numbers, deduped per alarm (T-7047 step 4, left out 2026-11-27). The 'throughput regressed' alarm (builder-done to trunk median 69.37 h) and 'weekly usage on pace to run out' sat for days with no action although T-6859's throughput watchdog is built: exists is not used is not effective. Done when: a fixture alarm held past the threshold files exactly one task (or runs its named remedy), a cleared alarm files nothing, and a test pins both.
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
- 2026-11-30T20:18:02Z created
## Follow-ups captured
