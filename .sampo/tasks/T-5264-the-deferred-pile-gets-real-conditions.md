---
id: T-5264
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/deferral.py, docs/map/files-lib-5.md, plugin/tests/test_defer_read.py]
depends_on: [T-5263]
source: user
created: 2026-11-19T06:13:14Z
updated: 2026-11-26T01:51:19Z
parent: T-4326
big_key: read
big_sig: fc576be0
harness_plan: big
batched_in: T-6790
---
# The deferred pile gets real conditions
## Raw request
> Child read of T-4326 (Day-time rhythm): The deferred pile gets real conditions
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: two new modules, not four. Each new sampo module needs its plugin/lib shim (test_rename_aliases) and a MASTER.md bullet (test_docs), and MASTER.md has about 600 bytes left above the 10 KB margin test_map_room keeps (79402 of 90000 bytes, before the T-5005 bullet). So plugin/lib/sampo/deferral.py holds the kinds, the review, the check and the read (as blocked.py holds its review and read), and plugin/lib/sampo/idle.py the stretch; each MASTER.md bullet under 100 bytes, its detail in the docs/map shard (deferral in files-lib-5 beside fmblocked, idle in files-lib-6, the shard with room)
- interface: plugin/lib/sampo/deferral.py: KINDS; FAR_DAYS = 7; HELD_BY; parse(root, text, now) -> stored condition or ValueError naming the kinds (a date more than FAR_DAYS ahead included); due(root, cond, now) -> bool for the new kinds closed T-X[,T-Y] (every named task done or dropped, an archived one counts), usage under N (budget.forecast seven_day used below N; an unknown reading is not due), match (never due by itself: a matching capture sets today, T-2656); core.deferral_due delegates these kinds to it
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
## Assumptions (confidence)
## Acceptance criteria
- [ ] with models.decide stubbed, a reason naming T-5 waits on closed T-5, one naming a usage floor of 75% waits on usage under 75, an outside event waits on match, nothing-holds is revived, superseded is only named, an answer under the bar changes nothing, an unchanged reason is asked once, and a genesis-anticipation input is never asked — verify with `python3 plugin/tests/run.py test_defer_read`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_defer_read, then deferral.read with HOLDS and the structural arguments, called from deferral.review for deferred tasks with no condition or a date standing in for one (never one in HELD_BY), at most ASKS a review; the files-lib-5 entry names it  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:14Z created
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
