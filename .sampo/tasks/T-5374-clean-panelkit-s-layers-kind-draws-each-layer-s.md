---
id: T-5374
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T14:47:52Z
updated: 2026-11-28T01:20:48Z
done_in: T-6748
---
# CLEAN: panelkit's layers kind draws each layer's top face twice:…
## Raw request
> CLEAN: panelkit's layers kind draws each layer's top face twice: plugin/cards/_lib/panelkit.py ~1436 has the same path(...) call repeated on one line, so the face's .3 fill renders at about .51 and the SVG carries a duplicate element per layer; drop the copy and check the layers render still reads (noticed by the T-3737 builder)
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
- 2026-11-19T14:47:52Z created
- 2026-11-26T01:50:57Z batched into T-6748
- 2026-11-28T01:20:48Z done in T-6748 (batch)
## Follow-ups captured
