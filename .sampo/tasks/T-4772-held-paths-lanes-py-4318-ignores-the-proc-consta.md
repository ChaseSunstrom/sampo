---
id: T-4772
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T01:41:42Z
updated: 2026-11-30T02:10:32Z
done_in: T-6601
---
# _held_paths` (lanes.py:4318) ignores the `PROC` constant at line 113 and duplicates the…
## Raw request
> _held_paths` (lanes.py:4318) ignores the `PROC` constant at line 113 and duplicates the `/proc` logic that `_busy_dirs` already handles for macOS. A single shared helper would fix both
> (noticed by an agent; research T-4764-review)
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
- 2026-11-16T01:41:42Z created
- 2026-11-26T01:49:26Z batched into T-6601
- 2026-11-30T02:10:32Z done in T-6601 (batch)
## Follow-ups captured
