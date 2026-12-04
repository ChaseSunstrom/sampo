---
id: T-5263
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/deferral.py, plugin/lib/sampo/night.py, plugin/lib/sampo/cli.py, MASTER.md, docs/map/files-lib-5.md, plugin/tests/test_defer_review.py]
depends_on: [T-5261, T-5262]
source: user
created: 2026-11-19T06:13:14Z
updated: 2026-11-26T01:51:19Z
parent: T-4326
big_key: review
big_sig: 7b3d2f46
harness_plan: big
batched_in: T-6790
---
# The tick revives deferred work when its condition comes
## Raw request
> Child review of T-4326 (Day-time rhythm): The tick revives deferred work when its condition comes
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: relied on, done: T-3303 plugin/lib/sampo/blocked.py, the hourly blocked review on night.tick (night.py:479; due, review, record, verdict cache per task and reason, models.decide on the own and loopback backends of the user only): the deferred review copies its shape
- decision: relied on, done: T-2656 cli.py _near (cli.py:415), a capture that matches a deferred task wakes it (revisit set to today); T-0450, T-0958, T-1183, T-1802 core.deferral_due (core.py:7151) and until_condition (core.py:7140): date, local minute, when PATH changes, installed NAME, exists PATH; reset parsed in cli.py:1283
- decision: two new modules, not four. Each new sampo module needs its plugin/lib shim (test_rename_aliases) and a MASTER.md bullet (test_docs), and MASTER.md has about 600 bytes left above the 10 KB margin test_map_room keeps (79402 of 90000 bytes, before the T-5005 bullet). So plugin/lib/sampo/deferral.py holds the kinds, the review, the check and the read (as blocked.py holds its review and read), and plugin/lib/sampo/idle.py the stretch; each MASTER.md bullet under 100 bytes, its detail in the docs/map shard (deferral in files-lib-5 beside fmblocked, idle in files-lib-6, the shard with room)
- interface: plugin/lib/sampo/deferral.py: KINDS; FAR_DAYS = 7; HELD_BY; parse(root, text, now) -> stored condition or ValueError naming the kinds (a date more than FAR_DAYS ahead included); due(root, cond, now) -> bool for the new kinds closed T-X[,T-Y] (every named task done or dropped, an archived one counts), usage under N (budget.forecast seven_day used below N; an unknown reading is not due), match (never due by itself: a matching capture sets today, T-2656); core.deferral_due delegates these kinds to it
- interface: sampo deferred review|list|check [--dry-run] (registered in cli.py with a help tier, named in the fmdeferral MASTER.md bullet): check exits 1 naming each deferred task with a date past FAR_DAYS, a due condition the review has not revived, or no condition
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
- note: in flight on night.py and test_night.py: T-3265 (its lane stopped on a conflict since 2026-11-08; 61 lines) and T-5038 (a 7-line night candidate); neither rewrites the file, so no child waits on them, and the later one to land rebases
## Assumptions (confidence)
## Acceptance criteria
- [ ] a deferred task whose file changed, whose closed T-X came or that a capture woke is back to planned (captured with no criteria) with revived on its log after one tick, one still waiting stays deferred, a genesis-anticipation input is never revived or named, the review runs once an hour, and sampo deferred check exits 1 naming a far date, an overdue condition and a task with none, and 0 when none is left — verify with `python3 plugin/tests/run.py test_defer_review`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_defer_review, then deferral.review_due, review and check with HELD_BY and the deferred_review.json record  <- CURRENT
2. [ ] register sampo deferred review|list|check in cli.py with a help tier, and name it in the fmdeferral MASTER.md bullet and its docs/map/files-lib-5.md entry
3. [ ] run the review from night.tick beside the blocked review, each in its own try
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:14Z created
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
