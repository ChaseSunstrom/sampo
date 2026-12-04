---
id: T-9006
type: PERFORMANCE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_parallel.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-30T19:04:06Z
updated: 2026-12-03T05:10:04Z
asked: derived
batched_in: T-9032
---
# The queue runner's pool resumes kept, parked and orphaned lanes only at its start or a re-exec, so a long run leaves them idle beside free slots
## Raw request
> Seen 2026-11-30 13:05: the runner (started 10:39:30, re-exec carries its resumed set) logs '28 slot(s) free, none filled' for hours while 64 active briefs carry run_kept (T-5098, T-7145, T-8307 kept after 10:39:30). serve.py calls _kept_lanes (1755) only at pool start (2306) and in the serial path (2994); _hand_over carries 'resumed', so a lane resumed once this run, or kept/parked/orphaned after the start, waits for a brand-new sampo run process. Runs are now long-lived (T-7360 re-exec), so 'once per run' means once ever. Related, not duplicates: T-7110 (resume cap), T-7310, T-7831, T-8038.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane kept with work, parked or orphaned after the pool started is resumed by the same run once a slot is free, within one CODE_CHECK_S wait — verify with `python3 plugin/tests/run.py test_parallel -k kept --deadline 400`
- [ ] a lane is resumed again by the same run only after PLAN_RETRY seconds since its last resume (time-keyed, carried across re-exec, old list form still read), and never past RESUME_CAP — verify with `python3 plugin/tests/run.py test_serve -k ReexecHandoff --deadline 400`
## Non-goals
## Approach (options → choice → why)
1) rescan _kept_lanes each pool wakeup with a free slot, resumed kept forever: fails if: a lane resumed once is never retried in a long run (today's gap). 2) use what exists: re-exec the runner on a timer so the start-of-pool scan runs: fails if: re-exec carries resumed, so nothing changes, and a timer re-exec churns. 3) do less: time-key the resumed set (PLAN_RETRY cool-down) and rescan at most every CODE_CHECK_S when a slot is free, bounded by RESUME_CAP. Choice 3: smallest change that closes the gap; the cap and _block_capped already stop loops
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: a pool run whose lane gets run_kept after start is resumed mid-run (red today)  <- CURRENT
2. [ ] make resumed a tid->monotonic map with PLAN_RETRY cool-down; rescan _kept_lanes in the pool loop when free_now, at most every CODE_CHECK_S; carry it in _hand_over (read the old sorted-list form as 'resumed now')
3. [ ] tests green: test_parallel, test_serve ReexecHandoff and the kept-lane tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T19:04:06Z created
- 2026-11-30T19:07:33Z set priority=urgent
- 2026-11-30T19:07:34Z urgent: a pipeline defect (28 runner slots idle beside kept lanes); the lead's rule puts pipeline defects first
- 2026-11-30T19:45:13Z batched into T-9032
## Follow-ups captured
- [ ] FEATURE: Unlanded work left in T-7986's lane after its merge: plugin/tests/test_parallel.py (2 hunks in the resume-cap test: assert 1 + slanes.RECOVERIES_MAX starts and recoveries instead of slanes.RESUME_CAP; trunk still uses RESUME_CAP = RECOVERI… (f-20fcf659 discovered) — whole text: audits/T-9006.finding-20fcf659.md
