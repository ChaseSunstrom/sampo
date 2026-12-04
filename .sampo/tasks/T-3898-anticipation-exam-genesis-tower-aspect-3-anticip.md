---
id: T-3898
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: genesis
created: 2026-11-08T07:36:14Z
updated: 2026-11-26T01:50:29Z
batched_in: T-6694
---
# Anticipation exam (Genesis tower aspect-3-anticipation, gen 1, Mission 1): add steer,…
## Raw request
> FEATURE: Anticipation exam (Genesis tower aspect-3-anticipation, gen 1, Mission 1): add steer, ahead, machine and carry exam kinds plus child-authored forecast and breakage scenarios, graded by consequence and lead time against persistence and churn x FIX-history baselines
> CONTEXT: Grounding: the exam's forecast and breakage kinds are solved 9 of 9 by the zero-model finder on self-authored templates (sampo exam gen --author self), no child-authored #3 scenario exists, and no kind grades a foreseen steer, a draft made ahead, a machine failure or a correction carried to another project. Outcome measure, named before filing: share of new-kind scenarios the zero-model floor passes (target below the skill arm, margin reported) and median lead time versus the naive baseline. Reuse fmforesight, the T-2409 forecast/breakage kinds, T-2505 sealed futures, the T-2912 local arm. Held-out scenarios are never read by this work.
> MUST: sampo exam gen --author child yields at least 9 scenarios per kind (forecast, breakage, steer, ahead, machine, carry) in at least 4 languages, and at least half of forecast scenarios have an answer that is not the newest same-type request's paths
> MUST: every prediction carries a resolver and a probe command; one without is rejected by grammar, not scored; false alarms priced by what the user pays; a calibration table is reported
> MUST: the zero-model finder is kept as a labelled floor, never the score that grades done; persistence and churn x FIX baselines reported with margin
> NEVER: touch held-out scenarios or let tower-writable depth/policy files reach the grader; protected-core edits go as a candidate queued with sampo ask ID core
> DONE-WHEN: sampo exam run --kind steer|ahead|machine|carry|forecast|breakage shows the floor below the skill arm on the new kinds; sampo exam report shows baselines, lead time and calibration; unit tests for the grammar pass; sampo genesis check passes; MASTER.md, CHANGELOG, a site page and a Board scorecard exist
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
- 2026-11-08T07:36:14Z created
- 2026-11-26T01:50:29Z batched into T-6694
## Follow-ups captured
