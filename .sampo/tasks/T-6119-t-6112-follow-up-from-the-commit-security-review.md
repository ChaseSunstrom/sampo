---
id: T-6119
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:17:26Z
updated: 2026-11-29T23:08:23Z
asked: derived
done_in: T-6670
---
# T-6112 follow-up from the commit security review: workset TEST_FLAG is a generic regex,…
## Raw request
> SECURITY: T-6112 follow-up from the commit security review: workset TEST_FLAG is a generic regex, so glued short options with values pass (pytest -pevil, -c.., -o.., -W.., cargo -Z..); use a per-runner flag allowlist with arity (boolean -q -v -x -s, --lf, --ff, --nocapture, -k/-m with one plain word), reject every other flag and glued value, and never accept a positional path consumed as a flag's value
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
- 2026-11-23T03:17:26Z created
- 2026-11-23T03:17:38Z set tier=S
- 2026-11-26T01:50:16Z batched into T-6670
- 2026-11-29T23:08:23Z done in T-6670 (batch)
## Follow-ups captured
