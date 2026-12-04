---
id: T-7669
type: CLEAN
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T10:34:48Z
updated: 2026-11-30T03:08:41Z
asked: derived
done_in: T-8293
---
# CLEAN: audit prep diffs round-2 lanes against the stale local main ref (35e88800…)…
## Raw request
> CLEAN: audit prep diffs round-2 lanes against the stale local main ref (35e88800…) instead of the trunk foreman/build: the pre-audit warnings list 8,738 files and 'test file deleted' noise; diff against the trunk the lane merges into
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
- 2026-11-28T10:34:48Z created
- 2026-11-28T10:38:51Z correction: the audit/scope base 35e88800… is a tree object, not a commit (git rejects it as a revision); the scope check then lists ~94 untouched files as 'edited outside scope' and refuses task finish
- 2026-11-29T23:25:23Z batched into T-8293
- 2026-11-30T03:08:41Z done in T-8293 (batch)
## Follow-ups captured
