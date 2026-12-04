---
id: T-8772
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T10:17:02Z
updated: 2026-12-03T17:55:38Z
asked: derived
---
# TEST: no test checks the red-run cap's per-file scaling (two changed files, five-file…
## Raw request
> TEST: no test checks the red-run cap's per-file scaling (two changed files, five-file full-timeout cutoff, zero files) in test_prove.py HangingRedRun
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
- 2026-11-30T10:17:02Z created
- 2026-12-03T17:55:38Z dropped: stale: the per-file red-cap scaling no longer exists; T-6822 made one cap for the whole red run (cli.py PROVE_RED_T/PROVE_RED_MIN, 'one cap for the whole red run ... however many changed test files')
## Follow-ups captured
