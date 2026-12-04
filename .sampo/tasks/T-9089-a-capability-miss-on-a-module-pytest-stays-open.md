---
id: T-9089
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T21:51:51Z
updated: 2026-11-30T21:51:51Z
asked: derived
inferred_deps: [T-6849]
inferred_why: T-6849: named in its request
---
# A capability miss on a module (pytest) stays open once the module is found and run…
## Raw request
> FIX: a capability miss on a module (pytest) stays open once the module is found and run (PYTHONPATH to the uv tool), when the keyed command exits 1 only on trunk reds another task owns (T-6849: 664 passed, 2 fail in test_guard PluginChanges/DataPythonAfter, owned by T-8892); the only exit is a block, so a finished lane can't land. Resolve on the tool running (collected, ran tests), or key on the tool, not the whole command's exit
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
- 2026-11-30T21:51:51Z created
## Follow-ups captured
