---
id: T-9081
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T21:32:46Z
updated: 2026-11-30T21:32:46Z
asked: derived
inferred_deps: [T-8359]
inferred_why: T-8359: named in its request
---
# Fmguard _state_a (_STATE_CODE_A finditer) takes >20 s on a Bash command of '$(x/'…
## Raw request
> PERF: fmguard _state_a (_STATE_CODE_A finditer) takes >20 s on a Bash command of '$(x/' repeated 20000 times (80 KB): state_env_run -> _state_walk -> _state_read -> _state_flat -> _state_code -> _state_a stalls the guard on every Bash call; pre-existing on trunk (code from T-5547), found in T-8359 round 3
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
- 2026-11-30T21:32:46Z created
## Follow-ups captured
