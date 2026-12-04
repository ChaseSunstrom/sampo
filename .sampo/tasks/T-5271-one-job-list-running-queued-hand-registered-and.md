---
id: T-5271
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/jobsview.py, plugin/lib/fmjobsview.py, plugin/lib/sampo/watch.py, MASTER.md, docs/map/files-lib-2.md, plugin/tests/test_jobsview.py]
depends_on: [T-5267, T-5031, T-5034]
source: user
created: 2026-11-19T06:13:19Z
updated: 2026-11-26T01:51:20Z
parent: T-4329
big_key: jobsview
big_sig: 1beab4fd
harness_plan: big
batched_in: T-6792
---
# One job list: running, queued, hand-registered and ended
## Raw request
> Child jobsview of T-4329 (The mod and the terminal): One job list: running, queued, hand-registered and ended
## Interpretation
T-4329's Design, the interfaces this child touches:
- decision: frames are drawn in the detached board-cache refresh (sampo ui --board-cache, watch.py:720, niced) from panelfeed.spec and panelcells.frames at the widths the mod last asked for, kept in cache/kit-COLS.json; the 2 s poll only reads that file and never draws (T-4312)
- interface: plugin/lib/sampo/jobsview.py rows(p, now) is the one job list of the mod: running sampo verbs and trainers (live.jobs with the T-5034 jobprog fields elapsed, typical, ratio, last), hand-registered jobs (the T-5031 jobsreg.rows entries whose source is manual, with their why), queued work, and ended rows with their result while jobprog keeps them; newest 24 and a count of the rest; every string through board._t (c.redact and c.redact_local, board.py:34); sampo ui --json carries it as view.jobs
- note: T-3516 (a lane since 2026-11-07) renames every entry of MASTER.md and of the map files modkit and jobsview add one line to; they do not wait on it: a one-line add merges as every module added since has
## Assumptions (confidence)
## Acceptance criteria
- [ ] jobsview.rows lists each job once: a running sampo verb with done of total or elapsed against typical and its last line, a hand-registered job (jobsreg source manual) with its why, a journal entry whose pid live.jobs already lists not again, a lane check waiting on a check slot and a lane queued for the land (the land-first ids, read without calling train.first_ids, the file unchanged) as queued with their place, and an ended job with its result; 60 jobs keep the newest 24 and count the rest, no home path shows, and sampo ui --json carries them as view.jobs — verify with `python3 plugin/tests/run.py test_jobsview`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over seeded live.jobs rows, a jobsreg journal (a manual entry, and a journal entry sharing a live pid), lane metas with check_queued and a land-first ids file; then rows() in jobsview.py  <- CURRENT
2. [ ] view.jobs in watch.py at no more cost on the poll than the jobprog shared typical; the shim, its MASTER bullet and its map line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:19Z created
- 2026-11-19T06:19:49Z set depends_on=['T-5267', 'T-5031', 'T-5034']
- 2026-11-26T01:51:20Z batched into T-6792
## Follow-ups captured
