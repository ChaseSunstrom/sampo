---
id: T-10398
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-03T14:23:08Z
updated: 2026-12-03T14:23:08Z
asked: derived
---
# Lane list misses conflict markers that are not from a conflict state (committed markers,…
## Raw request
> lane list misses conflict markers that are not from a conflict state (committed markers, git stash pop); a SyntaxError in check notes is silent. Lanes.marked_lane only scans when MERGE_HEAD/CHERRY_PICK_HEAD/REBASE_HEAD/rebase-* exists; _check_notes returns {} with no line. Edge found by review of T-8456.
> (a follow-up captured on T-8456)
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
- 2026-12-03T14:23:08Z created
## Follow-ups captured
