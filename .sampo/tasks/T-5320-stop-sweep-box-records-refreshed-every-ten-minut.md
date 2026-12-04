---
id: T-5320
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/selfcheck.py, plugin/tests/test_disk_repair.py]
depends_on: [T-5316, T-5319]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-11-26T01:51:18Z
parent: T-4335
big_key: c8
big_sig: 8d8faa3c
harness_plan: big
batched_in: T-6788
---
# Stop sweep: box records refreshed every ten minutes, a box at disk fail repaired
## Raw request
> Child c8 of T-4335 (Operations): Stop sweep: box records refreshed every ten minutes, a box at disk fail repaired
## Interpretation
T-4335's Design, the interfaces this child touches:
- none names its files: read T-4335's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a sweep starts one detached refresh for each box record past ten minutes and none for a fresh one; a box record at disk fail gives a Hit whose action is sampo conductor remote repair (every box at fail, each under its own hourly stamp), a box whose record says paused is named and not repaired, and the Next line names the box and its free space — verify with `python3 plugin/tests/run.py test_disk_repair`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over seeded box records with a stand-in spawn  <- CURRENT
2. [ ] a box_disk check in selfcheck CHECKS beside disk_low, calling bus.box_stale per box and returning the repair Hit
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-26T01:51:18Z batched into T-6788
## Follow-ups captured
