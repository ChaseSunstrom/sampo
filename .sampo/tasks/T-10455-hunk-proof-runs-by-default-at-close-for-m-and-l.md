---
id: T-10455
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:25Z
updated: 2026-12-03T16:58:27Z
asked: derived
---
# Hunk proof runs by default at close for M and L tasks
## Raw request
> Hunk proof runs by default at close for M and L tasks
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] Closing a fixture M task with an unnecessary hunk is refused with the hunk named; with --skip-ablate it closes — verify with `python3 plugin/tests/run.py test_cli -k HunkProofDefault`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red tests in plugin/tests/test_cli.py class HunkProofDefault: M-tier close with an unproven hunk is refused naming it; --skip-ablate closes; S-tier unchanged  <- CURRENT
2. [ ] In plugin/lib/sampo/cli.py make finish run _ablate by default for tier M and L (time cap kept), refuse close on an unproven hunk with the named justify path, add --skip-ablate
3. [ ] Green tests, fix the existing Ablate tests in test_hunks.py, run sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:58:25Z created
## Follow-ups captured
