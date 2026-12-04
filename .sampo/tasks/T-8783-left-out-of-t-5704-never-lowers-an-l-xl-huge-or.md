---
id: T-8783
type: FEATURE
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T10:33:09Z
updated: 2026-12-03T18:01:29Z
asked: derived
carried_from: T-5704
carried_line: never lowers an l, xl, huge or giant claim, a security task, or any change that c.sensitive (core.py:9296) names (guard, hooks, auth, secrets, manifests, ci, exec): those keep today's full flow, adversary lens included.
---
# Left out of T-5704: Never lowers an L, XL, HUGE or GIANT claim, a SECURITY task, or any…
## Raw request
> Left out of T-5704 (Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely…): Never lowers an L, XL, HUGE or GIANT claim, a SECURITY task, or any change that c.sensitive (core.py:9296) names (guard, hooks, auth, secrets, manifests, CI, exec): those keep today's full flow, adversary lens included.
> 
> The request asked for this: "normal = today's M flow, rival only under 60% confidence;"
> The plan put it under Non-goals, so T-5704 closed without it. Build it, or drop it on purpose.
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
- 2026-11-30T10:33:09Z created
- 2026-12-03T18:01:29Z dropped: done on trunk: core.py process_tier (12386) floors risky for claimed L+, SECURITY and any sensitive() hit; covered by test_ptier_score.py:126; T-5704 done
## Follow-ups captured
