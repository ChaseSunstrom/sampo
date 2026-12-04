---
id: T-7332
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T12:31:35Z
updated: 2026-11-29T23:27:44Z
asked: derived
inferred_deps: [T-7051]
inferred_why: T-7051: named in its request
batched_in: T-8411
---
# Run and serve unit text: foreman_home() reaches the '# foreman-home:' line without the…
## Raw request
> run and serve unit text: foreman_home() reaches the '# foreman-home:' line without the control-character refusal FOREMAN_HOME gets, so a newline in HOME injects a unit directive (serve.py:343,355; also serve.py:66) (found in T-7051 audit)
> (a follow-up captured on T-7190)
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
- 2026-11-27T12:31:35Z created
- 2026-11-29T23:27:44Z batched into T-8411
## Follow-ups captured
