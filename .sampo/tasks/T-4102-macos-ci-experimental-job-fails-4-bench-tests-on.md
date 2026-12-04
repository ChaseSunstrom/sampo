---
id: T-4102
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T23:24:50Z
updated: 2026-11-10T00:11:30Z
---
# MacOS CI (experimental job) fails 4 bench tests on e72ecc727: test_be* 2.0 layout reward…
## Raw request
> macOS CI (experimental job) fails 4 bench tests on e72ecc727: test_be* 2.0 layout reward file, one harness runs both side by side, the shim's named container, two tasks end to end out of time; find whether they need Docker the runner lacks and skip there, or a real macOS bug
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
- 2026-11-09T23:24:50Z created
- 2026-11-10T00:11:30Z fc9f671a9 (CI green overall): the experimental macOS job also fails test_run_cache.Recorder (python found on PATH, wrapper followed) and test_recover.Recover.test_the_verb_runs_and_reports, beside the 4 tbench tests
## Follow-ups captured
