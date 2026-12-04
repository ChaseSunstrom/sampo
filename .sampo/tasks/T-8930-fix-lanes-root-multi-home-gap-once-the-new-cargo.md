---
id: T-8930
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-30T17:05:10Z
updated: 2026-11-30T17:05:10Z
asked: derived
inferred_deps: [T-6710]
inferred_why: T-6710: named in its request
---
# FIX: _lanes_root multi-home gap: once the new cargo-lanes home has a folder for a slug,…
## Raw request
> FIX: _lanes_root multi-home gap: once the new cargo-lanes home has a folder for a slug, the old state/cache/cargo-lanes folder is never pruned and is counted in no tidy row (reviewer HIGH, T-6710 savepoint 060b6953da). Fix: prune or count the retired home in tidy, with a test.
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
- 2026-11-30T17:05:10Z created
## Follow-ups captured
