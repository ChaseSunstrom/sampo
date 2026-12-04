---
id: T-4068
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T10:16:02Z
updated: 2026-11-09T10:16:15Z
---
# Catch it earlier (T-4058): HotPathImports runs on Linux CI, where /proc makes the walk…
## Raw request
> T-4058 (FIX: macOS CI (experimental) red on two classes since at least f3428d8:…) wasn't caught before it shipped: HotPathImports runs on Linux CI, where /proc makes the walk import nothing; only the experimental macOS job had no procfs, and its red was read as noise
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
- 2026-11-09T10:16:02Z created
- 2026-11-09T10:16:15Z dropped: duplicate: T-4058's catch landed with it (test_hooks' no-procfs marker test)
## Follow-ups captured
