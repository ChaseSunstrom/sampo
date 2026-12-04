---
id: T-7649
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T09:22:50Z
updated: 2026-11-29T23:26:27Z
asked: derived
inferred_deps: [T-7645]
inferred_why: T-7645: same re-verify check, regressed after its failure
group: re-verify failures and their regressions
batched_in: T-8348
---
# Regression: FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_ broke at…
## Raw request
> Regression: FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_ broke at…; the check passed for T-4100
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
- 2026-11-28T09:22:50Z created
- 2026-11-29T23:26:27Z batched into T-8348
## Follow-ups captured
