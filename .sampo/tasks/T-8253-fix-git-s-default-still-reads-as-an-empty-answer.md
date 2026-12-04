---
id: T-8253
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-29T22:32:35Z
updated: 2026-11-29T23:28:32Z
asked: derived
batched_in: T-8453
---
# FIX: _git's '' default still reads as an empty answer in the other output-deciding gates…
## Raw request
> FIX: _git's '' default still reads as an empty answer in the other output-deciding gates (about 870 callers); T-6079 converted only the CI-pass gate, changed() and landed status. Sweep the gate reads that decide from output to git_checked.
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
- 2026-11-29T22:32:35Z created
- 2026-11-29T23:28:32Z batched into T-8453
## Follow-ups captured
