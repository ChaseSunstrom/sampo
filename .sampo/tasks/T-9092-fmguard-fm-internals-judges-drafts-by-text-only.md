---
id: T-9092
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T21:53:27Z
updated: 2026-11-30T21:53:27Z
asked: derived
inferred_deps: [T-6668]
inferred_why: T-6668: named in its request
---
# Fmguard _FM_INTERNALS judges drafts by text only:…
## Raw request
> SECURITY: fmguard _FM_INTERNALS judges drafts by text only: importlib.import_module('samp'+'o.core'), '\x73ampo', __import__('fm'+'x') in a .fm-scratch draft pass (used at 7 sites incl. _draft_is_sampo); refuse a draft whose import_module/__import__/exec name is not a literal (T-6668 review round 2)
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
- 2026-11-30T21:53:27Z created
## Follow-ups captured
