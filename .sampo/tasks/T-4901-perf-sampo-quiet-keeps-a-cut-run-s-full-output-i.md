---
id: T-4901
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T11:32:58Z
updated: 2026-12-03T06:42:53Z
---
# PERF: sampo quiet keeps a cut run's full output in a file and prints its path with the…
## Raw request
> PERF: sampo quiet keeps a cut run's full output in a file and prints its path with the tail (rtk's tee/recall idea), so a failure whose cause is above the tail is read with one targeted read instead of a full re-run (T-4825)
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
- 2026-11-17T11:32:58Z created
- 2026-12-03T06:42:53Z dropped: done on trunk: cli.py _keep_quiet (cli.py:6354) keeps a cut run's full output and cmd_quiet prints its path; commits 8c209e8011, 245c7f7645 (T-4825)
## Follow-ups captured
