---
id: T-5786
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T09:08:31Z
updated: 2026-11-26T01:50:01Z
batched_in: T-6646
---
# The user's rule no longer holds: Rename Foreman to Sampo per SAMPO.md: aliases first, then the migration (move w…
## Raw request
> [steer-check 42393eb0@189f8e34c265] fm genesis steer (T-2350): the user's rule `Rename Foreman to Sampo per SAMPO.md: aliases first, then the migration (move w…` has the check `python3 plugin/tests/run.py test_rename_scan`, and at commit 189f8e34c265 it fails: exit 1: FAILED (2 classes: test_rename_scan.RenameScan, test_rename_scan.PluginIds). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-22T09:08:31Z created
- 2026-11-26T01:50:01Z batched into T-6646
## Follow-ups captured
