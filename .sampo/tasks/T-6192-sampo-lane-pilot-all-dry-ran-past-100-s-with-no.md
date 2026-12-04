---
id: T-6192
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/bin/sampo]
depends_on: []
source: discovered
created: 2026-11-23T05:24:04Z
updated: 2026-11-29T23:25:33Z
asked: derived
plan_verify: [timeout 5 plugin/bin/sampo lane pilot --all --dry, python3 -I plugin/tests/test_lanepilot.py, python3 -I plugin/tests/test_lanes.py]
batched_in: T-8302
---
# sampo lane pilot --all --dry ran past 100 s with no output: a dry plan should read state and print each lane's lenses and model in under 5 s
## Raw request
> sampo lane pilot --all --dry ran past 100 s with no output: a dry plan should read state and print each lane's lenses and model in under 5 s
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] --dry over every returned lane prints its plan within 5 s and starts no replay, test or claude child — verify with `python3 plugin/tests/run.py test_lanepilot -k DryFast`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: DryFast red on trunk; find what --dry runs (replay children seen under the live sweep) and skip it on --dry; print each lane's line as it is planned, not at the end; NUMBERS: --dry wall time before and after  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T05:24:04Z created
- 2026-11-27T12:25:10Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/bin/sampo
- 2026-11-29T23:25:33Z batched into T-8302
## Follow-ups captured
