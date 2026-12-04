---
id: T-5871
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-5860]
source: user
created: 2026-11-22T15:29:08Z
updated: 2026-11-26T01:50:17Z
asked: derived
batched_in: T-6671
---
# The headless resolver's allowed test command comes from the project (its check/test commands from sampo's project profile: cargo test, npm test, pytest …), not the hard-coded python3 plugin/tests/run.py, so resolvers work in every repo (T-5860 review; harness parity)
## Raw request
> The headless resolver's allowed test command comes from the project (its check/test commands from sampo's project profile: cargo test, npm test, pytest …), not the hard-coded python3 plugin/tests/run.py, so resolvers work in every repo (T-5860 review; harness parity)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a rust project's resolver argv allows Bash(cargo test:*) and a foreman project's allows the run.py pattern — verify with `python3 plugin/tests/run.py test_pilotsig -k ProjectTestPattern`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red test with two fake projects; derive patterns from the project's recorded test commands  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T15:29:08Z created
- 2026-11-26T01:50:17Z batched into T-6671
## Follow-ups captured
