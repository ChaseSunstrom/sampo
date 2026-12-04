---
id: T-3982
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T18:48:49Z
updated: 2026-11-28T18:44:20Z
done_in: T-6681
---
# FIX: merge train 4 left T-3931 out on a load flake: its gate's fm doctor FAILed 'hook…
## Raw request
> FIX: merge train 4 left T-3931 out on a load flake: its gate's fm doctor FAILed 'hook latency SessionStart p95 186.7ms > 150ms' at load ~30 on 16 cores (doctor's busy check uses the 1-minute load against SLO_LOAD 0.5/CPU, so a momentary dip let it judge), and the blame named MASTER.md; the train gate should treat hook latency as a WARN (never red) or re-measure once on a red, and blame should not pin a timing row on a file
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
- 2026-11-08T18:48:49Z created
- 2026-11-26T01:50:23Z batched into T-6681
- 2026-11-28T18:44:20Z done in T-6681 (batch)
## Follow-ups captured
