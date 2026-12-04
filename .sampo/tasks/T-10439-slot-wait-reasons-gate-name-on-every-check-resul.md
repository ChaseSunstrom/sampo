---
id: T-10439
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:33Z
updated: 2026-12-03T16:57:35Z
asked: derived
---
# Slot-wait reasons: gate name on every check result, the refusal reason logged on each lanes_free refusal, a daily wait sum by gate and reason
## Raw request
> Slot-wait reasons: gate name on every check result, the refusal reason logged on each lanes_free refusal, a daily wait sum by gate and reason
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fixture run shows wait seconds grouped by gate name and by refusal reason per day; the 98 percent gated figure can be recomputed from the ledger — verify with `python3 plugin/tests/run.py test_core -k SlotWaitReasons`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add a gate name to each check_run result dict (cli.py near the wait_s write) and a pure core helper that sums wait_s by gate per day from ledger rows; test first in test_core.SlotWaitReasons  <- CURRENT
2. [ ] Log a lane_refused ledger event with the reason (host_strain, builders cap, unmerged cap) and its wait time on each lanes_free refusal in hooks.py, never sampling /proc
3. [ ] Add the daily report (wait seconds by gate and by refusal reason) and run the fixture test plus affected checks
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:57:33Z created
## Follow-ups captured
