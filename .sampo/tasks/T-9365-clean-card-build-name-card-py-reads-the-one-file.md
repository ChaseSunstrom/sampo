---
id: T-9365
type: CLEAN
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/callcards.py]
depends_on: []
source: discovered
created: 2026-12-01T10:01:50Z
updated: 2026-12-01T10:01:50Z
asked: derived
inferred_deps: [T-6817]
inferred_why: T-6817: named in its request
---
# CLEAN: card build NAME.card.py reads the one file with no size cap and no symlink or…
## Raw request
> CLEAN: card build NAME.card.py reads the one file with no size cap and no symlink or device check (callcards.py build, T-6817 review); cap it and refuse non-regular files like scanlocal does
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
- 2026-12-01T10:01:50Z created
## Follow-ups captured
