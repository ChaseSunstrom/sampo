---
id: T-7648
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T09:17:46Z
updated: 2026-11-30T21:23:42Z
asked: derived
inferred_deps: [T-7644]
inferred_why: T-7644: same re-verify check, regressed after its failure
group: re-verify failures and their regressions
batched_in: T-8348
---
# Regression: FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run broke at…
## Raw request
> Regression: FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run broke at…; the check passed for T-2886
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
- 2026-11-28T09:17:46Z created
- 2026-11-29T23:26:27Z batched into T-8348
- 2026-11-30T21:23:42Z unbatched from T-8348: trunk-wide wall-time check, not a lane-fixable defect (see decision)
## Follow-ups captured
