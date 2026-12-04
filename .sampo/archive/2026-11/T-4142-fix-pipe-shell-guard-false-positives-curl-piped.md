---
id: T-4142
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T04:53:35Z
updated: 2026-11-16T01:26:18Z
group: guard false positives
done_in: T-4154
---
# FIX: pipe-shell guard false positives: curl piped to python json.load blocked because of…
## Raw request
> FIX: pipe-shell guard false positives: curl piped to python json.load blocked because of an earlier fm task show | head; fm task set --text blocked as 'bash -c runs a downloaded script' (36 blocks) CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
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
- 2026-11-11T04:53:35Z created
- 2026-11-11T05:00:55Z batched into T-4154
- 2026-11-16T01:26:18Z done in T-4154 (batch)
## Follow-ups captured
