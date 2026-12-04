---
id: T-7725
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T17:03:34Z
updated: 2026-11-29T03:12:42Z
asked: derived
inferred_deps: [T-7329]
inferred_why: T-7329: named in its request
group: MASTER.md documents nonexistent sampo run --service
done_in: T-7822
---
# test_selfcheck stop-with-no-work test raises TypeError (unexpected kwarg 'builders' in a…
## Raw request
> test_selfcheck stop-with-no-work test raises TypeError (unexpected kwarg 'builders' in a mock side_effect) and test_docexamples flags MASTER.md:670 'sampo run --service on|off|status' as unknown --service; both fail on 006781747 too
> (a follow-up captured on T-7329)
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
- 2026-11-28T17:03:34Z created
- 2026-11-29T03:12:42Z done in T-7822: the SelfCheck builders kwarg class is T-7822's step
## Follow-ups captured
