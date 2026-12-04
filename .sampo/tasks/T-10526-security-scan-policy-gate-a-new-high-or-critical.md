---
id: T-10526
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/secscan.py, plugin/lib/sampo/cli.py, plugin/tests/test_secscan_gate.py]
depends_on: [T-10524]
source: discovered
created: 2026-12-03T19:05:33Z
updated: 2026-12-03T19:05:50Z
asked: derived
---
# Security scan policy gate: a new HIGH or CRITICAL blocks ship (part 3 of T-6956)
## Raw request
> Security scan policy gate: a new HIGH or CRITICAL blocks ship (part 3 of T-6956)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo scan --gate exits non-zero when a new HIGH or CRITICAL finding exists and zero when only existing or suppressed ones do — verify with `python3 plugin/tests/run.py test_secscan_gate -k gate_exit`
- [ ] The ship check consults the gate and names the blocking finding, and a repo with no scan ledger is not blocked — verify with `python3 plugin/tests/run.py test_secscan_gate -k ship_consults`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_secscan_gate.py  <- CURRENT
2. [ ] Add the gate function to secscan.py and --gate to sampo scan
3. [ ] Wire the ship check to call the gate (find the ship check path with sampo outline), run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:05:33Z created
- 2026-12-03T19:05:50Z set depends_on=['T-10524']
## Follow-ups captured
