---
id: T-9212
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T03:52:47Z
updated: 2026-12-01T03:52:47Z
asked: derived
inferred_deps: [T-8456]
inferred_why: T-8456: named in its request
---
# FIX: lane list misses conflict markers that are not from a conflict state (committed…
## Raw request
> FIX: lane list misses conflict markers that are not from a conflict state (committed markers, git stash pop); a SyntaxError in check notes is silent. Lanes.marked_lane only scans when MERGE_HEAD/CHERRY_PICK_HEAD/REBASE_HEAD/rebase-* exists; _check_notes returns {} with no line. Edge found by review of T-8456.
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
- 2026-12-01T03:52:47Z created
## Follow-ups captured
