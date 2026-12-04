---
id: T-9802
type: SECURITY
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:42:58Z
updated: 2026-12-02T00:42:58Z
asked: derived
inferred_deps: [T-7914]
inferred_why: T-7914: named in its request
---
# SECURITY: _is_sampo misses a non-Sampo -m module when a Sampo script follows it, e.g.…
## Raw request
> SECURITY: _is_sampo misses a non-Sampo -m module when a Sampo script follows it, e.g. FOREMAN_HOME=/x python3 -m pdb /abs/plugin/bin/sampo status does not ask (review lead on T-7914; fmguard.py:8428-8438)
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
- 2026-12-02T00:42:58Z created
## Follow-ups captured
