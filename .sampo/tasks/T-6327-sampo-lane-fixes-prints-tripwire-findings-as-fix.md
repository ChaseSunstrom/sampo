---
id: T-6327
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T08:41:40Z
updated: 2026-11-29T05:04:59Z
asked: derived
done_in: T-6332
---
# sampo lane fixes prints tripwire findings as '- ? ? (?):': fixes_for reads file/text, tripwire rows carry the text in flag
## Raw request
> sampo lane fixes prints tripwire findings as '- ? ? (?):': fixes_for reads file/text, tripwire rows carry the text in flag
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a tripwire finding (kind tripwire, text in flag) prints its flag text and kind in sampo lane fixes — verify with `python3 plugin/tests/run.py test_lanes -k FixesTripwire`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: FixesTripwire red on trunk  <- CURRENT
2. [ ] fixes() prints d.get('text') or d.get('flag'), lens or kind
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:41:40Z created
- 2026-11-25T08:44:48Z batched into T-6332
- 2026-11-29T05:04:59Z done in T-6332 (batch)
## Follow-ups captured
