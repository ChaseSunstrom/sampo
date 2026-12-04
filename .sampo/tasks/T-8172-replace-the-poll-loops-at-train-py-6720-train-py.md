---
id: T-8172
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T18:56:32Z
updated: 2026-11-29T23:28:34Z
asked: verbatim
batched_in: T-8455
---
# Replace the poll loops at train.py:6720, train.py:4948 and lanes.py:10392 with event…
## Raw request
> PERF: replace the poll loops at train.py:6720, train.py:4948 and lanes.py:10392 with event wakeups (a fifo or inotify on the state file), keeping a long fallback timeout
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
- 2026-11-29T18:56:32Z created
- 2026-11-29T23:28:34Z batched into T-8455
## Follow-ups captured
