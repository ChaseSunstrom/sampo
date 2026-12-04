---
id: T-6334
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-6322]
source: discovered
created: 2026-11-25T08:48:00Z
updated: 2026-11-26T01:50:50Z
asked: derived
batched_in: T-6735
---
# auditrun.write_deferred drops a deferred ok audit on LockTimeout or PolicyError with no ledger line, and lanes._pilot_says_changes scans the whole ledger on every _review_hold call: record the drop, and read pilot_lens lines through a bounded per-task tail
## Raw request
> auditrun.write_deferred drops a deferred ok audit on LockTimeout or PolicyError with no ledger line, and lanes._pilot_says_changes scans the whole ledger on every _review_hold call: record the drop, and read pilot_lens lines through a bounded per-task tail
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a dropped deferred audit writes one ledger line, and _review_hold reads at most a bounded ledger tail per lane — verify with `python3 plugin/tests/run.py test_lanes -k DeferDropAndBoundedScan`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: DeferDropAndBoundedScan red on trunk  <- CURRENT
2. [ ] ledger line on drop; c.ledger_tail(p, N, kinds=('pilot_lens',)) in _pilot_says_changes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T08:48:00Z created
- 2026-11-25T08:48:06Z set depends_on=['T-6322']
- 2026-11-26T01:50:50Z batched into T-6735
## Follow-ups captured
