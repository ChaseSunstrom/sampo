---
id: T-5259
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/deferral.py, plugin/lib/fmdeferral.py, plugin/lib/sampo/core.py, MASTER.md, docs/map/files-lib-5.md, plugin/tests/test_defer_conditions.py]
depends_on: [T-5244, T-5256]
source: user
created: 2026-11-19T06:13:14Z
updated: 2026-11-26T01:51:17Z
parent: T-4326
big_key: conditions
big_sig: efa376fe
harness_plan: big
batched_in: T-6787
---
# Deferral conditions: closed T-X, usage under N and match
## Raw request
> Child conditions of T-4326 (Day-time rhythm): Deferral conditions: closed T-X, usage under N and match
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: relied on, done: T-2656 cli.py _near (cli.py:415), a capture that matches a deferred task wakes it (revisit set to today); T-0450, T-0958, T-1183, T-1802 core.deferral_due (core.py:7151) and until_condition (core.py:7140): date, local minute, when PATH changes, installed NAME, exists PATH; reset parsed in cli.py:1283
- decision: two new modules, not four. Each new sampo module needs its plugin/lib shim (test_rename_aliases) and a MASTER.md bullet (test_docs), and MASTER.md has about 600 bytes left above the 10 KB margin test_map_room keeps (79402 of 90000 bytes, before the T-5005 bullet). So plugin/lib/sampo/deferral.py holds the kinds, the review, the check and the read (as blocked.py holds its review and read), and plugin/lib/sampo/idle.py the stretch; each MASTER.md bullet under 100 bytes, its detail in the docs/map shard (deferral in files-lib-5 beside fmblocked, idle in files-lib-6, the shard with room)
- interface: plugin/lib/sampo/deferral.py: KINDS; FAR_DAYS = 7; HELD_BY; parse(root, text, now) -> stored condition or ValueError naming the kinds (a date more than FAR_DAYS ahead included); due(root, cond, now) -> bool for the new kinds closed T-X[,T-Y] (every named task done or dropped, an archived one counts), usage under N (budget.forecast seven_day used below N; an unknown reading is not due), match (never due by itself: a matching capture sets today, T-2656); core.deferral_due delegates these kinds to it
- interface: sampo deferred review|list|check [--dry-run] (registered in cli.py with a help tier, named in the fmdeferral MASTER.md bullet): check exits 1 naming each deferred task with a date past FAR_DAYS, a due condition the review has not revived, or no condition
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
## Assumptions (confidence)
## Acceptance criteria
- [ ] deferral.parse takes closed T-2, usage under 60 and match beside date, reset, when PATH changes, installed NAME and exists PATH, and refuses a date more than FAR_DAYS ahead with a ValueError naming every kind; deferral.due and core.deferral_due say closed T-2 is due once T-2 is done, dropped or archived, usage under 60 only on a fresh weekly reading below 60 (an unknown one is not due), and match never by itself — verify with `python3 plugin/tests/run.py test_defer_conditions`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_defer_conditions, then deferral.py (KINDS, FAR_DAYS, parse, due) and core.deferral_due delegating the new kinds; the due-deferral hint on the Next line (core.py:7631) offers a condition, not a date  <- CURRENT
2. [ ] add plugin/lib/fmdeferral.py (the shim, as fmblocked.py), a MASTER.md bullet under 100 bytes and the docs/map/files-lib-5.md entry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:14Z created
- 2026-11-19T06:19:47Z set depends_on=['T-5244', 'T-5256']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
