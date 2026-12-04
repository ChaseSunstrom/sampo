---
id: T-5316
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/selfcheck.py, plugin/tests/test_disk_repair.py]
depends_on: [T-5231]
source: user
created: 2026-11-19T06:13:47Z
updated: 2026-11-26T01:51:18Z
parent: T-4335
big_key: c4
big_sig: 0f10d70a
harness_plan: big
batched_in: T-6788
---
# Local disk reclaimed: at disk fail the Stop sweep starts the closed-lane tidy, at most once an hour
## Raw request
> Child c4 of T-4335 (Operations): Local disk reclaimed: at disk fail the Stop sweep starts the closed-lane tidy, at most once an hour
## Interpretation
T-4335's Design, the interfaces this child touches:
- none names its files: read T-4335's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] with FOREMAN_DISK_FREE pinned under 5 GB, selfcheck.act with a stand-in spawn starts one sampo tidy --apply --lanes-only for disk_low and logs self_act; a second act within the hour starts none; none starts when the act state cannot be written or at warn or ok; the existing act and disk_low tests still pass — verify with `python3 plugin/tests/run.py test_disk_repair test_selfcheck test_disk_pressure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over selfcheck.act with a stand-in spawn, a pinned FOREMAN_DISK_FREE and a read-only state folder for the no-stamp case  <- CURRENT
2. [ ] act writes its acted stamp before it spawns and starts nothing when that write fails; Hit takes an optional backoff; disk_low returns its Hit with the tidy action and a 3600 s backoff
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:47Z created
- 2026-11-19T06:20:13Z set depends_on=['T-5231']
- 2026-11-26T01:51:18Z batched into T-6788
## Follow-ups captured
