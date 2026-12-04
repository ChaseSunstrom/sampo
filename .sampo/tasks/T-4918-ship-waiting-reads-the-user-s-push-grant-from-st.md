---
id: T-4918
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T18:44:17Z
updated: 2026-12-02T23:22:06Z
inferred_deps: [T-4845]
inferred_why: T-4845: named in its request
done_in: T-6590
---
# ship_waiting reads the user's push grant from steer rule text with regexes…
## Raw request
> ship_waiting reads the user's push grant from steer rule text with regexes (core.PUSH_GRANT / NO_PUSH): word lists reading meaning, which the user ruled out; 'Push to main is forbidden' reads as a grant. Judge the grant with a model once per new steer row (cached by its stamp), or make the grant an explicit field the user's quote must carry (T-4845 follow-up)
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
- 2026-11-17T18:44:17Z created
- 2026-11-26T01:49:20Z batched into T-6590
- 2026-12-02T23:22:06Z done in T-6590 (batch)
## Follow-ups captured
