---
id: T-6466
type: RESEARCH
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:32:34Z
updated: 2026-11-30T06:40:56Z
asked: derived
batched_in: T-6715
---
# Sampo cost --by-effort confounds effort with difficulty (S→low, M→medium, failed…
## Raw request
> RESEARCH: sampo cost --by-effort confounds effort with difficulty (S→low, M→medium, failed review→high), so it can't say whether low effort is better; run a controlled split (same class, alternate low/medium) and compare first-pass and dollars per landed lane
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
- 2026-11-25T17:32:34Z created
- 2026-11-26T01:50:40Z batched into T-6715
- 2026-11-30T06:40:56Z data: effort vs first pass is confounded by class: low 85% (18 launched, 14 landed), medium 54% (32/15), high 0% (6/2); T-8664 (in T-8673) picks effort per tier and class from this and records it on every launch (brainstorm T-8623)
## Follow-ups captured
