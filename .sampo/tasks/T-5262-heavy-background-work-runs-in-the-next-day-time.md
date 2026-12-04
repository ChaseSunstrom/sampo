---
id: T-5262
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/idle.py, plugin/lib/fmidle.py, plugin/lib/sampo/night.py, MASTER.md, docs/map/files-lib-6.md, plugin/tests/test_idle_night.py]
depends_on: [T-5259, T-5239, T-5257]
source: user
created: 2026-11-19T06:13:14Z
updated: 2026-11-26T01:51:19Z
parent: T-4326
big_key: idle
big_sig: 3cd68284
harness_plan: big
batched_in: T-6790
---
# Heavy background work runs in the next day-time idle stretch
## Raw request
> Child idle of T-4326 (Day-time rhythm): Heavy background work runs in the next day-time idle stretch
## Interpretation
T-4326's Design, the interfaces this child touches:
- decision: relied on, done: T-3303 plugin/lib/sampo/blocked.py, the hourly blocked review on night.tick (night.py:479; due, review, record, verdict cache per task and reason, models.decide on the own and loopback backends of the user only): the deferred review copies its shape
- decision: two new modules, not four. Each new sampo module needs its plugin/lib shim (test_rename_aliases) and a MASTER.md bullet (test_docs), and MASTER.md has about 600 bytes left above the 10 KB margin test_map_room keeps (79402 of 90000 bytes, before the T-5005 bullet). So plugin/lib/sampo/deferral.py holds the kinds, the review, the check and the read (as blocked.py holds its review and read), and plugin/lib/sampo/idle.py the stretch; each MASTER.md bullet under 100 bytes, its detail in the docs/map shard (deferral in files-lib-5 beside fmblocked, idle in files-lib-6, the shard with room)
- interface: sampo deferred review|list|check [--dry-run] (registered in cli.py with a help tier, named in the fmdeferral MASTER.md bullet): check exits 1 naming each deferred task with a date past FAR_DAYS, a due condition the review has not revived, or no condition
- interface: plugin/lib/sampo/idle.py: stretch(p, now) -> (bool, why): no user prompt (ledger prompt events, session snapshots) for IDLE_MIN minutes counted from the later of the last prompt and the boot, 1-minute load per core under IDLE_LOAD (waived once the night is NIGHT_LATE_H overdue), no land holding the train lock, not paused, not sensitive; night_due(p, now) from state night_runs.json (start, end, ok), which every sampo night run writes whatever started it, interval NIGHT_EVERY_H; maybe_night(p) spawns sampo night detached at nice 19 with the stored max-usd when both hold, and records it; a run missed for days runs once at the next stretch
- decision: file order, so no two children share a file in one wave: MASTER.md conditions, then idle, then review; deferral.py and docs/map/files-lib-5.md conditions, then review, then read; test_defer_conditions.py conditions, then far; cli.py far, then review; night.py idle, then review, then sweep; test_night_trigger.py sweep, then docs; docs/map/files-lib-3.md week, then docs
- note: in flight on night.py and test_night.py: T-3265 (its lane stopped on a conflict since 2026-11-08; 61 lines) and T-5038 (a 7-line night candidate); neither rewrites the file, so no child waits on them, and the later one to land rebases
## Assumptions (confidence)
## Acceptance criteria
- [ ] with an injected clock, five days of sessions from 09:00 to 17:00 and none at night start the night once a day in a stretch with no prompt for IDLE_MIN minutes; never during typing, under load, while a land holds the train lock or in the first IDLE_MIN minutes after boot; under constant load a night NIGHT_LATE_H overdue still starts at the next prompt-free stretch; two triggers in one stretch start it once, and a run another trigger started counts as the run — verify with `python3 plugin/tests/run.py test_idle_night`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_idle_night, then idle.stretch, night_due and maybe_night with the night_runs.json record (start, end, ok), which cmd_night writes on every run  <- CURRENT
2. [ ] call idle.maybe_night from night.tick, so the hooks sweep and the hourly timer both start a due night detached at nice 19
3. [ ] add plugin/lib/fmidle.py, a MASTER.md bullet under 100 bytes and the docs/map/files-lib-6.md entry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:14Z created
- 2026-11-19T06:19:48Z set depends_on=['T-5259', 'T-5239', 'T-5257']
- 2026-11-26T01:51:19Z batched into T-6790
## Follow-ups captured
