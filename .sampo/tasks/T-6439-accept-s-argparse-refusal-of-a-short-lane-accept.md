---
id: T-6439
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T16:03:48Z
updated: 2026-12-02T02:37:22Z
asked: derived
inferred_deps: [T-6416]
inferred_why: T-6416: same mistyped --audit refusal, argparse path
done_in: T-6705
---
# Accept's argparse refusal of a short lane accept --audit (e.g. --audit intent HOW with…
## Raw request
> accept's argparse refusal of a short lane accept --audit (e.g. --audit intent HOW with no RESULT) exits in _Parser.error before accept runs, so it logs no gate_refused event; log it there for lane accept, or make --audit take nargs='+' so _audit_rows refuses it (found in T-5716 review)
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
- 2026-11-25T16:03:48Z created
- 2026-11-26T01:50:35Z batched into T-6705
- 2026-12-02T02:37:22Z done in T-6705 (batch)
## Follow-ups captured
