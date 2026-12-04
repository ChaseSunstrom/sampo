---
id: T-6788
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/selfcheck.py, plugin/tests/test_disk_repair.py, plugin/tests/test_stalled_work.py]
depends_on: [T-5015, T-5228, T-5319]
source: user
created: 2026-11-26T01:51:18Z
updated: 2026-11-26T01:51:18Z
asked: derived
batch: [T-5231, T-5316, T-5320]
---
# Batch: Work the steward stall watch names is t…; Local disk reclaimed: at disk fail the …; Stop sweep: box records refr…
## Raw request
> T-5231: Child stalled of T-4320 (Nothing sits): Work the steward stall watch names is told with its one action
> T-5316: Child c4 of T-4335 (Operations): Local disk reclaimed: at disk fail the Stop sweep starts the closed-lane tidy, at most once an hour
> T-5320: Child c8 of T-4335 (Operations): Stop sweep: box records refreshed every ten minutes, a box at disk fail repaired
## Interpretation
Reading 1: do T-5231, T-5316, T-5320 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6788. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5231: a self-check stalled_work in selfcheck.CHECKS reads steward_stall.stalled and names each live session and each active task with a live builder gone quiet past its threshold, with its silence against its usual gap and one action (message or stop the agent, sampo lane recover ID, or sampo task block ID with why); a task with no live builder, a task lanes.stalled already names and a closed session are left out, the same row is told once, and with no row it says nothing — verify with `python3 plugin/tests/run.py test_stalled_work`
- [ ] T-5316: with FOREMAN_DISK_FREE pinned under 5 GB, selfcheck.act with a stand-in spawn starts one sampo tidy --apply --lanes-only for disk_low and logs self_act; a second act within the hour starts none; none starts when the act state cannot be written or at warn or ok; the existing act and disk_low tests still pass — verify with `python3 plugin/tests/run.py test_disk_repair test_selfcheck test_disk_pressure`
- [ ] T-5320: a sweep starts one detached refresh for each box record past ten minutes and none for a fresh one; a box record at disk fail gives a Hit whose action is sampo conductor remote repair (every box at fail, each under its own hourly stamp), a box whose record says paused is named and not repaired, and the Next line names the box and its free space — verify with `python3 plugin/tests/run.py test_disk_repair`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5231: tests first in plugin/tests/test_stalled_work.py with a stubbed steward_stall.stalled and planted briefs; then the check on its own CHECKS line (as T-3540 adds its own)  <- CURRENT
2. [ ] T-5316: failing tests over selfcheck.act with a stand-in spawn, a pinned FOREMAN_DISK_FREE and a read-only state folder for the no-stamp case
3. [ ] T-5316: act writes its acted stamp before it spawns and starts nothing when that write fails; Hit takes an optional backoff; disk_low returns its Hit with the tidy action and a 3600 s backoff
4. [ ] T-5320: failing tests over seeded box records with a stand-in spawn
5. [ ] T-5320: a box_disk check in selfcheck CHECKS beside disk_low, calling bus.box_stale per box and returning the repair Hit
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:18Z created
## Follow-ups captured
