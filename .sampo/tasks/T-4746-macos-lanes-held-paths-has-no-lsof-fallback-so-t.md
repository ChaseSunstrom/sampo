---
id: T-4746
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T20:07:22Z
updated: 2026-12-03T08:15:42Z
---
# MacOS: lanes._held_paths has no lsof fallback, so the cargo cache prune cannot tell a…
## Raw request
> macOS: lanes._held_paths has no lsof fallback, so the cargo cache prune cannot tell a held entry there (noticed in T-4741)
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
- 2026-11-15T20:07:22Z created
- 2026-12-03T08:15:42Z dropped: done on trunk: lanes.py:12601 _held_paths falls back to _lsof_paths([], full=True) when /proc is absent (macOS), None when unreadable (T-4764)
## Follow-ups captured
