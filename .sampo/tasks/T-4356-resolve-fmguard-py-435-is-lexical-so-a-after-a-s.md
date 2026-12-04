---
id: T-4356
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:13:01Z
updated: 2026-12-02T21:46:57Z
done_in: T-6602
---
# - `_resolve` (fmguard.py:435) is lexical, so a `..` after a symlink is misjudged for…
## Raw request
> - `_resolve` (fmguard.py:435) is lexical, so a `..` after a symlink is misjudged for every category, not only "brief"
> (noticed by an agent; research T-4340-review)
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
- 2026-11-11T18:13:01Z created
- 2026-11-26T01:49:27Z batched into T-6602
- 2026-12-02T21:46:57Z done in T-6602 (batch)
## Follow-ups captured
