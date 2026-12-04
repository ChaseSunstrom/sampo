---
id: T-8178
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T18:56:33Z
updated: 2026-11-29T23:28:34Z
asked: verbatim
batched_in: T-8455
---
# Index find_brief by task id (core.py:6327 and core.py:10010) instead of scanning the…
## Raw request
> PERF: index find_brief by task id (core.py:6327 and core.py:10010) instead of scanning the briefs folder on each call; NUMBERS before and after
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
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
- 2026-11-29T18:56:33Z created
- 2026-11-29T23:28:34Z batched into T-8455
## Follow-ups captured
