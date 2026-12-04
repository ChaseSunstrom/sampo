---
id: T-7044
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T01:05:11Z
updated: 2026-11-30T05:35:16Z
asked: derived
inferred_deps: [T-3105, T-3731]
inferred_why: T-3105: named in its request; T-3731: named in its request
done_in: T-8380
---
# Hand closes from an unset smoke target. land.log has 433 'left for a hand close' lines…
## Raw request
> FIX: Hand closes from an unset smoke target. land.log has 433 'left for a hand close' lines whose recorded step evidence is 'sampo smoke' failing with 'nothing to check yet: fm smoke set ...' (this repo has no smoke target), e.g. T-3105, T-3731. A criterion that can never pass here should never reach a brief: brief_ready refuses a step verify of sampo smoke when the project has no smoke target (naming the test to use instead), and the close treats an already-recorded no-target smoke as not applicable with the reason logged, so existing lanes close in the land. DONE-WHEN: a fixture brief with a smoke step and no target is refused at brief time; a fixture lane whose only failing record is a no-target smoke closes in the land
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
- 2026-11-27T01:05:11Z created
- 2026-11-27T18:24:00Z set priority=urgent
- 2026-11-29T23:27:07Z batched into T-8380
- 2026-11-30T05:35:16Z done in T-8380 (batch)
## Follow-ups captured
