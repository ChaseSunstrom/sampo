---
id: T-7330
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T12:25:25Z
updated: 2026-12-01T17:13:27Z
asked: derived
inferred_deps: [T-3516]
inferred_why: T-3516: named in its request
---
# docs/map shards still cite the old fm* shim names inline (about 400 lines in…
## Raw request
> CLEAN: docs/map shards still cite the old fm* shim names inline (about 400 lines in files-lib-*, ops-*, guide-1, files-1; MASTER's plugin/lib section is done under T-3516)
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
- 2026-11-27T12:25:25Z created
- 2026-12-01T17:13:27Z scope: also MASTER.md's own section 9 (Operations), about 100 inline fm* names, and the fmX bullet keys in files-lib-4..8 (T-3516 review, intent + tripwire findings)
## Follow-ups captured
